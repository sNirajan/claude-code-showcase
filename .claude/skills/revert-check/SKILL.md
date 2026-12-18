---
name: revert-check
description: Run the mechanical revert checks after any AI-authored batch lands (Codex, Gemini, or a Claude session that touched many files), then check the diff against design.md by hand. Use when the user says "revert check", "check for drift", "did anything get reversed", "review this AI batch", or after merging work authored by another agent. Also use before shipping a large multi-file diff.
---

# Revert check

This repo's named failure mode is **a documented decision reversed silently,
with every test green**. One batch reversed four `design.md` rules and nothing
caught it. These checks are the cheap half of catching that; the design.md
read is the half only a human or a careful diff review does.

## Step 1 — run the greps

```bash
bash .claude/skills/revert-check/check.sh
```

Exits 0 when every check pins correctly, 1 on any drift. It prints what each failed
check protects.

**Do not rewrite these as a shell one-liner.** `grep -c` exits non-zero when
the count is 0, and some checks legitimately expect 0. A `|| echo 0` fallback
prints the count twice and reads as drift. The script handles this.

## Step 2 — investigate any drift before reporting it

**Two of these have been bad measurements rather than real reversals.** Look at
the actual match first.

- `outline-none` in `app/checkout/page.tsx` **expects 1**, not 0. The only hit
  is the comment documenting the rule, so the check reads its own
  documentation. A count of 0 there means the comment was deleted; a count of 2
  means a control actually carries it.
- A `MISSING FILE` result usually means a rename, not a deletion. Find where
  the code moved before concluding anything.

Reasoning for every check: `docs/reference/revert-checks.md`. The decision each
one pins is explained in `STATE.md` under "Do not undo these", with the failure
that caused it in `docs/reference/deliberate-decisions.md`.

## Step 3 — check the diff against design.md by hand

The greps pin named values. They cannot see a design system violation, and
**a test that guards a component guards a component, not a guarantee** — the
out-of-stock feature passed every test while three other surfaces handed out
sold-out sizes.

Read the diff against `design.md`, specifically:

- **Hard bans** — em dashes in copy, gradient text, glassmorphism, decorative
  box-shadows, fake step numbering, identical card grids, tick-circle bullets,
  uppercase eyebrow kickers, invented reviews or ratings or delivery promises.
- **The standing exceptions.** Four hero decisions and two footer decisions
  deliberately break bans above and were reviewed and kept. A pass that
  "restores" the rule is the reversal, not the fix. `design.md` records what
  each one breaks and why.
- **Any colour, size, spacing step, focus style or motion curve** introduced
  from general best practice rather than from `design.md`.

## Step 4 — the rest of the review

Full order, from `STATE.md`'s guardian section:

1. **Security** — any new route, server action, env var, webhook, DB call, or
   user input reaching a message or header. Customer text needs both walls:
   edge validation, then `oneLine`/`fenced` before any webhook.
2. **Silently deleted decisions** — deleted tests are the tell.
3. **Correctness** — from `web/`: `npm test`, `npx tsc --noEmit`, `npm run lint`,
   production build, real browser. Compare against the latest measured
   baseline in `STATE.md`, and re-run it rather than trusting it.
4. **Design system** against `design.md`, not personal taste.
5. **Collisions** with uncommitted work.

Assume there is a defect in the batch. This review has caught notification
forgery, mail-header injection, a live catalogue in the wrong unit, and a
sold-out size reaching the cart past a green suite. But **do not assume a tree
change is a rogue agent** — the last two were the founder. Verify before
accusing.
