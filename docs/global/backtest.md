# Ireland and Luxembourg public-file backtest

2026-12-23. Local research only. The figures below are our calculations,
not official published totals. No European extracts in Git or US downloads.

## CBI monthly reports

Source: [Central Bank of Ireland, Collective Investment Scheme Monthly Statistics](https://www.centralbank.ie/regulation/industry-market-sectors/funds).
Contains Irish Public Sector Information licensed under a Creative Commons
Attribution 4.0 International (CC BY 4.0) [licence](https://creativecommons.org/licenses/by/4.0/).
Extracted and grouped by report month. Use the links in the index: filenames
change and March's title omits "List". June was the latest listed 2026
approval report observed. Later months are missing coverage, not zeros.

| 2026 | Index date | Sub-fund rows | Umbrella names | ETF word | Date flags | Missing depositary |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Jan | Apr 9 | 17 | 13 | 9 | 1 | 0 |
| Feb | Apr 9 | 64 | 23 | 30 | 3 | 64 |
| Mar | Jun 26 | 49 | 36 | 22 | 1 | 0 |
| Apr | Jul 28 | 63 | 27 | 33 | 1 | 1 |
| May | Oct 13 | 42 | 28 | 19 | 1 | 0 |
| Jun | Oct 13 | 45 | 28 | 25 | 8 | 0 |

280 rows, 138 standalone ETF name matches, 15 date flags (nine among
matches). Distinct umbrella-name/sub-fund-name pairs equal row counts
within each report. This does not establish cross-month identity. Only
the UCITS sub-fund section is included, not newly authorised schemes.
Index dates are 40-135 days after month-end and may reflect revisions.
Do not interpret them as first-public dates or evidence of advance notice.

279 rows have a manager and 215 have a depositary on the parent line.
These are first-line values, not validated mandates. February puts
depositaries on separate pages. No positional join. Retain missing or
malformed dates and flag inconsistent chronology. June's eight flags
trace to a malformed parent month and a parent dated after its children.
Never repair those dates by guessing. Verify separately before use.

## ECB investment fund workbooks

Source: [ECB statistics, IFs Overview 2026](https://www.ecb.europa.eu/stats/financial_corporations/list_of_financial_institutions/html/index.en.html)
dated Dec 16. Ten monthly workbooks, January to October. Filter by
country of residence. IDs were unique within each country-month.
The ETF counts include all records with the affirmative fund type,
regardless of UCITS status. The negative category also contains "ETF".
Do not use a substring test. UCITS columns count the ETF subset marked
UCITS compliant.

| 2026 | IE funds | IE ETF | IE UCITS ETF | LU funds | LU ETF | LU UCITS ETF |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Jan | 9,474 | 1,816 | 1,634 | 24,402 | 489 | 487 |
| Feb | 9,381 | 1,828 | 1,630 | 24,395 | 489 | 487 |
| Mar | 9,461 | 1,916 | 1,639 | 24,862 | 540 | 538 |
| Apr | 9,528 | 1,952 | 1,641 | 24,832 | 532 | 530 |
| May | 9,525 | 1,962 | 1,632 | 24,927 | 536 | 534 |
| Jun | 9,609 | 2,000 | 1,632 | 25,160 | 535 | 533 |
| Jul | 9,675 | 2,027 | 1,632 | 25,566 | 535 | 533 |
| Aug | 9,750 | 1,972 | 1,893 | 25,726 | 535 | 533 |
| Sep | 9,836 | 2,041 | 1,893 | 25,743 | 535 | 533 |
| Oct | 9,889 | 2,063 | 1,883 | 25,919 | 554 | 552 |

October ETF field coverage (nonempty only):

| Attribute | IE | LU |
| --- | ---: | ---: |
| Fund LEI | 1,538 | 554 |
| Manager name | 1,643 | 548 |
| Manager ID | 1,643 | 548 |
| Manager LEI | 1,314 | 523 |
| NAV band | 1,470 | 550 |
| No standalone ETF in name | 20 | 321 |

The 19 columns also include policy, sub-fund indicator and NAV reference
date, not parent ID, approval date, depositary, class ISIN, listing,
exact AUM or net flows. A further 33 IE and 17 LU names contain ETF
without an affirmative type. Missing fund type across all records:
124 IE and 66 LU. Do not infer class status from these disagreements.

Investigate July-August in Ireland at the ID level before alerts: ETF
count fell 55 while the UCITS ETF subset rose 261. Net changes alone
cannot distinguish additions, exits, classification changes or corrections.

## Cross-source check

Against October IE records, case-folding and collapsing whitespace only,
132 of 138 ETF-word rows had exactly one fund-name match. All 132 were
ECB ETF-coded. Of these, 114 also matched management company name. Six
had no match, none had multiple candidates. January through June matched
9/9, 27/30, 22/22, 32/33, 18/19 and 24/25 respectively. No fuzzy joins.
The 18 without manager confirmation may include missing names, spelling
differences or changes. This is retrospective overlap in a name-selected
sample, not evidence of listing, advance notice or stable identifiers.

## Reproduction

Use local, separately obtained source files outside the repository. For
the PDF reader install pdfplumber 0.11.9 in a research environment.
The workbook script uses the existing openpyxl dependency. Both are
offline and print derived counts. The brief and app do not call them.

```powershell
python scripts/irish_approvals.py PATH_TO_MONTHLY_PDF
python scripts/ecb_fund_audit.py PATH_TO_EXTRACTED_XLSX
python scripts/ecb_fund_audit.py OCTOBER_XLSX --irish-pdf JAN_PDF --irish-pdf FEB_PDF
```
