# Pack: software development (features, bug fixes)

## Profile additions

- Definition of done: code + tests for the change + lint / format + build green (commands in the profile).
- Central layers: the modules that own cross-cutting concerns (config, API client, data access, i18n, ...).

## developer addendum

- One concern per task, PR-sized. No speculative abstractions, no dead code, no unrelated cleanup.
- Bug fix: reproduce first (a failing test or a scripted repro), then fix, then show the test passing.
- Before changing a public API, schema or shared function: list its callers and update them in the same task.
- Database migrations must be reversible; never run destructive migrations against shared data.
- New dependencies: ask the user first (licence, size, maintenance).

## tester addendum

- Run the narrow tests first, then the full suite once per finished task.
- Coverage judgement: name the untested branches of the change, do not chase a percentage.

## project-manager addendum

- Optional reviewer role: create `reviewer` from `templates/agent.template.md` (reads the diff for
  correctness, security and simplicity before a task is recorded DONE; never edits code).
- Task sections may be renamed: T-P setup, T-V fixes and maintenance, T-N features, T-G refactors / tech debt.

## Recommended MCP servers (`/mcp-setup`)

- `context7` - current docs of every library before it is used in code.
- `github` - issues, pull requests and reviews (outward actions only after asking).
