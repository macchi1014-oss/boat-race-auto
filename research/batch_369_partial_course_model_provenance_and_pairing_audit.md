# Batch369：部分コース欠損のモデル履歴・比較可能性監査

## データ
- shadow: 3372 rows, SHA `b8f2eed597d09255f337bd0abf6a0d95627ede8f`, latest 2026-12-29
- results: 5419 rows, SHA `7244a708e84a140674a9f25ecaa9a8bf0657b8e4`, latest 2026-12-29
- course_known_count 1–5 and settled: 301 races.

## Top-level model groups (6 tickets × ¥100)
- `pairwise_plackett_luce_2025_v1`: {"n":239,"hits":17,"mainHits":11,"backupHits":6,"return":54860,"stake":143400,"roi":38.26,"net":-88540}
- `pairwise_plackett_luce_2025_v1_partial_course_fallback_base`: {"n":62,"hits":5,"mainHits":3,"backupHits":2,"return":5760,"stake":37200,"roi":15.48,"net":-31440}

## Comparable inference subset
- Fallback-tagged rows with populated PL inference ticket fields: 9.
- Selected fallback tickets: {"n":9,"hits":2,"mainHits":1,"backupHits":1,"return":1930,"stake":5400,"roi":35.74,"net":-3470}
- PL inference tickets on the same 9: {"n":9,"hits":1,"mainHits":1,"backupHits":0,"return":910,"stake":5400,"roi":16.85,"net":-4490}

This is only a nine-race paired subset, not a generalizable estimate. The remaining fallback rows do not carry paired PL ticket fields in the shadow CSV, so they cannot be used for a paired PL-vs-rank comparison from this artifact alone.

## Code semantics
- Current branch `main.py` line 948 contains the partial-course switch. For 1–5 known courses, the saved top-level ticket fields are replaced with baseline rank tickets and probability fields are blanked; the PL inference fields, when present, remain separately recorded.
- This means top-level `model_version` and `pl_inference_*` represent different outputs on fallback rows. They must never be mixed.

## Decision
- Batch368's 131-race paired claim is not reproducible from the current frozen shadow/results files as a true paired comparison. Only 9 fallback rows have separate PL inference tickets available.
- Do not change production selection. Retain the fallback question as unresolved and add a prospective dual-write of both rank and PL ticket sets for all partial-course races before further comparison.
- The 301-race aggregate by selected model is descriptive only: model assignment and calendar/data generation periods differ; it is not a causal model comparison.
