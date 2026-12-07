# Glossary

> **When to read:** when a domain term is unfamiliar, or a familiar word seems to be used in an
> unusual way.
>
> **When to stop:** once you've found the term. Add one if it's missing.
>
> **Adjacent docs:** [ARCHITECTURE.md](ARCHITECTURE.md).

---

Terms that **mean something different here** than they do elsewhere come first. Those are the
ones agents get wrong. Code, docs and conversations use these exact words.

## Overloaded terms (read these)

| Term | Means here | Does NOT mean |
|---|---|---|
| *example:* Catalog | the list of products a customer can order | a UI catalog or a config registry |

## Domain terms

| Term | Definition | Where in code |
|---|---|---|
| Order | a customer's request to buy one or more products | `orders` module |
| SKU | stock-keeping unit; the unique product identifier | `catalog` module |
| Minor units | integer amount in the currency's smallest unit (cents) | all money fields |
