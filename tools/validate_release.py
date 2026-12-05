# SPDX-License-Identifier: MIT
"""Local packaging checks; --public additionally rejects unfinished metadata.

This does not replace hassfest or the remote HACS catalog checks.
"""
import argparse
import ast
import json
from pathlib import Path
import re
import struct

ROOT = Path(__file__).resolve().parents[1]
COMPONENT = ROOT / "custom_components/devialet_expert_core_infinity"


def validate(*, public=False):
    manifest = json.loads((COMPONENT / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["domain"] == COMPONENT.name
    assert manifest["name"] == "Devialet Expert Core Infinity"
    assert manifest["requirements"] == []
    assert manifest["config_flow"] is True
    assert manifest["iot_class"] == "local_push"
    assert manifest["codeowners"] and manifest["issue_tracker"].endswith("/issues")
    version = re.search(r'^VERSION = "([^"]+)"', (COMPONENT / "const.py").read_text(encoding="utf-8"), re.M)[1]
    assert version == manifest["version"] == json.loads((ROOT / "package.json").read_text(encoding="utf-8"))["version"]
    license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
    assert license_text == (COMPONENT / "LICENSE").read_text(encoding="utf-8")
    assert "MIT License" in license_text
    for notice in ("NOTICE.md", "DISCLAIMER.md"):
        assert (ROOT / notice).read_bytes() == (COMPONENT / notice).read_bytes()
    for path in COMPONENT.rglob("*.py"):
        ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        assert path.read_text(encoding="utf-8").startswith("# SPDX-License-Identifier: MIT")
    for path in COMPONENT.rglob("*.json"):
        json.loads(path.read_text(encoding="utf-8"))
    english = json.loads((COMPONENT / "translations/en.json").read_text(encoding="utf-8"))
    german = json.loads((COMPONENT / "translations/de.json").read_text(encoding="utf-8"))
    def keys(value, prefix=""):
        return {prefix + k for k in value} | set().union(*(keys(v, prefix + k + ".") for k, v in value.items() if isinstance(v, dict)))
    french = json.loads((COMPONENT / "translations/fr.json").read_text(encoding="utf-8"))
    assert keys(english) == keys(german) == keys(french)
    script = (COMPONENT / "frontend/devialet-control-card.js").read_text(encoding="utf-8")
    card_text = json.loads(script.split("  const TEXT = ", 1)[1].split(";\n  const language", 1)[0])
    assert set(card_text) == {"en", "de", "fr"}
    for language, messages in card_text.items():
        assert messages.keys() == card_text["en"].keys()
        for key, message in messages.items():
            assert isinstance(message, str) and message.strip(), (language, key)
            assert set(re.findall(r"\{\w+\}", message)) == set(re.findall(r"\{\w+\}", card_text["en"][key]))
    assert json.loads((ROOT / "hacs.json").read_text(encoding="utf-8"))["homeassistant"] == "2026.11.0"
    for name, size in (("icon.png", 256), ("icon@2x.png", 512)):
        data = (COMPONENT / "brand" / name).read_bytes()
        assert data[:8] == b"\x89PNG\r\n\x1a\n"
        assert struct.unpack(">II", data[16:24]) == (size, size)
    if public:
        assert all("OWNER" not in str(value) for value in manifest.values()), (
            "GitHub metadata is not configured. Run tools/configure_repository.py --owner YOUR_USERNAME."
        )
    print(f"Local package checks passed for {version}" + ("; public metadata configured" if public else "; GitHub metadata may still be a template"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--public", action="store_true")
    validate(public=parser.parse_args().public)
