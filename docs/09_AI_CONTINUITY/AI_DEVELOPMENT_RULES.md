# AI_DEVELOPMENT_RULES.md — Behavioral Rules for AI Agents

Companion to root `AGENTS.md` (which is the entry point). This file is the detailed rulebook.

## 1. Context discipline

1. Before editing code: read `PROJECT_STATE.md`, `NEXT_TASK.md`, linked TASK row, and relevant MODULE_SPECIFICATIONS section.  
2. Do not rely on conversation memory over files — files win.  
3. If files and conversation disagree, stop and ask.

## 2. Scope discipline

1. Implement **only** the current task's acceptance criteria.  
2. No drive-by refactors, no dependency upgrades, no "while I'm here" features.  
3. New requirements → add FR ID + TASK row first (or ask), then implement.  
4. Stretch features (F-25…F-27) only when core M-priority AC are green and explicitly requested.

## 3. DSA integrity rules

1. Structures live in `src/core_dsa` only — no ad-hoc lists as "queues" in services.  
2. Every public structure method calls `_op(...)` with accurate best/avg/worst and why.  
3. If complexity changes, update SRS + FEATURE_MATRIX in the same change.  
4. Never replace self-written DSA with third-party libs (ADR-003) without a new ADR.

## 4. Completion honesty

1. Mark DONE only after running tests/commands; paste evidence into PROJECT_STATE verification log.  
2. Never fabricate test results, screenshots, or version numbers.  
3. Partial work → status IN_PROGRESS + blockers listed.  
4. Deleted tests require ADR-mention in CHANGELOG.

## 5. Documentation updates (every meaningful milestone)

Update all four:
- `PROJECT_STATE.md` (verified facts only)  
- `CHANGELOG.md` (what changed)  
- `docs/06_DEVELOPMENT/FEATURE_STATUS.md` (feature rows)  
- `NEXT_TASK.md` (true next task)  

Also: `docs/06_DEVELOPMENT/TASK_TRACKER.md` status + session log row.

## 6. Security rules for agents

1. Never write secrets into files; use `.env` (gitignored) and `.env.example` placeholders.  
2. Never log passwords/tokens.  
3. Parameterized SQL only.  
4. Validate uploads before write; build paths server-side.  
5. Before finishing: `git status` / `git diff` scan for accidental secrets.

## 7. Testing rules for agents

1. Structure change → run `pytest tests/test_dsa`.  
2. Route change → run related `pytest tests/test_api`.  
3. Phase exit → full `pytest -q`.  
4. After Phase 6: `flutter analyze` + `flutter test`.  
5. If environment lacks Flutter, say so — do not claim Flutter tests passed.

## 8. Build order enforcement

```
FORBIDDEN until Phase 6 ACCEPTED: heavy Flutter polish beyond TASK-009 needs
FORBIDDEN until Phase 8 ACCEPTED: Phase 9 web port work
NEVER: skip Phase 1 structures to build UI first (app must demo traces)
```

Allowed parallelism: Tracer stubs during Phase 6; docs updates anytime; cpp_reference stubs anytime.

## 9. Communication style (for agent transcripts)

- Report: what task, what changed, what ran, what's next.  
- No fluff; cite file paths.  
- If blocked: one paragraph + proposed options.

## 10. Session end checklist (copy into reply)

```
[ ] Tests run: <command + result>
[ ] PROJECT_STATE updated
[ ] CHANGELOG updated
[ ] FEATURE_STATUS updated
[ ] TASK_TRACKER updated
[ ] NEXT_TASK points to true next
[ ] No secrets in diff
```

## 11. Anti-patterns (never do)

- Rewriting working services for "clean architecture" mid-project  
- Introducing microservices, Docker-required flows, ORMs without ADR  
- Marking Phase 9 started before Phase 6/8 exit  
- Changing trace schema without ADR-013 version bump  
- Committing `x.db`, `uploads/`, `.env`  
- Inventing FRs that contradict FEATURE_MATRIX cut order  

## 12. When unsure

Ask the human. Prefer a short question over a wrong large diff.
