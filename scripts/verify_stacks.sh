#!/usr/bin/env bash
# Generate a project for each stack and run its verbs inside it.
#
#   scripts/verify_stacks.sh "<make targets>" <stack>...
#
# A stack whose toolchain (REQUIRES in stack.env) is missing on this machine is
# reported as SKIPPED, loudly, never as passed. STRICT=1 (use in CI) turns any
# skip into a failure, so CI proves every stack.
set -uo pipefail

KIT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
targets="$1"; shift
[[ $# -gt 0 ]] || { echo "usage: $0 \"<targets>\" <stack>..." >&2; exit 2; }

tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
passed=() skipped=() failed=()

for stack in "$@"; do
  REQUIRES=""
  # shellcheck disable=SC1090
  source "$KIT_ROOT/templates/scalable-service/stacks/$stack/stack.env"
  missing=()
  for tool in $REQUIRES; do command -v "$tool" >/dev/null 2>&1 || missing+=("$tool"); done
  if [[ ${#missing[@]} -gt 0 ]]; then
    echo "── stack: $stack  SKIPPED (missing: ${missing[*]})"
    skipped+=("$stack")
    continue
  fi
  echo "── stack: $stack"
  if "$KIT_ROOT/scripts/new_project.sh" "$tmp/$stack" --stack "$stack" --name "Verify $stack" >/dev/null \
     && make -s -C "$tmp/$stack" $targets; then
    passed+=("$stack")
  else
    failed+=("$stack")
  fi
done

echo
echo "stacks passed:  ${passed[*]:-none}"
[[ ${#skipped[@]} -eq 0 ]] || echo "stacks SKIPPED: ${skipped[*]} (toolchain not installed here; STRICT=1 makes this fail)"
[[ ${#failed[@]} -eq 0 ]] || { echo "stacks FAILED:  ${failed[*]}"; exit 1; }
[[ ${#passed[@]} -gt 0 ]] || { echo "no stack was verified"; exit 1; }
if [[ ${#skipped[@]} -gt 0 && "${STRICT:-0}" == "1" ]]; then exit 1; fi
exit 0
