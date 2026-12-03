#!/usr/bin/env bash
# plugin/ is generated from core/ by scripts/build_plugin.py; fail if someone edited core/ without rebuilding.
set -euo pipefail
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
PY=python3; command -v python3 >/dev/null 2>&1 && python3 -c "" 2>/dev/null || PY=python
"$PY" "$REPO_ROOT/scripts/build_plugin.py" --check
"$PY" -m json.tool "$REPO_ROOT/plugin/.claude-plugin/plugin.json" >/dev/null
"$PY" -m json.tool "$REPO_ROOT/.claude-plugin/marketplace.json" >/dev/null
