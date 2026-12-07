"""Architecture rules, enforced as tests (see docs/ARCHITECTURE.md).

1. A module imports another module only through its public API (`app.modules.<other>`).
2. Domain code imports nothing with side effects.

The test fails if it scans nothing: a check that checks nothing must not pass.
"""

from __future__ import annotations

import ast
import unittest
from pathlib import Path

MODULES_ROOT = Path(__file__).resolve().parent.parent / "src" / "app" / "modules"
MODULES_PKG = "app.modules"
SIDE_EFFECT_IMPORTS = {
    "os",
    "sys",
    "time",
    "random",
    "secrets",
    "socket",
    "subprocess",
    "pathlib",
    "shutil",
    "requests",
    "httpx",
    "urllib",
    "http",
    "sqlite3",
    "asyncio",
    "threading",
    "uuid",
    "logging",
}


def module_of(path: Path) -> str:
    return path.relative_to(MODULES_ROOT).parts[0]


def absolute_imports(path: Path) -> list[tuple[int, str]]:
    """Every imported module name in `path`, with relative imports resolved."""
    package_parts = ["app", "modules", *path.relative_to(MODULES_ROOT).parent.parts]
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    found: list[tuple[int, str]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found += [(node.lineno, alias.name) for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                base = package_parts[: len(package_parts) - (node.level - 1)]
                name = ".".join(base + ([node.module] if node.module else []))
            else:
                name = node.module or ""
            found.append((node.lineno, name))
    return found


class ArchitectureTest(unittest.TestCase):
    def setUp(self) -> None:
        self.files = sorted(MODULES_ROOT.rglob("*.py"))
        modules = {module_of(f) for f in self.files if f.parent != MODULES_ROOT}
        self.assertGreaterEqual(len(modules), 1, f"no modules found under {MODULES_ROOT}: check the path")

    def test_modules_import_each_other_only_through_public_api(self) -> None:
        violations = []
        for path in self.files:
            if path.parent == MODULES_ROOT:
                continue
            own = module_of(path)
            for lineno, name in absolute_imports(path):
                parts = name.split(".")
                if parts[:2] != ["app", "modules"] or len(parts) < 3 or parts[2] == own:
                    continue
                if len(parts) > 3:
                    violations.append(f"{path.relative_to(MODULES_ROOT)}:{lineno} imports {name}")
        self.assertEqual(violations, [], "import other modules via app.modules.<name> only")

    def test_domain_is_free_of_side_effects(self) -> None:
        violations = []
        domain_files = [f for f in self.files if "domain" in f.relative_to(MODULES_ROOT).parts]
        self.assertTrue(domain_files, "no domain/ files found: check the path")
        for path in domain_files:
            for lineno, name in absolute_imports(path):
                if name.split(".")[0] in SIDE_EFFECT_IMPORTS:
                    violations.append(f"{path.relative_to(MODULES_ROOT)}:{lineno} imports {name}")
        self.assertEqual(violations, [], "domain/ must stay pure; inject I/O through a Protocol")


if __name__ == "__main__":
    unittest.main()
