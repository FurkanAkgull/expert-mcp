---
name: pause
description: Stop protocol of the expert kit. Stops the work cleanly and writes resume notes. Use immediately when the user says "stop", "pause", "wait", "hold on" (in any language) or runs /pause while work is going on.
metadata:
  kit: expertmcp
---

# Pause

1. Stop the current action. Start no new work except the steps below.
2. Stop the running agents (TaskStop). Their finished edits are already on disk.
3. For every half-done task write into its PLAN row:
   `in progress (YYYY-MM-DD): done <...>; next: <exact command / file / step>; agent: <name if it can be resumed>`.
4. Leave half-written code on disk as it is (do not revert) and name the files that are mid-change.
5. Report in at most 6 lines: what was stopped, where the notes are, the single next step (`/resume-work`
   picks it up). Then stop.
