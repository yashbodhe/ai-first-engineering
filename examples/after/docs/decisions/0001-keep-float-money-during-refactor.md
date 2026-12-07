# 0001. Keep float money during the AI-first refactor

- **Status:** Accepted
- **Date:** 2026-12-07

## Context

The legacy code computes totals with binary floats and rounds at the end. Moving to `Decimal`
or integer cents is the right long-term model, but it changes totals in edge cases. Finance
reports depend on today's numbers.

## Decision

The refactor keeps float arithmetic **exactly** as it was, step order included, proven by the parity
test. Moving to decimal money is a separate, approved behavior change.

## Consequences

The refactor is provably behavior-neutral. The float footgun remains, but it is now documented
here, flagged in the hot-path facts, and isolated in one file (`pricing/calculator.py`).

## Revisit when

Finance approves a rounding change. Then convert `pricing` to integer cents, update the parity
test's expectations deliberately, and supersede this ADR.
