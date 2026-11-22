# KNOWN_BUGS.md — Open Defects

> Only real, observed issues. No code yet → empty except documentation notes.

## Open bugs

| ID | Title | Severity | Phase found | Status | Notes |
|----|-------|----------|-------------|--------|-------|
| — | — | — | — | — | No application bugs (no code) |

## Documentation issues (tracked, non-blocking)

| ID | Title | Severity | Status | Resolution plan |
|----|-------|----------|--------|-----------------|
| DOC-001 | OpenAPI is draft until Phase 2 code exists | S3 | Open | Verify paths against implementation in TASK-004; update yaml |
| DOC-002 | Snowflake bit layout may be simplified at implementation | S3 | Open | Confirm final layout in TASK-005; sync DATA_DICTIONARY |
| DOC-003 | Like/retweet APIs excluded; cards show static seed engagement | S3 | Open | Confirm with panel expectations; else add FR in future backlog |
| DOC-004 | Notification feature FR-080 stretch — may never be CUT formally | S3 | Open | At Phase 10, mark CUT or DONE in FEATURE_STATUS |

## Fixed bugs

| ID | Title | Fix version |
|----|-------|-------------|
| — | — | — |

## How to add a bug

1. Reproduce with steps.  
2. Capture trace_id / console output.  
3. Add row with severity S1–S3.  
4. S1 blocks milestone; fix before phase exit.  
5. Move to Fixed with version/date when verified.
