# Pack: API testing

Rules for REST / HTTP API test suites that run against a shared test environment.

## Profile additions

- Central layers: the API client / session fixture; the static test ids file (resolved vars).
- Commands: full API run, one test (`-k`), collection check, static ids refresh tool.
- Environments: base URL, accounts (`.env` key names), database access for id refresh (if any), rate limits,
  daily quotas of partner / integration APIs.

## developer addendum

- Base URL and credentials only from `.env`; no defaults in code.
- Read-only by default. Endpoints that create / update / delete / upload / import / send mail get the
  `mutating` marker and are skipped unless an opt-in flag is set (e.g. `ALLOW_MUTATING=1`); flow:
  create -> verify -> delete or restore in `finally`.
- Static ids (record ids used by tests) come from a refresh tool that resolves them from the DB or the API
  and writes a resolved vars file; refresh after an environment or DB change instead of hard-coding ids.
- Assert status code + schema / key fields + business invariants; never exact volatile values.
- A test that needs its own state creates it. Do not share a stateful record between tests: one test
  that changes its state can break every test that relies on it.
- Partner / integration APIs with daily quotas are never part of the default run.

## tester addendum

- 401 right after another sign-in with the same account = single-session behaviour; verify before
  calling it a defect. 429 = rate limit: wait, do not loop.
- 404 on an endpoint after a release: ask the developers whether it was removed; until confirmed keep the
  test as expected-fail with the reason, then drop or rewrite it.
- Sporadic timeouts / 5xx on a shared server: re-run once in isolation before blaming code.
- Run the API suite alone when it signs in with the same account as the UI suite (global sign-out).

## project-manager addendum

- UI-vs-API consistency tests (same number on screen and in the API) are valuable T-G rows.
- Record the static ids refresh (date, how many resolved / unresolved) in History.

## Recommended MCP servers (`/mcp-setup`)

- `context7` - current docs of the HTTP client / test framework.
- `github` - when the API's issues and pull requests live on GitHub (outward actions only after asking).
