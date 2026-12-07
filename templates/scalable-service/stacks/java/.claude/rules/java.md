---
paths:
  - "**/*.java"
  - "pom.xml"
---

# Java conventions (loaded when touching Java files)

- Other modules use only a module's root package. Never import another module's `domain` or
  `adapters` packages; `ArchitectureTest` fails if you do.
- A new module dependency needs an entry in `ALLOWED` (ArchitectureTest.java) and in the module
  map in docs/ARCHITECTURE.md.
- `domain` never uses `java.io`, `java.net`, `java.nio`, `System.currentTimeMillis`,
  `Instant.now()`, `UUID.randomUUID()`, `Random`, or `System.getenv`. Inject `Clock` and ID
  suppliers.
- Money is `long` minor units or `BigDecimal`, never `double`.
- Exceptions declare `serialVersionUID` (the build runs `-Xlint:all -Werror`).
- Tests: JUnit 5, parameterized over repeated tests, through public APIs. Finish with `make check`.
