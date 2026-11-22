# TEST_PLAN.md — Execution Plan for Test Activities

## 1. Scope

All TC in TEST_CASES.md. Phases gate on their TCs. Demo = TC-E2E on two platforms.

## 2. Schedule

| When | What | Entry | Exit |
|------|------|-------|------|
| End TASK-001 | TC-HEALTH-001 | skeleton exists | pytest green |
| End TASK-002 | TC-DSA-* | structures coded | all DSA unit green |
| End TASK-004 | TC-AUTH-*, TC-TRACE-001..003, TC-DB-001 | auth+WS | integration green |
| End TASK-005/006 | TC-TWEET-*, TC-TL-*, TC-GRAPH-* | pipeline | green |
| End TASK-007 | TC-TRIE-*, TC-AVL-* | search/trending | green |
| End TASK-008 | TC-MEDIA-* | upload | green |
| End TASK-009/010 | TC-AND-* + partial TC-E2E on emulator | app wired | checklist pass |
| End TASK-011 | TC-TRACE-004..005 + manual pane checks | Tracer | green |
| End TASK-012 | TC-DB-002/003, physical TC-E2E | seed+device | full 10/10 on phone |
| End TASK-013 | TC-WEB-* + TC-E2E on Chrome | web build | 10/10 in browser |
| Before demo | Full regression + timing observations | all above | sign-off §6 |

## 3. Environments

| Env | Stack |
|-----|-------|
| Dev | venv + uvicorn reload + emulator |
| CI (optional) | ubuntu/windows runner: pytest only (no emulator) |
| Demo | frozen versions; seed loaded; Tracer connected |

## 4. Roles (solo OK)

| Role | Duty |
|------|------|
| Implementer | writes/runs tests for own task |
| Reviewer (or AI self-check) | re-runs suite + reads AC |
| Demo runner | TC-E2E checklist (ideally second person for AC-F24-1) |

## 5. Defect management

1. Fail → fix or file in KNOWN_BUGS.md with severity.  
2. Severity: S1 demo-blocker, S2 major, S3 minor.  
3. S1 must be 0 before milestone exit.  
4. No "fix by deleting test" without ADR.

## 6. Performance observation template (NFR-001/002)

| Endpoint | Runs | p50 | p95 | Target | Pass? |
|----------|------|-----|-----|--------|-------|
| GET /timeline | 20 | | | ≤200 ms | |
| GET /suggest | 20 | | | ≤50 ms | |
| POST /tweets 202 | 20 | | | ≤100 ms | |

Record during Phase 8 rehearsal in this table (fill by hand or from middleware logs).

## 7. Full regression command list

```powershell
pytest -q
cd src/mobile; flutter analyze; flutter test; cd ..\..
# optional: python scripts/seed.py --reset && manual smoke
```

## 8. Demo sign-off checklist

- [ ] pytest green on demo machine  
- [ ] flutter analyze/test green  
- [ ] TC-E2E 10/10 Android emulator  
- [ ] TC-E2E 10/10 physical phone (or documented adb-reverse setup)  
- [ ] TC-E2E 10/10 Chrome (after Phase 9)  
- [ ] Tracer connected; all 10 highlights observed  
- [ ] Offline test (airplane mode) steps 1–10 pass  
- [ ] cpp_reference compiles  
- [ ] No secrets in `git status`  
- [ ] PROJECT_STATE + FEATURE_STATUS updated  

**Sign-off:** _________________ Date: _________
