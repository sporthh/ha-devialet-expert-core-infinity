# SPDX-License-Identifier: MIT
"""Read-only symbol compatibility check against the official HA wheel.

This verifies imports/API names, not runtime behavior or HAOS installation.
"""
import ast
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "custom_components/devialet_expert_core_infinity"


def definitions(tree):
    result = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            result.add(node.name)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            result.update(alias.asname or alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            result.add(node.id)
    return result


def main():
    wheel = next((ROOT / ".build/ha-reference").glob("homeassistant-2026.12.0-*.whl"))
    checked = 0
    with ZipFile(wheel) as archive:
        names = set(archive.namelist())
        for file in sorted(SOURCE.glob("*.py")):
            tree = ast.parse(file.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if not isinstance(node, ast.ImportFrom) or not (node.module or "").startswith("homeassistant"):
                    continue
                module = node.module.replace(".", "/")
                path = next((p for p in (module + ".py", module + "/__init__.py") if p in names), None)
                assert path, node.module
                symbols = definitions(ast.parse(archive.read(path).decode("utf-8")))
                for alias in node.names:
                    child = module + "/" + alias.name
                    assert alias.name in symbols or child + ".py" in names or child + "/__init__.py" in names, (file.name, node.module, alias.name)
                    checked += 1
    print(f"HA 2026.12.0: {checked} imported symbols/modules found in official source wheel")


if __name__ == "__main__":
    main()
