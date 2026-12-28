# AIO・SEO チェック（2026-12-28）

対象: https://www.piste-ai.com/ ／ 前回: `20261221_aio_seo_check.md`、施策: `20261225_aio_seo_actions.md`
データ: 本番の実測（sitemap の全 271 URL）、Bing Copilot 検索（7 問、ログインなし）、Search Console の画面（ドメインプロパティ、11/29〜12/26）、Clarity（GAS のシート、12/22〜12/28）。
GA4・PageSpeed・URL 検査 API は未取得（6 章）。12/25 の施策は公開から 3 日なので、効果はまだ判定しない。

## 結論

- **検索から外れる記事が増えている。** 「クロール済み - インデックス未登録」は 10 月初めの約 3 件から 43 件になった（12/25 時点）。12/21 に登録済みだった記事のうち、少なくとも 14 本が新たに外れた。
- **サイトマップの更新日が古いままになっている。** 記事 256 本のうち 155 本で、ページの更新日より sitemap.xml の lastmod が古い。12/25 に更新した連携記事 5 本も 6〜7 月の日付のまま。Google に更新が伝わりにくい状態で、外れた記事の多くが 7〜9 月を最後に再クロールされていないことと合う（因果は未確定）。
- **流入は伸びている。** 検索クリック 435（28 日）、Google の AI 検索 55 クリック・909 表示。Clarity は 7 日で 237 セッション。
- **Copilot の引用は 6 / 7 問で維持。** 「碧南 AI導入 支援」は第1出典から 2 番手に下がった。
- 新規記事は 12/22〜12/28 の 7 本ともツール連携ではない。連携記事の日にあたる 4 日（水・金・日・月）も 0 本。

## 1. インデックス（Search Console、12/25 時点）

| 状態 | 件数 |
|---|---|
| 登録済み | 238 |
| クロール済み - 未登録 | 43（記事 40、旧 `.html` 2、feed.xml 1） |
| 検出 - 未登録 | 3 |
| リダイレクト / 代替ページ | 13 / 1（正常） |

手動による対策: なし。43 件のうち一覧で URL を確認したのは 40 件（残り 3 件は未表示）。

- 12/21 の URL 検査で未登録だった 28 本のうち、24 本は 10/29 には登録済みだった。
- 12/21 に登録済みで今回未登録の 14 本: ai-sales-growth-examples / microsoft365 / backlog / sansan / minne / google-sheets / stripe（以上は連携記事を含む）/ deliverable-review-process / loop-scheduler-automation / task-delegation-boundary / automation-inventory-cleanup / automation-handover / ai-presentation-automation / complaint-first-response。
- このうち 13 本は、12/21 の時点で最終クロールが 8〜9 月だった。同じ条件（登録済み・最終クロールが 9 月以前）の URL は 12/21 に 60 件あり、**残り約 47 件も続いて外れるおそれがある。**
- 未登録の連携記事: gmail / notion / zoom / square / trello / note / board / microsoft365 / backlog / sansan / minne / google-sheets / stripe ほか。Gmail 記事は Copilot では第1出典なのに Google には未登録。

### サイトマップの不具合

- `tools/seo_build.py` の `build_sitemap` が、記事の lastmod に公開日（`a.iso`）を入れている。`tools/modified.json` の更新日が使われていない。
- 例: gmail 記事はページと構造化データが 2026-09-17、サイトマップは 2026-05-05。LINE WORKS 記事は 2026-12-25 に対して 2026-07-07。

## 2. AI 検索での引用（Bing Copilot 検索）

画面が「AI モード」に変わりリンク数を前回と同じ方法で数えられないため、参考資料欄の順番で比べる。

| 質問 | 今回 | 12/21 |
|---|---|---|
| Claude Code PayPay 連携 売上集計 | 第1出典 | 第1出典 |
| Claude Code Gmail 連携 中小企業 メール自動化 | 第1出典 | 第1出典 |
| Claude Code 導入 サポート 愛知 | 第1出典 | 第1出典 |
| 中小企業 AI研修 助成金 | 4 回中 1 回だけ本文で引用 | なし |
| 碧南 AI導入 支援 | 2 番手（2 回とも） | 第1出典 |
| Claude Instagram 連携 分析 | 2 番手 | 3 番手 |
| Claude Code ペライチ 連携 | 第1出典 | 第1出典 |

- 助成金: 引用されたのは助成額の計算例と申請の注意点。12/21 に足した早見表の範囲と合うが、残り 3 回は出典に入らず、安定していない。このため引用ありの数には入れていない。
- 碧南: 第1出典は nextscale.co.jp の碧南市専用ページ。他の 2 社も碧南市の専用ページで、自社だけ愛知県全体のページ（`/aichi`）。
- 同じ質問でも回ごとに出典が変わる。1 週間での順位差は揺れの可能性がある。

### Google の AI 検索（Search Console「生成 AI」）

| 期間（28 日） | クリック | 表示 |
|---|---|---|
| 11/26〜12/23 | 52 | 865 |
| 11/29〜12/26 | 55 | 909 |

上位はジョブカン 7、STORES 6、BASE 5、サイボウズ Office・弥生・ANDPAD 各 4。すべてツール連携記事。

## 3. 通常の検索（Search Console）

| 期間（28 日） | クリック | 表示 | 平均順位 |
|---|---|---|---|
| 11/22〜12/19 | 398 | 6,478 | 7.8 |
| 11/29〜12/26 | 435 | 7,300 | 7.8 |

2 つの期間は 3 週間重なる。前者は URL プレフィックス、後者はドメインプロパティの値。

- 上位: LINE WORKS 50、サイボウズ Office 37、Teams 30、ジョブカン 26、BASE 25、弥生 24、SmartHR 18、Instagram 16。
- 表示が多くクリック率が低い: Teams 1,065 表示・2.8%（8.1 位）、Instagram 507・3.2%（8.3 位）、YouTube 173・0.6%（9.7 位）。
- サービスページ: `/claude-code-support` 0 / 8（56.6 位）、`/training` 0 / 9（7.0 位）、`/aichi` 4 / 43（15.9 位）、助成金記事 0 / 1。

## 4. 流入（Clarity、12/22〜12/28 の 7 日）

- 237 セッション（1 日平均 34）。11/30〜12/6 の週は 190。
- Google 122、参照元なし 42、Bing 37、内部 20、ChatGPT 12、Yahoo 11。モバイル 30%。
- ブログ流入 207 のうち、ツール連携記事が 185（89%）、記録シリーズは 6。
- `/claude-code-support` 3、`/training` 0、`/about` 7、`/aichi` 2、トップ 41。`/training` への導線は 12/21 に入れたが、流入はまだない。

## 5. 技術チェック（271 URL）

| 項目 | 結果 |
|---|---|
| ステータス 200 / canonical / H1 / OGP / analytics.js 1 回 / gtag 直書きなし | 全ページ正常 |
| title・description の未設定・重複、JSON-LD の構文エラー、孤立ページ | 0 |
| 統合した 11 本の 301 転送、旧 `.html`・http・www なしの 301、404 | 正常 |
| robots.txt・AI クローラー 4 種の応答・llms.txt（記事リンク 262）・feed | 正常 |
| **sitemap.xml の lastmod** | **155 本が古い（1 章）** |

軽微（持ち越し）: 長い title 94 本、長い description 84 本。

## 6. 計測まわりの不具合

| 対象 | 状態 | 対応 |
|---|---|---|
| Search Console / GA4 の API | `google_searchconsole_token.json` が 12/21 の再認可から 7 日で失効 | 再認可。OAuth 同意画面を本番公開すれば 7 日失効を避けられる見込み |
| Clarity の採取（GAS） | 正常。12/22〜12/28 を毎日取得 | なし |
| Clarity の Mac への写し | 12/25 から失敗。`google_script_boss_token.json` が失効 | 再認可 |
| 同上のスクリプト | `tools/clarity_sheet_sync.py` が日付を数値（46378 など）で読むため、今日の行を見つけられず、`daily_metrics.csv` に重複行ができている | 修正が必要 |
| Clarity のローカル採取 | 12/22 から HTTP 403。原因は未確認 | GAS が動いているので急がない |
| PageSpeed・ChatGPT などでの質問テスト | 今回は未実施 | — |

## 7. 次の一手（優先順）

1. **サイトマップの lastmod を実際の更新日に直して公開する。** `build_sitemap` で `modified.json` の日付を使う。タグだけの変更で日付を動かさないルールは維持する。
2. **外れた記事のインデックス登録をリクエストする。** Search Console の URL 検査から手動で行う。連携記事（gmail・notion・zoom・google-sheets・stripe・microsoft365 など）を先にする。1 日の上限があるので数日に分ける。
3. 外れた記事のうち AI 活用の総論（`ai-*`）は、登録を戻すより統合や書き直しの候補として扱う。
4. 記事のテーマを連携記事に戻す。ルールは 12/21 に入れたが、クラウド側で公開している記事には反映されていない。
5. 碧南市の専用ページを作るか判断する。
6. API の再認可と、Clarity の写しの修正。

記録シリーズの統合の判定は予定どおり 2027-01-22 以降。登録から外れる記事が増えているため、サイト全体の増減を統合の影響と取り違えないこと。

## 8. 同日に実施したこと（12/28 午後）

| 項目 | 結果 |
|---|---|
| サイトマップの更新日 | `tools/seo_build.py` を修正し、記事は `dateModified`、固定ページは最後に内容を変えた日（git）を使うようにした。本番公開済み（Netlify deploy `6b31f18217419729460642c4`）。verify_release エラー 0、テスト 7/7、公開後に古い日付の記事 155 → 0 本、全 271 URL が 200。IndexNow に 174 URL を送信（200） |
| 登録リクエスト | 17 本が受付済み（1 日の上限に到達）。連携記事 15 本（gmail / notion / zoom / google-sheets / stripe / microsoft365 / trello / square / sansan / backlog / note / board / minne / tiktok / mcp）と slash-commands / hooks-automation。先に申請した 12 本は 10〜30 分ほどで再クロールされ、登録済みに戻ったことを URL 検査 API で確認 |
| Search Console の再認可 | 完了。URL プレフィックス版（`https://www.piste-ai.com/`）は取得可。認可されたのは 12/21 と同じ種類のアカウントで、GA4 とドメインプロパティは 403 のまま |
| Clarity の写し | `google_script_boss_token.json` だけを再認可。日付が数値になる不具合も `tools/clarity_sheet_sync.py` で修正し、12/28 分まで同期（重複行 0） |

残りの登録リクエスト（翌日以降）:
- claude-code-: plan-mode-business / business-guide / playwright-automation / confidential-data-rules / invoice-registration-check / deliverable-review-process / loop-scheduler-automation / task-delegation-boundary / automation-inventory-cleanup / automation-handover / complaint-first-response
- 総論の `ai-*` 12 本は、統合か書き直しを先に判断する

再申請で登録に戻っても、需要が弱いページは再び外れることがある。次回の点検で定着を確認する。

---

## 9. 料金・LINE への到達（Clarity ヒートマップ、過去30日・12/28 取得）

トップページの到達率（母数はページ表示。PC 117、スマホ 22）。欄の位置は 12/28 時点の画面で測り、Clarity のスクロール表（5% 刻み）に当てはめた概算。期間中にトップの構成が変わっていれば、その分ずれる。

| 欄 | PC | スマホ |
|---|---|---|
| 最初の画面より下（10%） | 35（30%） | 15（68%） |
| 導入サポート 1時間 ¥10,000（30%） | 33（28%） | 12（55%） |
| 継続プラン（35〜40%） | 31（26%） | 9〜10（41〜45%） |
| LINE 案内のボタン（85%） | 23（20%） | 6（27%） |
| お問い合わせ（90%） | 21（18%） | 6（27%） |

- `/claude-code-support`（PC 14 表示）の料金表（25〜30%）は 13（93%）が到達
- PC のトップのクリック（88 件）: 「料金プラン」メニュー 6、右下の固定 LINE ボタン 1。LINE 案内のボタンは一覧に見当たらない（伏せ字の要素があるため 0 とは断定できない）。スマホのタップ内訳は未取得
- 以後は欄ごとのイベント（`plans_view`・`line_view` など）で測る。手順は `CLAUDE.md`「料金・LINE への到達調査」

## 10. 改善7項目の実施（2026-12-28 公開）

| # | 項目 | 内容 |
|---|---|---|
| 1 | 冒頭の相談・LINE の枠 | 連携記事10本（LINE WORKS・サイボウズ Office・Teams・弥生・Amazon・ジョブカン・BASE・SmartHR・Instagram・Airレジ） |
| 2 | 記事の更新 | カラーミー（公式 AIコネクター）・Slack・Dropbox（公式 MCP）を公式情報で更新。登録申請の残り11本＋カラーミーは申請枠が戻ってから |
| 3 | トップの最初の画面 | 対象・1時間 ¥10,000・公式パートナー認定を表示。「支援内容を見る」を「料金を見る」へ |
| 4 | 題名・説明文 | Teams・Instagram・YouTube・PayPay（YouTube・PayPay は本文も更新） |
| 5 | 新記事 | 勘定奉行 `claude-code-kanjo-bugyo-integration` |
| 6 | フォーム | ご相談内容を任意に。送信ボタンの下に LINE |
| 7 | 碧南市ページ | `/hekinan`。お客様の事例は掲載許可が出てから追加 |

- 変更前の数字（Search Console 11/28〜12/26）: Teams 30クリック/1,071表示、Instagram 16/518、PayPay 8/606、YouTube 1/176。公開の4週間後に比べる。
- 訂正: 点検時の「検索から外れるおそれが約47本」は過大だった。再検査で多くは登録が続いていた。

## 11. 登録申請の完了と、4都市ページ（2026-12-28）

- 登録申請: 8章の残り11本＋カラーミー・勘定奉行・碧南市ページの計14本。13本は「リクエスト済み」を確認、business-guide は「Google に登録されています」に復帰。定着は次回の点検で確認する。
- 4都市ページ: `/tokyo`・`/osaka`・`/yokohama`・`/nagoya` を作成。同日に本番公開（Netlify deploy `6b3226f7b2cbcd0476813574`）。
- 載せた公的支援は 12/28 に公式ページで確認。東京のDXリスキリング助成金は令和9年2月28日が期限なので、3月に書き直す。
- 国の人材開発支援助成金は、「生成AIを利用するために汎用的なプロンプトの作り方を学ぶ訓練」が対象外（厚労省の改正資料 001731966.pdf）。「最大75%」と書いていた `index`・`training`・`aichi`・`ai-training-subsidy-guide` に条件を書き足し、記事末尾の研修リンク（256記事）も「助成金の対象になる場合あり」に変更した（12/28 公開、deploy `6b32341cebe59ef2655bb91e`）。標準カリキュラムの1コマ目はプロンプトの型を学ぶ内容なので、助成金を使う場合は受講者の業務に合わせて組み直す。
