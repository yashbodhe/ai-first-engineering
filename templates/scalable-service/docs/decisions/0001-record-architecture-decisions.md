# 0001. Record architecture decisions as ADRs

- **Status:** Accepted
- **Date:** {{DATE}}

## Context

Agents have no memory between sessions, and new teammates don't have the history. Deliberate but
unusual choices get "fixed" by whoever doesn't know the reason.

## Decision

We will record every lasting architectural decision as a short ADR in `docs/decisions/`, using
[TEMPLATE.md](TEMPLATE.md), and list it in [README.md](README.md).

## Consequences

Writing a decision down costs a few minutes. In return, agents can check intent before
changing something that looks wrong, and reviewers can point to the record instead of
re-arguing the decision.

## Revisit when

ADRs go unread, or start duplicating content that belongs in the canonical docs.
