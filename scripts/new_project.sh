#!/usr/bin/env bash
# Generate a new AI-first project from templates/scalable-service plus one stack overlay.
#
#   scripts/new_project.sh <target-dir> --stack <python|typescript|dotnet|java> [--name "Project Name"] [--git]
#
# The target directory must not exist or must be empty. Nothing outside it is touched.
set -euo pipefail

KIT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TEMPLATE="$KIT_ROOT/templates/scalable-service"

usage() {
  echo "usage: $0 <target-dir> --stack <$(ls "$TEMPLATE/stacks" | grep -v README | tr '\n' '|' | sed 's/|$//')> [--name NAME] [--git]" >&2
  exit 2
}

target="" stack="" name="" init_git=false
while [[ $# -gt 0 ]]; do
  case "$1" in
    --stack) stack="${2:-}"; shift 2 ;;
    --name) name="${2:-}"; shift 2 ;;
    --git) init_git=true; shift ;;
    -h|--help) usage ;;
    -*) echo "unknown option: $1" >&2; usage ;;
    *) [[ -z "$target" ]] || usage; target="$1"; shift ;;
  esac
done
[[ -n "$target" && -n "$stack" ]] || usage

stack_dir="$TEMPLATE/stacks/$stack"
[[ -d "$stack_dir" && -f "$stack_dir/stack.mk" && -f "$stack_dir/stack.env" ]] || {
  echo "error: unknown or incomplete stack '$stack' (expected $stack_dir/stack.mk and stack.env)" >&2
  exit 2
}
if [[ -e "$target" && -n "$(ls -A "$target" 2>/dev/null)" ]]; then
  echo "error: $target exists and is not empty" >&2
  exit 2
fi

name="${name:-$(basename "$target")}"
slug="$(printf '%s' "$name" | tr '[:upper:]' '[:lower:]' | sed -E 's/[^a-z0-9]+/-/g; s/^-+|-+$//g')"
STACK="" REFERENCE_MODULE="" REQUIRES=""
# shellcheck disable=SC1090
source "$stack_dir/stack.env"
[[ -n "$STACK" && -n "$REFERENCE_MODULE" ]] || { echo "error: $stack_dir/stack.env must set STACK and REFERENCE_MODULE" >&2; exit 2; }

mkdir -p "$target"
# 1. language-agnostic core (everything except stacks/)
(cd "$TEMPLATE" && tar --exclude='./stacks' -cf - .) | (cd "$target" && tar -xf -)
# 2. stack overlay (stack.env is generator input, not project content)
(cd "$stack_dir" && tar --exclude='./stack.env' -cf - .) | (cd "$target" && tar -xf -)
# 3. harness tooling, copied so the project is self-contained
cp "$KIT_ROOT/scripts/check_docs.py" "$target/scripts/check_docs.py"
chmod +x "$target/scripts/hooks/"*.sh "$target/scripts/check_docs.py"
mv "$target/gitignore" "$target/.gitignore"

[[ -e "$target/$REFERENCE_MODULE" ]] || { echo "error: REFERENCE_MODULE $REFERENCE_MODULE missing from stack '$stack'" >&2; exit 1; }

# 4. fill placeholders in text files
escape() { printf '%s' "$1" | sed -e 's/[\/&|]/\\&/g'; }
today="$(date +%Y-%m-%d)"
grep -rlI --exclude-dir=.git '{{' "$target" | while IFS= read -r file; do
  sed -i.bak \
    -e "s|{{PROJECT_NAME}}|$(escape "$name")|g" \
    -e "s|{{PROJECT_SLUG}}|$(escape "$slug")|g" \
    -e "s|{{STACK}}|$(escape "$STACK")|g" \
    -e "s|{{REFERENCE_MODULE}}|$(escape "$REFERENCE_MODULE")|g" \
    -e "s|{{DATE}}|$today|g" \
    "$file" && rm -f "$file.bak"
done
if leftover=$(grep -rnI --exclude-dir=.git -E '\{\{[A-Z_]+\}\}' "$target"); then
  echo "error: unfilled placeholders remain:" >&2
  echo "$leftover" >&2
  exit 1
fi

if $init_git; then
  git -C "$target" init -q -b main
fi

missing=()
for tool in $REQUIRES; do command -v "$tool" >/dev/null 2>&1 || missing+=("$tool"); done
if [[ ${#missing[@]} -gt 0 ]]; then
  echo "note: this stack needs ${missing[*]} on PATH; install it before running make setup" >&2
fi

cat <<EOF
Created $name ($STACK) in $target

Next:
  cd $target
  make setup      # install dev tools
  make check      # lint + test + ai-check
Then fill in AGENTS.md "What this is", docs/GLOSSARY.md, and the hot-path facts.
EOF
