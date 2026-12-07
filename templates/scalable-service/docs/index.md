# Documentation index

> **When to read:** when the task router in [AGENTS.md](../AGENTS.md) doesn't cover your task, or
> when adding a new doc.
>
> **When to stop:** once you've found the one doc your task needs.
>
> **Adjacent docs:** [../AGENTS.md](../AGENTS.md).

---

Every doc in `docs/` must be listed here or in `AGENTS.md`. `make ai-check` fails on orphan docs,
because a doc no router reaches is invisible to an agent.

| Doc | Read when |
|---|---|
| [ARCHITECTURE.md](ARCHITECTURE.md) | placing code, adding a module, or crossing a module boundary |
| [GLOSSARY.md](GLOSSARY.md) | a domain term is unfamiliar or seems to mean something unusual |
| [CODING_STANDARDS.md](CODING_STANDARDS.md) | writing or reviewing any code |
| [STACK.md](STACK.md) | you need language-specific layout, tooling or idioms |
| [TEST_STRATEGY.md](TEST_STRATEGY.md) | writing tests or deciding what to test |
| [decisions/README.md](decisions/README.md) | asking "why is it built this way?" or making a lasting decision |
| [harness/operating-model.md](harness/operating-model.md) | sizing a task: how much planning and verification it needs |
| [harness/completion-gate.md](harness/completion-gate.md) | deciding whether a task is actually done |

## Authoring rules for new docs

1. Start with the `When to read / When to stop / Adjacent docs` header (see any doc here).
2. Put a summary or decision table near the top; detail goes below it.
3. Add a row to this table (or to the `AGENTS.md` router if agents need it on most tasks).
4. Module-specific docs live **with the module** (`<module>/README.md`), not here.
5. Run `make ai-check`.
