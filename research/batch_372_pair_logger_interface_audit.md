# Batch 372 — Paired logger interface audit and provenance correction

Date: 2026-12-29
Branch: `research/multi-team-pilot`
Status: static source audit completed; unit tests still not executed; no production integration.

## Findings

A line-by-line interface audit compared the research logger with the actual live source functions.

1. `main.predict_race(race)` returns an 11-element tuple. The first two entries are main and backup candidate strings; entry 8 is the actual candidate-ranking schema version.
2. `main.race_with_official_beforeinfo(race, snapshot)` returns a copied/enriched race payload when an official snapshot is supplied, and returns the original race object when no snapshot is supplied.
3. `trifecta_live_model.predict_probability_race(race, model)` returns the feature schema version, feature payload hash, and model parameter hash in addition to its prediction result.
4. The logger correctly applies the official-beforeinfo enrichment once and passes the same resulting object to both predictors. The paired-input identity is now covered by an additional unit test.

## Correction made

The logger previously wrote a hard-coded rank model version `rank_points_v1`. That label was too generic and did not reflect the predictor's actual versioned ranking schema. It now records `baseline[8]`, the schema identifier returned by the rank predictor itself.

Added a fifth test:
- verifies both predictors receive the identical enriched input object.

The existing tests also cover paired ticket separation, six-ticket uniqueness, post-outcome rejection, and passed-deadline rejection.

## Test execution status

**Not executed.** This session could inspect source and commit test code, but did not run a Python environment or a GitHub Actions test job. No passing-test claim is made.

## Validation boundary

This is a software-interface and provenance improvement only. It is not a prediction-quality result. No hit-rate, ROI, payout, or model superiority claim is supported by this batch.

## Decision

**HOLD.** Keep both models in research-only status. Before any prospective comparison is used:
- execute the five unit tests in a controlled Python environment,
- run the logger on a small set of future races before their deadlines,
- confirm immutable JSONL output and exact outcome joins,
- then compare both models on the same settled race cohort at ¥600 per race, stratified by course-known mask.

No live model, production `main.py` path, ticket selection, stake, workflow, or schedule was changed.
