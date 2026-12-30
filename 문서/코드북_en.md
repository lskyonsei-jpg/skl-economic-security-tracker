# GTA Data Codebook

<!-- 한국어 원본은 코드북.md 이며 두 파일을 함께 고친다(2026-12-30). -->

Column definitions of the GTA snapshot (`cache/master.parquet`, Release `state`) produced by `collect_gta.py`. Excel files have not been produced since 2026-10-22. The 23 analysis columns and the 11 excluded columns below are all in `master.parquet`. This is not the codebook of the published JLOP data: **both the source and the column structure differ from JLOP** (see “Differences from the published JLOP data” below).

- Unit of analysis: GTA intervention
- Identifier: `intervention_id`
- Period: 2010-01-01 to the data date
- Source: GTA API v2 `POST /api/v2/gta/data/` (Full Access) only
- Snapshot described in this document: **2026-08-10, 82,465 interventions**

## Two Files

| File | Columns | Size | Use |
|---|---:|---:|---|
| `JLOP_BERT_2010-YYYYMMDD_analysis.xlsx` | 23 | about 13 MB | Statistical analysis |
| `JLOP_BERT_2010-YYYYMMDD_full.xlsx` | 34 | about 59 MB | Source checks, replication, audit |

Both files have the same sample and order. The analysis file is a subset of the full file and can be joined by `intervention_id`.

Rows are sorted by `date_announced` in ascending order and by `intervention_id` within the same date.

---

## 23 Analysis Columns

Coverage is measured on the 2026-08-10 snapshot (82,465 interventions). `bert_was_truncated` was added on 2026-08-13 (22 columns before that).

### Identification

| Column | Coverage | Description |
|---|---:|---|
| `intervention_id` | 100% | Unique GTA intervention ID. Primary key |
| `state_act_id` | 100% | ID of the parent state act. 62,874 unique values; one state act can contain several interventions. **Can be used as the cluster for clustered standard errors or fixed effects** |
| `state_act_title` | 100% | Title of the state act. For visual identification of rows and not an analysis variable |

### Dates

| Column | Coverage | Description |
|---|---:|---|
| `date_announced` | 100% | **Announcement date. Reference axis for time-series analysis** |
| `date_published` | 98.4% | **Date of entry in the GTA database. Not a policy variable** (see the note below) |
| `date_implemented` | 96.3% | Implementation date. Equal to the announcement date in 70.8% of cases |
| `date_removed` | 23.9% | Removal date. Blank if still in force or without a planned removal date |
| `is_in_force` | 100% | Currently in force. 1 = 62,074, 0 = 20,391 |

### Implementer

| Column | Coverage | Description |
|---|---:|---|
| `implementing_jurisdictions` | 100% | Implementing jurisdiction. 483 unique values. Multiple values are joined with `; ` |
| `implementing_jurisdiction_groups` | **4.0%** | Jurisdiction group (such as the EU). 12 unique values. **Mostly blank by design**; filled only for group-level measures |
| `implementation_level` | 100% | National 52,171 / NFI 19,208 / IFI 4,142 / Supranational 3,500 / Subnational 3,444 |

`NFI` = national financial institution, `IFI` = international financial institution.

### Nature of the Measure

| Column | Coverage | Description |
|---|---:|---|
| `intervention_type` | 100% | Intervention type. 76 unique values |
| `mast_chapter` | 100% | MAST chapter. 17 unique values (see the note below) |
| `gta_evaluation` | 100% | GTA evaluation. Red 63,875 / Green 14,420 / Amber 4,168 / Liberalising 2 |
| `eligible_firm` | 100% | all 40,737 / firm-specific 37,933 / SMEs 2,028 / sector-specific 834 / location-specific 749 / state-controlled 153 |

### Target

| Column | Coverage | Description |
|---|---:|---|
| `affected_sectors` | 87.1% | **CPC sector codes**. Cover goods and services. Joined with `, ` |
| `affected_jurisdictions` | 58.9% | Affected jurisdictions. Joined with `; ` |

### Data Quality

| Column | Coverage | Description |
|---|---:|---|
| `is_official_source` | 100% | Whether the source is official. True 74,073 / **False 8,392 (10.2%)**. For robustness checks |
| `last_updated` | 100% | Date of the last GTA update of the row. For tracking snapshots |
| `bert_was_truncated` | 99.4% | **Descriptions longer than 512 tokens, of which only the first part entered BERT.** True 1,877 (2.3% of classified interventions). Exclusion is recommended as a robustness check; see “BERT truncation” below |

### BERT Labels

| Column | Coverage | Description |
|---|---:|---|
| `D_IP_bert_3` | 99.4% | Industrial policy purpose = 1 |
| `D_OTHER_INTENTION_bert_3` | 99.4% | Other purpose = 1 |
| `D_NOT_ENOUGH_INFO_bert_3` | 99.4% | Not enough information = 1 |

- The three columns are mutually exclusive one-hot variables. They sum to 1 or are all missing.
- **The 493 missing values (0.6%) are interventions without a description in GTA, which were not classified.** `Not enough information` was not assigned to them. They should be excluded or handled separately.
- Distribution as of 2026-08-10: IP goal 32,978 (40.0%) / No IP goal 14,785 (17.9%) / Not enough info 34,209 (41.5%)
- `master.parquet` keeps the three columns. **Only the change reports combine them into `Industrial policy label`**: Industrial policy (`D_IP_bert_3`) / Not industrial policy (`D_OTHER_INTENTION_bert_3`) / Intent unclear (`D_NOT_ENOUGH_INFO_bert_3`) / Unclassified (all three missing).
- **`Intent unclear` does not indicate a poor description.** Measured on 20 late entries on 2026-08-12: median description length 1,064 characters (longer than 877 for industrial policy), no truncation at 512 tokens, median BERT confidence 0.991. Repeated notices without a stated purpose are concentrated here: all 64 of `Mexico: Lower tax credits` and 170 of 178 of `Indonesia: Temporary`.

**Model**
- `industrialpolicygroup/industrialpolicy-classifier`
- Fixed revision `2cc47b0c3a1224bd949b6154bb0fd966a864d4df`
- Input: full text of the English `intervention_description` segments joined in the order of `order_nr`
- Maximum 512 tokens; only the first part is used beyond that

---

## 11 Columns Excluded from the Analysis File

All remain in the full file (`_full.xlsx`) and can be joined by `intervention_id`.

| Column | Reason |
|---|---|
| `intervention_description` | 39.9% of all characters. Not used directly in quantitative analysis after labelling |
| `state_act_source` | 19.1%. Quotations from official gazettes and notices. For tracing sources and not an analysis variable |
| `affected_products` | 16.3%. **HS codes. See the truncation issue below** |
| `state_act_url` | URL |
| `intervention_url` | URL |
| `mast_subchapter` | `mast_chapter` is sufficient. Taken from the full file if a finer classification is needed |
| `inferred_jurisdictions` | Metadata on how affected jurisdictions were inferred |
| (API name change) | Confirmed 2026-10-22: `inferred_jurisdictions` was renamed `affected_jurisdictions_type` in the GTA v2 response (same values Targeted/Inferred/Excluded/Incidental). `RENAMED_API_FIELDS` in `collect_gta.py` restores the former name before saving. `distorted_markets` and `distorted_markets_type` were added at the same time and are not collected |
| `last_edited` | GTA work history metadata. **Identical to `last_updated` in all 82,599 rows (100% duplicate)** |
| `latest_action_date` | Life-cycle metadata of the measure; see below |
| `latest_action_name` | Same |
| `bert_max_probability` | Classification confidence. Kept only in the full file for robustness checks |

### Differences between `latest_action_name`, `latest_action_date` and `last_edited`

Measured on 2026-08-13 (82,599 interventions).

| Column | Content | Nature |
|---|---|---|
| `latest_action_name` | **Name** of the last event of the measure | Information on the measure |
| `latest_action_date` | **Date** of that event | Information on the measure |
| `last_edited` | Date on which GTA staff edited the **record** | Data management metadata |

`latest_action_name` has 23 values. `Announcement` accounts for 79,115 (95.8%), which means that **nothing happened after the announcement**. In the other 3,484 cases the stage changed: `Prolongation - removal` 992 / `Removal` 790 / `Clarification` 289 / `Prolongation - implemented` 289 / `Inception` 175 / `Definitive duty` 159 / `Review` 122 / `Renewal` 111 / `Termination - announced` 108 / `Preliminary duty` 66 …

The anti-dumping life cycle (initiation → preliminary duty → definitive duty → review → termination) is recorded in this column. `date_removed` and `is_in_force` show only whether a measure has been removed, so **this stage information exists only here**. Analysis of anti-dumping or of the duration of measures requires the full file.

`latest_action_date` equals `date_announced` in 79,136 cases (95.8%), consistent with the share of `Announcement` above.

---

## Notes on Interpretation

### 1. `date_published` is not a policy variable

It records the time of entry in GTA and not the time of the policy. Measured entry lag by year of announcement:

| Year of announcement | Median lag from announcement to entry |
|---|---:|
| 2010 | **9.9 years** |
| 2013 | 6.2 years |
| 2016 | 3.6 years |
| 2018 | 0.8 years |
| 2021 | 0.8 years |
| 2023 | 0.2 years |
| 2025–26 | **9 days** |

GTA entered data for the early 2010s retrospectively. The only use of this column is diagnosis of GTA collection bias.

**Recent data also lack the value altogether.** In the 2026-08-10 snapshot the maximum of `date_published` is **2026-06-23**, 48 days before the data date.

| Month of announcement | Interventions | With `date_published` |
|---|---:|---:|
| 2026-05 | 627 | 526 (84%) |
| 2026-06 | 595 | 268 (45%) |
| 2026-07 | 608 | **0 (0%)** |
| 2026-08 | 34 | **0 (0%)** |

Interventions without the value are public on the GTA website (checked with `globaltradealert.org/intervention/156999`), so missing values are unrelated to publication. **Filtering the last two months by this column removes the entire sample for that period.**

The definition and the values also differ in part. The schema states for `update_period` that `last_updated` equals the publication date if there is no edit history, but `last_updated` precedes `date_published` in most rows (by 3,605 days for 2010). The two may be different concepts, and confirmation requires an enquiry to GTA.

### 1-1. The nature of `last_updated` also differs by period

Distribution of `last_updated` minus `date_announced`:

| Year of announcement | Exactly 0 days | 1–7 days | 8–30 days | 365+ days |
|---|---:|---:|---:|---:|
| 2010 | 99.5% | 0.0% | 0.0% | 0.5% |
| 2015 | 99.5% | 0.0% | 0.0% | 0.5% |
| 2022 | 99.2% | 0.0% | 0.1% | 0.7% |
| 2025 | 54.1% | 15.8% | 11.2% | 2.5% |
| 2026 | 12.7% | 36.9% | 31.5% | 0.0% |

Up to 2022, 99% are exactly 0 days and the 1–7 day range is 0.0%. Actual entry times would be spread over several days, so **these values appear to be copies of the announcement date.** Values for 2026 are spread naturally and are true timestamps.

The `365+ days` column shows that `last_updated` moves when GTA edits a past intervention (14.4% of interventions for 2024). **It can be used to track revisions of existing interventions.**

### 2. The 2020 increase requires caution

```
2010–2019   3,469–3,954 a year
2020        7,717        (about twice)
2021–2025   6,124–7,456 a year
```

An actual increase in COVID-19 measures coincides with expansion of GTA’s collection capacity. The sharp fall in the entry lag from 2018 in the table above supports the latter. **The two must be distinguished in any claim about a rising trend in industrial policy.**

### 3. Prefixes in `mast_chapter` are inconsistent

Of 17 values, 11 have a prefix such as `L: ` or `P: ` and 6 do not. This is the state of the GTA source data.

```
With prefix      L: Subsidies (excl. export subsidies)      36,863
                 P: Export-related measures (incl. subsidies) 13,518
Without prefix   Tariff measures                            10,174
                 FDI measures                                1,723
                 Capital control measures                    1,377
                 Migration measures                            661
                 Instrument unclear                            532
```

Values without a prefix account for **14,467 interventions (17.5%)**. The program keeps the original GTA values and does not remove prefixes. The researcher decides whether to normalise them before aggregation.

Some values have two spaces after the colon, such as `F:  Price-control measures...`, which matters for string matching.

### 4. Differences from the published JLOP data

The 2010–2022 period is also classified directly by this program and may differ from the JLOP labels. The replication check in the previous codebook matched 296 of 300 interventions (0.9867).

GTA has also renamed categories. JLOP files use `Subsidies (excluding export subsidies)` and current GTA uses `Subsidies (excl. export subsidies)`. **If the two datasets are appended, one category splits into two.** For comparison, the originals in `../원자료/260718_BERT_Expansion/` should be used after the vocabulary has been aligned.

### 5. `affected_products` is kept in full (354 values were cut in the former Excel version)

The Excel version used before 2026-10-22 was cut at the cell limit of 32,767 characters (96.7% lost for the largest value, with 125,311 HS codes and 1,002,427 characters). `master.parquet` contains the full text.

**Cutting occurs only in this column.** In a full check on 2026-08-13 all 354 cases over the limit were in `affected_products`. The longest `intervention_description` has 14,458 characters, less than half the limit. The warning on the number of cut values always refers to this column.

Characteristics of the cases over the limit (measured):

| | |
|---|---|
| Median number of product codes | **5,285** (median over all interventions: **1**) |
| Maximum | 125,311 |
| Intervention type | `Import tariff` 217 / `Export ban` 22 / `Import ban` 19 / `Internal taxation of imports` 17 |
| Implementing jurisdiction | United States 131 / India 26 / Japan 15 / Argentina 14 / Türkiye 13 |

They are **broad measures that revise entire tariff schedules** (such as U.S. Section 301 tariffs and Indian budget tariff revisions), in which products are listed individually.

**Analysis by HS code should use `cache/master.parquet`.** Raw API responses are not stored (2026-10-24).

`affected_sectors` (CPC) has few codes for each intervention and is never cut.

### 6. BERT truncation (2.3%)

**1,877 interventions** (2.3% of 82,104 classified) exceed 512 tokens, and only the first part was entered. `bert_was_truncated` has also been in **the analysis file** since 2026-08-13, so they can be filtered with the analysis file alone.

The limit of 512 tokens is structural to BERT and not a defect of this program. The original classifier was presumably trained under the same limit, so the labels are consistent with that practice. In characters the limit begins at about 1,300 to 2,000 (the shortest truncated case has 1,299).

**Concentration** (measured):

| | Truncated | Share of the category |
|---|---:|---:|
| `Anti-dumping` | 350 | **13.6%** |
| `Import tariff` | 274 | 2.7% |
| `Minimum import price (tariff-based)` | 90 | 7.6% |
| `Import tariff quota` | 88 | 5.4% |
| Colombia | 77 | **19.7%** |

Anti-dumping dominates, because descriptions list procedures, firms, products and rates (median length 2,853 characters for truncated cases and 991 for others).

**The label distribution is skewed, and the cause has not been verified.**

| | Truncated | All |
|---|---:|---:|
| Industrial policy | 18% | 40% |
| Not industrial policy | **51%** | 18% |
| Intent unclear | 31% | 41% |

There are two interpretations. (1) A valid result: anti-dumping is trade remedy and not industrial policy, so a high share of `Not industrial policy` is expected. Anti-dumping makes up 19% of truncated cases, which would explain most of the skew. (2) Bias from truncation: long documents begin with legal citations and procedure, and sentences on policy purpose come later. (1) is more plausible but has not been verified. **For analysis of anti-dumping, results should be checked with these cases excluded.**

### 7. Interventions with low classification confidence

Based on `bert_max_probability` in the full file.

```
Mean 0.968   Median 0.998
Below 0.9   8,183 ( 9.9%)
Below 0.6   1,561 ( 1.9%)
Below 0.5     193 ( 0.2%)
```

Below 0.5 in a three-class problem the class is in effect not determined. Exclusion of the 193 cases is recommended as a robustness check.

### 8. Past data change between snapshots

Each run updates the whole period since 2010 to the latest GTA data. Data for 2015 may differ between files of two months. Measured change over 3.5 weeks:

| Variable | Change |
|---|---:|
| BERT label | 0.21% |
| `gta_evaluation` | 0.09% |
| `is_in_force` | 0.81% |
| `affected_jurisdictions` | **5.45%** |
| Deleted interventions | 0.004% |

The BERT label and the GTA evaluation change by 0.1–0.2%, which is not enough to reverse estimation results. **The list of affected jurisdictions changes by 5.45% in 3.5 weeks, so a robustness check is recommended for dyadic analysis.**

**The data date must be stated in papers.** Example: “GTA, snapshot of 10 August 2026”. `YYYYMMDD` in the file name is that date, and `logs/run_manifest_*.json` records the SHA-256 of each file, so the file behind a result can be identified.

---

## Possible Unannounced Changes in GTA

Items that GTA **can change without notice**. In most cases the program continues to run and only the numbers change, so the method of detection is given for each.

All figures below were measured on the 2026-08-10 snapshot.

### A. Changes that have occurred and may recur

**A-1. Renaming of MAST categories** (high risk)

Names differ between the JLOP data (collected up to 2022) and current GTA.

```
Old:  Subsidies (excluding export subsidies)     20,312
New:  Subsidies (excl. export subsidies)         10,494
Old:  Export-related measures
New:  Export-related measures (incl. subsidies)
Old:  Intellectual property   →   New: Intellectual Property
```

Only 9 of 17 values matched the former names. **A `groupby` over the whole period splits subsidies, the largest category, into two rows.** Both numbers are plausible, so the split is not visible by inspection.

- **Detection**: `mast_chapter` appears in large numbers in “Modifications by Column” of the change report
- **If not detected**: time-series aggregates break at a certain date

**A-2. Changes in the `intervention_type` list** (medium risk)

65 → 71 unique values, 59 in common. `Capital injection and equity stakes` → `Equity stake`, `Technical barrier to trade` removed, `Debt purchase` and `Export price benchmark` added.

- **Note**: the seed list of nine export control types is affected. If `Local supply requirement for exports` is renamed, 35 seed cases are lost without an error

**This occurred on 2026-08-11.**

```
Import price benchmark  →  Minimum import price (tariff-based)    1,187
Minimum import price    →  Minimum import price (absolute floor)     16

The number of types remained at 76
```

The change took place within one day, and the unchanged number of types makes it hard to notice. The nine export control types were not affected (`Export price benchmark` concerns exports, and the changes were on the import side).

- **Detection**: `intervention_type` appears in large numbers under “Changed column” in the change report
- **Safeguard**: each run checks that the nine export control type names exist and issues a warning if any count is 0. Analysis scripts that select samples by other types should include the same check

**A-3. Notation of `implementation_level`** (low risk)

`NFI`/`IFI` (upper case) and `nfi`/`ifi` (lower case) have both been used. `Subnational` appeared recently.

### B. Values filled in later (processing delay)

These values are filled in with time. **With weekly runs the change report records when this happens.**

**B-1. `date_published`** (high risk)

```
Maximum 2026-06-23  (48 days before the data date)
Announced 2026-07: 0 of 608 with a value (0%)
Announced 2026-08: 0 of 34 with a value (0%)
Announced 2026-05: 526 of 627 with a value (84%)
```

Interventions without the value are public on the GTA website (checked with `intervention/156999`). It is **an internal management value unrelated to publication**.

- **Affected**: the `submission_period` filter and `lag_adjustment` backtests, which cannot be used for the last two months
- **Response**: this program does not use `submission_period`. Backtests are replaced by the accumulated weekly snapshots

**B-2. `is_in_force=0` without a removal date** (high risk)

```
3,350 in total
73 of 786 in the export control sample (9.3%)

By year:  2026 24.3%  2025 17.0%  2024 1.6%  2023 0.0%
```

GTA marks an intervention as not in force first and fills in the date later, as the steep gradient by year indicates.

- **Affected**: survival analysis. With `date_removed` alone these cases are counted as surviving
- **Response**: define the event as `date_removed <= today` **or** `is_in_force == 0`
- **Confirmed**: in the run of 2026-08-11, 2 values of `date_removed` and 3 of `is_in_force` were updated and recorded in the change report

**B-3. No data for the last few days** (low risk)

The maximum of `date_announced` is 4 days before the data date. This is common to all runs.

**B-4. Descriptions of ongoing cases are rewritten** (high risk)

Trade remedy cases (anti-dumping, countervailing duties and others) proceed in stages.

```
Initiation  →  provisional duty  →  definitive duty  →  extension
```

**GTA does not create a new row when the stage changes. It replaces the description and title of the existing row.**

Observed in the run of 2026-08-11:

```
148473  previous day "EU: Provisional antidumping duty..."     → "Definitive antidumping duty..."
151310  previous day "EU: Initiation of anti-dumping investigation..." → "Provisional anti-dumping duty..."
71864   previous day "EU: Definitive countervailing duty..."   → "Extension of definitive countervailing..."
```

- **BERT labels change.** All 5 cases observed moved from `No IP goal` to `Not enough information`. The new descriptions are short procedural texts, and the model appears to have lost its basis for classification
- **High confidence does not prevent this.** The previous confidence of the 5 cases was **0.999 in every case**. `bert_max_probability` indicates **certainty at that time and not stability over time**
- **All variables derived from descriptions are affected**, whether by regular expression or classifier

**The risk is highest for duration analysis.** The longer a measure survives, the more stages it passes and the more often its description is rewritten. **Duration and the explanatory variable become correlated**, which undermines causal interpretation.

- **Detection**: the table “Interventions with a Changed BERT Label” in the change report lists changes in description length. A large decrease indicates replacement
- **Response**: explanatory variables used in papers must be **values from the snapshot at the time of announcement**, which requires that weekly files are kept

### C. Values that are never filled in (permanent omissions)

**C-1. Annual lists with a year in the title remain in force indefinitely** (high risk)

```
China          73 of 291 censored cases marked as in force for more than 10 years (25.1%)
United States  22 of 301 censored cases                                          ( 7.3%)

China: 2012 catalogue of 'dual-use' goods released    4
China: 2014 Tariff Implementation Plan released       4
China: 2015 export licensing goods catalogue          3
```

The 2012 list is replaced by the 2013 list, but its end has not been recorded after 14 years. **These values are not filled in with time.**

- **Identification**: `state_act_title` contains `20\d\d` and the year of announcement is before 2017. The pattern is 0% for announcements since 2019
- **Response**: manual treatment, or exclusion as a robustness check

### D. Values whose meaning differs by period

**D-1. `last_updated` differs by period** (high risk; corrected 2026-08-28: the earlier statement that incremental collection is unaffected was wrong, see D-1-a)

For 99% of interventions up to 2022 the value is **exactly** equal to the announcement date, and the 1–7 day range is 0.0%. The value appears to be a copy of the announcement date and not an actual edit time. Values for 2026 are normal (12.7% equal).

**Newly registered interventions are not affected.** In the run of 2026-08-11, interventions announced on 2025-12-29 and 2026-04-21 were captured by the incremental update. When GTA registers an older measure, it sets the edit date to **the date of registration** and does not backdate it.

- **Effect**: `last_updated` in past periods must not be interpreted as the date of the last edit.

**D-1-a. In most cases `last_updated` does not change when GTA edits a value, which limits incremental collection** (high risk, measured 2026-08-28)

The full snapshots of 08-24 and 08-27 (`output/SKL_Economic_Security_2008-20260824_full.xlsx`, `...20260827_full.xlsx`) were compared directly by `intervention_id` over all 34 columns (same logic as `compare()` in the code, excluding `CHANGE_IGNORE_COLUMNS`, label and confidence columns).

```
New 144 / modified 386 / deleted 3   (identical to change_report_20260827_105304.md)
```

Whether `last_updated` of each of the 386 falls between the previous check (08-24) and the data date (08-27):

```
last_updated within the interval, captured by mode 1 (incremental)        15
last_updated unchanged, never visible in mode 1                          371
Deleted (mode 1 does not check deletions)                                  3
──────────────────────────────────────────────
374 of 389 (96%) not visible in mode 1
```

Distribution of the 371 by field (overlaps possible):

```
gta_evaluation             150   (largest: Red/Amber/Green re-evaluation)
latest_action_name         117
affected_jurisdictions      63
intervention_description    44
state_act_source            33
is_in_force                 32
date_removed                15
affected_sectors            13
state_act_title              8
affected_products            7
date_implemented             3
inferred_jurisdictions       2
implementation_level         1
date_announced                1
```

Cross-tabulation over all 87,381 interventions of changes in `last_updated` (previous and current) with changes in `latest_action_date` and `latest_action_name`:

```
                          latest_action_date same   latest_action_date changed
last_updated same                87,333                        33
last_updated changed                  0                        15

                          latest_action_name same   latest_action_name changed
last_updated same                87,249                       117
last_updated changed                  1                        14
```

When `last_updated` changes, `latest_action_date` always changes as well (15 of 15). The reverse does not hold: `last_updated` stayed the same in 117 of 131 cases (89%) in which `latest_action_name` changed. The rule that `last_updated` is refreshed when an action proceeds therefore does not hold. Counter-example (ID 16154): `latest_action_name` Announcement→Renewal and `latest_action_date` 2011-09-23→2023-12-08 (an event 12 years later), while `last_updated` remains 2011-09-23.

- **Presumed cause**: the GTA schema defines `update_period` only as “an update has been added to an intervention” and does not specify what counts as an update. The observed pattern suggests that only the progress of official stages in cases such as anti-dumping (initiation→provisional→definitive) refreshes `last_updated`, and that re-evaluation or correction of existing records by analysts (`gta_evaluation`, `is_in_force`, `date_removed`, replacement of descriptions and sources) does not. This concerns the internal design of the GTA database and can be confirmed only by GTA.
- **Effect**: incremental collection based on `last_updated` (mode 1) misses the group of 371. This is a structural limit of the GTA API and not an error of the program.

**D-1-b. The GTA ticker endpoint (`/api/v1/gta/ticker/`) does not solve this problem** (measured 2026-08-28, hypothesis rejected)

The quickstart document recommends “poll the ticker, do not re-pull the corpus”, and the ticker provides `modified` and `status` (new/changed/static) by row, so it was expected to be finer than `last_updated`. This was tested by direct calls.

- A ticker call with `update_period: ["2026-08-24","2026-08-28"]` returned 191 interventions (`changed` 152, `new` 39). **The intersection with the 371 above is 0.**
- Direct ticker queries for representative cases (`131989`, `58567`, `88369`) all returned `status: static`, with the last event on **2025-12-15**, unrelated to the actual changes between 08-24 and 08-27. For `88369`, `latest_action_name` changed in this interval and the ticker has no such event.

The OpenAPI schema describes the ticker serializer as a *"description-centric format... Primary focus: InterventionDescription with nested intervention data."* The ticker logs revisions of `intervention_description` and does not record corrections of fields such as `gta_evaluation`, `is_in_force` or `date_removed` as events. The `update_period` filter appears to use the same concept as `last_updated`.

- **Conclusion**: no filter or endpoint of the GTA API (`update_period` in `/data/`, `update_period`/`status` in the ticker) reports this group of changes as events. **Retrieval of the full data and direct comparison of all columns (full reconciliation) is the only method of detection.** Mode 1 (incremental update) is an interim measure, and the frequency of mode 2 determines the delay in detecting such changes.

### E. Changes in the API itself

**E-1. Documentation and actual responses differ** (existing)

- The schema gives `implementing_jurisdictions`, `affected_products` and `affected_sectors` as `string`, but **they are arrays of objects**
- The schema states for `update_period` that `last_updated` equals the publication date without an edit history, but `last_updated` **precedes** `date_published` by up to 3,605 days
- The quickstart describes the response as a bare array without a wrapper, and the schema also defines a paginated wrapper

**Code written from the documentation alone fails.** This program is based on actual responses, and `unpack_response()` accepts both forms.

**E-2. Addition and removal of response fields** (medium risk)

29 fields are used by fixed name. If a field disappears, `flatten()` fails at once (intended). Additional fields are ignored without notice.

- **Detection**: failure is visible at once. **Additions are not visible**, so the number of response keys should be checked from time to time

### F. Changes on our side

**F-1. BERT model repository** (low probability, severe effect)

The revision `2cc47b0c…` of `industrialpolicygroup/industrialpolicy-classifier` is fixed. If the repository becomes private or is deleted, **replication becomes impossible.**

- **Response**: a separate local copy of the model files is recommended. At present they exist only in the HuggingFace cache
- The program fails at once if `id2label` is not `LABEL_0/1/2`

### Summary of Detection

| Item | Incremental update | Full reconciliation | Note |
|---|---|---|---|
| A-1 MAST names | Detected | Detected | Large numbers in the change report |
| A-2 Type list | Detected | Detected | Assertion on seed counts recommended |
| B-1 Entry date filled in | Detected | Detected | |
| B-2 Removal date filled in | Detected | Detected | Confirmed 2026-08-11 |
| B-4 Rewritten descriptions | Detected | Detected | Shown by label change and length change |
| C-1 Expired annual lists | Not detected | Not detected | Not corrected by GTA. Manual treatment |
| D-1 Meaning of edit dates in past periods | Not applicable | Not applicable | No effect on new registrations (measured) |
| E-2 Added fields | Not detected | Not detected | Periodic manual check |
| Deleted interventions | Not detected | Detected | One case in 3.5 weeks (measured) |

**This table states the grounds for regular full reconciliation.**

## File Names

```
JLOP_BERT_2010-YYYYMMDD_analysis.xlsx
JLOP_BERT_2010-YYYYMMDD_full.xlsx
```

`YYYYMMDD` is **the data date** and not the date of execution. A file with the same date is overwritten only after confirmation. **Only the last three data dates are kept and older files are deleted automatically** (since 2026-08-13). Snapshots to be preserved must be moved out of output.

## Change History

- **2026-08-13** `bert_was_truncated` added to the analysis file (22 → 23 columns). The distinction between new and late entries in the change report was abolished and combined into new entries, and time since announcement is shown as a distribution only and not as a warning. Missing announcement dates became a separate category. Automatic cleaning of `output` introduced (last three data dates). “Weekly” removed from folder and file names (`주간업데이트/weekly_update.py` → `자동업데이트/auto_update.py`).
- **2026-08-10** Source changed to the GTA API only. Merging with the former JLOP Excel file was abolished and 2010–2022 is also classified directly. Columns reorganised into 29 original GTA fields and 5 BERT fields (former 39 columns abolished). Two files introduced, 22 analysis columns and 34 in total.
