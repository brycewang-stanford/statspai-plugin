#!/usr/bin/env python3
"""Sync this plugin with a StatsPAI release.

    python3 scripts/sync.py            # latest version on PyPI
    python3 scripts/sync.py 1.57.0     # a specific version

From StatsPAI 1.57.0 the plugin's source lives in the StatsPAI repository
(plugins/statspai, with its version pins already set), and this script
replaces plugins/statspai here with that directory at tag v<version>.

For older tags, which have no plugins/statspai, it copies only the skill
that ships inside the package (src/statspai/agent/_skill) and pins the
version in plugin.json, .mcp.json and the plugin README.

Nothing under plugins/ is edited by hand: change it in StatsPAI.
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


def checkout(version, tmp):
    subprocess.run(
        ["git", "clone", "--quiet", "--depth", "1", "--branch", f"v{version}",
         "--filter=blob:none", "--sparse", REPO, tmp],
        check=True,
    )
    subprocess.run(
        ["git", "-C", tmp, "sparse-checkout", "set",
         "plugins/statspai", "src/statspai/agent/_skill"],
        check=True,
    )
    return Path(tmp)


def copy_plugin(src, version):
    manifest = json.loads((src / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    if manifest.get("version") != version:
        sys.exit(f"plugins/statspai at v{version} pins {manifest.get('version')!r}")
    # After 1.57.0 the MCP server runs from the plugin's uv.lock. A tag whose
    # lock pins another release was cut before the lock step: keep the
    # previous plugin rather than ship a server that runs the old release.
    pyproject = src / "pyproject.toml"
    if pyproject.is_file():
        pin = re.search(r'"statspai==([^"]+)"', pyproject.read_text(encoding="utf-8"))
        lock = (src / "uv.lock").read_text(encoding="utf-8") if (src / "uv.lock").is_file() else ""
        locked = re.search(r'^\[\[package\]\]\nname = "statspai"\nversion = "([^"]+)"', lock, re.M)
        if not (pin and locked and pin.group(1) == locked.group(1) == version):
            sys.exit(f"plugins/statspai at v{version}: the MCP lock does not pin statspai=={version}")
    shutil.rmtree(PLUGIN, ignore_errors=True)
    shutil.copytree(src, PLUGIN, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))


def copy_skill(src, version):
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


def main():
    version = sys.argv[1] if len(sys.argv) > 1 else latest_version()
    if not SEMVER.match(version):
        sys.exit(f"not a release version: {version!r}")

    with tempfile.TemporaryDirectory() as tmp:
        root = checkout(version, tmp)
        plugin = root / "plugins" / "statspai"
        if (plugin / ".claude-plugin" / "plugin.json").is_file():
            copy_plugin(plugin, version)
            how = "plugin directory"
        else:
            copy_skill(root / "src" / "statspai" / "agent" / "_skill", version)
            how = "skill only"
    print(f"synced to StatsPAI {version} ({how})")


if __name__ == "__main__":
    main()
