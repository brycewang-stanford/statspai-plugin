#!/usr/bin/env python3
"""Sync this plugin with a StatsPAI release.

    python3 scripts/sync.py            # latest version on PyPI
    python3 scripts/sync.py 1.47.0     # a specific version

Copies the skill that ships inside the StatsPAI package
(src/statspai/agent/_skill at tag v<version>) into
plugins/statspai/skills/statspai-analysis, and pins that version in
plugin.json, .mcp.json and the plugin README. The skill here is a copy,
never edited by hand: change it in the StatsPAI repository.
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "plugins" / "statspai"
REPO = "https://github.com/brycewang-stanford/StatsPAI.git"
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")


def latest_version():
    with urllib.request.urlopen("https://pypi.org/pypi/statspai/json", timeout=30) as r:
        return json.load(r)["info"]["version"]


def main():
    version = sys.argv[1] if len(sys.argv) > 1 else latest_version()
    if not SEMVER.match(version):
        sys.exit(f"not a release version: {version!r}")

    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(
            ["git", "clone", "--quiet", "--depth", "1", "--branch", f"v{version}",
             "--filter=blob:none", "--sparse", REPO, tmp],
            check=True,
        )
        subprocess.run(
            ["git", "-C", tmp, "sparse-checkout", "set", "src/statspai/agent/_skill"],
            check=True,
        )
        src = Path(tmp) / "src" / "statspai" / "agent" / "_skill"
        if not (src / "SKILL.md").is_file():
            sys.exit(f"no SKILL.md under {src}")
        dst = PLUGIN / "skills" / "statspai-analysis"
        shutil.rmtree(dst, ignore_errors=True)
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))

    manifest = PLUGIN / ".claude-plugin" / "plugin.json"
    data = json.loads(manifest.read_text(encoding="utf-8"))
    data["version"] = version
    manifest.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    mcp = PLUGIN / ".mcp.json"
    data = json.loads(mcp.read_text(encoding="utf-8"))
    data["mcpServers"]["statspai"]["args"] = [f"statspai=={version}", "mcp"]
    mcp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    readme = PLUGIN / "README.md"
    text = readme.read_text(encoding="utf-8")
    text = re.sub(r"statspai==\d+\.\d+\.\d+", f"statspai=={version}", text)
    readme.write_text(text, encoding="utf-8")
    print(f"synced to StatsPAI {version}")


if __name__ == "__main__":
    main()
