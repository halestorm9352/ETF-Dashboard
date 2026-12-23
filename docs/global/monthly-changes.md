# ECB monthly changes and management company shares

Source: [ECB statistics, investment fund overview 2026](https://www.ecb.europa.eu/stats/financial_corporations/list_of_financial_institutions/html/index.en.html).
Derived analysis for Ireland and Luxembourg, January through October.
See the [initial coverage audit](backtest.md) for the fields and exclusions.

## Reading the results

January establishes the baseline. Match on country of residence and
domestic fund ID across the full workbook, including non-ETF records.
Count the affirmative ECB ETF type only. This includes non-UCITS ETFs.

- Entered: ETF now, ID absent in the prior domestic population. A returning
  ID counts again. Disappeared: formerly ETF, ID absent now.
- In/out: same ID present in both populations, but ETF classification
  changed. This includes transitions to or from missing type.
- Reconcile each month: entered minus disappeared plus in minus out
  equals the change in the ETF population. Neither absence nor a type
  change proves an actual listing, closure or conversion.
- For continuing ETFs, compare reported names, UCITS status, fund LEIs
  and manager IDs. A changed nonempty ID is a review candidate. Count
  missing-to-known and known-to-missing separately. Changes to names
  include spelling and formatting. LEI conflicts need manual resolution.
- Group by management company ID in each fund domicile, not corporate
  group or sponsor. Display name is a sample label for that ID. All-share
  uses every ETF record as denominator. Known-share excludes missing
  manager IDs. Neither measures assets, servicing revenue, depositary or
  custody mandates. Compare shares alongside coverage and ID stability.

## Monthly reconciliation

Unknown counts ETF records without manager IDs. Managers counts distinct
nonempty IDs. In and Out are changes in classification, not flows.

| Month | Home | ETFs | Unknown | Managers | Entered | Disappeared | In | Out | Net |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 01 | IE | 1816 | 421 | 25 | - | - | - | - | - |
| 01 | LU | 489 | 1 | 14 | - | - | - | - | - |
| 02 | IE | 1828 | 419 | 25 | 30 | 18 | 0 | 0 | 12 |
| 02 | LU | 489 | 1 | 14 | 0 | 1 | 1 | 0 | 0 |
| 03 | IE | 1916 | 386 | 27 | 22 | 0 | 66 | 0 | 88 |
| 03 | LU | 540 | 1 | 19 | 0 | 0 | 51 | 0 | 51 |
| 04 | IE | 1952 | 388 | 29 | 34 | 0 | 2 | 0 | 36 |
| 04 | LU | 532 | 1 | 18 | 0 | 8 | 0 | 0 | -8 |
| 05 | IE | 1962 | 384 | 28 | 19 | 9 | 0 | 0 | 10 |
| 05 | LU | 536 | 1 | 19 | 0 | 1 | 5 | 0 | 4 |
| 06 | IE | 2000 | 388 | 28 | 39 | 1 | 0 | 0 | 38 |
| 06 | LU | 535 | 1 | 19 | 0 | 1 | 0 | 0 | -1 |
| 07 | IE | 2027 | 404 | 28 | 27 | 0 | 0 | 0 | 27 |
| 07 | LU | 535 | 1 | 19 | 0 | 0 | 0 | 0 | 0 |
| 08 | IE | 1972 | 399 | 24 | 12 | 0 | 0 | 67 | -55 |
| 08 | LU | 535 | 1 | 19 | 0 | 0 | 0 | 0 | 0 |
| 09 | IE | 2041 | 421 | 26 | 68 | 0 | 1 | 0 | 69 |
| 09 | LU | 535 | 1 | 19 | 1 | 1 | 0 | 0 | 0 |
| 10 | IE | 2063 | 420 | 26 | 37 | 15 | 0 | 0 | 22 |
| 10 | LU | 554 | 6 | 20 | 0 | 3 | 22 | 0 | 19 |

- IE: 288 entered, 43 disappeared, 69 retyped in and 67 out, net +247.
  All 67 out were in August. That month 271 continuing ETF records
  changed UCITS field value. Do not infer closures from this movement.
- LU: one entered, 15 disappeared, 79 retyped in, none out, net +65.
  Of the 79 changes into ETF, 51 were March and 22 October.
- Across continuing IE ETF records, 43 manager IDs changed (all March),
  48 were filled and eight lost. LU had zero of each. Name changes:
  IE 165, LU 27. One continuing Irish ID had conflicting reported fund
  LEIs in February. These are record changes, not verified mandates.

## October management companies

Top eight per domicile, labels shortened. January counts follow the
same ID, not predecessor entities. A zero does not prove market entry.
Manager ID coverage: 1,643/2,063 IE (79.6%), 548/554 LU (98.9%).

| Home | Management company | Jan | Oct | All % | Known % |
| --- | --- | ---: | ---: | ---: | ---: |
| IE | BlackRock Asset Management Ireland | 432 | 479 | 23.22 | 29.15 |
| IE | Invesco Investment Management | 181 | 186 | 9.02 | 11.32 |
| IE | DWS Investment | 116 | 133 | 6.45 | 8.09 |
| IE | State Street Global Advisors Europe | 124 | 126 | 6.11 | 7.67 |
| IE | UBS Asset Management (Europe) | 0 | 82 | 3.97 | 4.99 |
| IE | Waystone Management Company (IE) | 49 | 81 | 3.93 | 4.93 |
| IE | Amundi Ireland | 50 | 79 | 3.83 | 4.81 |
| IE | HANetf Management | 46 | 75 | 3.64 | 4.56 |
| LU | Amundi Luxembourg | 194 | 195 | 35.20 | 35.58 |
| LU | DWS Investment | 131 | 144 | 25.99 | 26.28 |
| LU | BNP Paribas Asset Management Luxembourg | 54 | 63 | 11.37 | 11.50 |
| LU | UBS Asset Management (Europe) | 61 | 62 | 11.19 | 11.31 |
| LU | Ossiam | 17 | 23 | 4.15 | 4.20 |
| LU | Eurizon Capital SGR, Luxembourg branch | 14 | 18 | 3.25 | 3.28 |
| LU | UniCredit Invest Lux | 0 | 7 | 1.26 | 1.28 |
| LU | State Street Global Advisors Europe | 0 | 6 | 1.08 | 1.09 |

## Reproduce locally

Extract the official archive outside Git. Supply a chronological sequence
of IF workbooks only. From the repository root in PowerShell:

```powershell
$months = Get-ChildItem -LiteralPath $folder -Filter 'IF_2026_??.xlsx' | Sort-Object Name
.\.venv\Scripts\python.exe -m scripts.ecb_changes $months.FullName
```

Set `$folder` to the extracted workbook directory. Keep official filenames
because some sheets are named "IF List". Missing, conflicting, out-of-order
or repeated months stop the comparison. The first sheet must include the
expected headers and both countries. Duplicate or missing domestic IDs
fail validation. These checks cannot detect every partial workbook. Compare
populations with the original source before interpreting changes.
No network, source records or file writes from the comparison command.
