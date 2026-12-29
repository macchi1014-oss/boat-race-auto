# Batch370：PL推論欄の書き込み経路・前向き比較仕様監査

## 対象
- Branch: `research/multi-team-pilot`
- Current `main.py` SHA: fetched in this audit (contents verified)
- Shadow CSV SHA: `b8f2eed597d09255f337bd0abf6a0d95627ede8f`
- Results CSV SHA: `7244a708e84a140674a9f25ecaa9a8bf0657b8e4`

## 新たに確認した問題
`main.py` 全体で `pl_inference_*` は `PROBABILITY_SHADOW_FIELDS` の列名宣言にしか現れず、値を設定する代入・生成処理が見つからない。従って、CSV内の9行に存在する `pl_inference_main_candidates` 等は、現行 `main.py` が同じ実行で書いたPL対照予測だと確認できない。過去の別生成経路・旧バージョン・残存データの可能性があるため、9件比較も同時点のpaired comparisonとして扱わない。

また、現行処理では `0 < course_known_count < 6` の場合にトップレベル買い目をrank baselineに置換し、確率欄を空にする。これは実運用の選択経路であり、PL候補を同一時点で保存する別の確実な経路が必要。

## 前向き二重保存の仕様案（研究ブランチ限定）
1. 各レースの同一入力スナップショットから、rank baselineとPL challengerを両方生成する。
2. 両方の6点（本線3・押さえ3）、モデルバージョン、確率、入力ハッシュ、生成時刻を同一race keyで保存する。
3. コース情報の完全性（0/6、1–5/6、6/6）とcourse maskを明示。空欄を0/6と解釈しない。
4. 予測締切時点のスナップショットを固定し、結果確定後に変更しない。
5. 結果は同一レース・同一払戻・同一投資額（6点×100円）で両方式を採点。重複券、欠損、非開催、返還の扱いを事前固定する。
6. 最低限、日付別・会場別・course_known_count別の的中率、ROI、損益、ペア差、信頼区間を報告。期間を分けた時系列ホールドアウトを行う。
7. 二重保存が連続して十分な件数蓄積するまでは、モデル優劣や本番切替を判断しない。

## 現時点の判断
- Batch368の131件paired比較は、現行CSV/コードから再現可能な証拠がない。
- Batch369の9件も同時点生成を証明できず、探索的参考値に格下げ。
- 部分欠損301件のトップレベル集計（PL選択239件、rank fallback 62件）は割当条件が異なるため因果比較ではない。
- 本番ロジック・重み・選択・賭け金・workflowは変更しない。
- 次の優先作業は、研究用の独立したdual-prediction loggerを設計・テストし、保存整合性を確認すること。稼働中の本番予測には接続しない。
