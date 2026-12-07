"""Module boundary rules (docs/ARCHITECTURE.md). Fails if it scans nothing."""

import ast
import unittest
from pathlib import Path

PKG_ROOT = Path(__file__).resolve().parent.parent / "src" / "orders_app"
MODULES = {"pricing", "orders"}
IMPURE = {"os", "time", "random", "json", "pathlib", "socket", "requests", "subprocess"}


def imports(path: Path) -> list[str]:
    names = []
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.ImportFrom) and node.module:
            names.append(node.module)
        elif isinstance(node, ast.Import):
            names += [a.name for a in node.names]
    return names


class ArchitectureTest(unittest.TestCase):
    def test_cross_module_imports_use_the_package_api(self) -> None:
        files = [f for f in PKG_ROOT.rglob("*.py") if f.parent.name in MODULES]
        self.assertGreater(len(files), 0, f"nothing scanned under {PKG_ROOT}")
        violations = []
        for f in files:
            for name in imports(f):
                parts = name.split(".")
                if parts[0] == "orders_app" and len(parts) > 2 and parts[1] != f.parent.name:
                    violations.append(f"{f.relative_to(PKG_ROOT)} imports {name}")
        self.assertEqual(violations, [])

    def test_api_uses_only_public_module_apis(self) -> None:
        bad = [n for n in imports(PKG_ROOT / "api.py") if n.startswith("orders_app.") and n.count(".") > 1]
        self.assertEqual(bad, [])

    def test_pricing_is_pure(self) -> None:
        files = list((PKG_ROOT / "pricing").glob("*.py"))
        self.assertGreater(len(files), 0)
        bad = [f"{f.name}: {n}" for f in files for n in imports(f) if n.split(".")[0] in IMPURE]
        self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main()
