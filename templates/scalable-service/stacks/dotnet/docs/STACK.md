# Stack: .NET (C#)

> **When to read:** you need .NET-specific layout, tooling, or idioms for this repo.
>
> **When to stop:** after the layout and tooling tables, unless you're adding a project, a
> package, or a new kind of test.
>
> **Adjacent docs:** [ARCHITECTURE.md](ARCHITECTURE.md), [CODING_STANDARDS.md](CODING_STANDARDS.md),
> [TEST_STRATEGY.md](TEST_STRATEGY.md).

---

## Layout

| Concept (from ARCHITECTURE.md) | .NET location |
|---|---|
| Modules root | `src/Modules/`, **one project per module** (`App.Modules.<Name>`) |
| Module public API | `public` types in the module's root namespace (`App.Modules.<Name>`) |
| Domain | `src/Modules/<Name>/Domain/`, all types `internal` |
| Adapters | `src/Modules/<Name>/Adapters/`, all types `internal`, exposed through a `<Name>Module` factory |
| Composition root | `src/App/Composition.cs` (and `Program.cs`) |
| Tests | `tests/App.Tests/`; architecture tests: `ArchitectureTests.cs` |
| Solution | `App.slnx`; SDK pinned in `global.json` |

### How boundaries are enforced

- **Compiler:** module internals are `internal`, so another module referencing them gets
  `CS0122`. Never add `InternalsVisibleTo` between modules.
- **Project references:** a module may reference only the modules in `AllowedModuleReferences`
  (in `ArchitectureTests.cs`). Update that map together with the module map in ARCHITECTURE.md.
- **Architecture tests:** public types exist only in a module's root namespace, and `Domain/`
  contains no I/O, clock, randomness, or environment access.

## Tooling

| Verb | Tool |
|---|---|
| setup | `dotnet restore` (NuGet; versions centralized in `Directory.Packages.props`) |
| build | `dotnet build`, with warnings as errors and code style enforced (`Directory.Build.props`, `.editorconfig`) |
| test | xUnit via `dotnet test` |
| lint / fmt | `dotnet format` (`--verify-no-changes` for lint) |
| mutation testing | Stryker.NET (`dotnet tool install -g dotnet-stryker`) |

## Idioms

- `sealed record` for domain values; constructor validation for invariants.
- Primary constructors for services; dependencies injected, never `new`-ed inside a module.
- Money: `long` minor units or `decimal`, never `double` or `float`.
- Clock: inject `TimeProvider`; IDs and randomness: inject a `Func<string>` or an interface.
- Implicit usings are **off**: every dependency is a visible `using`, which keeps the domain
  purity check honest.
- Prefer `[Theory]` + `TheoryData` over many near-identical `[Fact]`s.
