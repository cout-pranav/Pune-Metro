# Execution Order — Sahabhag AI (सहभाग AI)

> **Purpose:** High-level build order connecting [`implementation-plan-agent.md`](implementation-plan-agent.md) and [`implementation-plan-application.md`](implementation-plan-application.md). All detailed specs, schemas, and rules live in those two plans and [`GEMINI.md`](GEMINI.md) — do not duplicate them here.

```mermaid
flowchart LR
    S1["Stage 1: Agent Workflow<br/>(Agent Phase A: A1–A13)"] --> S2["Stage 2: Basic App Setup<br/>(App Phase 0: P0.1–P0.9)"]
    S2 --> S3["Stage 3: Connect Both<br/>(listings.json ↔ API ↔ Map)"]
    S3 --> S4["Stage 4: Iterative Loop<br/>(Agent → App → Verify)"]
    S4 --> S5["Stage 5: Enhancements<br/>(Post-MVP Phases)"]
```

## Build Stages
1. **Stage 1 — Agent Workflow First:** Run [`prompt-agent.md`](prompt-agent.md) (`A1`–`A13`) → produces `data/listings.json` (`≥ 30` Pune + PCMC listings across all 5 categories).
2. **Stage 2 — Basic App Setup:** Run [`prompt-application.md`](prompt-application.md) (`P0.1`–`P0.9`) → FastAPI backend + JS-only React/Marathi frontend skeleton.
3. **Stage 3 — Connect Both:** Wire `data/listings.json` → `/api/listings` → Leaflet Pune map (`MapView.jsx`) and verify pins + registration links end-to-end.
4. **Stage 4 — Iterative Vertical Slices (Agent → App → Verify):**
   - **Iteration 1:** Margdarshak query agent & `/api/search` (`P1.5`–`P1.6`) → full Marathi map UI (`P1.7`–`P1.24`) → SPA fallback + Cloud Run deploy (`P2.1`–`P2.7`).
   - **Iteration 2:** Voice STT (`P3.1`–`P3.11`) + "My Area" geolocation (`P4.1`–`P4.4`) → redeploy & demo check (`P5.1`–`P5.2`).
   - **Iteration 3:** Agent PostGIS, Nominatim, Cloud Run Job, Evals/Rakshak (`Agent Phases B–E`) + App Map/List view, PostGIS repo, Vitest/Playwright CI (`App Phases 6, 7, 9`).
5. **Stage 5 — Later Enhancements:** Auth/Favourites (`App Phase 8`), `en`/`hi` locales (`App Phase 10`), Suggest a Community & `/admin` (`App Phase 11`), extra source adapters (`Agent Phase F`), Gemini Live & hardening (`App Phases 12–13`).

## Verification Commands
```powershell
pytest tests/agent -q                  # Agent unit tests (mocked LLM)
python -m agent.run                    # Generate/refresh data/listings.json
pytest tests/backend -q                # Backend unit tests (mocked LLM)
pytest tests/agent/evals -m eval -q    # Live-model evals (manual)
```
