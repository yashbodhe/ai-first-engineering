# Stacks: language-specific overlays

The template core (everything in `templates/scalable-service/` outside `stacks/`) is
**language-agnostic**: agent entrypoint, docs, harness, permissions, skills, and the Makefile
*verbs*. A stack is an overlay copied on top of the core that supplies the language-specific
parts. `scripts/new_project.sh --stack <name>` does the merge.

| Stack | Runtime | Test runner | Architecture enforcement | Lint gate |
|---|---|---|---|---|
| [python](python/) | Python 3.11+ | `unittest` | AST import test | ruff |
| [typescript](typescript/) | Node 22.18+ | `node:test` | import-scan test | `tsc --strict` |
| [dotnet](dotnet/) | .NET 10 SDK | xUnit | `internal` per module project (compiler) + reflection tests | `dotnet format` + warnings as errors |
| [java](java/) | JDK 21 + Maven | JUnit 5 | ArchUnit | `javac -Xlint:all -Werror` |

## The stack contract

A stack directory **must** provide:

| File | Purpose |
|---|---|
| `stack.mk` | implements `setup`, `build`, `test`, `lint`, `fmt`, each with a `## description` for `make help` |
| `stack.env` | `STACK=<display name>`, `REFERENCE_MODULE=<path to the module agents should copy>`, `REQUIRES=<tools on PATH>` |
| `docs/STACK.md` | maps every concept in `docs/ARCHITECTURE.md` to a concrete path, plus tooling and idioms. Needs the *When to read / When to stop* header |
| `.claude/rules/<lang>.md` | path-scoped conventions with `paths:` frontmatter (≤ 80 lines) |
| two sample modules | one depending on the other **through its public API only**, each with a `README.md` (owns / never / public API / invariants) |
| an architecture test | runs inside `make test`; fails on cross-module internal imports and on side effects in `domain/`; **fails when it scans zero files** |
| a composition root | the one place adapters are chosen and modules are wired |

And it must satisfy:

- After `make setup`, `make test` is **offline and deterministic**, with no network, secrets, or wall clock.
- A missing tool makes its verb **fail with a fix-it message**; it never silently passes.
- Money uses integer minor units or a decimal type.
- The generated project passes `make setup test ai-check` straight after generation
  (`make verify-templates` at the kit root checks this for every stack whose `REQUIRES` tools
  are installed; `STRICT=1` fails if any stack had to be skipped).

## Adding a stack (Go, Rust, Kotlin, ...)

1. Copy the closest existing stack directory to `stacks/<name>/`.
2. Re-implement the same two modules (`catalog`, `orders`) with the same public behavior. The
   shared behavior makes stacks comparable and keeps the core docs accurate.
3. Port the architecture test to the language's import syntax. For example, in Go, use
   `go list -deps` or parse the imports with `go/parser`. Where the language has a visibility
   level between "package" and "public" (like .NET's `internal`), use it and let the compiler
   enforce the boundary, as the `dotnet` stack does.
4. Write `docs/STACK.md` and `.claude/rules/<name>.md`.
5. Add the stack to the table above and to `STACKS` in the kit's root `Makefile`.
6. Run `make verify-templates`.
