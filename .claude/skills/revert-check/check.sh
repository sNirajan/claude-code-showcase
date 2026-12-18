#!/usr/bin/env bash
# Mechanical revert checks for the storefront.
#
# Each row pins one decision documented in STATE.md's "Do not undo these".
# Source of truth for the list and the reasoning: docs/reference/revert-checks.md.
#
# Trap this script exists to avoid: `grep -c` EXITS NON-ZERO when the count is
# 0, and some checks below legitimately expect 0. A `|| echo 0` fallback prints
# the count twice and reads as drift. `|| true` on the assignment is correct:
# grep still prints its 0, and the assignment succeeds.

set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
cd "$ROOT/web" || { echo "FATAL: no web/ under $ROOT"; exit 2; }

PASS=0
DRIFT=0
FAILED_LINES=()

# expected <TAB> pattern <TAB> file <TAB> what it protects
CHECKS=$(cat <<'ROWS'
1	import LineIcon	components/HowToOrderInteractive.tsx	One place declares icon stroke width
0	svg[^>]*strokeWidth	components/HowToOrderInteractive.tsx	Inline SVG strokes must not drift from LineIcon
1	new_shirt_measurement	components/HowToOrderInteractive.tsx	Measurement asset reference
0	as any	components/RevealMotion.tsx	Typed escape hatch that hid a real prop error
1	strokeWidth="2.9"	components/Navbar.tsx	Optical weight match against the wordmark
3	sortSizes	lib/sanity.ts	Sizes sorted once at the Sanity boundary, never in a view
2	hasSizeGuide(product)	components/ProductDetail.tsx	One predicate decides if a size guide is offered
0	measurements?.length	components/ProductDetail.tsx	The second spelling shipped a dead #size-chart link
2	sellableSizes	lib/looks.ts	Stock enforced everywhere a size is offered
2	isSizeOutOfStock	app/api/order/route.ts	Server re-checks stock like it re-checks price
1	outline-none	app/checkout/page.tsx	Expected 1: the only hit is the comment documenting the rule
1	sizePhrase(oneLine(	lib/notifyStockDelivery.ts	sizePhrase wraps oneLine, never the reverse
ROWS
)

printf '%s\n' "Revert checks — $(git -C "$ROOT" branch --show-current 2>/dev/null || echo 'unknown branch')"
printf '%s\n\n' "----------------------------------------------------------------"

while IFS=$'\t' read -r expected pattern file reason; do
  [ -z "${expected:-}" ] && continue

  if [ ! -f "$file" ]; then
    printf '  MISSING FILE  %-46s %s\n' "$file" "(check cannot run)"
    DRIFT=$((DRIFT + 1))
    FAILED_LINES+=("$file — file not found; was it moved or deleted?")
    continue
  fi

  # `|| true` so a legitimate count of 0 does not abort under pipefail.
  actual=$(grep -c -- "$pattern" "$file" 2>/dev/null || true)
  actual=${actual:-0}

  if [ "$actual" = "$expected" ]; then
    PASS=$((PASS + 1))
    printf '  ok    %-32s %-40s %s\n' "$pattern" "$file" "$expected"
  else
    DRIFT=$((DRIFT + 1))
    printf '  DRIFT %-32s %-40s expected %s, got %s\n' "$pattern" "$file" "$expected" "$actual"
    FAILED_LINES+=("$pattern in $file — expected $expected, got $actual. Protects: $reason")
  fi
done <<< "$CHECKS"

printf '\n%s\n' "----------------------------------------------------------------"
printf '%s\n' "$PASS passed, $DRIFT drifted"

if [ "$DRIFT" -gt 0 ]; then
  printf '\n%s\n' "Look at each match before calling it a reversal — two of these have"
  printf '%s\n\n' "been bad measurements rather than real drift:"
  for line in "${FAILED_LINES[@]}"; do
    printf '  - %s\n' "$line"
  done
  printf '\n%s\n' "Reasoning for every check: docs/reference/revert-checks.md"
  exit 1
fi

printf '\n%s\n' "Greps only. They pin named values, not the design system."
printf '%s\n' "Still check the diff against design.md by hand — nothing else catches that."
exit 0
