"""XClone-DSA — instrumented data structures (Queue, Stack, Tree, Graph, Trie)."""

from __future__ import annotations

from .avl import AVLTree
from .base import TracedStructure
from .emitter import TraceEmitter, TraceEvent, get_trace_id, new_trace_id, set_trace_id
from .errors import EmptyQueue, EmptyStack
from .graph import Graph
from .queue import TQueue
from .stack import TStack
from .trie import Trie

__all__ = [
    "AVLTree",
    "EmptyQueue",
    "EmptyStack",
    "Graph",
    "TQueue",
    "TStack",
    "TraceEmitter",
    "TraceEvent",
    "TracedStructure",
    "Trie",
    "get_trace_id",
    "new_trace_id",
    "set_trace_id",
]

__version__ = "0.1.0"
