# BACKUP_AND_RECOVERY.md — Data Protection for Demo

## 1. What to back up

| Asset | Criticality | Method |
|-------|-------------|--------|
| `x.db` | High (demo state) | file copy / SQLite backup API |
| `uploads/` | Medium | folder copy |
| Source + docs | High (project) | git commits + periodic ZIP |
| `.env` | Low (dev) | local copy **outside** repo if needed; never commit |
| Seed reproducibility | High | `scripts/seed.py` can rebuild demo data |

## 2. Backup schedule

| When | What |
|------|------|
| Before each phase exit | git commit |
| Before demo day | copy `x.db` + `uploads/` → `backups/pre-demo-YYYYMMDD/` |
| After demo (optional) | same |
| Weekly during dev | `git push` to private remote if available |

## 3. Backup commands

```powershell
# consistent SQLite copy (server stopped preferred)
Copy-Item x.db "backups\x-$(Get-Date -Format yyyyMMdd).db"
Copy-Item -Recurse uploads "backups\uploads-$(Get-Date -Format yyyyMMdd)"
# or online backup
sqlite3 x.db ".backup backups/x-online.db"   # if sqlite3 CLI installed
```

## 4. Restore procedure

1. Stop server and Tracer.  
2. Replace `x.db` with backup file.  
3. Restore `uploads/` tree if needed.  
4. Start server; `GET /health`; login seed user.  
5. If in-memory structures empty/stale: restart server (graph reloads from follows; run `scripts/reindex.py` when it exists for Trie/AVL).  
6. Verify: timeline shows tweets; search works.

## 5. Disaster scenarios

| Scenario | Recovery time | RTO target (demo) | Action |
|----------|---------------|-------------------|--------|
| x.db corrupt | minutes | 15 min | restore latest backup; else `--reset` + seed |
| uploads missing | minutes | 15 min | restore folder; avatars re-fetch |
| Full project loss | hours | same day | clone git + `.env` recreate + seed |
| Emulator broken | minutes | 10 min | cold boot emulator or switch to web build |
| PC Wi-Fi issues | n/a | — | localhost still works; airplane mode test proves it |

## 6. Integrity checks

```powershell
# after restore
python -c "import sqlite3; c=sqlite3.connect('x.db'); print(c.execute('PRAGMA integrity_check').fetchone()); print(c.execute('PRAGMA foreign_key_check').fetchall())"
```

Expect `('ok',)` and `[]`.

## 7. What we do NOT back up

- Tracer ring buffer (ephemeral).  
- venv / build artifacts (rebuildable).  
- Secrets in logs (must not exist).
