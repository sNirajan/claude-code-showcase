## Start here

Read `STATE.md` at the repo root before doing anything else. It carries the
current branch state, the guardian rule for reviewing parallel AI work, the
command traps that have cost real time, and the deliberate decisions that look
like bugs. Read Bootstrap and "Where things stand" first, then the section the
task touches. Never change storefront code without reading "Do not undo these".

Everything else loads **only when the task needs it**: `STATE.md` ends with a
map. Do not read `docs/history/` or `docs/reference/` speculatively; they exist
so that detail is available on request, not so it is always in context.

`handoff.md` is a redirect stub. It was split because at 2,822 lines it cost
~49k tokens per session and silently truncated past the read cap.

## Guardrails (enforced by hooks, not by trust)

- **Secrets stay out of context.** `web/.env.local` holds live keys and a local
  server talks to the production database. `.claude/settings.json` denies
  reading or editing real env files, and `.claude/hooks/guard-secrets.py` blocks
  any Read, Grep, Bash or PowerShell call that names one. Templates
  (`*.env.example`) stay readable. If you need a value checked, ask the founder.
- **No turn ends on broken code.** `.claude/hooks/checks-on-stop.py` runs
  `tsc --noEmit` and `vitest related` on changed `web/` files when you finish,
  and sends failures back to fix. It is the fast gate: the full suite, lint and
  CI still run before merge.

## Code map

This project has a knowledge graph at `graphify-out/`.

- For codebase questions, run `graphify query "<question>"` first. Use
  `graphify path "<A>" "<B>"` for relationships and `graphify explain
  "<concept>"` for one concept. They return a scoped subgraph, much smaller than
  raw grep output.
- For "where is X" / "what calls Y", the `codebase-scout` subagent spends its
  own context and returns `path:line` answers.
- After modifying code, run `graphify update .` to keep the graph current.
