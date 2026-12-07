"""Tests for the kit's own tooling: check_docs.py and ai_readiness.py."""

from __future__ import annotations

import contextlib
import io
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT / "scripts"))

import ai_readiness  # noqa: E402
import check_docs  # noqa: E402

HEADER = "> **When to read:** x\n>\n> **When to stop:** y\n"


def write(root: Path, files: dict[str, str]) -> None:
    for rel, content in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(textwrap.dedent(content))


def good_repo() -> dict[str, str]:
    return {
        "AGENTS.md": "# Agents\n\n- [Architecture](docs/ARCH.md)\n- [Index](docs/index.md)\n",
        "CLAUDE.md": "@AGENTS.md\n",
        "docs/index.md": f"# Index\n{HEADER}\n[arch](ARCH.md)\n",
        "docs/ARCH.md": f"# Arch\n{HEADER}\nSee [index](index.md) and `[not a link](nowhere.md)`.\n"
        "```\n[fenced](nowhere.md)\n```\n",
        ".claude/skills/do-thing/SKILL.md": "---\nname: do-thing\ndescription: does a thing\n---\n# Do\n",
        ".claude/agents/verifier.md": "---\nname: verifier\ndescription: verifies\n---\nbody\n",
    }


def run_check(root: Path) -> tuple[int, str]:
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = check_docs.main(["--root", str(root)])
    return code, out.getvalue()


class CheckDocsTest(unittest.TestCase):
    def test_clean_repo_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            write(Path(tmp), good_repo())
            code, out = run_check(Path(tmp))
            self.assertEqual(code, 0, out)
            self.assertIn("ai-check: OK (2 docs", out)

    def test_each_defect_is_reported(self) -> None:
        cases = [
            ("missing AGENTS.md", {"AGENTS.md": None}, "AGENTS.md is missing"),
            ("AGENTS.md over budget", {"AGENTS.md": "[i](docs/index.md)\n[a](docs/ARCH.md)\n" + "x\n" * 250}, "budget 200"),
            ("broken link", {"docs/ARCH.md": f"# A\n{HEADER}\n[gone](GONE.md)\n"}, "broken link -> GONE.md"),
            ("missing header", {"docs/ARCH.md": "# A\nno header\n"}, "missing 'when to read'"),
            ("orphan doc", {"docs/LOST.md": f"# L\n{HEADER}"}, "docs/LOST.md: orphan doc"),
            ("broken CLAUDE import", {"CLAUDE.md": "@AGENTS.md\n@docs/NOPE.md\n"}, "broken import -> @docs/NOPE.md"),
            ("skill name mismatch", {".claude/skills/do-thing/SKILL.md": "---\nname: other\ndescription: d\n---\n"}, "!= directory"),
            ("skill without frontmatter", {".claude/skills/do-thing/SKILL.md": "# no frontmatter\n"}, "missing or unterminated"),
            ("agent without description", {".claude/agents/verifier.md": "---\nname: verifier\n---\n"}, "agent definition needs"),
        ]
        for name, overrides, expected in cases:
            with self.subTest(name), tempfile.TemporaryDirectory() as tmp:
                files = {**good_repo(), **overrides}
                write(Path(tmp), {k: v for k, v in files.items() if v is not None})
                code, out = run_check(Path(tmp))
                self.assertEqual(code, 1, out)
                self.assertIn(expected, out)

    def test_skill_assets_are_not_link_checked(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            files = good_repo()
            files[".claude/skills/do-thing/assets/TEMPLATE.md"] = "[only valid once instantiated](docs/X.md)\n"
            write(Path(tmp), files)
            code, out = run_check(Path(tmp))
            self.assertEqual(code, 0, out)

    def test_adr_directory_is_exempt_from_headers(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            files = good_repo()
            files["docs/index.md"] += "[adr](decisions/0001-x.md)\n"
            files["docs/decisions/0001-x.md"] = "# 0001. X\n"
            write(Path(tmp), files)
            code, out = run_check(Path(tmp))
            self.assertEqual(code, 0, out)


class AiReadinessTest(unittest.TestCase):
    def test_examples_score_at_opposite_ends(self) -> None:
        before = ai_readiness.audit(KIT / "examples" / "before", 500)
        after = ai_readiness.audit(KIT / "examples" / "after", 500)
        self.assertLess(before["score"], 30, before)
        self.assertGreaterEqual(after["score"], 85, after)

    def test_empty_directory_scores_zero_without_crashing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = ai_readiness.audit(Path(tmp), 500)
            self.assertEqual(result["score"], 0)
            self.assertIn("✘ no source files detected", result["dimensions"][4]["findings"])

    def test_large_files_are_flagged(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            write(Path(tmp), {"src/big.py": "x = 1\n" * 1200, "src/small.py": "y = 2\n"})
            result = ai_readiness.audit(Path(tmp), 500)
            self.assertEqual(result["largest_files"][0], {"lines": 1200, "path": "src/big.py"})
            modularity = result["dimensions"][4]
            self.assertIn("✘ 1/2 source files exceed 500 lines", modularity["findings"])


if __name__ == "__main__":
    unittest.main()
