"""Complexity & Educational Explanation Pane (FR-064).

Displays:
1. Operational Time Complexity (Best / Avg / Worst)
2. In-depth Educational Explanations:
   - Why this specific DSA is used & best suited
   - How the algorithm works in this feature
"""

from __future__ import annotations

from typing import Any

# Deep educational knowledge base explaining why each DSA is most suited for its feature
_DSA_DEEP_KNOWLEDGE: dict[str, dict[str, str]] = {
    "Queue": {
        "title": "FIFO Queue (Per-User Timeline & Asynchronous Ingestion Pipeline)",
        "why_used": "Preserves strict chronological ordering (First-In, First-Out) and decouples high-volume HTTP writes from slow follower fan-out background processing.",
        "how_it_works": "1. Post Ingestion: New tweets are pushed into an Ingest FIFO Queue in O(1). Workers pop jobs asynchronously.\n2. Fan-out: Workers push the tweet ID into each follower's bounded Timeline Queue (capped at 800).\n3. DMs: Direct message conversations use per-pair FIFO queues to deliver chat chronologically."
    },
    "Stack": {
        "title": "LIFO Stack (Call Frame Tracing, Route Navigation & Compose Undo)",
        "why_used": "Enforces Last-In, First-Out lifecycle semantics, making it ideal for nested request middleware, view navigation history, and reversible user actions.",
        "how_it_works": "1. Request Tracing: Middleware pushes a stack frame when entering an endpoint and pops it upon exit, measuring exact wall-clock latency.\n2. Compose Undo: Each keystroke pushes state to an undo stack; clicking Undo pops the last delta in O(1).\n3. Navigator: Flutter router manages screen transitions using the platform back-stack."
    },
    "Trie": {
        "title": "Prefix Tree / Trie (Instant Tweet Search & Query Autocomplete)",
        "why_used": "Shared common prefix traversal guarantees O(L) lookup time where L is query length, completely independent of total indexed tweets (N).",
        "how_it_works": "1. Ingestion: Workers extract tokens and hashtags, traversing down characters (root -> 'a' -> 'i') in O(L).\n2. Search: Query descends the tree to reach the terminal prefix node, then collects posting lists of matching tweet IDs in milliseconds."
    },
    "AVL": {
        "title": "Self-Balancing AVL Tree (Dynamic Trending Topics & Top-K Leaderboard)",
        "why_used": "Strict balance condition (|balance factor| <= 1) guarantees worst-case O(log N) heights, preventing degenerate O(N) linked-list skew under heavy hashtag frequency updates.",
        "how_it_works": "1. Topic Scoring: As hashtags are tweeted, scores are incremented and upserted in O(log N).\n2. Rotations (LL, RR, LR, RL): Tree auto-rebalances whenever subtree height difference exceeds 1.\n3. Top-10 Retrieval: Reverse in-order traversal (right -> node -> left) extracts the top-K highest frequency topics in O(log N + K)."
    },
    "Graph": {
        "title": "Directed Adjacency Graph (Social Network & Who-To-Follow BFS)",
        "why_used": "Efficiently models non-linear asymmetric relationships (A follows B does not mean B follows A) with O(1) edge additions and rapid neighborhood graph traversal.",
        "how_it_works": "1. Following: Adds a directed edge in O(1) in the outgoing and incoming adjacency lists.\n2. Who to Follow: Executes a 2-hop Breadth-First Search (BFS) to find friends-of-friends, ranking candidates by count of mutual neighbors."
    },
    "Tree": {
        "title": "Hierarchical Directory Tree (Sharded Avatar Media Storage)",
        "why_used": "Prevents OS filesystem inode saturation in a single directory by sharding files across multi-level directory paths based on image hashes.",
        "how_it_works": "Hashes the image filename into prefix folders (e.g., uploads/a1/b2/image.png) and traverses the folder hierarchy in O(depth) where depth is fixed."
    },
    "Frame": {
        "title": "Request Frame Stack (Middleware Correlation & Observability)",
        "why_used": "Correlates backend execution flow and binds context variables across async worker boundaries.",
        "how_it_works": "Pushes correlation trace_id on request entry and pops on exit, computing duration_ms and emitting event to the live WebSocket Tracer."
    }
}


class ComplexityPane:
    """Bottom and side panel providing complexity metrics and rich DSA educational insights."""

    def __init__(self, master: Any) -> None:
        import tkinter as tk
        from tkinter import ttk

        self.frame = ttk.Frame(master)
        self.frame.pack(fill="both", expand=True, padx=6, pady=4)

        # Top Bar: Complexity Badges & Quick Action
        top_bar = ttk.Frame(self.frame)
        top_bar.pack(fill="x", side="top", pady=(0, 4))

        self.op = tk.StringVar(value="op: —")
        self.best = tk.StringVar(value="best: —")
        self.avg = tk.StringVar(value="avg: —")
        self.worst = tk.StringVar(value="worst: —")

        for var, color in (
            (self.op, "#7856FF"),
            (self.best, "#00BA7C"),
            (self.avg, "#FF7A00"),
            (self.worst, "#F4212E")
        ):
            badge = tk.Label(top_bar, textvariable=var, font=("Segoe UI", 9, "bold"), fg=color, padx=6)
            badge.pack(side="left")

        self.why = tk.StringVar(value="")
        ttk.Label(top_bar, textvariable=self.why, font=("Segoe UI", 9, "italic"), foreground="#B7C4D1").pack(
            side="left", padx=12, fill="x", expand=True
        )

        # Bottom Detail Box: Rich explanation of why this DSA is best suited and how it works
        self.detail_frame = tk.Frame(self.frame, bg="#161B22", relief="solid", bd=1)
        self.detail_frame.pack(fill="both", expand=True, pady=2)

        self.explanation_title = tk.StringVar(value="DSA Architecture & Why It Is Used")
        tk.Label(
            self.detail_frame,
            textvariable=self.explanation_title,
            font=("Segoe UI", 9, "bold"),
            fg="#58A6FF",
            bg="#161B22",
            anchor="w"
        ).pack(fill="x", padx=8, pady=(4, 2))

        self.explanation_text = tk.Text(
            self.detail_frame,
            wrap="word",
            height=4,
            font=("Segoe UI", 9),
            bg="#161B22",
            fg="#C9D1D9",
            relief="flat",
            state="disabled"
        )
        self.explanation_text.pack(fill="both", expand=True, padx=8, pady=(0, 4))

    def show(self, dsa: dict[str, Any]) -> None:
        dsa = dsa or {}
        dsa_type = str(dsa.get("type", "—"))
        self.op.set(f"DSA: {dsa_type}.{dsa.get('op', '—')}")
        self.best.set(f"Best: {dsa.get('best', '—')}")
        self.avg.set(f"Avg: {dsa.get('avg', '—')}")
        self.worst.set(f"Worst: {dsa.get('worst', '—')}")
        self.why.set(str(dsa.get("why", "")))

        # Look up rich explanation
        info = _DSA_DEEP_KNOWLEDGE.get(dsa_type)
        if not info:
            for k in _DSA_DEEP_KNOWLEDGE:
                if k.lower() in dsa_type.lower():
                    info = _DSA_DEEP_KNOWLEDGE[k]
                    break

        if info:
            self.explanation_title.set(f"WHY {dsa_type.upper()} IS USED IN THIS FEATURE:")
            content = f"• Why Best Suited: {info['why_used']}\n• How It Works Here: {info['how_it_works']}"
        else:
            self.explanation_title.set(f"DSA Operation Overview ({dsa_type}):")
            content = f"Operation: {dsa.get('op', 'N/A')}\nPurpose: {dsa.get('why', 'Processes backend structure updates.')}"

        self.explanation_text.config(state="normal")
        self.explanation_text.delete("1.0", "end")
        self.explanation_text.insert("1.0", content)
        self.explanation_text.config(state="disabled")

    def clear(self) -> None:
        self.show({})
