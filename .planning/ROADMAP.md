# Roadmap: Sahayika

## Phases
- [x] **Phase 1: Foundation, Login, CI & Deploy** — Repo layout, `/health`, tests, Dockerfile, CI, Render config, ANM/ASHA login & roles.
- [ ] **Phase 2: Mock U-WIN & Extension Mascot** — Mock U-WIN site with fake patients, Chrome extension (MV3 + TS) with floating mascot, search by name.
- [ ] **Phase 3: Card Extraction, Review, DB & Sheets** — Card photo upload, Gemini extraction, review UI, PostgreSQL persistence, Google Sheets sync, initial evals.
- [ ] **Phase 4: Name Matching, Form Filling & Queue** — RapidFuzz + indic-transliteration + `pg_trgm` matching, extension form-fill & read-back, record queue.
- [ ] **Phase 5: Agents, Dispatcher, Guardrails & Traces** — Orchestrator, sub-agents, 4-step ReAct, dispatcher, single-agent baseline, observability, 50+ evals in `evals/report.md`.
- [ ] **Phase 6: ASHA Portal** — Family-scoped due lists (deterministic rules), SMS draft approval (mock sender), visit marking, payment summary + ANM verification.

## Phase 1 Details
- **Goal:** Working, tested, containerised full-stack foundation with ANM and ASHA role-based login.
- **Plans:**
  - `01-01-PLAN.md`: Scaffold repo, backend (`/health`, auth, masked logging, Alembic, seed, tests), React login UI, Docker, GitHub Actions CI, and Render blueprint.
