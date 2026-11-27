"""TracedStructure — base class for every instrumented DSA structure."""

from __future__ import annotations

import threading
from abc import ABC, abstractmethod
from typing import Any

from .emitter import TraceEmitter, TraceEvent, get_trace_id, new_trace_id

# Full code blocks shown in the Tracer code pane — the actual method bodies
# of each instrumented operation (not one-line hints).
_CODE_SNIPPETS: dict[str, str] = {
    "enqueue": (
        "def enqueue(self, item, *, evict_if_full=None):\n"
        "    with self.lock:\n"
        "        self._items.append(item)            # tail insert — O(1)\n"
        "        evicted = 0\n"
        "        if evict_if_full is not None:\n"
        "            while len(self._items) > evict_if_full:\n"
        "                self._items.popleft()        # drop oldest — O(1)\n"
        "                evicted += 1\n"
        "        self._op('enqueue', 'O(1)', 'O(1)', 'O(1)', ...)"
    ),
    "dequeue": (
        "def dequeue(self):\n"
        "    with self.lock:\n"
        "        if not self._items:\n"
        "            raise EmptyQueue(self.name)\n"
        "        item = self._items.popleft()        # head remove — O(1)\n"
        "        self._op('dequeue', 'O(1)', 'O(1)', 'O(1)', ...)\n"
        "        return item"
    ),
    "peek": (
        "def peek(self):\n"
        "    with self.lock:\n"
        "        if not self._items:\n"
        "            raise EmptyQueue(self.name)\n"
        "        item = self._items[0]               # read head, no remove — O(1)\n"
        "        self._op('peek', 'O(1)', 'O(1)', 'O(1)', ...)\n"
        "        return item"
    ),
    "push": (
        "def push(self, item):\n"
        "    with self.lock:\n"
        "        self._items.append(item)            # top insert — O(1)\n"
        "        self._op('push', 'O(1)', 'O(1)', 'O(1)', ...)"
    ),
    "pop": (
        "def pop(self):\n"
        "    with self.lock:\n"
        "        if not self._items:\n"
        "            raise EmptyStack(self.name)\n"
        "        item = self._items.pop()            # top remove — O(1)\n"
        "        self._op('pop', 'O(1)', 'O(1)', 'O(1)', ...)\n"
        "        return item"
    ),
    "insert": (
        "def insert(self, word, payload_id):\n"
        "    node = self._root\n"
        "    for ch in word.casefold():             # walk/create path — O(len)\n"
        "        if ch not in node.children:\n"
        "            node.children[ch] = _Node()\n"
        "        node = node.children[ch]\n"
        "    node.is_end = True\n"
        "    if payload_id not in node.posting:\n"
        "        node.posting.append(payload_id)    # posting list append\n"
        "    self._op('insert', 'O(len)', 'O(len)', 'O(len)', ...)"
    ),
    "search": (
        "def search(self, word):\n"
        "    node = self._root\n"
        "    for ch in word.casefold():             # walk path — O(len)\n"
        "        if ch not in node.children:\n"
        "            return False\n"
        "        node = node.children[ch]\n"
        "    return node.is_end                     # exact-word check"
    ),
    "prefix_search": (
        "def prefix_search(self, prefix, limit=10):\n"
        "    node = self._walk(prefix.casefold())   # walk to prefix node — O(len)\n"
        "    results = []\n"
        "    if node is not None:\n"
        "        self._collect(node, prefix, results, limit)   # DFS completions\n"
        "    results.sort()\n"
        "    return results[:limit]"
    ),
    "postings": (
        "def postings(self, prefix):\n"
        "    node = self._walk(prefix.casefold())   # walk path — O(len)\n"
        "    if node is None or not node.is_end:\n"
        "        return []\n"
        "    return list(node.posting)              # stored tweet-id list"
    ),
    "upsert": (
        "def upsert(self, key, score):\n"
        "    self._root = self._insert(self._root, key, score)   # BST insert/update\n"
        "    # _insert recurses down, then on the way back up:\n"
        "    self._update(node)                     # refresh height\n"
        "    balance = self._bf(node)               # h(left) - h(right)\n"
        "    if balance > 1:                        # left-heavy\n"
        "        return self._rotate_right(node)    # LL or LR\n"
        "    if balance < -1:                       # right-heavy\n"
        "        return self._rotate_left(node)     # RR or RL\n"
        "    # → O(log n) height, balance factor kept in {-1,0,1}"
    ),
    "top_k": (
        "def top_k(self, k):\n"
        "    pairs = []\n"
        "    self._inorder_collect(self._root, pairs)   # in-order walk — O(n)\n"
        "    pairs.sort(key=lambda p: p[1], reverse=True)  # score desc — O(n log n)\n"
        "    return pairs[:k]                       # take top k"
    ),
    "get": (
        "def get(self, key):\n"
        "    node = self._root\n"
        "    while node is not None:               # BST walk — O(log n)\n"
        "        if key < node.key:\n"
        "            node = node.left\n"
        "        elif key > node.key:\n"
        "            node = node.right\n"
        "        else:\n"
        "            return node.score\n"
        "    return None"
    ),
    "height": (
        "def height(self):\n"
        "    return self._root.height if self._root else 0   # cached — O(1)"
    ),
    "add_vertex": (
        "def add_vertex(self, u):\n"
        "    if u not in self._out:                 # allocate if missing — O(1)\n"
        "        self._out[u] = set()\n"
        "        self._in[u] = set()"
    ),
    "add_edge": (
        "def add_edge(self, u, v):\n"
        "    self._ensure(u); self._ensure(v)\n"
        "    self._out[u].add(v)                   # u follows v — O(1)\n"
        "    self._in[v].add(u)                    # v follower of u — O(1)"
    ),
    "remove_edge": (
        "def remove_edge(self, u, v):\n"
        "    if u in self._out and v in self._out[u]:\n"
        "        self._out[u].discard(v)            # O(1)\n"
        "        self._in[v].discard(u)             # O(1)"
    ),
    "neighbors": (
        "def neighbors(self, u):\n"
        "    return sorted(self._out[u])            # copy out-set — O(deg)"
    ),
    "in_neighbors": (
        "def in_neighbors(self, u):\n"
        "    return sorted(self._in[u])             # copy in-set — O(deg)"
    ),
    "degree": (
        "def degree(self, u):\n"
        "    return len(self._out[u])               # out-degree — O(1)"
    ),
    "bfs_depth": (
        "def bfs_depth(self, u, max_depth=2):\n"
        "    seen, order = {u}, []\n"
        "    frontier = deque([(u, 0)])\n"
        "    while frontier:                        # layer-by-layer — O(V+E)\n"
        "        node, depth = frontier.popleft()\n"
        "        if depth >= max_depth:\n"
        "            continue\n"
        "        for nxt in sorted(self._out.get(node, ())):\n"
        "            if nxt not in seen:\n"
        "                seen.add(nxt); order.append(nxt)\n"
        "                frontier.append((nxt, depth + 1))\n"
        "    return order"
    ),
    "common_neighbors": (
        "def common_neighbors(self, u, v):\n"
        "    return sorted(self._out[u] & self._out[v])   # set intersection — O(min(deg))"
    ),
    "rotate": (
        "def _rotate_right(self, y):               # LL case\n"
        "    x = y.left; t2 = x.right\n"
        "    x.right = y; y.left = t2              # rewire pointers — O(1)\n"
        "    self._update(y); self._update(x)       # refresh heights\n"
        "    return x\n"
        "# symmetric _rotate_left for RR case; restores balance ∈ {-1,0,1}"
    ),
    "snapshot": (
        "def snapshot(self):\n"
        "    return copy of current structure       # read-only view for GUI"
    ),
    "update_vertex": (
        "def update_profile(user_id, *, name=None, bio=None):\n"
        "    row = get_user_row(user_id)            # graph vertex lookup\n"
        "    if row is None:\n"
        "        raise NotFound('user not found')\n"
        "    sets, params = [], []\n"
        "    if name is not None:\n"
        "        name = name.strip()\n"
        "        if not 1 <= len(name) <= 50:\n"
        "            raise Validation('name must be 1-50 characters')\n"
        "        sets.append('name=?'); params.append(name)\n"
        "    if bio is not None:\n"
        "        bio = bio.strip()\n"
        "        if len(bio) > 160:\n"
        "            raise Validation('bio must be ≤ 160 characters')\n"
        "        sets.append('bio=?'); params.append(bio)\n"
        "    if not sets:\n"
        "        raise Validation('nothing to update')\n"
        "    params.append(user_id)\n"
        "    db.execute(f\"UPDATE users SET {', '.join(sets)} WHERE id=?\",\n"
        "               tuple(params))              # mutate vertex attributes\n"
        "    return profile_of(get_user_row(user_id))"
    ),
}


class TracedStructure(ABC):
    """Base for instrumented structures. Every public op calls `_op` once after success."""

    dsa_type: str = "Unknown"

    def __init__(self, name: str, emitter: TraceEmitter) -> None:
        self.name = name
        self.emitter = emitter
        self.lock = threading.RLock()

    def _op(
        self,
        op: str,
        best: str,
        avg: str,
        worst: str,
        why: str,
        state: dict[str, Any],
        *,
        interaction: str = "",
        endpoint: str = "",
        block_id: str = "",
    ) -> None:
        """Emit one trace event for a completed public operation."""
        event = TraceEvent(
            trace_id=get_trace_id() or new_trace_id(),
            interaction=interaction or f"{self.dsa_type}.{op}",
            endpoint=endpoint,
            block_id=block_id or f"{self.name}.{op}",
            code_snippet=_CODE_SNIPPETS.get(op, f"# {self.dsa_type}.{op}"),
            dsa={
                "type": self.dsa_type,
                "op": op,
                "best": best,
                "avg": avg,
                "worst": worst,
                "why": why,
            },
            state=state,
        )
        self.emitter.emit(event)

    @abstractmethod
    def snapshot(self) -> dict[str, Any]:
        """Read-only, JSON-serializable view of current state."""
        raise NotImplementedError
