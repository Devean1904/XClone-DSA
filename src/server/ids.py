"""Snowflake-style time-sortable IDs (ADR-006)."""

from __future__ import annotations

import threading
import time

# Custom epoch: 2026-01-01T00:00:00Z in milliseconds
EPOCH_MS = 1_767_225_600_000
WORKER_ID = 1
_SEQUENCE_MASK = 0xFFF  # 12 bits → 4096 ids/ms
_LOCK = threading.Lock()
_seq = 0


def next_snowflake() -> int:
    """Return a 64-bit id: (ms since epoch) << 22 | worker << 12 | seq. Monotonic-ish."""
    global _seq
    with _LOCK:
        now_ms = int(time.time() * 1000) - EPOCH_MS
        _seq = (_seq + 1) & _SEQUENCE_MASK
        return (now_ms << 22) | (WORKER_ID << 12) | _seq


def snowflake_timestamp_ms(tweet_id: int) -> int:
    """Extract millisecond timestamp (since epoch) from a snowflake id."""
    return (tweet_id >> 22) + EPOCH_MS
