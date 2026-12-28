# Batch343 — Partial-course feature out-of-distribution root-cause audit

Date: 2026-12-29
Branch: `research/multi-team-pilot`
Scope: source/model parameter audit only. No model or ticket logic changed.

## Main finding
The strongest code-level explanation for the partial-course collapse is an out-of-distribution (OOD) pairwise feature: feature 25, the difference between the two boats' `course is None` indicators.

### Exact feature construction
In both training (`trifecta_probability_shadow.py`) and live inference (`trifecta_live_model.py`), each boat vector ends with:
- feature 24: `course - entry_lane`, or 0 when course is unknown;
- feature 25: `float(course is None)`.

The pairwise model receives the vector difference `vector[a] - vector[b]`. Thus feature 25 is:
- 0 when both boats have course known or both have course unknown;
- +1 when boat a is missing course and boat b is known;
- -1 for the reverse.

### Frozen model scaling and coefficient
From `data/trifecta_probability_model.json`:
- feature-25 scaler mean: -0.0001641886
- feature-25 scaler scale: 0.0603533620
- feature-25 coefficient: -0.2970462647

For a partial-input pair (+1 difference), the standardized feature is **+16.57 standard deviations**, contributing approximately **-4.923** to that pairwise logit. The reverse pair contributes +4.923. The two directions therefore differ by approximately **9.845 logit units** from this single feature alone.

For 0/6 or 6/6 course availability, feature 25 is 0 for every pair, so this extreme contrast does not occur.

This is a direct mathematical explanation for why one or more missing course values can create extreme pairwise preferences and, downstream, implausibly concentrated Plackett–Luce ticket probabilities. It is consistent with the observed 80–100% six-ticket probability tail having only 3 hits in 87 partial-input races.

## Training-distribution interpretation
The very small frozen scale (0.06035) and near-zero mean show that nonzero pairwise differences in this missing-course indicator were rare in the 2025 training pair matrix. The exact 2025 race-level partial-course frequency cannot be recovered from the current repository snapshot because the raw training feature matrix was not retained. Therefore the precise training prevalence is **not** asserted here.

The live code and training builder both preserve unknown course as unknown; neither substitutes the entry lane. The issue is not a simple lane-imputation bug. It is that the model learned a standardized coefficient from a feature that is almost always zero in training, then encounters ±1 pairwise contrasts in partial live inputs.

## Supporting source references and frozen hashes
- `trifecta_live_model.py` SHA: `2eb53b7772cc60a18daeb8db5faad860b750f227`
- `trifecta_probability_shadow.py` SHA: `23c35766a3c3b2567c0fefab2412a4203a43385d`
- `data/trifecta_probability_model.json` SHA: `fa259cf81ad0838af9fc85d344785b25f79ce94d`
- `tests/test_trifecta_live_model.py` SHA: `136637bdfaf2bb75a2bbd6406d3b8151f7176147`

## Decision
**Root cause substantially narrowed: partial course missingness creates an extreme OOD pairwise feature contrast.** Keep the 1–5/6 rank-points fallback in research. Do not merely clip the output probability or recalibrate the six-ticket sum; that would hide the feature-level extrapolation while leaving ticket rankings distorted.

## Safe next experiment (research-only)
Train controlled variants with:
1. feature 25 removed;
2. course-missingness represented at race level rather than as a pairwise difference;
3. a training/evaluation split stratified by course-known count and missingness mask.

Compare chronological held-out hit rate, ROI, probability log loss/Brier, and the frequency of extreme pairwise logits. Any model variant must retain 0/6 and 6/6 performance and be evaluated on untouched later dates. No production update until paired forward evidence supports it.
