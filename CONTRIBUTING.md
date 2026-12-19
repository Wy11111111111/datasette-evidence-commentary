# Working in this repository

This is a small team project with an explicit collaboration requirement. The
rules below are how we keep the work reviewable and the written logs truthful.

## Ways of working

- **One shared repository** on `github.coventry.ac.uk`; the supervisor is added
  as a collaborator.
- **Rotating pairs.** For each work block, pair A owns one stream and pair B the
  other. The next block rotates partners. Record the actual pairings in the
  meeting minute. Do not claim someone participated if they did not.
- **Daily student-led stand-up.** Each person gives: done since last stand-up,
  next task, blockers. Keep it short; record it in the meeting/work log.
- **Weekly 90-minute supervision.** One shared minute file per session from the
  real meeting, decisions and actions. The supervisor's 15 Dec session is in
  [docs/meetings/2026-12-15-supervision.md](docs/meetings/2026-12-15-supervision.md).
- **Personal logs.** Each member updates their own file under
  [docs/work-logs/](docs/work-logs/) with real work, links, blockers and time.
- **Weekly board update.** Use
  [docs/weekly-update-template.md](docs/weekly-update-template.md).

## Branch and PR flow

1. Pick or create a small issue. Claim it in stand-up.
2. Branch from current `main`: `feature/<short-topic>` or `fix/<short-topic>`.
3. Make a coherent change with tests/docs. Commit under your own Git identity.
4. Push the branch and open a pull request using
   [the template](.github/PULL_REQUEST_TEMPLATE.md).
5. A partner reviews it. Review the code, tests, trust implications and evidence,
   not just style. The author responds to comments and re-requests review.
6. The reviewer approves only after the required test command passes. Merge to
   `main`; delete the branch. Never force-push shared branches or commit secrets.

Recommended CODEOWNERS/pairing: do not make one person the only reviewer for their
own stream. Reviewer assignments should rotate each work block and be visible in
the minute.

## Before opening a PR

```powershell
.\.venv\Scripts\python.exe -m pytest -p no:cacheprovider -p no:tmpdir -q
.\.venv\Scripts\python.exe scripts\seed_demo.py
```

Run a browser/model check if your change touches `render.py`, `commentary.js`,
`model.py` or routes. State clearly if no live model was used.

## Changes that need explicit discussion

- Any code path that can write to a source database.
- Sending any new field to a model, especially raw row data or raw numeric
  values.
- Changing allow-list/endpoint behaviour, response limits, validation, CSRF or
  permissions.
- Changing the evidence JSON schema or a statistic definition/label.
- Changing what an export contains or when approval is required.

Include the trust impact in the PR and update tests/definitions at the same
time. A passing test suite does not replace human review of these changes.

## Commit and privacy hygiene

- Use real names/emails configured locally for this repository only; do not
  commit access tokens, `.env` files, private student data or real survey data
  without approval.
- The demo DB is synthetic. The evaluation cases are synthetic.
- Do not add personal AI subscriptions or payment details to the project.
- Write logs and minutes contemporaneously; never backfill or fabricate.
