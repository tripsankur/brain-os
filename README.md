# Brain OS

**An LLM wiki and second brain for Claude Code.** Your work, decisions and notes become a linked Markdown
wiki that Claude writes, links and keeps tidy, and reads back at the start of every session. You browse it
in Obsidian; Claude remembers through it.

```
/plugin marketplace add tripsankur/brain-os
/plugin install brain-os@brain-os
```

---

## The problem

Claude Code forgets everything when a session ends. Each new session you re-explain the project, re-state
the decisions you already made, and re-discover what was half-done. A second brain would fix that, but
personal wikis die the same way: keeping them written, linked and current is a chore, so you stop, and
they rot.

## The idea: the LLM keeps the wiki

Brain OS flips the chore around. You keep working; Claude does the bookkeeping. It files what happened,
writes the pages, links them, and checks the wiki for gaps. The wiki is plain Markdown in a folder you own,
so it outlives any tool, and Obsidian shows it as a graph.

```mermaid
flowchart LR
    subgraph IN[What goes in]
        A[every Claude Code session<br/><i>captured automatically</i>]
        B[files you drop in _raw/inbox]
        C["past transcripts<br/><i>/brain history</i>"]
    end
    subgraph WIKI[The wiki: Markdown + wikilinks]
        D[journal + activity<br/><i>generated</i>]
        E[status · decisions · session log<br/><i>curated by /brain end</i>]
        F[insight notes<br/><i>/brain capture</i>]
    end
    subgraph OUT[What comes back]
        G[briefing at session start]
        H["/brain recall topic<br/><i>walks the links</i>"]
        I["/brain map<br/><i>knowledge graph</i>"]
    end
    A --> D
    B -->|"/brain ingest"| F
    C --> E
    D -->|"/brain end"| E
    WIKI --> G & H & I
    L["brain sync + health.md<br/><i>index, repair links, flag gaps</i>"] -.-> WIKI
```

## What Brain OS does

- **Writes the wiki while you work.** A `SessionEnd` hook journals what you asked, which files changed and
  what was committed, into a daily journal and a per-project activity log. No note-taking discipline needed.
- **Turns raw history into knowledge.** `/brain end` curates the session into a session log, an updated
  status and recorded decisions. `/brain capture` saves an insight from the conversation as a linked note,
  `/brain ingest` files whatever you dropped in the inbox, and `/brain history` mines past transcripts.
- **Reads it back to Claude.** A `SessionStart` hook works out which project the current repo belongs to
  and injects its phase, status, uncurated work and health warnings, so the session starts where you left off.
- **Answers from it.** `/brain recall {topic}` pulls connected context (wiki pages, decisions, captures) by
  walking wikilinks; `/brain map` adds a queryable knowledge graph over notes and code.
- **Keeps it healthy.** `brain.py sync` indexes loose notes, repairs links and regenerates a `health.md`
  that flags missing files, sessions nobody summarised, stale status and failed scheduled jobs.
- **Redacts before it writes.** API keys, tokens, JWTs and `*_PASSWORD=` style values become `[REDACTED]`
  before anything reaches the vault, and tool output is never journaled.

The model behind it:

| Layer | What it is | Owns |
|-------|-----------|------|
| **Journal** | the Markdown wiki | intent, decisions, status, session history, preferences |
| **Map** | [graphify](https://graphify.net/) (optional) | code and notes as one queryable knowledge graph (`/brain map`) |
| **Hands** | per-project agenda | the prioritised backlog that loops and workers execute (`/brain agenda`) |

## How it works

```mermaid
flowchart LR
    subgraph CC[Claude Code session]
        S([session starts]) --> W[you work] --> E([session ends])
    end

    S -- SessionStart hook --> R[brain.py session-start<br/>resolve repo → project]
    R -- injects phase, status,<br/>uncurated count, health --> W

    E -- SessionEnd hook --> J[brain.py session-end<br/>parse transcript, redact]
    J --> EV[(Claude/_system/<br/>events.jsonl)]
    EV --> V1[Claude/journal/YYYY-MM-DD.md]
    EV --> V2[Projects/p/p-activity.md]

    W -- /brain end --> C[curated: p-session-log<br/>p-status · p-decisions]

    SY[brain.py sync<br/>scheduled or on demand] --> EV
    SY --> V3[projects-index.md<br/>health.md]
    SY -. optional .-> G[(git commit + push<br/>of the vault)]
```

Three rules keep it reliable:

1. **Events are the truth, views are generated.** `events.jsonl` is append-only; journals, activity logs, the
   projects index and health are re-rendered from it, so they can't drift.
2. **Generated and curated never mix.** The engine never touches `{p}-status`, `{p}-session-log` or
   `{p}-decisions`; only `/brain end` writes those.
3. **Hooks never block Claude.** Every hook path swallows its own errors and exits 0. Headless runs
   (`claude -p`) are journaled but get no injected context, so it can't leak into bot output.

## What it looks like

Real output from [`scripts/demo.py`](scripts/demo.py), which runs the engine against a throwaway vault and
one fake session (temp paths shortened to `<tmp>`). Note the redacted password.

After the session ends, `Claude/journal/2026-09-26.md` contains:

```markdown
### 19:05 · [[Projects/acme-api/acme-api|acme-api]] · Add Redis backend to rate limiter
- `demo-ses` · cli · `<tmp>/code/acme-api` · 19:00–19:05 · 1 prompt(s)
- asked: add a redis backend to the limiter, [REDACTED]
- edited: `<tmp>/code/acme-api/limiter/redis_backend.py`
- commit: limiter: redis backend
```

The next session opened in that repo starts with:

```text
[Brain] Vault: <tmp>/vault | protocol: Claude/workflow.md | prefs: Claude/preferences.md
Project: acme-api (active) — phase: P2 — rate limiting
Status excerpt (Projects/acme-api/acme-api-status.md):
  **Phase:** P2 — rate limiting
  - Token-bucket limiter merged; Redis backend next.
  - Open question: per-key or per-IP limits?
Uncurated: 1 journaled session part(s) since last session-log entry (2026-09-20) — summarise via /brain end (raw: Projects/acme-api/acme-api-activity.md).
```

## Install

Requires Claude Code and Python 3 on `PATH`. Pick **one** method; using both registers the hooks twice.

### Option A: plugin (recommended)

```
/plugin marketplace add tripsankur/brain-os
/plugin install brain-os@brain-os
```

Then run `/brain init`. It asks where your vault lives, saves the path to `~/.claude/brain-os.json`, and
scaffolds the vault skeleton. The plugin registers the SessionStart and SessionEnd hooks itself. Plugin commands
can also be addressed with the plugin prefix, `/brain-os:brain`.

The plugin ships the core `/brain` commands and engine. Modules such as `social-content` need the manual
install.

### Option B: manual install

```bash
git clone https://github.com/tripsankur/brain-os && cd brain-os
cp config/brain-os.config.example.json brain-os.config.json   # set vault_path and claude_install_path
./install.sh                    # macOS/Linux
powershell -File install.ps1    # Windows
```

The installer copies the commands into your Claude install, resolves path tokens from your config (nothing
machine-specific is committed), and bootstraps the vault if it's empty. Then add the hooks to
`~/.claude/settings.json`:

```json
{
  "hooks": {
    "SessionStart": [{ "hooks": [{ "type": "command", "timeout": 15,
      "command": "python ~/.claude/skills/brain/scripts/brain.py session-start" }] }],
    "SessionEnd":   [{ "hooks": [{ "type": "command", "timeout": 30,
      "command": "python ~/.claude/skills/brain/scripts/brain.py session-end" }] }]
  }
}
```

Without hooks, Brain OS still works: run `/brain start` at the top of a session and `/brain end` at the close.

### Optional: scheduled sync

Run `brain.py sync` on a schedule (Task Scheduler, cron, launchd). It catches sessions that ended without
the hook, refreshes the indexes and health report, and, if the vault is a git repo, commits and pushes it as
a backup. `sync --no-git` skips the git step.

## Daily use

```
/brain new-project      # link this repo to a vault project (also writes a gitignored CLAUDE.local.md pointer)
# ...work: sessions are captured automatically...
/brain end              # curate: session log, status, decisions
```

| Command | Does |
|---------|------|
| `/brain init` | Configure the vault path (plugin installs) and scaffold the vault skeleton |
| `/brain new-project [name]` | Scaffold a project's canonical file set and link the current repo |
| `/brain start` | Load project status and top agenda items; process the inbox |
| `/brain end` | Write the session back: session log, status, decisions, agenda; then sync |
| `/brain status` | Health of the memory system across projects |
| `/brain recall {topic}` | Pull connected context (wiki, decisions, captures) by walking wikilinks |
| `/brain capture` | Save an insight from this conversation as a linked note |
| `/brain agenda [proj] [next\|add\|done…]` | The prioritised backlog that loops consume |
| `/brain map [proj]` | Build or query a graphify knowledge graph over code + notes (needs graphify) |
| `/brain sync [--fix]` | Index loose notes, repair links, check every project has its canonical files |
| `/brain history` | Mine past Claude Code transcripts into the vault |
| `/brain rename {old} {new}` | Rename a project everywhere it's referenced |
| `/brain pointer [proj]` | Refresh the repo's gitignored `CLAUDE.local.md` pointer to its vault project |
| `/brain diagram`, `ingest`, `promote`, `route`, `agent-register` | Diagrams, inbox routing and agent memory; see `core/subcommands/` |

Engine CLI (what the hooks call): `brain.py session-start | session-end | sync | sweep | health | log | resolve | where | configure`.

## The vault

```mermaid
flowchart TB
    V[(vault/)] --> CL[Claude/]
    V --> PR[Projects/]
    V --> RW[_raw/inbox/]
    CL --> CL1[workflow.md · preferences.md · registry.md]
    CL --> CL2[journal/YYYY-MM-DD.md<br/><i>generated</i>]
    CL --> CL3[projects-index.md · health.md<br/><i>generated blocks</i>]
    CL --> CL4[_system/events.jsonl<br/><i>append-only truth</i>]
    PR --> P[p/]
    P --> P1[p.md · p-agenda.md · p-code-map.md]
    P --> P2[p-status.md · p-session-log.md · p-decisions.md<br/><i>curated by /brain end</i>]
    P --> P3[p-activity.md<br/><i>generated</i>]
```

`Claude/registry.md` maps repos to projects (`| project | repo | state | cluster | watch | tasks |`), so one
vault holds every project you work on, including repos whose folder name differs from the project name.
Open the vault in [Obsidian](https://obsidian.md) for the graph view, or use any editor: it's just Markdown.

## Configuration

| Setting | Where | Notes |
|---------|-------|-------|
| Vault path | `BRAIN_VAULT` env var, the manual installer's config, or `~/.claude/brain-os.json` | Checked in that order. `brain.py where` shows which one is active |
| Claude home | `BRAIN_CLAUDE_HOME`, then `CLAUDE_CONFIG_DIR`, then `~/.claude` | Where transcripts are read and the engine log is written |
| Models (modules) | `brain-os.config.json` → `models` | Per-operation model choice for module agents |

## Privacy

- **Everything stays on your machine.** The engine reads local transcripts and writes local Markdown. It
  makes no network calls, except `sync` pushing your vault if you made it a git repo with a remote.
- **Secrets are redacted before writing**, and tool output (file contents, command output) is never
  journaled: only your prompts (truncated), file paths and commit messages.
- **Personal notes stay out.** Sessions that touch the vault's `Personal/` folder are journaled without
  their prompts.
- **Nothing machine-specific is committed.** Absolute paths live in gitignored files (`brain-os.config.json`,
  `CLAUDE.local.md`); CI fails if a hardcoded user path appears in `core/` or `modules/`.

## What this is not

- **Not a vector database or RAG service.** Recall is file reads and wikilinks; the optional graph comes from graphify.
- **Not a cloud service.** No account, no server, no telemetry.
- **Not a replacement for writing things down.** It captures *what* happened; `/brain end` is where you record
  *why*. Capture is automatic, but deciding what's worth keeping is still your job.

## Modules

Brain OS is extensible. A module ships its own orchestrator and agents and registers itself in the vault on
install. The bundled `social-content` module runs a research → draft → critique → format pipeline with an
approval step. See [`docs/creating-a-module.md`](docs/creating-a-module.md).

## Development

```bash
./tests/run-all.sh --unit          # engine, redaction, config, dispatch table, token scan, plugin build
./tests/run-all.sh                 # + end-to-end install against temp fixtures
python scripts/build_plugin.py     # regenerate plugin/ from core/ (CI fails if it's stale)
python scripts/demo.py             # the example output above
```

`core/` is the source of truth. `plugin/` is generated from it and committed so the marketplace install works
straight from git.

Docs: [`docs/brain-graphify-loops.md`](docs/brain-graphify-loops.md) (Journal/Map/Hands design),
[`docs/architecture.md`](docs/architecture.md), [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Status

**v1.0.** The author uses it daily across their own projects on Windows; CI runs the unit tests on Linux.

Roadmap:
- Ship modules through the plugin as well as the manual installer
- Make the scheduled-task health check work beyond Windows Task Scheduler
- Use the plugin's user-config prompt for the vault path, instead of `/brain init`

## License

MIT. See [LICENSE](LICENSE).
