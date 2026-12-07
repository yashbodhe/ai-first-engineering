---
paths:
  - "**/*.cs"
  - "**/*.csproj"
---

# .NET conventions (loaded when touching C# files)

- One project per module. Only types in the module's root namespace are `public`; everything in
  `Domain/` and `Adapters/` is `internal`. Never add `InternalsVisibleTo` between modules.
- A new module reference needs an entry in `AllowedModuleReferences` (ArchitectureTests.cs) and
  in the module map in docs/ARCHITECTURE.md.
- `Domain/` never touches `System.IO`, `System.Net`, `DateTime.Now`/`UtcNow`, `Guid.NewGuid`,
  `Random`, or `Environment`. Inject `TimeProvider` and ID generators.
- Money is `long` minor units or `decimal`, never `double`.
- Package versions go in `Directory.Packages.props`, not in `.csproj` files.
- Tests: xUnit, `[Theory]` over repeated `[Fact]`s, through public APIs. Finish with `make check`.
