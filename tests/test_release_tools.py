# SPDX-License-Identifier: MIT
"""Check publication boundaries and repository-link configuration offline."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlparse
import re

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "tools" / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ReleaseTests(unittest.TestCase):
    def test_integration_languages_are_complete_and_reproducible(self):
        source = load("make_translations")
        for language, data in source.translations():
            installed = json.loads((ROOT / f"custom_components/devialet_expert_core_infinity/translations/{language}.json").read_text(encoding="utf-8"))
            self.assertEqual(installed, data)
            options = installed["options"]["step"]["init"]
            self.assertIn("capture_diagnostics", options["data_description"])
            self.assertIn("confirmation_timeout", installed["exceptions"])
            self.assertTrue(installed["config"]["create_entry"]["default"])

    def test_public_allowlist_excludes_local_history_and_tools(self):
        build = load("build_zip")
        names = [p.relative_to(ROOT).as_posix() for p in build.public_files()]
        self.assertIn("custom_components/devialet_expert_core_infinity/LICENSE", names)
        self.assertIn(".github/workflows/validate.yml", names)
        for name in names:
            self.assertFalse(any(part in name.split("/") for part in (
                ".private-archive", ".build", ".venv", "node_modules", "vendor", "__pycache__")), name)
            self.assertNotIn(Path(name).suffix, (".exe", ".msi", ".dll", ".whl"))

    def test_repository_configuration_updates_button_and_maintainer(self):
        configure = load("configure_repository")
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            component = root / "custom_components/devialet_expert_core_infinity"
            component.mkdir(parents=True)
            source = ROOT / "custom_components/devialet_expert_core_infinity/manifest.json"
            (component / "manifest.json").write_bytes(source.read_bytes())
            (root / "README.md").write_bytes((ROOT / "README.md").read_bytes())
            with patch.object(configure, "ROOT", root):
                configure.configure("example-owner", "expert-repo")
                manifest = json.loads((component / "manifest.json").read_text(encoding="utf-8"))
                text = (root / "README.md").read_text(encoding="utf-8")
                self.assertEqual(manifest["codeowners"], ["@example-owner"])
                self.assertEqual(manifest["issue_tracker"], "https://github.com/example-owner/expert-repo/issues")
                link = re.search(r"https://my\.home-assistant\.io/redirect/marketplace_repository/\?[^)\s]+", text).group()
                self.assertEqual(parse_qs(urlparse(link).query), {
                    "owner": ["example-owner"], "repository": ["expert-repo"], "category": ["integration"]})
                # Reconfiguration must replace the prior link rather than leave stale metadata.
                configure.configure("second-owner", "second-repo")
                self.assertNotIn("example-owner", (root / "README.md").read_text(encoding="utf-8"))
                with self.assertRaises(ValueError):
                    configure.configure("OWNER", "expert-repo")

    def test_fixture_headers_have_no_original_device_metadata(self):
        samples = json.loads((ROOT / "tests/recorded_da598_sanitized.json").read_text(encoding="utf-8"))
        for sample in samples:
            packet = bytes.fromhex(sample["packet_hex"])
            self.assertEqual(packet[2:19], bytes(17))
            self.assertEqual(packet[19:50].split(b"\0")[0], b"Test Expert")
            for slot in range(30):
                start = 53 + slot * 17
                name = packet[start:start + 16].split(b"\0")[0].decode()
                self.assertIn(name, ("TV", "Phono", "Roon Ready", f"Source {slot}"))
