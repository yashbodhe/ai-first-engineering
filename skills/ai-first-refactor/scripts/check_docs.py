#!/usr/bin/env python3
"""Harness self-consistency check for an AI-first repository.

Verifies the things an agent relies on to navigate a repo, so they fail loudly
instead of rotting quietly:

  1. An agent entrypoint (AGENTS.md) exists and stays within its line budget.
  2. CLAUDE.md, if present, imports AGENTS.md instead of duplicating it.
  3. Every routed doc carries a "When to read" / "When to stop" header.
  4. Every routed doc is reachable from a router (AGENTS.md or docs/index.md).
  5. Every relative markdown link resolves.
  6. Every skill and agent definition has valid frontmatter.

Stdlib only. Exit code 0 = clean, 1 = findings, 2 = usage error.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
FENCE_RE = re.compile(r"^\s*(```|~~~)")
HEADER_SCAN_LINES = 20
SKIP_HEADER_MARKER = "<!-- ai-check: skip-header -->"
EXEMPT_HEADER_DIRS = {"decisions"}  # ADRs have their own fixed format


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)


def rel(path: Path, root: Path) -> str:
    try:
        return str(path.relative_to(root))
    except ValueError:
        return str(path)


def iter_lines_outside_fences(text: str):
    in_fence = False
    for lineno, line in enumerate(text.splitlines(), start=1):
        if FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if not in_fence:
            yield lineno, line


def strip_inline_code(line: str) -> str:
    return re.sub(r"`[^`]*`", "", line)


def links_in(path: Path) -> list[tuple[int, str]]:
    text = path.read_text(encoding="utf-8", errors="replace")
    found = []
    for lineno, line in iter_lines_outside_fences(text):
        for match in LINK_RE.finditer(strip_inline_code(line)):
            found.append((lineno, match.group(1)))
    return found


def resolve_link(source: Path, target: str) -> Path | None:
    """Return the filesystem path a relative link points at, or None if not checkable."""
    if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.IGNORECASE) or target.startswith("#"):
        return None  # URL, mailto:, or in-page anchor
    target = target.split("#", 1)[0]
    target = re.sub(r":\d+(-\d+)?$", "", target)  # file.py:42 style anchors
    if not target:
        return None
    return (source.parent / target).resolve()


def parse_frontmatter(path: Path) -> dict[str, str] | None:
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    meta: dict[str, str] = {}
    for line in lines[1:]:
        if line.strip() == "---":
            return meta
        if ":" in line and not line.startswith((" ", "\t", "-")):
            key, _, value = line.partition(":")
            meta[key.strip()] = value.strip().strip("\"'")
    return None  # unterminated


def check_entrypoint(root: Path, max_lines: int, report: Report) -> None:
    agents = root / "AGENTS.md"
    if not agents.is_file():
        report.error("AGENTS.md is missing: agents have no entrypoint into this repo")
        return
    n = len(agents.read_text(encoding="utf-8").splitlines())
    if n > max_lines:
        report.error(
            f"AGENTS.md is {n} lines (budget {max_lines}): move detail into routed docs, "
            "keep only the router and non-negotiable facts"
        )
    claude = root / "CLAUDE.md"
    if claude.is_file():
        text = claude.read_text(encoding="utf-8")
        if not re.search(r"^@AGENTS\.md\s*$", text, re.MULTILINE):
            report.warn("CLAUDE.md does not import @AGENTS.md: two entrypoints will drift apart")


def check_headers(docs: list[Path], root: Path, report: Report) -> None:
    for doc in docs:
        if EXEMPT_HEADER_DIRS & set(doc.relative_to(root).parts):
            continue
        head = "\n".join(doc.read_text(encoding="utf-8").splitlines()[:HEADER_SCAN_LINES]).lower()
        if SKIP_HEADER_MARKER in head:
            continue
        missing = [h for h in ("when to read", "when to stop") if h not in head]
        if missing:
            report.error(
                f"{rel(doc, root)}: missing {' and '.join(repr(m) for m in missing)} "
                f"in the first {HEADER_SCAN_LINES} lines (progressive-disclosure header)"
            )


def check_links(files: list[Path], root: Path, report: Report) -> None:
    for source in files:
        for lineno, target in links_in(source):
            resolved = resolve_link(source, target)
            if resolved is not None and not resolved.exists():
                report.error(f"{rel(source, root)}:{lineno}: broken link -> {target}")
        if source.name == "CLAUDE.md":
            for lineno, line in iter_lines_outside_fences(source.read_text(encoding="utf-8")):
                m = re.match(r"^@(\S+)\s*$", line)
                if m and not (source.parent / m.group(1)).exists():
                    report.error(f"{rel(source, root)}:{lineno}: broken import -> @{m.group(1)}")


def check_orphans(docs: list[Path], routers: list[Path], root: Path, report: Report) -> None:
    """A doc no router reaches is invisible to an agent that follows the router."""
    reachable: set[Path] = set()
    frontier = [r for r in routers if r.is_file()]
    seen: set[Path] = set()
    while frontier:
        current = frontier.pop()
        if current in seen:
            continue
        seen.add(current)
        for _, target in links_in(current):
            resolved = resolve_link(current, target)
            if resolved is None or not resolved.is_file():
                continue
            reachable.add(resolved)
            if resolved.suffix == ".md":
                frontier.append(resolved)
    for doc in docs:
        if doc.resolve() not in reachable and doc.resolve() not in {r.resolve() for r in routers}:
            report.error(
                f"{rel(doc, root)}: orphan doc, not reachable from "
                f"{' or '.join(rel(r, root) for r in routers if r.is_file())}"
            )


def check_definitions(skills_dirs: list[Path], agents_dirs: list[Path], root: Path, report: Report) -> None:
    for skills_dir in skills_dirs:
        if not skills_dir.is_dir():
            continue
        for skill_dir in sorted(p for p in skills_dir.iterdir() if p.is_dir()):
            skill = skill_dir / "SKILL.md"
            if not skill.is_file():
                report.error(f"{rel(skill_dir, root)}: skill directory has no SKILL.md")
                continue
            meta = parse_frontmatter(skill)
            if meta is None:
                report.error(f"{rel(skill, root)}: missing or unterminated YAML frontmatter")
                continue
            for key in ("name", "description"):
                if not meta.get(key):
                    report.error(f"{rel(skill, root)}: frontmatter has no '{key}'")
            if meta.get("name") and meta["name"] != skill_dir.name:
                report.error(f"{rel(skill, root)}: name '{meta['name']}' != directory '{skill_dir.name}'")
    for agents_dir in agents_dirs:
        if not agents_dir.is_dir():
            continue
        for agent in sorted(agents_dir.glob("*.md")):
            meta = parse_frontmatter(agent)
            if meta is None or not meta.get("name") or not meta.get("description"):
                report.error(f"{rel(agent, root)}: agent definition needs frontmatter with name and description")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", default=".", help="repository root (default: .)")
    parser.add_argument("--docs", action="append", help="routed doc directory, repeatable (default: docs)")
    parser.add_argument("--skills", action="append", help="skills directory, repeatable (default: .claude/skills)")
    parser.add_argument("--agents", action="append", help="agents directory, repeatable (default: .claude/agents)")
    parser.add_argument("--agents-max-lines", type=int, default=200, help="AGENTS.md line budget (default: 200)")
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"error: {root} is not a directory", file=sys.stderr)
        return 2

    doc_dirs = [root / d for d in (args.docs or ["docs"])]
    skills_dirs = [root / d for d in (args.skills or [".claude/skills"])]
    agents_dirs = [root / d for d in (args.agents or [".claude/agents"])]

    docs = sorted(p for d in doc_dirs if d.is_dir() for p in d.rglob("*.md"))
    routers = [root / "AGENTS.md"] + [d / "index.md" for d in doc_dirs]
    link_sources = sorted(
        {*docs, *(p for p in [root / "AGENTS.md", root / "CLAUDE.md", root / "README.md"] if p.is_file())}
        | {
            p
            for d in skills_dirs + agents_dirs
            if d.is_dir()
            for p in d.rglob("*.md")
            # assets/ holds templates whose links resolve where they get instantiated, not here
            if "assets" not in p.relative_to(d).parts
        }
    )

    report = Report()
    check_entrypoint(root, args.agents_max_lines, report)
    check_headers(docs, root, report)
    check_links(link_sources, root, report)
    check_orphans(docs, routers, root, report)
    check_definitions(skills_dirs, agents_dirs, root, report)

    for w in report.warnings:
        print(f"warn:  {w}")
    for e in report.errors:
        print(f"error: {e}")
    checked = f"{len(docs)} docs, {len(link_sources)} files link-checked"
    if report.errors:
        print(f"ai-check: FAILED ({len(report.errors)} error(s), {checked})")
        return 1
    print(f"ai-check: OK ({checked})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
