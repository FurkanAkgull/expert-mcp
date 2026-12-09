# Packs

Optional, work-type specific additions. Inactive until the PM enables one at `/kickoff`:
1. read `<pack>/PACK.md`,
2. copy `<pack>/skills/*` (if any) to `.claude/skills/`,
3. merge the role addenda, adapted to the project, into the agents' PROJECT blocks,
4. list the pack under profile "Packs enabled".

| Pack | For | Skills |
|---|---|---|
| `ui-automation` | browser UI test automation (Selenium, Playwright, Cypress, ...) | `locator-maintainer`, `deploy-check` |
| `api-testing` | REST / HTTP API test suites | - |
| `performance` | load / stress and page performance (JMeter, k6, Locust, ...) | - |
| `software-dev` | feature work and bug fixing in an application codebase | - |

Several packs can be combined (e.g. UI + API test automation of one product).

Copied pack skills carry `metadata: kit: expertmcp` and are refreshed by `install -Update`, so do not
edit them in the project: they read project paths from the profile, and project-specific notes belong
in the agents' PROJECT blocks.
