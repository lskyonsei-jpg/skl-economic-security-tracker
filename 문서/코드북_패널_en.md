# Codebook: Methods of the Panels

<!-- 사이트 codebook.html 의 앞부분. publish_site.py 가 읽는다. 한국어 원본은 코드북_패널.md 이며 두 파일을 함께 고친다(2026-12-30). -->

## {#scatter} Panel 1: Scatter Plot and Regression (Exposure to Interventions × Geopolitical Position)

Sample: GTA interventions with `D_IP_bert_3 == 1` (industrial policy candidates), implemented by the United States or China, announced since 2010, GTA evaluation Red or Amber, with repeated notices identical in six fields removed (#DUP_RULE_20260824). Geopolitical position and blocs use the UN voting ideal points of BSV (Bailey, Strezhnev and Voeten). Blocs are fixed to the single year 2021. `Affected Jurisdiction` denotes a country whose commercial interests are potentially affected and not a beneficiary. The map, ranking and trend (risk index) views were removed on 2026-10-22 by decision of the researcher.

Each point is a country. The horizontal axis is **the country’s own BSV ideal point** (fixed at the 2010–2025 mean, so it does not move when the period changes). A position further to the right indicates voting closer to the U.S.-led liberal order (Bailey, Strezhnev and Voeten 2017). The vertical axis is the **number of interventions in which the country appears as an affected jurisdiction (AJ)** in the selected period. Circle size can be selected below. Dotted lines are zero reference lines.

**Circle size.** (1) **Trade share**: the country’s share of the implementer’s total goods trade (IMF DOTS). The same country has a different size under a different implementer (dyadic concept). (2) **GDP**: the affected country’s own GDP in current USD (World Bank WDI). It does not depend on the implementer, so a country has the same size in the U.S. and China panels.

**The slider “Top N countries by trade share” always truncates by trade share, also when circle size is set to GDP.** Truncation of the sample (which countries are eligible to appear on the GTA list) and visual encoding (how large a circle is drawn) are separate matters. Entry in GTA itself depends on a USD 1 million trade threshold, so trade share is the appropriate criterion for truncation.

**Horizontal axis.** (1) **BSV ideal point** (continuous): the country’s own position. (2) **Fed three-bloc classification** (categorical): the 25% closest to the United States form the U.S. bloc, the 25% closest to China form the China bloc, and the rest are non-aligned (Airaudo, de Soyres, Richards and Santacreu, FEDS Notes 2025-03-21, Section 3). The ideal point in (1) is the **period mean** of annual values for 2010–2025. The Fed bloc in (2) uses **the BSV 2021 IPD only** (since 2026-08-28; the baseline of the Fed paper is also the 2021 IPD). The mean is not used because the paper stresses sensitivity to the reference year: **48% of the bloc assignment changes with the chosen year**. A comparison of 2021 and 2023 blocs in the same BSV series gives **43.8%** (the Fed’s 48% also re-draws the estimation sample, so the two values are not directly comparable). Averaging or annual recalculation of such a rank-based index would show this instability as noise, so a single reference year is used, as in the paper.

**Reason for excluding the seg index as a continuous axis.** The Fed paper **does not use the level** of `seg = [IPD(s,China) − IPD(s,U.S.)] / [IPD(s,U.S.) + IPD(s,China)]`. It ranks countries by seg, cuts the top and bottom quartiles into bloc dummies and enters the dummies in a gravity equation. Quartile cut-offs are invariant to monotonic transformation, so the concentration of seg near −1 (only 25 of 193 countries are above 0) does not affect the results. On a continuous axis, zero falls at **the midpoint of the U.S. and Chinese ideal points (+0.95)**. The United States is an isolated maximum of the distribution, so this midpoint lies at the top 13% of the world distribution. As a result 87% of countries become negative, which reflects the isolated position of the United States in UN voting space and not alignment with China. The three-bloc classification, the original use in the Fed paper, is used in its place.

**Absolute IPD should not be compared between the United States and China.** For the same reason, the world mean in the BSV 2021 IPD is about 2.6 for `d_US` and about 0.6 for `d_China`. South Korea belongs to **the U.S. bloc** despite `d_US 1.65 > d_China 1.28`, because the cut is made by rank within each pole (Japan, `1.83 / 1.10`, belongs to the U.S. bloc for the same reason; Russia, Brazil and Mexico are non-aligned).

**The bloc view has no regression line and no r.** The horizontal variable is an ordered three-category variable, so a correlation coefficient is not defined for it. Continuous regression is run **only on the BSV ideal point axis**. The bloc view reports the mean and median by bloc and a Welch t-test of the difference in means between the U.S. and China blocs (the two-sample counterpart of the Fed bloc-dummy regression).

**Reason for not using “distance from the United States”.** BSV is a **monadic spatial model** that yields one-dimensional country positions and not a dyadic indicator. The United States is the maximum of the distribution in 15 of the years 2010–2025, so `|U.S. − country|` reduces to **a constant minus the country’s score** (measured correlation **−0.999996**). The dyadic construction adds no information. With a country inside the distribution such as China as the reference, the scale folds and different countries on either side of China receive the same value. **The original scale is therefore used.**

**The vertical scales of the two panels differ.** The United States implemented about 5,000 interventions over the period and China about 1,700. **Heights should not be compared across panels.** Slopes and r are comparable.

**The vertical axis and the regression use counts only.** An earlier version also calculated an **exposure share**, divided by the implementer’s total interventions in the year. This denominator depends on **the implementer’s notice practice** (number of repeated standard notices, number of local government notices) and adds noise unrelated to the horizontal axis. All fractions were removed from the scatter plot and regression.

**Removal of repeated interventions.** Interventions in which the six fields `implementing_jurisdictions`, `affected_jurisdictions`, `intervention_type`, `eligible_firm`, `affected_sectors` and `gta_evaluation` are **all non-missing and all identical** are treated as one programme divided into administrative notices, and one is retained (#DUP_RULE_20260824). **If any field is missing, interventions are not merged**, because matching on missing values would combine unrelated measures. The largest group is 302 USDA production support interventions in 2022, followed by the Treasury Section 1603 renewable energy grants (one programme with different recipients) with 171, 124 and 95. Result (recalculated 2026-08-25 after applying GTA Red+Amber): United States 5,826→3,968, China 1,628→1,530. **Hard-coded agency exceptions (the former USDA rule) were removed.** All views use the three conditions only (industrial policy, Red/Amber, removal of repeated interventions). The 921 interventions in which an agency such as USDA provides a standing programme to recipients (concentrated in 2009–2013) have different destination countries each time and are not merged by the six fields. They are separate shipments, so **the six-field criterion was retained without further merging** (decided 2026-08-25). The CSV produced by `canonical_measures.py` contains this sample (a file in the repository, not a link on the site).

**The slider “Top N countries by trade share”** truncates by trade share. A country without trade cannot appear on the AJ list (USD 1 million rule), so truncation of the sample is preferred to a control variable in the regression.

**Country matching.** GTA provides affected jurisdictions only as **name strings**, so they are joined by name to `Countryname` in BSV (not by ISO code). Country names and ISO3 codes on the screen follow **BSV**. For example, “United States of America” in GTA appears as “United States”. **Jurisdictions that do not vote in the UN have no BSV ideal point and are structurally excluded.** In the sample of U.S. and Chinese industrial policy (since 2010, GTA Red+Amber, 147,795 AJ entries before exclusion rules, recalculated 2026-08-25), **24 jurisdictions and 3,312 entries, 2.24% of the total**, are excluded in this way. Full list (entries): **Hong Kong 2,049**, **Macao 383**, **Taiwan (Chinese Taipei) 240**, New Caledonia 175, Aruba 107, Cayman Islands 106, Bermuda 58, French Polynesia 53, Tokelau 21, British Virgin Islands 19, Palestine 18, Montserrat 15, Netherlands Antilles 13, Saint Helena 11, Niue 8, Greenland 8, Guam 6, Anguilla 6, Cook Islands 4, Turks and Caicos Islands 4, Pitcairn 3, Saint Barthélemy 2, American Samoa 2, Falkland Islands 1. They fall into three groups: (1) **three China-related jurisdictions (Hong Kong, Macao, Taiwan: 2,672 entries, 80.7% of the excluded entries)**, (2) 20 dependent and overseas territories, and (3) one non-member observer (Palestine). Group (1) is a central target of U.S. and Chinese industrial policy, so **particular caution is needed in the analysis of semiconductors and export controls** (Fed IFDP 1408 states the same limitation for Taiwan). A reverse check (BSV countries that do not map to a GTA name) found only **the Federated States of Micronesia**, which was corrected with an alias. **The remaining exclusions all result from the absence of a UN vote and not from name mismatches.**

**⚠ BSV ideal points exist only up to 2025.** If the period includes 2026, the policy data cover part of that year.

## {#composition} Panel 1: Bloc Composition of Affected Countries (Cumulative and Annual)

The **cumulative** mode counts interventions **in force on 31 December of the year**, that is, `date_implemented ≤ year-12-31` and `date_removed` blank or later than that date. The year of announcement does not matter (a measure that began in 2012 and ended in 2020 is counted in the 31 December snapshots of 2012–2019 and not from 2020). An earlier version divided the present value of `is_in_force` by year of announcement and accumulated forward. It omitted measures already removed from years in which they were in force and counted measures still in force in years before they existed. The **annual** mode counts all interventions announced in the year regardless of whether they remain in force (non-cumulative), as in Figures 4–8 of Fed IFDP 1408. #DUP_RULE_20260824 also applies here. The unit of analysis is **one appearance of an affected jurisdiction in an intervention**, and an intervention with several AJs is counted once for each. Each AJ is classified by `seg` rank into the bottom 25% (China bloc), middle 50% (non-aligned) and top 25% (U.S. bloc). The classification is fixed to the BSV 2021 IPD regardless of the year of announcement (since 2026-08-28; before that it was recalculated for each year).

## {#findings} Panel 1: Verified Points

- Jurisdictions in GTA and not in BSV, for example Hong Kong 2,049, Macao 383 and Taiwan 240 entries. (Industrial policy implemented by the United States and China, GTA Red+Amber, recalculated 2026-08-25)
- Duplicate rule: interventions in which six fields (`implementing/affected_jurisdictions, intervention_type, eligible_firm, affected_sectors, gta_evaluation`) are all non-missing and identical.
- 1,035 of 1,628 Chinese industrial policy interventions (63.6%) are implemented by subnational governments. (GTA Red+Amber, recalculated 2026-08-25; 60.8% before the filter)
- The seg index of the Fed (2025) paper is used **by rank and not by level**. The paper cuts the top and bottom quartiles into bloc dummies for a gravity equation. On a continuous axis, zero falls at the U.S.–China midpoint (+0.95) and 87% of countries become negative, so the three-bloc classification is used. Continuous regression applies to the BSV ideal point axis only. (2026-08-24)
- Only **GTA evaluations Red and Amber (discriminatory and potentially discriminatory)** are retained and Green (liberalising) is excluded. This is a minimum criterion used because NIPO strategic motive tags are not in the source data. 7,454 of 7,606 interventions (98.0%) remain. `gta_evaluation` is one of the six duplicate keys, so each duplicate group has a single evaluation and the order of the two steps does not affect the result. (2026-08-25)
- GTA registers AJs in four ways: Targeted (named explicitly), Inferred (entered mechanically if trade in the HS code was USD 1 million or more in the previous year), Excluded (exempted) and Incidental. The checkbox **“Targeted only”** in the scatter plot switches between them (scatter plot only, no effect on bloc composition). The industry (HS2) filter was removed on 2026-10-22. Only 25 U.S. and 13 Chinese interventions are Targeted (after removal of repeated interventions, countries that map to BSV), and more than 99% are Inferred, so the sample becomes very small. `TARGETED_ONLY` in `ip_risk_site.py` remains as a separate build-time switch. (2026-08-25)
- `fed_bloc` and `fed_seg` were **fixed to the BSV 2021 IPD**. Blocs were previously recalculated for each year. A change from the 2021 to the 2023 IPD in the same series moves 41.7–43.8% of countries to another bloc (a magnitude similar to the 48% reported in the Fed paper), so annual recalculation produced noise in which the same country moved between blocs. BSV coverage is most complete in 2021 (193 countries, compared with 190 in 2025), and the baseline of the Fed (2025) paper is also the 2021 IPD. (2026-08-28)

## {#agent1} Panel 1: Operating Sequence of the GTA Update Agent

Runs on schedule every day at 06:00 (Korean time). It is a job separate from Panel 2 and runs in parallel. If one fails, the other and the site deployment continue. The only model is the BERT industrial policy classifier and there is no human decision step.

**0. Preparation: download of the previous data**
- The previous results are downloaded from storage (GitHub Release `state`): the full data (`master.parquet`), the classification cache (`prediction_cache.json`), the state file (`state.json`: data date, number of interventions, date of the last full check), the change reports and the reference data (BSV, IMF DOTS, WDI).
- The server is empty at each run. Without this step the data would have to be rebuilt from 2008.

**1. Collection: changes from the GTA API**
- Monday to Saturday (incremental): only interventions with `last_updated` on or after the previous data date are retrieved. The boundary day is retrieved twice to avoid omissions.
- Sunday (full): all interventions announced since 2008-01-01 are retrieved to detect unannounced changes and deletions. Deletions are identified only in this mode.
- Interventions announced before 2008-01-01 are excluded, to match the range of the full collection.
- On the 4th of each month the reference data (BSV ideal points, IMF DOTS trade shares, World Bank WDI GDP) are also retrieved through their APIs.

**2. Classification: BERT industrial policy classifier**
- Only new or changed descriptions are classified. If the hash of the description is in the cache, the cached value is used.
- Output columns: `D_IP_bert_3` (industrial policy candidate), `D_OTHER_INTENTION_bert_3`, `D_NOT_ENOUGH_INFO_bert_3`, the maximum probability and truncation. The model is a fixed revision of industrialpolicygroup/industrialpolicy-classifier.

**3. Comparison with the previous snapshot**
- New (ID not seen before), modified (ID with changed values) and deleted (Sunday only) interventions are counted. Changes only in `last_updated`, `last_edited` or `latest_action_date` are not counted as modifications.
- If there is no new, modified or deleted intervention, the run ends here. Storage and the data date remain unchanged, and the run summary records “no change” and the number of interventions received.

**4. Stop conditions: checks before the data are overwritten**
- The run stops if any export control type has no intervention in the data, because GTA may have renamed the type.
- The run stops if the total falls by more than 5%, or if the Sunday full check finds more than 500 deletions.
- The run also stops if the column structure differs from the reference or an ID is missing.
- When it stops, storage is not changed and only this job fails. The site is rebuilt with the previous data and the failure is reported by email.

**5. Storage**
- The new full data, classification cache, state file and change report (lists of new, modified and deleted interventions, counts by industrial policy and export control class) are uploaded to storage.

**6. Site: build and deployment**
- After both panel jobs end (also on failure), the site job downloads storage and rebuilds the pages. The Panel 1 views (scatter plot and regression, bloc composition) draw the sample again from `master.parquet` with the conditions industrial policy candidate, Red/Amber and removal of repeated interventions.
- GitHub Pages does not change its content when the same commit is deployed again. On days without code changes a stamp commit is created and deployed.
- At the end a result email is sent (success or failure, number of pending decisions, part of the change report), and old run records and temporary files are deleted.

Notes
- “Data as of” in the footer is the last day on which GTA changes were received. “Last update” below the page header is the last day on which the site was built. On days without changes only the latter moves.
- If GTA enters an intervention announced in the past and sets `last_updated` to the announcement date, the incremental mode does not capture it. The Sunday full check covers this case.

## {#aicooperation} Panel 2: Coding Rules of the Korea–U.S. AI Cooperation Tracker

- Unit of analysis: **one deal is one record** (researcher decision 2026-10-26, schema v2). A deal is one instance of cooperation or commercial transaction between identified U.S. and Korean parties related to AI, semiconductors, data centers, robotics, autonomous driving or AI regulation. An item with a party on one side only is not a deal.
- When the same deal moves to a higher stage (MOU → contract → construction), no new record is created. **The `lifecycle` of the same record is raised and the date column of that stage is filled in.** A new deal with different parties or a different object (product, facility, funds), such as an additional investment or a supply contract for another product, is a separate record. Until 2026-10-25 each announcement was a record and its nature was coded in `form` (declaration, MOU or intent, binding contract, implementation). On 2026-10-26 records were combined by deal (47 → 42, with the former ids in `merged_from`) and `form` was replaced by `lifecycle`. Reason: the structure matches other trackers (GEM, AidData, fDi Markets, M&A databases) and allows implementation to be counted against announcements within a record.
- If an article reports several deals together (summit or package announcement), each deal is a record.
- Data: `data/seed/` (coding confirmed by the researcher, coded 2026-10-22, converted to deals 2026-10-26) and daily automatic proposals (only approved items are applied). Status `confirmed` = confirmed by the researcher (deals approved from model coding are identified by `coded_by`), `rejected` = excluded from the screen.
- Language: the data are recorded in Korean and the screen shows English translations (2026-12-30). Items up to 2026-12-30 use `data/seed/ai_coop/ai_coop_en_20261230.json`. Later items are translated once a day by the model and stored under `en` in `data/ai_coop_state.json`. If no translation exists, the original is shown.
- Model: `claude-opus-5-5`, effort medium, structured output. Prompt v3 (2026-10-26, based on lifecycle). The URL, collection route, length and SHA-256 of the source text used for coding are recorded in the proposal.

### `lifecycle`: Stage Reached by the Deal (5 ordered stages)

| Value | Criterion | Example |
|---|---|---|
| `Rumour` | The deal has been made public and **there is no document signed by both sides**. Joint statements, fact sheets, meeting outcomes and launch of consultative bodies by governments; announcements of investment plans or intention to cooperate by companies; reports of a deal being pursued. U.S. domestic law or policy that affects Korean companies (CHIPS Act) is also coded here | Korea–U.S. leaders’ joint statement; AWS announcement of a USD 5.9 billion investment plan |
| `Signed` | **A non-binding document signed by both sides**: MOU, LOI, cooperation agreement, framework understanding. Partnerships and selections announced jointly without a specified document type are also coded here, because binding terms are not confirmed | Ministry of Science and ICT–OpenAI MOU; Hyundai Motor–NVIDIA partnership |
| `Contracted` | **A binding document concluded**: contract, acquisition agreement, equity investment agreement, establishment of a joint venture, long-term supply contract, licensing agreement, definitive agreement. An MOA or framework contract with explicit binding terms is also coded here. An undisclosed amount is accepted | Samsung–Tesla USD 16.5 billion foundry contract; SK hynix agreement to acquire Intel NAND |
| `Operating` | **Implementation has begun**: disbursement (first payment), start of construction, start of mass production, product release or start of supply, start of service. If the preceding contract is not in the database (before 2016 or not collected), the record starts at this stage once implementation is confirmed | SK hynix HBM supply to NVIDIA; release of the Galaxy S24 with Gemini |
| `Completed` | **The output promised in the deal has been completed**: closing of an acquisition or share purchase, completion or start of operation of a facility, full disbursement of an investment, delivery of the full contracted volume, official declaration of the end. Supply relationships and partnerships without a fixed end remain at Operating | Samsung acquisition of Harman; Hyundai Motor acquisition of Boston Dynamics shares |

- Coding: if the text does not settle the stage, **the lower stage** is chosen and confidence is reduced. The stage **only moves upward**. A downward change occurs only as a correction of a coding error (C, re-examination).
- First observation: a deal enters at the stage first reported (a deal first reported as a signed contract enters at Contracted, with earlier stage dates blank). If the date of a skipped stage is confirmed later, it is added through a C correction.
- Evidence: one press report is sufficient for Rumour. **Signed or above is proposed only with one primary source (press release, filing, government document) or at least two different press reports.** Plans (“mass production planned for 2027”) are recorded in note and do not raise the stage.
- Stage dates `date_rumour`, `date_signed`, `date_contracted`, `date_operating`, `date_completed`: the **announcement date** (YYYY-MM-DD) on which the stage was reached. Blank if not reached or skipped. `date` is the earliest of these (date of first observation) and determines the position on the timeline and `administration`.

### `canceled`: Cancellation (0 / 1)

- 1 if **official withdrawal, cancellation, failure or end of the relationship** is confirmed, otherwise 0. The date of cancellation is `date_canceled`.
- `lifecycle` **remains at the stage reached** at the time of cancellation, so that the stage of failure can be counted. Delay, reduction and rescheduling are recorded in note and are not cancellations.
- There is no rule that treats a deal without progress as canceled (GEM uses shelved after two years and cancelled after four). Cancellation is confirmed only by reports.

### Stage Transition Table (Table 4) and Deal List

- A deal is entered at the stage first reported. A deal that starts at Contracted is one whose earlier stages were not observed. Recent deals have had less time to move to a higher stage (right censoring).
- In the deal list one record is one deal and column names are the variable names of the data. The Excel file contains all variables of `data/ai_coop_events.json` and excludes rejected items.

### Other Fields

| Field | Value | Criterion |
|---|---|---|
| `track` | Government–government / Government–private / Private–private | Determined mechanically by the type of the parties on both sides (type in the organisation list `data/ai_coop_orgs.csv`) |
| `sectors` | AI data centers; Physical AI and robotics; Trade and regulation; Foundry; Semiconductors and memory; AI models and software; Security and defense; Power and infrastructure; Talent | Multiple values allowed. The matrix counts each sector, so the sum over sectors can exceed the number of deals |
| `amount_usd_bn` | Unit: USD 100 million | Deal amount only. Enterprise value, package totals, total investment plans and conversions from won are recorded in note. Estimates are marked with `amount_is_estimate` and not summed. When the amount is fixed at a higher stage, the value is updated and recorded in `updates[]` |
| `source_grade` | 1 / 2 | 1 = primary announcement by a government or company (press release, filing, newsroom), 2 = press report |
| `administration` | Obama / Trump, first term / Biden / Trump, second term | By inauguration date of the U.S. President, calculated from `date`. Dotted lines on the timeline |
| `confidence` | 0–1 | Confidence of the model. Maximum 0.5 for paywalled articles coded from the title only |
| `merged_from` | List of former ids | ids of former event records merged into this record in the conversion of 2026-10-26. The coding before conversion is in `archive/ai_coop/` |
| `updates[]` | date, field, old, new, evidence, proposal_id | History of stage changes, cancellations and corrections. One line for each change |

## {#agent} Panel 2: Operating Sequence of the Korea–U.S. AI Cooperation Update Agent

Runs once a day at 06:00 (Korean time) without manual operation. It is a job separate from Panel 1 and the two do not affect each other. The model only makes proposals, and the event data change only with the approval of the researcher.

**0. Preparation: previous results and researcher decisions**
- The event list and proposal list are downloaded from storage (GitHub Release `state`). The server is empty at each run.
- Decisions submitted by the researcher on the Review page (GitHub Issue, or `data/ai_coop_decisions.csv`) are read and applied.
  - Approve: a new event is added (A) or an existing event is changed (B, C). If the comment contains a correction, the model changes the values accordingly and records the basis (the researcher’s comment has priority). If this fails, nothing is applied, the proposal remains pending and the card shows “Not applied” with the reason.
  - The `track` of an approved deal is determined again from the type in the organisation list. C (re-examination) changes only amount, date, parties, stage (lifecycle), stage dates, track, sector, title and summary.
  - Reject: recorded only.
  - Defer or Other: the card remains on the next day with the comment.
- Processed Issues receive a comment with the result and are closed. Pending proposals on the same deal are merged.

**1. Task A: search for new events (last 2 days)**
- Search: a list of queries (for example, Korea–U.S. AI cooperation, NVIDIA Korea, Samsung Nvidia) is sent to Google News (Korean and English) and Bing News to collect articles of the last two days.
- First filter: an article is retained if the title or summary contains both a U.S. and a Korean organisation on the organisation list (`data/ai_coop_orgs.csv`) and one of the terms AI, semiconductor, data center, robot, autonomous driving, foundry, GPU or HBM. Articles already seen are removed.
- Removal of duplicates: articles are merged as the same deal if at least half of the organisations on each side overlap and publication dates are within ±3 days. The earliest article is the main source and the others are attached as other articles. Articles that contain only names outside the organisation list are not merged.
- Source retrieval (researcher instruction 2026-10-24: Google News is a collection point and not a source): if **an official government document or the original company press release** on the same event is found, it becomes the primary source and the article is kept as a secondary source. Without an official original, the order is the article itself → another free source on the same event (including Wayback) → title only (maximum confidence 0.5). This rule does not apply to the check of existing events (step 2), where the retrieved article is itself the object of coding.
- Coding: main articles (at most 20 a day) are read and coded into date, stage (lifecycle), track, sector, parties and amount. If coding shows the same deal, records are merged again. Overlap with an existing deal is marked as a possible duplicate (the next stage of an existing deal is handled as an update in step 2).

**2. Tasks B and C: check of all existing events**
- Search: for every confirmed event a query is built from the parties and title, and articles since the last check are searched in Google News (Korean and English). The search does not call the model, so the number of events is not limited.
- Coding: only events with a new article are passed to the model (at most two articles for each event). The model reads the existing record with the article and selects one relation.
  - Unrelated, or further reporting on the same event: no proposal.
  - Higher stage of the same deal (Signed → Contracted → Operating → Completed) or cancellation: **B, update**. On approval, `lifecycle` and the stage date (or `canceled`) of the same record change. No new record is created.
  - A separate new deal between the same parties (additional investment, other product or facility): “Add new deal” within a **B** proposal. On approval one record is added.
  - A fact stated in the article differs from the existing coding (amount, date, parties, stage, track, sector): **C, re-examination**.
- Limits: existing coding has been confirmed by the researcher, so a different possible interpretation of the same fact is not a ground for re-examination. Reports of plans do not raise the stage. Deals without new articles are not examined again.
- Explanation: each proposal has three parts: (1) reason for review, (2) existing coding and search result (agreement, difference, quotation from the article), (3) recommended change (target stage and date, cancellation, or field and value).
- Limit: at most 60 model calls a day including Task A. If the limit is reached, the remaining events are checked first on the next day.

**3. Publication: decision requests**
- The day’s proposals are added to the proposal list and uploaded to storage with the event list. Titles, summaries and notes without an English version are translated in a separate call after the proposals are complete (since 2026-12-30). The translation does not affect coding.
- The site is rebuilt and deployed: timeline and tables (`aicooperation.html`), event table and Excel (`records.html`, `aicooperation_events.xlsx`), cards for Approve, Reject, Defer and Other (`review.html`).

**4. Email**
- A result email is sent, with success or failure and the number of pending decisions in the subject and the `review.html` link and a summary in the text. On days of failure the failure is reported.
- Old run records and temporary files are deleted.

Researcher cycle
- Email → select Approve, Reject, Defer or Other on each card in `review.html` and enter a comment → “Submit to GitHub” → applied in step 0 on the next day → the result remains in the Issue comment and in `updates` of the event table.

## {#subseacables} Panel 3: Securitization of Subsea Infrastructure

On 2026-12-23 four pages (U.S.–China, UK–U.S., Figure, Figure 2) were combined into `subseacables.html`. The previous pages and formulas are in the git history (commit 5d38b97). Calculation: `subsea_panel_prep.py` (standard library). Page: `subsea_site.py`. Result: `data/seed/subsea/subsea_panel_20261223.json`.

**Data.** All figures cover the world. Of 716 TeleGeography cables, 380 have a ready-for-service year and land in at least two sovereign states (including 67 planned). Retired cables that are not on the present map are missing (survivorship bias). Hong Kong is assigned to China, and overseas territories such as Guam to the sovereign state. There are three direct U.S.–China links, TPE (2008), AAG (2009) and NCP (2018), and no new one since 2018. They match the three cables that FCC 24-119 (2024, pp. 10–11) lists as U.S.-licensed cables landing in a foreign adversary country (by licence, which does not prove actual operation). AAG reaches Hong Kong through Southeast Asia and may not count as a direct link under a narrow definition.

**Previous figures.** The Pacific figures, clusters and the comparison of direct and indirect links were removed from the page. The figures, formulas and tests are in the git history (commits 20977f5, 9b3b8db).

**Periods** (supplementary analysis of Figure 2). 2000–2018 extends to the ready-for-service year of the last direct link, NCP. 2019–2026 covers cables ready for service (including those planned for 2026). 2019–2030 includes planned cables. The periods differ in length (19 and 12 years), so shares should be read before counts.

**1-1 Global Subsea Cable Network.** Left: 157 cables, 2001–2018. Right: 153 cables, 2019–2030. Only cables that entered service in the period are counted, and the counts are not cumulative. Of the 153 cables, 67 are planned and may be delayed or canceled. The periods also differ in length (18 and 12 years). Country positions and the scales of circles and lines are the same in both figures. Cables landing in the United States rise from 35 to 44, those landing in China fall from 12 to 5, and those landing in both fall from 3 to 0.

Line = two countries reached by the same cable, width = number of such cables, circle size = square root of the number of cables landing in the country. Positions come from a force-directed layout of the network over the whole period (ForceAtlas2, Jacomy et al. 2014; for the layout only, each cable has the weight 1/(landing countries − 1)). The layout was rotated so that the United States is on the left and China on the right and stretched to the screen ratio, so direction and distance are not measured. Kazakhstan and Azerbaijan (one cable), separate from the main network, are placed at the upper left. U.S. lines are blue, Chinese lines red, and all others (including U.S.–China lines) grey.

**1-2 Changes in China’s Subsea Cable Connections.** Cables that entered service in 2010–2013 and 2014–2017 are compared in the layout of Figure 1-1. Red = countries connected by a cable landing in China (including Hong Kong). Connected countries rise from 6 to 21.

- New cables landing in China fall from four (ASE, CSCN, SJC, TSE-1) to two (APG, AAE-1). Most of the added countries come from the single cable AAE-1 in 2017. Without it the number is 7.
- Years are ready-for-service years. Contracts usually precede them by several years, so the timing alone does not show a response to the Snowden disclosures of June 2013. The Belt and Road proposal of autumn 2013 falls in the same period.
- Cables built or owned by Chinese companies that do not land in China (such as PEACE) are not marked in red.

**2 Communication Demand and Subsea Cable Capacity.** Top: United States. Bottom: China. Vertical axis = total design capacity of cables landing in both the country and the partner (Tbps, log scale, 0 on the axis). Horizontal axis = proxy for communication demand (log scale), selected with the buttons. GDP = partner GDP (IMF). Digital trade = exports and imports of digital services with the partner. For both countries, balanced values of WTO-OECD BaTIS (BPM6, November 2026 edition) are summed over insurance, financial, intellectual property, telecommunications, computer and information, other business, and personal, cultural and recreational services (`data/seed/subsea/subsea_batis_20261223.json`). Open circles 2018, filled circles 2025. Names are written from the largest GDP downward where they do not overlap.

- Neither measure is actual traffic. Trade values include financial services, intellectual property charges and management services, so countries affected by taxation, such as Ireland, appear large. No public data on bilateral traffic were found.
- Capacity is design capacity at the ready-for-service date and does not include upgrades or lit capacity. Older cables have been upgraded many times over (AC-1 from 0.14 to 5.6). This also explains the low value for Germany (0.14). The value therefore indicates the scale of cables laid by that year and not actual capacity in that year. A cable landing in several countries is counted in full for each, so values are upper bounds. Values, sources, types and upgraded capacity are in `data/seed/subsea/subsea_capacity_20261223.json`. Twelve cables from around 2000 use the maximum capacity in the FCC table (Potential Max Capacity, DOC-242532A10, Appendix Table 7). TGN-Atlantic combines north and south. The PCCS value was confirmed only in a search extract. BRUSA uses the operator’s figure of 138 (another source gives 108).
- The FCC reports total available capacity of U.S. international submarine cables of 412 Tbps at the end of 2017 and 7,437 Tbps at the end of 2024 (DA 25-1072, Table 4; most values by cable are not public and the definition changed in between). The U.S.–China cable TPE is reported at 7.01 Tbps at the end of 2024, so direct links have not disappeared.
- Of 74 cables landing in the United States or China up to 2025, 9 are excluded from the sum, because capacity was not found or is not comparable, as with Crosslake, which crosses a lake (2,400 Tbps), and KetchCan1, for which only an upper bound exists. Ten countries for which capacity is unknown for more than half of the cables (Canada, Cuba, Caribbean island states) are not drawn.
- BaTIS combines reported and estimated values. China reports no values, and about 93% of rows with China as reporter are gravity model estimates. The share of value based on partner reports is 82% in 2018 and 47% in 2025. The gravity model estimates from economic size and distance, so these data are not used as evidence on the relation of Chinese trade to distance or GDP. U.S.–China trade rises from USD 37.4 billion to USD 51.3 billion in BaTIS and from USD 26.0 billion to USD 32.4 billion in BEA data of the U.S. Department of Commerce (`archive/subsea/subsea_bea_20261223.json`), so levels differ.
- U.S.–China: 78.0 Tbps in 2018 (NCP 70, TPE 5.12, AAG 2.88) and 78.0 Tbps in 2025. NCP entered service in 2018, so with 2017 as the base year the value rises from 8.0 to 78.0. A shift of one year reverses the conclusion, and this is stated together with the result. Over the same period the value rises from 95 to 847 for the United Kingdom and from 150 to 795 for Japan.
- Rank correlations in 2025 (countries with a cable): United States, GDP 0.58 (47 countries), trade 0.58 (44). China, GDP 0.47 (24), trade 0.61 (24). With upgraded capacity: United States 0.56 and 0.56, China 0.29 and 0.39. With BEA data for U.S. trade: 0.52 (34). China has the largest GDP among U.S. partners, and its capacity is about one tenth of that of the United Kingdom (847) and Japan (795).

**Supplementary analysis of Figure 2 (not on the page).** Calculation of an earlier page based on the counts of 380 cables worldwide. The questions are whether demand explains the halt in direct links and from when the deviation began. The form follows the placebo test for a single treated unit, which repeats the same calculation for all other units (Abadie et al. 2010, Figure 4). Synthetic control itself was not used (small counts with many zeros). GDP is a proxy for communication demand and not traffic. For each period `new direct cables ~ Poisson(exp(a + b ln GDP))` is estimated without China, the expected number is spread evenly over the years, and the difference from the actual number is accumulated. China’s gap is −0.2 in 2018 and −7.6 in 2030. The change after 2018 is the lowest of 143 partners (1/143). The gap at zero cables grows with GDP, so part of the rank reflects size.

Sequential test (Spiegelhalter et al. 2003, detection of a fall to half of the expected number, accumulating 0.5E − ln2 × O each year from 2000): 1.99 in 2026, alarm threshold 2.94 (5%). With planned cables it exceeds the threshold at 3.24 in 2030. Cables in service alone therefore do not yet exclude chance. If the period 2019–2026 is treated as fixed in advance, the expected number is 5.0 and the actual number 0 (probability 0.7%), but 2019 was chosen after observing the last direct link, so this value is overstated.

| Model | 2000–2018 expected (actual 3) | 2019–2030 expected (actual 0) | Probability of 0 |
|---|---|---|---|
| GDP | 3.2 | 7.5 | 0.1% |
| GDP + distance | 2.3 | 6.7 | 0.1% |
| All pairs worldwide, country fixed effects + distance | 1.9 | 0.7 | 51% |

The first two models show that China is below the level expected from its size among U.S. partners. The third absorbs the decline in China’s new cables as such, so the expected number falls to 0.7. These data alone therefore do not distinguish a deviation specific to the U.S.–China pair from a contraction for China as a whole. Probabilities assume that the model is correct and cables are independent. Germany, India and Italy are also at zero, partly because they are reached through neighbouring countries.

**3 Geographic Distance and Subsea Cable Capacity.** Horizontal axis = great-circle distance between capitals from the United States or China to the partner. The vertical axis and circles are as in Figure 2. Blue = United States, red = China. Distance is not political distance (such as UN voting).

| Rank correlation of distance and capacity | Countries | 2018 | 2025 |
|---|---|---|---|
| United States, countries with a cable (from Washington) | 47 | -0.05 | 0.14 |
| United States, countries with a cable (from the nearest landing hub) | 47 | -0.01 | 0.16 |
| United States, all | 136 | -0.10 | -0.10 |
| China, countries with a cable | 24 | -0.51 | -0.51 |
| China, all | 146 | -0.48 | -0.48 |

The landing hub is the nearest of Los Angeles, New York and Miami. Countries with a cable = countries with a shared cable by 2025. For China, capacity is larger for nearer countries. For the United States there is no clear relation in either year. With upgraded capacity in 2025 the results are similar (United States −0.09, China −0.64). A cable landing in several countries is counted for each, so points are not independent. The 40 Tbps for countries distant from China (Europe, Middle East) all come from the single cable AAE-1.

**4 Timeline of U.S.–China Subsea Cables.** Drawn from 2017. Points = ready-for-service years of all cables landing in the United States or China. Red X = U.S.–China routes for which the U.S. application was withdrawn, placed at the date on which the applicant notified the FCC (not the planned ready-for-service year): PLCN Hong Kong segment 2020-08-27, Bay to Bay Express 2020-09-10, HK-G (Guam–Hong Kong) 2020-11-06, HKA 2021-03-09 (FCC 24-119, p. 13 note 61 and p. 14). Only the Hong Kong segment of PLCN was removed, and the Taiwan and Philippines segments were licensed in 2022. CAP-1, which changed Bay to Bay Express to a U.S.–Philippines route, was also withdrawn on 2022-04-19 and is excluded because it is not a U.S.–China route. The withdrawal documents give no reasons. Tariff war = effective date of the first U.S. Section 301 additional tariffs (2018-07-06, 83 FR 28710). Last licence for a direct link = NCP landing licence (2017-01-12). 2026.11 is the implementation plan for new-generation communication networks issued by the Ministry of Industry and Information Technology and two other ministries (2026-11-17), which includes construction of a BRICS subsea cable network. The figure shows the order of events and not causation. The number of U.S.–China cables is a joint outcome of both countries and does not show which moved first, so only the dates of documents and decisions attributable to one side are read. Events were selected by the researcher and are not exhaustive. Several years pass between a licence application and entry into service.

**Precedent.** The global network in Figure 1 extends the 2019 network of Pike (2022) to plans for 2030.

## {#researchsecurity} Panel 5: Cross-National Policy Comparison of Research Security

Added 2026-12-21, restructured 2026-12-30. Cases: the United States, Australia, Canada, France, South Korea, Japan, the United Kingdom, Germany, the Netherlands and the EU. Data: `data/seed/research_security/research_security_20261230.json`. Code: `pages/research_security_site.py`. Only shades of grey and the blue of the United States are used.

### Upstream Extension

**Figure 1 Upstream Extension of Economic Security.** The figure does not plot data values, and the number and width of lines do not represent quantities. “Upstream extension” is a term introduced in this project. Established related terms are the securitisation of science, technology and innovation (OECD STI Outlook 2025) and, for the stage itself, upstream research. The argument rests on the following points.

1. Export controls apply to items and investment screening applies to transactions.
2. DIUx (2018, pp. 23–24) considered that U.S. investment screening at the time did not cover joint ventures and minority stakes without control, and that export controls, centred on items, were not designed for early-stage technology and investment. Even with stronger investment screening, transfer through joint research, personnel and funding does not take the form of a transaction (this sentence is an interpretation).
3. At earlier stages, objects are more dispersed and uses are not fixed, which makes control by lists difficult. JASON (2019, pp. 31–36) considered control of basic research by field difficult and proposed disclosure requirements and risk assessment. The form of control differs: control lists at the trade stage, case-by-case review at the investment stage, and disclosure and risk assessment at the research stage.

Counter-evidence and limits: the United States already addressed open research and classification in NSDD-189 (1985), so research controls are not described as new. The argument relies mainly on U.S. literature, and its application to other countries has not been verified.

Actual starting dates are given for reference only (“Notes to Figure 1” at the bottom of the page).

| Instrument | Criterion | Date |
|---|---|---|
| Downstream (trade): strategic goods export controls | Common starting point of export controls based on multilateral control lists | Wassenaar control lists in effect 1996.11. EU dual-use regulation applied 1995.07 |
| Midstream (investment): investment screening | First measure to name advanced or security-sensitive technology as subject to screening of foreign investment | Effective date. Promulgation date for South Korea |
| Upstream (research): research security | First guideline or scheme applied by the government to research institutions or researchers | Date of announcement for guidelines, promulgation for laws |
| Downstream expansion: emerging technology export controls | First measure to control quantum, semiconductor or AI items outside the multilateral lists | Effective date |

Investment screening precedes research security in 7 of 10 cases, and in 5 if the criteria for South Korea and the United Kingdom are changed. Emerging technology export controls are later than research security in 8 cases. Controls at later stages remain in place after the extension to earlier stages.

### Cross-National Interaction

**Figure 2 Alignment and Emulation.** The figure presents the hypothesis that, where no agreed standard exists at the research stage, countries adjust to the standard of a counterpart that requires it (alignment) and, without such a counterpart, refer to schemes established earlier (emulation). The distinction between channels of policy diffusion draws on Dobbin, Simmons and Garrett (2007). Country positions are the same in both diagrams, and distance and position have no meaning. Pointing at a country name shows only its links.

Lines for alignment: a research security clause in a Technology Prosperity Deal with the United States; a member state document that refers to EU norms; a document that refers to G7 norms. Dotted line = member for which no reference was found in the documents examined. South Korea is not a G7 member, and its document refers to G7 norms, so the line is solid. Agreements and references are circumstantial and do not directly measure U.S. pressure or demands.

Lines for emulation: an official document that names another country’s research security scheme as an example. Arrows point to the country referred to, and circle size is the number of referring cases. They are not evidence of causation. The absence of a line does not mean the absence of a reference. The United Kingdom is based on the guidelines of its universities association and Germany on the recommendations of its science council.

### Cross-National Comparison

**Figure 3 Threat, Strategy, and Governance: Commonalities and Differences.** Cases are coded on two criteria for each dimension, six in total. Each criterion is binary. Bar = criterion met. The number at the bottom is the number of cases that meet it.

| Dimension | Criterion | Left or bottom | Right or top |
|---|---|---|---|
| Threat | Object at risk (horizontal) | Security-centred: economic loss absent or mentioned only as a consequence | Economic security: economic security or economic interests in the definition or purpose of research security |
| Threat | Source of threat (vertical) | Country-agnostic: no country named, or anonymised | Country-specific: named in at least one of a law, research security document, national strategy or intelligence service document |
| Strategy | Scope of protection (horizontal) | Research in general | Designated fields, zones or projects |
| Strategy | Response (vertical) | Risk management: research proceeds if measures to reduce risk are in place | Restriction: funding or access is refused if set conditions are met |
| Governance | Decision-maker (horizontal) | Research institution | Government or funding agency |
| Governance | Binding force (vertical) | Recommendation or agreement | Law or funding condition |

Types are defined by the two criteria of strategy: broad-scope restriction (United States, Australia), targeted restriction (Canada, France), targeted risk management (South Korea, Japan) and self-governed risk management (United Kingdom, Germany, Netherlands, EU). In the first three types the government makes the decision and imposes obligations. Restriction and designation partly presuppose a government decision, so this correspondence involves some definitional overlap. The coding is preliminary and precedes review by a second coder. A solid outline marks a criterion that is met and would not be met under a different standard. A dotted outline marks a criterion that is not met and would be met under a different standard.
