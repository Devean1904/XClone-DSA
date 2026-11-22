# COMPONENT_LIBRARY.md — Reusable UI Components

## Flutter components (src/mobile/lib/widgets/)

### TweetCard
| Field | Value |
|-------|-------|
| Props | `tweet: Tweet`, `onOpenProfile(id)` |
| Layout | Avatar 40 · name · @handle · time · text · optional parent preview |
| States | normal; loading (shimmer static); deleted-parent (muted "Replying to…") |
| Tests | widget test renders text; empty text throws assert |

### AvatarView
| Props | `user`, `size` |
| Layout | CircleAvatar; network/file image from `/uploads` or initials fallback |
| States | has image · no image (initials on `primary` tint) |

### FollowButton
| Props | `following: bool`, `onPressed` |
| States | Follow (filled primary) · Following (outlined) · loading spinner |
| Behavior | optimistic toggle with rollback |

### SuggestionCard
| Props | `user`, `mutualCount`, `onFollow` |
| Layout | Avatar · name · handle · "N mutual" · FollowButton |

### TrendTile
| Props | `rank`, `topic`, `score` |
| Layout | Rank bold · topic · secondary score |

### PrimaryButton / AppTextField
Shared auth forms; error text slot; obscureText for password.

### UndoAwareTextField (compose)
Wraps TextField; exposes `undoStack` length for Undo button enablement; API: `undo()`, `pushSnapshot()`.

### EmptyState / ErrorState / LoadingBar
Standard empty illustration+CTA, error+retry, linear progress.

### SnackBar helpers
`showApiError(context, ApiException)` extracts `detail` + `trace_id`.

## Tracer components (src/tracer_gui/)

| Component | File | API |
|-----------|------|-----|
| LogPane | panes/log_pane.py | `append(event)`, `set_filter(trace_id)`, `on_select(cb)` |
| CodePane | panes/code_pane.py | `show(block_id, snippet, line)`, `toggle_lang()` |
| CanvasPane | panes/canvas_pane.py | `render(state: dict, dsa_type: str)` routes to draw_* |
| ComplexityPane | panes/complexity_pane.py | `show(dsa dict)` |
| StatusDot | console.py | connected/disconnected colors |
| ThrottleScheduler | throttle.py | `submit(fn)` max 20 FPS |

## Draw modules (pure)

| Module | Input state keys | Output |
|--------|------------------|--------|
| queue_draw | size, items[] | boxes + labels |
| stack_draw | size, items[] | plates |
| trie_draw | nodes[], edges[], path[] | circles/lines (depth ≤6) |
| avl_draw | nodes[{key,score,h}], edges[], rotation? | tree layout + labels |
| graph_draw | nodes[{id,deg}], edges[] | circular layout ≤30 nodes |

## Naming & style rules

- Widgets PascalCase; files snake_case.  
- No business logic in widgets — call `state/` notifiers.  
- Tracer draw functions: no Tk imports at module top except type hints (testable).
