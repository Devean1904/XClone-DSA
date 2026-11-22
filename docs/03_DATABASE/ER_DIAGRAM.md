# ER_DIAGRAM.md — Entity Relationship Diagram

## Mermaid ER diagram

```mermaid
erDiagram
    USERS ||--o{ TWEETS : authors
    USERS ||--o{ FOLLOWS : "follows as follower"
    USERS ||--o{ FOLLOWS : "followed as followee"
    USERS ||--o{ NOTIFICATIONS : receives
    TWEETS ||--o{ TWEETS : "reply parent"
    TWEETS ||--o{ NOTIFICATIONS : references
    TWEETS }o--|| USERS : "author_id"

    USERS {
        integer id PK
        text handle UK
        text name
        text bio
        text password_hash
        text avatar_path
        integer celebrity
        text created_at
    }
    TWEETS {
        integer id PK "snowflake 64-bit"
        integer author_id FK
        text text
        integer parent_id FK "nullable reply"
        text created_at
    }
    FOLLOWS {
        integer follower_id PK_FK
        integer followee_id PK_FK
        text created_at
    }
    NOTIFICATIONS {
        integer id PK
        integer user_id FK
        integer tweet_id FK
        text kind
        text created_at
        integer read
    }
    META {
        text key PK
        text value
    }
```

## Relationship notes

| Relationship | Cardinality | On delete (app policy) |
|--------------|-------------|------------------------|
| users → tweets | 1:N | Deleting users out of scope v1 (no delete API) |
| tweets → tweets (parent) | 1:N tree | Reply tree; no cascade delete v1 |
| follows | M:N directed | Unfollow deletes edge row only (ADR-011) |
| users → notifications | 1:N | Cascade delete if user deleted (future) |

## Graph ↔ SQL mapping

```mermaid
flowchart LR
  subgraph SQL
    F[follows table]
  end
  subgraph Memory["Graph - adjacency"]
    OUT[out[u] = set following]
    IN[in[u] = set followers]
  end
  F -->|boot load: add_edge both| OUT
  F -->|boot load| IN
  OUT -->|write on follow/unfollow| F
```

## Timeline queue ↔ SQL mapping

- **Write path:** fan-out writes only to memory queues (fast).
- **Read path:** queue peek → tweet ids → `SELECT ... FROM tweets WHERE id IN (...)`.
- **Rebuild:** last 800 ids per user from follows×tweets ordered by id desc.

## Integrity checks (test-time)

1. `PRAGMA foreign_key_check` → empty after seed.  
2. No `(u,u)` rows in follows.  
3. Tweet author exists.  
4. Count users = 50, tweets ≥ 200 after `scripts/seed.py` (AC-F22-1).
