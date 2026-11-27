"""Code pane: snippet + syntax highlighting + file location + Python/C++ toggle."""

from __future__ import annotations

import re
from typing import Any

# ADR-015: static C++ mapping for common Python snippets (not compiled at runtime).
_CPP_MAP: list[tuple[str, str]] = [
    ("self._items.append(item)", "items_.push_back(item);"),
    ("self._items.popleft()", "auto item = items_.front(); items_.pop_front();"),
    ("self._items.pop()", "auto item = items_.back(); items_.pop_back();"),
    ("self._items[0]", "items_.front()"),
    ("return self._items[0]", "return items_.front();"),
    ("node.children[ch] = Node()", "node->children[ch] = std::make_unique<Node>();"),
    ("walk(prefix); collect(limit)", "walk(prefix); collect(out, limit);"),
    ("return node.is_end", "return node->is_end;"),
    ("rebalance()", "rebalance();"),
    ("inorder_desc(limit=k)", "inorder_desc(out, k);"),
    ("self._out[u].add(v)", "out_[u].insert(v);"),
    ("self._in[v].add(u)", "in_[v].insert(u);"),
    ("graph.add_edge(a, b)", "graph.addEdge(a, b);"),
    ("layer-by-layer walk up to max_depth", "bfs layers up to max_depth;"),
]

# File location mapping for known blocks and endpoints
_LOCATION_MAP: dict[str, str] = {
    "queue.enqueue": "src/core_dsa/queue.py : enqueue()",
    "queue.dequeue": "src/core_dsa/queue.py : dequeue()",
    "stack.push": "src/core_dsa/stack.py : push()",
    "stack.pop": "src/core_dsa/stack.py : pop()",
    "trie.insert": "src/core_dsa/trie.py : insert()",
    "trie.search": "src/core_dsa/trie.py : search()",
    "trie.prefix_search": "src/core_dsa/trie.py : prefix_search()",
    "avl.upsert": "src/core_dsa/avl.py : upsert()",
    "avl.rotation": "src/core_dsa/avl.py : _rotate()",
    "avl.top_k": "src/core_dsa/avl.py : top_k()",
    "graph.add_edge": "src/core_dsa/graph.py : add_edge()",
    "graph.bfs": "src/core_dsa/graph.py : bfs()",
    "graph.common_neighbors": "src/core_dsa/graph.py : common_neighbors()",
    "frame.enter": "src/server/middleware/trace_frame.py : dispatch()",
    "frame.exit": "src/server/middleware/trace_frame.py : dispatch()",
    "auth.init_structures": "src/server/services/auth_svc.py : signup()",
    "tweet.enqueue_ingest": "src/server/services/tweet_svc.py : create()",
    "ingest.store": "src/server/workers/pipeline.py : _process_ingest()",
    "fanout.push": "src/server/workers/pipeline.py : _process_fanout()",
    "fanout.skip": "src/server/workers/pipeline.py : _process_fanout()",
    "index.insert": "src/server/workers/pipeline.py : _process_index()",
    "trending.upsert": "src/server/workers/pipeline.py : _process_trending()",
    "queue.peek+celebrity.merge": "src/server/services/timeline_svc.py : get_home()",
    "graph.add_edge+backfill": "src/server/services/graph_svc.py : follow()",
    "graph.remove_edge": "src/server/services/graph_svc.py : unfollow()",
    "graph.2hop_bfs": "src/server/services/graph_svc.py : suggestions()",
    "search.prefix_lookup": "src/server/services/search_svc.py : search_tweets()",
    "search.autocomplete": "src/server/services/search_svc.py : autocomplete()",
    "trending.top10": "src/server/services/search_svc.py : get_trending()",
    "media.tree_walk": "src/server/services/media_svc.py : save_avatar()",
    "chat.fifo_enqueue": "src/server/services/chat_svc.py : send_message()",
    "chat.fifo_peek": "src/server/services/chat_svc.py : get_thread()",
}


class CodePane:
    """Text widget showing active snippet with syntax highlighting and file path box."""

    def __init__(self, master: Any) -> None:
        import tkinter as tk
        from tkinter import ttk

        self.frame = ttk.Frame(master)
        self.frame.pack(fill="both", expand=True)

        # Header bar: Title on left, C++/Python toggle on right
        bar = ttk.Frame(self.frame)
        bar.pack(fill="x", padx=4, pady=2)
        self.title_var = tk.StringVar(value="(no block)")
        ttk.Label(bar, textvariable=self.title_var, font=("Segoe UI", 10, "bold")).pack(side="left")
        self.lang = "python"
        self.toggle_btn = ttk.Button(bar, text="C++", command=self.toggle_lang)
        self.toggle_btn.pack(side="right")

        # Distinct File Location Box (as requested)
        loc_box = tk.Frame(self.frame, bg="#161B22", relief="solid", bd=1)
        loc_box.pack(fill="x", padx=4, pady=2)
        tk.Label(loc_box, text="FILE LOCATION:", font=("Consolas", 8, "bold"), fg="#58A6FF", bg="#161B22").pack(side="left", padx=6, pady=3)
        self.location_var = tk.StringVar(value="Waiting for event...")
        tk.Label(loc_box, textvariable=self.location_var, font=("Consolas", 9), fg="#7EE787", bg="#161B22").pack(side="left", padx=4, pady=3)

        # Summary Info Label
        self.info_var = tk.StringVar(value="")
        info = ttk.Label(
            self.frame,
            textvariable=self.info_var,
            wraplength=760,
            justify="left",
            foreground="#B7C4D1",
        )
        info.pack(fill="x", padx=6, pady=(0, 2))

        # Main Code & Algorithm Display Text Area
        self.text = tk.Text(
            self.frame,
            wrap="none",
            font=("Consolas", 10),
            state="disabled",
            bg="#0D1117",
            fg="#E6EDF3",
            insertbackground="#E6EDF3",
            relief="flat",
        )
        self.text.pack(fill="both", expand=True, padx=4, pady=4)

        # Syntax & Logic Highlight Tags
        self.text.tag_configure("hl", background="#1F6FEB", foreground="#FFFFFF", font=("Consolas", 10, "bold"))
        self.text.tag_configure("kw", foreground="#FF7B72", font=("Consolas", 10, "bold"))  # def, class, return, if, for...
        self.text.tag_configure("fn", foreground="#D2A8FF")                                   # function names
        self.text.tag_configure("comment", foreground="#8B949E", font=("Consolas", 10, "italic"))
        self.text.tag_configure("str", foreground="#A5D6FF")
        self.text.tag_configure("dsa_focus", foreground="#FFA657", font=("Consolas", 10, "bold"))

        self._py_snippet = ""
        self._block_id = ""
        self._line = 1

    def show(
        self,
        block_id: str,
        snippet: str,
        line: int = 1,
        dsa: dict[str, Any] | None = None,
        endpoint: str = "",
    ) -> None:
        self._block_id = block_id
        self._py_snippet = snippet or ""
        self._line = max(1, line)
        self.title_var.set(block_id or "(block)")
        dsa = dsa or {}

        # Resolve File Location
        loc = _LOCATION_MAP.get(block_id)
        if not loc:
            if "queue" in block_id:
                loc = "src/core_dsa/queue.py"
            elif "stack" in block_id:
                loc = "src/core_dsa/stack.py"
            elif "trie" in block_id:
                loc = "src/core_dsa/trie.py"
            elif "avl" in block_id:
                loc = "src/core_dsa/avl.py"
            elif "graph" in block_id:
                loc = "src/core_dsa/graph.py"
            elif endpoint:
                loc = f"server endpoint handler -> {endpoint}"
            else:
                loc = "src/server/workers/pipeline.py"
        self.location_var.set(loc)

        parts: list[str] = []
        if dsa.get("why"):
            parts.append(f"Action: {dsa['why']}")
        if dsa.get("type"):
            dsa_line = f"DSA: {dsa.get('type', '')}.{dsa.get('op', '')}"
            if dsa.get("best"):
                dsa_line += f"  ·  {dsa['best']} | {dsa.get('avg', '?')} | {dsa.get('worst', '?')}"
            parts.append(dsa_line)
        if endpoint:
            parts.append(f"via {endpoint}")
        self.info_var.set("   |   ".join(parts))
        self._render()

    def toggle_lang(self) -> None:
        self.lang = "cpp" if self.lang == "python" else "python"
        self.toggle_btn.config(text="Python" if self.lang == "cpp" else "C++")
        self._render()

    def _render(self) -> None:
        content = self._to_cpp(self._py_snippet) if self.lang == "cpp" else self._py_snippet
        self.text.config(state="normal")
        self.text.delete("1.0", "end")
        self.text.insert("1.0", content or "# (empty snippet)")

        # Clear existing tags
        for t in ("hl", "kw", "fn", "comment", "str", "dsa_focus"):
            self.text.tag_remove(t, "1.0", "end")

        self._apply_syntax_highlighting(content)

        # Highlight key logic / targeted line
        lines = content.splitlines() or [""]
        if 1 <= self._line <= len(lines):
            self.text.tag_add("hl", f"{self._line}.0", f"{self._line}.end")
            self.text.see(f"{self._line}.0")

        self.text.config(state="disabled")

    def _apply_syntax_highlighting(self, content: str) -> None:
        """Syntax and algorithm highlighting across the code."""
        keywords = {
            "def", "class", "return", "if", "elif", "else", "for", "while",
            "try", "except", "finally", "with", "import", "from", "async", "await",
            "auto", "void", "int", "bool", "std", "const", "namespace"
        }
        dsa_terms = {
            "enqueue", "dequeue", "push", "pop", "insert", "search", "prefix_search",
            "upsert", "rotate", "top_k", "add_edge", "bfs", "neighbors", "TQueue",
            "TStack", "TTrie", "TAVLTree", "TGraph", "FIFO", "LIFO", "AVL", "Trie"
        }

        for line_num, line in enumerate(content.splitlines(), start=1):
            # Comments
            comment_match = re.search(r"(#|//).*", line)
            if comment_match:
                start_c = f"{line_num}.{comment_match.start()}"
                end_c = f"{line_num}.{comment_match.end()}"
                self.text.tag_add("comment", start_c, end_c)

            # Strings
            for str_match in re.finditer(r"('[\s\S]*?'|\"[\s\S]*?\")", line):
                start_s = f"{line_num}.{str_match.start()}"
                end_s = f"{line_num}.{str_match.end()}"
                self.text.tag_add("str", start_s, end_s)

            # Words: keywords, function names, and key DSA algorithm methods
            for word_match in re.finditer(r"\b[A-Za-z_][A-Za-z0-9_]*\b", line):
                word = word_match.group(0)
                start_w = f"{line_num}.{word_match.start()}"
                end_w = f"{line_num}.{word_match.end()}"

                if word in keywords:
                    self.text.tag_add("kw", start_w, end_w)
                elif word in dsa_terms:
                    self.text.tag_add("dsa_focus", start_w, end_w)
                elif word_match.start() > 4 and line[word_match.start() - 4:word_match.start()] == "def ":
                    self.text.tag_add("fn", start_w, end_w)

    @staticmethod
    def _to_cpp(snippet: str) -> str:
        out = snippet
        for py, cpp in _CPP_MAP:
            out = out.replace(py, cpp)
        if "self." in out or out.strip().startswith("#"):
            out = "// " + out.replace("\n", "\n// ")
        return out or "// (no snippet)"
