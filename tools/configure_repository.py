# SPDX-License-Identifier: MIT
"""Set real GitHub metadata locally without creating or publishing a repository."""
import argparse
import json
from pathlib import Path
import re
from urllib.parse import parse_qs, urlencode, urlparse

ROOT = Path(__file__).resolve().parents[1]


def configure(owner, repository):
    if not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?", owner):
        raise ValueError("Invalid GitHub username")
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", repository) or repository in (".", ".."):
        raise ValueError("Invalid repository name")
    if owner.upper() == "OWNER":
        raise ValueError("Supply the actual GitHub username")
    path = ROOT / "custom_components/devialet_expert_core_infinity/manifest.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    old_documentation = manifest["documentation"]
    manifest.update(codeowners=[f"@{owner}"], documentation=f"https://github.com/{owner}/{repository}",
                    issue_tracker=f"https://github.com/{owner}/{repository}/issues")
    manifest = {"domain": manifest.pop("domain"), "name": manifest.pop("name"), **dict(sorted(manifest.items()))}
    path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8").replace(old_documentation, manifest["documentation"])
    def button(match):
        parsed = urlparse(match.group())
        query = {key: values[0] for key, values in parse_qs(parsed.query).items()}
        query.update(owner=owner, repository=repository)
        return parsed._replace(query=urlencode(query)).geturl()
    text = re.sub(r"https://my\.home-assistant\.io/redirect/marketplace_repository/\?[^)\s]+", button, text)
    readme.write_text(text, encoding="utf-8")
    print(f"Configured {owner}/{repository}; no remote changes made. Rebuild archives next.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--owner", required=True)
    parser.add_argument("--repository", default="ha-devialet-expert-core-infinity")
    args = parser.parse_args()
    configure(args.owner, args.repository)
