# GIT_WORKFLOW.md — Version Control

## 1. Repository

- Local git at project root (init in TASK-001).  
- Optional remote: private GitHub/GitLab — **never commit `.env`, `x.db`, `uploads/`, `.venv/`, build artifacts.**

## 2. Branching (lightweight, solo/small team)

| Branch | Purpose | Merge rule |
|--------|---------|------------|
| `main` | always demoable at phase boundaries | PR or direct with green pytest |
| `feat/TASK-xxx-short` | one task | merge to main when AC pass |

Tag milestones: `v0.2-dsa`, `v0.3-api`, `v0.4-android`, `v0.5-tracer`, `v1.0-demo`.

## 3. Commit rules

- Message: `type(scope): summary` (CODING_STANDARDS §5).  
- One logical change per commit; include tests with feature.  
- Never commit secrets (pre-commit manual check: `git diff` review).  
- Continuity files update in the **same commit** as the milestone when possible.

## 4. `.gitignore` (baseline)

```
.venv/
__pycache__/
*.pyc
.env
x.db
x.db-*
uploads/
build/
.dart_tool/
.flutter-plugins*
*.apk
*.aab
.idea/
.vscode/
coverage/
```

## 5. Release flow (demo)

1. On `main`, full regression: `pytest` + `flutter analyze` + `flutter test`.  
2. Run DEMO_SCRIPT end-to-end.  
3. Tag `v1.0-demo`.  
4. Export ZIP of docs + source (optional `scripts/package_demo.ps1`).

## 6. Conflict avoidance

- Continuity files (`PROJECT_STATE.md`, `NEXT_TASK.md`, `CHANGELOG.md`) — update immediately at session end, small diffs.  
- Prefer feature branches even solo for risky phases (Flutter port).

## 7. History hygiene

- No force-push to `main`.  
- No `WIP` commits on main at phase boundaries.  
- Revert rather than rewrite public history.
