# Research Team Operating Model

## Purpose

Turn the existing collection of one-off research scripts into a coordinated, parallel research program. This is a research-only layer. It must not modify live prediction generation, stakes, or production scoring.

## Team structure

| Team | Mission | Existing first pilot |
|---|---|---|
| Racer / form analysis | Describe racer development, recent performance, and term changes | `racer_term_feature_audit.py` |
| Race-flow analysis | Study winner/course/technique patterns without guessing undocumented code labels | `second_gen_race_flow_analysis.py` |
| Axis reliability | Diagnose when the current first-axis choice succeeds or fails | `first_axis_reliability_research.py` |
| Risk and robustness | Measure variance, drawdown, losing streaks, and payout concentration | `second_gen_risk_audit.py` |
| Independent audit | Recheck shared definitions, samples, leakage, and discrepancies | Phase 1 contract; expand to independent re-implementations before model adoption |
| Integration | Compare team outputs and decide what deserves a controlled experiment | Human-reviewed research report; no automatic production promotion |

## Parallelism and independence

- Each team runs in its own GitHub Actions job and clean checkout.
- Teams receive the same repository revision, but own their analysis and output artifact.
- No team reads another team's intermediate output during its primary analysis.
- Preserve each team's raw report before any synthesis.
- The pilot uses deterministic Python analyses; it does not claim to be multiple autonomous LLM agents.
- AI API workers may be added later behind optional secrets and strict usage caps. The workflow must remain usable when no AI key is configured.

## Same-question replication protocol

For any experiment assigned to multiple teams:

1. Freeze the question, dataset revision, race keys, prediction cutoff, ticket count, and stake assumptions.
2. Publish a short metric contract before the teams run.
3. Give each team the same frozen inputs and contract, but separate implementation space.
4. Save outputs independently before showing other teams' answers.
5. Compare sample counts, excluded rows, hit counts, payouts, ROI, daily deltas, and high-payout hits.
6. Any disagreement must be classified as data, sample, definition, implementation, or statistical uncertainty.
7. Agreement is not proof of predictive value; it only increases confidence that the calculation is reproducible.
8. Only untouched chronological holdout data can support promotion.

## Mandatory safeguards

- Research-only; no production prediction or ticket changes.
- Use only information available at the prediction cutoff.
- Keep race samples paired between baseline and candidate.
- Report both hit rate and ROI, plus profit, sample size, daily consistency, and payout concentration.
- Preserve high-payout performance as a separate measure.
- Report uncertainty and small-sample warnings.
- Never select a candidate and claim validation on the same dates used to tune it.
- Missing data must be visible; never silently impute or reinterpret it.
- Failed or incomplete team jobs are reported as incomplete, not as negative evidence.

## Promotion gate

A candidate remains research-only unless it:
- reproduces from frozen inputs;
- passes an independent calculation audit;
- beats the baseline on untouched chronological data under the same race sample;
- does not rely on one or two exceptional payout days;
- has acceptable hit-rate, ROI, and high-payout trade-offs;
- passes a final review without changing the live model automatically.

## Pilot scope

The first pilot launches four existing specialist scripts in parallel and retains each team's output as a separate artifact. It is deliberately non-invasive: no writes to `main`, no automatic production changes, and no AI API billing or secret requirement.
