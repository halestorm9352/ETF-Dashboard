# Irish ETF provider audit, January to June 2026

Source: [Central Bank of Ireland monthly approvals](https://www.centralbank.ie/regulation/industry-market-sectors/funds).
Contains Irish Public Sector Information licensed under a Creative Commons
Attribution 4.0 International (CC BY 4.0) [licence](https://creativecommons.org/licenses/by/4.0/).
These are derived counts, not official market shares. See the
[sample limits](backtest.md). Count one approval row containing the word
ETF in the UCITS sub-fund section. No new-scheme section, class census,
assets, revenue, appointment dates or confirmed launches.

## Depositaries

Direct = 108 records with the depositary on the umbrella row, excluding
February. Extended = 138 including February candidates. Umbrellas are
distinct names in the extended case, not distinct corporate groups.
Only the punctuation variants of JP Morgan SE Dublin Branch are combined.

| Depositary (short label) | Direct | Feb candidate | Extended | Extended % | Umbrellas |
| --- | ---: | ---: | ---: | ---: | ---: |
| BNY Mellon | 27 | 15 | 42 | 30.4 | 10 |
| State Street | 28 | 11 | 39 | 28.3 | 12 |
| Brown Brothers Harriman | 13 | 0 | 13 | 9.4 | 3 |
| HSBC | 12 | 1 | 13 | 9.4 | 4 |
| J.P. Morgan | 11 | 2 | 13 | 9.4 | 5 |
| U.S. Bank Europe | 10 | 1 | 11 | 8.0 | 1 |
| Northern Trust | 2 | 0 | 2 | 1.4 | 2 |
| SEI | 2 | 0 | 2 | 1.4 | 1 |
| BNP Paribas | 1 | 0 | 1 | 0.7 | 1 |
| CACEIS | 1 | 0 | 1 | 0.7 | 1 |
| Citi | 1 | 0 | 1 | 0.7 | 1 |

State Street leads direct observations by one. Including February puts
BNY ahead by three. Together they account for 55/108 direct and 81/138
extended. The evidence supports a leading pair more strongly than a
single winner. February is a sensitivity case, not a correction.

The [February PDF](https://www.centralbank.ie/docs/default-source/regulation/industry-market-sectors/funds/statistics/monthly-list-authorised-funds---february-2026.pdf)
prints depositaries separately on pages 3-4. For pages 1-2 match the
umbrella name and original date once, then require a single line within
0.5 PDF points on the paired page, with a bank label seen directly in
another report. No positional row joins or updates to source records.
The largest February group is iShares II (10); the
[issuer interim report, p. 3](https://www.blackrock.com/gls-download/literature/interim-report/ishares-ii-plc-2026-en-gb-interim-report.pdf#page=3)
also names BNY. That does not independently verify every February row.

## Platform exposure

- Extended: BNY's largest umbrella is iShares II (13/42), State Street's
  is Xtrackers (IE) (12/39). Removing each leader leaves 29 vs 27.
- BBH has 10/13 from Vanguard Funds, all in April. U.S. Bank has all
  11 from HANetf II, while HANetf ICAV accounts for 5 under J.P. Morgan.
  A brand-level join would obscure the distinct umbrella relationships.
- Treat this as product activity on servicing platforms. To score an
  actual win, require dated appointment evidence or independently verified
  predecessor and successor records on the same legal entity.

## UBS and the March change

Derived from [ECB IF Overview 2026](https://www.ecb.europa.eu/stats/financial_corporations/list_of_financial_institutions/html/index.en.html).
All 43 February-March Irish continuing ETF records switching between
populated management-company IDs moved from UBS Fund Management (Ireland)
Limited (IEC39896) to UBS Asset Management (Europe) S.A. (IEC166290).
Fund names were unchanged. One LEI field differed. The
[UBS shareholder notice](https://www.ubs.com/content/news/en/2026/02/13/etf-plc-notice-to-shareholders/_jcr_content/root/contentarea/mainpar/gridcontrol_copy_cop/col_1/linklistnewlook/link.0195356637.file/PS9jb250ZW50L2RhbS9hc3NldHMvbmV3cy8yMDI2LzAyLzEzL2V0Zi1wbGMtbm90aWNlLXRvLXNoYXJlaG9sZGVycy5wZGY%3D/etf-plc-notice-to-shareholders.pdf)
proposed a March 1 merger of those companies. Classify as likely
intra-group succession, not 43 competitive wins. No depositary change
is established. Do not infer the previous manager of an unassigned ID.

March's 82 successor records = 43 switches + 37 continuing ETF records
with previously blank manager + two predecessor records newly ETF-coded.
No March ID was absent in February. March-October counts: 82, 82, 84,
84, 84, 83, 83, 82. Only 79 IDs overlap March and October.
October's 82 trace to 42 January ETFs under the predecessor, 37 January
ETFs without manager, two IDs first observed in May and one in August.
ID continuity is evidence, not a guarantee of legal identity or launch.

## Local replay

From the project root, use the [backtest](backtest.md) dependencies.
Pass each of the six distinct CBI PDFs once, and the ten original ECB
workbooks, extracted outside the repository. Run each option separately:

```powershell
python -m scripts.provider_audit --reports $pdfs
python -m scripts.provider_audit --workbooks $workbooks
```

The arguments are arrays of file paths. Do not mix report revisions.
No source rows are stored. Reported labels are not group-level IDs.
