# MVP Plan — Sahabhag AI (2-Hour Hackathon Build)

> **What** and **why**: [`project-scope.md`](project-scope.md) · **With what**: [`tech-stack.md`](tech-stack.md)
> **How (step by step)**: [`implementation-plan-application.md`](implementation-plan-application.md) · [`implementation-plan-agent.md`](implementation-plan-agent.md)

## 1. Principles

- **Total build time: 2 hours.** Everything below fits one 2-hour clock.
- **The app works at every checkpoint.** Each MVP leaves something demoable, and a live Cloud Run version exists from 1:25 onward.
- **If it's not in the demo script, cut it.** Anything else goes to the [backlog](#7-post-hackathon-backlog).
- **Marathi first.** All UI text comes from `mr.json` and nothing is hard-coded. Pune + PCMC only. Every listing links to its **official registration page**.
- **Fallback first.** Every risky step has a planned plan B (see each MVP).

---

## 2. Pre-Hackathon Checklist (before the clock starts)

| ✔ | Item |
|---|---|
| ☐ | GCP project with billing; **Cloud Run, Artifact Registry, Cloud Build** APIs enabled; `gcloud auth login` and `gcloud config set project …` done |
| ☐ | Gemini API key (or Vertex AI access) tested with one call |
| ☐ | 🔬 Gemma audio access confirmed (hosted endpoint, or a model ID that accepts audio). If not, plan for Gemini audio from the start |
| ☐ | Node LTS and Python 3.12 installed; `npm` and `pip`/`uv` working |
| ☐ | **5–10 public source URLs** of Pune communities chosen and checked against robots.txt and terms of service |
| ☐ | **Pune area table** ready: about 25 areas (Kothrud, Baner, Aundh, Hinjewadi, Wakad, Viman Nagar, Koregaon Park, Shivajinagar, Deccan, Hadapsar, Kharadi, Katraj, Pimpri, Chinchwad, Nigdi…), each with Marathi name, English name, lat and lng |
| ☐ | Pune + PCMC **bounding box** noted for the geofence |
| ☐ | 2–3 **recorded Marathi voice clips** (e.g. *"कोथरूडमध्ये रविवारी सकाळी धावण्याचा ग्रुप"* — "a running group in Kothrud on Sunday morning") |
| ☐ | Marathi strings for the UI drafted (title, chips, buttons, empty and error states) |

---

## 3. Timeline Overview

| Time | MVP | Outcome at checkpoint |
|---|---|---|
| **0:00 – 0:25** | **MVP 0 — Scaffold + Data Agent-Lite** | Frontend and backend skeletons run locally; `data/listings.json` holds 30+ real Pune listings |
| **0:25 – 1:05** | **MVP 1 — Website (no voice)** | Marathi map app: chips, pins, detail cards, AI text search with map fly-to |
| **1:05 – 1:25** | **Deploy checkpoint** | 🚀 MVP 1 is live on Cloud Run |
| **1:25 – 1:45** | **MVP 2 — Voice Command** | Speak in Marathi → transcript → same AI search → map flies |
| **1:45 – 1:55** | **MVP 3 (stretch) — "My Area"** | Button centres the map on the user; nearest listings first |
| **1:55 – 2:00** | **Redeploy + demo check** | 🚀 Final version live; demo run through on a phone |

```mermaid
gantt
    title Sahabhag AI — 2-hour build
    dateFormat HH:mm
    axisFormat %H:%M
    section Build
    MVP 0 Scaffold + agent-lite   :m0, 00:00, 25m
    MVP 1 Website (no voice)      :m1, after m0, 40m
    Deploy checkpoint             :crit, d1, after m1, 20m
    MVP 2 Voice command           :m2, after d1, 20m
    MVP 3 My Area (stretch)       :m3, after m2, 10m
    Redeploy + demo check         :crit, d2, after m3, 5m
```

---

## 4. MVPs

### MVP 0 — Scaffold + Data Agent-Lite (0:00 – 0:25)

**Goal:** a runnable project skeleton and real Pune data in one JSON file.

| | |
|---|---|
| **In scope** | **Frontend:** Vite + React (JavaScript) + Tailwind + shadcn/ui (`"tsx": false`); add the Button, Badge, Input, Sheet and Card components. **Backend:** FastAPI app with `/api/health`. **Agent-lite:** an ADK/Gemini script (`agent/extract.py`) that fetches the 5–10 chosen pages, extracts listings into a Pydantic schema, assigns one of 5 categories, maps `area` → lat/lng from the area table, drops anything outside the Pune bounding box, and writes `data/listings.json` |
| **Explicitly cut** | Crawling, Nominatim, de-duplication beyond title + area, scheduling, database |
| **Listing fields** | `id, title, category, description, area, lat, lng, schedule, cost, accessibility_tags, registration_url, source_url` (a subset of `project-scope.md` §10.2) |
| **Fallback (behind at 0:20)** | Stop the agent. Hand-write the remaining listings into `listings.json` with Gemini's help in the chat |

**Acceptance**
- [ ] `npm run dev` and `uvicorn` both start
- [ ] `listings.json` has **30 or more** listings across **5 categories**, each with a `registration_url` and coordinates inside Pune

---

### MVP 1 — Website Without Voice (0:25 – 1:05)

**Goal:** a citizen opens the site in Marathi, picks interests or types a Marathi query, and the map flies to matching communities with official registration links.

| | |
|---|---|
| **Frontend** | `react-i18next` with `mr.json`. A header with the name and tagline. **Interest chips** (reading, running, cycling, gardens and nature, civic volunteering). **Leaflet + OSM** map limited to Pune (`maxBounds`), with a coloured pin per category. Clicking a pin opens a **detail Sheet/Card** (title, description, area, schedule, cost, accessibility tags, **"नोंदणी करा" (Register) → official link**, source). A **search bar** for Marathi text. A `useMap()` helper calls `flyTo` (one result) or `flyToBounds` (many). TanStack Query + Axios for API calls. A React Router route `/` (plus `/community/:id` if time allows) |
| **Backend** | `GET /api/categories` (Marathi labels), `GET /api/listings?categories=` (reads the JSON into memory at startup), `POST /api/search {query}` → **ADK query agent** with one tool, `filter_listings(categories, area, day, free_only, accessible)`. The agent returns `{results, summary_mr, map_target}` |
| **Explicitly cut** | Pin clustering, List view, advanced filters, login, English and Hindi |
| **Fallback (behind at 0:55)** | Replace the ADK agent with **one Gemini structured-output call** (query → filters JSON), then filter in Python. The UI stays the same |

**Acceptance**
- [ ] All visible UI text is in Marathi (from `mr.json`)
- [ ] Selecting a chip shows only that category's pins
- [ ] Clicking a pin opens the card, and the registration link opens the official page in a new tab
- [ ] Typing *"बाणेरमध्ये वाचन गट"* ("a reading group in Baner") returns matching listings, the **map flies** to them, and a short Marathi summary appears
- [ ] Layout works at mobile width

---

### Deploy Checkpoint (1:05 – 1:25)

**Goal:** a live, shareable URL before any further risk is taken.

| | |
|---|---|
| **Dockerfile** | Multi-stage. Stage 1 `node`: `npm ci && npm run build`. Stage 2 `python:3.12-slim`: install backend dependencies, copy `dist/` and `data/listings.json` in, run `uvicorn` on `$PORT` |
| **FastAPI** | Mounts the static `dist/`. Every non-`/api` path returns `index.html` so React Router routes work |
| **Cloud Run** | `gcloud run deploy sahabhag --source . --region asia-south1 --allow-unauthenticated --set-env-vars …` (API key passed as an env var or through Secret Manager if it's ready) |
| **Fallback** | If the build fails, demo from localhost and retry the deploy during the 1:55 slot |

**Acceptance**
- [ ] The Cloud Run URL loads on a phone, and chip filtering plus text search work there

---

### MVP 2 — Voice Command (1:25 – 1:45)

**Goal:** the user speaks in Marathi and the app selects interests and searches by itself (`project-scope.md` feature 3).

| | |
|---|---|
| **Frontend** | A 🎤 mic button. `MediaRecorder` captures audio (push-to-talk) and shows a "listening…" and then a "processing…" state. The audio blob is sent to `/api/voice/transcribe`. The returned transcript fills the search box, so the user can see and edit it, and **automatically selects the matching chips** and runs the search |
| **Backend** | `POST /api/voice/transcribe` → an **STT adapter** (`transcribe(audio) -> text`) using **Gemma** (audio-capable model; prompt: *"Transcribe the following speech segment in Marathi into Marathi text."*). It returns `{transcript}`; the client then calls `/api/search` (or the server chains it) |
| **Explicitly cut** | Streaming or live captions (Gemini Live comes later), wake words, continuous listening |
| **Fallback (Gemma not working by 1:30)** | Change the adapter's implementation to **Gemini audio input** with the same interface and no frontend change. Last resort: demo with the pre-recorded clip or a typed query |

**Acceptance**
- [ ] Speaking a recorded test phrase produces a readable Marathi transcript
- [ ] The transcript selects the right chip(s), and the map flies to the results
- [ ] Denying microphone permission shows a friendly Marathi message, and typing still works

---

### MVP 3 (Stretch) — "My Area" (1:45 – 1:55)

**Only start this if MVP 2 is done. Otherwise skip it and move it to the backlog.**

| | |
|---|---|
| **Frontend** | A **"माझा परिसर" (My Area)** button (MazePune pattern). `navigator.geolocation` asks for consent, then the map flies to the user's location and draws a "you are here" marker |
| **Backend** | `GET /api/listings?near=lat,lng&radius_km=5` uses a **haversine** distance in Python and returns listings sorted by distance |
| **Fallback** | If permission is denied, the user picks their area from the area table |

**Acceptance**
- [ ] Clicking it shows the nearest listings first, and the map centres on the user (or the chosen area)

---

### Redeploy + Demo Check (1:55 – 2:00)
- [ ] `gcloud run deploy` again with MVP 2 (and 3)
- [ ] Run the full [demo script](#8-demo-script-3-min) once on a phone using the live URL

---

## 5. Hackathon Shortcuts vs. `tech-stack.md`

These are deliberate shortcuts to fit 2 hours. Each is fixed after the hackathon.

| Shortcut in 2-hour build | Target in `tech-stack.md` | Fix after the hackathon |
|---|---|---|
| `data/listings.json` baked into the image | Cloud SQL PostgreSQL + PostGIS | Migrate the JSON into PostGIS |
| Area table + bounding-box geofence | Nominatim + PostGIS `ST_Within` polygon | Full geocoding and polygon geofence |
| Agent-lite script run by hand | ADK data agent as a scheduled Cloud Run Job | Full agent + Cloud Scheduler |
| Haversine in Python | PostGIS `ST_DWithin` | Switch with the DB migration |
| No pin clustering | Leaflet.markercluster | Add clustering |
| No login | Optional login + favourites | Backlog item 3 |
| Minimal tests | Full RTL + pytest + Playwright suites | Write tests for each feature |

---

## 6. Minimal Testing (within the 2 hours)

| Test | Tool | When |
|---|---|---|
| `/api/listings` returns Pune-only listings with registration URLs | pytest | During MVP 1 (~3 min) |
| `/api/search` returns results + `map_target` for a fixed Marathi query (LLM mocked) | pytest | During MVP 1 (~3 min) |
| Smoke flow: load → chip → pins → card → registration link | pytest + Playwright | Only if time allows; otherwise a manual checklist on the deployed URL |

---

## 7. Post-Hackathon Backlog

Ordered by value. Each item is roughly a 2-hour slice.

1. **Map/List toggle + filters.** A TanStack Table List view plus filters for area, day, free/paid and accessibility, kept in URL query parameters.
2. **"My Area" with PostGIS**, if it wasn't built in the stretch slot.
3. **Optional login + favourites.** 🟡 Firebase Auth (Google sign-in), with FastAPI verifying the token. Adds a favourites table, a ♥ button and a `/saved` page.
4. **Full data agent.** More sources, Nominatim geocoding, de-duplication, confidence scores, and a Cloud Run Job on Cloud Scheduler.
5. **Cloud SQL + PostGIS** migration.
6. **Gemini Live** streaming voice.
7. **English, then Hindi** locales and a language switcher.
8. **Admin moderation** screen and **"Suggest a Community"**.
9. Full test suites and CI (GitHub Actions).

---

## 8. Demo Script (~3 min)

1. **Problem (20 s).** Pune's communities are hidden in WhatsApp and Instagram, and discovery tools are English-only.
2. **Open the live URL on a phone (15 s).** A Marathi interface and a map of Pune.
3. **Pick interests (20 s).** Tap the running and reading chips, and pins appear across the city.
4. **Type a query (30 s).** *"कोथरूडमध्ये रविवारी सकाळी धावण्याचा ग्रुप"* ("a running group in Kothrud on Sunday morning"). The map flies to Kothrud and a Marathi summary appears.
5. **Speak it (30 s).** Tap 🎤 and say the same query. The transcript appears, the chips are selected automatically, and the map flies.
6. **Open a card (20 s).** Session details and **official registration link**; tap it and the official page opens.
7. **My Area (15 s, if built).** Nearest communities to you.
8. **Roadmap (30 s).** Full data agent, PostGIS, login, English and Hindi, and the MazePune tie-up.

---

## 9. Risks Within the 2 Hours

| Risk | Fallback |
|---|---|
| Gemma doesn't handle Marathi speech well, or isn't reachable | Gemini audio behind the same STT adapter (decide by 1:30) |
| Sources block fetching, or extraction is slow | Hand-write the remaining listings into JSON (decide by 0:20) |
| ADK agent setup takes too long | One Gemini structured-output call (decide by 0:55) |
| Cloud Run build or deploy fails | Deploy checkpoint at 1:05 means there's already a live version; otherwise demo from localhost |
| Microphone blocked on the demo device or network | Pre-recorded clip or typed query |
| OSM tiles slow on venue Wi-Fi | Pre-load the map once before the demo; phone hotspot |
