# USE_CASES.md — Detailed Use Cases

Actors: **U** = End user (app), **S** = System (server + workers), **T** = Tracer (observer).

---

## UC-001: Sign up — FR-001

| Field | Value |
|-------|-------|
| Actor | U |
| Preconditions | Handle not registered; server running |
| Main flow | 1. U submits handle, name, password. 2. S validates uniqueness/format. 3. S hashes password (PBKDF2). 4. S inserts user row. 5. S creates Graph vertex + empty timeline/notification Queues. 6. S returns JWT. 7. U lands on empty Home. |
| Alternate | 2a. Handle exists → 409 error, no side effects. |
| Postconditions | Account usable; Tracer showed frames + vertex + queue init. |
| Exceptions | DB locked → 500 with traceId logged. |

## UC-002: Log in — FR-002

| Field | Value |
|-------|-------|
| Main flow | U submits handle+password → S verifies hash → JWT issued → Home loads timeline. |
| Alternate | Bad credentials → 401. |

## UC-003: Upload profile picture — FR-011

| Field | Value |
|-------|-------|
| Preconditions | Authenticated |
| Main flow | 1. U picks image. 2. S validates mime ∈ {jpeg,png}, size ≤ 2 MB. 3. S computes shard path from user id (`uploads/ab/cd/…`). 4. S walks/creates directories (Tree). 5. S writes file, updates `avatar_path`. 6. Profile shows image. |
| Alternate | Invalid file → 400, nothing written. |
| Tracer | Tree path walk, O(depth). |

## UC-004: Post tweet — FR-020…026

| Field | Value |
|-------|-------|
| Preconditions | Authenticated; text 1–280 chars |
| Main flow | See USER_FLOWS Flow 2 (async 202 pipeline). |
| Postconditions | Tweet durable; followers' queues updated (if non-celebrity); Trie/AVL updated. |
| Alternate | Celebrity author → skip push (FR-024). |
| Tracer | Q→G→T→T sequence with complexity labels. |

## UC-005: Follow user — FR-030…032

| Main flow | 1. U taps Follow on profile. 2. S addEdge both directions O(1). 3. S backfills ≤50 tweets into follower's queue. 4. UI shows Following. |
| Alternate | Already following → idempotent 200/409 (decision: idempotent 200). |
| Tracer | Graph edges + Queue appends. |

## UC-006: Unfollow — FR-031

| Main flow | removeEdge both directions O(1). Existing tweets remain in timeline (v1 decision, see ADR-011). |

## UC-007: View home timeline — FR-040

| Main flow | 1. Pull-to-refresh. 2. Peek queue head 40. 3. Celebrity fan-in merge. 4. Hydrate + render. |
| Alternate | Empty account → empty state illustration. |
| Tracer | Queue peek + Graph scan + merge. |

## UC-008: Autocomplete — FR-042

| Main flow | Type ≥1 char → debounce 200 ms → GET /suggest → Trie prefix walk → dropdown ≤ 10 items. |

## UC-009: Search — FR-041

| Main flow | Submit query → Trie node → posting list → results newest-first. |
| Alternate | No matches → empty state. |

## UC-010: View trending — FR-043

| Main flow | Open tab → GET /trending → top-10 from AVL. |

## UC-011: Who to follow — FR-033

| Main flow | Open suggestions → 2-hop BFS + common neighbors → cards → follow (UC-005). |

## UC-012: Undo compose edit — FR-051

| Main flow | Edit text (push undo Stack) → tap Undo → pop → restore. Empty stack → button disabled. |

## UC-013: Navigate back — FR-052

| Main flow | System/app back → Navigator pop (Stack). Root → exit app. |

## UC-014: Watch Tracer (panel/developer) — FR-060…065

| Field | Value |
|-------|-------|
| Actor | T operator (also = U doing demo) |
| Main flow | 1. Tracer connects ws://localhost:4000/trace. 2. User performs UC-001…013. 3. Tracer logs events; clicking event filters by traceId. 4. Code pane shows snippet; canvas animates structure; complexity pane updates. |
| Alternate | WS disconnect → log message, reconnect loop. |
| Non-goals | Editing data from Tracer (read-only observer). |

## UC-015: Run web port demo — FR-054

| Preconditions | Phase 9 complete; server up; CORS configured. |
| Main flow | Chrome opens build/web → same journeys as Android. |

## UC-016: Resume development (AI/human) — NFR-010

| Main flow | Read AGENTS.md → PROJECT_STATE.md → NEXT_TASK.md → execute task → update continuity files → DOCUMENTATION_AUDIT still passes. |
