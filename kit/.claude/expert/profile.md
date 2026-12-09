---
status: UNCONFIGURED
kit_version:
configured_on:
---

# Project profile

Project-owned. Filled by the PM during `/kickoff`; changed again only on a re-target or when the user
changes a setting. While `status` is `UNCONFIGURED`, run `/kickoff` before any work.

## 1. Project and goal

- Project name:
- What it is (one line):
- Goal (the user's words):
- Definition of done (when is a task DONE?):
- Out of scope:

## 2. Work type and packs

- Work type: <!-- UI test automation | API testing | performance | software development | other / mixed -->
- Packs enabled: none <!-- from .claude/expert/packs/ -->

## 3. Stack and commands

| Purpose | Command | Notes |
|---|---|---|
| Install / setup | | |
| Build / compile check | | |
| Fast verification (single test / smoke) | | |
| Full verification | | |
| Lint / format | | |
| Collection or parity check | | |

## 4. Layout and conventions

- Key directories:
- Central layers (the only place for X):
- Naming conventions:
- Protected patterns (never add, remove or change):

## 5. Environments and shared resources

| Resource | Rule |
|---|---|
| | <!-- e.g. one runner at a time; single session per account; rate limit; data changes allowed? --> |

- Secrets: `.env` keys (names only, never values):
- Accounts / roles used for testing:
- Live-data changes (mutating) policy:

## 6. Sources of truth

- Requirements / tickets / test documents:
- Who files bugs and tickets: the user

## 7. Working mode

- Chat language: auto <!-- auto = the language the user writes in; or name one, e.g. English -->
- File and code language: English
- Approval mode: step <!-- step | batch -->
- Token budget per agent: 150k
- Models: PM sonnet, developer opus, tester opus; routine worker tasks sonnet
- Git: commit and push only when the user asks; branch policy:
- Usage window notes:

## 8. Roles

| Agent | Role in this project | Model | Active |
|---|---|---|---|
| project-manager | plans, dispatches, verifies, records | sonnet | yes |
| developer | writes and changes code | opus | yes |
| tester | runs, triages, designs tests | opus | yes |

## 9. Paths

| What | Path |
|---|---|
| Docs index | docs/README.md |
| Task list (open work only) | docs/PLAN.md |
| Status map + History | docs/STATUS.md |
| User rules | .claude/expert/decisions.md |
| Project MCP servers | .mcp.json |

## 10. MCP servers

Set up with `/mcp-setup` (also part of `/kickoff`). Kinds: project (`.mcp.json`, shared through the repo),
personal (the user's own settings), built-in (e.g. claude-in-chrome), connector (claude.ai account).

| Server | Kind | Purpose in this project | Used by | Env vars (names only) | Status |
|---|---|---|---|---|---|
