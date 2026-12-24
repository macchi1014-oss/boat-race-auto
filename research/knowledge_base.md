# Boat Race Research Knowledge Base

Research-only notes. These findings are hypotheses and reference material, not production prediction rules. Do not change production logic or tickets from this file without separate validation and approval.

Last updated: 2026-12-25

## Batch 001 — Start reproducibility, venue conditions, official data

### 1. Exhibition ST is not a reliable direct substitute for race ST
- Source: https://boat-ai-lab.com/research/exhibition-start-vs-race-start/
- Reported sample: 2022–2025, about 331k–333k boats/year.
- Reported exhibition ST vs race ST correlations: 0.043–0.048 by year; excluding F/late starts, 0.067–0.073.
- Reported exhibition-entry vs actual-entry agreement: 94.3–94.9%.
- Interpretation: entry reproducibility and start-timing reproducibility are different. Do not simply rank race ST by exhibition ST.
- Hypotheses to test:
  1. Keep each racer's historical race ST distribution separate from today's exhibition ST.
  2. Estimate racer-specific exhibition-to-race ST relationship only with adequate sample size and out-of-time validation.
  3. Distinguish exhibition responsiveness from race-ST stability; they are different traits.
- Evidence grade: B/C (independent secondary analysis; method described, but verify raw-data reproduction before adoption).
- Status: research only; not adopted.

### 2. Racer-specific exhibition responsiveness and race-ST stability are distinct
- Source: https://boatracedata.com/research/racer-start-types
- Reported analysis: 1,189 racers with 500+ exhibition/race ST pairs; median racer-level correlation reported as 0.026.
- The article separates racers whose race ST responds somewhat to exhibition ST from racers whose race ST is consistently stable.
- Interpretation: a single “start ability” score may conflate at least two different characteristics.
- Hypotheses to test: create separate features for (a) exhibition-to-race responsiveness and (b) race-ST dispersion/consistency; shrink noisy racer estimates toward population/venue priors.
- Evidence grade: C (secondary analysis; verify sample windows and reproduce).
- Status: research only; not adopted.

### 3. Venue conditions need venue-specific interaction terms
Official venue explanations provide candidate mechanisms:
- Toda: https://www.boatrace-toda.jp/data/suimen_guide.html
  - Narrow course/water geometry and wind direction are described as relevant to inside-course performance and turn space.
- Marugame: https://www.marugameboat.jp/01suimen/01suimen.htm
  - Tide/current direction is described as affecting start timing and water conditions.
- Tokuyama: https://www.boatrace-tokuyama.jp/sp/index.php?page=datafile-suimen
  - Generally sheltered/steady conditions; rising tide combined with stronger wind is described as creating roughness and more opportunities for 2/3-course sashi.
- Wakamatsu: https://www.wmb.jp/modules/datafile/?page=index_suimen
  - Tide phase and season/wind are described as changing the balance between inside and outside attacks.
- Karatsu: https://www.boatrace-karatsu.jp/modules/datafile/?page=index_suimen
  - Morning-to-afternoon wind changes are described; also notes pit position changed in Dec 2025, so historical comparisons should account for the course-layout change.
- Interpretation: avoid one nationwide wind adjustment. Candidate features include venue × wind direction/speed, venue × tide phase, time-of-day × wind, and structural changes to the venue.
- Evidence grade: A for venue-published descriptions; causal/predictive strength remains unproven.
- Status: hypothesis only; validate with official race records and date/time-aligned weather/tide data.

### 4. Official data is a reproducible long-term foundation
- Official downloads: https://www.boatrace.jp/owpc/pc/extra/data/download.html
- Official data index: https://boatrace.jp/owpc/pc/extra/data/index.html
- The official site provides racer half-year/term records (2002 onward), nationwide race results, and program/entry data.
- BoatAi DB data-method page: https://boatrace-db.jp/about/data/
  - Describes its use of official race-result, program, and racer-term downloads.
  - Race results include finish, decision method, start timing, exhibition time, race time, payout, popularity, and weather; program data includes racer class/branch, national/local rates, motor/boat numbers and rates, and current-series results; term stats include course-entry counts, place rates, and average ST.
- Interpretation: use official downloads as a reproducible baseline and secondary databases as convenience/derived-feature sources. Record extraction timestamp and field availability to prevent look-ahead leakage.
- Evidence grade: A (official data catalog and documented source methodology).
- Status: source inventory; not a model change.


## Batch 002 — Motor maintenance, parts changes, and hidden start distributions

### 1. Parts changes are a confounded signal, not a direct negative/positive feature
- Source: https://tb-yosou.jp/news/column/83
- Reported sample: 18,404 races with a parts change vs 312,220 without; reported win rate 14.7% vs 16.7%.
- The article reports some variation by part type, with piston-ring changes performing better than several major engine-part changes in its sample.
- Critical caveat: parts are changed because an engine may already have a problem, so the comparison is confounded by indication. The lower win rate does not prove that the change caused worse performance. Conversely, an improvement after the change does not prove causality.
- Research hypotheses:
  1. Treat part type and number of parts changed separately, not just a binary flag.
  2. Compare the same motor before/after maintenance while controlling for racer, venue, course, opponent strength, weather, and race number.
  3. Measure post-change exhibition and race performance relative to the motor's own prior baseline and venue/field baseline.
  4. Separate scheduled/precautionary maintenance from damage-related repair where the data allows.
- Evidence grade: C (secondary aggregate analysis; underlying data and confounding controls need verification).
- Status: research only; no blanket downgrade rule.

### 2. Official venue maintenance logs can expose motor history beyond current motor win rate
- Source: https://www.boatrace-toda.jp/data/motor_mente.html
- The Toda official site publishes intermediate motor maintenance with maintenance date, motor number, first-use date, and parts/maintenance details.
- Research use: build a dated motor timeline and align each maintenance event to later starts; distinguish pre-event and post-event observations.
- Limitation: this is venue-specific and should not be assumed to exist in a consistent machine-readable form for all 24 venues.
- Evidence grade: A for the published Toda record; predictive effect untested.
- Status: source inventory; not a model change.

### 3. Boat Race Biyori exposes useful distributions, not just averages
- Source: https://www.kyoteibiyori.com/vup/
- Feature notes include ST distribution in 0.05-second bins and ST-order distributions, plus parts-change history and racer recent-start details.
- Research hypotheses:
  1. Compare mean ST with median, spread, fast-start frequency, and top-ST frequency.
  2. Test whether a racer with ordinary mean ST but a heavier fast-start tail creates more early-race disruption.
  3. Estimate these distributions separately by actual entry course and recent time window.
- Evidence grade: A for feature existence as described by the service; predictive value untested.
- Status: research only.

### 4. Parts-change records need post-change confirmation
- Sources: https://www.heiwajima.gr.jp/sp/h_jump/help.htm ; https://www1.heiwajima.gr.jp/help/help.htm
- Heiwajima's official help describes the parts-change field and the displayed current-series ST and body/adjustment information.
- Research hypothesis: a parts-change event should be treated as a reason to re-evaluate the motor using subsequent exhibition/series evidence, not as an automatic inclusion or exclusion.
- Evidence grade: A for field definitions; outcome relationship untested.
- Status: research only.

### 5. Motor performance is racer- and context-dependent
- Source: https://kyotei-mania.com/motor-analysis
- The article notes that motor win rate is partly affected by the racer using it, and that a motor's compatibility with one racer may not transfer to another.
- Research hypotheses:
  1. Separate motor historical performance from racer-specific interaction.
  2. Use motor performance adjusted for racer strength and course/venue context.
  3. Shrink estimates for newly introduced motors with few starts.
- Evidence grade: C (educational secondary source; the statistical claim needs independent testing).
- Status: research only.

### Batch 002 validation warning
Parts-change associations are especially vulnerable to reverse causality: poor performance or damage can trigger maintenance. Do not interpret raw before/after differences or pooled win-rate differences as causal effects. Use event-aligned comparisons, controls, and chronological holdouts.

## Validation rules for future notes
1. Separate facts available before betting close from post-race facts.
2. Record source, observation window, sample size, exclusions, and calculation method.
3. Treat venue/operator descriptions as hypotheses, not measured predictive effects.
4. Require chronological holdout testing; never use random splits that leak future conditions.
5. Report hit rate, ROI/profit, calibration, and longshot performance separately.
6. Keep production predictions unchanged until an independently validated improvement is approved.
