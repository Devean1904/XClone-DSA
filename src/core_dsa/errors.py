"""Domain exceptions for instrumented data structures."""

from __future__ import annotations


class EmptyQueue(Exception):
    """Raised when dequeuing or peeking an empty TQueue."""


class EmptyStack(Exception):
    """Raised when popping or peeking an empty TStack."""
