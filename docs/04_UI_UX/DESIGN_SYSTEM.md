# DESIGN_SYSTEM.md — Visual Tokens

## 1. Colors (Material-inspired, X-like)

| Token | Hex | Usage |
|-------|-----|-------|
| `primary` | `#1D9BF0` | Buttons, links, FAB, accents |
| `primary-dark` | `#1A8CD8` | Pressed state |
| `on-primary` | `#FFFFFF` | Text on primary |
| `background` | `#FFFFFF` | Light background |
| `surface` | `#F7F9F9` | Cards, input fills |
| `border` | `#EFF3F4` | Dividers, outlines |
| `text-primary` | `#0F1419` | Body/headlines |
| `text-secondary` | `#536471` | Meta, timestamps |
| `error` | `#F4212E` | Errors, delete |
| `success` | `#00BA7C` | Success toasts |
| `trace-queue` | `#7856FF` | Tracer Queue highlight |
| `trace-stack` | `#FF7A00` | Tracer Stack |
| `trace-tree` | `#00BA7C` | Tracer Trie/AVL |
| `trace-graph` | `#1D9BF0` | Tracer Graph |

Dark theme: optional Phase 9+ (`background #15202B`, `surface #1E2732`, text `#E7E9EA`).

## 2. Typography (Flutter default Roboto / platform)

| Style | Size/weight | Usage |
|-------|-------------|-------|
| Title Large | 22sp / 700 | Screen titles |
| Title Medium | 16sp / 700 | Names, appbar |
| Body | 15sp / 400 | Tweet text |
| Body small | 13sp / 400 | Meta, counters |
| Button | 15sp / 700 | Actions |
| Code (Tracer) | Consolas 9.5–11pt | Code pane |

Line height body: 1.4; max feed text width ~ 90% card.

## 3. Spacing & shape

- Grid: 4dp base; common margins 16dp.  
- Card radius: 16dp; button radius: 999 (pill) for primary actions.  
- Avatar: 40dp feed / 80dp profile; circular.  
- Tweet card: 12dp padding, bottom divider 1dp `border`.

## 4. Elevation

- Bottom nav: 8dp; FAB: 6dp; cards: 0 (flat, divider-based like X).

## 5. Motion

| Action | Duration | Curve |
|--------|----------|-------|
| Screen transition | 200 ms | easeOut |
| Tracer structure pop/push | 150–250 ms | linear (educational clarity) |
| AVL rotation draw | 300 ms | easeInOut |
| Snackbar | 4 s | default |

Respect `MediaQuery.disableAnimations` if set (a11y).

## 6. Iconography

Material Symbols; size 24dp standard; feed actions: reply, retweet, like, share (like uses `error` when active — v1 like API optional; if no like API, show counts as static from seed).

> **Note:** Likes/retweets endpoints are **not in v1 FR list** — icons may be non-functional decoration OR fed from seed stats; decision: **static seed engagement numbers on tweet cards** (no like API) to avoid scope creep. Recorded as assumption; if FR added later, extend API.

## 7. Tracer visual language

| Structure | Shape | Motion |
|-----------|-------|--------|
| Queue | Horizontal rounded boxes, arrow right | append slides in from left; dequeue slides out left |
| Stack | Vertical plates, top highlighted | push up, pop up-out |
| Trie | Circles + edges, root centered | visited node pulse `trace-tree` |
| AVL | Binary tree layout, height labels | rotation: rotate edges 300 ms |
| Graph | Circular layout, edges lines | new edge flash `trace-graph` |
| Frames | Stack of thin bars labeled route | push/pop like stack |

## 8. Do / Don't

- DO use trace-* colors only in Tracer and trace-related highlights.  
- DON'T invent new colors per screen; extend tokens here first.  
- DO keep feed density high (compact cards).  
- DON'T add gradients/glassmorphism (demo clarity > flash).
