#!/usr/bin/env python3
"""Render core/ into plugin/ — the Claude Code plugin that `/plugin install brain-os@brain-os` installs.

install.sh resolves {{TOKENS}} to real paths at install time. A plugin has no install step, so this
build maps the same tokens to locations that exist at runtime instead:

  {{CLAUDE_PATH}}/skills/brain   -> ${CLAUDE_PLUGIN_ROOT}/brain       (subcommands + engine ship in the plugin)
  {{CLAUDE_PATH}}/brain-templates -> ${CLAUDE_PLUGIN_ROOT}/templates
  {{CLAUDE_PATH}}                -> ~/.claude                         (session transcripts, graph cache)
  {{REPO_PATH}}/core/brain.md    -> ${CLAUDE_PLUGIN_ROOT}/commands/brain.md
  {{REPO_PATH}}/core/subcommands -> ${CLAUDE_PLUGIN_ROOT}/brain/subcommands
  {{REPO_PATH}}                  -> ${CLAUDE_PLUGIN_ROOT}
  {{VAULT_PATH}}                 -> <vault>  (brain.md tells Claude how to resolve it)

brain.py is copied unchanged: its tokens stay unresolved, so it reads the vault from BRAIN_VAULT or
<claude home>/brain-os.json (written by `brain.py configure --vault PATH`).

Usage: python scripts/build_plugin.py          (rebuild plugin/)
       python scripts/build_plugin.py --check  (exit 1 if plugin/ is stale; used by CI)
"""
import json
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "plugin"
VERSION = "1.0.0"

MAPPINGS = [
    ("{{CLAUDE_PATH}}/skills/brain", "${CLAUDE_PLUGIN_ROOT}/brain"),
    ("{{CLAUDE_PATH}}/brain-templates", "${CLAUDE_PLUGIN_ROOT}/templates"),
    ("{{CLAUDE_PATH}}", "~/.claude"),
    ("{{REPO_PATH}}/core/brain.md", "${CLAUDE_PLUGIN_ROOT}/commands/brain.md"),
    ("{{REPO_PATH}}/core/subcommands", "${CLAUDE_PLUGIN_ROOT}/brain/subcommands"),
    ("{{REPO_PATH}}", "${CLAUDE_PLUGIN_ROOT}"),
    ("{{VAULT_PATH}}", "<vault>"),
]

VAULT_NOTE = """
> **Plugin install.** `<vault>` below means your vault root. Take it from the `[Brain] Vault:` line injected
> at session start, or run `python "${CLAUDE_PLUGIN_ROOT}/brain/scripts/brain.py" where`. If no vault is
> configured, run `/brain init` (it asks for a path and saves it with `brain.py configure --vault <path>`).
"""

PY = 'python3 "${CLAUDE_PLUGIN_ROOT}/brain/scripts/brain.py" %s || python "${CLAUDE_PLUGIN_ROOT}/brain/scripts/brain.py" %s'

PLUGIN_JSON = {
    "name": "brain-os",
    "version": VERSION,
    "description": "Persistent, file-based memory for Claude Code: every session journaled automatically into a "
                   "Markdown (Obsidian) vault, project status injected at session start, /brain commands to curate.",
    "author": {"name": "Ankur Tripathi", "url": "https://github.com/tripsankur"},
    "homepage": "https://github.com/tripsankur/brain-os",
    "repository": "https://github.com/tripsankur/brain-os",
    "license": "MIT",
    "keywords": ["memory", "obsidian", "journal", "context", "sessions"],
    "hooks": {
        "SessionStart": [{"hooks": [{"type": "command", "command": PY % ("session-start", "session-start"), "timeout": 15}]}],
        "SessionEnd": [{"hooks": [{"type": "command", "command": PY % ("session-end", "session-end"), "timeout": 30}]}],
    },
}


def render(text):
    for token, value in MAPPINGS:
        text = text.replace(token, value)
    return text


def build(dest):
    if dest.exists():
        shutil.rmtree(dest)
    (dest / ".claude-plugin").mkdir(parents=True)
    (dest / ".claude-plugin" / "plugin.json").write_text(json.dumps(PLUGIN_JSON, indent=2) + "\n", encoding="utf-8")

    brain_md = render((ROOT / "core" / "brain.md").read_text(encoding="utf-8"))
    brain_md = "\n".join(l for l in brain_md.splitlines() if not l.startswith("<!-- CANONICAL SOURCE")) + "\n"
    head, _, rest = brain_md.partition("\n\n")
    (dest / "commands").mkdir()
    (dest / "commands" / "brain.md").write_text(head + "\n" + VAULT_NOTE + "\n" + rest, encoding="utf-8", newline="\n")

    for src in sorted((ROOT / "core" / "subcommands").glob("*.md")):
        out = dest / "brain" / "subcommands" / src.name
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(render(src.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")

    scripts = dest / "brain" / "scripts"
    scripts.mkdir(parents=True)
    for src in sorted((ROOT / "core" / "scripts").glob("*.py")):
        shutil.copyfile(src, scripts / src.name)  # unresolved tokens -> runtime config lookup

    shutil.copytree(ROOT / "templates", dest / "templates")
    (dest / "README.md").write_text(
        "# brain-os plugin (generated)\n\nInstall:\n\n```\n/plugin install brain-os --marketplace tripsankur/brain-os\n```\n\n"
        "Built from `core/` by `scripts/build_plugin.py`. Do not edit by hand; see the [main README](../README.md).\n",
        encoding="utf-8", newline="\n")


def same_tree(a, b):
    """Content comparison that ignores CRLF/LF differences (Windows checkouts)."""
    files = lambda root: {p.relative_to(root).as_posix(): p for p in root.rglob("*") if p.is_file()}
    fa, fb = files(Path(a)), files(Path(b))
    if fa.keys() != fb.keys():
        return False
    norm = lambda p: p.read_bytes().replace(b"\r\n", b"\n")
    return all(norm(fa[k]) == norm(fb[k]) for k in fa)


if __name__ == "__main__":
    if "--check" in sys.argv:
        with tempfile.TemporaryDirectory() as tmp:
            build(Path(tmp) / "plugin")
            if not OUT.exists() or not same_tree(Path(tmp) / "plugin", OUT):
                print("plugin/ is stale: run python scripts/build_plugin.py")
                sys.exit(1)
        print("plugin/ is up to date")
    else:
        build(OUT)
        print(f"built {OUT.relative_to(ROOT)}")
