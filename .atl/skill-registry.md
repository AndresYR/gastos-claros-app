# Skill Registry

**Delegator use only.** Any agent that launches sub-agents reads this registry to resolve compact rules, then injects them directly into sub-agent prompts. Sub-agents do NOT read this registry or individual SKILL.md files.

See `_shared/skill-resolver.md` for the full resolution protocol.

## User Skills

| Trigger | Skill | Path |
|---------|-------|------|
| When creating a pull request, opening a PR, or preparing changes for review. | branch-pr | `C:\Users\andya\.config\opencode\skills\branch-pr\SKILL.md` |
| When creating a GitHub issue, reporting a bug, or requesting a feature. | issue-creation | `C:\Users\andya\.config\opencode\skills\issue-creation\SKILL.md` |
| When user says "judgment day", "judgment-day", "review adversarial", "dual review", "doble review", "juzgar", "que lo juzguen". | judgment-day | `C:\Users\andya\.config\opencode\skills\judgment-day\SKILL.md` |
| When writing Go tests, using teatest, or adding test coverage. | go-testing | `C:\Users\andya\.config\opencode\skills\go-testing\SKILL.md` |
| When user asks to create a new skill, add agent instructions, or document patterns for AI. | skill-creator | `C:\Users\andya\.config\opencode\skills\skill-creator\SKILL.md` |
| Use when creating, modifying, or debugging Reflex apps - covers state management, event handlers, components, routing, styling, and data integration patterns. | reflex-dev | `D:\Python\-Proyectos\registro-gastos\.agents\skills\reflex-dev\SKILL.md` |
| Use when debugging slow Python code, optimizing bottlenecks, or improving application performance. | python-performance-optimization | `D:\Python\-Proyectos\registro-gastos\.agents\skills\python-performance-optimization\SKILL.md` |
| Use when writing, reviewing, or optimizing Postgres queries, schema designs, or database configurations. | supabase-postgres-best-practices | `D:\Python\-Proyectos\registro-gastos\.agents\skills\supabase-postgres-best-practices\SKILL.md` |

## Compact Rules

Pre-digested rules per skill. Delegators copy matching blocks into sub-agent prompts as `## Project Standards (auto-resolved)`.

### branch-pr
- Every PR MUST link an approved issue; blank or unlinked PRs are blocked.
- Add exactly one `type:*` label and keep it aligned with the conventional commit type.
- Use branch names as `type/description` with lowercase `a-z0-9._-` only.
- Use conventional commits only; never add `Co-Authored-By` trailers.
- Build the PR body from the template: linked issue, summary bullets, changes table, and test plan.

### issue-creation
- Search existing issues first and never create duplicates.
- Use the bug report or feature request template; blank issues are disabled.
- New issues start with `status:needs-review`; implementation waits for `status:approved`.
- Questions belong in Discussions, not Issues.
- Titles should already follow conventional commit style like `fix(scope): ...` or `feat(scope): ...`.

### judgment-day
- Trigger only on explicit user request for adversarial/dual review.
- Resolve project skills from the registry before launching reviewers.
- Launch two blind judges in parallel; neither sees the other’s findings.
- Treat only confirmed CRITICAL or real WARNING findings as mandatory fixes.
- Ask before fixing confirmed issues, then re-judge up to two iterations before escalating.

### go-testing
- Prefer table-driven tests for functions with multiple scenarios.
- Test Bubbletea state transitions directly through `Update()` when possible.
- Use `teatest` for full interactive TUI flows and golden files for view output.
- Cover both success and error paths; mock side effects instead of hiding them.
- Use `t.TempDir()` for filesystem tests and skip heavy integration paths under `--short`.

### skill-creator
- Create a skill only for reusable, non-trivial patterns; don’t duplicate existing docs.
- Structure skills as `skills/{skill-name}/SKILL.md` with optional `assets/` and `references/`.
- Frontmatter must include `name`, `description` with Trigger text, license, author, and version.
- Put critical patterns first, keep examples minimal, and avoid long explanations.
- Update the project’s agent index after adding a new skill.

### reflex-dev
- Keep Reflex state JSON-serializable and mutate it only through event handlers.
- Use `@rx.var` for derived values instead of storing duplicated computed state.
- Organize app code by module: `pages/`, `components/`, `state/`, and `models/`.
- Define routes with `app.add_page(...)` and keep `.web/` as generated output you do not edit.
- Use async handlers for I/O work and standard Reflex components/events for UI wiring.

### python-performance-optimization
- Measure before optimizing; start with `timeit` or `cProfile` to locate real bottlenecks.
- Escalate to line or memory profiling only after identifying the hot path.
- Prefer algorithmic/data-structure improvements before micro-optimizations.
- Use caching or parallelism only when profiling proves they help.
- Record before/after metrics for any optimization claim.

### supabase-postgres-best-practices
- Optimize query paths first: missing indexes and poor plans are the highest-priority issues.
- Enforce RLS and align ownership checks with Supabase auth identities.
- Match schema and indexes to real access patterns, not generic normalization ideals.
- Avoid N+1 fetches and long transactions; batch access and keep locks short.
- Use connection management and prepared-statement patterns when scaling database access.

## Project Conventions

| File | Path | Notes |
|------|------|-------|
| `GEMINI.md` | `D:\Python\-Proyectos\registro-gastos\GEMINI.md` | Standalone project context and architecture guide |
| `AGENT.md` | `D:\Python\-Proyectos\registro-gastos\AGENT.md` | Standalone non-standard convention file with duplicated project guidance |

Read the convention files listed above for project-specific patterns and rules. All referenced paths have been extracted — no need to read index files to discover more.
