---
name: deploy-check
description: Check whether a fix the developers call "deployed" is really on the test environment, before spending browser runs on re-verification. Use when tickets are reported fixed or deployed, or when re-testing after a new build ("is the fix deployed", "did the fix land", "is there a new build").
argument-hint: "[strings / ticket ids to look for]"
metadata:
  kit: expertmcp
---

# Deploy check (no sign-in needed)

It does not sign in, so it never collides with a running suite on a single-session app.

1. **Build time**: `curl -skI <app base URL>/` -> `Last-Modified` and `ETag` of the index page = the
   frontend build time. Compare with the last build recorded in STATUS History.
2. **Bundle content**: fetch the index page, take the main bundle (`/assets/index-*.js` or equivalent)
   and the lazy chunks it lists; grep them for evidence of each fix: new UI strings or i18n keys, CSS
   values, column or filter flags, renamed labels. English strings are usually inlined in the bundle.
   Backend fixes: use a version / health endpoint or a harmless read-only API call if one exists.
3. **Verdict per ticket**: IN BUILD (evidence) / NOT IN BUILD / UNCLEAR (verify at runtime).
4. **Record** in STATUS History: date, build time / ETag / bundle name, verdict per ticket. NOT IN BUILD ->
   the related PLAN rows say "blocked: waiting for build"; do not run browser checks for them.
5. Report the verdicts in a few lines; propose re-verification only for IN BUILD and UNCLEAR.
