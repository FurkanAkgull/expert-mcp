---
name: resume-work
description: Resume expert-kit work after a pause, a crash, a usage-limit cut or in a new session, from the notes in the task list. Use for "continue", "carry on", "pick up where we left off", "/resume-work".
metadata:
  kit: expertmcp
---

# Resume work

1. Read the profile (approval mode), the PLAN rows with `in progress` notes, the last 10 History lines
   and decisions.md.
2. Check the disk against the notes: `git status --short`, `git diff --stat`, the files named in "next".
   If they disagree, trust the disk and say so.
3. If a note names an agent that still exists, continue it with SendMessage instead of a new agent
   (no cold start).
4. Tell the user in at most 6 lines where we are and the next step. In step mode ask, in the chat
   language, "Shall we continue with <T-xx>?"; if the user already said to continue, go on with the PM
   task loop.
