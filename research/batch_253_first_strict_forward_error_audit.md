# Batch 253: first strict forward-capture settled race audit

## 判定
**単一レースのエラーケース記録。モデル変更・採用判断は行わない。** 12月27日の前向き捕捉データで、厳格な品質ゲートを通過した決着済みレースが1件になった。対象レースは高配当の1着軸外れ。サンプル1件のため、性能全体への一般化は禁止する。

## 捕捉品質
研究ブランチの `data/forward_capture_quality_audit.json`:
- prediction rows: 4,662
- probability shadow rows: 2,976
- settled result rows: 5,048
- eligible settled count: 1
- pipeline compile / snapshot import / prediction pipeline: すべて exit code 0
- production predictions changed: false

主な除外理由:
- incomplete course or exhibition inputs: 187
- invalid 24 candidate ranking: 2,773（主に過去の旧形式行）
- missing probability shadow: 1,686
- outside near-deadline window: 4
- timestamp mismatch: 11

## 対象レース
- 日付・場番号・レース: 2026-12-27 / 10 / 1
- official snapshot: 08:34:01 JST
- prediction generated: 08:34:45 JST
- deadline: 08:47:00 JST
- snapshot-to-deadline: 12.98分
- course inputs: 6艇すべて取得
- result: 4-2-6
- payout: 26,710円

## 予測と結果
| 項目 | 予測 |
|---|---|
| PL 1着軸 | 1号艇 |
| PL 1着確率 | 77.791434% |
| PL本線3点 | 1-6-3 / 1-3-6 / 1-6-5 |
| PL押さえ3点 | 6-1-3 / 3-1-6 / 6-1-5 |
| 旧ロジック本線3点 | 1-5-6 / 1-6-5 / 1-5-3 |
| 旧ロジック押さえ3点 | 5-1-6 / 5-1-3 / 6-1-5 |
| 実結果 | **4-2-6** |

両方の6点構成で不的中。PL全120通り分布では実結果4-2-6は109位、予測確率0.000036968672（約0.0037%）。1着艇別の確率質量は1号艇77.79%、4号艇1.58%。

## 解釈
- この1件では、従来バックアップ2番目（5-1-3）を残す案も的中救済にならない。実結果は1着艇から異なる。
- 1号艇の1着確率77.79%という強い軸評価は、このレースでは大きく外れた。ただし1件だけで「過信傾向」と確定はできない。
- 実結果が高配当だったことは事後情報であり、事前に識別できた証拠ではない。
- 公式展示・進入情報を取得できた完全入力レースであるため、欠損値だけを原因と決めつけない。次段階では艇別特徴とレース映像・スタート/進入の実態を照合できる場合に限り、失敗要因を追加調査する。

## 次の検証
1. 厳格ゲートを維持し、同じ予測時点・完全入力・120確率・全24候補・旧バックアップ順位を保存したレースを蓄積する。
2. 1着軸確率の帯別実測率、Brier score、1着軸の外れ方を複数日で評価する。
3. 2・3着改善と従来穴候補の保持は、同じレース群で比較し、1着軸を外したレースの救済率も別に報告する。
4. 目安として最低でも複数日・数十レースが揃うまでは方針変更しない。

**本番反映: なし。**
