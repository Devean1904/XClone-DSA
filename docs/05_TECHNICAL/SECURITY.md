# SECURITY.md — Security Requirements and Practices

**Context:** Local academic demo — security is *good practice + explainable*, not production-grade. No production credentials ever in repo.

## 1. Threat model (simplified)

| Threat | Vector | Mitigation |
|--------|--------|------------|
| Password disclosure | DB leak, logs | PBKDF2 hashes; never log passwords/hash |
| Session hijack | Stolen JWT | Short TTL (24h demo); HTTPS not used on localhost (documented risk) |
| Unauthorized writes | Missing auth checks | JWT required on all write routes; tests TC-AUTH-* |
| Malicious upload | Huge/malicious files | MIME + 2MB cap; random stored name from user id; no SVG; serve with safe content-type |
| Path traversal | `../` in paths | Server-side path build only from int user id / validated segments; never trust client paths |
| Injection | SQL | Parameterized queries only; no f-string SQL |
| XSS (web) | Tweet text | Flutter Text widgets don't execute HTML; if any HTML surface added later, escape |
| Repo secrets | Commit leak | `.env` gitignored; JWT secret generated per machine; audit check in DOCUMENTATION_AUDIT |
| Tracer spoofing | Remote WS | Bind WS to localhost in demo config; document LAN exposure risk |

## 2. Authentication (FR-001…004)

- PBKDF2-HMAC-SHA256, ≥ 100,000 iterations, 16-byte random salt, stored as `pbkdf2_sha256$iters$salt$hash`.
- JWT HS256 claims: `sub` (user id), `handle`, `iat`, `exp` (+24h).
- Header: `Authorization: Bearer <token>`.
- Secret: `JWT_SECRET` env (≥ 32 random bytes). Dev fallback printed once at startup with warning if unset.

## 3. Authorization

| Route class | Rule |
|-------------|------|
| /auth/*, /health, GET /uploads/*, GET /search, GET /suggest, GET /trending | Public |
| /timeline, POST /tweets, /users/me/avatar, /follow, /suggestions, /notifications | JWT required; resource ownership checked (avatar = self) |
| /trace WS | Localhost-only bind (config flag `TRACE_BIND=127.0.0.1`) |

## 4. Data protection

- No PII beyond profile fields the user provided.
- Logs: traceId, route, status, DSA ops — **never** passwords, tokens, or full JWTs.
- Backups contain hashes only for secrets (BACKUP doc notes sensitivity).

## 5. Transport

- Localhost HTTP/WS only in v1 (ADR-001). Documented residual risk: LAN phone traffic is cleartext — acceptable for demo on trusted Wi-Fi; do not use real personal passwords in seed (use `demo-password-123` documented in seed help).

## 6. Input validation

| Input | Rule |
|-------|------|
| handle | regex, length, lowercased unique |
| password | 8–128 chars |
| tweet text | 1–280 |
| avatar | mime ∈ {image/jpeg, image/png}, ≤ 2,097,152 bytes |
| ids | integer parse; 404 if missing |

## 7. Dependency security

- Minimal third-party Python surface (FastAPI ecosystem only).
- `pip audit` optional in CI (informational).
- Flutter packages: stick to well-known (http, image_picker, provider).

## 8. What we explicitly do NOT claim

- No penetration testing, no WAF, no rate-limit production grade (basic sliding-window limiter optional stretch on /auth only), no HTTPS termination, no account recovery email.

## 9. Secrets inventory

| Secret | Location | Committed? |
|--------|----------|------------|
| JWT_SECRET | `.env` / env var | **No** |
| Seed demo password | `scripts/seed.py` constant (documented) | Yes (demo only) |
| Any API keys | none exist | — |

## 10. Security test hooks

- TC-AUTH-005: hash format check, plaintext absent.
- TC-AUTH-007: protected route without JWT → 401.
- TC-MEDIA-002: oversized upload → 400.
- Manual: attempt `GET /timeline` without token on demo day (expect 401).
