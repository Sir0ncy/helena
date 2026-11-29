# Helena HTTP API

Base URL for local development: `http://127.0.0.1:5000`. In Docker the app is published on port 80, so the base URL is `http://localhost`.

All API endpoints return JSON unless noted otherwise. There is no authentication layer in this MVP.

## Endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/api/cves` | Dashboard metrics and a paginated CVE feed. |
| `POST` | `/api/analyze` | Run one LLM chat turn with optional CVE and manifest context. |
| `GET` | `/api/chat/sessions` | List the 20 most recent chat sessions. |
| `GET` | `/api/chat/sessions/<session_id>` | Read one chat session and its messages. |
| `DELETE` | `/api/chat/sessions/<session_id>` | Delete one chat session and its messages. |
| `DELETE` | `/api/chat/sessions` | Delete every chat session and message. |
| `GET` | `/health` | Service and sync health. |

## GET /api/cves

Returns dashboard totals, severity breakdown, seven-day velocity, pagination metadata, and one page of CVEs.

### Query parameters

| Parameter | Type | Default | Allowed values | Notes |
| --- | --- | --- | --- | --- |
| `severity` | string | empty | `CRITICAL`, `HIGH`, `MEDIUM`, `LOW`, `UNKNOWN` | Case-insensitive. Any other value is ignored. |
| `kev_only` | string | empty | `true` | Any case-insensitive `true` value filters to `is_kev = 1`. |
| `q` | string | empty | free text | Matches `cve_id` or `description` with a SQL `LIKE`. |
| `page` | integer | `1` | `>= 1` | Invalid or non-numeric values become `1`. The returned page is clamped to the available range. |
| `per_page` | integer | `25` | `10`–`100` | Values outside the range are clamped. |
| `sort` | string | `newest` | `newest`, `oldest` | Sorts by `published_at`, then `cve_id`. Invalid values become `newest`. |

### Example

```bash
curl -s 'http://127.0.0.1:5000/api/cves?page=1&per_page=10&sort=newest'
```

### Response

```json
{
  "stats": {
    "reported_24h": 14,
    "critical_count": 2634,
    "high_count": 12347,
    "kev_active_count": 66,
    "total_cves": 31518
  },
  "severity_breakdown": {
    "CRITICAL": 2634,
    "HIGH": 12347,
    "MEDIUM": 13181,
    "LOW": 1738,
    "UNKNOWN": 1618
  },
  "daily_velocity": [
    {
      "date": "2026-11-23",
      "total": 381,
      "critical": 39,
      "high": 124,
      "medium": 183,
      "low": 33,
      "unknown": 2
    }
  ],
  "pagination": {
    "page": 1,
    "per_page": 10,
    "total": 31518,
    "pages": 3152,
    "sort": "newest"
  },
  "cves": [
    {
      "cve_id": "CVE-2026-138301",
      "description": "Assimp through 6.0.6 contains an integer overflow vulnerability...",
      "cvss_score": 6.8,
      "severity": "MEDIUM",
      "published_at": "2026-11-28T17:16:44.840",
      "is_kev": 0
    }
  ]
}
```

Field notes:

- `stats.reported_24h` counts CVEs with `published_at` inside the last 24 hours.
- `stats.critical_count`, `stats.high_count`, and `stats.kev_active_count` are totals across the whole local database, not the 24-hour window.
- `daily_velocity` always contains seven entries, oldest first, ending with today. Missing days are filled with zeroes. The example above is abbreviated to one day.
- `severity_breakdown` is computed from the stored severity, falling back to CVSS score bands when severity is empty.
- `cves[].published_at` is stored as an NVD timestamp string without a timezone suffix.

This endpoint returns `200` for valid or invalid query values; database errors can still produce a `500`.

## POST /api/analyze

Runs one chat completion. If the input looks like a dependency manifest, the server parses pinned packages and queries OSV before calling the model. Local CVE context is added when `cve` is supplied.

### Request body

| Field | Type | Required | Limits | Notes |
| --- | --- | --- | --- | --- |
| `user_input` | string | yes | 30,000 characters | The message or pasted file content. |
| `model` | string | no | Must be a supported model ID | Defaults to `LLM_MODEL`, then to `hy4`. |
| `session_id` | string | no | 8–64 characters, `[A-Za-z0-9-]` | Invalid or missing values generate a new UUID. |
| `manifest_name` | string | no | Truncated to 200 characters | Used to decide whether to parse JSON or requirements-style input. |
| `cve` | string | no | `CVE-YYYY-NNNN` | If the CVE exists locally, its record is added to the prompt context. |
| `history` | array | no | Last 8 items | Each item must have role `user` or `assistant` and string content; content is truncated to 4,000 characters. |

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

Models `gemini-flash-latest` and `gemini-flash-lite-latest` use `GEMINI_BASE_URL` and `GEMINI_API_KEY`. All other models use `LLM_BASE_URL` and `LLM_API_KEY`. Missing provider configuration returns a `502`, not a silent fallback to another provider.

Manifest parsing:

- Input starting with `{` or named `package.json` is parsed as npm JSON. Only `dependencies`, `devDependencies`, and `optionalDependencies` are read.
- Other input is parsed as `requirements.txt`. Only lines of the form `package==version` are accepted.
- For npm entries, a full `x.y.z` version is queried directly. An optional `~`, `^`, or `=` prefix is stripped and treated as that version. Ranges such as `>=2`, `1.x`, `*`, and `latest` are skipped.
- For requirements entries, the text after `==` is passed to OSV as-is.
- At most 25 packages are queried; OSV details are fetched for at most 12 advisories.

### Example request

```bash
curl -s -X POST 'http://127.0.0.1:5000/api/analyze' \
  -H 'Content-Type: application/json' \
  -d '{
    "user_input": "{\"dependencies\":{\"lodash\":\"4.17.20\"}}",
    "manifest_name": "package.json",
    "model": "hy4",
    "session_id": "922801e7-1042-40e0-b07f-3406e4ae2758",
    "history": []
  }'
```

### Success response

```json
{
  "model_used": "hy4",
  "report": "## Findings\n\n- lodash 4.17.20 is affected by CVE-2021-23337...",
  "session_id": "922801e7-1042-40e0-b07f-3406e4ae2758"
}
```

The turn is persisted to `chat_sessions` and `chat_messages` before the response is returned.

### Errors

| Status | Body | Cause |
| --- | --- | --- |
| `400` | `{"error": "user_input is required"}` | Missing or empty input. |
| `400` | `{"error": "user_input exceeds 30000 characters"}` | Input over the size limit. |
| `400` | `{"error": "unsupported model"}` | Model not in the supported list. |
| `502` | `{"error": "LLM request failed: <Type>: <message>"}` | Provider request failed, timed out, or is not configured. |

## Chat sessions

Session IDs must match `^[A-Za-z0-9-]{8,64}$`.

### GET /api/chat/sessions

Returns at most 20 sessions, newest `updated_at` first.

```json
{
  "sessions": [
    {
      "id": "922801e7-1042-40e0-b07f-3406e4ae2758",
      "title": "hi",
      "model": "Qwen3.8-Flash-Next",
      "updated_at": "2026-11-29T12:57:17.000+00:00"
    }
  ]
}
```

The title is the first line of the first user message, truncated to 80 characters, optionally prefixed with the CVE ID. It is not an LLM-generated summary.

### GET /api/chat/sessions/<session_id>

Returns the session metadata and all messages in insertion order.

```json
{
  "session": {
    "id": "922801e7-1042-40e0-b07f-3406e4ae2758",
    "title": "hi",
    "model": "Qwen3.8-Flash-Next",
    "created_at": "2026-11-29T12:57:17.000+00:00",
    "updated_at": "2026-11-29T12:57:17.000+00:00"
  },
  "messages": [
    {
      "role": "user",
      "content": "hi",
      "model": "Qwen3.8-Flash-Next",
      "created_at": "2026-11-29T12:57:17.000+00:00"
    },
    {
      "role": "assistant",
      "content": "Hello. How can I help?",
      "model": "Qwen3.8-Flash-Next",
      "created_at": "2026-11-29T12:57:17.000+00:00"
    }
  ]
}
```

Errors:

| Status | Body | Cause |
| --- | --- | --- |
| `400` | `{"error": "invalid session id"}` | ID does not match the allowed pattern. |
| `404` | `{"error": "session not found"}` | No session with that ID. |

### DELETE /api/chat/sessions/<session_id>

Deletes the session and its messages.

```json
{"ok": true}
```

Errors:

| Status | Body | Cause |
| --- | --- | --- |
| `400` | `{"error": "invalid session id"}` | ID does not match the allowed pattern. |
| `404` | `{"error": "session not found"}` | No session with that ID. |

### DELETE /api/chat/sessions

Deletes every session and every message.

```json
{"ok": true}
```

## GET /health

Returns service status and the last successful sync watermark.

```json
{
  "status": "ok",
  "active_model": "hy4",
  "last_synced_at": "2026-11-28T17:25:06.000+00:00",
  "cve_count": 31518,
  "kev_count": 1808
}
```

`last_synced_at` is `PENDING` before the first successful sync. `active_model` is the configured `LLM_MODEL`, or `hy4` when unset.

## HTML routes

| Method | Path | Response |
| --- | --- | --- |
| `GET` | `/` | Landing page with live CVE and KEV counters. |
| `GET` | `/dashboard` | Dashboard page. Data is loaded from `/api/cves`. |
| `GET` | `/cve/<cve_id>` | CVE detail page. Returns a styled `404` page for malformed or unknown IDs. |
| `GET` | `/chatbot` | Chat page. Optional `?cve=CVE-YYYY-NNNN` adds CVE context. |

The HTML routes return `text/html`; the API routes return `application/json`.
