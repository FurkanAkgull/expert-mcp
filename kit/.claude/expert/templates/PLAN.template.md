# <Scope> - open tasks (the single task list for the PM)

This is the ONE to-do file for <scope>. It lists only OPEN work. A finished row is deleted; its record
goes to the History in `<STATUS path>`.

## How to use this file (PM: read first)

1. Work top-down: section 1 (prerequisites) and section 2 (verification and maintenance) first, then
   sections 3-5. Inside a section the order is free unless a row says "after T-xx".
2. One task = one small verifiable change = one agent (or the PM itself for tiny items). Hard cap
   **<budget> tokens per agent**; split a row that will not fit. Save work to files after each small step.
3. DONE: delete the row; add one line to the History of `<STATUS path>` (date, task id, result,
   files/tests, verification result) and update its map row.
4. Impossible (no data, needs a device, no access): delete the row; add it to "Not to do" below with the
   reason; map row = BLOCKED / MANUAL + reason.
5. Suspected product defect: keep the test or evidence, mark it expected-fail
   `PRODUCT BUG (<ref>): ...`, add it to "Findings for the user". The user files tickets.
6. Definition of done: <from the profile>.
7. Stopped half way: write `in progress (YYYY-MM-DD): done ...; next: ...` into the row.

## Rules (from the user; always apply)

- **Live resources:** <which ones; one agent at a time; single session; rate limits>
- **Credentials:** only from `.env` (<key names>); never print them.
- **Live data:** changes are opt-in (<marker / flag>), restored in `finally`; nothing unrecoverable is deleted.
- **Code:** <protected patterns>; in-code text in <language>; <central layers>.
- **Git:** <branch policy>; no commits or pushes unless the user asks.
- **Scope source:** <requirements / test document>; read the item's source before writing code.

## Useful facts (learned; short and dated)

- <YYYY-MM-DD> <fact that saves the next agent time>

---

## 1. Prerequisites (shared helpers; do before the tasks that need them)

| ID | Task | Needed by | Notes |
|----|------|-----------|-------|

## 2. Verification and maintenance

| ID | Task | Notes |
|----|------|-------|

## 3. New work

| ID | Task | Source | Mutating | Notes |
|----|------|--------|----------|-------|

## 4. Gaps and improvements in existing work

| ID | Task | Where | Notes |
|----|------|-------|-------|

## 5. Manual checks (no code)

| ID | Check | Notes |
|----|-------|-------|

---

## Not to do (decided; do not re-analyse)

| Reason | Items |
|---|---|

## Findings for the user (possible product defects; the user files tickets)

Already filed (do not re-report):

| Ticket | Finding |
|---|---|

New (ask the user):

- <YYYY-MM-DD> <finding, evidence, where>
