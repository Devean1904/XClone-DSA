# CI_CD_SPECIFICATION.md — Continuous Integration

**Reality:** local-only project; CI is optional quality net, **no CD** (ADR-001).

## 1. Goals

1. Catch broken tests on push.  
2. Keep `flutter analyze` clean.  
3. Never fail on missing emulator (skip E2E in CI).

## 2. Pipeline (GitHub Actions sketch — `.github/workflows/ci.yml`)

```yaml
name: ci
on: [push, pull_request]
jobs:
  server-tests:
    runs-on: windows-latest   # or ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: '3.12' }
      - run: pip install -r requirements.txt
      - run: pytest -q
  flutter-analyze:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: subosito/flutter-action@v2
        with: { channel: stable }
      - run: cd src/mobile && flutter pub get && flutter analyze && flutter test
        # fails gracefully until Phase 6 when mobile/ exists — guard with if: hashFiles
```

Guard: only run flutter job if `src/mobile/pubspec.yaml` exists.

## 3. Local pre-push ritual (substitute for CI before remote exists)

```powershell
pytest -q
cd src/mobile; flutter analyze; flutter test; cd ..\..
git status   # no secrets, no x.db, no uploads
```

## 4. Quality gates

| Gate | Rule |
|------|------|
| Tests | all red → no push to main |
| Secrets | `git diff` manual review; optional `gitleaks` later |
| Docs | phase exit requires continuity file updates (AGENTS) |
| Coverage | informational only v1 |

## 5. Release process (tag)

1. Full regression + TC-E2E on Android & web.  
2. Sign TEST_PLAN §8.  
3. `git tag v1.0-demo`.  
4. Optional: attach APK + `build/web` zip to release.

## 6. CD

**None.** Deployment = local scripts (DEPLOYMENT_GUIDE). If cloud ever added, require new ADR.
