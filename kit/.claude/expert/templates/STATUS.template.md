# <Scope> status

Source: <requirements / test document / tickets>. Naming: <e.g. `test_<area>_<scenario id>_<what>`>.

Status values:
- DONE / AUTOMATED - implemented or automated, runs by default
- MUTATING - changes live data; opt-in (<marker / flag>)
- MANUAL - cannot be automated here; reason given
- BLOCKED - waiting for data, access, a build or a decision; reason given
- PRODUCT BUG - expected-fail with a reference to the finding / ticket

## Map

| Item | Sub-item | Implementation / test | Status | Notes |
|---|---|---|---|---|

## Findings reported (with ticket ids)

| Ticket | Item | Finding | Recheck |
|---|---|---|---|

## History (append-only, newest last)

<!-- One line per finished task, run or decision:
- YYYY-MM-DD T-xx DONE (<role>): <what>; <files/tests>; <verification result>
- YYYY-MM-DD run <command>: <passed / failed / skipped / xfail>; <triage summary>
-->
