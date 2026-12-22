# European register feasibility

Increment 32 | Checked 2026-12-22 | [Decisions](README.md#decision-register) |
[Field map and evidence rules](source-map.md)

**Recommendation for Justin:** pilot Ireland for mandate intelligence.
Measure early warning separately. Pursue Luxembourg specifications in
parallel if approved. Neither source has demonstrated reliable advance
notice. No production feed or redistribution is cleared by this review.

## What can be observed

| Source | Format and scope | Freshness and gaps |
| --- | --- | --- |
| CBI [fund search](https://registers.centralbank.ie/FundSearchpage.aspx) and [downloads](https://registers.centralbank.ie/downloadspage.aspx) | Interactive register for scheme and sub-fund checks. Authorised UCITS download marked PDF. Use native references to check parentage, not the manager's name. | On Dec 22 the UCITS extract was dated Dec 15 (7 days old), the management-company list Nov 13 (39 days old). Separate vintages. Neither age establishes refresh cadence or first publication. No confirmed class inventory, change history or automated interface. |
| CBI [May approvals](https://www.centralbank.ie/docs/default-source/regulation/industry-market-sectors/funds/statistics/monthly-list-authorised-funds-may-2026.pdf) | Monthly PDF. Umbrella authorisation, sub-fund approval, manager and depositary appear in grouped rows. Preserve scope when reading across rows. | Retrospective check. Exact release timestamp unknown. Do not infer appointment dates, administrator, custodian or transfer agent. |
| CSSF [entity search](https://searchentities.apps.cssf.lu/) and [identifier reference](https://www.cssf.lu/en/Document/identifiers-of-luxembourg-based-ucits-compartments-or-share-classes/) | Public lookup and French reference for domestic UCITS, compartments and classes. The landing page did not expose a verifiable file schema in this check. | No confirmed cadence, history, provider columns, stable join keys or first-public timestamps. Distinguish domicile from [marketing notifications](https://www.cssf.lu/en/ucits-marketing/). |
| CSSF [October UCI release](https://www.cssf.lu/en/2026/12/global-situation-of-undertakings-for-collective-investment-at-the-end-of-october-2026/) | Monthly web report. Use undertaking-level changes for reconciliation, not a class feed. | Published Dec 2, 32 days after Oct 31. One measured reporting delay, not a measure of register lag or a promised schedule. |
| CSSF [eRegister](https://www.cssf.lu/en/2026/09/eregister-by-edesk-a-new-gateway-to-public-data/) | API for fund, sub-fund and class identification. Specifications follow a signed agreement. | Refresh timing, dates, ISINs, provider roles, corrections, quotas, payload format and historical access unconfirmed. No agreement requested. |

## Backtest and failure cases

The May CBI report separates the umbrella's 2024 authorisation from
the May 1, 2026 sub-fund approval and identifies both service roles
in the [first backtest](source-map.md#first-backtest). The
[issuer](https://hanetf.com/fr/fund/grny-fundstrat-granny-shots-us-large-cap-etf/)
records May 20 inception and May 22 listings. Two London currencies plus
Milan and Xetra yield four lines, three venues and one observed class.
The 21 days between approval and listing cannot be scored as lead time.
Even a May 31 observation would have been nine days late. The actual
first public date is unknown. A direct historical register match and
native ID stability remain unverified.

For a permitted pilot, timestamp each complete observation in UTC.
Keep source as-of, publication, first observation and first confirmed
listing distinct. Report the share of matched listings seen beforehand,
median signed days including late detections, unmatched counts and
missing dates. Separately measure the fraction of eligible funds with
each explicitly sourced provider role. Never count the baseline as new.

Reject a design that counts a foreign marketing notification as a
domestic launch, inherits ETF status from an umbrella, or reports an
absence from a partial extract as withdrawal. A mixed fund with an ETF
class but no ETF in the fund name tests missed signals
([CBI class guidance](https://www.centralbank.ie/news/article/speech-patricia-dunne-director-securities-and-markets-supervision-at-irish-funds-annual-uk-symposium-21-nov-2024)).
Until permissions are settled use synthetic examples only.

## Access and reuse

Project safeguards pending clarification, not a legal determination.
The [CBI register notice](https://registers.centralbank.ie/DisclaimerPage.aspx)
describes consent and limited attributed, undistorted reuse. The
[CSSF website terms](https://www.cssf.lu/en/terms-of-service-and-privacy-policy/)
distinguish consultation and saving from reproduction or distribution.
Confirm separate terms for reports, issuer evidence and API outputs.

| Channel | Ireland | Luxembourg |
| --- | --- | --- |
| Manual consultation | Cite official source, open separately | Consult official pages directly |
| Scheduled collection | Confirm endpoint, frequency and limits first | Agreement and technical review first |
| Private history and backups | Clarify adapted records, retention and deletion | Check API retention and derived-data terms |
| Public app and aggregate brief | Confirm display, attribution and summaries separately | Obtain written clearance for each use |
| Excel, CSV, JSON and SQLite | Withhold pending export permission | Withhold pending redistribution permission |
| Public Git, fixtures and CI logs | No register extracts | No register extracts |

Keep European data separate from the downloadable US database. Ask
CBI via the register notice contact about an authorised machine-readable
source, timestamps, archive rights and each proposed channel. Recheck at
the Jan 4-8 review and before any collection or release.

## Alternative reference source, 2026-12-22

CBI's [general reuse policy](https://www.centralbank.ie/fns/re-use-of-public-sector-information)
links a [public-sector information licence](https://www.centralbank.ie/docs/default-source/ftr/ftr-1-3-licence.pdf)
which permits broad reuse of covered information with conditions. The
register has its own notice, so confirm which terms apply to each specific
dataset rather than treating the general licence as blanket permission.

CBI also [directs users to the ECB investment-fund list](https://www.centralbank.ie/statistics/statistical-reporting-requirements/classification-of-entities-by-institutional-sector).
The [ECB list and historical downloads](https://www.ecb.europa.eu/stats/financial_corporations/list_of_financial_institutions/html/index.en.html)
describe monthly publication and show a Dec 16 update to the 2026 archive.
The linked [attribute definitions](https://www.ecb.europa.eu/stats/pdf/money/ecb.ifn_definitionsofattributesontheIFslisten.en.pdf)
include residence, fund ID, LEI, ETF type, UCITS and sub-fund indicators,
manager ID/name/LEI and NAV size band/date. These are documented fields,
not verified completeness of the actual archive. The current definitions
do not establish depositary, administrator, individual share-class ISIN
coverage, parent links or approval dates. The list is statistical, not a
pending regulatory application feed.

Potential use: independent monthly fund and manager reconciliation for
both countries, not a standalone launch pipeline. Inspect the actual
archive and reconcile to local IDs before relying on it. Review
[ECB statistical reuse conditions](https://www.ecb.europa.eu/stats/ecb_statistics/governance_and_quality_framework/html/usage_policy.en.html)
and [website copyright](https://www.ecb.europa.eu/services/using-our-site/disclaimer/html/index.en.html)
with the proposed derived fields and source attribution. No archive has
been collected or parsed in this follow-up. Keep the CBI and CSSF tracks.

## CBI request for review only

Unsent. Proposed recipient: webadmin@centralbank.ie. Justin authorized
preparing the draft on Dec 22, not sending or agreeing to terms.

> Subject: UCITS register and authorised-fund data reuse inquiry
>
> Hello,
>
> I am developing ETF Dash, a fund registration research dashboard.
> I would like to monitor Irish UCITS and ETF share-class authorisations
> and the legal entities and service providers associated with them.
>
> Is there an official machine-readable download or API for the register
> of authorised UCITS, including historical snapshots and changes? Ideally
> it would include umbrella, sub-fund and class identifiers, ISINs,
> authorisation and publication dates, management companies and
> depositaries. If other service-provider roles are available, please
> let me know. What refresh schedule and automated request limits apply?
>
> Could you clarify whether the public-sector information licence linked
> on your main website applies to the register and monthly authorised-fund
> reports? In particular, I would like to distinguish internal historical
> storage and analysis from public display, derived aggregate counts,
> spreadsheet exports and redistribution of selected fields in a public
> database or repository. Please advise on any attribution, retention,
> access and consent requirements for these uses.
>
> Thank you for your guidance.

## CSSF request for review only

Unsent. Proposed recipient: itcompliance@cssf.lu. Justin authorized
preparation for review on Dec 22. Justin still decides whether to send
and who would apply. Do not send credentials or sign terms.

> Subject: eRegister fund identification API access and permitted uses
>
> We are assessing coverage of Luxembourg-domiciled UCITS and ETF share
> classes for a fund research dashboard. Could you provide the application
> process, eligibility, fees and agreement for review? We would like to
> understand entity, compartment and class identifiers, ISIN coverage,
> provider roles, effective and publication dates, refresh frequency,
> corrections, historical availability and query limits.
>
> Please distinguish permission for automated retrieval, private storage
> and backups, public display, derived aggregate summaries, spreadsheet
> exports and redistribution through a public repository. What attribution,
> retention and deletion conditions apply to each?
