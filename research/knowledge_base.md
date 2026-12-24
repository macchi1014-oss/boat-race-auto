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

## Validation rules for future notes
1. Separate facts available before betting close from post-race facts.
2. Record source, observation window, sample size, exclusions, and calculation method.
3. Treat venue/operator descriptions as hypotheses, not measured predictive effects.
4. Require chronological holdout testing; never use random splits that leak future conditions.
5. Report hit rate, ROI/profit, calibration, and longshot performance separately.
6. Keep production predictions unchanged until an independently validated improvement is approved.
