# Sahayika

## What This Is
Sahayika is an AI-assisted workflow tool for ANM (Auxiliary Nurse Midwife) and ASHA (Accredited Social Health Activist) health workers in Bihar. It helps ANMs extract child vaccination card records and enter them into U-WIN (via a Chrome extension with a human-in-the-loop submit guardrail), and helps ASHAs track due/missed vaccines, draft SMS follow-ups, and track incentive summaries.

## Core Value
Reduce the time and errors from a paper vaccination card to a verified, saved U-WIN entry while keeping humans in full control of submissions, patient merges, and messages.

## Constraints & Guardrails
- **Human-in-the-loop:** No submit, send-SMS, or patient-merge tools for any AI agent.
- **Privacy & Security:** Never read or store U-WIN passwords or OTPs. Mask names and phone numbers in logs. Fake data only in repo and demos. Live U-WIN disabled by default.
- **Rules in Code:** Vaccination due dates (from DOB) and missing-dose flags are deterministic Python rules, not AI guesses.
- **Simple & Explainable:** FDE-style student project; every line must be easy to explain.
- **Zero-Cost Stack:** React, FastAPI + Pydantic, PostgreSQL (Neon / local Docker), Gemini API, RapidFuzz + indic-transliteration, Google Sheets API, mock SMS, Docker, GitHub Actions, Render.
- **RAG Deferred:** Tool calling is required; RAG is deferred per professor/project decision.

## Key Decisions
| Decision | Rationale | Outcome |
| --- | --- | --- |
| Start Phase 1 with SQLite/Postgres-compatible SQLAlchemy + Docker Postgres | Allows zero-friction local dev and seamless switch to Neon PostgreSQL via `DATABASE_URL` | Pending |
| JWT phone + password auth for Sahayika backend | Simple, stateless, zero-cost role-based access (`anm`, `asha`) | Pending |
| Defer RAG; prioritize ReAct tool calling & guardrails | Matches professor guidance ("do not add vector DB just to claim RAG") | Confirmed |
