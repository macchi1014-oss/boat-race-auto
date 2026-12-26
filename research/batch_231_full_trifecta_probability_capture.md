# Batch 231: Full trifecta probability capture for candidate-quality validation

## Finding from the previous batches
The 334-race backup blend evaluation file contains the selected tickets and outcomes, but no per-ticket model probabilities. The historical probability-shadow file stores only the top-one probability and the summed probability of its six selected tickets. The original PL inference calculates probabilities for all 120 trifecta combinations internally, then discards the individual values.

Therefore, the proposed probability-retention experiment cannot be reconstructed honestly from the existing 334-race CSV. Assigning probabilities to those old candidates from rank order or from the six-ticket aggregate would be an invalid proxy.

## Research-only instrumentation added
- `trifecta_live_model.py`: inference now serializes all 120 trifecta probabilities, ordered from highest to lowest, in `pl_candidate_probabilities_json`.
- `main.py`: added that field to the probability-shadow CSV schema so future shadow rows retain the full distribution.
- `tests/test_trifecta_live_model.py`: added checks for 120 unique combinations, probability sum approximately 1, descending probability order, and consistency with the highest-ranked main candidate.

All three code changes are on `research/multi-team-pilot` only. The production `main` branch prediction code was not changed. A report file was briefly created on `main` by mistake and then deleted; the correction was confirmed by the deletion commit.

## Validation status
- Code files were refetched from the research branch and their updated blob SHAs confirmed.
- GitHub Actions runs were created for Prediction Logic Tests and Research Forward Data Capture after the source changes.
- At the time of writing, those runs remained in progress; no passing test result or new captured race data is claimed.

## Next decision gate
Do not compare probability-aware backup policies until new shadow rows contain valid `pl_candidate_probabilities_json` for settled races. Then test candidate probability against the ticket it replaces, using a threshold fixed before a chronological holdout. Report hit rate, uncapped ROI, capped ROI, and daily/venue stability. Keep the production model unchanged until out-of-sample evidence is robust.
