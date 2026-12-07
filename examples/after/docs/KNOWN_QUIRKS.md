# Known quirks (pinned behavior)

> **When to read:** before "fixing" something that looks like a bug.
>
> **When to stop:** once you've checked whether the behavior is listed.
>
> **Adjacent docs:** [decisions/README.md](decisions/README.md), [ARCHITECTURE.md](ARCHITECTURE.md).

These behaviors were found during the AI-first refactor and are **pinned by the parity test**.
They are open questions for the business, not defects to fix in a refactor. Changing any of them is a
behavior change: it needs a ticket and approval, and it means deliberately updating the parity
test.

| Quirk | Where | Status |
|---|---|---|
| `get` (`t: "g"`) requests are rejected unless they also carry valid `items` | `orders/domain.py::validate` | open question |
| Unknown coupon codes are silently ignored | `pricing/calculator.py::_apply_coupon` | confirmed with finance |
| Gold discount needs subtotal **> 100**, while coupons need **≥ 50** | `pricing/rules.py` | open question |
| An empty-string region skips validation and gets the default tax | `orders/domain.py::validate` | open question |
| Money is a binary float, rounded at the end | `pricing/calculator.py` | ADR 0001 |
