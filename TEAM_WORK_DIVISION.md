# TEAM_WORK_DIVISION.md — How to Divide XClone-DSA Work Among Teammates

| Field | Value |
|-------|-------|
| Project | XClone-DSA (X/Twitter clone + live DSA Tracer) |
| Version | 1.0 |
| Date | 2026-11-20 |
| Status | Ready to assign |
| Audience | Team lead dividing work; each teammate reads their role section |
| Companion docs | `IMPLEMENTATION_PLAN.md`, `TASK_TRACKER.md`, `AGENTS.md`, `DOCUMENTATION_INDEX.md` |

---

## 1. Purpose of this document

1. Assign **one primary owner** to every task (TASK-001…014) so nothing is orphaned.  
2. Show **what each person builds, what they receive from others, and what they hand off**.  
3. Make **parallel work possible** — who can start immediately vs who depends on whom.  
4. Prevent git conflicts via **file/package ownership**.  
5. Keep one shared process: same Definition of Done, same continuity-file updates, same demo script.

**How to use in a team meeting (30 min):**  
§2 pick team shape → §3 read role charters → §6 lock file ownership → §4 assign names to roles → §9 agree sync cadence → everyone starts with **TASK-001 together**.

---

## 2. Team shapes (choose one)

### 2.1 Recommended: 4 teammates

| Person | Role code | Role name | Primary stack |
|--------|-----------|-----------|---------------|
| T1 | **BE** | Backend & DSA Lead | Python, FastAPI, SQLite |
| T2 | **MB** | Mobile Lead | Dart, Flutter (Android + Web) |
| T3 | **TR** | Tracer Lead | Python, Tkinter, WebSocket client |
| T4 | **QA** | QA / Integration / Docs Lead | pytest, devices, scripts, docs |

### 2.2 Variant: 3 teammates

| Person | Role | Absorbs |
|--------|------|---------|
| T1 | **BE** | Backend & DSA (unchanged) |
| T2 | **MB** | Mobile (unchanged) |
| T3 | **TR+QA** | Tracer **plus** QA/docs/scripts (heaviest; cut F-25…F-27 early) |

### 2.3 Variant: 2 teammates

| Person | Role | Absorbs |
|--------|------|---------|
| T1 | **BE+TR** | Server + core_dsa + Tracer GUI |
| T2 | **MB+QA** | Flutter Android/Web + tests + seed + docs |

> Rule for all shapes: **one owner per task in `TASK_TRACKER.md`**. Contributors may help, but only the owner updates status to DONE.

---

## 3. Role charters

### 3.1 BE — Backend & DSA Lead

| | |
|--|--|
| **Mission** | Own everything in `src/core_dsa/`, `src/server/`, `scripts/seed.py` (until QA takes it), SQLite, WebSocket `/trace` hub. Make every structure emit correct trace events. |
| **Skills** | Python OOP, FastAPI, threading, SQL, algorithm complexity (this is the DSA spokesperson with BE+TR). |
| **Owns packages** | `src/core_dsa/**`, `src/server/**`, `src/server/db/**`, `scripts/seed.py`, `scripts/reindex.py` (initial) |
| **Consumes from** | OpenAPI draft (`docs/05_TECHNICAL/API_DOCUMENTATION.yaml`), SRS FRs, trace schema |
| **Delivers to** | **MB:** stable REST API + JWT; **TR:** TraceEvent schema v1 + running WS; **QA:** testable endpoints, seed, health |
| **Key tasks** | TASK-001 (lead), 002, 003, 004, 005, 006, 007, 008, parts of 012 |
| **Demo superpower** | Explains Queue→Graph→Tree pipeline while tweet posts |
| **Success metric** | All server TCs green; AC-F01…F08, F13-server side pass |

**Daily focus questions:** Did every new structure method call `_op()`? Did continuity files update? Is the API still backward-compatible for MB?

---

### 3.2 MB — Mobile Lead

| | |
|--|--|
| **Mission** | Own Flutter app: all screens, API client, undo stack, avatar upload UX, Android first, **then** web port. |
| **Skills** | Dart/Flutter, Material UI, async HTTP, build tooling (gradle/Android SDK). |
| **Owns packages** | `src/mobile/**` (entire Flutter project), web build config |
| **Consumes from** | BE: REST contract + JWT + base URL rules; QA: seed accounts; UI docs (`SCREEN_SPECIFICATIONS.md`, `DESIGN_SYSTEM.md`) |
| **Delivers to** | QA: APK/emulator build for E2E; team: working phone demo; BE: error-shape feedback (`{"detail","trace_id"}`) |
| **Key tasks** | TASK-001 (Flutter part), 009, 010, 013 |
| **Demo superpower** | Live 10-step flow on phone while Tracer runs |
| **Success metric** | AC-F19, AC-F20, AC-F11/F12 pass |

**Parallel start:** Can build screens with **mock API** from OpenAPI before BE finishes Phase 2 (see §7).

---

### 3.3 TR — Tracer Lead (Program 2)

| | |
|--|--|
| **Mission** | Own `src/tracer_gui/**`: WebSocket client, 4 panes, 5 structure drawings, throttling, reconnect, Python/C++ code-pane toggle text. |
| **Skills** | Python, Tkinter Canvas, websockets, JSON schema discipline, basic layout animation. |
| **Owns packages** | `src/tracer_gui/**`, `assets/tracer/**` (screenshots/GIF later) |
| **Consumes from** | BE: TraceEvent schema v1 + live `/trace`; docs: `COMPONENT_DESIGN.md` §1/§5, `SCREEN_SPECIFICATIONS.md` T1–T2, `DESIGN_SYSTEM.md` trace colors |
| **Delivers to** | Whole team: live proof of DSA; QA: TC-TRACE GUI checks; defense: projector-ready visuals |
| **Key tasks** | TASK-011 (primary), supports 002 (schema review), 012 (demo rehearsal) |
| **Demo superpower** | Narrates structure animations step-by-step |
| **Success metric** | AC-F13…F18 pass; ≤20 FPS; all 5 structures drawable |

**Parallel start:** Build against **recorded JSON fixtures** (`assets/tracer/fixtures/*.json`) before BE has live WS (see §7).

---

### 3.4 QA — QA / Integration / Docs Lead

| | |
|--|--|
| **Mission** | Own quality gate and glue: test strategy execution, integration/E2E, seed data, device networking setup, demo script, cpp_reference, documentation upkeep, CI optional. |
| **Skills** | pytest, Flutter test basics, adb/emulator, Git hygiene, technical writing. |
| **Owns packages** | `tests/**` (integration suites — unit tests for structures stay with BE), `scripts/` (except seed if BE keeps it — **decide in kickoff: QA owns `seed.py` from Phase 8**), `cpp_reference/**`, `DEMO` docs, `.github/workflows/**`, most `docs/**` updates |
| **Consumes from** | Everyone: AC + TC from docs; BE: server up; MB: APK; TR: Tracer |
| **Delivers to** | Team: green regression, filled TEST_PLAN tables, signed demo checklist, audit refresh |
| **Key tasks** | TEST_CASES upkeep from day 1; TASK-012 (lead), 014 (lead), CI part of 001, integration sweeps in 005–011 |
| **Demo superpower** | Runs the checklist; catches broken AC before the panel |
| **Success metric** | TEST_PLAN §8 fully checked; DOCUMENTATION_AUDIT re-run PASS at Phase 10 |

**From day 1:** Write/adjust TC rows as tasks land; never let DONE claims go unverified (AGENTS.md rule 2).

---

## 4. Phase × Role assignment matrix

Legend: **L** = Lead (does the work) · **S** = Support · **R** = Review/verify · **—** = not involved

| Phase | BE | MB | TR | QA | Exit gate owner |
|-------|----|----|----|----|-----------------|
| **0** Environment | **L** (Python/venv/server) | **L** (Flutter SDK) | S (read docs) | **L** (git, CI stub, checklist) | QA verifies TASK-001 AC |
| **1** core_dsa | **L** | — | **R** (schema review) + fixtures | **R** (TC-DSA review) | QA runs pytest suite |
| **2** Server+auth+WS | **L** | S (read OpenAPI) | **L** (consumer test of WS) | **R** | QA: TC-AUTH, TC-DB, TC-TRACE-001 |
| **3** Pipeline+graph+timeline | **L** | S (needs endpoints) | S (expects events) | **R** + manual curl script | QA: TC-TWEET/TL/GRAPH |
| **4** Search+trending | **L** | — | S (Trie/AVL drawings input) | **R** | QA: TC-TRIE/AVL |
| **5** Avatar | **L** | S (upload UX later) | S (path walk event) | **R** | QA: TC-MEDIA |
| **6** Android app | S (API fixes) | **L** | — | **R** + early smoke | QA + MB: emulator flow |
| **7** Tracer GUI | S (WS fixes) | — | **L** | **R** (TC-TRACE GUI) | QA: pane checks |
| **8** Device+seed | S | **L** (device run) | **L** (projector run) | **L** (seed, firewall, adb) | QA: TC-E2E 10/10 phone |
| **9** Web port | S (CORS) | **L** | S | **R** (TC-WEB) | QA + MB: Chrome 10/10 |
| **10** Defense prep | S (cpp code review) | S (APK/web freeze) | S (GIF) | **L** (cpp_reference, DEMO, audit) | Team rehearsal sign-off |

---

## 5. Task ownership (from TASK_TRACKER)

| Task | Phase | Primary owner | Contributors | Depends on | Handoff when done |
|------|-------|---------------|--------------|------------|-------------------|
| TASK-001 Bootstrap | 0 | **BE** (server half) + **MB** (Flutter half) + **QA** (git/CI) | TR reads | — | QA runs full verify list → all update continuity files |
| TASK-002 core_dsa | 1 | **BE** | TR (schema), QA (TC-DSA) | 001 | BE → TR gets fixtures; QA runs suite |
| TASK-003 FastAPI+SQLite | 2 | **BE** | QA (migrations TC) | 001 | BE → `/health` + schema live |
| TASK-004 Auth+frames+WS | 2 | **BE** | TR (WS smoke) | 002, 003 | BE → TR connects; QA TC-AUTH |
| TASK-005 Tweet workers | 3 | **BE** | TR (event types) | 004 | BE → curl proof to QA |
| TASK-006 Graph+timeline | 3 | **BE** | QA (curl script) | 005 | BE → MB timeline endpoints stable |
| TASK-007 Search+trending | 4 | **BE** | TR (draw state) | 005 | BE → QA TC-TRIE/AVL |
| TASK-008 Avatar | 5 | **BE** | MB (client soon) | 003 | BE → QA TC-MEDIA |
| TASK-009 Flutter screens | 6 | **MB** | BE (API Q&A) | 004* | MB → QA smoke |
| TASK-010 Android integration | 6 | **MB** | BE, QA | 006, 007, 008, 009 | MB → QA TC-E2E emulator |
| TASK-011 Tracer GUI | 7 | **TR** | BE (WS), QA (GUI checks) | 002, 004 | TR → QA TC-TRACE |
| TASK-012 Device+seed | 8 | **QA** | MB, TR, BE | 010, 011 | QA → full phone demo |
| TASK-013 Web port | 9 | **MB** | BE (CORS), QA | 012 | MB → QA Chrome demo |
| TASK-014 Defense prep | 10 | **QA** | all | 013 (or parallel after M3) | QA → team sign-off |

\* MB can start UI shells on mock API earlier — see §7.

---

## 6. File & package ownership (git conflict prevention)

| Path | Owner (write) | Others may… |
|------|---------------|-------------|
| `src/core_dsa/**` | **BE** | TR read; request changes via issue/message |
| `src/server/**` | **BE** | QA small test-helper PRs only with BE ack |
| `src/tracer_gui/**` | **TR** | BE read; fix WS contract only via ADR note |
| `src/mobile/**` | **MB** | QA read; no drive-by edits |
| `tests/test_dsa/**` | **BE** | QA review |
| `tests/test_api/**`, `tests/test_e2e/**` | **QA** | BE may add; coordinate |
| `cpp_reference/**` | **QA** (or BE if QA overloaded) | MB/TR read |
| `scripts/**` | **QA** (seed/reindex/run from Phase 8) | BE may create early, hand off |
| `docs/**` (except API yaml) | **QA** (curator) | Anyone proposes edits; QA merges for consistency |
| `docs/05_TECHNICAL/API_DOCUMENTATION.yaml` | **BE** | MB/QA request changes |
| Root continuity files (`PROJECT_STATE`, `NEXT_TASK`, `CHANGELOG`, `FEATURE_STATUS`, `TASK_TRACKER`) | **Whoever finished the task** (same session) | QA spot-checks accuracy |
| `.github/**` | **QA** | — |
| `.env.example` | **BE** | — |

**Conflict rule:** Never edit another owner's package in the same commit without their ACK in chat + note in commit message. Docs are shared but QA reconciles.

---

## 7. Parallel work streams (start before dependencies finish)

### Stream diagram (first 10 days, 4-person team)

```
Day:     1        2        3        4        5        6        7        8
BE  |== TASK-001 ==|==== TASK-002 core_dsa ====|== TASK-003/004 server+auth+WS ==
MB  |== TASK-001 Flutter ==|== UI shells on MOCK API (OpenAPI) ==| screens...
TR  |== read docs + fixtures ==|== Tracer skeleton panes (offline JSON) ==|== live WS ==
QA  |== git/CI/TC drafts ==|== TC-DSA review ==|== API test harness ready ==
```

### 7.1 MB before real API (Phase 1–2)

1. Read `API_DOCUMENTATION.yaml` + `SCREEN_SPECIFICATIONS.md`.  
2. Create `src/mobile` Flutter project; implement `api_client.dart` against the contract.  
3. Use **mock layer**: `Future` returns canned JSON (same shapes as OpenAPI).  
4. Build S1–S7 screens against mocks; wire base URL switch.  
5. When BE hits Phase 2/3, flip `useMock=false` and fix deltas.

**Deliverable mid-stream:** clickable app with fake data — de-risks Phase 6.

### 7.2 TR before live WS (Phase 1)

1. Handshake with BE on **TraceEvent schema v1** (already in OpenAPI + DATA_DICTIONARY) — 30 min meeting.  
2. Create `assets/tracer/fixtures/`: one JSON file per demo step (signup, enqueue, graph edge, trie path, AVL rotate…).  
3. Build `console.py` + panes that **play fixtures** (File → Load fixture).  
4. Implement draw modules from fixtures.  
5. Swap fixture loader for WebSocket client in Phase 2 when BE opens `/trace`.

### 7.3 QA from day 1 (no code dependency)

1. Turn `TEST_CASES.md` IDs into stub test files (`pytest.mark.skip` until features exist) — or keep as manual checklist until Phase 2.  
2. Draft `DEMO_SCRIPT.md` content from USER_FLOWS.  
3. Prepare firewall/adb notes in TROUBLESHOOTING (fill real IP at Phase 8).  
4. Monitor `PROJECT_STATE.md` honesty after every merge.

---

## 8. Interface contracts (the three handshakes)

Break these only with an ADR + team notice.

### Handshake 1 — REST + JWT (BE → MB)

| Item | Agreement |
|------|-----------|
| Base URL | `--dart-define=BASE_URL=...` (emulator `10.0.2.2`, web `localhost`) |
| Auth | `Authorization: Bearer <token>`; 401 → logout to S1 |
| Errors | `{"detail": str, "trace_id": str}` |
| Tweet POST | returns **202**, not 201 |
| Pagination v1 | `limit` only; no cursor yet |
| Contract source of truth | `API_DOCUMENTATION.yaml` (BE edits) |

### Handshake 2 — TraceEvent (BE → TR)

| Item | Agreement |
|------|-----------|
| URL | `ws://localhost:4000/trace` |
| Direction | server → client only |
| Schema | `schema: 1` fields per DATA_DICTIONARY / OpenAPI `TraceEvent` |
| Throttling | client-side ≤20 FPS; server may drop under pressure |
| Change process | bump schema + notify TR same day; fixture updates required |

### Handshake 3 — Demo constants (all)

| Constant | Value |
|----------|-------|
| Port | 4000 |
| Timeline cap | 800 |
| Celebrity threshold | 1000 |
| Seed | 50 users, 200 tweets |
| Demo steps | exactly 10 (TEST_PLAN §8 / FEATURE F-24) |

---

## 9. Sync cadence & ceremonies

| Ceremony | When | Who | Output |
|----------|------|-----|--------|
| **Kickoff** | Day 0, 60 min | All | Choose team shape §2; lock §6 ownership; fill names in this doc |
| **Standup** | Daily, 10 min | All | Done / doing / blocked; blockers → `PROJECT_STATE.md` |
| **Task handoff** | When TASK done | Owner → next | Session log row + `NEXT_TASK.md` update + chat @receiver |
| **Integration sweep** | After Phase 3, 5, 6, 7, 8 | QA leads | Full `pytest` + smoke; report in CHANGELOG |
| **Schema/API sync** | Before Phase 2 & 6 | BE + MB (+TR) | Confirm yaml/schema; note deltas |
| **Demo rehearsal** | End Phase 8, 9, 10 | All | TEST_PLAN §8 checklist signed |
| **Docs reconciliation** | Every Friday / phase exit | QA | FEATURE_STATUS + AUDIT spot-check |

**Standup template (paste in chat):**
```
[Name] done: <task/AC> | doing: <task> | blocked: <issue or none>
Continuity updated: Y/N
```

---

## 10. Shared Definition of Done (all roles)

A task is DONE only when:

1. [ ] Code implements linked FR/AC  
2. [ ] Related tests pass (`pytest` / `flutter test`) — evidence pasted  
3. [ ] Trace events still emitted for touched DSA ops (BE/TR)  
4. [ ] Owner updated: `TASK_TRACKER` status + session log  
5. [ ] Owner updated: `PROJECT_STATE` (verified only), `CHANGELOG`, `FEATURE_STATUS`, `NEXT_TASK`  
6. [ ] No secrets / no foreign package edits without ACK  
7. [ ] QA (or second person) spot-checked AC when task is Phase-critical  

---

## 11. RACI (who is Accountable vs Consulted)

| Work item | BE | MB | TR | QA |
|-----------|----|----|----|-----|
| Architecture / ADR changes | **A** | C | C | C |
| core_dsa implementation | **A/R** | I | C | C |
| REST API contract | **A/R** | C | I | C |
| TraceEvent schema | **A/R** | I | **C/R** | C |
| Flutter Android/Web | C | **A/R** | I | C |
| Tracer GUI | C | I | **A/R** | C |
| Tests & E2E | C | C | C | **A/R** |
| Seed / device networking | S | S | S | **A/R** |
| cpp_reference | S | I | S | **A/R** |
| Documentation upkeep | S | S | S | **A/R** (curator) |
| Demo day run | S | **R** | **R** | **A** (checklist) |
| Continuity file updates | R (own tasks) | R | R | **A** (accuracy audit) |

R = Responsible · A = Accountable · C = Consulted · I = Informed

---

## 12. Onboarding checklist (each teammate, first session)

**All roles:**
- [ ] Read `README.md` → `AGENTS.md` → `PROJECT_STATE.md` → `NEXT_TASK.md`  
- [ ] Read your role charter (§3) + file ownership (§6)  
- [ ] Read `docs/01_PRODUCT/SRS.md` (FRs) + `FEATURE_MATRIX.md`  
- [ ] Read `docs/09_AI_CONTINUITY/AI_DEVELOPMENT_RULES.md`  
- [ ] Install toolchain for your role (ENVIRONMENT_CONFIGURATION §1)  
- [ ] Join standup; add your name to this document §2  

**BE extra:** MODULE_SPECIFICATIONS §1–8, ADR-003/004/005/012  
**MB extra:** SCREEN_SPECIFICATIONS, DESIGN_SYSTEM, UI_UX_SPEC, mock-stream plan §7.1  
**TR extra:** COMPONENT_DESIGN §1.7/§5, SCREEN_SPECIFICATIONS T1–T2, fixtures plan §7.2  
**QA extra:** TEST_STRATEGY, TEST_CASES, TEST_PLAN, ACCEPTANCE_CRITERIA, GIT_WORKFLOW  

---

## 13. Escalation & decision rules

| Situation | Action |
|-----------|--------|
| Design disagreement | Open short note → pick nearest ADR; if new decision, write **ADR-016+** together; default = docs as written |
| Blocked > ½ day | Mark BLOCKED in TASK_TRACKER + standup; pair for 20 min |
| Need to edit someone's package | Ask owner ACK first (§6) |
| Scope creep (new feature) | New FR + TASK row first, or explicitly defer to backlog after v1 demo |
| Deadline pressure | Follow cut order: F-25 → F-26 → F-27; never cut the 10-step demo |
| Docs vs code mismatch | Code may be right; QA updates docs same session, or revert code if untested |

---

## 14. Suggested timeline overlay (4-person, ~3 weeks)

| Days | Milestone | Parallel tracks |
|------|-----------|-----------------|
| 1 | M0 kickoff | All: toolchain + git |
| 2–4 | M1 DSA engine | BE: TASK-002 · MB: mocks UI · TR: fixtures skeleton · QA: TC stubs |
| 4–6 | API live | BE: 003–004 · TR: live WS swap · MB: point to real auth · QA: API harness |
| 6–10 | M2 backend complete | BE: 005–008 · MB: screens · TR: 5 drawings · QA: integration sweeps |
| 10–14 | M3 Android demo | MB: 009–010 · BE: fixes · QA: seed+device start · TR: polish |
| 14–17 | M4 Tracer live | TR: 011 · QA: 012 phone demo · MB: stabilize |
| 17–19 | Web | MB: 013 · QA: Chrome E2E · BE: CORS |
| 19–21 | M5 viva ready | QA: 014 cpp+demo · all: rehearsal · GIF/screenshots |

3-person: extend ~3–5 days; 2-person: ~4–5 weeks — still follow same task order.

---

## 15. Per-person one-page summary (print/share)

### BE checklist
`TASK-001(part) → 002 → 003 → 004 → 005 → 006 → 007 → 008 → support 010/013 → cpp review`  
Own: `core_dsa`, `server`, `api yaml`. Handshake: REST+JWT, TraceEvent, constants. Success: server TCs green + tweet demo curl.

### MB checklist
`TASK-001(Flutter) → mock UI → 009 → 010 → 013`  
Own: `src/mobile`. Handshake: REST+JWT, BASE_URL. Success: 10-step demo on emulator + Chrome.

### TR checklist
`read docs → fixtures → 011 → GIF`  
Own: `src/tracer_gui`. Handshake: TraceEvent schema. Success: live 5-structure animation ≤20 FPS.

### QA checklist
`TC drafts → verify 001 → harness → sweeps → 012 → 014`  
Own: `tests/`, `cpp_reference`, demo docs, docs curator. Success: TEST_PLAN §8 signed + AUDIT PASS.

---

## 16. Kickoff agenda (copy into calendar)

1. (5') Choose team shape; write names into §2 of this file  
2. (5') Confirm §6 file ownership  
3. (10') Walk TASK-001 split (BE/MB/QA) — everyone starts today  
4. (5') Schedule standup time + chat channel  
5. (5') Confirm handshakes §8 (esp. TraceEvent with TR+BE)  
6. (5') Agree cut order and demo date  
7. (5') Each person reads their §12 checklist offline  

**Kickoff exit criteria:** names assigned, standup scheduled, TASK-001 owners named, no open questions on §8.

---

## 17. Document control

| Version | Date | Change |
|---------|------|--------|
| 1.0 | 2026-11-20 | Initial work-division plan aligned to TASK-001…014 |

**Related:** `IMPLEMENTATION_PLAN.md` (schedule) · `TASK_TRACKER.md` (live status) · `GIT_WORKFLOW.md` (branches) · `AGENTS.md` (rules)
