#!/usr/bin/env python3
"""Generate the Claude Code plugin marketplace for OpenMontage.

The skills and slash commands already live in .claude/skills and
.claude/commands. This script packages copies of them as one plugin so the
plugin cache only receives the skills and commands, not the whole 160 MB repo.

Generated (do not edit by hand):

  .claude-plugin/marketplace.json                  root catalog
  plugins/openmontage/.claude-plugin/plugin.json   plugin manifest
  plugins/openmontage/skills/<name>/...            copy of .claude/skills/<name>/
  plugins/openmontage/commands/<name>.md           copy of .claude/commands/<name>.md

The /openmontage-setup command clones the full repository to ~/OpenMontage and
installs its dependencies, because the pipeline tools need the whole repo.

Usage:
  python3 scripts/build-claude-marketplace.py                          # write, default repo
  python3 scripts/build-claude-marketplace.py --repo owner/name       # write for a fork
  python3 scripts/build-claude-marketplace.py [--repo owner/name] --check   # exit 1 if stale
"""

import argparse
import json
import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC_SKILLS = ROOT / ".claude" / "skills"
SRC_COMMANDS = ROOT / ".claude" / "commands"
PLUGIN_NAME = "openmontage"
PLUGIN_DIR = ROOT / "plugins" / PLUGIN_NAME
DEFAULT_REPO = "calesthio/OpenMontage"
LICENSE = "AGPL-3.0"
SKIP_NAMES = {"__pycache__", ".DS_Store"}


def iter_files(base):
    for p in sorted(base.rglob("*")):
        if p.is_file() and not (set(p.relative_to(base).parts) & SKIP_NAMES):
            yield p


def build(repo):
    """Return {relative_path: bytes | dict} for every generated file.

    Dict values are JSON objects, serialized by as_bytes().
    """
    owner_name = repo.split("/", 1)[0]
    repo_url = f"https://github.com/{repo}"
    owner = {"name": owner_name, "url": f"https://github.com/{owner_name}"}
    outputs = {}

    skill_dirs = sorted(p for p in SRC_SKILLS.iterdir() if (p / "SKILL.md").is_file())
    if not skill_dirs:
        raise SystemExit("error: no skills with SKILL.md found under .claude/skills")
    for skill in skill_dirs:
        for f in iter_files(skill):
            rel = (PLUGIN_DIR / "skills" / skill.name / f.relative_to(skill)).relative_to(ROOT)
            outputs[rel.as_posix()] = f.read_bytes()

    commands = sorted(SRC_COMMANDS.glob("*.md"))
    for c in commands:
        rel = (PLUGIN_DIR / "commands" / c.name).relative_to(ROOT)
        outputs[rel.as_posix()] = c.read_bytes().replace(b"{{REPO_URL}}", f"{repo_url}.git".encode())

    manifest_rel = (PLUGIN_DIR / ".claude-plugin" / "plugin.json").relative_to(ROOT)
    outputs[manifest_rel.as_posix()] = {
        "name": PLUGIN_NAME,
        "description": (f"OpenMontage skills ({len(skill_dirs)}) and slash commands "
                        f"({len(commands)}). Run /openmontage-setup once to install the full pipeline."),
        "author": owner,
        "homepage": repo_url,
        "repository": repo_url,
        "license": LICENSE,
        "keywords": ["video", "remotion", "ffmpeg", "agents", "skills"],
    }

    outputs[".claude-plugin/marketplace.json"] = {
        "name": PLUGIN_NAME,
        "owner": owner,
        "metadata": {
            "description": "OpenMontage: agentic video production skills and commands for Claude Code.",
            "homepage": repo_url,
        },
        "plugins": [{
            "name": PLUGIN_NAME,
            "source": f"./plugins/{PLUGIN_NAME}",
            "description": "Video production skills and slash commands. Run /openmontage-setup once to install the full pipeline to ~/OpenMontage.",
            "category": "video",
            "author": owner,
            "homepage": repo_url,
        }],
    }
    return outputs


def as_bytes(value):
    if isinstance(value, bytes):
        return value
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def managed_roots():
    """Directories this script owns outright; files in them not produced by build() are removed."""
    return [PLUGIN_DIR / "skills", PLUGIN_DIR / "commands"]


def main(argv):
    parser = argparse.ArgumentParser(description="Generate the OpenMontage Claude Code marketplace.")
    parser.add_argument("--repo", default=DEFAULT_REPO,
                        help="GitHub owner/name users add as a marketplace (default: %(default)s)")
    parser.add_argument("--check", action="store_true", help="fail if generated files are stale")
    args = parser.parse_args(argv)
    if args.repo.count("/") != 1:
        parser.error("--repo must be owner/name")

    outputs = build(args.repo)

    if args.check:
        stale = []
        for rel, value in outputs.items():
            target = ROOT / rel
            if not target.exists() or target.read_bytes() != as_bytes(value):
                stale.append(rel)
        expected = set(outputs)
        for root in managed_roots():
            if root.exists():
                for f in root.rglob("*"):
                    if f.is_file() and f.relative_to(ROOT).as_posix() not in expected:
                        stale.append(f.relative_to(ROOT).as_posix() + " (unexpected)")
        if stale:
            print("stale marketplace files (run scripts/build-claude-marketplace.py):")
            for rel in stale:
                print(f"  {rel}")
            return 1
        print("marketplace files are up to date")
        return 0

    for root in managed_roots():
        if root.exists():
            shutil.rmtree(root)
    for rel, value in outputs.items():
        target = ROOT / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(as_bytes(value))
    print(f"wrote {len(outputs)} marketplace files for {args.repo}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
