# design.md (excerpt)

> **An excerpt.** The real file is about 500 lines and is the design system for
> a live store. These three entries show the format: each decision is dated,
> says whose call it was, says why, and names what would undo it. Product and
> brand names are removed.

The point of the format: Claude Code is told to check every UI diff against
this file, so a rule only protects anything if it is written down precisely
enough to check. "Make it modern" is not checkable. "Pills are 44px tall,
`rounded-full`, ticks are navy, never green" is.

## Phone quick add (founder-approved from a mockup)

- **Quick add asks for a size.** It replaced a "+ L" button that added size L,
  or the first size, without asking.
- A 34px disc with a `+` (44px tap area) bottom-right on the photo opens a
  compact floating card: thumbnail, name and price at 14px, then **pill sizes**
  (44px tall) for every size the piece is made in. Sold-out sizes are greyed,
  struck through and not pressable.
- Picking a size adds it once, fills the pill with a tick, confirms "Added size
  L to bag" with a **navy** check (founder: ticks are navy, never green), and
  the card closes 1.1s later.
- The "Size guide" link shows only when `hasSizeGuide(product)` is true, the
  same predicate the product page uses. A product without a chart gets no link
  rather than one to a missing anchor. (This line exists because an AI reviewer
  caught exactly that bug after merge.)

## Customer reviews (founder's calls)

- One private link per order, approved by the founder before anything shows.
  The link works in any channel: WhatsApp, Messenger, email or SMS.
- **Never erase the shopper's own words.** Switching to "I'll write it myself"
  clears only an AI draft; "Change rating" keeps their text.
- **Honest ratings.** Low ratings are shown, never hidden or nudged upward.
- Never invent reviews, ratings or customer counts anywhere on the site.

## Admin status colours (founder's call, third attempt)

A badge is a light tint with deep ink of the same hue, and every ink clears
4.5:1 contrast on its tint. **Two directions were tried and rejected the same
day, so do not revive them:** low-chroma tints (muddy) and solid saturated
fills with white text (too aggressive).

| Tone | Badge tint | Ink | Used for |
|---|---|---|---|
| pending | `#fcedb9` | `#a82c00` | needs confirmation, awaiting payment |
| success | `#d7f7c2` | `#006908` | paid, delivered |
| danger | `#ffe7f2` | `#b3093c` | failed, cancelled |
| info | `#cff5f6` | `#0055bc` | confirmed, packed, with courier |
