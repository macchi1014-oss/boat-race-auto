# Batch 321 — live selector boundary audit for course completeness

## Scope and immutable source
Static read-only audit of the current `main.py` selector. No execution against live race data, no ticket generation, and no production edits.
- Source: `main.py`
- Source blob SHA: `fb4249eaa9437c7883ddfbad23abf6767a83a79d`

## Actual selection branches
The code first creates rank-points baseline main/backup tickets. If the probability shadow inference is available:
- `course_known_count` from the probability model is converted to an integer (missing/falsey becomes 0).
- Counts 1–5: the selected live ticket set is explicitly replaced with rank-points baseline tickets; selection label becomes `rank_points_v1_partial_course`.
- Counts 0 or 6: the probability model's main and backup tickets are selected; label becomes `pairwise_plackett_luce_2025_v1`.
- If inference is unavailable or errors, `shadow` remains null and rank-points baseline tickets remain selected.

Therefore, **zero known courses is not treated as partial course input**. It enters the probability-model branch together with fully known six-course input.

## Why this boundary matters
The stated code comment says partial course information (1–5 of 6) was the condition where the probability model materially underperformed rank baseline. That rationale does not by itself establish that the 0/6 condition is safe. Zero-known and six-known are different information regimes and should be reported separately before changing this selector.

Required evidence before any change:
1. Paired, same-race evaluation for course counts 0, 1–5, and 6.
2. For each bucket: sample size, hit rate, ROI, payout concentration, and date-level results.
3. For 0/6, verify whether the model was trained/evaluated with an explicit missing-course representation or whether it is effectively extrapolating outside its training distribution.
4. Keep model version and pre-deadline input hashes frozen; no post-race course or finish information may enter features.
5. Report fallback/inference-error races separately rather than silently pooling them into the baseline group.

## Separate snapshot timing observation
The race snapshot writer records a new row when the input/prediction signature changes, or—only within 30 minutes of deadline—when at least 10 minutes have elapsed since the prior capture. This means unchanged early-cohort races are not guaranteed periodic refreshes. A single early capture must not be described as a final/near-deadline prediction.

## Decision
**HOLD — selector boundary requires bucket-specific evidence.** This is a code-path audit, not evidence that the probability model is wrong in the 0/6 bucket. Do not change the selector based on this audit alone. No production files, weights, ticket selection, stake, or schedule changed.
