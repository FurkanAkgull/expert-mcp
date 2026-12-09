# Pack: performance (load / stress, page performance)

Rules for load / stress tests (e.g. JMeter, k6, Locust) and page performance checks (e.g. k6 browser,
Lighthouse), added to a project that already has functional tests.

## Profile additions

- Tools and where they live (e.g. `performance/jmeter`, `performance/k6`), tool install paths.
- Profiles: smoke (live, tiny), load and stress (mock or isolated environment only).
- Commands with exit codes: 0 pass, 1 threshold / gate failed, 2 could not run; wrappers must propagate them.

## developer addendum

- Read-only endpoints only on shared environments; never call quota-limited partner APIs.
- One sign-in per account per run; share the token across threads / virtual users (single session).
- Credentials from `.env` only; scripts never write them to results. Results directory is git-ignored.
- Default target is the mock / local server; a live target needs an explicit switch, and heavy profiles
  need a second explicit switch.
- Role comparison: run the same flows per account / role; compare permissions (allowed vs denied) and latency.
- Thresholds are estimates until several live runs exist; keep them in one config place.

## tester addendum

- Live runs: smoke level only (a few virtual users per account for a couple of minutes), serialized with
  the UI / API suites.
- After every live run: grep the results directory for the VALUES of the credentials (never print them);
  0 hits is part of "done".
- Record p95 latency, error %, threshold verdicts and the results folder in History.
- Validate scripts against a mock or a local fake app first; then one live smoke.

## project-manager addendum

- Tool installs that need an OS prompt (UAC, package manager) are the user's step; agents cannot approve them.
- Keep load / stress on the shared environment out of scope until an isolated environment exists.

## Recommended MCP servers (`/mcp-setup`)

- `context7` - current docs of JMeter, k6, Locust, ... (APIs and options change between versions).
- `playwright` - optional, to look at the pages whose performance is measured.
