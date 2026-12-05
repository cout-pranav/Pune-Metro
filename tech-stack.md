# Tech Stack — Sahabhag AI

> This document chooses the technologies for the product described in [`project-scope.md`](project-scope.md).
> The MVP feature cut is in [`mvp.md`](mvp.md). Build steps are in [`implementation-plan-application.md`](implementation-plan-application.md) and [`implementation-plan-agent.md`](implementation-plan-agent.md).

**Legend:** ✅ **Chosen** (decided by the team) · 🟡 **Proposed** (fills a gap; confirm or replace) · 🔬 **Verify** (must be validated in a spike before relying on it)

---

## 1. Summary

| Layer | Technology | Status |
|---|---|---|
| Language (frontend) | JavaScript (ES2022+, JSX) | ✅ |
| Build tool | Vite | ✅ |
| UI framework | React | ✅ |
| Component library | shadcn/ui (default style, JavaScript mode) | ✅ |
| Styling | Tailwind CSS | ✅ |
| Routing | React Router | ✅ |
| Server state / data fetching | TanStack Query | ✅ |
| HTTP client | Axios | ✅ |
| Tables (list view, admin) | TanStack Table | ✅ |
| Map | Leaflet + React Leaflet + OpenStreetMap tiles | ✅ |
| Map pin clustering | Leaflet.markercluster (React wrapper) | 🟡 |
| i18n | react-i18next (Marathi locale first) | 🟡 |
| Backend | Python + FastAPI | ✅ |
| Database | PostgreSQL + PostGIS on Cloud SQL | ✅ |
| ORM | None at first; SQLAlchemy 2 + GeoAlchemy2 if needed later | ✅ / 🟡 |
| AI agent framework | Google ADK (Agent Development Kit, Python) | ✅ |
| Reasoning LLM for agents | Gemini (via ADK) | 🟡 |
| Speech-to-text (Phase 1) | Gemma, audio-capable model | ✅ 🔬 |
| Speech-to-text (later) | Gemini Live API | ✅ (later) |
| Geocoding | Nominatim (OpenStreetMap) plus a curated Pune area lookup | 🟡 |
| Frontend unit / component tests | React Testing Library + Vitest | ✅ / 🟡 |
| Backend tests | pytest | ✅ |
| End-to-end tests | pytest + Playwright (`pytest-playwright`) | ✅ |
| Containerization | Docker (multi-stage) | ✅ |
| Hosting | Google Cloud Run, with FastAPI serving the built React app | ✅ |
| Scheduled data agent runs | Cloud Run Jobs + Cloud Scheduler | 🟡 |
| Secrets | Google Secret Manager | 🟡 |

---

## 2. Architecture Overview

```mermaid
flowchart LR
    subgraph Browser
      UI[React SPA<br/>shadcn/ui + Tailwind<br/>React Router, TanStack Query/Table<br/>Leaflet map]
    end

    subgraph CR[Cloud Run service - single container]
      API[FastAPI<br/>REST API + serves SPA static build]
      QA[ADK Query Agent<br/>NL to filters, ranking]
      STT[Speech-to-Text adapter<br/>Gemma now, Gemini Live later]
    end

    subgraph Jobs[Cloud Run Job - scheduled]
      DA[ADK Data Agent<br/>collect, extract, geocode, dedupe]
    end

    DB[(Cloud SQL<br/>PostgreSQL + PostGIS)]
    OSM[OpenStreetMap tiles]
    SRC[Public web sources / APIs]

    UI -- Axios / JSON --> API
    UI -- tiles --> OSM
    API --> QA
    API --> STT
    API --> DB
    SRC --> DA --> DB
```

- **One deployable app:** FastAPI serves both the `/api/*` routes and the static React build. Unknown non-API paths fall back to `index.html` so that React Router's client-side routes work.
- **The data agent runs separately** as a scheduled Cloud Run Job, so scraping never slows down user requests.
- **The speech-to-text adapter** sits behind one interface, so moving from Gemma to Gemini Live does not change the frontend contract.

---

## 3. Frontend

### 3.1 Core
| Tech | Purpose | Notes |
|---|---|---|
| **React** | UI library | Function components and hooks |
| **Vite** | Dev server and bundler | Fast HMR; the production build is copied into the backend container |
| **JavaScript** | Language | Team choice. Use JSDoc on API helpers where types help |
| **React Router** | Client-side routing | Routes such as `/` (map), `/list`, `/community/:id`, `/saved`, `/admin` |

### 3.2 UI & Styling
| Tech | Purpose | Notes |
|---|---|---|
| **shadcn/ui** | Accessible component primitives (Button, Dialog, Sheet, Card, Badge, Toggle, Command, Table, Toast…) | Use the default style. Set `"tsx": false` in `components.json` so the CLI generates `.jsx` components |
| **Tailwind CSS** | Utility-first styling | Mobile-first breakpoints; theme tokens through CSS variables (shadcn convention) |
| **Devanagari font** | Marathi rendering | 🟡 For example *Noto Sans Devanagari* or *Mukta*, loaded with `font-display: swap` |
| **lucide-react** | Icons | shadcn's default icon set; category icons for map pins |

### 3.3 Data & State
| Tech | Purpose | Notes |
|---|---|---|
| **Axios** | HTTP client | One shared instance (`baseURL: /api`), interceptors for auth token and error normalization |
| **TanStack Query** | Server state, caching, retries | Query keys per filter set, e.g. `['listings', {categories, area, day}]`; mutations for favourites |
| **TanStack Table** | Headless tables | Used in the **List view** (MazePune-style Map/List toggle) and the admin moderation screen; sorting and filtering |
| Local UI state | React state / context | Selected interests and language. Anonymous users' interests are kept in `localStorage` |

### 3.4 Map
| Tech | Purpose | Notes |
|---|---|---|
| **Leaflet** | Map engine | Lightweight, mobile-friendly |
| **React Leaflet** | React bindings | `MapContainer`, `TileLayer`, `Marker`, `Popup`. Use the `useMap()` hook to call `map.flyTo()` / `flyToBounds()` for AI results |
| **OpenStreetMap tiles** | Base map | Show the required © OpenStreetMap attribution. 🟡 For production traffic, consider a tile provider with a free tier, because OSM's public tile servers have a usage policy that does not allow heavy use |
| **Leaflet.markercluster** | Pin clustering | 🟡 Via a React Leaflet wrapper |
| Pune bounds | Geofence in the UI | `maxBounds` limits the map to the Pune + PCMC region |

### 3.5 Multilingual (i18n)
| Tech | Purpose | Notes |
|---|---|---|
| **react-i18next** 🟡 | UI string translation | Locale files `mr.json` (launch), `en.json` and `hi.json` (later). No hard-coded UI strings |

### 3.6 Voice Capture (browser side)
| Tech | Purpose | Notes |
|---|---|---|
| **MediaRecorder / Web Audio API** | Record microphone audio | Push-to-talk. Ask permission, show a listening indicator, then send the audio to `/api/voice/transcribe` |
| Audio format | Upload format | 🔬 Confirm what the chosen STT model accepts (for example 16 kHz mono PCM/WAV). Convert in the browser or on the backend |

---

## 4. Backend

| Tech | Purpose | Notes |
|---|---|---|
| **Python 3.12+** 🟡 | Language | Shared by the API, the agents and the tests |
| **FastAPI** | REST API and static file serving | Async endpoints, Pydantic validation, auto-generated OpenAPI docs at `/docs` |
| **Uvicorn** | ASGI server | Runs inside the container |
| **Pydantic** | Request and response schemas | Also used for the agent's structured extraction output |
| **psycopg 3 (async)** 🟡 | Postgres driver | Raw or parameterized SQL for the MVP, as no ORM is used yet |
| **SQLAlchemy 2 + GeoAlchemy2** | ORM | **Only if needed later**, for example when the schema grows (users, favourites, moderation) |
| **Alembic** 🟡 | Schema migrations | Adopt with the ORM; plain SQL migration files before that |
| **httpx** 🟡 | Outbound HTTP | Geocoding and source APIs |

### Indicative API surface
| Method & Path | Purpose |
|---|---|
| `GET /api/categories` | Interest categories with localized labels |
| `GET /api/listings?categories=&area=&day=&bbox=&accessible=` | Filtered listings for the map and list |
| `GET /api/listings/{id}` | Listing detail |
| `POST /api/search` | Natural-language query → ADK query agent → structured filters, results and map target |
| `POST /api/voice/transcribe` | Audio → text (STT adapter), then optionally runs a search |
| `POST/DELETE /api/me/favourites` | Optional login: saved communities |
| `GET/PATCH /api/admin/listings` | Moderation queue |
| `GET /api/health` | Cloud Run health check |

---

## 5. Database

| Tech | Purpose | Notes |
|---|---|---|
| **PostgreSQL** (Cloud SQL) | Main data store | Managed backups. Cloud Run connects through the Cloud SQL connector or a Unix socket |
| **PostGIS** extension | Geo queries | `geography(Point)` column on listings; `ST_DWithin` for "My Area", `ST_Within` for the Pune + PCMC geofence polygon, GiST index |
| Full-text / trigram 🟡 | Fuzzy text matching | `pg_trgm` for listing-title de-duplication and fuzzy search |

Local development uses the `postgis/postgis` Docker image so it matches production.

> 💰 Cloud SQL has no permanent free tier. For the hackathon, use the smallest shared-core instance and stop it when idle.

---

## 6. AI Layer

### 6.1 Google ADK (Agent Development Kit)
| Agent | Runs in | Responsibility |
|---|---|---|
| **Query Agent** | The FastAPI service (in-process) | Turns a Marathi (later English or Hindi) query into structured filters: categories, area, day or time, accessibility, cost. Calls tools such as `search_listings(...)` and `resolve_area(...)`, ranks results, writes a short Marathi summary, and returns the map target (point or bounds) |
| **Data Agent** | Cloud Run Job (scheduled) | Collects pages from approved sources, extracts structured listings (Pydantic schema), categorizes them, geocodes them, applies the geofence, de-duplicates, scores confidence and upserts to Postgres |

- ADK agents are Python code. Plain Python functions with type hints and docstrings become tools when passed in an agent's `tools` list.
- ADK has a `adk web` dev UI for local debugging and an `adk deploy cloud_run` command. We **embed** the query agent in our own FastAPI app instead, to keep one service.
- Detailed agent design: [`implementation-plan-agent.md`](implementation-plan-agent.md).

### 6.2 LLM for the agents 🟡
- **Gemini** (through ADK's native Google model support) for query understanding and data extraction. A fast, low-cost model tier is enough. The exact model ID will be picked at implementation time, after checking with Context7 and current docs.
- Access is through **Vertex AI** (fits the Cloud Run deployment and its service account) or a **Gemini API key** for quick local development.

### 6.3 Speech-to-Text
| Phase | Model | Notes |
|---|---|---|
| **Phase 1 (MVP)** | **Gemma, audio-capable** | Gemma 4 **E2B / E4B / 12B Unified** (and Gemma 3n) support audio input and automatic speech recognition (ASR). E4B is a reasonable starting point for quality versus cost. They accept a prompt such as *"Transcribe the following speech segment in Marathi into Marathi text."* |
| **Later** | **Gemini Live API** | Real-time, streaming, low-latency transcription over WebSockets (Google currently lists a dedicated `…-transcribe-live` model). Enables live captions and conversational voice |

🔬 **Verification spike (do first):**
1. **Marathi ASR quality.** Gemma is trained on 140+ languages, but its docs do not list Marathi as an officially supported ASR language. Test it on recorded samples: different accents, background noise, mixed Marathi and English.
2. **Hosting Gemma.** Choose one: a managed endpoint (Vertex AI Model Garden, or the Gemini API if it serves the chosen Gemma variant) or self-hosting on Cloud Run with GPU (vLLM or Ollama). Managed is preferred for the hackathon because cold starts and GPU cost are risks.
3. **Fallback.** If Gemma's Marathi accuracy is not good enough, move Gemini (batch audio input, or Live) forward. The STT adapter interface keeps this swap cheap.

### 6.4 Geocoding 🟡
- A **curated Pune area/landmark table** (Kothrud, Baner, Hinjewadi… with centroids and polygons) is checked first. It is fast and handles informal addresses.
- **Nominatim (OSM)** is the fallback for full addresses. Follow its usage policy (≤1 request/sec, a proper User-Agent, cache results). Calls come only from the data agent, never from users' requests.

---

## 7. Testing

| Level | Tools | Scope |
|---|---|---|
| Frontend unit / component | **React Testing Library** + **Vitest** 🟡 (Vite-native runner) + jsdom | Components: interest chips, filter panel, listing card, Map/List toggle. Hooks wrapping TanStack Query. Axios mocked (for example with MSW 🟡) |
| Backend unit / API | **pytest** + FastAPI `TestClient` / httpx | Endpoints, query building, geofence checks, STT adapter (mocked) |
| Agent | **pytest** | Tool functions tested directly. Extraction tested against saved HTML fixtures. LLM calls mocked in CI; a small "live" suite runs manually |
| **End-to-end** | **pytest + Playwright** (`pytest-playwright`, `page` fixture) | Full browser flows against the containerized app and a seeded PostGIS DB: select interest → pins appear → open card → registration link; text search → map flies; voice flow with a pre-recorded audio file; Marathi UI renders |

Run with `pytest` (backend, agent, E2E) and `npm test` (frontend). Install the browsers once with `playwright install`.

---

## 8. Deployment & DevOps

| Tech | Purpose | Notes |
|---|---|---|
| **Docker** (multi-stage) | Build image | Stage 1: `node` image runs `npm ci && npm run build` (Vite). Stage 2: `python:3.12-slim` installs backend deps, copies `dist/` into the FastAPI static folder, and runs `uvicorn` |
| **Google Cloud Run** | Hosting | One service (API + SPA + query agent). Scales to zero, so cost stays low. 🟡 Set `min-instances=1` during the demo to avoid cold starts |
| **Cloud Run Jobs + Cloud Scheduler** 🟡 | Data agent | Same image, different entrypoint (e.g. `python -m agent.run`), run on a schedule |
| **Artifact Registry** | Image storage | Built with Cloud Build or `gcloud run deploy --source` |
| **Secret Manager** 🟡 | Secrets | Model keys and DB credentials, mounted as env vars |
| **docker-compose** 🟡 | Local dev | `app` + `postgis` containers |
| **GitHub Actions** 🟡 | CI | Lint → unit tests → build image → E2E → deploy |

Region 🟡: `asia-south1` (Mumbai), close to Pune users. Model availability in the region needs to be checked.

---

## 9. Not Yet Decided

| Item | Options | Decide in |
|---|---|---|
| Optional login provider | Firebase Auth / Google Identity Platform (Google + phone OTP) vs. a simple magic link | `mvp.md` (login is *Should*, not *Must*) |
| Gemma hosting | Vertex AI Model Garden vs. Cloud Run GPU self-host vs. Gemini API | STT spike (§6.3) |
| Exact Gemini / Gemma model IDs | Check current docs at build time | Implementation plans |
| Scraping toolkit | httpx + BeautifulSoup / selectolax for static pages; Playwright for JS-heavy pages | `implementation-plan-agent.md` |
| Production tile provider | OSM public tiles (demo) vs. a hosted tile service | Post-hackathon |
| Analytics / monitoring | Cloud Logging + Error Reporting (built-in) vs. Sentry | Post-hackathon |

---

## 10. Versions

Pin exact versions in `package.json`, `package-lock.json` and `requirements.txt` / `pyproject.toml` when the project is scaffolded. Before scaffolding, check the current major versions and setup steps of each library through **Context7** (React, React Router, Tailwind, shadcn/ui, TanStack, React Leaflet, FastAPI, Google ADK, Playwright). APIs such as Tailwind's config format and React Router's data APIs change between major versions.
