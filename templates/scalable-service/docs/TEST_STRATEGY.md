# Test strategy

> **When to read:** writing tests, deciding what to test, or reviewing a change's test coverage.
>
> **When to stop:** after "What every change needs", unless you are adding a new kind of test.
>
> **Adjacent docs:** [CODING_STANDARDS.md](CODING_STANDARDS.md), [STACK.md](STACK.md) (test runner
> and file conventions), [ARCHITECTURE.md](ARCHITECTURE.md).

---

## What every change needs

- **New logic ships with a test in the same change.**
- **Bug fix → a test that fails before the fix and passes after.**
- **Refactor → no test changes needed.** If tests had to change, it wasn't a pure refactor.
- `make test` stays **offline, deterministic, and secret-free**. Agents must be able to run it
  anywhere.

## Test types

| Type | Scope | Doubles | Where |
|---|---|---|---|
| Unit | one domain function or class | none needed (pure) | next to the module |
| Module | a module through its public API | in-memory adapters | module tests |
| Architecture | import rules between modules | none | `tests/` (runs in `make test`) |
| Characterization / parity | pins existing behavior before a refactor | as needed | next to the code being refactored |
| Integration | a real adapter against real infra | none | separate target; not in `make test` |

## Rules

- Test through public APIs; don't reach into private functions. If logic needs direct testing,
  extract it into its own unit.
- Prefer table-driven / parameterized tests over many near-identical tests.
- Inject clock, IDs, and randomness, so there is no sleeping and no flakiness.
- One behavior per test name; the name says the behavior, not the method.
- A test that passes when it checks nothing is a bug. Assert on outcomes, not on "no exception".

## Measuring test quality

Coverage tells you what ran, not what was checked. Before handing a module to an agent for a
large refactor, run mutation testing on it (see [STACK.md](STACK.md) for the tool). Surviving
mutants mark behavior that no test pins.
