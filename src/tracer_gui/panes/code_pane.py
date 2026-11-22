"""Code pane: snippet + line highlight + Python/C++ toggle (FR-062)."""

from __future__ import annotations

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


class CodePane:
    """Text widget showing active snippet; toggle translates to C++ (static)."""

    def __init__(self, master: Any) -> None:
        import tkinter as tk
        from tkinter import ttk

        self.frame = ttk.Frame(master)
        self.frame.pack(fill="both", expand=True)

        bar = ttk.Frame(self.frame)
        bar.pack(fill="x", padx=4, pady=2)
        self.title_var = tk.StringVar(value="(no block)")
        ttk.Label(bar, textvariable=self.title_var).pack(side="left")
        self.lang = "python"
        self.toggle_btn = ttk.Button(bar, text="C++", command=self.toggle_lang)
        self.toggle_btn.pack(side="right")

        self.text = tk.Text(
            self.frame,
            wrap="none",
            font=("Consolas", 10),
            state="disabled",
            bg="#1E2732",
            fg="#E7E9EA",
            insertbackground="#E7E9EA",
        )
        self.text.pack(fill="both", expand=True, padx=4, pady=4)
        self.text.tag_configure("hl", background="#7856FF", foreground="#FFFFFF")

        self._py_snippet = ""
        self._block_id = ""
        self._line = 1

    def show(self, block_id: str, snippet: str, line: int = 1) -> None:
        self._block_id = block_id
        self._py_snippet = snippet or ""
        self._line = max(1, line)
        self.title_var.set(block_id or "(block)")
        self._render()

    def toggle_lang(self) -> None:
        self.lang = "cpp" if self.lang == "python" else "python"
        self.toggle_btn.config(text="Python" if self.lang == "cpp" else "C++")
        self._render()

    def _render(self) -> None:
        content = self._to_cpp(self._py_snippet) if self.lang == "cpp" else self._py_snippet
        self.text.config(state="normal")
        self.text.delete("1.0", "end")
        self.text.insert("1.0", content or "# (empty)")
        self.text.tag_remove("hl", "1.0", "end")
        lines = content.splitlines() or [""]
        if 1 <= self._line <= len(lines):
            self.text.tag_add("hl", f"{self._line}.0", f"{self._line}.end")
            self.text.see(f"{self._line}.0")
        self.text.config(state="disabled")

    @staticmethod
    def _to_cpp(snippet: str) -> str:
        out = snippet
        for py, cpp in _CPP_MAP:
            out = out.replace(py, cpp)
        # comment out remaining python-only syntax hints
        if "self." in out or out.strip().startswith("#"):
            out = "// " + out.replace("\n", "\n// ")
        return out or "// (no snippet)"
