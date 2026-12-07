#!/usr/bin/env bash
# Stop hook: don't let an agent end a turn that left the harness broken
# (broken links, orphan docs, missing doc headers, bad skill frontmatter).
#
# Prose asking agents to "run make ai-check" gets skipped; a hook doesn't.
#
# FAIL OPEN on anything that is not a real finding: a missing python3, a
# non-repo directory, or a missing checker must never trap someone in a turn
# they cannot end. Only a real check failure blocks.
set -uo pipefail

payload=$(cat 2>/dev/null || true)

# Already inside a hook-blocked stop: let it end, or we loop forever.
if printf '%s' "$payload" | grep -q '"stop_hook_active"[[:space:]]*:[[:space:]]*true'; then
  exit 0
fi

root="${CLAUDE_PROJECT_DIR:-$(git rev-parse --show-toplevel 2>/dev/null || true)}"
[[ -n "$root" && -f "$root/scripts/check_docs.py" ]] || exit 0
command -v python3 >/dev/null 2>&1 || exit 0

# Only gate turns that touched docs or agent config; code-only turns are CI's job.
changed=$(cd "$root" && git status --porcelain -- '*.md' .claude 2>/dev/null || true)
[[ -n "$changed" ]] || exit 0

output=$(cd "$root" && python3 scripts/check_docs.py --root . 2>&1)
status=$?
[[ $status -eq 1 ]] || exit 0  # 0 = clean; anything else = tool problem, fail open

python3 -c 'import json,sys; print(json.dumps({"decision":"block","reason":"make ai-check failed. Fix these before finishing:\n"+sys.argv[1]}))' "$output"
