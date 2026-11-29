"""Helena ingestion worker: NVD API 2.0 deltas + CISA KEV catalog into SQLite.

Runs once at container start, then every SYNC_INTERVAL_SECONDS (default 2h).
Use `--once` for a single bounded run (verification / manual refresh).
"""

import json
import os
import sqlite3
import sys
import time
from datetime import datetime, timedelta, timezone

import httpx

APP_DIR = os.path.dirname(os.path.abspath(__file__))
NVD_URL = "https://services.nvd.nist.gov/rest/json/cves/2.0"
KEV_URL = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"

_env_db_path = os.environ.get("DB_PATH")
if _env_db_path and os.path.isdir(os.path.dirname(_env_db_path) or "."):
    DB_PATH = _env_db_path
elif os.path.isdir("/app/data"):
    DB_PATH = "/app/data/helena.db"
else:
    DB_PATH = os.path.join(APP_DIR, "helena.db")

API_KEY = os.environ.get("NVD_API_KEY") or ""
BACKFILL_DAYS = int(os.environ.get("NVD_BACKFILL_DAYS") or "30")
SYNC_INTERVAL = int(os.environ.get("SYNC_INTERVAL_SECONDS") or "7200")
WINDOW_DAYS = 120          # NVD rejects lastMod ranges longer than this.
OVERLAP_HOURS = 1          # Covers indexing lag and clock skew.
PAGE_SIZE = 2000
REQUEST_DELAY = 0.7 if API_KEY else 6.5   # 50 vs 5 requests per rolling 30s.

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
    due_date TEXT,
    required_action TEXT
);
CREATE TABLE IF NOT EXISTS cves (
    cve_id TEXT PRIMARY KEY,
    description TEXT,
    cvss_score REAL,
    severity TEXT,
    published_at TEXT,
    last_modified_at TEXT,
    is_kev INTEGER DEFAULT 0,
    solution TEXT,
    cvss_vector TEXT,
    weaknesses_json TEXT,
    references_json TEXT,
    affected_json TEXT
);
CREATE INDEX IF NOT EXISTS idx_cves_published ON cves(published_at DESC);
CREATE INDEX IF NOT EXISTS idx_cves_severity ON cves(severity);
CREATE INDEX IF NOT EXISTS idx_cves_kev ON cves(is_kev);
"""

_last_request = 0.0


def connect():
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA busy_timeout=10000")
    return conn


def init_db(conn):
    conn.executescript(SCHEMA)
    # Existing databases predate these two columns; add them idempotently.
    for table, column, decl in (
        ("cisa_kev", "required_action", "TEXT"),
        ("cves", "solution", "TEXT"),
        ("cves", "cvss_vector", "TEXT"),
        ("cves", "weaknesses_json", "TEXT"),
        ("cves", "references_json", "TEXT"),
        ("cves", "affected_json", "TEXT"),
    ):
        columns = {row[1] for row in conn.execute(f"PRAGMA table_info({table})")}
        if column not in columns:
            conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {decl}")
    conn.commit()


def iso(moment):
    return moment.strftime("%Y-%m-%dT%H:%M:%S.000+00:00")


def parse_iso(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def pace():
    global _last_request
    wait = REQUEST_DELAY - (time.monotonic() - _last_request)
    if wait > 0:
        time.sleep(wait)
    _last_request = time.monotonic()


def fetch_json(client, url, params=None):
    for attempt in range(5):
        pace()
        try:
            response = client.get(url, params=params)
        except httpx.TransportError:
            if attempt == 4:
                raise
            time.sleep(2 ** attempt)
            continue
        if response.status_code == 200:
            return response.json()
        if response.status_code in (429, 500, 502, 503, 504) and attempt < 4:
            retry_after = response.headers.get("Retry-After", str(2 ** attempt))
            try:
                delay = min(float(retry_after), 60)
            except ValueError:
                delay = 2 ** attempt
            time.sleep(delay)
            continue
        response.raise_for_status()
    raise RuntimeError(f"Exhausted retries for {url}")


def state_get(conn, key):
    row = conn.execute("SELECT value FROM sync_state WHERE key = ?", (key,)).fetchone()
    return row[0] if row else None


def state_set(conn, values):
    conn.executemany(
        "INSERT INTO sync_state(key, value) VALUES(?, ?) "
        "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
        list(values.items()),
    )


def sync_kev(conn, client):
    payload = fetch_json(client, KEV_URL)
    vulnerabilities = payload.get("vulnerabilities", [])
    if payload.get("count") != len(vulnerabilities):
        raise RuntimeError("CISA KEV count does not match the returned catalog")
    rows = [
        (
            item["cveID"].upper(),
            item.get("vendorProject"),
            item.get("product"),
            item.get("vulnerabilityName"),
            item.get("dateAdded"),
            item.get("dueDate"),
            item.get("requiredAction"),
        )
        for item in vulnerabilities
        if item.get("cveID")
    ]
    conn.executemany(
        "INSERT INTO cisa_kev(cve_id, vendor, product, vuln_name, date_added, due_date, required_action) "
        "VALUES(?, ?, ?, ?, ?, ?, ?) ON CONFLICT(cve_id) DO UPDATE SET "
        "vendor=excluded.vendor, product=excluded.product, vuln_name=excluded.vuln_name, "
        "date_added=excluded.date_added, due_date=excluded.due_date, "
        "required_action=excluded.required_action",
        rows,
    )
    conn.execute(
        "UPDATE cves SET is_kev = CASE WHEN cve_id IN (SELECT cve_id FROM cisa_kev) THEN 1 ELSE 0 END"
    )
    return len(rows), payload.get("catalogVersion")


def nvd_page(client, start, end, start_index):
    return fetch_json(
        client,
        NVD_URL,
        {
            "lastModStartDate": iso(start),
            "lastModEndDate": iso(end),
            "resultsPerPage": PAGE_SIZE,
            "startIndex": start_index,
        },
    )


def pick_metric(metrics):
    for key in ("cvssMetricV40", "cvssMetricV31", "cvssMetricV30", "cvssMetricV2"):
        for entry in metrics.get(key) or []:
            data = entry.get("cvssData") or {}
            score = data.get("baseScore")
            if score is None:
                continue
            severity = data.get("baseSeverity") or entry.get("baseSeverity")
            return float(score), str(severity).upper() if severity else None, data.get("vectorString")
    return None, None, None


def normalize_cve(cve, kev_ids):
    cve_id = (cve.get("id") or "").upper()
    if not cve_id.startswith("CVE-") or cve.get("vulnStatus") == "Rejected":
        return None
    description = next(
        (item.get("value", "") for item in cve.get("descriptions", []) if item.get("lang") == "en"),
        "",
    )
    score, severity, vector = pick_metric(cve.get("metrics") or {})
    solution = (cve.get("evaluatorSolution") or "").strip() or None
    weaknesses = ",".join(
        sorted(
            {
                detail.get("value", "")
                for weakness in cve.get("weaknesses", [])
                for detail in weakness.get("description", [])
                if detail.get("value")
            }
        )
    )
    references = json.dumps(
        [
            {"url": item.get("url", ""), "source": item.get("source", ""), "tags": item.get("tags", [])}
            for item in cve.get("references", [])
            if item.get("url")
        ],
        separators=(",", ":"),
    )
    cpe_matches = []
    for config in cve.get("configurations", []):
        for node in config.get("nodes", []):
            for match in node.get("cpeMatch", []):
                if not match.get("vulnerable", True):
                    continue
                entry = {"criteria": match.get("criteria", "")}
                for key in ("versionStartIncluding", "versionStartExcluding", "versionEndIncluding", "versionEndExcluding"):
                    if match.get(key) is not None:
                        entry[key] = match[key]
                cpe_matches.append(entry)
    affected = json.dumps({"cpe": cpe_matches, "affected": cve.get("affected", [])}, separators=(",", ":"))
    return (
        cve_id,
        description,
        score,
        severity,
        cve.get("published"),
        cve.get("lastModified"),
        1 if cve_id in kev_ids else 0,
        solution,
        vector,
        weaknesses,
        references,
        affected,
    )


def sync_nvd(conn, client, start, end):
    kev_ids = {row[0] for row in conn.execute("SELECT cve_id FROM cisa_kev")}
    upsert = (
        "INSERT INTO cves(cve_id, description, cvss_score, severity, published_at, "
        "last_modified_at, is_kev, solution, cvss_vector, weaknesses_json, references_json, affected_json) "
        "VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?) "
        "ON CONFLICT(cve_id) DO UPDATE SET description=excluded.description, "
        "cvss_score=excluded.cvss_score, severity=excluded.severity, "
        "published_at=excluded.published_at, last_modified_at=excluded.last_modified_at, "
        "is_kev=excluded.is_kev, solution=excluded.solution, cvss_vector=excluded.cvss_vector, "
        "weaknesses_json=excluded.weaknesses_json, references_json=excluded.references_json, "
        "affected_json=excluded.affected_json"
    )
    cursor = start
    total = 0
    while cursor < end:
        window_end = min(cursor + timedelta(days=WINDOW_DAYS), end)
        start_index = 0
        while True:
            payload = nvd_page(client, cursor, window_end, start_index)
            vulnerabilities = payload.get("vulnerabilities", [])
            rows = [
                row
                for item in vulnerabilities
                if (row := normalize_cve(item.get("cve") or {}, kev_ids)) is not None
            ]
            conn.executemany(upsert, rows)
            total += len(rows)
            start_index += len(vulnerabilities)
            if not vulnerabilities or start_index >= payload.get("totalResults", 0):
                break
        cursor = window_end
    return total


def run_once(force_backfill_days=None):
    conn = connect()
    try:
        init_db(conn)
        headers = {"apiKey": API_KEY} if API_KEY else {}
        with httpx.Client(timeout=60.0, headers=headers) as client:
            with conn:
                kev_count, catalog_version = sync_kev(conn, client)
                watermark = state_get(conn, "nvd_last_modified")
                end = datetime.now(timezone.utc)
                if watermark and not force_backfill_days:
                    start = parse_iso(watermark) - timedelta(hours=OVERLAP_HOURS)
                else:
                    start = end - timedelta(days=force_backfill_days or BACKFILL_DAYS)
                cve_count = sync_nvd(conn, client, start, end)
                state_set(
                    conn,
                    {
                        "nvd_last_modified": iso(end),
                        "cisa_catalog_version": catalog_version or "",
                        "last_synced_at": iso(end),
                    },
                )
        print(
            f"sync ok: {cve_count} NVD CVEs since {iso(start)}, "
            f"{kev_count} KEV entries, watermark {iso(end)}"
        )
    finally:
        conn.close()


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "--enrich":
        run_once(force_backfill_days=int(args[1]) if len(args) > 1 else BACKFILL_DAYS)
    elif "--once" in args:
        run_once()
    else:
        while True:
            try:
                run_once()
            except Exception as exc:
                print(f"sync failed: {type(exc).__name__}: {exc}", file=sys.stderr)
            time.sleep(SYNC_INTERVAL)
