# Batch 371 — Research-only dual prediction logger implementation

Date: 2026-12-29
Branch: `research/multi-team-pilot`
Status: implementation committed; runtime tests not yet executed; no live integration.

## 1. Source-path confirmation

The research branch contains:
- `trifecta_live_model.py` — frozen PL inference and feature fingerprinting.
- `main.py::predict_race` — existing rank-points baseline candidate generator.
- `data/trifecta_probability_model.json` — frozen PL model parameters.

The previous assumption that the PL inference module was missing was incorrect. It is present at repository root. Its current model parameter file is also present.

## 2. New research-only implementation

Added:
- `research/dual_model_pair_logger.py`
- `tests/test_dual_model_pair_logger.py`

The logger:
1. Accepts an explicitly prepared frozen pre-race JSON input.
2. Rejects a race payload containing a result or whose deadline has passed.
3. Applies the same optional frozen official-beforeinfo snapshot to the race payload before calling either model.
4. Runs the rank baseline and PL challenger on that identical enriched input.
5. Requires exactly 3 main + 3 backup tickets for each model and six unique tickets within each model.
6. Records race key, generation time, stable input SHA-256, official snapshot SHA-256, PL feature/model fingerprints, course-known mask/count, model versions, and both ticket sets.
7. Creates a JSONL output with exclusive-create mode; it refuses to overwrite an existing freeze.
8. Rejects duplicate race keys in a single input file.

Example invocation (manual research run only):

```bash
python research/dual_model_pair_logger.py \
  --input data/dual_pair_input.json \
  --output data/dual_prediction_pairs_20261229.jsonl
```

Input is expected to contain a non-empty `races` array. Each item must have `date`, `stadium_number`, `race_number`, and a frozen pre-race `race` payload; `official_snapshot` is optional.

The logger is not imported or called by `main.py`, no workflow was added or changed, and no live schedule, model weights, ticket selection, or staking logic was modified.

## 3. Test coverage added

The new unit tests cover:
- paired record creation and metadata,
- separate model ticket fields,
- six-ticket uniqueness validation,
- rejection of post-outcome payloads,
- rejection of races whose deadline has passed.

These tests are committed but were not executed in this session. Therefore no claim of passing runtime tests is made. The tests use mocked model outputs; they validate logger behavior, not predictive accuracy.

## 4. Current result-data gate

Current frozen file versions:
- `data/predictions_probability_shadow.csv`: SHA `4abca89813263a1096ae75f1371b52240eab81c5`
- `data/race_results.csv`: SHA `7244a708e84a140674a9f25ecaa9a8bf0657b8e4`

For 2026-12-29, the shadow file has 216 prediction rows. The result file has only 1 settled row for that date, and its exact date/venue/race key matches one shadow row (venue 14, race 1). This is insufficient for a model comparison or performance claim. The remaining same-day races cannot be scored until matching official outcomes are present.

## 5. Decision

**HOLD — do not adopt or reflect any model change.**

The paired logger implementation removes the historical provenance ambiguity at the design level, but it has not yet been runtime-tested or run on a prospective pre-race cohort. A proper comparison still requires:
- verified unit-test execution,
- frozen dual outputs created before race outcomes,
- exact-key outcome joins,
- same ¥600/race evaluation for both models,
- separate reporting for course-known masks 0/6, 1–5/6, and 6/6,
- hit rate, ROI, net return, paired race-level differences, and uncertainty intervals.

No predictive improvement is established by this batch.
