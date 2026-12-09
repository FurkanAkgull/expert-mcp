# Changelog

All notable changes to the kit. Versions follow [semantic versioning](https://semver.org/): a rename or
removal that projects notice is a major version.

## 2.0.0 - 2026-12-09

The kit is now English end to end and ready for any team. Projects on 1.x: run the installer with
`-Update` / `--update`; it migrates them (see "Upgrading from 1.x" in the README).

### Breaking

- Agents renamed: `proje-yoneticisi` -> `project-manager`, `gelistirici` -> `developer`,
  `testci` -> `tester`.
- Skills renamed: `/durum` -> `/standup`, `/dur` -> `/pause`, `/devam` -> `/resume-work`,
  `/triyaj` -> `/triage`, `/mcp-kur` -> `/mcp-setup`. The names avoid Claude Code's built-in commands
  (a project skill named `status` or `resume` would replace `/status` or `/resume`).
- The default chat language is the language the user writes in (it was Turkish). Files stay English
  unless the user picks another file language at kickoff.

### Changed

- Every kit file, trigger phrase, example and interview question is in English; the agents ask the
  kickoff questions in the user's language at runtime.
- The installers migrate 1.x projects: a configured agent keeps its frontmatter and PROJECT block under
  the new name (only `name:` changes), kit-owned legacy skills are removed, everything is backed up
  first, and a note says what to update by hand.
- The optional reviewer role of the `software-dev` pack is called `reviewer`.
- Kickoff also recognises `Gemfile`, `composer.json` and `azure-pipelines.yml`.

### Fixed

- `install.sh` on Git Bash (Windows) turned CRLF agent files into LF on update and appended the
  `CLAUDE.md` block with LF endings: Git for Windows' grep and gawk drop CR characters in text mode.
  CRs are now detected with `tr`, and awk runs with `BINMODE=3`.
- `install.sh` is executable in git; `./install.sh` failed with "Permission denied" on macOS and Linux.
- `install.ps1` searches the block markers with ordinal (culture-independent) comparison.
- `suggest_selectors.py`: `UNIQUE` now means unique on the whole page (it only counted the elements
  that matched the query); text candidates use the full descendant text like XPath `normalize-space(.)`;
  values with quotes and ids such as `:r1:` produce valid XPath and CSS; candidates that match nothing
  are dropped.

### Added

- MIT license, `CONTRIBUTING.md`, `SECURITY.md`, issue and pull request templates, `.editorconfig`.
- Test suite (`python -m unittest discover -s tests`): kit structure, English / ASCII guard, both
  installers end to end on bash, Windows PowerShell and PowerShell 7, and the selector helper.
- CI on Linux, macOS and Windows, plus ShellCheck.

## 1.1.0 - 2026-12-09

- MCP setup: `/mcp-kur` skill and kickoff round D. The PM detects what is already available
  (`.mcp.json`, `claude mcp list`), asks which servers to add, writes them into the project's `.mcp.json`
  with `${ENV_VAR}` placeholders only, records them in profile section 10 and in the agents' PROJECT blocks.
- MCP catalog `.claude/expert/mcp/catalog.json`: context7, github, playwright, prompts-chat (project),
  claude-in-chrome and IDE (built-in), claude.ai connectors.
- EXPERT.md section 11 (MCP rules); packs list their recommended MCP servers.
- Kickoff warns the user about the one-time `.claude/` write permission prompt.

## 1.0.0 - 2026-12-09

- First version.
- Agents: `proje-yoneticisi` (PM, kickoff + adaptation), `gelistirici`, `testci`, each with a kit-owned
  CORE block and a project-owned PROJECT block.
- Skills: `/kickoff`, `/durum`, `/dur`, `/devam`, `/triyaj`.
- Shared working logic in `.claude/expert/EXPERT.md`; project profile, user decisions, templates
  (PLAN, STATUS, docs index, agent, brief).
- Packs: ui-automation (`locator-maintainer`, `deploy-check`), api-testing, performance, software-dev.
- Installers: `install.ps1` / `install.sh` with install, `-Update` (CORE-only merge), `-Force`, `-DryRun`.
