# Skills catalog

Skills capture repeated multi-step workflows. Each one is reviewed, tested, and versioned like code.

| Skill | Tier | Purpose |
|---|---|---|
| [_template](_template/SKILL.md) | — | starter for new skills (not invocable) |
| [teach-harness](teach-harness/SKILL.md) | shared | turn a recurring mistake into a durable repo fix |
| [verify-change](verify-change/SKILL.md) | shared | independent verification by a fresh read-only agent |

## Conventions

- Directory name: `lowercase-kebab-case`, ≤ 48 characters; the frontmatter `name` matches it.
- Team-owned skills use a double-dash prefix: `<team>--<skill>`.
- Every skill states its inputs, its steps, its outputs, when it stops, and what it must never do.
- Keep `SKILL.md` under ~250 lines; move long procedures into sibling files it links to.
- Add a row here. `make ai-check` validates frontmatter and links.
