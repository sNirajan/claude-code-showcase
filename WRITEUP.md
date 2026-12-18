# How I build with Claude Code

> **This is a demo repository.** The live store belongs to a client, so its
> code stays private. Nothing here runs the store. The setup files are copied
> from the real project; anything that would expose the client's business is
> replaced with dummy data and marked as an example. "The founder" in these
> files means the store owner, my client.

I built a live menswear e-commerce store for a client: real customers, real
orders, real money. Claude Code writes the code. I decide what gets built, write the
specs, read every diff, and decide with the client whether it ships.

**Stack:** Next.js 16 (App Router), TypeScript, React 19, Tailwind v4,
Supabase (Postgres, auth, row-level security), Sanity CMS, Vitest, Playwright,
Vercel. Cash on delivery and wallet payments, an admin for orders and stock, an
append-only inventory ledger, AI product intake, AI-assisted customer reviews,
and a virtual try-on.

**Scale of the work:** 70+ pull requests, 1,471 automated tests across 128
files, every change on a branch, reviewed, then merged (merging deploys
production).

The client's repo stays private: it is their business, and it holds live
configuration and operations detail. This demo repo is the part I can share: the instructions, hooks, commands and
agents I direct Claude Code with, plus dummy-data examples of the documents
behind them.

---

## 1. How I organize the instructions

The problem with one big instruction file: it loads into every session,
whether the task needs it or not, and it rots. I learned both the hard way.

- My first handoff file grew to **2,822 lines**. It cost about **49k tokens per
  session** and was **silently cut off** past the read limit, so the rules at
  the bottom were never seen.
- A second instruction file under `web/` grew into a parallel design system.
  Within weeks it **contradicted** the real one on the accent colour and the
  focus outline, and Claude followed whichever it read last.

So the instructions are layered by how often they are needed:

| File | Loads | Holds |
|---|---|---|
| [`CLAUDE.md`](CLAUDE.md) | every session | a router: what to read first, the guardrails, how to search the code |
| [`web/CLAUDE.md`](web/CLAUDE.md) | when editing the app | five non-negotiables and pointers, no values |
| [`STATE.example.md`](STATE.example.md) | start of every task | the briefing: branch state, review order, decisions that look like bugs, command traps |
| [`design.example.md`](design.example.md) | any UI change | the design system, every rule dated with whose call it was and why |
| `docs/history/`, `docs/reference/` | only on request | the long tail: past sessions, reasoning behind each rule |

**The test for a line in STATE.md:** not "is this true" but "would a new
session act differently without it". If not, it moves to history.

**Honest status:** the real STATE.md has outgrown its 250-line target again
(about 940 lines). I fixed the router so it no longer claims the file is small,
and trimming it is next. Keeping instructions lean is ongoing work, not a
one-time setup.

## 2. Guardrails enforced by hooks, not by trust

Writing "never read the env file" in CLAUDE.md is a request. A hook is a rule.

**Secrets stay out of the agent's context**
([`guard-secrets.py`](.claude/hooks/guard-secrets.py)). My local env file holds
live keys, and the local dev server talks to the production database.
- `settings.json` denies Read and Edit on real env files.
- That alone is not enough: `cat .env.local` in a shell skips the Read tool. So
  a PreToolUse hook also inspects shell, PowerShell, Grep and Glob calls and
  blocks any that name a real env file.
- Templates (`.env.example`) stay readable, and `process.env` in code is not
  matched. A guard that fires on false positives gets switched off.
- [14 test cases plus two behaviour tests](.claude/hooks/tests/test_guard_secrets.py), and I checked it
  live: it blocked a read of a decoy file, and later blocked one of my own
  commands that named the file.
- The stated limit: it stops direct reads. It cannot stop a program that loads
  the env and prints a value, so scripts must never log secrets.

**No turn ends on broken code**
([`checks-on-stop.py`](.claude/hooks/checks-on-stop.py)). When Claude finishes a
turn that changed app code, a Stop hook runs the type check and the tests that
import the changed files. A failure goes back to Claude to fix.
- It only blocks once: a second failure in a row reaches me as a "Do not merge"
  warning instead of looping.
- It caches the last green state, so an unchanged tree costs under a second.
- It is the fast gate. The full suite, lint and CI still run before merge.

**Decisions that look like bugs stay decided**
([`revert-check`](.claude/skills/revert-check/SKILL.md)). This repo's named
failure mode is *a documented decision reversed silently, with every test
green*: one AI batch once reversed four design rules and nothing caught it. The
`/revert-check` command runs after any AI-authored batch: a script pins named
values (each row says what it protects), then a by-hand read of the diff
against `design.md`, then a fixed review order: security, deleted decisions,
correctness, design, collisions.

**Search without flooding context**
([`codebase-scout`](.claude/agents/codebase-scout.md)). A read-only sub-agent
on a cheaper model answers "where is X / what calls Y" in its own context and
returns `path:line` evidence, including which searches it ran when it claims
something is unused.

**MCP.** I also built an MCP server for the store's data: five read-only
tools, a local stdio version and a deployed one behind OAuth 2.1, connecting
through a database role that can only SELECT five tables. Its end-to-end probe
found a bug forty unit tests missed: an expired token returned **500** ("server
broken") instead of **401** ("log in again"), because a plain `Error` was thrown
instead of the SDK's typed OAuth error.

## 3. How I direct a feature: customer reviews

1. **Spec first.** Rules, flow, acceptance criteria and edge cases, before any
   code. The [example spec](examples/spec-review-flow.md) shows the format: a
   signed link per order, one review per item (a second submit is a `409`, not
   a duplicate), approve-first, honest low ratings, and "the shopper's words
   are theirs".
2. **Mockup, then agreement.** For anything visual I get a mockup approved
   before Claude Code builds it, and nothing is pushed until the result is
   agreed.
3. **Small PRs.** Data and API, then the customer page, then admin. Each one is
   reviewed by an AI reviewer (Codex) and by me, line by line.
4. **Verify in a real browser**, at phone width, against the real flow, never
   by placing a real order: the local server is the production database, so
   test traffic to the write APIs is faked.
5. **Follow-ups as their own PRs:** a "Copy message" button so the request
   works in any channel, not just WhatsApp; a way back to the AI draft.

## 4. Catching what the tests miss

**The agent's code erased what the customer wrote.** I asked for a "Write it
for me" button to return to the AI draft. Claude Code built it, the tests
passed, and it looked right in the browser. The reviewer caught the real
problem: switching to "I'll write it myself" cleared the text box, including
text the shopper had typed themselves. The fix clears only an AI draft. The
rule went into `design.md` ("never erase the shopper's own words") and a test
now covers it.

**A link to nothing.** Phone quick-add showed a "Size guide" link on every
product, including ones with no size chart, so the link jumped nowhere. The
product page already had the right rule. The fix made one predicate,
`hasSizeGuide(product)`, the only way to decide, and the revert check pins it so
the second spelling cannot come back.

**A green suite, a sold-out size in the cart.** The out-of-stock feature passed
every test while three other screens still offered sold-out sizes. Since then:
stock is enforced everywhere a size is offered, and the server re-checks stock
the way it re-prices every line. A test that guards a component guards a
component, not a guarantee.

**A blurry demo video.** I had Claude Code build a demo video of the review
flow. The phone screen came out soft while the text around it was sharp. The
cause was two things: the phone screen got about 410 pixels for a 390-pixel
page in a 1080p frame, and the footage went through three lossy steps (JPEG
screencast, H.264 clip, JPEG frames). Re-made from lossless footage, at 4K and
60fps, with every scene and timing kept.

## 5. Where my review stops, and what I never trust

My review order puts security first: any new route, server action, env var,
webhook, database call, or user input reaching a message. Rules I hold to:

- **Never trust a client-sent price.** The order route re-prices every line
  from the catalogue.
- **The stock ledger is append-only.** Corrections are new rows.
- **Duplicates are refused, not merged:** a second review of the same item is a
  `409`, enforced by a unique constraint, not by the UI.
- **Customer text is untrusted** all the way to every notification it reaches.
- **Anything irreversible waits for a human:** deleting data, migrations,
  merging to production.

What reviewing AI-written code has taught me: assume the batch has a defect.
This process has caught notification forgery, mail-header injection, a live
catalogue in the wrong unit, and the sold-out size above. And verify before
blaming the agent: twice the "rogue change" was a human, and a "hollow" test
and a "broken" toggle both turned out to be bad measurements.
