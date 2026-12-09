# Contributing

Thanks for helping improve the kit. Bug reports, new packs, MCP catalog entries and lessons learned in
real projects are all welcome.

## Ground rules

- **English only.** Everything in the repository (kit files, scripts, comments, docs) is written in
  English. The kit itself talks to each user in their own language at runtime; the files stay English.
- **ASCII in the kit and the installers.** Windows PowerShell 5.1 reads BOM-less scripts in the system
  code page, so `install.ps1` and every file under `kit/` must be plain ASCII. The tests enforce it.
- **Keep the structure.** Agent files keep exactly one `EXPERT:CORE` and one `EXPERT:PROJECT` block.
  The CORE block is kit-owned; the installer's `-Update` replaces it, so it must stay generic.
- **No project specifics in the kit.** No company names, URLs, accounts or secrets. Generic lessons only.
- **Both installers behave the same.** A change to `install.ps1` needs the same change in `install.sh`,
  and the other way around.
- **Skill names must not shadow built-in commands.** A project skill named like a built-in command
  (`/status`, `/resume`, `/plan`, ...) replaces that command; the tests keep a list.

## Development setup

You need `git`, Python 3.8 or newer (only for the tests and the locator helper), and at least one of
`bash`, Windows PowerShell 5.1 or PowerShell 7.

```bash
git clone https://github.com/FurkanAkgull/expert-mcp.git
cd expert-mcp
python -m unittest discover -s tests -v
```

The installer tests run every scenario once per shell found on your machine (bash, `powershell`,
`pwsh`). To pick the shells explicitly: `EXPERT_INSTALLERS=bash,pwsh python -m unittest discover -s tests`.
CI runs the full matrix on Linux, macOS and Windows, plus ShellCheck on `install.sh`.

Try a change by hand against a scratch project, dry run first:

```bash
mkdir -p /tmp/demo && ./install.sh --target /tmp/demo --dry-run && ./install.sh --target /tmp/demo
```

## What goes where

| Change | Where |
|---|---|
| Shared working rules for every project | `kit/.claude/expert/EXPERT.md` |
| A role's behaviour | the CORE block of `kit/.claude/agents/<role>.md` |
| A slash command | `kit/.claude/skills/<name>/SKILL.md` (frontmatter `metadata: kit: expertmcp`) |
| Rules for one kind of work | a pack: `kit/.claude/expert/packs/<pack>/PACK.md` (+ `skills/`), listed in `packs/README.md` |
| An MCP server | `kit/.claude/expert/mcp/catalog.json` (secrets only as `${ENV_VAR}` placeholders) |
| Install / update behaviour | `install.ps1` and `install.sh`, with a test in `tests/test_installers.py` |

A lesson a project tagged `[kit-candidate]` in its `decisions.md` is a good contribution: generalise it,
drop the project details, and put it in the right file above.

## Pull requests

1. One topic per pull request.
2. Run the tests; add or update a test when you change an installer or the helper script.
3. If the change reaches projects, bump `kit/.claude/expert/VERSION` (semantic versioning: renames and
   removals are major), add a `CHANGELOG.md` entry and update the version badge in `README.md`.
   The tests check that the three agree.
4. Describe what changes for a project that runs `-Update`.

## Releasing

1. Make sure CI is green on `main`.
2. Tag the release commit: `git tag v<version> && git push origin v<version>`.
3. Create a GitHub release from the tag with the CHANGELOG entry as the notes.
