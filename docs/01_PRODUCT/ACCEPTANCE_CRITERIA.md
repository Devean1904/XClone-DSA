# ACCEPTANCE_CRITERIA.md — Feature Acceptance Conditions

Format: Given / When / Then. A feature is DONE only when all its criteria pass **and** status is updated in `FEATURE_STATUS.md` + `PROJECT_STATE.md`.

## F-01 Auth (FR-001…004)

- **AC-F01-1** Given unique handle, When signup, Then 201 + JWT + user in DB.
- **AC-F01-2** Given duplicate handle, When signup, Then 409, no second row, no graph vertex.
- **AC-F01-3** Given wrong password, When login, Then 401.
- **AC-F01-4** Given signup, When DB inspected, Then password is PBKDF2 hash (not plaintext) and graph vertex + empty queues exist.
- **AC-F01-5** Given Tracer running, When signup, Then stack frames and vertex-creation events appear with traceId correlation.

## F-02 Avatar (FR-011…012)

- **AC-F02-1** Given valid jpg ≤ 2 MB, When upload, Then file exists at `uploads/<2hex>/<2hex>/<uid>.jpg` and profile returns URL.
- **AC-F02-2** Given 3 MB file, When upload, Then 400 and no file written.
- **AC-F02-3** Given Tracer, When upload, Then directory tree walk highlighted with O(depth).

## F-03 Tweet pipeline (FR-020…022)

- **AC-F03-1** Given authenticated user, When POST /tweets, Then 202 < 100 ms and job enqueued.
- **AC-F03-2** Given pipeline, When processed, Then tweet row exists with time-sortable ID.
- **AC-F03-3** Given Tracer, When pipeline runs, Then ≥ 3 queue events (enqueue/dequeue) with complexity O(1).

## F-04 Follow graph (FR-030…033)

- **AC-F04-1** Given A follows B, When inspected, Then edges A→B and B→A exist; each op O(1).
- **AC-F04-2** Given follow with B having ≤50 tweets, Then A's timeline queue gains those IDs in order.
- **AC-F04-3** Given suggestions, Then all returned users are within 2 hops with mutual counts > 0.

## F-05 Home timeline (FR-023, FR-024, FR-040)

- **AC-F05-1** Given non-celebrity author with 5 followers, When tweet processed, Then all 5 queues contain the ID.
- **AC-F05-2** Given queue length 800, When append, Then length stays 800 (oldest evicted).
- **AC-F05-3** Given celebrity (followers > 1000), When tweet processed, Then no follower queue got push; reader still sees it via fan-in merge.
- **AC-F05-4** GET /timeline returns newest-first, p95 ≤ 200 ms at seed scale.

## F-06/F-07 Search (FR-025, FR-041, FR-042)

- **AC-F06-1** Given indexed tweets, When search token, Then results ⊆ tweets containing token, newest first.
- **AC-F06-2** When suggest with prefix, Then response ≤ 10 items; complexity label O(len).
- **AC-F06-3** Trie unit tests cover insert/search/prefix edge cases (empty, missing, unicode).

## F-08 Trending (FR-026, FR-043)

- **AC-F08-1** Given repeated topic scores, When AVL upsert, Then tree remains height-balanced (AVL invariant test).
- **AC-F08-2** GET /trending returns ≤ 10 sorted by score desc.
- **AC-F08-3** Tracer shows rotation event at least in unit-test replay.

## F-11/F-12 Client stacks (FR-051, FR-052)

- **AC-F11-1** Two edits then Undo → text equals state after first edit.
- **AC-F11-2** Undo on empty stack does not crash; control disabled.
- **AC-F11-3** Back from Profile returns to Home (Navigator pop).

## F-13…F-18 Tracer (FR-060…065)

- **AC-F13-1** Any instrumented op produces a JSON event with all schema fields (traceId, blockId, dsa.type, complexities, state).
- **AC-F14-1** Log pane lists interactions; click filters events by traceId.
- **AC-F15-1** Code pane shows snippet; toggle switches Python ↔ C++ text for same blockId.
- **AC-F16-1** Each of 5 structures has a canvas rendering; state snapshots update live.
- **AC-F17-1** Complexity pane shows best/avg/worst + why matching `_op()` args.
- **AC-F18-1** During signup, frame stack depth ≥ 1 then returns to 0.
- **AC-F18-2** At sustained event load, UI redraw rate ≤ 20 FPS; memory retains ≤ 1000 events.

## F-19 Android (FR-050, FR-053)

- **AC-F19-1** `flutter build apk` succeeds; app installs on emulator API 34.
- **AC-F19-2** Full 10-step demo script passes on emulator (see TEST_PLAN demo section).
- **AC-F19-3** Base URL switch works for 10.0.2.2 and LAN IP without code edits (config file/env).

## F-20 Web (FR-054)

- **AC-F20-1** `flutter build web` succeeds; Chrome loads app.
- **AC-F20-2** 10-step demo passes in browser against localhost:4000.
- **AC-F20-3** CORS allows only configured dev origins; no auth regression.

## F-21 Hosting (FR-070)

- **AC-F21-1** Airplane mode ON (after install): server + emulator + Tracer demo still passes steps 1–10.
- **AC-F21-2** Phone on same Wi-Fi reaches LAN IP; firewall rule documented in TROUBLESHOOTING.

## F-22 Seed (FR-071)

- **AC-F22-1** `python scripts/seed.py` creates exactly 50 users, ≥ 200 tweets, follow edges; idempotent on re-run (or documented reset).

## F-23 C++ reference (FR-072)

- **AC-F23-1** `g++ -std=c++17 main.cpp -o demo` compiles; demo runs and prints complexity notes for all 5 structures.

## F-24 Demo script (F-24)

- **AC-F24-1** Second team member completes demo in ≤ 10 min using only README + DEMO_SCRIPT.
- **AC-F24-2** Each of 10 steps shows the expected Tracer highlight (matrix in TEST_PLAN).

## Regression gate (every phase exit)

- [ ] `pytest` green  
- [ ] `flutter analyze` clean (after Phase 6)  
- [ ] No new secrets in git  
- [ ] Continuity files updated  
- [ ] FEATURE_MATRIX statuses truthful  
