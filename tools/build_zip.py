# SPDX-License-Identifier: MIT
"""Build allowlisted installation and repository archives; no device access."""
import hashlib
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = "devialet_expert_core_infinity"
COMPONENT = ROOT / "custom_components" / DOMAIN
PUBLIC_FILES = (
    "README.md", "LICENSE", "NOTICE.md", "DISCLAIMER.md", "CHANGELOG.md", "CONTRIBUTING.md",
    "hacs.json", "package.json", "package-lock.json", "requirements-dev.txt",
    ".gitignore", ".gitattributes", ".github", "custom_components", "docs", "tests", "tools",
)


def public_files():
    for name in PUBLIC_FILES:
        path = ROOT / name
        if not path.exists():
            raise ValueError(f"Missing public file: {name}")
        for file in sorted(path.rglob("*")) if path.is_dir() else [path]:
            if file.is_file() and "__pycache__" not in file.parts and file.suffix != ".pyc":
                yield file


def write_archive(destination, files):
    with ZipFile(destination, "w", compression=ZIP_DEFLATED) as archive:
        for file in sorted(set(files)):
            archive.write(file, file.relative_to(ROOT).as_posix())
    with ZipFile(destination) as archive:
        assert archive.testzip() is None
        assert f"custom_components/{DOMAIN}/LICENSE" in archive.namelist()
        assert f"custom_components/{DOMAIN}/brand/icon@2x.png" in archive.namelist()
        assert not any(part in name.split("/") for name in archive.namelist()
                       for part in (".private-archive", ".build", ".venv", "node_modules", "vendor", "__pycache__"))
    digest = hashlib.sha256(destination.read_bytes()).hexdigest()
    destination.with_suffix(".zip.sha256").write_text(f"{digest}  {destination.name}\n", encoding="ascii")
    print(f"Verified: {destination.name} ({destination.stat().st_size} bytes), SHA256 {digest}")


def main():
    from validate_release import validate
    validate()
    version = json.loads((COMPONENT / "manifest.json").read_text(encoding="utf-8"))["version"]
    destination = ROOT / "dist"
    destination.mkdir(exist_ok=True)
    files = list(public_files())
    installation = [p for p in files if COMPONENT in p.parents]
    installation += [ROOT / name for name in ("LICENSE", "NOTICE.md", "DISCLAIMER.md", "README.md")]
    installation += [p for p in files if ROOT / "docs" in p.parents]
    write_archive(destination / f"Devialet-Expert-Core-Infinity-HA-{version}.zip", installation)
    write_archive(destination / f"Devialet-Expert-Core-Infinity-Repository-{version}.zip", files)


if __name__ == "__main__":
    main()
