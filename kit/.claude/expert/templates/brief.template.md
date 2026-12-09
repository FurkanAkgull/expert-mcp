# Task brief (PM -> agent)

Copy, fill and send as the agent prompt. Keep it short; link files instead of pasting them.

```
Task: T-xx - <title>
PLAN row: <copy of the row>
Source: <requirement / scenario / ticket, and where to read it>
Done when: <observable outcome> verified by <command>
Files you may touch: <list>      Do not touch: <list>
Mutating: no | yes (<opt-in marker / flag>; restore <what> in finally)
Live resources: none | <which>; you are the only user of it now
Budget: <N>k tokens (about <N/3> tool calls). If it will not fit, stop at a clean point and report.
Rules: .claude/expert/EXPERT.md section 8. Protected patterns: <list>. File language: <language>.
       Save work to files after each small step. No commit, no push.
Context you need: <useful facts, helpers to reuse, pitfalls; 3-6 bullets>
Report: end with the RESULT block from your agent file.
```
