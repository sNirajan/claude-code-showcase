# Spec: customer review flow

> **An example of the specs I hand to Claude Code**, written for a feature that
> is now live. Names, order numbers and URLs are dummy data; numbers like the
> draft count and length limits match the shipped code.

## Problem

Shoppers order through WhatsApp, Messenger and the site. We have no reviews,
and asking "how was it?" in chat produces nothing we can show. We want real,
verified reviews on product pages without inviting fake or abusive ones.

## Rules (the decisions, before any code)

1. **One private link per order**, signed so it cannot be guessed or edited:
   `/review/ORD-1042.<signature>`. The link is the same whatever channel
   carries it.
2. **Only delivered orders** can be reviewed. Cancelled orders get a closed
   page, not an error.
3. **One review per item per order.** A second submit returns `409`, it does
   not overwrite or duplicate.
4. **Approve first.** Nothing appears on the site until the founder approves it.
5. **Honest.** Low ratings are published like high ones. No nudging.
6. **The shopper's words are theirs.** The AI may draft; it may never silently
   replace or erase what the shopper typed.

## Flow

Stars → optional chips ("True to size", "Quick delivery") and a short note →
AI draft they can edit, or "I'll write it myself" → post → thank-you page with
an optional link to the public Google review page.

## Acceptance criteria

- [ ] A link with a tampered order number or signature is refused; it never
      shows another customer's order.
- [ ] An order that is not yet delivered explains it can be reviewed once it
      arrives, instead of showing an error.
- [ ] The AI draft uses only the stars, chips and note the shopper gave. It
      never invents facts (fabric, fit) they did not mention.
- [ ] The shopper gets 3 drafts. After that the button is gone, not disabled
      with no explanation.
- [ ] "I'll write it myself" empties the box only if it holds an AI draft.
- [ ] "Write it for me" brings the AI back, carrying anything they typed into
      the note (up to 200 characters) so it is not lost.
- [ ] Changing the star rating keeps their text.
- [ ] Posting twice (double tap, slow network retry) creates one review.
- [ ] The product page average rounds to one decimal and the stars fill
      partially: 4.33 shows "4.3" and 4⅓ stars, not 4 or 5.
- [ ] Approving a review updates the product page without a redeploy.

## Edge cases to test (each one a test before it is code)

| Case | Expected |
|---|---|
| Signature for ORD-1042 used on ORD-1043 | invalid link |
| Same item submitted twice in parallel | one row, second gets `409` |
| AI draft request times out | friendly message, shopper can write themselves |
| AI returns text that fails the length or shape check | treated as a failed draft, never shown half-valid |
| Shopper's review over 1,000 characters | clear message asking to shorten, nothing saved |
| Someone hammers the draft button or the API | draft requests rate-limited per order |
| Shopper types, taps "Write it for me", then "I'll write it myself" | their text survives in the note; only the AI draft is cleared |
| One 5-star and two 4-star reviews | average shown as 4.3 |
| Zero approved reviews | no stars, no "0.0", no empty Reviews section |
| Review text with a link or markdown | stored as plain text, shown escaped |

## Out of scope

Photos in reviews, replies from the shop, editing a review after posting.

## Review gates

- Claude Code builds in small PRs: data and API first, then the page, then
  admin.
- An AI reviewer (Codex) reviews every PR; I read every diff line by line.
- Anything touching the signed link or the database gets an explicit security
  read before merge.
