# DOCUMENTATION_INDEX.md — Master Index of All Documents

**Project:** XClone-DSA · **Package version:** 1.0 · **Date:** 2026-11-20  
**Root:** `E:\College\DSA 2`

## How to use this index

| Need | Read |
|------|------|
| Start coding now | [`NEXT_TASK.md`](NEXT_TASK.md) |
| Understand current state | [`PROJECT_STATE.md`](PROJECT_STATE.md) |
| Understand the whole system | `docs/02_ARCHITECTURE/SYSTEM_ARCHITECTURE.md` |
| AI agent onboarding | [`AGENTS.md`](AGENTS.md) + [`AI_HANDOVER.md`](AI_HANDOVER.md) |
| Feature list | [`FEATURE_MATRIX.md`](FEATURE_MATRIX.md) |
| Build order | [`IMPLEMENTATION_PLAN.md`](IMPLEMENTATION_PLAN.md) |

---

## Root files

| # | File | Purpose |
|---|------|---------|
| 1 | `README.md` | Master overview, quick start, layout |
| 2 | `AGENTS.md` | AI agent entry point and hard rules |
| 3 | `PROJECT_STATE.md` | Verified current development state |
| 4 | `AI_HANDOVER.md` | Session-to-session handover record |
| 5 | `NEXT_TASK.md` | Single exact next task (TASK-001) |
| 6 | `CHANGELOG.md` | Versioned change history |
| 7 | `FEATURE_MATRIX.md` | Complete feature inventory + traceability |
| 8 | `IMPLEMENTATION_PLAN.md` | Phases 0–10 roadmap, milestones, dependencies |
| 9 | `DOCUMENTATION_INDEX.md` | This file |
| 10 | `DOCUMENTATION_AUDIT.md` | Validation report of this package |
| 11 | `UNIVERSAL_AI_PROMPT.md` | Init guide + universal/session prompts |
| 12 | `TEAM_WORK_DIVISION.md` | Role charters, task owners, parallel streams, kickoff agenda |
| 12b | `TEAM_WORK_DIVISION.docx` | Word export of #12 for sharing/printing |

---

## docs/01_PRODUCT

| File | Purpose |
|------|---------|
| `PRD.md` | Product requirements, vision, goals, success criteria |
| `BRD.md` | Academic/business context, stakeholders, constraints |
| `SRS.md` | FR-xxx / NFR-xxx testable requirements + traceability |
| `USER_FLOWS.md` | 10 user journeys with DSA tags |
| `USE_CASES.md` | UC-001…016 detailed use cases |
| `FEATURE_MATRIX.md` *(root)* | Feature inventory |
| `ACCEPTANCE_CRITERIA.md` | Given/When/Then per feature (AC-Fxx-y) |

## docs/02_ARCHITECTURE

| File | Purpose |
|------|---------|
| `SYSTEM_ARCHITECTURE.md` | Context/logical/deployment/runtime views + Mermaid |
| `COMPONENT_DESIGN.md` | Internal design: core_dsa, services, workers, clients |
| `DATA_FLOW.md` | DFD levels, write/read paths, caps, stores |
| `MODULE_SPECIFICATIONS.md` | Module APIs, invariants, dependency rules |
| `ADR.md` | ADR-001…015 architecture decisions |
| `INTEGRATIONS.md` | External (none) + internal integration contracts |

## docs/03_DATABASE

| File | Purpose |
|------|---------|
| `DATABASE_DESIGN.md` | SQLite schema design, principles, capacity |
| `ER_DIAGRAM.md` | Mermaid ER + graph/queue mappings |
| `DATA_DICTIONARY.md` | Field-level reference + snowflake + TraceEvent |
| `DATABASE_MIGRATIONS.md` | 001_init spec, seed/reset, backup/restore |

## docs/04_UI_UX

| File | Purpose |
|------|---------|
| `UI_UX_SPEC.md` | UX principles, IA, states, accessibility |
| `DESIGN_SYSTEM.md` | Colors, type, spacing, Tracer visual language |
| `SCREEN_SPECIFICATIONS.md` | S1–S9 app screens + T1–T2 Tracer |
| `COMPONENT_LIBRARY.md` | Flutter widgets + Tracer panes/draw APIs |

## docs/05_TECHNICAL

| File | Purpose |
|------|---------|
| `TECH_STACK.md` | Stack matrix, topology, version policy |
| `API_DOCUMENTATION.yaml` | OpenAPI 3.0 draft (REST + WS schema) |
| `SECURITY.md` | Threat model, authn/authz, secrets, validation |
| `CODING_STANDARDS.md` | Python/Dart/C++ style, git, DoD |
| `ENVIRONMENT_CONFIGURATION.md` | Tools, ports, BASE_URL matrix, env vars |
| `DEPENDENCY_REGISTER.md` | Python/system deps + rejected libs |

## docs/06_DEVELOPMENT

| File | Purpose |
|------|---------|
| `TASK_TRACKER.md` | TASK-001…014 status + dependencies + session log |
| `DEVELOPMENT_GUIDE.md` | Repo layout, dev loops, patterns, debugging |
| `GIT_WORKFLOW.md` | Branches, commits, .gitignore, releases |
| `FEATURE_STATUS.md` | Live status board (all PLANNED) |

## docs/07_TESTING

| File | Purpose |
|------|---------|
| `TEST_STRATEGY.md` | Pyramid, layers, policy, entry/exit |
| `TEST_CASES.md` | TC-* catalog mapped to FRs |
| `TEST_PLAN.md` | Schedule, regression commands, demo sign-off |
| `KNOWN_BUGS.md` | Defect log (empty + DOC-xxx notes) |
| `PERFORMANCE_REQUIREMENTS.md` | Latency/capacity/complexity targets |

## docs/08_DEPLOYMENT

| File | Purpose |
|------|---------|
| `BUILD_GUIDE.md` | Build commands per artifact |
| `DEPLOYMENT_GUIDE.md` | Local demo deployment + phone/web |
| `CI_CD_SPECIFICATION.md` | Optional CI; no CD |
| `MONITORING_AND_LOGGING.md` | Logs, metrics, Tracer-as-dashboard |
| `BACKUP_AND_RECOVERY.md` | x.db/uploads/git backup + restore |
| `TROUBLESHOOTING.md` | Failure matrix + demo-day playbook |

## docs/09_AI_CONTINUITY

| File | Purpose |
|------|---------|
| `AI_DEVELOPMENT_RULES.md` | Detailed agent rulebook (root AGENTS = entry) |

---

## Non-document folders (scaffold)

| Path | Role |
|------|------|
| `src/` | Future code (server, core_dsa, tracer_gui, mobile) |
| `tests/` | Future pytest + flutter tests |
| `scripts/` | seed.py, run helpers (Phase 0+) |
| `assets/` | wireframes, demo GIFs |
| `.github/workflows/` | optional CI |

## Archive

| Artifact | Path |
|----------|------|
| Documentation ZIP | `E:\College\DSA 2\XClone-DSA_Documentation.zip` |

## Cross-reference quick map (FR → doc)

| Topic | Primary doc |
|-------|-------------|
| Auth FR-001…004 | SRS §1.1, USE_CASES UC-001/002 |
| Timeline FR-040 | SRS §1.5, DATA_FLOW Flow B |
| Tracer FR-060…065 | SRS §1.7, COMPONENT_DESIGN §1.7/5 |
| Security NFR-007 | SECURITY.md |
| Performance | PERFORMANCE_REQUIREMENTS.md |
| Next action | NEXT_TASK.md |
