# Stack: Java

> **When to read:** you need Java-specific layout, tooling, or idioms for this repo.
>
> **When to stop:** after the layout and tooling tables, unless you're adding a dependency, a
> module, or a new kind of test.
>
> **Adjacent docs:** [ARCHITECTURE.md](ARCHITECTURE.md), [CODING_STANDARDS.md](CODING_STANDARDS.md),
> [TEST_STRATEGY.md](TEST_STRATEGY.md).

---

## Layout

| Concept (from ARCHITECTURE.md) | Java location |
|---|---|
| Modules root | `src/main/java/com/example/app/modules/` |
| Module public API | the module's **root package** (`...modules.<name>`): service, records, exceptions, ports, `<Name>Module` factory |
| Domain | `...modules.<name>.domain`, internal to the module |
| Adapters | `...modules.<name>.adapters`, internal; exposed only through the `<Name>Module` factory |
| Composition root | `src/main/java/com/example/app/Composition.java` (`Main.java` runs it) |
| Tests | `src/test/java/com/example/app/`; architecture rules: `ArchitectureTest.java` |

### How boundaries are enforced

Java can't make a class visible to its own module's root package yet hidden from other
modules, so **ArchUnit** enforces the boundary instead:

- Code outside a module must not depend on its `domain` or `adapters` packages.
- A module may depend only on the modules listed in `ALLOWED` (in `ArchitectureTest`). Update that
  map together with the module map in ARCHITECTURE.md.
- `domain` packages must not use I/O, the clock, randomness, UUID generation, or the environment.

Use package-private visibility inside a package wherever you can; it costs nothing and narrows what
agents can reach.

## Tooling

| Verb | Tool |
|---|---|
| setup | `mvn dependency:go-offline` |
| build / lint | `javac -Xlint:all -Werror` through Maven (`pom.xml`) |
| test | JUnit 5 + ArchUnit through Surefire |
| fmt | not configured yet; add Spotless with google-java-format and wire `make fmt` |
| mutation testing | PIT (`pitest-maven`) |

## Idioms

- `record` for domain values; validate invariants in the compact constructor.
- Constructor injection; no static mutable state; no service locators.
- Money: `long` minor units or `BigDecimal`, never `double` or `float`.
- Clock: inject `java.time.Clock`; IDs: inject a `Supplier<String>`.
- `Optional` for "may be absent" return values, never for fields or parameters.
- Prefer `@ParameterizedTest` + `@MethodSource` over many near-identical tests.
