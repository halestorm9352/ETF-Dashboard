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

## Extended Irish sample

The same source and attribution above apply to [the aggregates](../../data/irish_providers.json).
Report months, not verified approval dates. One count per ETF-named
UCITS sub-fund approval. No February candidates in the public ranking.

| Reports | ETF name matches | Direct | State Street | BNY Mellon |
| --- | ---: | ---: | ---: | ---: |
| Jan-Jun 2025 | 110 | 110 | 38 | 31 |
| Jul-Dec 2025 | 163 | 163 | 48 | 44 |
| Jan-Jun 2026 | 138 | 108 | 28 | 27 |

Shares divide by direct matches within the selection. August 2025
rows 308-311 place Vanguard's provider block one row late. The first
child's N/A marker and named companies resolve all three approvals.
October's shifted Vanguard dates remain
unresolved; its report month and named providers are usable. The
February 2026 gap can reverse the ranking. Do not infer mandate wins.
The matrix counts approvals per reported manager and depositary, not
unique contracts. Reviewed spelling corrections are in
[the generator](../../scripts/irish_providers.py); group ownership is not inferred.

To reproduce, pass the 18 original files from the CBI funds page to
`python -m scripts.irish_providers` (January-May 2025 PDFs, June-December
2025 spreadsheets and January-June 2026 PDFs). Output is JSON keyed by
report month, with [management company, depositary, count] tuples.
Empty labels mean unavailable. No automatic refresh.

### Half-year comparison

Compare matched shares in percentage points. Test each provider's direction
separately against all approvals: the lower share is observed count / total,
the upper share is (observed count + unknown) / total. Only non-overlapping
ranges establish a gain or decline. This bounds missing links, not selection
bias, renamings or classification errors. No comparison without two samples.
In H1 2026 vs H2 2025, U.S. Bank Europe went from 2 to 10 (all HANetf
Management), HSBC Continental Europe from 8 to 12 (Amundi Ireland 5 to
11, Waystone 3 to 1). Neither implies ten or twelve separate contracts.

### Manager concentration

Count distinct named management companies per matched depositary over the
selected period. Divide the largest individual manager's approvals by the
depositary's approvals, not the market total. Repeated months count toward
volume, not extra relationships. Tied leaders share the same individual
percentage. Unknown managers contribute to volume only. Names are not
client IDs, and activity in this sample does not measure revenue exposure.

Across all 18 reports, State Street has 14 managers, led by BlackRock
Asset Management Ireland (41/114). BNY has eight, led by Invesco
Investment Management (23/102). February gaps can affect both measures.

### Relationship history and spot checks

Use Ireland | Depositaries > Relationship history. Select a bank or leave
all selected, then choose a pair to open original CBI reports. The trail
includes earlier months through the selected period end. The summary counts
only approvals inside the selection. January 2025 starts the sample, so
windows starting then have no prior comparison. Keep the February 2026
gap open. Only matched pairs of named companies enter history.

| Reports | Active pairs | First observed in sample vs prior reports | Approvals on those pairs |
| --- | ---: | ---: | ---: |
| Jan-Jun 2025 | 28 | Baseline | N/A |
| Jul-Dec 2025 | 38 | 19 | 55 |
| Jan-Jun 2026 | 29 | 5 | 6 |

Spot-check page 1 of each PDF, UCITS sub-funds, not new schemes.
Counts are approvals under matching reported manager and depositary names.
The five first observations in Jan-Jun 2026 were checked against these blocks:

- [March](https://www.centralbank.ie/docs/default-source/regulation/industry-market-sectors/funds/statistics/monthly-authorised-funds-march-2026.pdf):
  Carne / Citi (Connect ETFs). Carne / J.P. Morgan also appears under
  PassIM with a non-ETF name, outside this sample.
- [May](https://www.centralbank.ie/docs/default-source/regulation/industry-market-sectors/funds/statistics/monthly-list-authorised-funds-may-2026.pdf):
  Carne / J.P. Morgan (CoinShares; spelling variants) and UBS Asset
  Management (Europe) / State Street (LSAM SF 3 and UBS (Irl) ETF).
  See the UBS succession caveat above.
- [June](https://www.centralbank.ie/docs/default-source/regulation/industry-market-sectors/funds/statistics/monthly-list-authorised-funds-june-2026.pdf):
  BNP Paribas Asset Management Europe / State Street and Investlinx / Caceis.

These checks confirm presence, not appointment dates or absence from
other reports outside this sample. The 24 repeat pairs account for 102
of the 108 matched H1 2026 approvals.

## Underlying firms

The [role review](../../data/irish_manager_evidence.json) records aggregate
counts by report month, ManCo, depositary, umbrella and investment manager.
Use the issuer PDF directory on page 3 and the original CBI approval report.
An investment manager need not be the commercial sponsor, owner or party
that selected a service provider. Do not infer hiring direction or treat
the report date as the appointment date.

- Connect ETFs: March 2026 equity approval, Eurizon SLJ Capital.
- Waystone ETF ICAV: February 2025 target savings (historical role);
  August 2025 two Wahed approvals and one Bellevue; May 2026 Muzinich.
- Janus Henderson ICAV: September 2025 research-engineered equity
  and November Mexico government bond use different investment managers.
  Do not project either across the ICAV.

### Approval references

Each reviewed entry uses [month, ManCo, bank, source key, firm, references, note].
Replace manually entered counts with one [position, distinguishing name fragment]
per approval. Count UCITS sub-fund children from 1 in read_report order **before**
ETF filtering. Month and position identify a report observation, not a permanent
fund or a sheet row. Recheck positions if a source changes. Do not commit raw reports.
The panel rejects repeated references and checks totals against provider buckets.

Before release run the following with original CBI filenames outside Git:

```powershell
python -m scripts.irish_providers --verify-roles data/irish_manager_evidence.json $reports
```

Supply exactly one original filename for each of the 18 REPORTS months,
including months without claims. The release check rejects duplicates and
compares every regenerated aggregate to data/irish_providers.json before
checking ETF, unique name fragment, umbrella, ManCo and bank. Each source
declares its legal umbrella and a roles map from month/position to legal
manager. A shared report may support multiple positions and managers.
Tabula approvals use the historical umbrella before September 2025.

Mandatory independent release gate: Factory Droid must open each changed
issuer URL, verify product, legal role, date type, page and any rename,
and check the roles map against those documents. Automation checks reviewed
metadata, not PDF contents, URL replacement or coordinated metadata edits.
It does not prove appointments. Justin authorizes release separately.

### Second role review

Historical checkpoint only. See [current coverage](#current-coverage) below.

Coverage 23/67 across six selected ManCos. This is not a classification
of every appointment as outsourced. Keep the legal ManCo and the reported
depositary unchanged. A named investment manager need not be the sponsor,
promoter or decision-maker. Evidence dates are not asserted hire dates.

- Waystone 15/18: name changes in the Janus Henderson report (PDF p.81)
  tie three Tabula approvals to the directory (p.3). December high yield
  uses a separate KIID. KraneShares pp.3/17 and American Century pp.2/4/20
  add four more. Carne 1/3. Check Pacer, CoinShares, both M&G products and
  June's US equity enhanced income product independently.
- FundRock 2/3: Chimera report pp.4,10,51 covers two, not Absolute Luxury.
  Allfunds 2/4: Quoniam's December release pp.1,3 covers two November
  products only. IQ-EQ 1/1: ARKX roles also distinguish the promoter.
- HANetf 2/38: European Defence and ODDO BHF Global Equity supplements
  each name the investment manager on PDF page 4. No extrapolation to
  related ETFs. At that stage all four BlueSphere roles were held pending
  product evidence because the prospectus allowed exceptions.

### HANetf research for independent review

#### Current coverage

Published baseline 4d44810: 55/67 (12 pending). Factory Droid cleared this release at
57/67 (10 pending): HANetf 34/38, Waystone 15/18, Carne 1/3, FundRock
3/3, Allfunds 3/4 and IQ-EQ 1/1. The 18 reports contain 411 ETF-name
matches, 381 with depositaries. In the [evidence file](../../data/irish_manager_evidence.json)
each supplement has its own date and PDF page 4 investment-manager clause.
BlueSphere's September interim pp.3,5-6 names KBC for the three cited
products; no Emerging Markets row. Treat these as later role evidence.
September 30 is the period end, not a publication date.
Fundstrat Capital LLC is discretionary sub-manager under Tidal (p.4).
Do not count it again. Preserve Elavon separately from U.S. Bank Europe.

Independently reviewed product checks:

- September 2025 position 12: [Absolute Luxury KID, Product, p.1](https://apigateway.adx.ae/adx/cdn/1.0/content/download/4667060#page=1)
  produced September 12, IE000UK8D8Q4, explicitly distinguishes FundRock
  from Lunate Capital Limited. Preserve Chimera UCITS ICAV, FundRock and
  BNY Mellon at approval. The [October 2026 factsheet pp.1-2](https://etfsapi.lunate.com/files/etf/LUXURY_Factsheet-October-2026.pdf#page=1)
  confirms the same ISIN and investment manager but names Waystone Management
  Co. and Lunate UCITS ICAV. GLEIF links [fund C555286](https://api.gleif.org/api/v1/lei-records/984500653DDBD9A10E97)
  to [its umbrella](https://api.gleif.org/api/v1/lei-records/984500653DDBD9A10E97/umbrella-fund).
  [C188915](https://api.gleif.org/api/v1/lei-records/6354009GHIKWFEXUEF27)
  changed legal name from Chimera to Lunate UCITS ICAV effective July 1,
  recorded July 7, 2026. Neither date establishes when or how the ManCo changed.
- April 2026 position 50: [Quoniam USD acc IE000DUSV4J5](https://www.quoniam.com/fonds/IE000DUSV4J5/)
  Portfoliomanagement and legal notice explicitly name Quoniam Asset
  Management GmbH. November 30 is the rolling data date, not publication
  or appointment. The page names Waystone Management Company (IE) Limited,
  unlike the April CBI Allfunds field. Preserve both; no claim of a transfer
  or simultaneous roles. [Quoniam's August 2026 presentation](https://www.quoniam.com/wp-content/uploads/2026/08/Quoniam-ETFs.pdf#page=17)
  p.17 ties this ISIN to Waystone and BBH (custodian); pp.18-20 identify
  Allsolutions ETF ICAV, this sub-fund, May 13 inception and July portfolio
  data. Page 28 explicitly identifies Quoniam as investment manager of
  the covered sub-funds. [GLEIF C578266](https://api.gleif.org/api/v1/lei-records/63670051FM9WO4VUVO61)
  matches April 23 creation and the [Allsolutions umbrella](https://api.gleif.org/api/v1/lei-records/63670051FM9WO4VUVO61/umbrella-fund).
  Count manager identification only. The April approval remains Allfunds
  with BBH as CBI depositary; no April Quoniam appointment is established.

Factory Droid closed its timing-clarity hold after verifying all 28 selections.
The panel labels the historical ManCo and CBI report month separately
from evidence dates, and warns only when April position 50 is included.
Evidence dates may be document dates, period ends or rolling product dates.

Pending from local manager coverage (report positions, not calendar dates):

- Carne 2025-01/21 and 2026-05/29; Waystone 2025-11/60, 2026-03/49
  and 2026-06/42; Allfunds 2025-07/14 Quantum Computing and Machine Learning.
  [GLEIF 636700N7GPFZ6D2BWP03](https://api.gleif.org/api/v1/lei-records/636700N7GPFZ6D2BWP03)
  C559317, created July 7, 2025: ANNULLED registration, no prior name
  returned. Not evidence of termination, a rename or a role. Do not
  substitute Chimera's quantum ETF or extrapolate Quoniam.

- February positions 28-30: unmatched banks. Drone and Nuclear have
  differently named leads; Ukraine has a [May 29 supplement](https://hanetf.com/wp-content/docs/Supplement%20-%20Defiance%20Ukraine%20Reconstruction%20UCITS%20ETF%20-%20%2029%20May%202026%2880173234.28%29.pdf#page=4)
  naming Vident. Do not impute banks.
- June position 8: Emerging Markets not found in the interim manager table.

### June exception: roles only

Positions 12-17: the June report prints 22 August 2026 for HANetf II.
March and May reports and the [audited accounts p.7](https://hanetf.com/wp-content/assets/HANetf%20ICAV%20II%20AFS%2031.3.2025%20Signed.pdf#page=7)
give 22 August 2024. Preserve the conflict. Count the six documented roles
without assigning appointment dates or changing any CBI provider counts.

- Positions 12-13 and 15-17:
  September 3 supplements p.4 name Tidal for [Memory](https://hanetf.com/wp-content/docs/Supplement%20-%20Defiance%20Memory%20UCITS%20ETF%20-%20Dated%203%20September%202026.pdf#page=4)
  and [Photonics](https://hanetf.com/wp-content/docs/Supplement%20-%20Defiance%20Photonics%20UCITS%20ETF%20-%20Dated%203%20September%202026.pdf#page=4). June 9 supplements p.4 name Vident
  for [MSCI World](https://hanetf.com/wp-content/assets/Supplement%20-%20DZ%20BANK%20MSCI%20World%20UCITS%20ETF%20-%209th%20June%202026.pdf#page=4),
  [S&P 500](https://hanetf.com/wp-content/assets/Supplement%20-%20DZ%20BANK%20S%26P%20500%20UCITS%20ETF%20-%209th%20June%202026%20.pdf#page=4) and [EURO STOXX 50](https://hanetf.com/wp-content/assets/Supplement%20-%20DZ%20BANK%20EURO%20STOXX%2050%20UCITS%20ETF%20-%209th%20June%202026.pdf#page=4).
- Position 14: [GLEIF](https://api.gleif.org/api/v1/lei-records/2549004JAUPII35UZQ88)
  lists Space UCITS ETF as the previous legal name of Seraphim New Space
  UCITS ETF, C582688, created 5 June 2026. July 7 supplement p.4 names Vident
  before the July 20 legal rename. Neither establishes an appointment date.

#### Rename evidence

- HANetf ICAV, May 2025 position 49: [GLEIF 2549000GBSMTMB00K739](https://api.gleif.org/api/v1/lei-records/2549000GBSMTMB00K739),
  C557652, created May 27, links Future Of Defence Indo-Pac Ex-China UCITS ETF
  to Kotak Indo-Pacific Defence UCITS ETF. GLEIF effective April 8, 2026,
  recorded April 10; the [annual report PDF p.15, printed p.13](https://dl.avl-investmentfonds.de/fds/IE00BDDRF700-RECHENSCHAFT-EN-20260331.pdf#page=15)
  says effective April 10 and notes the June 1 Ukraine rename. Exclude the
  disputed Kotak date from chronology. May 14 supplement p.4 supports the role.
- HANetf II ICAV, May 2025 position 50: [GLEIF 254900WBFXLY2W6CR911](https://api.gleif.org/api/v1/lei-records/254900WBFXLY2W6CR911),
  C553488, created May 28, links Regan Total Return Income Fund UCITS ETF
  to Regan Total Return Income UCITS ETF effective July 18, 2025.
  June 2, 2026 supplement p.4 names Regan Capital, LLC.

For renames check the GLEIF legal name, previous legal name, registry ID,
creation date and umbrella against the approval and issuer supplement.
Record the LEI and evidence URL; similar brands do not qualify. Also see
[HAN Nasdaq's former name](https://api.gleif.org/api/v1/lei-records/254900L6BVRN83IYH022)
(HANetf ICAV, C562757, created December 12, 2025).
The offline check requires a distinctive whole-word fragment unique within
the month's umbrella ETF rows, not proof of an appointment by itself.

## Administrator and transfer agent evidence

- [iShares II plc interim report, April 2026, directory](https://www.blackrock.com/gls-download/literature/interim-report/ishares-ii-plc-2026-en-gb-interim-report.pdf#page=3):
  BNY Mellon Fund Services (Ireland) DAC administers; State Street Fund
  Services (Ireland) Limited is registrar and transfer agent.
- [HANetf ICAV prospectus, May 2024, pp. 22-23](https://hanetf.com/wp-content/assets/Prospectus%20-%20HANetf%20ICAV.pdf#page=23):
  J.P. Morgan Administration Services (Ireland) Limited covers administration,
  registration and transfer agency. The depositary is a separate legal entity.

- [Amundi March 2026 report, organisation table](https://www.amundietf.com/pdfDocuments/periodic-report/LU2195226068/ENG/LUX/20260331#page=7):
  Societe Generale Luxembourg is named in a single combined role covering
  depositary, administration, registrar, transfer and payment services.
  A multi-role heading is not multiple independent awards.

Feasibility only. Extract directory labels and explicit appointment prose
separately. Require exact umbrella, role, document date, page and legal
entity. Do not propagate appointments across similarly named umbrellas,
infer roles from depositaries or treat a dated example as current.
