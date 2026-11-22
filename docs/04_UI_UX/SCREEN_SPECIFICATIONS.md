# SCREEN_SPECIFICATIONS.md — Per-Screen Layouts

All screens Flutter; IDs match FEATURE_MATRIX. Wireframe level (widgets + behavior), not pixel-perfect.

---

## S1 — Auth (signup/login) [F-01]

- **Layout:** Logo/app title, fields (handle, name [signup only], password), primary button, switch link.  
- **Widgets:** TextField ×3, FilledButton, TextButton.  
- **Behavior:** client validation → `POST /auth/signup|login` → store JWT → replace with Home. Errors inline.  
- **DSA note (server):** frames + graph vertex + queue init (Tracer).

## S2 — Home feed [F-05]

- **Layout:** AppBar title "Home", RefreshIndicator, ListView of TweetCard, bottom nav, FAB compose.  
- **Widgets:** RefreshIndicator, ListView.builder, TweetCard, CircularProgressIndicator initial.  
- **Behavior:** on init/refresh `GET /timeline`; empty state; error retry.  
- **DSA:** Queue peek + graph celebrity merge (server).

## S3 — Compose [F-03, F-11]

- **Layout:** AppBar "New post", multiline TextField (280 max, counter), Undo icon, Post button.  
- **Behavior:** every change → push undo Stack; Undo pops; Post → `POST /tweets` → 202 snackbar → pop back.  
- **Local DSA:** TStack-like list (client Stack demo).

## S4 — Profile [F-10, F-02, F-04]

- **Layout:** Banner (optional solid color), avatar (tap → edit if me), name, @handle, bio, counts (following/followers), Follow/Following button, list of user's tweets.  
- **Behavior:** `GET /users/{id}`; follow toggle `POST /users/{id}/follow|unfollow`.  
- **Avatar edit (me):** image picker → upload → reload.  
- **DSA:** graph degrees; directory tree on upload.

## S5 — Search [F-06, F-07]

- **Layout:** Search AppBar with TextField; suggestions dropdown; results list (TweetCard).  
- **Behavior:** debounce 200 ms → `GET /suggest?q=`; submit → `GET /search?q=`.  
- **DSA:** Trie O(len).

## S6 — Trending [F-08]

- **Layout:** List of rank number, topic, score/subtext.  
- **Behavior:** `GET /trending` on open + pull-refresh.  
- **DSA:** AVL top-k.

## S7 — Who to follow [F-09]

- **Layout:** Cards: avatar, name, handle, "N mutual", Follow button.  
- **Behavior:** `GET /suggestions`; follow inline.  
- **DSA:** 2-hop BFS + common neighbors.

## S8 — Notifications (stretch F-25)

- **Layout:** List rows with icon by kind.  
- **Behavior:** `GET /notifications`.  
- **DSA:** notification Queue.

## S9 — Settings/About (minimal, optional)

- Server status (health check), app version, link to docs README (web). Keep tiny.

---

## Tracer windows (Program 2) [F-14…F-18]

### T1 — Main window (1280×800 min)

| Region | Size | Content |
|--------|------|---------|
| Left | 25% width | Log pane Listbox + filter entry |
| Top-right | 50% height | Code pane + toggle |
| Bottom-right | 50% height | Canvas pane |
| Bottom strip | 80px | Complexity labels + why + status dot |

Menu: File→Connect URL, View→Reset layout, Help→About (schema version).

### T2 — Connect dialog

Entry default `ws://localhost:4000/trace`; Connect/Cancel; status text.

---

## Navigation details (Android)

- Bottom nav index: 0 Home, 1 Search, 2 FAB Compose, 3 Trending, 4 Profile (own).  
- Back: pop stack; on root exit app.  
- Auth gate: no JWT → S1; on 401 → clear JWT → S1.

## Deep links (optional, not v1)

`tweet/{id}`, `user/{handle}` — deferred.
