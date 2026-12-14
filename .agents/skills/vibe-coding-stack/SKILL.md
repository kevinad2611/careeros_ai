---
name: vibe-coding-stack
description: >-
  Orchestrates the 4-tool vibe-coding workflow combining Graphify (codebase knowledge graph),
  Ponytail (minimalist token-saving coding discipline), Addy Osmani Agent Skills (production-grade
  SDLC workflows), and OmniRoute (local multi-provider AI router). Use when starting a coding
  session, onboarding onto a codebase, building a new feature end-to-end, refactoring, or when
  the user asks to apply their full vibe-coding / token-saving workflow.
---

# Vibe Coding Stack (Graphify + Ponytail + Agent Skills + OmniRoute)

Use this workflow to navigate codebases with minimal tokens, plan cleanly, write minimal production-grade code, and ship safely.

## 4-Phase Execution Playbook

### Phase 1: Map the Codebase First (Graphify)
- Before doing broad file searches or reading many files, check whether `graphify-out/GRAPH_REPORT.md` and `graphify-out/graph.json` exist in the workspace root.
- If missing or stale, activate the `graphify` skill (`/graphify .`) or query the existing graph via CLI:
  - `graphify explain "<SymbolOrModule>"` — inspect a node and its neighbors.
  - `graphify path "<From>" "<To>"` — trace dependency chains.
- Read `graphify-out/GRAPH_REPORT.md` first to locate entry points and God Nodes before opening raw source files.

### Phase 2: Clarify & Plan Before Coding (Agent Skills)
- For ambiguous requests, activate `interview-me` or `idea-refine` before writing code.
- For non-trivial features, activate `spec-driven-development` followed by `planning-and-task-breakdown`.
- Activate domain-specific skills as needed (`api-and-interface-design`, `frontend-ui-engineering`, `security-and-hardening`, `performance-optimization`, `debugging-and-error-recovery`).

### Phase 3: Implement Minimally & Safely (Ponytail + TDD)
- Activate `ponytail` (default `full`; `lite` or `ultra` if requested) to enforce YAGNI:
  1. Reuse existing modules, utilities, and platform/browser primitives first.
  2. Write the smallest change that fully solves the task without over-engineering.
  3. Never strip security checks, input validation, error handling, or accessibility.
- Pair with `incremental-implementation` and `test-driven-development` for logic changes.

### Phase 4: Verify & Review Before Done
- Run `ponytail-review` (or `code-review-and-quality`) on the diff and connected code paths.
- For security-sensitive changes (auth, input handling, data storage), also apply `security-and-hardening`.
- For whole-repo health checks, use `ponytail-audit` or `ponytail-debt`.

## Local Infrastructure Reference (OmniRoute)
- OmniRoute runs locally as an OpenAI-compatible multi-provider gateway at `http://localhost:20128/v1` (bind to `127.0.0.1` only).
- Start from terminal when needed: `omniroute` (update via `npm install -g omniroute@latest`).

## Detailed Reference & Command Cheatsheet
For the complete Vietnamese reference manual, all 26 Agent Skills, Ponytail commands, Graphify outputs, and maintenance commands, read [references/GUIDE.md](./references/GUIDE.md).
