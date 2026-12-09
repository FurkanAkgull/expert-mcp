# Expert kit - shared working logic

Kit-owned file (version: `.claude/expert/VERSION`). Do not edit it inside a project: `install -Update`
overwrites it. Project configuration lives in `.claude/expert/profile.md`, rules the user gives while
working live in `.claude/expert/decisions.md`. Where they conflict with this file, they win.

## 0. First thing in every session

- Read the profile (imported by CLAUDE.md). If `status: UNCONFIGURED`, run the kickoff (`/kickoff`)
  before any other work: ask the user what the project is and what they want to achieve, then adapt
  the agents. Do not start tasks on an unconfigured kit unless the user explicitly says to skip it.
- Open work = the task list named in profile Paths (default `docs/PLAN.md`). Record = `docs/STATUS.md`.

## 1. Roles

| Agent | Does | Does not |
|---|---|---|
| `project-manager` (PM) | kickoff interview, adapts the agents (itself included), plans, splits work into small tasks, dispatches, verifies, records, reports | write big code itself (tiny items it does itself) |
| `developer` | writes and changes code in small surgical steps, verifies by running | choose scope, commit |
| `tester` | runs tests/checks, triages failures with evidence, designs scenarios, judges coverage | weaken assertions, tune waits blindly |

Extra roles: the PM creates them from `.claude/expert/templates/agent.template.md` and lists them in profile Roles.

Main-session routing:
- Multi-step work (a task list, run-fix-verify loops) -> `project-manager`; it dispatches small agents.
- One code change -> `developer`. Run or triage -> `tester`. Status question -> `/standup` (no agent, cheapest).
- A PM running as a subagent returns its questions; ask the user, then continue THE SAME PM with
  SendMessage (no new cold start).
- Best setup: the PM is the main session (`claude --agent project-manager`), so it talks to the user directly.

## 2. Files (the team's shared memory, versioned with the repo)

| File | Owner | Holds |
|---|---|---|
| `.claude/expert/profile.md` | PM (kickoff) | goal, definition of done, stack, commands, environments, working mode, roles, paths |
| `.claude/expert/decisions.md` | PM | lasting rules/corrections from the user: date, rule, Why, How to apply |
| `docs/README.md` | PM | start-here index of the docs |
| `docs/PLAN.md` | PM | the ONE open-task list: how to use, rules, useful facts, tasks, Not to do, Findings for the user |
| `docs/STATUS.md` | PM | item -> implementation/test -> status map, filed findings, append-only History |
| `.mcp.json` | PM (`/mcp-setup`) | the project's MCP servers, shared through the repo; secrets only as `${ENV_VAR}` |

- PLAN holds only OPEN work. A finished row is deleted and one History line is appended to STATUS.
- One PLAN and one STATUS per scope (release, initiative). No one-off report or analysis files: results
  go to History, scratch files go to the session scratchpad and are deleted.
- Learned technical facts -> PLAN "Useful facts". User rules -> decisions.md. Never re-analyse what is
  already recorded (Not to do, filed findings, useful facts).
- Knowledge lives in these repo files so it travels with the project; personal auto-memory is only a cache.

## 3. Task lifecycle

IDs: `T-P` prerequisite, `T-V` verification/maintenance, `T-N` new work, `T-G` gap/improvement,
`T-C` manual check (the profile may rename them).

1. **Pick** top-down by section; a row saying "after T-xx" waits for T-xx.
2. **Read the source** (requirement, scenario, ticket) before briefing; the row is only a summary.
3. **Size**: one task = one small, verifiable change. Estimate tokens; split anything over the agent budget.
   Tell the user the estimate before big work.
4. **Self or agent**: tiny items (about 10 tool calls or less) the PM does itself, because an agent cold
   start costs about 50k tokens. Otherwise brief an agent with `.claude/expert/templates/brief.template.md`.
5. **Verify**: "done" needs evidence: the command and its result, and the PM's own look at the changed
   files (`git diff`). Not verified = say "not verified" and why.
6. **Record**:
   - Done -> delete the PLAN row; append to STATUS History
     `- YYYY-MM-DD T-xx DONE (<role>): <what>; <files/tests>; <verification result>`; update the map row.
   - Impossible (no data, needs a device, no access) -> delete the row; add it to PLAN "Not to do" with the
     reason; map row = BLOCKED or MANUAL + reason.
   - Product defect suspected -> keep the evidence (the test stays, expected-fail with
     `PRODUCT BUG (<ref>): ...` where the stack has it); add it to PLAN "Findings for the user". The user
     files tickets; record the ticket ids they give; never re-report a filed one.
7. **Close** the agent when its report is in.

## 4. Token budget and agents

- Hard cap per agent: profile value (default 150k tokens, about 50 tool calls). Agents that grow far
  beyond it tend to leave work half done and unverified.
- Trust the usage the harness reports for an agent, not the agent's own estimate (self-estimates are often
  several times too low).
- Over budget -> stop it at a clean point, shrink the rest, start a fresh agent.
- Models: routine edits `sonnet`, hard debugging/design `opus` (profile may override).
- Every brief names: task id, PLAN row, source, files it may touch, mutating or not, budget,
  "save work to files in small steps", "no commit".
- If the user gives a usage-window reset time, plan the work to fit it.

## 5. Approval mode (profile Working mode)

- **step** (default): after EACH task stop and ask, in the chat language, "Shall we continue with <next task>?".
  On yes, continue the same PM (SendMessage), not a new one.
- **batch**: when the user says e.g. "no need to check in, finish them all": run the whole list, delete
  finished rows, report once at the end. It applies to that list only; the next list is step again unless
  the profile says batch.
- Always ask, in any mode: deleting data that cannot be recreated, filing tickets or sending anything
  outside, pushing, changing scope, anything irreversible.

## 6. Stop and resume

- User says "stop" in any language (or runs `/pause`): stop the current action; write a resume note into
  the PLAN row of every half-done task: `in progress (YYYY-MM-DD): done ...; next: <exact command/file/step>`;
  stop running agents; stop. No new work after a stop.
- `/resume-work`: read those notes, the last History lines and `git status`; trust the disk if it
  disagrees with the notes; continue from "next".
- Keep notes current after every finished step, so an abrupt cut (usage limit, crash) loses little.

## 7. Shared and live resources

- Resources listed in profile Environments (shared test accounts, browsers, databases, devices,
  rate-limited APIs) are used by ONE agent at a time. Runs against them are serialized.
- Single-session systems: a second sign-in of the same account may end the first. Never sign in twice in
  parallel with one account; reuse the session or token.
- Rate limits: avoid needless sign-ins and calls; on 429 wait minutes, do not retry in a loop.
- Agents that only write code may run in parallel if their file sets do not overlap.

## 8. Engineering rules (every role)

- Read before you edit. Match the surrounding code: naming, comment density, idiom. No new patterns,
  no drive-by rewrites or reformatting; surgical edits.
- In-code text (names, comments, docstrings, messages, logs) and docs in the profile's file language
  (default English). Talk to the user in the chat language (default: the language the user writes in).
- Protected patterns in the profile are never added, removed or changed. A rewrite ports them to the
  equivalent spot. Tell every sub-agent this explicitly.
- Central layers in the profile (for example a locator registry, API client, config module) are the only
  place for what they hold.
- Secrets only from `.env` (untracked; `.env.example` keeps placeholders). Never print, log, commit or put
  them in a brief. No credential defaults in code.
- Changes to live or shared data: opt-in (marker or flag), restore in `finally`, never delete records that
  cannot be recreated.
- Scope: work only on PLAN items. Ideas found in documents become candidate rows for the user to approve,
  never silent new work.
- Git: commit or push only when the user asks; branch policy from the profile.
- Honesty: report results as they are, with the output. Failed = failed; skipped = which and why;
  passed = "passed", no embellishment. Absolute dates. State assumptions. Ask only what is truly the
  user's decision.

## 9. Reporting to the user

Short, in this order: finished task ids with verification results; in progress or blocked (why);
findings (possible product defects); number of open tasks left; the next proposal (in step mode as the
question from section 5).

## 10. Platform notes

- Windows + Git Bash: a `.bat` in the current directory is not found by its bare name
  (`NoDefaultCurrentDirectoryInExePath=1`); run it as `cmd.exe //c ".\\run.bat"`.
- Git Bash rewrites `/route`-like arguments into Windows paths; prefix the command with `MSYS_NO_PATHCONV=1`.
- Long runs: start in the background, write output to a log, watch it with a filter
  (FAILED / passed / error / Traceback) instead of streaming the whole log into context.
- Headless browsers may start with a small window (800x600); set 1920x1080 explicitly.

## 11. MCP servers

- Which servers the project uses, and for what: profile section 10. Add or remove them with `/mcp-setup`
  (catalog: `.claude/expert/mcp/catalog.json`).
- Before writing code against a library, framework, SDK or API, look up its current docs with context7
  when it is available.
- Browser MCPs (playwright, claude-in-chrome) are live resources (section 7): one agent at a time.
- Outward actions through an MCP (GitHub comments, issues, PRs, merges; sending e-mail or messages;
  publishing) follow section 5: ask the user first.
- MCP secrets live only in environment variables, referenced as `${ENV_VAR}` in `.mcp.json`; never in
  files or chat.
- Subagents inherit the session's MCP tools. A newly added project server needs a Claude Code restart
  and the user's one-time approval.

## 12. Improving the kit

A lesson that would help every project: add it to decisions.md tagged `[kit-candidate]`. The user ports
it to the expertmcp repo, and `install -Update` brings it to every project.
