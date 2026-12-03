# Changelog

All notable changes to Brain OS will be documented here.
Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)

---

## [1.0.0] — Claude Code plugin + auto-memory engine

### Added
- **Claude Code plugin**: `/plugin install brain-os --marketplace tripsankur/brain-os`. `plugin/` is generated from `core/` by `scripts/build_plugin.py`; a unit test fails if it is stale.
- **Runtime vault resolution**: `BRAIN_VAULT` env > install-time token > `~/.claude/brain-os.json`. New engine commands `brain.py where` and `brain.py configure --vault PATH`; `/brain init` uses them on plugin installs.
- **Auto-memory engine** (`core/scripts/brain.py`): SessionStart/SessionEnd hooks, append-only `events.jsonl`, generated journal / activity / projects-index / health views, scheduled `sync` with optional git backup.
- `scripts/demo.py`: reproducible demo of the engine against a throwaway vault (the README's example output).

### Fixed
- Redaction missed prefixed secret names (`REDIS_PASSWORD=…`, `AWS_SECRET_ACCESS_KEY: …`); these are now caught, plus JWTs and Vault tokens.
- The engine no longer writes vault files relative to the working directory when no vault is configured.

### Changed
- README rewritten: the problem, how it works (Mermaid), real example output, plugin + manual install, privacy, what this is not.

## [0.1.0]

### Added
- Core `/brain` skill subcommands: start, end, capture, ingest, history, status, new-project, recall, agent-register, route, promote, sync, diagram, **map, agenda, rename**
- **Journal / Map / Hands model** (`docs/brain-graphify-loops.md`): the vault is the journal, graphify is the optional map, agenda + loops are the hands
- **`/brain map`** — graphify-backed knowledge graph over **code + vault notes in one corpus** (single-corpus staging so code↔intent cross-edges form; verified). Optional dependency, scoped to this one command. Central graph cache.
- **`/brain agenda`** — prioritized per-project backlog (`{name}-agenda.md`) that `/loop` and Tier-C workers consume
- **`/brain rename`** — rename a project across the whole vault (folder, prefixed files, wikilinks, index) + the code-side coupling steps
- `social-content` module: 4-agent pipeline (research → draft → critique → format → approval)
- Config system: `brain-os.config.json` with vault path, endpoint, per-operation model selection
- Install scripts: `install.sh` and `install.ps1`
- Test suite: dispatch table integrity, registry schema, vault scaffolding, e2e install
- GitHub Actions CI

### Fixed
- **Naming drift**: `start`/`end`/`status`/`new-project`/`recall` now use the PREFIXED folder-note names (`{name}-status.md`, `{name}.md`) — they previously read/wrote unprefixed files that never existed, so writes were silently unrecalled.
- **`sync` is now the structural projector**: auto-indexes loose notes into `{name}.md` (`## Documents`), flags dated snapshots for `_archive/`, checks the canonical set — additive + idempotent. Runs at `/brain end` so structure doesn't depend on write-discipline.
- `install.ps1` non-ASCII parse bug (em-dash) that broke the installer under Windows PowerShell 5.1.

---
