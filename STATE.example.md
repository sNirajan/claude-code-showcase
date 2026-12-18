# STATE (example)

> **This is an illustration.** The structure and the kinds of rules are copied
> from the real `STATE.md` of a live store. Every name, number, order and date
> below is dummy data. The real file also holds operations and security detail
> that is deliberately not published.

**A briefing, not an archive**: what to do next and what not to break. Detail
lives in `docs/history/` and `docs/reference/` and loads on demand. **Target
~250 lines.** The test for every line is not "is this true" but **"would a new
session act differently without it"**.

---

## Bootstrap

**Run `git status`, `git branch --show-current` and `git log --oneline -5`
first**: this file is a snapshot and the tree is usually dirty.

**Branch new work off `main`, always.** Stacking is how one PR once shipped two
features as one. If another agent runs against this folder, let it finish its
branch first: one checkout cannot hold two branches.

**A stale checkout looks like broken code.** After switching to a branch that
added a dependency, run `npm install` before suspecting the source.

## Where things stand (2026-01-15)

**Live, all merged: PRs #1 to #24.** Latest: customer reviews (#21), admin
"Copy message" for any channel (#23), "Write it for me" back to the AI draft
(#24).

**Open:** PR #19 (social publishing, waiting on account setup). Nothing else
waits on the founder.

**Measured on `main` at `abc1234`:** 1,200 tests / 110 files, tsc clean, lint 0
errors. Re-run rather than trusting these.

**Founder-verified:** low-rating alert arrives in the ops channel. Test orders
ORD-1016 and ORD-1025 deleted (children first). Others named "Test" remain:
ask before deleting.

## Guardian role (the founder asked for this explicitly)

Other agents edit this same tree in parallel. Standing instruction: **fix
defects directly, report after. Ask before anything irreversible, or anything
that is a business judgment rather than a defect.**

Review order when AI-authored changes land: **security** (any new route,
server action, env var, webhook, DB call, or user input reaching a message) →
**silently deleted decisions** (deleted tests are the tell) → **correctness**
(tsc, tests, build, real browser) → **design system** against `design.md` →
**collisions** with uncommitted work.

**The recurring failure mode: a documented decision reversed silently, with
every test green.** And a test that guards a component guards a component, not
a guarantee: a sold-out size once passed every test while three other screens
still offered it.

### Do not undo these (deliberate, and they look like bugs)

- **Never trust a client-sent price.** The order route re-prices every line
  from the catalogue by slug. One test is the whole defence; do not loosen it.
- **Stock is enforced everywhere a size is offered**, not just on the product
  page. `sellableSizes` is the one predicate.
- **The stock ledger is append-only.** Corrections are new rows, never edits.
- **A second review of the same item returns 409**, it is not silently merged.

## Commands and their traps

```bash
cd web && npm test && npx tsc --noEmit && npm run lint && npm run build
```

- **Run checks from `web/`.** From the root, `tsc` finds no tsconfig and prints
  its help, which a `| head` turns into something that reads like a clean run.
- **Never `next build` while a dev server serves the same folder.** The build
  wipes `.next` and the dev server loops on a missing manifest.
- **A parallel test run can report "errors" that are workers failing to
  start.** Re-run with `--maxWorkers=1` before believing a red suite.

## Where everything else lives

Read these **only when the task calls for them.**

| Need | File |
|---|---|
| A past session's detail | `docs/history/index.md` → the dated file |
| Design system rules | `design.md` |
| Why a "do not undo" rule exists | `docs/reference/deliberate-decisions.md` |
| Testing discipline | `docs/reference/testing-discipline.md` |
| Security posture | `docs/reference/security-posture.md` (not published) |

## End of session: what to update

1. **`STATE.md`, always. Replace, never append.** If a new session would not
   act differently without a line, it goes to history.
2. **`docs/history/YYYY-MM-DD-slug.md`, always**, plus a row in its index.
