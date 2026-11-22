# BRD.md — Business Requirements Document

| Field | Value |
|-------|-------|
| Project | XClone-DSA |
| Context | Academic capstone / DSA course project |
| Date | 2026-11-20 |
| Status | Draft |

## 1. Business (academic) context

The institution requires a software project that demonstrates mastery of data structures and algorithms. Industry-style social apps are the classic vehicle, but panels often ask: *"Where exactly is the DSA used?"* This project answers with a purpose-built Tracer instead of slides.

## 2. Objectives

| ID | Objective | Owner | Success measure |
|----|-----------|-------|-----------------|
| B-1 | Ship a working Android app demonstrating core X features | Dev team | 10-step demo passes on device/emulator |
| B-2 | Demonstrate Queue/Stack/Tree/Graph with runtime proof | Dev team | Tracer highlights ≥ 1 structure per step |
| B-3 | Port to web for PC evaluation | Dev team | Same demo in Chrome |
| B-4 | Enable oral defense in C++ terms | Dev team | `cpp_reference/` compiles; agent can explain |
| B-5 | Handover-safe project (AI or human can resume) | Docs | Audit passes; `NEXT_TASK.md` accurate |

## 3. Stakeholders

| Stakeholder | Role | Interest |
|-------------|------|----------|
| Students / builders | Implementers | Grade, learning, demo quality |
| Panel / spectators | Evaluators | Clear DSA explanations, live proof |
| Instructor (DSA) | Assessor | Correct complexity claims, C++-explainable code |
| AI agents | Maintainers | Accurate state, no broken assumptions |

## 4. Scope

**In scope:** auth, profiles + avatar, tweets, follow graph, timeline, search, trending, who-to-follow, Tracer GUI, Android + web clients, local hosting, documentation package.  
**Out of scope:** production ops, iOS, monetization, real-time chat UI (stretch DMs only), ML ranking.

## 5. Value proposition

| For | Value |
|-----|-------|
| Panel | Sees DSA move live instead of trusting slides |
| Students | Practices real system design (async pipeline, fan-out, caching trade-offs) |
| Course | Maps curriculum topics (queues, stacks, trees, graphs, complexity) to runnable code |
| Future maintainers | Complete knowledge base + AI continuity files |

## 6. Constraints

| ID | Constraint |
|----|------------|
| C-1 | Localhost hosting only; no paid cloud |
| C-2 | Timeline ~3 weeks part-time |
| C-3 | Android before web (explicit requirement) |
| C-4 | Python for server/tracer; Dart/Flutter for clients; C++ for reference mirrors |
| C-5 | No production secrets in repo |

## 7. Risks (business level)

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| Demo day network/emulator failure | M | H | Offline seed, `adb reverse`, rehearsed fallback to web |
| Scope creep (DMs, notifications) | H | M | Cut order in IMPLEMENTATION_PLAN |
| Complexity claims challenged | L | H | Unit tests + audit; only claim what tests show |

## 8. Deliverables

1. Android APK + web build of the clone  
2. FastAPI server with instrumented DSA  
3. Tracer GUI (Program 2)  
4. `cpp_reference/`  
5. This documentation package + ZIP  
6. Demo script + screenshots/GIF  

## 9. Approval

| Role | Name | Date | Sign-off |
|------|------|------|----------|
| Team lead | _pending_ | | |
| Instructor | _pending_ | | |

## 10. Related documents

`PRD.md`, `SRS.md`, `IMPLEMENTATION_PLAN.md`
