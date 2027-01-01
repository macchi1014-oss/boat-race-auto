# Morning Data & Experiment Readiness Audit — 2027-01-02

Research-only audit of `research/multi-team-pilot` and Draft PR #44.
No dispatch/rerun, merge, rebase, reset, force-push, or main/prod edit was performed.

## Fresh public-source check (2027-01-02)

- Official BOAT RACE download page was reachable and currently lists racer half-year records including 2027 first half, nationwide race-result downloads, and program downloads: https://www.boatrace.jp/owpc/pc/extra/data/download.html
- Official race homepage showed the 2027-01-02 daily race schedule and venue status: https://www.boatrace.jp/
- The official page describes half-year racer records and downloadable race results/programs; it does not establish that historical point-in-time preview snapshots or historical odds snapshots are available in the downloadable archive.
- No official LZH file was downloaded or parsed in this audit. No replay video was opened.

## Current GitHub state checked

- PR #44 remains open and Draft; it is not merged.
- PR description says the pilot runs four deterministic specialist analyses in parallel, not autonomous LLM agents, and does not automatically promote model changes.
- Current compare of `main` against `research/multi-team-pilot` reports status `diverged`, 1,787 commits ahead and 4,574 behind. This is a large history divergence; do not rebase, force-push, retarget, or merge as part of this audit.
- The compare response's base commit is `efb179a7dc47a091a44743bc444710a4aa00e827`; merge base is `5a4e62641046a0430738b78db16a66baba15a91a`.
- The collector workflow currently present on the research branch includes the stash cleanup step after committing its explicit persistence allowlist and before fetch/rebase/push.
- GitHub's commit-run lookup for the previously recorded PR head `c973c9e0e18fd20cc26be55fc8e2c23209096609` returned no push-event workflow runs in this lookup. Therefore the earlier successful collector run at `baa4db4` remains evidence for that run only, not proof of a run on today's PR head. A current exact PR-head SHA/run association was not established in this audit.

## Concrete workflow quality audit

Inspected `.github/workflows/research-forward-collector.yml` from `research/multi-team-pilot`.

Existing checks:
- imports only same-day official snapshot partitions from `main`;
- runs the snapshot importer and freshness/coverage checks;
- validates that each captured full ranking has 24 unique combinations and ranks 1..24;
- checks required columns exist in paired prediction and result CSVs;
- commits an explicit allowlist and stashes remaining generated files before safe rebase/push retries.

Validation gaps identified for the next experiment-prep patch (not changed here):
1. The inline ranking validator does not explicitly verify that each ranking contains exactly six distinct entrant IDs, or that all IDs belong to that race's six-entry start list.
2. The validator does not enforce a per-race unique key across today's prediction rows; duplicate (date, stadium_number, race_number) rows could be counted more than once downstream.
3. It checks required column names in the paired CSVs but not row-level join coverage, duplicate keys, or null/invalid outcome values.
4. The collector's 24-candidate ranking check does not prove that the candidate scores/features were computed only from data available at the frozen prediction cutoff. That requires a source timestamp / capture timestamp / cutoff provenance assertion.
5. The workflow imports snapshots from `main` but its subsequent research run executes the research branch's `main.py`. Treat these as distinct provenance inputs; do not assume the same-day snapshot import alone establishes code/data equivalence with main.

These are audit findings from the workflow's actual validation logic, not claims that the stored dataset currently contains those defects.

## Experiment rules retained

For non-lane-1 axis comparison and `term_ability_change`:
- Race key: (date, stadium_number, race_number).
- Entrant key: race key plus entry_number.
- Racer identity: registration number.
- Keep entry_number (枠番) separate from actual course_number (進入コース).
- Freeze a prediction cutoff and require each feature's original capture/effective timestamp to be <= that cutoff.
- Do not substitute a retrospectively refreshed preview value for a missing point-in-time snapshot.
- Preserve the previous `term_ability_change` holdout through 2026-12-14 untouched; create a separately frozen post-2026-12-14 cohort before evaluating outcomes.
- Keep prior negative non-lane-1 axis findings unchanged; no new hit-rate, ROI, or calibration metric was calculated in this audit.
- Handle cancelled/postponed races, false starts, late starts, dead heats, refunds, and null payouts explicitly.

## Not performed

- No workflow was dispatched or rerun.
- No official LZH archive was downloaded or parsed.
- No new dataset was materialized or outcome metrics calculated.
- No video was viewed.
- No production/main code changed; PR #44 remains Draft and unmerged.

## Next steps

1. Add research-only row-level assertions for race-key uniqueness, six-entry membership, paired join coverage, and result/payout validity.
2. Add explicit point-in-time provenance fields and cutoff checks to the frozen post-2026-12-14 `term_ability_change` cohort.
3. Run the new checks only on an exact, recorded research branch SHA; record workflow run SHA and data commit SHA together.
4. Keep the non-lane-1 comparison paired on identical complete race keys, fixed six-ticket budget, and unchanged baseline.
5. Keep PR #44 Draft until its extensive divergent history and file scope are reviewed safely.
