# Regulatory sources and field mapping

[Schedule and decisions](README.md) | [Delivery guide](delivery.md)

Proposed international design, reviewed 2026-12-22. The deployed model is
described in [PROJECT_CONTEXT](../../PROJECT_CONTEXT.md). Only the US
pipeline exists today. This map identifies what to test before changing
storage, parser contracts or public output.

## Source inventory

| Source | What it can establish | What to verify in 32 |
| --- | --- | --- |
| US [EDGAR submissions](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) and [ticker mapping](https://www.sec.gov/files/company_tickers_mf.json) | Filing accession, registrant, series and class. Filing text provides timing evidence. | Keep the original ticker at filing, track subsequent enrichment and measure gaps in initial forms. |
| Ireland [CIS search](https://registers.centralbank.ie/FundSearchpage.aspx) and [register downloads](https://registers.centralbank.ie/downloadspage.aspx) | Scheme and sub-fund references, parent, approval and named providers on sampled records. | Check available formats, permitted automation, class detail, timestamps, frequency, removals and reference stability. |
| Ireland [monthly approvals example](https://www.centralbank.ie/docs/default-source/regulation/industry-market-sectors/funds/statistics/monthly-list-authorised-funds-may-2026.pdf) | Distinct umbrella and sub-fund dates, management company and depositary. | Reconcile against register entries. Record the report release date separately. Use as a retrospective check until lead time is measured. |
| Luxembourg [CSSF entities](https://searchentities.apps.cssf.lu/) and [UCITS identifiers](https://www.cssf.lu/en/ucits-marketing/) | Official entity and fund/compartment identifier references. | Verify actual downloadable columns, access, update times and history. Distinguish domestic approval from inbound marketing. |
| Luxembourg [monthly UCI report](https://www.cssf.lu/en/2026/12/global-situation-of-undertakings-for-collective-investment-at-the-end-of-october-2026/) | Published registrations and withdrawals of undertakings. | Measure publication delay and reconcile at the undertaking level. Do not infer full sub-fund or class coverage. |
| Luxembourg [eRegister by eDesk](https://www.cssf.lu/en/2026/09/eregister-by-edesk-a-new-gateway-to-public-data/) | CSSF describes an API for fund, sub-fund and class identification subject to agreement. | Obtain specifications through the approved process. Dates, ISINs, providers, history, rate limits and redistribution remain unverified. |
| Issuer and exchange evidence | Dated listings, inception, venue, ticker and currency where specifically documented. | Record event type and provenance separately. A future planned listing needs confirmation after the date. |

## Evidence and permissions

For each source record the owner, official URL, date checked, update cadence,
format, coverage, identifiers, request limits, retention, attribution,
permitted uses, outstanding questions and next review date. Distinguish
reading, automated collection, local retention, public display, public Git
history, downloadable files and redistribution of derived summaries.

- Review the [CBI register disclaimer](https://registers.centralbank.ie/DisclaimerPage.aspx).
  It describes attribution, permitted uses and consent conditions. Clarify
  the proposed bulk processing and publication with the information officer
  at `webadmin@centralbank.ie` if needed.
- The [CSSF terms](https://www.cssf.lu/en/terms-of-service-and-privacy-policy/)
  specify prior written consent for reproduction or distribution. API access
  requires an agreement. The published access contact is `itcompliance@cssf.lu`.
  Confirm what an agreement covers for each channel.
- These points are a research checklist. Neither regulator has granted
  project-specific permission in this plan. Use synthetic cases while
  permissions remain unresolved. Keep restricted data outside Git, including
  temporary artifacts, test fixtures, Actions logs and the US SQLite file.
  Hiding a UI panel cannot restrict data already downloadable from GitHub.

## Proposed common fields

Field names below are conceptual. No database migration is implied.

| Concept | US | Ireland | Luxembourg | Rule |
| --- | --- | --- | --- | --- |
| Origin and domicile | SEC / US | CBI / IE | CSSF / LU | Keep regulator, legal domicile and marketing country distinct. |
| Legal umbrella | CIK and filer | Parent reference and legal name | Entity ID and legal name | Keep aliases and dated names. Brand is secondary. |
| Fund | Series ID | Scheme or sub-fund reference | Fund or compartment ID | Standalone schemes may have no parent. Never synthesize an umbrella. |
| Class | Class ID | Official class ID or verified ISIN if available | Official class identifier if available | Preserve leading zeros. Record unresolved class coverage explicitly. |
| Exchange line | Venue, ticker, currency when verified | Same | Same | Child of class. A line on another venue never creates another fund. |
| Event and observation | Accession, event ID and acceptance | Approval or observed register change | Registration or observed register change | Preserve source key, source URL, published date, first seen, observed time and parser version. |
| Timing | Filed, designated or calculated effectiveness | Authorisation, approval | Registration or approval as identified | Keep separate from inception and listing. Retain date precision and missing values. |
| Vehicle | Existing vehicle and ETF share-class rules | Fund or class evidence | Fund or class evidence | Keep unknowns. An umbrella name cannot classify every child. |
| Provider | Explicit sourced relationship | Named manager or depositary where available | Verify fields before use | Store legal entity, role, scope, evidence and dates. Never infer a custodian, administrator or transfer agent from depositary alone. |

## Identity, changes and reporting

1. Preserve existing US identity precedence. For EU records use the source,
   domicile and stable native ID at each level, including parent context
   when IDs are only locally unique. Use a verified ISIN to reconcile a
   class across listings. Queue ambiguous name matches for review.
2. Establish a dated baseline with zero new alerts. Compare successive
   complete, comparable source observations. Ignore unchanged repeats.
   Record corrections, renames, provider changes and new classes separately.
   A missing record or failed source alone cannot establish withdrawal.
3. Derive one current row per reporting identity while retaining history.
   Count distinct funds, ETF class additions and trading lines separately.
   A share class appearing on an existing fund is a distinct competitive
   signal. Preserve existing US dual-vehicle behavior.
4. Preserve all eight [US readiness states](../../readiness.py). For Europe
   distinguish observed application, pending review, official approval,
   announced future listing, confirmed listing and unknown. Only assign a
   state when supported. Amendments and new classes are event types.
   Keep US Rule 485 timing local to US filings.
5. Report per-source freshness, coverage gaps and source links. Show
   approvals without listing evidence separately from announced launches.
   Calculate observed lead time as first confirmed listing date minus
   first public observation date. Preserve negative values, report unknown
   dates separately and avoid treating a backfilled approval as an early alert.

## First backtest

Use the [CBI May 2026 report](https://www.centralbank.ie/docs/default-source/regulation/industry-market-sectors/funds/statistics/monthly-list-authorised-funds-may-2026.pdf)
and [HANetf product record](https://hanetf.com/fr/fund/grny-fundstrat-granny-shots-us-large-cap-etf/)
for Fundstrat Granny Shots US Large Cap UCITS ETF under HANetf II ICAV.

- Approval May 1, inception May 20, exchange listings May 22.
- One ISIN `IE000OQGOX00`, four trading lines, three exchanges and one
  class in the sample. Count once at class level.
- Verify HANetf Management Limited and U.S. Bank Europe DAC in their
  respective roles. The umbrella's earlier authorisation is a separate date.
- The 21-day interval from approval to listing says nothing by itself
  about when an alert could have reached a user.
- Include a mixed-class counterexample. [CBI guidance](https://www.centralbank.ie/news/article/speech-patricia-dunne-director-securities-and-markets-supervision-at-irish-funds-annual-uk-symposium-21-nov-2024)
  allows ETF identification at class level. A sub-fund name scan can miss it.
