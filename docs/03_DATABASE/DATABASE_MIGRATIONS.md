# DATABASE_MIGRATIONS.md — Schema Evolution and Recovery

## 1. Migration strategy (v1)

**Forward-only, versioned SQL scripts** applied at server startup:

```
src/server/db/migrations/
  001_init.sql
  002_notifications.sql   # when stretch F-25 starts
  ...
```

- `meta.schema_version` stores last applied version.
- `init_schema()` applies any pending files in order inside a transaction; records version.
- No down migrations (demo; restore from backup instead).

## 2. Baseline migration `001_init.sql` (content spec)

```sql
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS meta (
  key TEXT PRIMARY KEY,
  value TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  handle TEXT NOT NULL UNIQUE,
  name TEXT NOT NULL,
  bio TEXT NOT NULL DEFAULT '',
  password_hash TEXT NOT NULL,
  avatar_path TEXT,
  celebrity INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS tweets (
  id INTEGER PRIMARY KEY,
  author_id INTEGER NOT NULL REFERENCES users(id),
  text TEXT NOT NULL,
  parent_id INTEGER REFERENCES tweets(id),
  created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_tweets_author ON tweets(author_id, created_at DESC);

CREATE TABLE IF NOT EXISTS follows (
  follower_id INTEGER NOT NULL REFERENCES users(id),
  followee_id INTEGER NOT NULL REFERENCES users(id),
  created_at TEXT NOT NULL,
  PRIMARY KEY (follower_id, followee_id),
  CHECK (follower_id <> followee_id)
);
CREATE INDEX IF NOT EXISTS idx_follows_followee ON follows(followee_id);

CREATE TABLE IF NOT EXISTS notifications (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL REFERENCES users(id),
  tweet_id INTEGER REFERENCES tweets(id),
  kind TEXT NOT NULL,
  created_at TEXT NOT NULL,
  read INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_notif_user ON notifications(user_id, created_at DESC);

INSERT OR IGNORE INTO meta(key, value) VALUES ('schema_version', '1');
```

*(Exact file created in TASK-004; this spec is the source of truth.)*

## 3. Migration workflow

| Step | Action |
|------|--------|
| 1 | Author `NNN_description.sql` (forward only) |
| 2 | Bump expectations in DATA_DICTIONARY if fields change |
| 3 | Add/adjust TC-DB tests |
| 4 | Startup applies automatically; log `applied migration NNN` |
| 5 | Update CHANGELOG.md |

## 4. Seed / reset procedures

```powershell
# Seed fresh (fails if users exist without --reset)
python scripts/seed.py --users 50 --tweets 200

# Full reset (destructive — demo only)
python scripts/seed.py --reset
# drops/recreates schema via migrations, then seeds
```

`seed.py` must be idempotent with `--reset` and safe without (AC-F22-1).

## 5. Backup procedure

1. Stop server (or `sqlite3 x.db ".backup backup/x-YYYYMMDD.db"`).  
2. Copy `x.db` + `uploads/` to backup folder.  
3. Document date in change log if manual.

See BACKUP_AND_RECOVERY.md for schedule and restore.

## 6. Restore procedure

1. Stop server.  
2. Replace `x.db` with backup file.  
3. Restore `uploads/` tree if needed.  
4. Start server; verify `GET /health`, login seed user.  
5. In-memory structures rebuild on boot (graph load; trie/avl may need `scripts/reindex.py` — Phase 8).

## 7. Recovery from partial failure

| Failure | Recovery |
|---------|----------|
| Migration fails mid-transaction | Transaction rolls back; fix SQL; restart |
| Corrupt x.db | Restore backup; if none, `--reset` + seed (lose custom demo data) |
| Missing uploads file | Avatar 404 → user re-uploads; DB row remains |
| Disk full | Free space; restart; verify integrity `PRAGMA integrity_check` |

## 8. Schema change policy

- Never edit applied migration files — only add new ones.  
- Breaking API+DB changes: coordinate TASK update + OpenAPI bump + DATA_DICTIONARY update in same session.  
- `schema_version` mismatch with code: server refuses to start with clear error (implement Phase 2).
