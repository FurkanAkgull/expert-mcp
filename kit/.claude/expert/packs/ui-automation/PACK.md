# Pack: UI test automation

Rules for browser UI test automation (Selenium, Playwright, Cypress, ...), including suites that share
one ordered browser session and suites driven by release test documents. Adapt names and paths to the
project; keep the principles.

## Profile additions

- Central layers: the locator registry (all selectors, accessed by name, each with ordered fallback
  strategies); page objects / shared helpers module.
- Commands: single test, one marker / suite, full run, collection parity
  (`--collect-only` count before vs after a change), registry unit tests if any.
- Environments: the app URL; test accounts (an unrestricted one and a restricted one); single session
  per account; sign-in rate limit.

## developer addendum

- Page Object Model: tests call page methods / helpers; no raw driver calls or selectors in test bodies.
- Every selector lives in the locator registry. Prefer stable hooks: `data-testid`, `aria-label`,
  role + text, stable class names of the app (not generated ones). Avoid positional `[N]` XPaths.
  When a selector breaks, add the new strategy first and keep the old one as a fallback.
- New waits are explicit (wait_until / WebDriverWait / auto-waiting locators). Keep the min element
  wait x retries x 2 well below the per-test timeout, or a slow element is killed by the test timeout
  instead of failing cleanly.
- Shared ordered session: insert a new test where its page is already open; never add teardowns that
  close what the next test relies on (e.g. an intentionally open dropdown); dismiss leftover dialogs.
- Content assertions: DATA -> pass, EMPTY but healthy -> skip with reason, BROKEN -> fail; assert
  structure (rows / series / points >= 1), never exact values; a present container is not proof.
- Scenario tests are named after their source (e.g. `test_<area>_<scenario id>_<what>`); one module per
  issue or area; register each module wherever tests are collected (re-export file, markers, config).
- Data-dependent tests open a known data-rich record by key, not the first row: a new empty record that
  sorts first can break or skip a whole group of tests.
- Role tests: gate on the session's actual permissions (e.g. the permission list returned at sign-in),
  not on a hard-coded role name.
- UI-vs-API checks reuse the browser's token; a separate sign-in with the same account revokes the
  browser session on single-session apps.
- Headless runs: set the window size explicitly (e.g. 1920x1080); a small default window can hide menus.

## tester addendum

- On failure keep screenshot + page source + current URL. A failure whose current URL is the bare root
  URL in the middle of a flow = the app bounced (session or routing reset): not a locator defect.
- Typical flaky signatures: an overlay or open dropdown intercepts a click; async data not yet rendered;
  positional selectors whose count varies; a test leaving state for the next one. Fix at the source
  (ensure the state before acting, dismiss the overlay, retry the click via the helper), not with longer waits.
- The full suite of one shared session can be non-deterministic: a different handful of tests failing
  each run points to state leaks between tests, not to timeouts.
- Before re-verifying tickets the developers call "fixed" or "deployed": run `/deploy-check`.
- Manual browser checks (e.g. Claude in Chrome): never click things that open alert / confirm dialogs;
  close the browser tab before an automated run on a single-session app.

## project-manager addendum

- Task sections: T-P shared helpers (e.g. file download readers, cleanup helpers, a second browser
  session), T-V verification / maintenance, T-N new issues (one module per issue), T-M manual items to
  automate, T-G gaps in existing tests, T-C manual browser checks.
- STATUS map: every scenario of the release document -> test name, or MANUAL / BLOCKED + reason.
- Typical "Not to do" categories: mobile app only; no test steps; no suitable data; needs device
  traffic; needs an external receiver (webhook, e-mail); not possible (would need a source change or a
  real deploy); for the user, not the agent.
- A release delivers new builds often: record the build id / time with every run in History.

## Skills

- `locator-maintainer` - repair or add a selector in the registry only (with `suggest_selectors.py`).
- `deploy-check` - check whether a reported fix is really on the test environment before re-testing.

## Recommended MCP servers (`/mcp-setup`)

- `playwright` - explore the UI, find stable selectors, check a flow by hand without writing a test.
- `claude-in-chrome` (built-in) - checks in the user's real Chrome with their sign-ins, console / network logs.
- `context7` - current docs of the test framework (Selenium, Playwright, Cypress, pytest, ...).
- Connector `Gmail` when the product sends e-mails that a scenario must check (read only).
