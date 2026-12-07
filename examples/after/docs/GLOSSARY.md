# Glossary

> **When to read:** a request field or error code is cryptic.
>
> **When to stop:** once you've found the term.
>
> **Adjacent docs:** [ARCHITECTURE.md](ARCHITECTURE.md).

The wire protocol keeps the legacy short names, because clients depend on them.

| Term | Means |
|---|---|
| `t` | request type: `q` quote, `o` place order, `g` get order |
| `q` / `p` (in an item) | quantity / unit price |
| `tier` | customer tier: `g` gold (10% off above 100), `s` silver (5% off, always) |
| `coupon` | `SAVE10` (−10) or `BIG20` (−20), applied when the subtotal ≥ 50; unknown codes are ignored |
| `region` | 2-letter tax region; unknown or absent → 5% default |
| `e` | error code: `no items`, `bad item`, `bad region`, `nf` (not found), `?` (unknown type) |
| bulk discount | 3% off a line with quantity ≥ 10 |
