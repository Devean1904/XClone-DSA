# DATABASE_DESIGN.md — SQLite Schema Design

| Field | Value |
|-------|-------|
| Engine | SQLite 3 (stdlib `sqlite3`) |
| File | `x.db` at project root (gitignored) |
| Status | Draft — implement in Phase 2 (TASK-004) |
| Related | ER_DIAGRAM.md, DATA_DICTIONARY.md, DATABASE_MIGRATIONS.md |

## 1. Design principles

1. SQLite = durable source of truth; in-memory DSA (queues, trie, AVL, graph edges) is the rebuildable hot path.
2. IDs: `INTEGER PRIMARY KEY` rowid for internal tables; **tweet IDs are snowflake-style 64-bit integers** (ADR-006) stored as INTEGER (fits in int64).
3. Times stored as ISO-8601 UTC text (`YYYY-MM-DDTHH:MM:SS.sssZ`) for readability.
4. Graph stored as **edges table**; adjacency lists built in memory on boot / on demand (fast enough at seed scale; simple).
5. No ORM in v1 — parameterized SQL in `server/db/` (keeps stack small; CODING_STANDARDS).

## 2. Tables (logical)

### users

| Column | Type | Constraints | Purpose |
|--------|------|-------------|---------|
| id | INTEGER PK | | internal id |
| handle | TEXT | UNIQUE NOT NULL | @username |
| name | TEXT | NOT NULL | display name |
| bio | TEXT | DEFAULT '' | profile text |
| password_hash | TEXT | NOT NULL | PBKDF2 format `pbkdf2$iters$salt$hash` |
| avatar_path | TEXT | NULL | relative `uploads/...` |
| celebrity | INTEGER | DEFAULT 0 | 1 if followers > threshold (updated async) |
| created_at | TEXT | NOT NULL | ISO time |

Indexes: `UNIQUE(handle)` (implicit).

### tweets

| Column | Type | Constraints | Purpose |
|--------|------|-------------|---------|
| id | INTEGER PK | | snowflake id (ADR-006) |
| author_id | INTEGER FK→users.id | NOT NULL | author |
| text | TEXT | NOT NULL, length ≤280 app-level | body |
| parent_id | INTEGER NULL FK→tweets.id | | reply threading (Tree) |
| created_at | TEXT | NOT NULL | ISO time |

Indexes: `(author_id, created_at DESC)`, `(created_at DESC)`.

### follows

| Column | Type | Constraints |
|--------|------|-------------|
| follower_id | INTEGER FK | PK part |
| followee_id | INTEGER FK | PK part |
| created_at | TEXT | NOT NULL |

PK: `(follower_id, followee_id)`. Indexes: `(followee_id)`, `(follower_id)`.

### notifications (stretch F-25)

| Column | Type | Constraints |
|--------|------|-------------|
| id | INTEGER PK | |
| user_id | INTEGER FK | NOT NULL |
| tweet_id | INTEGER NULL | |
| kind | TEXT | NOT NULL ('follow','mention','reply') |
| created_at | TEXT | |
| read | INTEGER | DEFAULT 0 |

Index: `(user_id, created_at DESC)`.

### meta

| Column | Type | Purpose |
|--------|------|---------|
| key | TEXT PK | e.g. `schema_version`, `seeded` |
| value | TEXT | |

## 3. In-memory structures (not SQL, documented here for completeness)

| Structure | Rebuild procedure |
|-----------|-------------------|
| Graph adjacency | `SELECT * FROM follows` → add_edge both directions |
| Timeline queues | For each active user: last 800 tweet ids of followees (non-celebrity pushed logic approximated on rebuild) |
| Trie | Reindex all tweet texts (`scripts/reindex.py` Phase 4) |
| AVL topics | Rebuild from tweet hashtag/topic extraction |

Rebuild script is Phase 8 stretch; until then, restart server with seed.

## 4. Relationships (summary)

- users 1—N tweets (author)
- tweets 1—N tweets (parent/reply) → reply **Tree**
- follows: M—N users (directed) → **Graph**
- users 1—N notifications

## 5. Constraints & integrity

- FK enforcement: `PRAGMA foreign_keys = ON` per connection.
- App-level: unique handle, tweet length, avatar mime/size, no self-follow (`follower_id != followee_id` check in service).
- No CHECK on text length in DB (app-level) — documented trade-off.

## 6. Backup

Copy `x.db` (and `uploads/`) per BACKUP_AND_RECOVERY.md. WAL mode optional; default journal mode OK for demo.

## 7. Capacity at seed scale

| Table | Rows (seed) | Notes |
|-------|-------------|-------|
| users | 50 | |
| tweets | 200 | |
| follows | ~200–400 | dense enough for BFS demos |
| notifications | 0 (stretch) | |

Well within SQLite comfort zone (millions of rows possible).
