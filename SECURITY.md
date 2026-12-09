# Security policy

## Supported versions

Only the latest release of the kit receives fixes. Update a project with
`install.ps1 -Update` / `install.sh --update` to get them.

## Reporting a vulnerability

Please **do not open a public issue** for a security problem. Use GitHub's private vulnerability
reporting instead: open the repository's **Security** tab and choose **Report a vulnerability**.

Useful things to include: the kit version (`.claude/expert/VERSION`), your OS and shell, the exact
command you ran and what happened.

## Scope

The kit is a set of text files plus two installer scripts. Things that are in scope:

- An installer writing, overwriting or deleting files outside the target project's `.claude/` folder,
  `CLAUDE.md` and the backup folder, or ignoring `-DryRun` / `--dry-run`.
- Kit instructions that lead an agent to write secrets into files, print them, or take outward actions
  (push, publish, send messages) without asking the user.
- An MCP catalog entry that points to an untrustworthy server or puts a secret into `.mcp.json`.

The behaviour of Claude Code itself and of third-party MCP servers is out of scope; report those to
their maintainers.
