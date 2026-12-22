# Correction: Official Ablation CSV/JSON Counts Reconcile — 2026-12-22

This corrects the earlier note in `OFFICIAL_12_20_ABLATION_RECONCILIATION_20261222.md` that claimed the CSV and JSON counts differed by 29.

A fresh read of the current `main` branch files shows that claim was incorrect:

- CSV: 344 rows, 344 unique race keys, 343 settled, 1 unsettled.
- JSON: 344 unique ablation races, 343 settled races.
- JSON's four variant summaries match a recomputation from the 343 settled CSV rows:
  - baseline: 59 hits, ¥88,710 return, 43.105% ROI;
  - exhibition only: 54 hits, ¥153,730 return, 74.699% ROI;
  - course only: 51 hits, ¥86,600 return, 42.080% ROI;
  - both: 54 hits, ¥153,730 return, 74.699% ROI.

Therefore, there is no current CSV/JSON count mismatch. The previous mismatch statement was an analysis error and should be disregarded. The performance interpretation remains unchanged: exhibition-only is higher ROI in this sample but still below break-even overall, and the Dec 22 subset is too small and payout-concentrated to establish a reliable improvement.

No files on `main` were changed; this correction is a research-branch note only.
