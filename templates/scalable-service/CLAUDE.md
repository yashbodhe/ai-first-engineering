# CLAUDE.md

@AGENTS.md

This file is a thin adapter for Claude Code. All canonical guidance lives in
[AGENTS.md](AGENTS.md) and the docs it routes to, so other agents (Cursor, Codex, Copilot) read the
same source. Add Claude-specific notes here only when they don't apply to other tools.

- Project skills: `.claude/skills/` (catalog: [.claude/skills/README.md](.claude/skills/README.md))
- Project agents: `.claude/agents/`
- Path-scoped rules: `.claude/rules/` (loaded when you touch matching files)
