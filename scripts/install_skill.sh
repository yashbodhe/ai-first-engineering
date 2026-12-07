#!/usr/bin/env bash
# Install the ai-first-refactor skill into an existing repository, so that Claude Code
# (or any agent that reads .claude/skills) can run /ai-first-refactor there.
#
#   scripts/install_skill.sh <target-repo> [--force]
#
# Symlinks inside the skill (scripts/, assets/) are copied as real files so the
# installed skill is self-contained. Only <target-repo>/.claude/skills/ai-first-refactor
# is written.
set -euo pipefail

KIT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SKILL_SRC="$KIT_ROOT/skills/ai-first-refactor"

target="${1:-}"
force="${2:-}"
[[ -n "$target" && -d "$target" ]] || { echo "usage: $0 <target-repo> [--force]" >&2; exit 2; }

dest="$target/.claude/skills/ai-first-refactor"
if [[ -e "$dest" && "$force" != "--force" ]]; then
  echo "error: $dest already exists (re-run with --force to replace it)" >&2
  exit 2
fi

rm -rf "$dest"
mkdir -p "$dest"
cp -RL "$SKILL_SRC/." "$dest/"

for f in SKILL.md analyze.md refactor.md validate.md scripts/ai_readiness.py scripts/check_docs.py assets/AGENTS.template.md; do
  [[ -f "$dest/$f" && ! -L "$dest/$f" ]] || { echo "error: install incomplete, $f missing" >&2; exit 1; }
done

echo "Installed ai-first-refactor into $dest"
echo "In that repo, run: /ai-first-refactor        (analyze + plan, then stops for your approval)"
