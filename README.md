# Claude Code setup from a live e-commerce store (demo)

> **This is a demo repository.** The live store belongs to a client, so its
> code stays private. Nothing here runs the store. The setup files are copied
> from the real project; anything that would expose the client's business is
> replaced with dummy data and marked as an example. "The founder" in these
> files means the store owner, my client.

The instructions, hooks, commands and agents I use to direct Claude Code on a
live store I built for a client, with real customers and real orders. Claude Code writes the code; I
write the specs, read every diff and decide what ships.

The client's repository is private: it is their business and holds live
configuration. This demo is the part I can share. Where a file would expose
real business data, it is replaced by an example with **dummy data** and
marked as such.

**Start with [WRITEUP.md](WRITEUP.md)**: how the instructions are organized and
why, the guardrails, a feature walked through from spec to merge, and the bugs
review caught that the tests did not.

## What's here

| Path | What it is | Real or example |
|---|---|---|
| [`CLAUDE.md`](CLAUDE.md) | Root instructions: a short router, the guardrails, how to search | real |
| [`web/CLAUDE.md`](web/CLAUDE.md) | Loaded when editing the app: five non-negotiables, pointers | real |
| [`.claude/settings.json`](.claude/settings.json) | Deny rules and hook wiring | real |
| [`.claude/hooks/guard-secrets.py`](.claude/hooks/guard-secrets.py) | Blocks any tool call that names a real env file | real |
| [`.claude/hooks/checks-on-stop.py`](.claude/hooks/checks-on-stop.py) | Type check + related tests before a turn can end | real |
| [`.claude/hooks/tests/`](.claude/hooks/tests/) | Tests for the secret guard | real |
| [`.claude/skills/revert-check/`](.claude/skills/revert-check/) | `/revert-check`: catches documented decisions undone by an AI batch | real |
| [`.claude/agents/codebase-scout.md`](.claude/agents/codebase-scout.md) | Read-only sub-agent for "where is X" questions | real |
| [`STATE.example.md`](STATE.example.md) | The per-session briefing file | structure real, data dummy |
| [`design.example.md`](design.example.md) | Three entries from the design system | excerpt, names removed |
| [`examples/spec-review-flow.md`](examples/spec-review-flow.md) | A spec in the format I hand to Claude Code | real feature, dummy data |

The revert-check script pins files in the client's private app, so here it reports them
as missing. It is included to show the approach.

## Try the hooks

```bash
python3 -m unittest discover .claude/hooks/tests -v
```

To use them in your own project, copy `.claude/` and keep the paths in
`settings.json`. The Stop hook expects the app in `web/` with `npx tsc` and
`npx vitest`; change `WEB` and the commands at the top of
`checks-on-stop.py` for another layout.
