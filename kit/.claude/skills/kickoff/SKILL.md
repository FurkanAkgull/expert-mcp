---
name: kickoff
description: Kickoff or re-target of the expert kit. Interviews the user about the project and the goal, then fills .claude/expert/profile.md and adapts the agents (project-manager included) without breaking the kit structure, enables packs, sets up the MCP servers the user picks and creates the task list and status files. Use when profile.md says UNCONFIGURED, or when the user wants to introduce the project, set or change the goal ("let me introduce the project", "our goal changed", "set up the kit", "adapt the agents to this project").
argument-hint: "[goal in one sentence (optional)]"
metadata:
  kit: expertmcp
---

# Kickoff: shape the team for this project

Run by the PM (`project-manager`), in a session that can talk to the user: the main session or
`claude --agent project-manager`. A PM running as a subagent returns the step 2 questions to the main
session and stops.

If `$ARGUMENTS` is not empty it is the user's goal; still confirm it in step 2.

Ask every question in the chat language. Until the user picks one, that is the language of the user's
messages. The quoted questions below are the content to convey, not a script to copy word for word.

## Step 1 - Look before asking (cheap: about 15 tool calls at most)

- `.claude/expert/profile.md`: `UNCONFIGURED` = first kickoff. `CONFIGURED` = re-target: show the current
  goal in two lines and ask what changed (then see "Re-target" at the end).
- Skim, do not deep-read: `README*`; manifests (`package.json`, `pyproject.toml`, `requirements*.txt`,
  `pom.xml`, `build.gradle*`, `*.csproj`, `go.mod`, `Cargo.toml`, `Gemfile`, `composer.json`, `Makefile`);
  CI files (`.github/workflows/*`, `.gitlab-ci.yml`, `Jenkinsfile`, `azure-pipelines.yml`); test configs
  (`pytest.ini`, `conftest.py`, `jest|vitest|playwright|cypress` configs); `.env.example` (key NAMES only;
  never print values from `.env`); `git log --oneline -10`; `.claude/agents/`; `docs/`.
- MCP servers: `.mcp.json` and `claude mcp list` (names, kinds and health only; `/mcp-setup` step 1).
- Note what you could infer: language, frameworks, how to build / test / run, layout, conventions,
  existing task or coverage files, CI checks, MCP servers already available.

## Step 2 - Interview (at most 4 rounds)

**Round A - free text, asked alone and first:**

> What do you want to do in this project? Describe the goal in your own words: what should be built or
> automated, for whom, what does "done" look like, and what is out of scope?

**Round B - multiple choice** (AskUserQuestion when available, recommended option first):
1. Work type (multi-select; it picks the packs): UI test automation / API testing / performance /
   software development (feature, bug fix). "Other" covers research, docs, data.
2. Approval mode: step - stop after each task and ask (recommended) / batch - finish the list, report once.
3. Git: commit and push only when I ask, work on the main branch (recommended) / only when I ask, feature
   branches / the agent may commit but never push.
4. Languages: chat in the language I write in + files in English (recommended) / everything in my
   language / everything in English.

**Round C - only what step 1 could not settle**, phrased as confirm-or-correct statements
("I found `npm test` in CI; is that the fast verification?"):
- build / test / run commands; fast vs full verification; what counts as "done"
- environments: shared or live systems, test accounts (`.env` key names), single-session or rate limits,
  where data changes are allowed
- sources of truth: requirement or test documents, tickets; who files bugs (default: the user)
- protected patterns (never touch) and central layers (the only place for X)
- budget per agent (default 150k), models (PM sonnet, developer opus, tester opus), extra roles

**Round D - MCP servers**: follow `/mcp-setup` step 2: show the table (what is already available, what the
work type needs, what each one requires) and ask "Which MCP servers should be added to this project?".
It may share a message with round C.

If the user says "you decide" / "use the defaults", use the defaults and list them.

## Step 3 - Draft and confirm

Show compactly in chat:
- profile summary: goal, definition of done, work type and packs, commands, environments, working mode
- per agent: the 2-4 bullets its PROJECT block will get, description or model changes, any new role
- the first 3-8 task rows with ids
- MCP servers: added to `.mcp.json`, kept personal, built-in / connectors recorded; env vars to set

Ask "Shall I apply it like this?". Apply only after a yes; corrections -> redraft.

## Step 4 - Apply

Writes under `.claude/` are protected paths: Claude Code asks the user before the first one. Tell the
user before you start: "Claude Code will now ask for permission to write to the `.claude/` folder. If you
pick 'Yes, and allow Claude to edit files in this project's .claude folder for this session', one approval
covers the whole kickoff." If a write is denied, stop and tell the user which files are still to be
written; never work around it.

1. `profile.md`: fill every section; set `status: CONFIGURED`, `configured_on: YYYY-MM-DD`,
   `kit_version: <.claude/expert/VERSION>`.
2. Agents (`project-manager.md`, `developer.md`, `tester.md`, plus new roles): rewrite ONLY the text
   between `<!-- EXPERT:PROJECT START` and `<!-- EXPERT:PROJECT END -->`, and the frontmatter `description`,
   `model`, `effort`, `color`. The description names the project and the role, lists trigger phrases in
   the languages the team uses and 1-2 examples adapted to the project. `name`, CORE blocks and markers
   never change.
3. Packs: for each pack read `.claude/expert/packs/<pack>/PACK.md`; copy `skills/*` to `.claude/skills/`;
   merge its role addenda, adapted to this project, into the PROJECT blocks; list it in the profile.
4. Docs at the profile paths, from `.claude/expert/templates/`: `DOCS_README.template.md` -> docs index,
   `PLAN.template.md` -> task list, `STATUS.template.md` -> status file. If a file exists, merge into it.
   Fill PLAN "Rules" from the interview and add the first task rows.
5. `decisions.md`: one entry per lasting rule the user stated in the interview.
6. MCP servers: `/mcp-setup` step 3 (`.mcp.json`, profile section 10, one line per role in the PROJECT
   blocks).
7. STATUS History: `- YYYY-MM-DD kickoff: goal "<...>"; packs <...>; roles <...>; MCP <...>`.

## Step 5 - Validate (all must pass; fix before reporting)

- Every agent file starts with `---` (no BOM), `name:` unchanged, the frontmatter closes with `---`,
  exactly one `EXPERT:CORE START` / `END` pair and one `EXPERT:PROJECT START` / `END` pair.
- With git: `git diff` on `.claude/agents/` shows changes only in the frontmatter and the PROJECT blocks.
- Every copied skill has a `SKILL.md` with frontmatter.
- The profile has no empty required field (goal, definition of done, commands, working mode, paths).
- No secret values in any written file (only `.env` key names and `${ENV_VAR}` placeholders).
- MCP: `/mcp-setup` step 4.

## Step 6 - Report and next step

List the changed files, each role's focus, the packs, the MCP servers and the first task. Note: agent
edits reach new spawns at once; a PM running as the main session (`--agent`) picks up its own edits from
the next session. If MCP servers were added: the env vars to set, then restart Claude Code and approve
the project's MCP servers once (`/mcp-setup` step 5).
Then ask: "Shall we start with the first task, <T-xx>?"

## Re-target (profile already CONFIGURED)

Same steps. Also list the open rows that no longer fit the new goal; after the user agrees, move them
to PLAN "Not to do" with the reason `re-targeted YYYY-MM-DD`. History stays. Update decisions.md only
if rules changed.
