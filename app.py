"""Helena — Flask entrypoint.

Milestone 1: minimal scaffold + landing page. The landing page and /health are
served straight from SQLite and never touch the LLM client.
"""

import os
import sqlite3

from flask import Flask, jsonify, render_template, request

APP_DIR = os.path.dirname(os.path.abspath(__file__))

# Environment-driven path; fall back to a local file when /app/data is absent.
_env_db_path = os.environ.get("DB_PATH")
if _env_db_path:
    DB_PATH: str = _env_db_path
elif os.path.isdir("/app/data"):
    DB_PATH = "/app/data/helena.db"
else:
    DB_PATH = os.path.join(APP_DIR, "helena.db")

app = Flask(__name__)

SCHEMA = """
CREATE TABLE IF NOT EXISTS sync_state (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS cisa_kev (
    cve_id TEXT PRIMARY KEY,
    vendor TEXT,
    product TEXT,
    vuln_name TEXT,
    date_added TEXT,
    due_date TEXT
);
CREATE TABLE IF NOT EXISTS cves (
    cve_id TEXT PRIMARY KEY,
    description TEXT,
    cvss_score REAL,
    severity TEXT,
    published_at TEXT,
    last_modified_at TEXT,
    is_kev INTEGER DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_cves_published ON cves(published_at DESC);
CREATE INDEX IF NOT EXISTS idx_cves_severity ON cves(severity);
CREATE INDEX IF NOT EXISTS idx_cves_kev ON cves(is_kev);
"""


def init_db():
    """Create the schema if needed. Connection is opened and closed here."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.executescript(SCHEMA)
        conn.commit()
    finally:
        conn.close()


def get_landing_stats():
    """Live proof-of-life counters, read with a per-request connection."""
    conn = sqlite3.connect(DB_PATH)
    try:
        total_cves = conn.execute("SELECT COUNT(*) FROM cves").fetchone()[0]
        kev_total = conn.execute("SELECT COUNT(*) FROM cisa_kev").fetchone()[0]
        row = conn.execute(
            "SELECT value FROM sync_state WHERE key = 'last_synced_at'"
        ).fetchone()
    finally:
        conn.close()
    return {
        "total_cves": total_cves,
        "kev_total": kev_total,
        "last_synced_at": row[0] if row else "PENDING",
    }


init_db()


@app.get("/")
def landing():
    return render_template("landing.html", **get_landing_stats())


@app.get("/dashboard")
def dashboard():
    return render_template("dashboard.html")


@app.get("/chatbot")
def chatbot():
    target = (request.args.get("cve") or "").strip().upper() or None
    return render_template("chatbot.html", target_cve=target)


@app.get("/health")
def health():
    stats = get_landing_stats()
    return jsonify(
        {
            "status": "ok",
            "active_model": os.environ.get("LLM_MODEL") or "unconfigured",
            "last_synced_at": stats["last_synced_at"],
            "cve_count": stats["total_cves"],
            "kev_count": stats["kev_total"],
        }
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
