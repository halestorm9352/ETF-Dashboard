# ETF Dash global roadmap

Planning baseline recorded 2026-12-22. Justin endorsed the direction.
The dates below are proposed review windows in US Eastern time. They do
not schedule jobs or commit to release dates.

**Next action**

Review the [18-month Irish sample](provider-audit.md#extended-irish-sample),
[ECB backtest](backtest.md) and [monthly changes](monthly-changes.md).
See [provider audit](provider-audit.md) for March UBS succession and
Irish depositary rankings, manager concentration, half-year changes and
[relationship verification](provider-audit.md#relationship-history-and-spot-checks). August 2025
Vanguard links recovered. Justin prioritizes the underlying firm when
Carne or Waystone is a third-party ManCo. Verify each role separately;
do not infer who hired whom. Factory Droid approved the release with
notes (see [handoff](../../HANDOFF.md)). Justin authorized publication
of [current coverage](provider-audit.md#current-coverage). Next, review the four remaining HANetf approvals
using the [fund-level controls](provider-audit.md#approval-references),
verify remaining February links
and August classification changes before interpreting gains. No automatic launch alerts.
Keep the register and eRegister drafts unsent. Justin authorized publication
of permitted aggregates for the December 28 sprint. Only derived Irish
monthly-report aggregates enter the app. Keep ECB/register data out.
The [US release](../../HANDOFF.md#increment-31) is live. Check the next
two distinct scheduled slots and a quiet day separately from manual recovery.

## How to resume

1. Read [HANDOFF](../../HANDOFF.md) and check this schedule for the first
   unfinished, unblocked item. Recheck GitHub and the live app against the
   dated evidence below.
2. Consult the [source and field map](source-map.md) before designing a change.
   Use the [delivery guide](delivery.md) for file ownership, backtests,
   approval and the end-of-session record.
3. Keep this page authoritative for priorities, dates and decisions.
   Put completed work and pause details in the handoff. Update the affected
   technical and product docs when behavior ships.

## Product outcome

Help a service provider answer which legal entity is adding an ETF or an
ETF class, what evidence appeared, when it became observable, and which
providers are named. Preserve the existing US search, brief, downloads and
one Excel workbook. A European approval has its own meaning. Measure its
lead time before counting it as a prospective launch signal.

## Dated review baseline

| Check | Evidence on 2026-12-22 |
| --- | --- |
| Release | [GitHub main at review](https://github.com/halestorm9352/ETF-Dashboard/commit/04eef4aa235056aa5cce00c2105f151ac8ff2321) and [Streamlit](https://etfdash.streamlit.app/) agreed on the brief. Push permission and a dry run succeeded. No new deployment was tested. |
| Published store | SQLite integrity OK. 6,801 events, 1,524 accessions, 2025-07-21 through 2026-11-09. Last recorded ingest attempted 45 registrants with zero failures. Event parser versions 12 / 14 / 15 held 4,330 / 5 / 2,466 rows respectively. |
| Freshness | 43 calendar days since the last committed ingest. Six sampled schedules passed the gate job but skipped ingest. Compare [run history](https://github.com/halestorm9352/ETF-Dashboard/actions/workflows/ingest.yml) and the [sample run](https://github.com/halestorm9352/ETF-Dashboard/actions/runs/50954559716). |
| App and brief | November 9 replay produced 193 upcoming, zero initial review. Of those 193, 77 calculated dates fell on or before December 22. Actual listings remain unverified. Live search can fetch a tail. The committed brief and downloads lack that tail. |
| Baseline tests | 137 passing. Module contract 12, parser 15, schema 1, data version `2026-07-20-increment-12-new-fund-scope-v8`. |

## Proposed schedule

Each row is a reviewable milestone. Record actual dates separately in
[HANDOFF](../../HANDOFF.md). If a window slips, revise remaining dates here
with a reason. Never infer completion from the calendar.

| ID | Target window | Status and dependency | Deliverable and exit evidence |
| --- | --- | --- | --- |
| 31 | Dec 23-30, 2026 | Released Dec 22, scheduled verification open | Manual recovery and live search verified. Check scheduled ingest at 07:00 and 16:00 Eastern and quiet-day behavior. |
| 32 | Jan 4-8, 2027 | Released Dec 22 | [Ireland and Luxembourg audit](feasibility.md). Access inquiries prepared; source rights remain open. |
| 33 | Jan 11-15 | Released Dec 22 | Eight synthetic cases and fixed-date US snapshot, workbook and brief parity. |
| 34 | Jan 18-29 | Approved locally Dec 23 for monthly reports only | Local CBI UCITS sub-fund report reader. April and May replayed. Full register and class coverage unresolved. |
| 35 | Feb 1-12 | In review, source backtest complete | Detect Irish additions and changes. Prove a baseline, rename, missing extract and repeated input create no false launches. Quantify usable lead time. |
| 36 | Feb 15-26 | Conditional on 33 and CSSF access | Map Luxembourg fund, compartment and class identifiers. Validate mixed classes and foreign marketing duplicates. Record unavailable fields explicitly. |
| 37 | Mar 1-12 | Depends on validated sources and channel permissions | Add domicile and legal-entity filters to the existing search and workbook. Verify counts by source, correct local statuses and unchanged US results. |
| 38 | Mar 15-19 | Depends on 37 and role evidence | Show verified provider relationships by role and date. Reconcile totals to legal entities without cross-listing duplicates. |
| 39 | Mar 22-26 | Depends on 37-38 | Extend the deterministic brief with jurisdiction coverage dates and separately defined signals. Reconcile every count to the corresponding filtered snapshot. |

January through March targets are in 2027. CSSF access research can begin
during 32. If approval is delayed, keep 36 blocked, continue synthetic
tests and return an Ireland-only release option to Justin. Do not silently
drop a jurisdiction from the agreed scope. If redistribution is restricted,
keep that source out of the public repository, UI, workbook and downloads.

## Decision register

| ID | Question for Justin | Recommendation to evaluate | Needed before |
| --- | --- | --- | --- |
| D1 | Is advance notice or mandate intelligence more important? | Measure both separately. Rank by observed lead time and confirmed provider coverage. | 32 acceptance criteria |
| D2 | Monitor all UCITS or a defined set? | Test a broad universe behind a narrow ETF view, including mixed classes. Check cost and permissions first. | 33 volume design |
| D3 | Which servicing roles should lead? | Start with verified management company and depositary. Add administrator, transfer agent and custodian when independently documented. | 34 field selection |
| D4 | Pursue CSSF eRegister access? | Prepare a request for review in 32. Justin controls outreach and agreements. | Any application or restricted access |
| D5 | Which European results belong in public or private channels? | Evaluate channel by channel. Keep current US downloads available. | Persisting or publishing EU data |

2026-12-22: Justin authorized continuing. Working assumptions for 33
only, not final product or access decisions: prioritize servicing evidence
while measuring actual advance notice separately (D1), include traditional
UCITS siblings to detect mixed classes (D2), distinguish manager and
depositary without inferring other roles (D3). D4 remains draft only.
For D5 use synthetic examples, no actual EU register extracts in any
channel. Confirm these choices for real data before proceeding.

Later Dec 22: Justin approved preparation of CBI and CSSF inquiries
(D4 draft and access research only; no outreach) and the release of 32
and 33. D5 source usage restrictions remain in effect.

## Scope held for later

The US registry remains user-maintained and the date picker remains
current-year. Track historical v12 coverage, initial-form coverage, cold
CSV load time, confirmed listings, conversions, AUM and flows separately.
News remains on hold. See the [existing product backlog](../../README.md#product-roadmap).
