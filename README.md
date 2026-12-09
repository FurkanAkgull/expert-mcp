# expert-mcp

**A Claude Code expert team that you drop into any project and that adapts itself to it.**
A project manager, a developer and a tester agent, one task list, a dated work log, token budgets,
step-by-step approval and MCP server setup, in one package.

[![CI](https://github.com/FurkanAkgull/expert-mcp/actions/workflows/ci.yml/badge.svg)](https://github.com/FurkanAkgull/expert-mcp/actions/workflows/ci.yml)
[![version](https://img.shields.io/badge/version-2.0.0-blue)](CHANGELOG.md)
[![license](https://img.shields.io/badge/license-MIT-green)](LICENSE)
![Claude Code](https://img.shields.io/badge/Claude%20Code-agents%20%2B%20skills-8A63D2)
![platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)

> **Not an MCP server.** There is no server or service to run and no dependency to install. The kit is a
> set of plain files (agents, skills, templates) that the installer copies into your project's `.claude/`
> folder, where Claude Code reads them directly. One of the things it does is set up the MCP servers your
> project needs. It contains no secrets or credentials.

---

## Contents

- [What it does](#what-it-does)
- [Requirements](#requirements)
- [Quick start](#quick-start)
- [What the first session looks like](#what-the-first-session-looks-like)
- [Commands](#commands)
- [How it works](#how-it-works)
- [MCP servers](#mcp-servers)
- [Packs](#packs)
- [Adapting without breaking the structure](#adapting-without-breaking-the-structure)
- [Updating](#updating)
- [Uninstalling](#uninstalling)
- [Folder structure](#folder-structure)
- [FAQ](#faq)
- [Contributing](#contributing)
- [License](#license)

---

## What it does

```mermaid
flowchart LR
    A[install] --> B[claude --agent project-manager]
    B --> C{Profile<br/>configured?}
    C -- no --> D[Kickoff:<br/>asks about your goal,<br/>environments, MCPs]
    D --> E[Adapts the agents,<br/>itself included,<br/>writes PLAN + STATUS]
    C -- yes --> F[Status summary]
    E --> G[Task loop]
    F --> G
    G --> H[Hands a small task<br/>to developer / tester]
    H --> I[Verifies the<br/>result itself]
    I --> J[Removes it from PLAN,<br/>logs it with a date<br/>in History]
    J --> K{Continue?}
    K -- yes --> G
```

- **It starts by asking you.** What you want to do in the project, what "done" means, the environments
  and which MCP servers to add. It does not ask what it can read from the repo; it only asks you to
  confirm it.
- **It adapts the team to the project.** It rewrites the project-specific section and the description of
  every agent. It does not touch the shared working logic.
- **It splits work into small, verifiable pieces.** Each piece goes to the right agent, and the PM checks
  every "done" claim against command output itself.
- **It does not forget.** Open work lives in `docs/PLAN.md`, every finished item is logged with its date
  in the `docs/STATUS.md` History, and your rules live in `decisions.md`. All of it is in the repo, so it
  travels to other machines and to your team.
- **You stay in control.** By default it asks "Shall we continue?" after every task. Commits, pushes,
  permanent deletions and messages to the outside world only happen with your approval.
- **It speaks your language.** The agents talk to you in the language you write in; code and docs are
  written in English unless you choose otherwise at kickoff.
- **It works with any stack.** Nothing is tied to a language or framework: kickoff reads your manifests,
  CI and test configs and records the commands of *your* project.

## Requirements

- [Claude Code](https://docs.anthropic.com/en/docs/claude-code) (CLI, desktop app or IDE extension)
- `git`
- For the installer, one of:
  - Windows: Windows PowerShell 5.1 or PowerShell 7 (or Git Bash)
  - macOS / Linux: `bash` (3.2 or newer) or PowerShell 7
- Optional: Node.js for MCP servers that run through `npx` (for example playwright); Python 3.8+ for the
  `ui-automation` pack's locator helper

## Quick start

**1. Get the kit**

```bash
git clone https://github.com/FurkanAkgull/expert-mcp.git
```

**2. Install it into your project** (show what it would do first with the dry run)

Windows (PowerShell):

```powershell
.\expert-mcp\install.ps1 -Target "C:\path\to\project" -DryRun
.\expert-mcp\install.ps1 -Target "C:\path\to\project"
```

macOS / Linux / Git Bash:

```bash
./expert-mcp/install.sh --target /path/to/project --dry-run
./expert-mcp/install.sh --target /path/to/project
```

> If PowerShell blocks running scripts:
> `powershell -ExecutionPolicy Bypass -File .\expert-mcp\install.ps1 -Target "C:\path\to\project"`

**3. Start with the PM**

```bash
cd /path/to/project
claude --agent project-manager
```

To open every session with the PM, add `{ "agent": "project-manager" }` to the project's
`.claude/settings.json`. Typing `/kickoff` in a normal `claude` session does the same job.

**4. Commit** `.claude/` and `CLAUDE.md` so the team setup travels with the repo.

What the installer does:
- Copies the contents of `kit/.claude/` into the project's `.claude/` folder.
- Creates `CLAUDE.md` if it is missing; otherwise appends the kit's import block without touching the
  existing content. Line endings (LF or CRLF) are kept.
- **Skips** any agent or skill with the same name that does not come from the kit, and tells you so.
  `-Force` / `--force` backs it up and replaces it.
- Backs up every file it changes under `.claude/expert/.backup/<timestamp>/`. That folder is ignored by git.

| Option | PowerShell | bash |
|---|---|---|
| Target project folder (default: current folder) | `-Target <dir>` | `--target <dir>` |
| Show what would happen, write nothing | `-DryRun` | `--dry-run` |
| Refresh an installed kit, keep the project's settings | `-Update` | `--update` |
| Replace conflicting agents / skills (after a backup) | `-Force` | `--force` |

## What the first session looks like

A shortened example from a test project:

> **You:** Hi
>
> **PM:** The kit is not configured yet, so I'm starting with kickoff. I looked at the repo:
> - A Flask + Jinja task manager.
> - pytest + Playwright, with a single smoke test.
> - `.env.example` has the keys `BASE_URL`, `TEST_USER_EMAIL`, `TEST_USER_PASSWORD`.
>
> The smoke test looks for "todo" in the page title, but `/` returns plain text with no title, so it will
> most likely fail. **What do you want to do in this project?** What does "done" look like, and what is
> out of scope?
>
> **You:** Playwright UI tests for the login and task flows. The application code is out of scope.
>
> **PM:** Options (my recommendation first):
> 1. Approval mode: step / batch
> 2. Git policy
> 3. Languages
>
> Confirm or correct:
> 1. Quick check `pytest -m smoke`, full check `pytest`.
> 2. Does the test account have a single-session limit or a rate limit?
> 3. Which MCP servers should be added? The table is below.
>
> **You:** All as you suggested; single session, and after 10 logins in 5 minutes it returns 429.
>
> **PM:** Draft ready: the profile, what goes into each agent, the first 8 tasks, the rules to record.
> **Shall I apply it like this?**
>
> **You:** Yes
>
> **PM:** Kickoff done. The agents are adapted, `docs/PLAN.md` and `docs/STATUS.md` are ready.
> **Shall we start with the first task, T-P1?**

When you approve the draft, Claude Code asks once for permission to write to the `.claude/` folder. If
you pick *"Yes, and allow Claude to edit files in this project's .claude folder for this session"*, a
single approval covers the whole session.

## Commands

| What you say / type | What happens |
|---|---|
| `/kickoff [goal]` | Asks about the project and the goal, adapts the team. Run it again when the goal changes; History is kept. |
| "do the open tasks in the plan" | Hands the tasks one by one to small agents and asks after each one. |
| "no need to check in, finish them all" | Batch mode for that list: does all of it and gives one report at the end. |
| `/standup` | Status report without starting an agent: finished, half-done, number of open tasks, suggested next step. |
| "stop" or `/pause` | Work stops, and half-done rows get an `in progress ... next: ...` note. |
| `/resume-work` | Compares the notes with the disk and continues where it left off (also after a crash or a usage limit). |
| `/triage <log>` | Classifies every failure with its evidence as TEST-SIDE / ENVIRONMENT / PRODUCT / FLAKY and turns them into tasks. |
| `/mcp-setup` | Adds or removes MCP servers; the same question-and-answer flow as in kickoff. |

The phrases work in any language; the agents match the meaning, not the exact words.

## How it works

The full rules are in [`kit/.claude/expert/EXPERT.md`](kit/.claude/expert/EXPERT.md). In short:

| Topic | Rule |
|---|---|
| Roles | **project-manager** plans, splits, dispatches, verifies and records. **developer** makes small, surgical code changes. **tester** runs tests, triages and designs tests. The PM creates a new role from a template when needed. |
| Task list | `docs/PLAN.md` is the single list and holds only open work. A finished row is deleted and one dated line is added to the `docs/STATUS.md` History. |
| Memory | Profile, decisions, PLAN and History live in the repo. The PM reads them at the start of every session. |
| Budget | At most 150k tokens per agent. Work that does not fit is split. The PM does small jobs itself, because starting a new agent costs about 50k tokens. |
| Verification | An agent saying "done" is not enough. The PM looks at the command output and the changed files itself. |
| Approval | By default it asks after every task. For irreversible actions it asks in every mode. |
| Stop / resume | On "stop", resume notes are written; `/resume-work` picks up where it left off. |
| Live resources | A shared account, browser or database is used by one agent at a time. Single-session and rate-limit rules are applied. |
| Code | Read first, match the surrounding style. Protected patterns (for example deliberate sleeps) are not touched. Secrets are read only from `.env`. Tests that change live data are opt-in and undo their changes in `finally`. |
| Product bugs | Written with evidence to the "Findings for the user" list. You open the ticket. |
| Git | Commits and pushes only happen when you ask. |

## MCP servers

During kickoff (or later with `/mcp-setup`) the PM first checks what is already available on your
machine (`.mcp.json`, `claude mcp list`, Node). Then it shows a suggestion table for the kind of work and
asks **"Which MCP servers should be added to this project?"**

| Kind | Examples | What the kit does |
|---|---|---|
| Installable from a file | context7, github, playwright, prompts-chat | Writes the selected ones into the project's `.mcp.json`. They reach your team with the repo. |
| Built into Claude Code | claude-in-chrome, IDE | Cannot be written to a file. Records how to turn it on (`claude --chrome`) in the profile and tells you. |
| claude.ai account connector | Gmail, Claude Docs, Context7 | Tied to your account, not installed from a file. Records which ones the project needs in the profile. |

- **Secrets are never written to files.** `.mcp.json` only contains placeholders such as
  `${GITHUB_PERSONAL_ACCESS_TOKEN}`. The PM tells you which environment variable to set and how (on
  Windows `setx NAME "value"` and a new terminal), and never asks for the value in the chat.
- **The same MCP server is not configured twice.** If your personal settings already have an MCP server
  with the same name, a second one is not added to the project. The command your teammates need to add
  it is written to the profile.
- **After setup**, restart Claude Code and approve the project's MCP servers once
  (`claude mcp reset-project-choices` brings that prompt back).
- Catalog: [`kit/.claude/expert/mcp/catalog.json`](kit/.claude/expert/mcp/catalog.json). If you add a new
  MCP server there, `-Update` spreads it to every project. If you ask by name for an MCP server that is
  not in the catalog, the PM reads its documentation and sets it up as well.

## Packs

At kickoff the PM enables packs that fit the kind of work. It copies the pack's skills and works its
extra rules into the agents.

| Pack | What it adds | Recommended MCP |
|---|---|---|
| `ui-automation` | POM, central locator registry, 3 states for content checks (data / empty / broken), shared-session pitfalls, flaky signatures, role tests. The `locator-maintainer` and `deploy-check` skills. | playwright, claude-in-chrome, context7 |
| `api-testing` | Mutating marker and opt-in, refreshing static ids, reading 401 / 429 / 404, UI-API consistency | context7, github |
| `performance` | Smoke only on shared environments, heavy load only against mocks, single session, leak scan of results | context7 |
| `software-dev` | DoD (test + lint + build), reproduce the bug first, optional `reviewer` role | context7, github |

## Adapting without breaking the structure

Every agent file has three parts:

```text
---                                   frontmatter: the PM adapts description / model / effort / color; name is fixed
...
---
<!-- EXPERT:CORE START ... -->        shared working logic: owned by the kit, not edited in the project
...
<!-- EXPERT:CORE END -->
<!-- EXPERT:PROJECT START ... -->     project-specific: filled in by the PM at kickoff
...
<!-- EXPERT:PROJECT END -->
```

- When the project needs an exception, the PM writes it into the PROJECT block as `Override: ...` and
  records it in `decisions.md`. The PROJECT block takes precedence over CORE.
- When a new role is needed (for example a `reviewer`), the PM creates it from the
  [`templates/agent.template.md`](kit/.claude/expert/templates/agent.template.md) template.
- `-Update` refreshes only the CORE blocks and the kit-owned files. The profile, decisions, PROJECT
  blocks, frontmatter and docs stay as they are.

## Updating

```powershell
git -C expert-mcp pull
.\expert-mcp\install.ps1 -Target "C:\path\to\project" -Update -DryRun   # check first
.\expert-mcp\install.ps1 -Target "C:\path\to\project" -Update
```

```bash
git -C expert-mcp pull
./expert-mcp/install.sh --target /path/to/project --update --dry-run
./expert-mcp/install.sh --target /path/to/project --update
```

When a project teaches the team something that would help every project, the PM tags it
`[kit-candidate]` in `decisions.md`. Move it into the kit (see [CONTRIBUTING.md](CONTRIBUTING.md)) and
`-Update` brings it to every project.

### Upgrading from 1.x

Version 2.0 renamed the agents and skills to English:

| 1.x | 2.0 |
|---|---|
| `proje-yoneticisi` | `project-manager` |
| `gelistirici` | `developer` |
| `testci` | `tester` |
| `/durum` | `/standup` |
| `/dur` | `/pause` |
| `/devam` | `/resume-work` |
| `/triyaj` | `/triage` |
| `/mcp-kur` | `/mcp-setup` |

Run the update as above. The installer moves the kit's files to the new names: a configured agent keeps
its frontmatter and PROJECT block (only `name:` changes), the old kit skills are removed, and everything
it touches is backed up first. Your profile, decisions and docs are not changed: ask the PM to "update
the references to the renamed agents and skills". If `.claude/settings.json` contains
`"agent": "proje-yoneticisi"`, change it to `"project-manager"`.

## Uninstalling

The kit only adds files, so removing it is deleting them:

- `.claude/agents/project-manager.md`, `developer.md`, `tester.md` and any role the PM created from the template
- `.claude/skills/kickoff`, `standup`, `pause`, `resume-work`, `triage`, `mcp-setup` and the pack skills the
  PM enabled (`locator-maintainer`, `deploy-check`)
- `.claude/expert/`
- the block between `<!-- EXPERT-KIT:IMPORT START` and `<!-- EXPERT-KIT:IMPORT END -->` in `CLAUDE.md`

`docs/PLAN.md`, `docs/STATUS.md`, `docs/README.md` and `.mcp.json` are your project's records; keep or
delete them as you like.

## Folder structure

```text
expert-mcp/
├── install.ps1 / install.sh            install and update (-DryRun, -Update, -Force)
├── tests/                              kit checks and end-to-end installer tests
├── CHANGELOG.md  CONTRIBUTING.md  SECURITY.md  LICENSE
└── kit/                                everything copied into the project
    ├── CLAUDE.md                       import block
    └── .claude/
        ├── agents/
        │   ├── project-manager.md      kickoff, planning, dispatch, verification, records
        │   ├── developer.md            small, surgical code changes + verification
        │   └── tester.md               runs, triage, test design
        ├── skills/
        │   └── kickoff/  standup/  pause/  resume-work/  triage/  mcp-setup/
        └── expert/
            ├── EXPERT.md               shared working logic
            ├── profile.md              project profile (filled in by kickoff)
            ├── decisions.md            your rules (Why / How to apply)
            ├── VERSION
            ├── mcp/catalog.json        MCP catalog
            ├── templates/              PLAN, STATUS, docs/README, agent, task brief
            └── packs/                  ui-automation, api-testing, performance, software-dev
```

After kickoff the project also gets `docs/PLAN.md`, `docs/STATUS.md`, `docs/README.md` and, for the MCP
servers you picked, `.mcp.json`.

## FAQ

<details>
<summary><b>Which languages does the kit use?</b></summary>

The kit files are in English. The PM talks to you in the language you write in, and project files (code
comments, docs, task lists) are written in English. At kickoff you can choose another chat or file
language; it is stored in the profile.
</details>

<details>
<summary><b>Does it work with my stack?</b></summary>

Yes. The kit has no stack-specific code. Kickoff reads your manifests (`package.json`, `pyproject.toml`,
`pom.xml`, `go.mod`, `Cargo.toml`, `*.csproj`, ...), CI files and test configs, and records your build,
test and lint commands in the profile. The packs add rules for kinds of work, not for languages.
</details>

<details>
<summary><b>Can I edit an agent file by hand?</b></summary>

Yes. Edit the PROJECT block and the frontmatter as you like. If you change the CORE block, the next
`-Update` writes it back. If you want a permanent change, make it in this repo.
</details>

<details>
<summary><b>The project already has agents or skills with the same names</b></summary>

The installer skips them and tells you. To replace them with the kit's version, use `-Force`; the old
files are backed up under `.claude/expert/.backup/`.
</details>

<details>
<summary><b>What happens when the PM changes its own file?</b></summary>

Newly started agents see the change right away. If the PM runs as the main session (`--agent`), its own
change takes effect in the next session.
</details>

<details>
<summary><b>"Target path too long" error</b></summary>

Windows PowerShell 5.1 cannot write to paths longer than 260 characters. In that case the installer stops
without writing anything. Use a shorter project path, or run it with PowerShell 7 (`pwsh`) or `install.sh`.
</details>

<details>
<summary><b>A permission prompt appears during kickoff</b></summary>

The `.claude/` folder is a protected path in Claude Code. The "Yes, and allow Claude to edit files in this
project's .claude folder for this session" option covers the whole session with one approval. Allow rules
in the settings do not remove this prompt; it is a deliberate safety check.
</details>

## Contributing

Issues and pull requests are welcome; see [CONTRIBUTING.md](CONTRIBUTING.md). Run the tests with
`python -m unittest discover -s tests -v`. Report security problems privately as described in
[SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE)
