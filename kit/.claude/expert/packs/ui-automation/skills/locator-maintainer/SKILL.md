---
name: locator-maintainer
description: Diagnose and fix broken UI selectors after a UI change. Use when a UI test fails with a locator-not-found / timeout / no-such-element error, when XPath or CSS selectors stop matching, or when asked to update, repair or add a locator. Edits ONLY the locator registry named in the profile (Central layers), never the test bodies.
argument-hint: "[failing test id or locator name]"
metadata:
  kit: expertmcp
---

# Locator maintainer

The registry path comes from `.claude/expert/profile.md` (Layout and conventions -> Central layers).

## Rules

1. Edit only the locator registry files. Never change test bodies, assertions or protected patterns.
2. Prefer ADDING a new strategy and keeping the old one as a fallback; replace the primary only when it
   is fully invalid.
3. Prove a candidate before applying it (step 4). If more than one candidate is plausible, ask the user.

## Workflow

1. **Read the error**: element name, page, the strategies tried, the current URL. If the URL is the bare
   root in the middle of a flow, the app bounced: not a locator problem (see `/triage`). Find the locator
   by name in the registry.
2. **Get the current DOM**: the page source / screenshot saved on failure, or the live page (browser
   tools: read the page, find the element).
3. **Generate candidates**:
   ```bash
   python .claude/skills/locator-maintainer/suggest_selectors.py <page_source.html> --text "<visible text or label>"
   ```
   It ranks XPath / CSS candidates by stability (id > aria-label / name / placeholder / title > role + text
   > text > classes) and shows how many elements of the whole page each one matches.
4. **Verify**: the candidate matches exactly ONE, correct element (`UNIQUE` in the script output, or
   checked on the live page).
5. **Update the registry**: add the new strategy first, keep the old one as a fallback.
6. **Regression check**: no test file changed (`git diff --stat`); the collection count is unchanged;
   the registry's unit tests (if any) pass; run the affected test once if a live run is allowed now.
7. **Report**: locator name, old -> new selector, why it broke, verification result.
