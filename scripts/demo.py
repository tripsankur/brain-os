#!/usr/bin/env python3
"""Reproducible demo: a throwaway vault, one fake Claude Code session, and the real engine output.

    python scripts/demo.py

Nothing outside a temp directory is touched. The README's "What it looks like" section is this output.
"""
import json
import re
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENGINE = os.path.join(ROOT, "core", "scripts", "brain.py")


def run(args, env, stdin=None):
    r = subprocess.run([sys.executable, ENGINE, *args], input=stdin, capture_output=True, text=True, env=env, encoding="utf-8")
    return (r.stdout + r.stderr).strip()


def main():
    tmp = tempfile.mkdtemp(prefix="brain-demo-")
    vault, home = os.path.join(tmp, "vault"), os.path.join(tmp, "claude")
    repo = os.path.join(tmp, "code", "acme-api")
    shutil.copytree(os.path.join(ROOT, "templates", "vault"), vault)
    os.makedirs(os.path.join(vault, "Projects", "acme-api"))
    os.makedirs(os.path.join(home, "projects", "acme"))
    os.makedirs(repo)
    with open(os.path.join(vault, "Claude", "registry.md"), "w", encoding="utf-8") as f:
        f.write("| project | repo | state | cluster | watch | tasks |\n|---|---|---|---|---|---|\n"
                f"| acme-api | `{repo}` | active | work | - | - |\n")
    with open(os.path.join(vault, "Projects", "acme-api", "acme-api-status.md"), "w", encoding="utf-8") as f:
        f.write("# acme-api\n## Current\n**Phase:** P2 — rate limiting\n"
                "- Token-bucket limiter merged; Redis backend next.\n- Open question: per-key or per-IP limits?\n\n## History\n")
    with open(os.path.join(vault, "Projects", "acme-api", "acme-api-session-log.md"), "w", encoding="utf-8") as f:
        f.write("## [2026-09-20] | limiter design\n")

    transcript = os.path.join(home, "projects", "acme", "demo-session.jsonl")
    L = lambda **kw: json.dumps(kw) + "\n"
    with open(transcript, "w", encoding="utf-8") as f:
        f.write(L(type="ai-title", aiTitle="Add Redis backend to rate limiter"))
        f.write(L(type="user", cwd=repo, entrypoint="cli", timestamp="2026-09-26T09:00:00Z",
                  message={"content": "add a redis backend to the limiter, REDIS_PASSWORD=hunter2-very-secret"}))
        f.write(L(type="assistant", timestamp="2026-09-26T09:05:00Z", message={"content": [
            {"type": "tool_use", "name": "Edit", "input": {"file_path": f"{repo}/limiter/redis_backend.py"}},
            {"type": "tool_use", "name": "Bash", "input": {"command": 'git commit -m "limiter: redis backend"'}}]}))

    env = {**os.environ, "BRAIN_VAULT": vault, "BRAIN_CLAUDE_HOME": home}
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    show = lambda p: re.sub(r"[^`\s|]*brain-demo-[a-z0-9_]+", "<tmp>", p.replace("\\", "/"))
    print("$ (session ends)   brain.py session-end")
    run(["session-end"], env, json.dumps({"transcript_path": transcript, "reason": "exit"}))
    journal = os.path.join(vault, "Claude", "journal", "2026-09-26.md")
    print("\n--- Claude/journal/2026-09-26.md ---")
    print(show(open(journal, encoding="utf-8").read().strip()))
    print("\n$ (next session starts in the repo)   brain.py session-start")
    print(show(run(["session-start"], env, json.dumps({"cwd": repo}))))
    shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
