# Helena

Helena is a containerized Flask application for CVE threat intelligence and contextual vulnerability analysis. It ingests NVD CVE data and the CISA KEV catalog into SQLite, serves a telemetry dashboard and CVE detail pages, and provides a chat assistant that can inspect pasted dependency manifests through OSV.

## Features

- Incremental NVD API 2.0 sync using `lastModStartDate` / `lastModEndDate`, plus a full CISA KEV refresh every cycle.
- Dashboard with 24-hour and severity KPIs, severity distribution, seven-day severity velocity, filtering, search, sorting, and pagination.
- CVE detail pages with CVSS vector decoding, affected-product data, references, and mitigation text only when it exists in the local database.
- Chat assistant with selectable models, Markdown rendering, SQLite-backed chat history, and server-side manifest parsing.
- OSV batch lookups for `package.json` and `requirements.txt`, enriched with local NVD severity and CISA KEV context.
- No Node build pipeline and no external database.

## Stack

| Layer | Technology |
| --- | --- |
| Web | Flask 3, Jinja2, Gunicorn |
| Frontend | Tailwind CSS CDN, Chart.js, vanilla JavaScript, marked, DOMPurify |
| Database | SQLite via the Python `sqlite3` module |
| Ingestion | `httpx`, NVD API 2.0, CISA KEV JSON feed |
| LLM | `openai` Python SDK against OpenAI-compatible endpoints |

## Project structure

```text
helena/
├── app.py                 Flask routes, SQLite access, LLM and OSV logic
├── sync_feeds.py          NVD and CISA KEV ingestion worker
├── requirements.txt       Python dependencies
├── Dockerfile             Gunicorn image
├── docker-compose.yml     web and cron-sync services
├── .env.example           Environment variable template
├── README.md              This file
├── API.md                 HTTP API reference
├── ARCHITECTURE.md        Architecture notes
├── DESIGN.md              UI design system
├── PLAN.md                Milestone plan
├── PRD.md                 Product requirements
├── USERS-FLOW.md          User flows
├── AGENTS.md              Project guardrails
├── helena.svg             Source brand asset
├── static/
│   ├── icon.svg           App icon and favicon
│   ├── helena.svg         Brand asset
│   └── helena.png         Raster brand asset
└── templates/
    ├── base.html          Shared shell, fonts, navigation
    ├── landing.html       Landing page
    ├── dashboard.html     Telemetry dashboard
    ├── cve_detail.html    CVE detail page
    └── chatbot.html       Chat workspace
```

## Quick start with Docker

```bash
cp .env.example .env
# Edit .env and set a valid LLM_MODEL plus the matching provider credentials.
docker compose up --build -d
```

Open <http://localhost>. The web service listens on port 80 and Gunicorn runs on port 5000 inside the container.

On a fresh volume the first `cron-sync` run has no watermark, so it backfills 30 days of NVD data before the dashboard has meaningful counts. Follow progress with:

```bash
docker compose logs -f cron-sync
docker compose logs -f web
```

Stop the stack:

```bash
docker compose down
```

The SQLite database lives in the named volume `helena_data` at `/app/data/helena.db`, so `docker compose down` keeps it. Use `docker compose down -v` only when you intend to delete the data.

## Local development

Python 3.11 or newer is required. The Docker image uses Python 3.12.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# Edit .env.

set -a; . ./.env; set +a
python sync_feeds.py --once
python app.py
```

Open <http://127.0.0.1:5000>. `app.py` also loads `.env` itself, but the shell export above is needed because `sync_feeds.py` reads only process environment variables.

Without a usable `/app/data` directory, both entry points fall back to `./helena.db`.

## Configuration

| Variable | Required | Default | Purpose |
| --- | --- | --- | --- |
| `LLM_BASE_URL` | For non-Gemini models | — | OpenAI-compatible base URL, for example `https://api.hcnsec.cn/v1`. |
| `LLM_API_KEY` | For non-Gemini models | — | API key for `LLM_BASE_URL`. |
| `LLM_MODEL` | No | First entry in `LLM_MODELS`, currently `hy4` | Default chat model. Must be one of the supported model IDs. |
| `GEMINI_BASE_URL` | For Gemini models | — | Gemini OpenAI-compatible base URL. |
| `GEMINI_API_KEY` | For Gemini models | — | Gemini API key. |
| `NVD_API_KEY` | No | Empty | NVD API key. Without it NVD rate limits are much stricter. |
| `NVD_BACKFILL_DAYS` | No | `30` | Backfill window used when no sync watermark exists. |
| `SYNC_INTERVAL_SECONDS` | No | `7200` | Delay between sync cycles in the long-running worker. |
| `DB_PATH` | No | `/app/data/helena.db` in Docker, `./helena.db` locally | SQLite database path. |

Supported models:

```text
hy4
DeepSeek-V4.1-Flash
glm-5.3-flash
Qwen3.8-Flash-Next
step-5-preview
gemini-flash-latest
gemini-flash-lite-latest
```

The `gemini-flash-latest` and `gemini-flash-lite-latest` models use `GEMINI_BASE_URL` / `GEMINI_API_KEY`. All other models use `LLM_BASE_URL` / `LLM_API_KEY`. Models are selected per request in the chat UI.

## Data sync

`sync_feeds.py` is the only ingestion path. It writes to the same SQLite database the web process reads.

Each cycle:

1. Downloads the full CISA KEV catalog, upserts it into `cisa_kev`, and recomputes `cves.is_kev` for every local CVE.
2. Reads the `nvd_last_modified` watermark from `sync_state`.
3. Fetches NVD CVEs modified since the watermark minus a one-hour overlap, using 120-day windows and 2,000-result pages.
4. Upserts CVEs, then advances `nvd_last_modified` and `last_synced_at` only after the cycle succeeds.

When no watermark exists, the worker backfills `NVD_BACKFILL_DAYS` days (30 by default). Subsequent runs are deltas, so stopped EC2 lab sessions do not lose updates.

In Docker, the `cron-sync` service runs `python sync_feeds.py` continuously with `restart: unless-stopped` and sleeps `SYNC_INTERVAL_SECONDS` between cycles.

### Manual refresh

Run one bounded cycle against the Docker volume:

```bash
docker compose run --rm --no-deps cron-sync python sync_feeds.py --once
```

Or locally:

```bash
set -a; . ./.env; set +a
python sync_feeds.py --once
```

`--enrich` is not a normal refresh. It forces a backfill of the last 30 days:

```bash
python sync_feeds.py --enrich
```

Running `python sync_feeds.py` without `--once` starts the infinite worker loop.

### Tables

| Table | Contents |
| --- | --- |
| `cves` | NVD CVE records, CVSS score and vector, severity, KEV flag, stored mitigation, references, affected CPEs. |
| `cisa_kev` | CISA KEV catalog entries, including required action and due date. |
| `sync_state` | Sync watermarks and last successful run timestamp. |
| `chat_sessions` | One row per chat session with title, model, and timestamps. |
| `chat_messages` | Ordered user and assistant messages for each session. |

## HTTP API

See [API.md](API.md) for request and response details. The application also exposes these HTML routes:

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/` | Landing page. |
| `GET` | `/dashboard` | Telemetry dashboard. |
| `GET` | `/cve/<cve_id>` | CVE detail page, or a 404 page when the ID is invalid or not stored. |
| `GET` | `/chatbot` | Chat workspace. Accepts optional `?cve=CVE-YYYY-NNNN` context. |

## Verification

```bash
curl -s http://127.0.0.1:5000/health
curl -s 'http://127.0.0.1:5000/api/cves?per_page=10'
```

There is no automated test suite in this repository. Verify changes with the Flask development server, `curl`, SQLite queries, and a browser at desktop and 390px widths.

## Security notes

- `.env` is gitignored. Never commit real provider keys.
- `POST /api/analyze` redacts common `API_KEY=`, `SECRET=`, `TOKEN=`, and `PASSWORD=` assignments in the browser before sending, but the server does not guarantee redaction of arbitrary secrets.
- LLM Markdown is sanitized with DOMPurify before insertion into the page.
- Mitigation text comes from NVD or CISA records only; the assistant is instructed not to invent patches or actions.
