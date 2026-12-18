# web/CLAUDE.md

Auto-loaded on every edit under `web/`, so it stays short on purpose. It carries
pointers, not rules.

## Source of truth

**`design.md` at the repo root is the design system.** It is extracted from
shipped code and dated, and it records which bans have standing founder-approved
exceptions. Read it before generating or editing any UI, layout, component,
animation, or page. Never re-derive a colour, a size, a spacing step, a focus
style, or a motion curve from memory or from general best practice.

If anything anywhere disagrees with `design.md`, `design.md` wins and the other
file is the bug. This file used to be 265 lines of a second, drifting design
system, and within weeks it contradicted `design.md` on the accent token and on
focus-outline offset. That is why it is now a pointer.

## Before starting

| Need | Read |
|---|---|
| Current branch state, traps, guardian rule | `STATE.md` (repo root) |
| Every visual value, and the exceptions to the bans | `design.md` |
| How to approach a UI task, self-review checklist | `docs/reference/ui-working-rules.md` |
| Why a "do not undo" rule exists | `docs/reference/deliberate-decisions.md` |
| Framework specifics (Next.js 16 changed APIs) | `node_modules/next/dist/docs/` |

## Non-negotiables for any UI change

1. **Check the diff against `design.md` explicitly, not from memory.** The named
   failure mode in this repo is a documented decision reversed silently with
   every test green.
2. **Mobile-first at 390px**, verified at 320 / 390 / 768 / 1024 / 1440.
3. **Handle real content**: long names, missing images, sold-out sizes, loading,
   empty, error. No happy-path-only UI.
4. **Never invent** reviews, ratings, customer counts, delivery promises, or
   reply times. Facts come from `PRODUCT.md` and the catalog.
5. **Run the checks from `web/`, not the repo root**: `npm test`, `npx tsc
   --noEmit`, `npm run lint`. `STATE.md` lists the traps in each.
