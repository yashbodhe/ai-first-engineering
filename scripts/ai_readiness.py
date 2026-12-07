#!/usr/bin/env python3
"""AI-readiness audit: score how well a repository supports AI agents.

Language-agnostic and read-only. It never modifies the target repo. It measures
structural signals an agent depends on (entrypoint, navigation, one-command
workflows, tests, file size, guardrails, recorded knowledge) and prints a
markdown report, or JSON with --json.

The score is a conversation starter, not a grade: it tells you where an agent
will struggle first. Pair it with the qualitative review in
skills/ai-first-refactor/analyze.md.

Usage:
  python3 scripts/ai_readiness.py <repo> [--json] [--large-file-lines 500]
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

SOURCE_EXT = {
    ".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".go", ".rs", ".java", ".kt", ".kts",
    ".cs", ".fs", ".rb", ".php", ".swift", ".scala", ".c", ".h", ".cc", ".cpp", ".hpp",
    ".m", ".mm", ".dart", ".ex", ".exs", ".erl", ".clj", ".lua", ".sql", ".sh",
}
SKIP_DIRS = {
    ".git", "node_modules", "vendor", "bin", "obj", "dist", "build", "out", "target", ".venv",
    "venv", "__pycache__", ".idea", ".vscode", "coverage", ".next", ".nuxt", ".terraform",
    "Pods", ".gradle", "generated", "gen", "genproto", "Migrations", "migrations",
}
TEST_PATH_RE = re.compile(
    r"(^|/)(tests?|__tests__|spec|specs|e2e|integration[-_]?tests?)(/|$)"
    r"|(^|/)test_[^/]+\.py$|_test\.(py|go)$|\.(test|spec)\.[jt]sx?$"
    r"|Tests?\.(cs|java|kt|swift)$|[^/]+Tests?/|_spec\.rb$|\.Tests?/",
    re.IGNORECASE,
)
ENTRYPOINTS = ("AGENTS.md", "CLAUDE.md", ".claude/CLAUDE.md", ".github/copilot-instructions.md", ".cursorrules")
GENERATED_RE = re.compile(r"\.(pb|g|gen|generated|designer|min)\.|_pb2\.py$|\.pb\.go$", re.IGNORECASE)


@dataclass
class Dimension:
    name: str
    max_points: int
    points: float = 0.0
    findings: list[str] = field(default_factory=list)
    actions: list[str] = field(default_factory=list)

    def award(self, pts: float, finding: str) -> None:
        self.points += pts
        self.findings.append(f"✔ {finding}")

    def miss(self, finding: str, action: str) -> None:
        self.findings.append(f"✘ {finding}")
        self.actions.append(action)


def list_files(root: Path) -> list[Path]:
    """Prefer git's view (respects .gitignore); fall back to a filtered walk."""
    try:
        out = subprocess.run(
            ["git", "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
            capture_output=True, check=True, timeout=60,
        ).stdout.decode("utf-8", errors="replace")
        files = [root / p for p in out.split("\0") if p]
    except (subprocess.SubprocessError, FileNotFoundError):
        files = [p for p in root.rglob("*") if p.is_file()]
    return [f for f in files if not (SKIP_DIRS & set(f.relative_to(root).parts[:-1])) and f.is_file()]


def line_count(path: Path) -> int:
    try:
        with path.open("rb") as fh:
            return sum(1 for _ in fh)
    except OSError:
        return 0


def read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def find_task_runner(root: Path) -> tuple[str | None, str]:
    """Return (runner name, its target/script text) for the first runner found at the root."""
    for name in ("Makefile", "makefile", "justfile", "Justfile", "Taskfile.yml", "Taskfile.yaml"):
        p = root / name
        if p.is_file():
            return name, read(p)
    pkg = root / "package.json"
    if pkg.is_file():
        try:
            scripts = json.loads(read(pkg)).get("scripts", {})
            return "package.json", "\n".join(f"{k}:" for k in scripts)
        except json.JSONDecodeError:
            pass
    for name in NATIVE_BUILDS:
        if (root / name).is_file():
            return name, read(root / name)
    for pattern in ("*.sln", "src/*.sln", "go.work", "go.mod"):
        hit = next(iter(sorted(root.glob(pattern))), None)
        if hit:
            return hit.relative_to(root).as_posix(), ""
    return None, ""


NATIVE_BUILDS = ("pyproject.toml", "build.gradle", "build.gradle.kts", "pom.xml", "Cargo.toml")


def native_toolchain(runner: str) -> bool:
    """Runners whose toolchain gives build + test as one command without a script (cargo test, dotnet test, ...)."""
    return runner in NATIVE_BUILDS or runner.endswith((".sln", "go.mod", "go.work"))


def has_target(runner_text: str, *names: str) -> bool:
    return any(re.search(rf"^\s*\[?{re.escape(n)}[\w-]*\]?\s*:", runner_text, re.MULTILINE) for n in names)


def audit(root: Path, large_file_lines: int) -> dict:
    files = list_files(root)
    rels = [f.relative_to(root).as_posix() for f in files]
    source = [f for f, r in zip(files, rels) if f.suffix in SOURCE_EXT and not GENERATED_RE.search(r)]
    tests = [f for f in source if TEST_PATH_RE.search(f.relative_to(root).as_posix())]
    prod = [f for f in source if f not in set(tests)]
    md = [f for f, r in zip(files, rels) if f.suffix == ".md"]
    dims: list[Dimension] = []

    # 1. Agent entrypoint
    d = Dimension("Agent entrypoint", 15)
    entry = next((root / n for n in ENTRYPOINTS if (root / n).is_file()), None)
    if entry:
        d.award(10, f"entrypoint found: {entry.relative_to(root)}")
        n = line_count(entry)
        if n <= 200:
            d.award(5, f"{entry.name} is {n} lines (within a 200-line budget)")
        else:
            d.miss(f"{entry.name} is {n} lines", "Trim the entrypoint to a router + non-negotiable facts; move detail into routed docs")
    else:
        d.miss("no AGENTS.md / CLAUDE.md", "Add a thin AGENTS.md: what this is, how to build/test, task router, hot-path facts")
    dims.append(d)

    # 2. Navigation and knowledge
    d = Dimension("Navigation & domain knowledge", 15)
    router = next((root / p for p in ("docs/index.md", "docs/README.md") if (root / p).is_file()), None)
    if router:
        d.award(4, f"docs router: {router.relative_to(root)}")
    else:
        d.miss("no docs router (docs/index.md)", "Add docs/index.md listing every doc with one line on when to read it")
    docs_md = [f for f in md if f.relative_to(root).parts[0] == "docs"]
    if docs_md:
        with_headers = [f for f in docs_md if "when to read" in "\n".join(read(f).splitlines()[:20]).lower()]
        ratio = len(with_headers) / len(docs_md)
        d.points += round(5 * ratio, 1)
        (d.findings if ratio >= 0.5 else d.findings).append(
            f"{'✔' if ratio >= 0.5 else '✘'} {len(with_headers)}/{len(docs_md)} docs carry a 'When to read' header"
        )
        if ratio < 0.5:
            d.actions.append("Add 'When to read / When to stop' headers so agents stop reading early")
    else:
        d.miss("no docs/ directory", "Create docs/ with architecture, glossary, coding standards, test strategy")
    glossary = [r for r in rels if re.search(r"(glossary|domain[-_]?(terms|map))", r, re.IGNORECASE)]
    if glossary or (entry and re.search(r"(?im)^#+.*(glossary|domain terms|terms that)", read(entry))):
        d.award(3, "domain glossary present")
    else:
        d.miss("no domain glossary", "Write a glossary of terms that mean something unusual here (agents guess wrong otherwise)")
    arch = [r for r in rels if re.search(r"(^|/)(architecture|arch|service_shape|design)[^/]*\.md$", r, re.IGNORECASE)]
    if arch:
        d.award(3, f"architecture doc: {arch[0]}")
    else:
        d.miss("no architecture doc", "Document module boundaries and dependency direction in docs/ARCHITECTURE.md")
    dims.append(d)

    # 3. One-command workflows
    d = Dimension("One-command workflows", 15)
    runner, text = find_task_runner(root)
    if runner:
        d.award(5, f"task runner: {runner}")
        for verb, aliases, pts in (("test", ("test",), 5), ("lint", ("lint", "check", "format", "fmt"), 3), ("build", ("build", "compile"), 2)):
            if has_target(text, *aliases) or (native_toolchain(runner) and verb in ("test", "build")):
                d.award(pts, f"'{verb}' is one command")
            else:
                d.miss(f"no '{verb}' target in {runner}", f"Expose `{verb}` as a single command agents can run without guessing")
    else:
        d.miss("no task runner at the root", "Add a Makefile (or equivalent) with setup/build/test/lint/check verbs")
    dims.append(d)

    # 4. Tests
    d = Dimension("Test safety net", 20)
    if tests:
        d.award(5, f"{len(tests)} test files")
        ratio = len(tests) / max(len(prod), 1)
        pts = min(15.0, 15 * ratio / 0.5)
        d.points += round(pts, 1)
        mark = "✔" if ratio >= 0.5 else "✘"
        d.findings.append(f"{mark} test:source file ratio {ratio:.2f} ({len(tests)}:{len(prod)}; target ≥ 0.50)")
        if ratio < 0.5:
            d.actions.append("Add characterization tests around hotspots before refactoring them")
    else:
        d.miss("no tests found", "Start with characterization tests on the highest-traffic paths: agents cannot prove they broke nothing without them")
    dims.append(d)

    # 5. Modularity and file size
    d = Dimension("Modularity & file size", 15)
    sizes = sorted(((line_count(f), f.relative_to(root).as_posix()) for f in prod), reverse=True)
    large = [s for s in sizes if s[0] > large_file_lines]
    huge = [s for s in sizes if s[0] > 2 * large_file_lines]
    if sizes:
        ok_ratio = 1 - len(large) / len(sizes)
        d.points += round(10 * ok_ratio, 1)
        d.findings.append(f"{'✔' if not large else '✘'} {len(large)}/{len(sizes)} source files exceed {large_file_lines} lines")
        if huge:
            d.findings.append(f"✘ {len(huge)} files exceed {2 * large_file_lines} lines")
            d.actions.append("Split the largest files along domain seams; each file should hold one concept an agent can read whole")
        else:
            d.award(5, f"no file exceeds {2 * large_file_lines} lines")
        flat = {}
        for f in prod:
            flat[f.parent] = flat.get(f.parent, 0) + 1
        crowded = sorted(((n, p) for p, n in flat.items() if n > 40), reverse=True)
        if crowded:
            d.findings.append(f"✘ {len(crowded)} directories hold >40 source files flat (largest: {crowded[0][1].relative_to(root)} with {crowded[0][0]})")
            d.actions.append("Group crowded directories into modules with a public API and private internals")
    else:
        d.miss("no source files detected", "Check SOURCE_EXT covers this repo's languages")
    dims.append(d)

    # 6. Guardrails
    d = Dimension("Guardrails", 10)
    if any(r.startswith((".github/workflows/", ".gitlab-ci", "azure-pipelines", ".circleci/", "Jenkinsfile")) for r in rels):
        d.award(3, "CI configuration present")
    else:
        d.miss("no CI configuration", "Run build + test + ai-check in CI on every PR")
    settings = root / ".claude" / "settings.json"
    if settings.is_file() and '"deny"' in read(settings):
        d.award(3, "agent permissions declare a deny list")
    else:
        d.miss("no agent permission deny-list", "Add .claude/settings.json denying destructive commands and secret files")
    if any(r in rels for r in ("lefthook.yml", ".pre-commit-config.yaml", ".husky/pre-commit")) or any(r.startswith(".githooks/") for r in rels):
        d.award(2, "pre-commit hooks configured")
    else:
        d.miss("no pre-commit hooks", "Run fast checks (format, ai-check) at commit time")
    committed_env = [r for r in rels if re.search(r"(^|/)\.env(\.[\w-]+)?$", r) and not r.endswith((".example", ".sample", ".template"))]
    if committed_env:
        d.miss(f"committed env files: {', '.join(committed_env[:3])}", "Remove committed .env files; commit only *.example with placeholders")
    elif not prod:
        d.findings.append("✘ nothing to scan for committed secrets (no source files)")
    else:
        d.award(2, "no committed .env files")
    dims.append(d)

    # 7. Recorded decisions and scoped rules
    d = Dimension("Decisions & scoped rules", 10)
    if any(re.search(r"(^|/)(adr|adrs|decisions)/", r, re.IGNORECASE) for r in rels):
        d.award(5, "architecture decision records present")
    else:
        d.miss("no decision records", "Record why-decisions as ADRs (docs/decisions/) so agents stop re-litigating them")
    scoped = [r for r in rels if r.startswith((".claude/rules/", ".claude/skills/", ".cursor/rules/", ".github/instructions/"))]
    if scoped:
        d.award(5, f"{len(scoped)} path-scoped rules / skills")
    else:
        d.miss("no path-scoped rules or skills", "Encode repeated workflows as skills and area conventions as path-scoped rules")
    dims.append(d)

    total = round(sum(min(x.points, x.max_points) for x in dims))
    return {
        "repo": str(root),
        "score": total,
        "level": level_for(total),
        "stats": {"source_files": len(prod), "test_files": len(tests), "markdown_files": len(md)},
        "largest_files": [{"lines": n, "path": p} for n, p in sizes[:10]],
        "dimensions": [
            {"name": x.name, "points": round(min(x.points, x.max_points), 1), "max": x.max_points,
             "findings": x.findings, "actions": x.actions}
            for x in dims
        ],
    }


def level_for(score: int) -> str:
    if score >= 85:
        return "L4 AI-native"
    if score >= 70:
        return "L3 AI-guided"
    if score >= 50:
        return "L2 AI-assisted"
    if score >= 30:
        return "L1 AI-tolerant"
    return "L0 AI-opaque"


def to_markdown(result: dict) -> str:
    out = [f"# AI-readiness audit: `{Path(result['repo']).name}`", ""]
    out.append(f"**Score: {result['score']}/100 ({result['level']})**  ")
    s = result["stats"]
    out.append(f"{s['source_files']} source files, {s['test_files']} test files, {s['markdown_files']} markdown files")
    out += ["", "| Dimension | Points |", "|---|---|"]
    for d in result["dimensions"]:
        out.append(f"| {d['name']} | {d['points']:g} / {d['max']} |")
    for d in result["dimensions"]:
        out += ["", f"## {d['name']}", ""]
        out += [f"- {f}" for f in d["findings"]]
    if result["largest_files"]:
        out += ["", "## Largest source files", "", "| Lines | File |", "|---|---|"]
        out += [f"| {f['lines']} | `{f['path']}` |" for f in result["largest_files"]]
    actions = [a for d in result["dimensions"] for a in d["actions"]]
    if actions:
        out += ["", "## Suggested next actions (in dimension order)", ""]
        out += [f"{i}. {a}" for i, a in enumerate(actions, 1)]
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("repo", nargs="?", default=".")
    parser.add_argument("--json", action="store_true", help="emit JSON instead of markdown")
    parser.add_argument("--large-file-lines", type=int, default=500)
    args = parser.parse_args(argv)
    root = Path(args.repo).resolve()
    if not root.is_dir():
        print(f"error: {root} is not a directory", file=sys.stderr)
        return 2
    result = audit(root, args.large_file_lines)
    print(json.dumps(result, indent=2) if args.json else to_markdown(result), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
