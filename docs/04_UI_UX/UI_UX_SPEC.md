# UI_UX_SPEC.md — UX Design Specification

| Platform | Android (first), Web (port), Tracer desktop |
| Design language | Material 3 approximating X (Twitter) |
| Status | Design baseline for Phase 6/7 implementation |

## 1. UX principles

1. **Speed of demo** — every critical action ≤ 2 taps from Home.  
2. **Feed-first** — Home is default screen after auth.  
3. **Honest async** — tweet shows "Sending…" then appears (202 pipeline).  
4. **Tracer-friendly** — actions use the exact server endpoints that emit traces (no silent client-only magic except undo/back stacks, which are labeled as Stack demos).  
5. **Offline demo** — no screens requiring internet beyond localhost server.

## 2. Information architecture

```mermaid
flowchart TD
  Auth[Auth screens] --> Home[Home feed]
  Home --> Compose[Compose]
  Home --> Search[Search]
  Home --> Trending[Trending]
  Home --> Profile[Profile]
  Home --> Sugg[Who to follow]
  Profile --> FollowBtn[Follow/Unfollow]
  Profile --> Avatar[Edit avatar]
  Home -.-> Notif[Notifications stretch]
  Home -.-> DM[DMs stretch]
```

Bottom navigation (5): Home · Search · Compose (center FAB) · Trending · Profile (avatar).

## 3. Screen flows summary

See `USER_FLOWS.md` for journeys; `SCREEN_SPECIFICATIONS.md` for layout metrics.

## 4. Interaction states

| State | Behavior |
|-------|----------|
| Loading | Linear progress indicator; skeleton cards for feed |
| Empty | Illustration + CTA ("Post your first tweet", "No results") |
| Error | Inline snackbar with Retry (5xx) or message (4xx) |
| Optimistic follow | Button toggles immediately; rollback on 4xx |
| Optimistic compose | Undo stack always local; server accept → clear stack |
| Offline server | Banner "Server unreachable" + Retry |

## 5. Tracer UX (Program 2)

| Pane | Interaction |
|------|-------------|
| Log | Auto-scroll; click event → filter others by same traceId; color by dsa.type |
| Code | Highlight active line; toggle Python/C++; monospace |
| Canvas | Animations ≤ 300 ms; clicking structure name filters events |
| Complexity | Always visible; updates on selection or auto-follow latest |
| Global | Status dot WS connected/disconnected; Reset view button |

**Non-goals:** Tracer editing data, multi-user Tracer, theming.

## 6. Accessibility (baseline)

- Min touch target 44×44 dp; text contrast ≥ 4.5:1 on primary text.  
- Tracer: color not sole indicator (shape/label too).  
- Flutter: Semantics labels on icon buttons.  
- Keyboard (web): tab order follows visual order; Esc closes dialogs.

## 7. Responsive behavior

| Width | Behavior |
|-------|----------|
| Phone (Android) | Single column; bottom nav |
| Web narrow (<700px) | Same mobile layout in browser |
| Web wide | Max content width 600px centered (feed column); side padding |
| Tracer ≥1280×800 | 4-pane grid: log left (25%), code top-right (50%), canvas (50%), complexity strip |

## 8. Content guidelines

- Handle: lowercase, 3–15 chars; show `@handle` everywhere.  
- Timestamps: relative ("2m", "3h") + absolute on tap.  
- Errors: plain language; never leak stack traces to UI (traceId only).

## 9. Prototype references (assets/)

- `assets/wireframes/` — sketches per screen (Phase 6 start; optional but recommended).  
- Color/typography tokens: `DESIGN_SYSTEM.md`.
