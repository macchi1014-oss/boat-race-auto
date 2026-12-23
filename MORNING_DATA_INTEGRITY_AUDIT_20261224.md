# Morning Data Integrity & Holdout Design Audit — 2026-12-24

Research-only. This audit inspects the current `research/multi-team-pilot` branch. No production code, main branch, or PR merge was changed.

## 1. Public source availability checked on 2026-12-24

- BOAT RACE official download page lists racer half-year term archives, race results, and program data. This supports the historical term panel and race-label sources.
- The official OpenAPI successor documents programs, preview, and result data. Its schema explicitly warns that historical preview files contain the final re-collected values and may differ from what was visible before the deadline. Therefore historical preview values must not be represented as exact pre-race snapshots unless the repository's provenance field independently verifies a captured snapshot.
- The previous Results-only OpenAPI repository is marked deprecated; it remains available but points users to the successor API. Do not build new dependencies on the deprecated endpoint.

## 2. Existing term-change data and temporal integrity

Inspected:
- `data/racer_term_development/official_racer_term_development.json`
- `racer_term_features.py`
- `racer_term_growth_forward_validation.py`
- `data/racer_term_growth_forward_validation.json`

Recorded source inventory:
- 26 official term archives, 2014後期 through 2027前期.
- 2,267 racer identities in the panel.
- 41,862 term-panel rows.
- 39,572 term-comparison rows.
- 37,853 comparisons with at least 20 starts in both terms.

Temporal guard in `latest_available_development` selects only rows whose effective date is on or before the target race date. The helper maps 前期 to Jan 1 and 後期 to Jul 1. The 2027前期 panel therefore must not enter a December 2026 race feature. The validation source reports a strict effective-date cutoff; retain this guard in all downstream experiments.

## 3. Existing chronological holdout: integrity and limits

Current committed result:
- 3,049 source six-boat races / 18,294 source boat rows.
- 9,430 eligible boat rows.
- 1,714 eligible paired races, 2026-11-25 through 2026-12-14.
- Train: 872 races on 2026-11-25 through 2026-12-08.
- Later-date test: 842 races on 2026-12-09 through 2026-12-14.

Test result (ability-only vs ability + current-course growth):
- Top-1 winner inclusion: 20.92% vs 19.82% (−1.10 percentage points).
- Top-2: 38.78% vs 40.07% (+1.29 pp).
- Top-3: 59.42% vs 58.52% (−0.90 pp).
- Race-row bootstrap 95% intervals cross zero for all three deltas.

**Disposition:** no reliable overall ranking lift. Keep ability-only as the diagnostic reference; do not promote the course composite.

## 4. New code-level quality finding: uncertainty is clustered by date

The current `bootstrap_ci` resamples individual race deltas, not whole dates. Yet all races on a date share venue conditions, weather regimes, and data-acquisition context. The test period has only six dates. Row-level bootstrap can therefore understate uncertainty when within-day outcomes are correlated.

The script also selects the course weight using training top-1, top-2, then finish-rank tie-breaks, but reports a conventional race-level interval on the later holdout. This is a reasonable first chronological split, not a complete robustness analysis.

**Required next experiment:** keep the existing date split and frozen selected weight unchanged, then add:
1. equal-date-weighted deltas (already reported) as a descriptive sensitivity;
2. date-cluster bootstrap by resampling the six test dates with replacement and including all races within each sampled date;
3. leave-one-date-out sensitivity;
4. venue-stratified test counts and deltas, with small cells labelled insufficient rather than interpreted;
5. duplicate-key and six-boat completeness checks on the source race ledger.

Do not retune weights against the test set. If the race ledger cannot be independently regenerated, preserve that limitation rather than infer missing provenance.

## 5. Non-lane-1 axis data preparation status

The existing frozen axis-switch audit remains the paired forward source for this branch. Keep complete dates separate from partial tail dates. Do not mix partial dates into aggregate performance. Any new axis policy must use a chronological training window, freeze the rule, and then evaluate on later dates without threshold tuning.

## 6. Actions / repository state

- Inspected current branch workflow definitions and latest Actions run list.
- The research-team pilot defines four isolated deterministic Python specialist jobs (racer/form, race-flow, first-axis reliability, risk/robustness), with `max-parallel: 4`. These are not four autonomous LLM agents.
- PR #44 is open and unmerged; its description explicitly labels the pilot deterministic Python research, not autonomous LLM agents.
- No Actions run was launched by this audit.
- No main/prod change and no PR merge.

## Sources checked

- Official BOAT RACE data downloads: https://www.boatrace.jp/owpc/pc/extra/data/download.html
- Official BOAT RACE data information: https://boatrace.jp/owpc/pc/extra/data/index.html
- OpenAPI successor README: https://github.com/boatraceopenapi/api/blob/gh-pages/README.md
- OpenAPI v1 schema / timing and historical preview caveats: https://github.com/boatraceopenapi/api/blob/gh-pages/docs/v1/schema.md
- Deprecated results API notice: https://github.com/BoatraceOpenAPI/results/blob/gh-pages/README.md

## Final decision

No production adoption. Highest-value next step is a date-cluster uncertainty audit of the frozen term-growth holdout, plus a venue-stratified check. The source data is present; the main remaining weakness is uncertainty estimation and provenance granularity, not lack of term archives.
