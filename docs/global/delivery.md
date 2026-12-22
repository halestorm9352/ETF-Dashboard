# Delivery and review guide

[Schedule and decisions](README.md) | [Source map](source-map.md) |
[Session handoff](../../HANDOFF.md)

## Roles and evidence

Justin sets priorities, resolves product and access decisions, and
authorizes publication. Codex carries out three distinct technical passes.
A second pass by the same agent is self-review. Identify any independent
review explicitly and record who performed it.

| Pass | Work | Required record |
| --- | --- | --- |
| Review | Reproduce the issue. Read current code, history and relevant source terms. Decide what evidence would disprove the proposed fix. | Base SHA, scope, exclusions, before metrics, failure examples and acceptance checks. |
| Build | Implement only the agreed scope. Add focused tests and retain existing behavior outside scope. | Files changed, test output, before/after comparison, assumptions and rollback path. |
| Approve | Re-read the final diff against the original criteria. Replay a known edge case and test a failure path independently of the implementation. | Technical verdict, evidence, remaining risks and exact candidate commit. Return blockers to build. |
| Release | After Justin's authorization, check for concurrent ingest commits, push only reviewed work and verify GitHub and Streamlit. | Remote SHA, deployment evidence, data coverage and outstanding follow-up. |

Use `planned`, `in review`, `building`, `blocked`, `approved locally`,
`released` or `verified` in the schedule. Record the last successful
step and next action at every pause. A successful push proves GitHub
received a commit. Verify the deployed app separately.

## Work map

Paths in the first column link to existing code. Proposed European
components are responsibilities to plan after source review.

| Existing area | Milestones | Changes to evaluate | Regression checks |
| --- | --- | --- | --- |
| [Workflow](../../.github/workflows/ingest.yml), [ingest](../../scripts/ingest_filings.py) | 31 | Scheduling, catch-up, visibility of missed runs | Delayed starts, daylight saving, manual dispatch, failure and repeated runs |
| [Store](../../store.py), [app data](../../app_data.py) | 31, 33 | Reliable coverage dates, scoped observations, source isolation | Offline window, overlap deduplication, registry, integrity and migration parity |
| [SEC filings](../../sec_filings.py), [parser](../../sec_parsers.py), [readiness](../../readiness.py) | 33-36 | Preserve US rules. Design separate CBI and CSSF readers and local status rules. | Same input events, identities, dates, tickers, amendments and states as US baseline |
| [Vehicle](../../vehicle_classifier.py), [theme](../../theme_classifier.py) | 33-36, 38 | Explicit class evidence and sourced provider relationships | Mixed umbrellas, look-alike names, renames, missing providers and duplicate venues |
| [App](../../app.py), [exports](../../data_export.py) | 31, 37-38 | Freshness, filters, workbook and public data boundaries | Missing source, empty result, status toggle, one workbook, permitted downloads only |
| [Brief](../../scripts/generate_launch_brief.py) | 31, 39 | As-of date, jurisdiction totals and freshness | Deterministic output, visible-set reconciliation and stale or missing coverage |

## First work package, 31

**Objective.** Restore reliable US ingestion at approximately 07:00 and
16:00 America/New_York. Keep the existing search and manually triggered
workflow available. This is a proposal for the next session.

1. **Recheck.** Inspect Actions job results, including skipped jobs, and
   compare the newest successful ingest bound, latest filing date, brief
   date and live page. Distinguish a quiet filing day from a missed run.
   The last sampled run IDs were `50954559716`, `50886682463`, `50691801480`,
   `50646804537`, `50549314635` and `50506091042`.
2. **Reproduce.** The gate inspects the actual runner hour and can skip a
   delayed start. Compare a timely run, a late run, both DST transitions
   and a manual dispatch. Review [GitHub schedule syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)
   and [delay behavior](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule).
3. **Propose the narrow fix.** Evaluate a native timezone schedule for
   both slots without a second wall-clock gate. Retain concurrency control.
   Expose the store coverage date and distinguish the live top-up from
   the brief and download dates. Propose a warning after 24 hours without
   successful coverage. This threshold remains provisional.
4. **Plan recovery.** Measure the gap using the latest successful bound.
   Check the three-day overlap, recent-submission coverage for busy filers,
   the 30-minute workflow timeout and partial failures. Test on a disposable
   copy. Keep a verified backup and avoid a broad parser reprocess. A manual
   production dispatch can commit automatically and needs release authorization.
5. **Approve locally.** Verify schedule behavior, freshness boundaries, no
   duplicate events, preservation of existing identities, zero unexplained
   lost accessions and SQLite integrity. Rebuild the brief for a fixed date
   and reconcile its totals with the same store snapshot. Record all failures.
6. **Verify after release.** Confirm the ingest job actually ran for both
   scheduled slots. Check attempted and failed filers, successful coverage
   bound, database and JSON on GitHub, and the live brief. Verify behavior
   on a no-new-filings day. Keep operational verification open until observed.

If a release fails, preserve the newest data. Revert the isolated code
change through a reviewed Git commit if necessary. Reconcile newer events
before considering a store restore. Avoid destructive branch resets.

## Verification and continuity

From the repository root in PowerShell, inspect the branch and run the
existing virtual environment. Check the relevant changed modules as well.

```powershell
git status --short --branch
git log -5 --oneline
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
git diff --check
git diff --cached --check
```

Before a code increment, fetch and inspect incoming changes. Fast-forward
a clean branch when possible. If branches diverge, compare scopes before
reconciling. Keep the reviewed commit separate from scheduled data changes.
Review the staged file list, confirm version decisions and record one
focused commit. Any production validation still pending must stay visible.

### Handoff template

Append under the relevant milestone in the handoff. Update the roadmap
status and any decision records affected by the work.

```text
Date and milestone
Status and last completed pass
Base, branch, local commit and remote SHA if published
Scope, exclusions and files changed
Evidence and before/after measurements
Tests run, results and unverified conditions
Decisions made by Justin and outstanding questions
Technical verdict, risks and rollback option
Release authorization and live checks if applicable
Next action and what would unblock it
```
