# Local Zero-Value Venue Audit Method

Date: 2026-12-17
Status: methodology established; bulk 46-person classification not yet completed.
Production prediction logic remains unchanged.

## Research target

The 2026-12-16 snapshot contains 67 entrant records where all three local fields are zero:
- local_win_rate = 0.0
- local_top_2_percent = 0.0
- local_top_3_percent = 0.0

Deduplicating by (venue_code, registration_number) gives 46 venue-racer pairs across 13 venues. Candidate list:
`data/local_zero_venue_audit_candidates_20261216.csv`

## Required classification

Use the three-year window relevant to the race-card local statistics and classify each venue-racer pair as:
- `no_starts_in_window`: zero qualifying starts at that venue in the window.
- `starts_no_top3`: one or more qualifying starts, and zero finishes in positions 1-3.
- `starts_with_top3_conflict`: official results show a top-3 finish despite all three displayed local values being zero; investigate window alignment, data definitions, and source discrepancies.
- `unknown`: evidence is insufficient.

Do not infer "first-time entrant" from zero local percentages alone. Distinguish no starts within the three-year window from no starts ever.

## Source hierarchy and access

1. Prefer BOAT RACE official downloadable race-result records. The official download page states that race-result files cover races held at all 24 venues:
   https://boatrace.jp/owpc/pc/extra/data/download.html
   The linked download index is:
   https://www1.mbrace.or.jp/od2/K/dindex.html
2. Venue official entrant-history pages can independently confirm explicit labels such as "3年間出走なし", "当地初出走", or past venue appearances. Record the exact evidence URL and wording.
3. A secondary database, 艇愛ボートレースDB, documents that its data is built from BOAT RACE official downloadable files and offers racer-result CSV endpoints. Its usage notes request only a few retrievals per day and cached use. Do not issue 46 uncached per-racer requests in a batch. If used, retrieve only a small validation sample, cache it, and respect its access guidance:
   https://boatrace-db.jp/about/data/
   Documented endpoint pattern: https://boatrace-db.jp/api/racer/NNNN/results/

## Window and denominator

The venue-local window in the verified Mikuni example was 2023-11-01 through 2026-10-31. Confirm the precise window for each race date/venue page before counting. Count only qualifying starts under the source's rules; do not treat withdrawals or non-starts as ordinary starts without checking official definitions.

## Validation plan

- First validate one known no-start case (Mikuni / racer 4352) and one known starts-with-no-top-3 case (Mikuni / racer 5461) against official result history.
- Then expand to a small cross-venue sample before processing all 46 pairs.
- Preserve raw values and evidence. Record start count, 1st/2nd/3rd counts, window start/end, source URL, retrieval date, and classification.
- If counts cannot be reproduced from accessible official data, retain `unknown`.
- Only after classifications are sufficiently supported, run a shadow comparison: baseline versus excluding local-rate features only for verified no-start pairs. Use time-separated evaluation and compare hit rate, ROI, sample size, and uncertainty.
- Do not change production weights or live predictions as part of this audit.

## Important limitation

The official public download index is discoverable, but automated bulk-download format and file parsing have not yet been validated in this audit. The secondary API endpoint is documented, but a direct response could not be retrieved through the current browser tool. No new racer-history classifications are claimed in this update.


## Refined counting rule from the documented result-data definitions

The secondary result database's published methodology defines a counted start as the sum of finishes 1st-6th plus S1, S2, F, L1, and K1. It excludes S0, L0, and K0 (non-responsibility disqualification, late start, and absence). Its rate denominator therefore must not be approximated by simply counting every scheduled entry or every result row.

For this audit, retain two counts separately:
- `official_result_rows`: all rows for the racer at the venue in the window.
- `counted_starts`: rows matching the documented start-count rule above.

Also retain `starts_with_finish_1_3` and the raw finish symbols. This prevents a false `starts_no_top3` label if the only rows are excluded non-starts.

The secondary database states that its records are derived from three BOAT RACE official downloadable sources, including daily race results and programme cards, and gives racer-result CSV endpoints. Its published coverage currently extends from 1997-05-01 to 2026-12-14. It requests only a few API retrievals per day and cached use. The endpoint could not be fetched by the available browser retrieval in this session, so no racer-level CSV rows have been independently inspected here.

References:
- Official BOAT RACE download landing page (race-result and programme downloads for all 24 venues): https://www.boatrace.jp/owpc/pc/extra/data/download.html
- Secondary database data-source, definitions, endpoint and usage notes: https://boatrace-db.jp/about/data/
- Racer results endpoint pattern: https://boatrace-db.jp/api/racer/NNNN/results/

## Current validation status after refinement

The two Mikuni examples remain the only explicitly classified examples in the current evidence:
- 4352 下條雄太郎: `no_starts_in_window`, supported by the Mikuni official entrant-history label `3年間出走なし`.
- 5461 板頭里緒: `starts_no_top3`, supported by the Mikuni official entrant-history page showing local appearances and finishes 6,6,6,6,6,6,5,6.

These are page-level confirmations, not yet an independent reconstruction from daily result files. The other 44 venue-racer pairs remain `unknown`. Do not promote classifications until the result rows and window boundaries have been checked.


## Newly identified reconciliation issue (2026-12-17)

The current candidate CSV contains 46 unique venue-racer pairs. Its Mikuni (venue code 10) rows are:
- 4352 下條雄太郎
- 5341 山道諄也
- 5382 山下心一
- 5438 星田夢結

It does **not** contain 5461 板頭里緒. The earlier official-page cross-check for 5461 is therefore a separate control example, not one of the 46 candidate rows. Do not describe 5461 as one of the 46 or count it as a completed candidate classification. Keep the candidate CSV unchanged until the source snapshot is reconciled.

This mismatch likely reflects a difference between the full one-day entrant data inspected for the official-page cross-check and the deduplicated candidate extraction, but that explanation has not yet been proven. Rebuild the candidate set from the original `data/20261216.json` and compare keys `(venue_code, registration_number)` before expanding the audit.

## Window reconciliation warning (2026-12-18)

Do not use `data/local_zero_venue_audit_windows_20261216.csv` for final classifications yet. Its current 2024-01-01 start date was derived from a generic help-page formula, but several official event-specific entrant pages explicitly show different local-statistics periods:
- Tamagawa, Mikuni, Tokoname, Naruto: 2023-11-01 to 2026-10-31.
- Hamana-ko: 2023-12-01 to 2026-11-30.

This means the period must be captured from the exact official entrant/racecard page used for the displayed local rates, venue by venue. The generic help-page formula and event-specific venue page descriptions are not yet reconciled. Keep the current windows CSV marked provisional; do not interpret its zero counts as evidence.

The sample K archive workflow now labels its one-day count as provisional-window diagnostic only. Its same-day run validated parsing of all 67 candidate entry rows across 46 candidates, with no unknown status tokens, but this is not a historical start-count audit.

The audit parser now outputs separate `official_result_rows`, `counted_starts`, and `starts_with_finish_1_3` / `top3_finish_statuses` fields so excluded status rows cannot be mistaken for qualifying starts and top-three finishes can be independently counted.

## Official archive acquisition: what is and is not confirmed

The official BOAT RACE download landing page confirms that daily race-result downloads cover all 24 venues and that the separate racer-period-statistics files are LZH archives. It does not, in the page content retrieved for this audit, specify the daily race-result filename pattern or a machine-readable schema.

A secondary technical article describes a historical daily result-file URL pattern and Shift-JIS text inside LZH. Treat that as a lead only, not an official contract. Before writing a downloader/parser, verify a single date against the official download index and compare its extracted records with official race-result pages. Do not crawl dates or guess archive URLs in bulk.

A public GitHub project also documents an approach that backfills official programme and result LZH files, but it is an independent implementation, not BOAT RACE documentation. It may be inspected for parser ideas only after its exact source files and assumptions are reviewed.

References:
- Official download page: https://www.boatrace.jp/owpc/pc/extra/data/download.html
- Secondary description of the historical daily LZH pattern: https://qiita.com/tosikazu-s/items/e443a58a8e3725269e99
- Independent implementation overview: https://github.com/ryo100794/boat

Until the official archive path, encoding, layout and finish-symbol mapping are verified against a sample, the audit must retain `unknown` for unverified candidates.


## Candidate-set reconstruction check (2026-12-17)

Re-read the committed `data/20261216.json` and rebuilt the all-zero set directly from `programs.stadiums[*].races[*].racers[*]`, requiring all three numeric fields to equal zero. The rebuilt set matched the candidate CSV exactly:
- raw all-zero entrant rows: 67
- unique `(venue_code, registration_number)` pairs: 46
- candidate CSV pairs: 46
- missing pairs: 0
- extra pairs: 0

The four Mikuni (venue 10) candidates are 4352, 5341, 5438 and 5382. Registration 5461 is not present in the 2026-12-16 all-zero candidate set; its official-history record remains a separate positive-control example only. The earlier apparent mismatch is resolved: the candidate extraction is internally consistent, and 5461 was never one of the 46.

This check validates the extraction from the committed snapshot, not the truth of the underlying venue statistics or the 3-year classification. All 46 candidate rows remain `unknown` pending venue-history evidence.


## Parser suitability review (2026-12-17)

Reviewed the public `miyamamoto/boatrace-lzh` implementation's downloader, result parser, data models and tests as a parser reference. It documents the official K-file URL pattern and Shift-JIS extraction, and its tests include both `S2` and `S0` result rows.

Important limitation: that parser converts finish codes such as `S2` and `S0` to the same `result_position=None`, and its `RaceEntry` model has no raw finish-symbol field. The official start-count definition distinguishes these codes: S2 counts, S0 does not. It similarly needs to distinguish F, L1, K1 (counted) from L0 and K0 (excluded). Therefore its parsed `result_position` alone is insufficient for this audit.

A correct audit parser must preserve the raw finish symbol for every row, for example:
- numeric `1` through `6`: counted start; positions 1-3 contribute to top-3 count.
- `S1`, `S2`, `F`, `L1`, `K1`: counted start, not a top-3 finish.
- `S0`, `L0`, `K0`: excluded from counted starts.
- any unrecognized or malformed symbol: retain raw row and mark it unresolved; never silently coerce it to a non-start.

Do not adopt the third-party parser as-is for the audit. It is a useful format reference only. Before implementing a local parser, obtain one official K-file sample through the published official download route, verify the decoded text and fixed-width row positions, and compare the six numeric finish rows and any non-finish symbols with the official race-result page. No official K-file has been downloaded or parsed in this session; no new racer classification is claimed.

Reviewed references:
- Parser source: https://github.com/miyamamoto/boatrace-lzh/blob/initial-release/src/boatrace_lzh/performance.py
- Parser data model: https://github.com/miyamamoto/boatrace-lzh/blob/initial-release/src/boatrace_lzh/models.py
- Parser test fixture with S2 and S0: https://github.com/miyamamoto/boatrace-lzh/blob/initial-release/tests/conftest.py
- Official daily result download entry: https://www.boatrace.jp/owpc/pc/extra/data/download.html
- Start-count definitions and finish-symbol meanings: https://boatrace-db.jp/about/data/


## Official Mikuni venue-history confirmations (2026-12-17)

Checked the official Mikuni entrant-data page for the 2026-12-16 SODA Cup. It explicitly states the venue-statistics window as 2023-11-01 through 2026-10-31 and provides these labels:
- 4352 下條雄太郎: `3年間出走なし`.
- 5341 山道諄也: `当地初出走`.
- 5438 星田夢結: `当地初出走`.

These three entries are present in the 46-pair candidate CSV and can be classified as `no_starts_in_window` for the Mikuni 3-year window. Their CSV rows now carry the official page URL and `official_page_confirmed` status.

Registration 5382 山下心一 is also a Mikuni candidate, but is not present in the retrieved official entrant-data table. Absence from that table is not enough to classify the racer; keep this row `unknown` pending a direct history or official result-file check. The 5461 control example remains outside the 46 candidates.

This raises the confirmed candidate count from 0 to 3 of 46. The other 43 candidate pairs remain unverified. No official K-file has yet been downloaded or parsed, and production `main.py` remains unchanged.

Official source: https://www.boatrace-mikuni.jp/modules/raceinfo/?page=index_assen


## Official Tamagawa venue-history confirmations (2026-12-17)

Checked the official Tamagawa entrant-history page for the 2026-12-16 opening day. It states the Tamagawa statistics window as 2023-11-01 through 2026-10-31 and explicitly labels these candidate racers:
- 3401 上田隆章: `3年間出走なし`.
- 4154 森安弘雅: `3年間出走なし`.
- 5138 村本大成: `当地初出走`.

All three are present in the 46-pair candidate CSV for venue code 5 (Tamagawa). They are classified as `no_starts_in_window`, with the official Tamagawa page URL and `official_page_confirmed` status recorded in the CSV.

The page also displays other racers with numeric 0.0% local rates and actual local starts, so a numeric zero must not be globally interpreted as no-start. Example: 3391 鈴木茂正 has 42 local starts and a 0.0% two-place rate in the same page. This is a direct control example that supports retaining true zero-performance cases separately from no-start cases.

The candidate audit now has 6 confirmed no-start cases out of 46: three at Mikuni and three at Tamagawa. The other 40 candidate pairs remain unverified. No official K-file has yet been downloaded or parsed; production `main.py` remains unchanged.

Official source: https://www.boatrace-tamagawa.com/modules/raceinfo/?kind=4&page=index_assen&targetday=20261216


## Official Tokoname venue-history confirmations (2026-12-17)

Checked the official Tokoname entrant list for the 2026-12-16 event. The page states the local-statistics window as 2023-11-01 through 2026-10-31. All five Tokoname candidates in the 46-pair audit are explicitly shown as having no starts in that window:
- 3532 柴田光: `3年間出走なし`.
- 3998 冨成謙児: `3年間出走なし`.
- 4615 板倉敦史: `3年間出走なし`.
- 4981 牧山敦也: `3年間出走なし`.
- 5475 乾仁平: `当地初出走`.

All five CSV rows are now marked `official_page_confirmed` / `no_starts_in_window` and cite the official Tokoname page. The same page also shows actual numeric local history for other entrants, so this is a direct venue-specific confirmation rather than an inference from 0.00 alone.

Confirmed audit count: 11 of 46 (Tamagawa 3, Mikuni 3, Tokoname 5). Remaining unverified candidates: 35. No official K-file has yet been downloaded or parsed; production `main.py` remains unchanged.

Official source: https://www.boatrace-tokoname.jp/sp/index.php?page=raceinfo-assen


## Official Suminoe venue-history confirmations (2026-12-17)

The official Suminoe entrant-history page for the December 2026 event lists:
- 5369 岡崎凪汰: `4年間出走なし`.
- 5465 直江健成: `4年間出走なし`.

Both are candidates in venue code 12. Because the official page states no starts over four years, this also establishes no starts during the audit's three-year window (2023-11-01 through 2026-10-31). Both CSV rows now carry `official_page_confirmed` / `no_starts_in_window` and the official source URL.

Confirmed audit count: 13 of 46 (Tamagawa 3, Mikuni 3, Tokoname 5, Suminoe 2). Remaining unverified candidates: 33. No official K-file has yet been downloaded or parsed; production `main.py` remains unchanged.

Official source: https://www.boatrace-suminoe.jp/asp/htmlmade/Race/Syutujo/12/PC/s206.htm


## Official Hamana-ko entrant-history check (2026-12-17)

Checked the official Hamana-ko entrant-history page for the same event running 2026-12-12 through 2026-12-17: https://www.boatrace-hamanako.jp/modules/raceinfo/?kind=5&page=index_assen&targetday=20261212. The page states its local-statistics window as 2023-12-01 through 2026-11-30.

- 5480 梅澤直未: `当地初出走`.
- 5487 北萌々花: `当地初出走`.

These two candidates are confirmed as having no previous local starts and are marked `official_page_confirmed` / `no_starts_in_window` in the CSV.

- 4092 岡部大輔 and 5016 宮田龍馬: the same official page says `3年間出走なし`, but its stated window is shifted one month later than the audit window (2023-11-01 through 2026-10-31). Their rows retain `unknown` pending reconciliation of the November 2023 boundary; the evidence URL and caveat are recorded rather than overstating the match.

Confirmed audit count: 15 of 46 (Tamagawa 3, Mikuni 3, Tokoname 5, Suminoe 2, Hamana-ko 2). Remaining unverified: 31, including the two period-mismatch cases. Production `main.py` remains unchanged.


## Official Biwako zero-rate cross-check (2026-12-17)

The official Biwako smartphone racecard for race 2 displays:
- 3442 宮武英司: local win rate 0.00; local 2-place rate 0.0%.
- 4545 岡村慶太: local win rate 0.00; local 2-place rate 0.0%.

Source: https://boatrace-biwako.jp/sp/index.php?page=yosou-syussou&race=2

This confirms the official display of zero values but does not establish whether either racer had local starts. A zero can mean no starts or starts without top-2 finishes. Both remain `unknown`; the evidence URL and limitation are recorded. No reliable official history record was located for 4861 田中宏樹 or 5486 小林陸空 during this pass, so they also remain unknown.

Confirmed audit count remains 15 of 46; 31 unverified. Production `main.py` remains unchanged.


## 2026-12-17 鳴門公式ページ照合の追加

- 対象: venue code 14 の候補5名（4479 矢野真梨菜、4548 篠木亜衣花、5383 中村楓、5413 宮城那菜、5470 坂口諒宗）。
- 公式資料: https://www.n14.jp/modules/raceinfo/?kind=6&page=index_assen&targetday=20261215
- 同じ開催（2026-12-15～20）の出場予定選手一覧で、4479・4548は「3年間出走なし」、5383・5413・5470は「当地初出走」と確認。
- 公式一覧に記載の鳴門成績集計期間は2023-11-01～2026-10-31で、監査対象期間と一致。
- 5名すべてを no_starts_in_window / official_page_confirmed として候補CSVへ反映。
- 更新後の候補CSV集計: 46名中20名確認済み、26名未確認。production main.py は変更なし。


## 2026-12-17 宮島・深澤達徳（4114）の履歴照合

- 宮島公式ページ https://www.boatrace-miyajima.com/index.html?m=1&month=01 の選手履歴欄で、深澤達徳（4114）の直近宮島出走節が2023-08-25～2023-08-30と表示されていることを確認。
- 監査対象期間は2023-11-01～2026-10-31のため、表示された直近節は対象期間より前。宮島の直近出走節として表示されていることを根拠に、対象期間内の当地出走なしとしてCSVを更新。
- BOAT RACE公式2026-12-16宮島9R出走表でも当地勝率・2連率・3連率は0.00/0.00/0.00。第三者サイトの「0走」表示も見つかったが、分類根拠は宮島公式履歴ページを優先。
- 宮島の他候補（4508、5102、5481）は、今回の公式履歴資料だけでは対象期間内の出走有無を確定できず保留。
- production main.py は変更なし。


## 重要訂正：公式の当地成績集計期間（2026-12-18再確認）

- BOAT RACE公式「本サイトについて」https://boatrace.jp/owsp/sp/extra/about.html の説明では、当地勝率・2連率・3連率は「開催初日を含む月の24ヶ月前の年の1月1日～前検日前日」までを集計する。
- よって、2026年12月開催の当地成績の公式集計期間は原則として2024-01-01～各開催の前検日前日。これまで本監査で一律に置いていた2023-11-01～2026-10-31は公式ルールと一致せず、誤った監査基準だった。
- 既存の no_starts_in_window は公式ページに「3年間出走なし」「当地初出走」と表示される場合の個別証拠として保持するが、監査の共通期間ラベル・説明は訂正が必要。場ごとの開催初日と前検日を使って再計算する。
- 2023年の最終出走履歴が見えているだけで「対象期間内に出走なし」とする判断は、履歴ページが期間内の全履歴を網羅していることを確認できる場合に限る。
- 本訂正は監査方法の訂正であり、production main.py は変更しない。


## 2026-12-18 公式競走成績データによる一括再集計ルート

- BOAT RACE公式ダウンロードページ https://www.boatrace.jp/owpc/pc/extra/data/download.html に、全国24場の日別「競走成績ダウンロード」と「番組表ダウンロード」が掲載されていることを確認。
- 公式ページの案内は全国24場のレース成績をダウンロード可能としている。現時点では対象日の公式Kファイル本体を取得・解凍できたわけではないため、取得済みとは扱わない。
- 一括再集計の設計は、開催場コード×登録番号×公式集計期間で対象レースを抽出し、raw finish symbolを保持したうえで、counted_starts、finish_1、finish_2、finish_3を別々に集計する。
- 公開されている競走成績データ説明では、1～6着・F・L1・S1・S2・K1を出走数に数え、L0・S0・K0は除外する。実装時はこの区別を必ずraw symbolで保持し、未知記号は自動分類しない。
- 2連対率=(1着+2着)/出走数、3連対率=(1着+2着+3着)/出走数。出走数0は未経験/期間内出走なし、出走数>0かつ1～3着0は出走あり上位着なし、と分離する。
- 公式Kファイル実物のレイアウトとraw symbolを検証するまではparser実装・CSVの一括再分類を行わない。既存46人の分類は暫定のまま。production main.pyは変更なし。


## 2026-12-18 非公式JSON履歴APIの補助利用と限界

- 後継APIの仕様書: https://github.com/boatraceopenapi/api/blob/gh-pages/docs/v1/schema.md
- コード表: https://github.com/boatraceopenapi/api/blob/gh-pages/docs/v1/codes.md
- 年別アーカイブ: https://github.com/boatraceopenapi/api-archive
- 1日単位のJSONは `https://boatraceopenapi.github.io/api-archive/v1/YYYY/YYYYMMDD.json`。年別ZIPは `https://github.com/boatraceopenapi/api-archive/releases/download/v1-YYYY/v1-YYYY.zip`。公開仕様上、2020-01-01以降のデータが対象。
- APIは非公式で、正確性・完全性が保証されない。公式Kファイルの代替・確定根拠にはしない。
- `result.racers` の `number`（登録番号）、`place_number`、`place_number_source` を候補者の履歴照合に使う。登録番号を主キーにし、氏名を主キーにしない。
- コード表では1～6が着順、7～13が失格等、14がF、15がL、16が欠場。1～6着とFは、公開されている出走数算定ルール上、出走数に含まれる。
- ただしAPIの正規化コードでは、失格・出遅れ・欠場について責任区分（S0/S1/S2、L0/L1、K0/K1）が保持されない。よって7～13、15、16だけの履歴から出走数算定対象かどうかを確定してはならない。
- 判定ルール: 1～6またはFの記録が1件でもあれば「対象期間内に算定対象出走あり」の強い反証として扱う。該当記録がなくても「出走なし」とは確定せず、公式Kファイルまたは公式履歴で再確認する。7～13、L、欠場だけの場合は unresolved とする。
- API履歴で1～3着が見つかれば当地3連対率0.00と矛盾するため、期間・場・選手番号・元の出走表の集計期間を再点検する。APIで3着以内が見つからないことだけでは、分母が0かどうかは証明できない。
- 現時点ではAPIの日次データ実物をこの監査環境で取得・検証できていない。実データ取得・全候補の走査は未実施。上記は仕様に基づく利用設計であり、CSVの分類変更は行っていない。


## 2026-12-18 艇愛DB API接続状況の再確認

- 既存の低頻度プローブ `second_gen_boatrace_db_probe.py` と `.github/workflows/boat-ai-db-research.yml` を確認。すでに最大3リクエスト/回、20時間クールダウン、raw APIデータを保存しない安全策が設定されている。
- 最新保存済みプローブ結果 `data/second_gen_boatrace_db_probe.json` は 2026-12-16T23:56:36Z、sample racer 4544、最初の `/api/meta/` リクエストでHTTP 429 rate-limited。プロフィール・全出走CSVのリクエストには進んでいない。
- したがって、現時点でCSVヘッダーや候補選手の全出走履歴を取得・確認できたとは言えない。追加リクエストを連打せず、既存の20時間クールダウンと1日数回までという提供元の利用条件を守る。
- API仕様ページは全出走CSVのエンドポイントを明示し、出走数算定に使うS0/S1/S2、L0/L1、K0/K1の定義も公開している。APIの応答が安定して取得できた場合は、まず少数の候補で列構造と場コード列の有無を確認し、その後にだけ候補CSVと照合する。
- 今回は監査文書のみ更新。候補CSV・production main.py・APIプローブ設定は変更していない。

## Critical window-alignment hold (2026-12-18)

A reconciliation issue must be resolved before treating the 21 rows currently marked `official_page_confirmed` in the candidate CSV as valid classifications for the zero-valued source fields.

The BOAT RACE official site's general race-card explanation says the local-statistics period begins on January 1 of the year 24 months before the month containing the event's first day, and ends on the day before the pre-inspection date. For a December 2026 event, that general rule implies 2024-01-01 through the day before that event's pre-inspection date. Official reference: https://www.boatrace.jp/owpc/pc/extra/about.html

However, several venue entrant-history pages previously used in this audit display a different period, such as 2023-11-01 through 2026-10-31, and sometimes label records as "3年間出走なし". Those venue-page labels may be valid for that page's own displayed three-year history, but they are not automatically proof that the racer had no starts in the exact window used to calculate the zero-valued fields in the input JSON/API. The input data's provenance and local-statistics calculation window have not yet been independently established.

Therefore:
- Treat the CSV's 21 `official_page_confirmed` labels as **legacy page-level confirmations only**, not as final source-window classifications.
- Do not report 21/46 as the validated no-start count, and do not promote these rows to model features or exclusions.
- For every candidate, record separately (a) the input source and its calculation window, (b) the venue page's own displayed window, and (c) the official BOAT RACE standard window where applicable.
- A venue-page label is conclusive for the input zero only if its period and counting definition are shown to match the input field's source. Otherwise retain `unknown` for the source-window classification, while preserving the page-level evidence.
- The first next step is to identify the provenance and calculation window of the local fields in `data/20261216.json` / its upstream API. Only then select a matching official-history or result-file validation sample.

This hold does not change the candidate extraction (67 rows / 46 venue-racer pairs), production prediction logic, or any live predictions. It corrects the interpretation of the existing audit evidence.

## Upstream field provenance identified (2026-12-18)

The candidate snapshot `data/20261216.json` is consumed from the unofficial Boatrace Open API. Its published project documentation states that it publishes race-card, pre-race and result data based on BOAT RACE public information, and explicitly warns that it is unofficial and that accuracy/completeness are not guaranteed. The v1 schema identifies `local_win_rate`, `local_top_2_percent`, and `local_top_3_percent` as the local statistics fields in the racer/race-card data. The project's mirror documentation further states that race-card statistics are the values shown on the official race card, and that historical preview data may be refreshed later; the race-card statistics themselves do not include that race's result.

This narrows the audit question: the 0.0 values in the 2026-12-16 snapshot should be interpreted as values copied from the official race-card display, not as an independently calculated three-year statistic in our own code. The relevant official calculation rule is therefore the BOAT RACE race-card rule: for a December 2026 event, the start of the local-statistics window is 2024-01-01, and the end is the day before the event's pre-inspection date. The exact end date must be resolved per venue/event; the daily JSON snapshot does not itself include a verified pre-inspection date field.

Consequences for the audit:
- Use the Open API only as the transport/source of the displayed race-card values; it is not the authority for the calculation rule.
- Keep the BOAT RACE official calculation rule as the reference window, and record each event's actual pre-inspection date before validating a candidate.
- A venue's separate entrant-history page with a 2023-11-01 to 2026-10-31 range is not an exact-window match for a December 2026 official race-card field. Preserve it as supporting history, but do not use it alone to finalize the source-window classification.
- Prefer a historical official race-card PDF or other archived official display for the exact race date when available, plus the matching event's pre-inspection date. If unavailable, reconstruct qualifying starts from verified official result files using the exact window.
- No candidate classification or production model behavior is changed by this provenance finding.

References:
- BOAT RACE official race-card statistics period: https://www.boatrace.jp/owpc/pc/extra/about.html
- Boatrace Open API overview and limitations: https://boatraceopenapi.github.io/
- Boatrace Open API v1 schema: https://github.com/boatraceopenapi/api/blob/gh-pages/docs/v1/schema.md
- Boatrace Open API mirror notes on data timing and race-card statistics: https://github.com/boatraceopenapi/api-mirror/blob/gh-pages/docs/v1/schema.md

## 2026-12-16 candidate-event cutoff dates (official schedule cross-check)

The official BOAT RACE daily schedule for 2026-12-16 lists the following event periods for the 13 venues represented in the 46-pair candidate CSV. The official BOAT RACE guide defines the pre-inspection as the day before the race event begins; the local-statistics cutoff is the day before that pre-inspection date. Thus the table gives an event-specific cutoff, rather than assuming every venue ends on 2026-12-14.

| Venue code | Venue | Candidates | Event period | Event first day | Pre-inspection day | Local-statistics end date |
|---:|---|---:|---|---|---|---|
| 5 | 多摩川 | 3 | 2026-12-16–20 | 2026-12-16 | 2026-12-15 | 2026-12-14 |
| 6 | 浜名湖 | 4 | 2026-12-12–17 | 2026-12-12 | 2026-12-11 | 2026-12-10 |
| 8 | 常滑 | 5 | 2026-12-13–18 | 2026-12-13 | 2026-12-12 | 2026-12-11 |
| 10 | 三国 | 4 | 2026-12-16–19 | 2026-12-16 | 2026-12-15 | 2026-12-14 |
| 11 | びわこ | 4 | 2026-12-11–16 | 2026-12-11 | 2026-12-10 | 2026-12-09 |
| 12 | 住之江 | 2 | 2026-12-12–16 | 2026-12-12 | 2026-12-11 | 2026-12-10 |
| 13 | 尼崎 | 3 | 2026-12-16–21 | 2026-12-16 | 2026-12-15 | 2026-12-14 |
| 14 | 鳴門 | 5 | 2026-12-15–20 | 2026-12-15 | 2026-12-14 | 2026-12-13 |
| 15 | 丸亀 | 3 | 2026-12-13–18 | 2026-12-13 | 2026-12-12 | 2026-12-11 |
| 17 | 宮島 | 4 | 2026-12-16–20 | 2026-12-16 | 2026-12-15 | 2026-12-14 |
| 18 | 徳山 | 4 | 2026-12-12–17 | 2026-12-12 | 2026-12-11 | 2026-12-10 |
| 22 | 福岡 | 3 | 2026-12-13–18 | 2026-12-13 | 2026-12-12 | 2026-12-11 |
| 24 | 大村 | 2 | 2026-12-15–20 | 2026-12-15 | 2026-12-14 | 2026-12-13 |

All 13 events are December 2026 events, so the official local-statistics start date is 2024-01-01 for every row. This schedule cross-check establishes the date window to test; it does **not** independently prove that a particular racer had no starts within it. The 21 legacy page-level confirmations remain provisional until their source-history coverage and counting definitions are matched to these exact windows.

Sources:
- Official BOAT RACE daily schedule and event periods for 2026-12-16: https://boatrace.jp/owpc/pc/race/index?hd=20261216
- Official explanation that pre-inspection is performed on the day before the race event: https://www.boatrace.jp/owpc/pc/extra/enjoy/guide/jiten/14/y_137.html
- Official local-statistics calculation period: https://www.boatrace.jp/owpc/pc/extra/about.html

## Official racecard cross-check of the zero fields (sample)

The archived official BOAT RACE racecard pages for 2026-12-16 were opened directly, not inferred from the third-party JSON snapshot. They show the local three-field tuple (win rate, 2-place rate, 3-place rate) as 0.00 / 0.00 / 0.00 for:

- 3401 上田隆章, Tamagawa 5R, lane 4: official racecard rows show the racer and all three local fields as 0.00.
- 5138 村本大成, Tamagawa 5R, lane 3: official racecard rows show all three local fields as 0.00.
- 4114 深澤達徳, Miyajima 3R, lane 4: official racecard rows show all three local fields as 0.00.
- 5102 原田雄次, Miyajima 3R, lane 2: official racecard rows show all three local fields as 0.00.

These pages corroborate that the zero tuple was also displayed by the official racecard for these samples, rather than being only a third-party transformation. However, the racecard itself does not show the number of starts used as the denominator. Therefore, a zero tuple still cannot by itself distinguish (a) no qualifying starts from (b) starts with no wins/top-two/top-three finishes. Do not upgrade candidate classifications solely from this check.

Official sample pages:
- Tamagawa 2026-12-16 5R: https://www.boatrace.jp/owpc/pc/race/racelist?hd=20261216&jcd=05&rno=5
- Miyajima 2026-12-16 3R: https://www.boatrace.jp/owpc/pc/race/racelist?hd=20261216&jcd=17&rno=3

## Denominator verification route and request-budget decision

The racer-results CSV endpoint is a useful candidate source because it exposes each racer's full results and the provider documents the exact start-count convention. The provider defines starts as finish positions 1–6 plus S1, S2, F, L1, K1; S0, L0, and K0 are excluded. The raw symbols are retained, so the audit must preserve the original result code and apply this convention rather than counting every row indiscriminately.

However, the endpoint is per racer (/api/racer/NNNN/results/), not a bulk endpoint. The provider asks users to limit API retrieval to a few times per day and cache results. The existing repo probe already received HTTP 429 on its first /api/meta/ request on 2026-12-16, before it could fetch even one racer CSV. Therefore:

- Do not loop over all 46 candidates or retry the 429.
- Keep the existing 20-hour cooldown and low-frequency limit; do not schedule a 46-request batch.
- Prefer the official BOAT RACE daily all-venue result downloads as the authoritative bulk route. The official download page links to the daily race-results archive and says it covers all 24 venues. The archive interface is hosted on www1.mbrace.or.jp; its file naming/layout and practical date-range retrieval still need to be established before implementation.
- If the per-racer CSV endpoint is later used, request only a very small number of racers per day, cache each CSV, record retrieval date and source, and independently reconcile sample rows against official results. Do not redistribute the provider's raw CSV.

For each candidate, filter the source rows to its own venue code and the event-specific official window already listed above. Count only the qualifying start symbols (1–6, S1, S2, F, L1, K1). A count of zero supports no_starts_in_window; a positive count with zero wins/top-two/top-three supports zero_rates_with_starts. Any unrecognized symbol or missing venue/date/result field must remain unknown until resolved. Keep all raw symbols in the local working copy, but do not commit raw third-party API payloads to the public repository.

References:
- Official bulk race-results download page: https://www.boatrace.jp/owpc/pc/extra/data/download.html
- Official daily race-results archive link: https://www1.mbrace.or.jp/od2/K/dindex.html
- Provider result-source, API and rate-limit guidance: https://boatrace-db.jp/about/data/

## Earlier fixed-offset K record note — superseded

An earlier draft described T0/TH/T1–T6 fixed offsets. Do not use those offsets for the daily LZH K archive in this audit. A separate public parser and its checked-in fixture show that the decompressed daily K archive is a Shift-JIS text report with venue headers and one text row per boat. The fixture includes ordinary finish tokens (01–06) and special tokens (S0/S2); preserve the first token verbatim. See the next section, “K-file text layout cross-check and schema caution (2026-12-18)”.

The daily K file remains the preferred bulk source. It covers results across the venues and is distributed as an LZH archive. The filename pattern is `https://www1.mbrace.or.jp/od2/K/YYYYMM/kYYMMDD.lzh`. The parser should derive the race date from the filename, retain the active venue from the venue header, and count only exact venue + registration number + venue-specific date-window matches.

Validation gate: the text parser added to this repository is a conservative first pass, not yet validated against a downloaded official archive. Before candidate classification, obtain at least one real archive, decompress it, and reconcile several races against official results, including special status cases. The official 2026-12-16 K archive has since been downloaded and decompressed successfully on a GitHub-hosted Actions runner (the extracted file was named `k261216.txt`). The first end-to-end attempt stopped after extraction because the workflow redundantly tried to copy the file onto itself. The workflow has been corrected to avoid that copy and is being rerun with text-structure validation. No candidate start count has yet been calculated.

## K-file text layout cross-check and schema caution (2026-12-18)

The official download page's `競走成績ダウンロード` link resolves to the daily K archive index at `https://www1.mbrace.or.jp/od2/K/dindex.html`. Public technical references document the daily archive naming pattern as `https://www1.mbrace.or.jp/od2/K/YYYYMM/kYYMMDD.lzh` (example for 2026-12-16: `.../202612/k261216.lzh`). The official page confirms the download covers results from all 24 venues.

A public parser implementation (`miyamamoto/boatrace-lzh`, branch `initial-release`) and its checked-in test fixture show that the decompressed K file is a Shift-JIS text report with venue section headers, race headers, and entry rows. The fixture includes rows such as `01  1 3788 ...`, `S2  2 4753 ...`, and `S0  6 5312 ...`. This is materially different from the previously noted T0/TH/T1–T6 fixed-offset record layout. Those offsets must not be applied to the human-readable LZH text unless a separate binary/record format is positively identified. For the daily LZH K archive, use the text-report structure and preserve the first status token exactly.

The public parser is useful as a format reference but is not sufficient as-is for this audit: its model reduces multiple special status tokens to `result_position=None`, losing the distinction among S0/S1/S2/F/L/K codes. Our audit parser must retain the raw status token and apply the provider's explicit start-count rule: count 01–06, S1, S2, F, L1, K1; exclude S0, L0, K0; hold any unknown token for manual review.

Download test status (updated 2026-12-18): GitHub Actions successfully downloaded `https://www1.mbrace.or.jp/od2/K/202612/k261216.lzh`, installed the `lhasa` decoder, and extracted `k261216.txt`. The first workflow attempt then failed only at a redundant copy-to-self step; a corrected workflow now validates venue headers and raw status-token rows. The validation run has not yet completed, and no candidate's starts have been counted. The previous T0/TH offset notes remain superseded and are not an implementation specification for this LZH text parser.

References:
- Official download page and link to K archive index: https://www.boatrace.jp/owpc/pc/extra/data/download.html
- Daily K archive index: https://www1.mbrace.or.jp/od2/K/dindex.html
- Daily K file URL pattern and example: https://zenn.dev/data_boatrace/articles/18ec84203f366f
- Public parser source: https://github.com/miyamamoto/boatrace-lzh/tree/initial-release
- Public parser sample fixture with raw result/status rows: https://github.com/miyamamoto/boatrace-lzh/blob/initial-release/tests/conftest.py


## Local-zero text audit runner (2026-12-18)

Added `scripts/audit_local_zero_k_text.py` and `data/local_zero_venue_audit_windows_20261216.csv`. The script reads already-decompressed daily K text files from a local directory, extracts the date from filenames containing `kYYMMDD`, tracks the venue header, and matches the candidate venue/registration pairs. It retains counts by raw status token and separately reports excluded and unknown tokens. It does not download or decompress files, does not infer zero starts from missing files, and labels parsed output as not yet officially reconciled. Unknown status tokens require manual review.

The window CSV uses the corrected official period start 2024-01-01 and each venue's pre-inspection-eve cutoff recorded above. Do not use the legacy date range embedded in older candidate-row notes as the audit window. The current runner has not yet been exercised against a real official archive, so its output must not be used to change candidate classifications or production prediction logic.

Example after placing decoded files in `data/raw/k_text/`:

```bash
python scripts/audit_local_zero_k_text.py \\
  --input-dir data/raw/k_text \\
  --candidates data/local_zero_venue_audit_candidates_20261216.csv \\
  --windows data/local_zero_venue_audit_windows_20261216.csv \\
  --output data/local_zero_venue_audit_counts_20261216.csv
```


## Latest verified status (2026-12-18)

The candidate set remains 46 venue-racer pairs. Official venue pages now confirm 23 as `no_starts_in_window`; 23 remain pending/unknown. Confirmed groups:
- Tamagawa: 3
- Hamana-ko: 4
- Tokoname: 5
- Mikuni: 3
- Suminoe: 2 (the page states four years without a local start)
- Naruto: 5
- Miyajima: 1

The following exact local-statistics windows have been captured from official event-specific pages and entered as `official_page_confirmed` in the windows CSV:
- Tamagawa: 2023-11-01 to 2026-10-31.
- Hamana-ko: 2023-12-01 to 2026-11-30.
- Tokoname: 2023-11-01 to 2026-10-31.
- Mikuni: 2023-11-01 to 2026-10-31.
- Naruto: 2023-11-01 to 2026-10-31.

The remaining venue windows are explicitly `provisional`. The parser now skips provisional windows rather than counting against them, and records the window status and evidence URL in its output. The audit script also separates all official result rows, qualifying starts, and finishes 1-3. The current one-day archive remains a parser validation sample only; no full-period K-file aggregation has been completed and no production prediction logic has changed.



## Window CSV correction (2026-12-18, latest)

The file `data/local_zero_venue_audit_windows_20261216.csv` has now been corrected to the official race-card calculation window for all 13 venues in the candidate set. All events are in December 2026, so the start date is 2024-01-01 for every venue. The event-specific end dates (day before pre-inspection) are:

| Venue code | Venue | Window end |
|---:|---|---|
| 05 | 多摩川 | 2026-12-14 |
| 06 | 浜名湖 | 2026-12-10 |
| 08 | 常滑 | 2026-12-11 |
| 10 | 三国 | 2026-12-14 |
| 11 | びわこ | 2026-12-09 |
| 12 | 住之江 | 2026-12-10 |
| 13 | 尼崎 | 2026-12-14 |
| 14 | 鳴門 | 2026-12-13 |
| 15 | 丸亀 | 2026-12-11 |
| 17 | 宮島 | 2026-12-14 |
| 18 | 徳山 | 2026-12-10 |
| 22 | 福岡 | 2026-12-11 |
| 24 | 大村 | 2026-12-13 |

The end dates are taken from the official 2026-12-16 daily schedule's event start dates, applying the official pre-inspection timing and local-statistics cutoff rule. The CSV's `official_page_confirmed` flag now means the official calculation window is established from the official rule plus the official event schedule; it does **not** mean that any candidate's individual history has been confirmed.

The older venue-specific three-year windows (for example 2023-11-01 to 2026-10-31) and entrant-history labels remain supporting page-level evidence only. They are not substitutes for the exact official race-card window. The 23 candidate rows previously marked `official_page_confirmed` in the candidate CSV must therefore remain legacy page-level evidence, not final classifications for the race-card zero tuple. Full K-file aggregation across 2024-01-01 to each venue's cutoff is still required.

Official references:
- Daily event schedule: https://boatrace.jp/owpc/pc/race/index?hd=20261216
- Official race-card local-statistics calculation rule: https://www.boatrace.jp/owpc/pc/extra/about.html
- Pre-inspection timing: https://www.boatrace.jp/owpc/pc/extra/enjoy/guide/jiten/14/y_137.html

Production prediction logic remains unchanged.
