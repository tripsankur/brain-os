# /brain — Obsidian Memory System

> **Plugin install.** `<vault>` below means your vault root. Take it from the `[Brain] Vault:` line injected
> at session start, or run `python "${CLAUDE_PLUGIN_ROOT}/brain/scripts/brain.py" where`. If no vault is
> configured, run `/brain init` (it asks for a path and saves it with `brain.py configure --vault <path>`).

Vault: `<vault>`

Read the subcommand file for the subcommand passed as `$ARGUMENTS` and execute it. If no argument given, run `status`.

**Dispatch table** — read the file at the path shown, then execute its instructions:

| Subcommand | File |
|------------|------|
| `init` | `${CLAUDE_PLUGIN_ROOT}/brain/subcommands/init.md` |
| `start` | `${CLAUDE_PLUGIN_ROOT}/brain/subcommands/start.md` |
| `end` | `${CLAUDE_PLUGIN_ROOT}/brain/subcommands/end.md` |
| `capture` | `${CLAUDE_PLUGIN_ROOT}/brain/subcommands/capture.md` |
| `ingest` | `${CLAUDE_PLUGIN_ROOT}/brain/subcommands/ingest.md` |
| `history` | `${CLAUDE_PLUGIN_ROOT}/brain/subcommands/history.md` |
| `status` | `${CLAUDE_PLUGIN_ROOT}/brain/subcommands/status.md` |
| `new-project` | `${CLAUDE_PLUGIN_ROOT}/brain/subcommands/new-project.md` |
| `recall` | `${CLAUDE_PLUGIN_ROOT}/brain/subcommands/recall.md` |
| `agent-register` | `${CLAUDE_PLUGIN_ROOT}/brain/subcommands/agent-register.md` |
| `route` | `${CLAUDE_PLUGIN_ROOT}/brain/subcommands/route.md` |
| `promote` | `${CLAUDE_PLUGIN_ROOT}/brain/subcommands/promote.md` |
| `sync` | `${CLAUDE_PLUGIN_ROOT}/brain/subcommands/sync.md` |
| `diagram` | `${CLAUDE_PLUGIN_ROOT}/brain/subcommands/diagram.md` |
| `map` | `${CLAUDE_PLUGIN_ROOT}/brain/subcommands/map.md` (graphify-backed code graph) |
| `agenda` | `${CLAUDE_PLUGIN_ROOT}/brain/subcommands/agenda.md` |
| `rename` | `${CLAUDE_PLUGIN_ROOT}/brain/subcommands/rename.md` |
| `pointer` | `${CLAUDE_PLUGIN_ROOT}/brain/subcommands/pointer.md` (writes the gitignored CLAUDE.local.md pointer) |

If the subcommand is not in the table, report: "Unknown subcommand '{arg}'. Available: init, start, end, capture, ingest, history, status, new-project, recall, agent-register, route, promote, sync, diagram, map, agenda, rename, pointer"
