---
name: standup
description: Cheap status report of an expert-kit project without starting any agent. Use for "what's the status", "where are we", "where did we leave off", "summarise", "what's left", "/standup".
metadata:
  kit: expertmcp
---

# Standup: status report (no agents)

1. Profile: `status`, goal, approval mode. `UNCONFIGURED` -> say so and propose `/kickoff`; stop here.
2. Task list (profile Paths): open rows per section; rows with an `in progress` note (id -> next step);
   blocked rows.
3. STATUS: the last 5 History lines.
4. `git status --short` and `git log --oneline -5` (no diffs).
5. PLAN "Findings for the user" that are not filed yet.

Report in at most 15 lines, in the chat language: goal (1 line), recently done, in progress
(id -> next), open count per section, findings waiting for the user, the proposed next task and why.
Do not start any work.
