---
name: triage
description: Triage a failing test run, build or check. Classifies every failure as test-side, environment, product defect or flaky, with evidence, and turns the result into task rows and findings. Use after a run with failures, or for "why did it fail", "go through the run", "sort out the failures", "/triage <log or report path>".
argument-hint: "[log or report path]"
metadata:
  kit: expertmcp
---

# Triage

Input: `$ARGUMENTS` (log or report path), or the latest run named in PLAN / STATUS.

1. **Collect** per failure: id, the error line, the first relevant stack frame, the artifacts
   (screenshot, page source, current URL, response body, timing). Grep logs; do not read them whole.
2. **Known first**: compare with PLAN "Useful facts" (known flaky and environment signatures) and
   "Findings" (already reported). Known -> label it; do not re-analyse.
3. **Classify** with evidence:

   | Class | Typical evidence |
   |---|---|
   | TEST-SIDE | selector or label changed by a release; timing race; wrong data assumption (first row, order, empty data); state leaked from an earlier test; test bug |
   | ENVIRONMENT | server unreachable, 5xx bursts, timeouts; 429 rate limit; session revoked by a parallel sign-in; VPN / DNS; build not deployed |
   | PRODUCT | reproducible in isolation or by hand, contradicts the expected result in the source requirement, not explained by the rows above |
   | FLAKY | passes on an isolated re-run, fails in the full run; record its signature |

4. **Prove before blaming the product**: re-run the single test in isolation (one runner on live
   resources at a time), read the requirement's expected result, check that the build under test
   really contains the change.
5. **Output** a table `id | class | evidence (one line) | action`. Actions: TEST-SIDE -> new `T-V` row
   (file and fix idea); PRODUCT -> PLAN "Findings for the user", expected-fail marker after the user
   agrees; ENVIRONMENT -> note and re-run later; FLAKY -> signature in "Useful facts" plus a `T-V` row if
   it is worth fixing.
6. **Record** one History line: date, run, totals (passed / failed / skipped / xfail), count per class.

Never "fix" by raising timeouts across the board or by touching protected patterns.
