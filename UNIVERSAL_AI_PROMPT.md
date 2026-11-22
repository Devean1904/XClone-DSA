# UNIVERSAL_AI_PROMPT.md — Initialization, Universal Prompt, Session Handover Prompt

Use these prompts verbatim when starting a new AI session or ending one.

---

## 1. Project Initialization Guide (first-time setup for humans)

### 1.1 Prerequisites

- Windows 10/11  
- Python 3.11+ → `python --version`  
- Flutter SDK → `flutter doctor`  
- Git → `git --version`  
- Optional: Android Studio/emulator, g++ (MinGW), adb  

### 1.2 First 30 minutes

1. Open `E:\College\DSA 2`.  
2. Read in order: `README.md` → `PROJECT_STATE.md` → `NEXT_TASK.md`.  
3. Create venv and install deps (see NEXT_TASK steps 2–3).  
4. Create `src/` skeleton per `docs/06_DEVELOPMENT/DEVELOPMENT_GUIDE.md` §1.  
5. `git init` + `.gitignore` (GIT_WORKFLOW §4) + initial commit.  
6. Run `GET /health` + `pytest` — record results in `PROJECT_STATE.md` verification log.  
7. Update `NEXT_TASK.md` → TASK-002 and `CHANGELOG.md`.  

### 1.3 Daily loop

```
Read NEXT_TASK → implement → test → update PROJECT_STATE, CHANGELOG,
FEATURE_STATUS, TASK_TRACKER, NEXT_TASK → commit
```

---

## 2. Universal AI Development Prompt (paste at session start)

```text
You are continuing the XClone-DSA project at E:\College\DSA 2 — an academic
X/Twitter clone whose backend must demonstrate Queue, Stack, Tree, and Graph
with a live Tkinter Tracer. Android (Flutter) is built first; web port comes later.

MANDATORY READ ORDER before any code change:
1. E:\College\DSA 2\AGENTS.md
2. E:\College\DSA 2\PROJECT_STATE.md
3. E:\College\DSA 2\NEXT_TASK.md
4. E:\College\DSA 2\docs\06_DEVELOPMENT\TASK_TRACKER.md
5. E:\College\DSA 2\docs\02_ARCHITECTURE\SYSTEM_ARCHITECTURE.md
6. E:\College\DSA 2\docs\09_AI_CONTINUITY\AI_DEVELOPMENT_RULES.md
7. Relevant module spec in docs\02_ARCHITECTURE\MODULE_SPECIFICATIONS.md

HARD RULES:
- Execute ONLY the task in NEXT_TASK.md (or explicitly requested equivalent).
- Never mark DONE without running tests/commands and logging evidence in PROJECT_STATE.md.
- Never rewrite working code; never add features outside FR/AC scope.
- Every data-structure operation must emit trace events via TraceEmitter (_op).
- Do not start the web port until Android phase acceptance passes.
- Do not commit secrets, x.db, uploads/, or .env.
- After the task: update PROJECT_STATE.md, CHANGELOG.md,
  docs\06_DEVELOPMENT\FEATURE_STATUS.md, docs\06_DEVELOPMENT\TASK_TRACKER.md,
  and NEXT_TASK.md (point to the true next task).
- Complexity claims must match code; if behavior changes, update SRS + FEATURE_MATRIX.

CONSTANTS: server port 4000; WS path /trace; timeline cap 800;
celebrity threshold 1000; emulator BASE_URL http://10.0.2.2:4000.

TECH: Python 3.11+/FastAPI/SQLite/Tkinter for server+Tracer; Dart/Flutter for
Android then web; C++17 only in cpp_reference/.

When finished, reply with: task id, files changed, test commands + results,
updated NEXT_TASK id, and any blockers.
```

---

## 3. AI Session Handover Prompt (paste at session END — ask AI to fill)

```text
SESSION HANDOVER — XClone-DSA
Fill every field using only what you actually ran/verified this session.
Write the results into E:\College\DSA 2\AI_HANDOVER.md (overwrite dynamic
sections) and keep the template below as the structure.

## Handover metadata
- Date:
- Session type: (implement | fix | docs | test | demo-prep)
- Tasks attempted:

## What was accomplished
- (bullet list; only completed work)

## What was modified
- (files/paths)

## What was tested
- (exact commands + pass/fail counts)

## What failed / is incomplete
- (honest list; include flaky/skipped)

## What remains for this task
- (unchecked AC items)

## What the next AI agent MUST inspect first
- (files to re-read)

## Exact next development task
- (TASK-ID from TASK_TRACKER + one-paragraph instructions, or copy NEXT_TASK.md)

## Preserve / do not break
- (invariants, e.g. four-DSA mapping, ports, caps, trace schema)

## Continuity checklist (tick only if done)
- [ ] PROJECT_STATE.md updated (verified facts only)
- [ ] CHANGELOG.md entry added
- [ ] FEATURE_STATUS.md rows truthful
- [ ] TASK_TRACKER.md status + session log row
- [ ] NEXT_TASK.md points at true next task
- [ ] No secrets in git diff

Also run: DOCUMENTATION_AUDIT spot-check — if you changed architecture,
update the affected docs in the same session.
```

---

## 4. Quick prompts (situational)

### 4.1 Resume after interruption

```text
Read AI_HANDOVER.md and PROJECT_STATE.md in E:\College\DSA 2, then continue
from "Exact next development task" without redoing completed work.
```

### 4.2 Implement a specific task

```text
Follow AGENTS.md. Implement TASK-XXX from docs\06_DEVELOPMENT\TASK_TRACKER.md
using MODULE_SPECIFICATIONS.md and ACCEPTANCE_CRITERIA.md. Run related tests.
Update all continuity files. Report evidence.
```

### 4.3 Bug fix

```text
Read KNOWN_BUGS.md and TROUBLESHOOTING.md. Reproduce the issue, fix with
minimal diff, add/regress a test if applicable, update KNOWN_BUGS.md and
CHANGELOG.md. Do not refactor unrelated code.
```

### 4.4 Demo day support

```text
Read DEMO_SCRIPT / TEST_PLAN section 8 and TROUBLESHOOTING section 9.
Help me run the 10-step demo; prioritize the Android→Tracer path and the
web fallback. Do not change architecture.
```

### 4.5 Explain DSA to the panel (from code)

```text
Using src/core_dsa and docs/01_PRODUCT/SRS.md, explain for each demo step
which structure runs, its best/avg/worst complexity, and why that structure
was chosen — in language suitable for a C++ DSA instructor, referencing
cpp_reference/ equivalents where helpful.
```

---

## 5. Universal compatibility note

This documentation framework (discovery → 50 docs → audit → continuity) is
reusable for other projects: keep ID schemes, replace architecture/stack
sections, regenerate PRODUCT docs from the new idea, and reset PROJECT_STATE
to the new project's true phase.
