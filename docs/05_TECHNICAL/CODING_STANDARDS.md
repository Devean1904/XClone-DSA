# CODING_STANDARDS.md — Style and Engineering Rules

## 1. Languages & versions

| Codebase | Standard |
|----------|----------|
| Python | 3.11+, type hints on public APIs, `ruff`/`black`-compatible formatting (line length 100) |
| Dart/Flutter | Dart 3, `flutter analyze` zero errors, use `final` where possible |
| C++ (cpp_reference) | C++17, no raw `new`, RAII, compile with `-Wall -Wextra` |

## 2. Python conventions

```python
# Module docstring: one line purpose
from __future__ import annotations

class TweetService:
    """Creates tweets and drives the ingest pipeline."""

    def create(self, author_id: int, text: str) -> int:
        """Return accepted job id / tweet id. Raises Validation on bad input."""
        ...
```

- Names: `snake_case` functions/vars, `PascalCase` classes, `UPPER_SNAKE` constants.
- Exceptions: domain errors in `server/errors.py` (`NotFound`, `Conflict`, `Validation`, `Unauthorized`); routes map to HTTP.
- No bare `except:`; log with `logging.getLogger(__name__)`.
- Every structure public method: call `_op(...)` after successful mutation/query (trace requirement).
- Docstrings: purpose + complexity for DSA methods:

```python
def enqueue(self, item: T) -> None:
    """Append to tail. Time O(1). Space O(1) amortized."""
```

- Imports: stdlib → third-party → local; no circular imports (dependency rules in MODULE_SPECIFICATIONS §13).

## 3. Dart/Flutter conventions

- Files: `snake_case.dart`; classes `PascalCase`.
- All async UI: handle loading/error/empty states (UI_UX_SPEC §4).
- API calls only via `api_client.dart` (single place for base URL + JWT).
- No `print` in release path; use `debugPrint`.
- Widget tests for shared widgets; keep business logic out of widgets.

## 4. C++ mirror conventions

- Header-only per structure + `main.cpp` demo.
- Mirror **method names** of Python (`enqueue`, `push`, `insert`, `upsert`, `add_edge`) for easy viva mapping.
- Print complexity notes in demo output.

## 5. Git commit style

```
feat(core): TQueue with cap eviction and tests
fix(server): timeline merge order for celebrity fan-in
docs(design): update DATA_DICTIONARY snowflake layout
test(api): TC-TL-003 celebrity no-push
chore: phase 0 bootstrap
```

Conventional-ish prefixes: `feat|fix|docs|test|chore|refactor` + scope.

## 6. Testing rules

- New FR → new/updated TC in TEST_CASES.md + code test.
- Structure changes → update complexity claims in SRS/FEATURE docs if behavior changes.
- Never delete a failing test without an ADR explaining the requirement change.

## 7. Documentation rules (continuity)

After each meaningful milestone, update **all**: `PROJECT_STATE.md`, `CHANGELOG.md`, `docs/06_DEVELOPMENT/FEATURE_STATUS.md`, `NEXT_TASK.md`. Only mark DONE what you ran.

## 8. Security rules (coding-level)

- Parameterized SQL only.
- Never log secrets/tokens/passwords.
- No `eval`, no shell=True with user input.
- Uploads: validate before write; paths built server-side only.

## 9. Performance rules (demo scale)

- No premature optimization; but **never** remove complexity annotations or trace calls for speed without ADR.
- Batch DB reads in timeline hydration (`WHERE id IN (...)` with chunks ≤ 100).

## 10. File header (optional license line)

Academic project — no proprietary license headers required. Keep `README.md` attribution.
