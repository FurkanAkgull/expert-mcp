---
name: mcp-setup
description: Set up the MCP servers an expert-kit project needs. Detects what is already available, asks the user which servers to add, writes them into the project's .mcp.json without secrets, records them in the profile and tells each agent what to use them for. Runs inside /kickoff, or on its own for "add an MCP server", "which MCP servers do we have", "add context7 / github / playwright", "/mcp-setup".
argument-hint: "[server names (optional)]"
metadata:
  kit: expertmcp
---

# MCP setup

Catalog: `.claude/expert/mcp/catalog.json`. Never write a secret value into any file or repeat it in
chat; files only get `${ENV_VAR}` placeholders. `$ARGUMENTS` may name servers the user already wants.
Talk to the user in the chat language.

## 1. See what is there (cheap)

- `.mcp.json` in the project root (project scope, shared through the repo).
- `claude mcp list`: every server the user has (user, local and project scope, claude.ai connectors)
  with its health. If the CLI cannot be run, list the `mcp__<server>__` tool prefixes you can see.
- Profile section 10 (MCP servers), if it is filled; the work type and packs (catalog `recommend_for`).

## 2. Ask

Show one compact table: server | what it gives THIS project | kind (project file / already in your
personal settings / built-in / claude.ai connector) | needs (token env var, Node.js, extension) | recommendation.
Then ask, multi-select (AskUserQuestion when available): "Which MCP servers should be added to this project?"

- Recommend what the work type needs (catalog `recommend_for`) and what the user already relies on.
- A server with the same NAME already in the user's personal settings (or another scope): never add a
  second entry with a different endpoint or command. Claude Code then warns "defined in multiple scopes
  with different endpoints" and OAuth tokens do not carry over. Default: keep it personal, and record in
  profile section 10 how teammates add it (e.g. `claude mcp add --transport http context7
  https://mcp.context7.com/mcp`). Only if the user wants it in `.mcp.json` for the team, offer either the
  same config as the personal one, or that the user removes the personal entry
  (`claude mcp remove <name> -s user`; this affects all of their projects, so it is their call).
- Built-in (claude-in-chrome) and claude.ai connectors cannot be installed from files: offer to record
  them in the profile with how to enable them.
- A server the user names that is not in the catalog: ask for its URL or command, check its docs
  (Context7 or the web), then treat it like a catalog entry. Suggest adding it to the kit catalog
  (`[kit-candidate]` entry in decisions.md).

## 3. Apply (after the user's choice)

1. `.mcp.json`: create `{ "mcpServers": {} }` if missing; add each chosen project server from the
   catalog `config` (on native Windows use `config_windows` when present). Never remove or change an
   existing entry without asking. Add an optional secret header only if the user has that env var.
2. Env vars: tell the user exactly which variables to set and how; never ask for the values:
   - Windows: `setx NAME "value"`, then open a new terminal (or System > Environment Variables)
   - macOS / Linux: `export NAME="value"` in the shell profile (`~/.zshrc`, `~/.bashrc`)
   If the user pastes a secret into the chat, do not store it anywhere; ask them to set it as above.
3. Profile section 10: one row per server (project, personal, built-in, connector): purpose, kind,
   used by, env var names, status. Add the section if an older profile lacks it.
4. Agents' PROJECT blocks: one line per role naming the MCPs it should use and for what
   (e.g. developer: "context7 before writing code against a library"; tester: "playwright MCP to explore
   the UI; it is a live resource, one agent at a time").
5. decisions.md: only for a lasting rule the user states (e.g. "ask before commenting on GitHub").

## 4. Validate

- `.mcp.json` parses as JSON; every server has `url` or `command`.
- No secret-looking literal in `.mcp.json`, the profile or the agents (tokens, keys, `Bearer ` followed
  by anything other than `${`).
- `claude mcp list` from the project folder lists the new servers (project servers can show as waiting
  for approval until the next interactive start) and prints NO "defined in multiple scopes" warning. If
  it does, fix the duplicate as in step 2 (ask before touching an existing entry).

## 5. Tell the user

- Which env vars to set BEFORE restarting.
- Restart Claude Code in this project. On the first start it asks once to approve the project's MCP
  servers: approve them (`claude mcp reset-project-choices` brings the question back).
- Built-in and connector items: how to enable them (`claude --chrome`; claude.ai > Settings > Connectors).
- History line: `- YYYY-MM-DD MCP: added <...>; personal <...>; built-in / connectors <...>`.
