# DATA_DICTIONARY.md — Field-Level Reference

Types: SQLite. Times: ISO-8601 UTC text. IDs: see snowflake note.

## Snowflake-style tweet ID (ADR-006)

```
bit 63..42  : timestamp_ms - EPOCH_MS (custom epoch 2026-01-01T00:00:00Z)  [42 bits]
bit 41..12  : reserved / worker_id [variable] — v1: worker_id = 0 [12 bits in low zone]
bit 11..0   : sequence within ms [12 bits] → 4096 ids/ms/worker
```

v1 implementation: `id = ((ms - epoch) << 12) | seq` with worker_id folded into process start randomization if needed. **Document actual layout in code header when implemented (TASK-005) and update this file if changed.**

## users

| Field | Type | Null | Default | Enum/format | Notes |
|-------|------|------|---------|-------------|-------|
| id | INTEGER PK | no | auto | positive int | internal only |
| handle | TEXT | no | — | `^[a-zA-Z0-9_]{3,15}$` | unique, case-sensitive stored lowercased |
| name | TEXT | no | — | 1–50 chars | display |
| bio | TEXT | yes | '' | ≤160 chars | v1 optional |
| password_hash | TEXT | no | — | `pbkdf2_sha256$100000$<salt_hex>$<hash_hex>` | never log |
| avatar_path | TEXT | yes | NULL | `uploads/aa/bb/file.jpg` | relative URL base `/uploads` |
| celebrity | INTEGER | no | 0 | 0\|1 | threshold ADR-012; updated by follower-count job |
| created_at | TEXT | no | now() | ISO-8601 UTC | |

## tweets

| Field | Type | Null | Notes |
|-------|------|------|-------|
| id | INTEGER PK | no | snowflake; also sort key for feeds |
| author_id | INTEGER FK users.id | no | indexed with created_at |
| text | TEXT | no | 1–280 chars app-level |
| parent_id | INTEGER FK tweets.id | yes | reply Tree root when NULL |
| created_at | TEXT | no | ISO-8601 UTC |

## follows

| Field | Type | Notes |
|-------|------|-------|
| follower_id | INTEGER FK | PK composite |
| followee_id | INTEGER FK | PK composite; ≠ follower_id |
| created_at | TEXT | ISO; unused in logic v1 |

## notifications (stretch)

| Field | Type | Notes |
|-------|------|-------|
| id | INTEGER PK | |
| user_id | INTEGER FK | |
| tweet_id | INTEGER FK null | |
| kind | TEXT | `follow` \| `mention` \| `reply` |
| created_at | TEXT | |
| read | INTEGER | 0\|1 |

## meta

| key examples | value examples |
|--------------|----------------|
| schema_version | `1` |
| seeded | `true` |
| seed_run_at | ISO time |

## TraceEvent (WebSocket, not SQL)

| Field | Type | Notes |
|-------|------|-------|
| schema | int | =1 (ADR-013) |
| trace_id | string uuid4 | correlates request |
| ts | float epoch ms | |
| interaction | string | e.g. `create_tweet` |
| endpoint | string | e.g. `POST /tweets` |
| block_id | string | `path/file.py:LINE` |
| code_snippet | string | ≤ 500 chars |
| dsa.type | enum | `Queue\|Stack\|Trie\|AVL\|Graph\|Frame` |
| dsa.op | string | e.g. `enqueue` |
| dsa.best/avg/worst | string | e.g. `O(1)` |
| dsa.why | string | one line |
| state | object | structure-specific snapshot |

## Filesystem path convention (avatars)

```
uploads/{id_hex[0:2]}/{id_hex[2:4]}/{id_hex}.{ext}
example: uploads/7f/3a/7f3a9c01.jpg
```

Depth = 2 directory levels (Tree walk depth constant → still O(depth) demo with root node shown in Tracer).

## Retention

| Data | Retention |
|------|-----------|
| All SQL rows | Indefinite (demo) |
| uploads | Indefinite |
| Tracer events | 1000 ring |
| Server logs | Console session (optional file logs Phase 8) |
