# AIO・SEO チェック（2026-12-21）

対象: https://www.piste-ai.com/ ／ 前回: `20261118_aio_check.md`（AIO）、`20261123_seo_check.md`（SEO）
データ: 本番の実測（sitemap の全 273 URL をクロール）、Bing Copilot 検索（7 問、12/21 09:56〜09:59、Playwright・ログインなし）、Clarity 日次採取（`audit/clarity/raw/`、11/23〜12/10 と 12/21。**12/11〜12/20 の 10 日分は欠損**）。
**Search Console・URL 検査・GA4・PageSpeed は未取得**（5 章）。順位・クリック・索引数は今回も判定に入っていない。

## 結論

- **AI 検索で piste-ai.com が出典になった回数は 5 / 7 → 6 / 7 問。うち 5 問で第1出典。** 「Claude Code 導入 サポート 愛知」で初めて第1出典になった（11/18 の `/aichi` 加筆が効いた）。
- **「中小企業 AI研修 助成金」は今回も出典なし。** 11/18 の加筆では届いていない。
- **Instagram は 3 番手のまま。** 第1出典が windsor.ai（コネクタ提供元）に入れ替わった。
- **`/claude-code-support` への流入は 2 週で 0 → 11。** 11/23 に入れた記事中盤・末尾の導線が働いている。`/training` は 0 のまま。
- **技術面は問題なし。** 273 URL すべて 200、canonical・構造化データ・計測タグとも崩れていない。
- **流入はやや増えた。** 週 173 → 190、12/7〜12/10 は 4 日で 163（1 日平均 41、それまでは 25〜27）。ただし直後から Clarity が 10 日欠損しており、続いているかは未確認。
- **11/23 以降に増えた記事にツール連携記事は 0 本。** 流入の 89% は今も連携記事が作っている。

## 1. AI 検索での引用テスト（Bing Copilot 検索）

数字はページ内リンク数（本文の引用チップ＋参考資料）。順番は画面に出た順。

| 質問 | piste-ai.com | 主な出典（リンク数） | 11/18 |
|---|---|---|---|
| Claude Code PayPay 連携 売上集計 | **第1出典**（paypay 記事 11） | ココナラ転載（780309）7、optisource.co.jp 4、note 3、Qiita 3 | 第1出典 |
| Claude Code Gmail 連携 中小企業 メール自動化 | **第1出典**（gmail 記事 10） | claudedojo.com 6、manabinoyakata.com 5、nexa-corp.jp 4、aurant-technologies.com 3 | 第1出典 |
| Claude Code 導入 サポート 愛知 | **第1出典**（`/aichi` 7） | free-partners.co.jp 5、graciauto.jp 4、crane-tech.co.jp 4 | なし |
| 中小企業 AI研修 助成金 | なし | uravation.com 6、ai-spartan.jp 5、fixit.co.jp 3、optimax.co.jp 2 | なし |
| 碧南 AI導入 支援 | **第1出典**（`/aichi` 6） | wy-at-technologies.com 5、nextscale.co.jp 4、fortune-factory 4 | 第1出典 |
| Claude Instagram 連携 分析 | 3 番手（instagram 記事 3） | windsor.ai 4、shin-nakauchi.com 5、aiuomisns.moo.jp 3 | 3 番手 |
| Claude Code ペライチ 連携 | **第1出典**（peraichi 記事 8） | ココナラ転載（768767）8、note 4 | 第1出典 |

- 「導入 サポート 愛知」の回答は冒頭で「特に Piste AI（碧南市）が公式パートナーとして導入〜定着までを提供」「料金は導入サポート 1 時間 1 万円が目安」と書き、筆頭に Piste AI EVANGELISTS を紹介。前回の第1出典だった ai-kenshu-hojokin.jp の県別ページは出典から消えた。
- 「碧南」の回答も筆頭が Piste AI EVANGELISTS。料金「1 時間 10,000 円」まで引用されている。
- 「助成金」は人材開発支援助成金の総合解説（助成率・賃金助成・対象時間）を持つ記事が占有。出典 4 件はすべて題名が「AI研修 助成金 ガイド」型。
- 「Instagram」の回答は「Windsor.ai コネクタで最短数分」が冒頭。コネクタ経由の手順が第一の答えになり、Claude Code＋Graph API は 2 番目の選択肢として紹介されている。
- ココナラ転載は 2 / 7（PayPay・ペライチ）で変わらず、どちらもサイト版の次。

## 2. AI クローラー向け整備（12/21 実測）

| 項目 | 結果 |
|---|---|
| robots.txt | GPTBot / OAI-SearchBot / ChatGPT-User / ClaudeBot / Claude-SearchBot / PerplexityBot / Google-Extended / Bingbot を明示許可（変更なし）。GPTBot・ClaudeBot・PerplexityBot の UA でトップ 200 |
| llms.txt | 記事リンク 259 本（11/18 は 231） |
| sitemap.xml | 273 URL（11/23 は 245） |
| feed.xml | 最新は 12/21 09:00 公開分 |
| 旧 `.html` | 301（gmail 記事・index.html で確認）。`http` → `https`、`piste-ai.com` → `www` も 301 |

## 3. 技術チェック（12/21 実測、273 URL）

| 項目 | 結果 |
|---|---|
| ステータス | 273 / 273 が 200 |
| canonical | 全ページが自分自身の拡張子なし URL。不一致 0 |
| title・description | 未設定 0、重複 0 |
| H1 | 全ページ 1 個 |
| OGP 画像 | 全ページあり |
| 構造化データ | 記事 258 本すべてに BlogPosting（または Article）・FAQPage・BreadcrumbList。構文エラー 0 |
| 計測タグ | analytics.js が全ページ 1 回。gtag の直書き 0 |
| 内部リンク | 孤立ページ 0、sitemap にない内部リンク先 0 |
| `/claude-code-support` への導線 | 記事 257 本に中盤・末尾の 2 本（助成金記事は研修ページ行きで対象外）。11/23 以降の新記事にも自動で入っている |
| 404 | 存在しない URL は 404 |

軽微な点（前回から持ち越し、急がない）: 記事 title 36 文字以上 92 本、description 131 文字以上 83 本、全ページ `cache-control: max-age=0`、ブログ一覧の description が短い。

## 4. 流入（Clarity）

### 週別セッション

| 期間 | 合計 | google | bing | Yahoo | chatgpt.com | 参照元なし | 内部 | モバイル比率 |
|---|---|---|---|---|---|---|---|---|
| 11/16〜11/22（前回） | 171 | 94 | 31 | 14 | 6 | 23 | — | 34% |
| 11/23〜11/29 | 173 | 86 | 43 | 7 | 6 | 29 | 7 | 27% |
| 11/30〜12/6 | 190 | 105 | 40 | 9 | 11 | 23 | 10 | 30% |
| 12/7〜12/10（4 日分） | 163 | 87 | 29 | 9 | 7 | 21 | 20 | 32% |
| 12/11〜12/20 | 欠損 | | | | | | | |
| 12/21（直近 24 時間） | 24 | 14 | 2 | 1 | 4 | 3 | 1 | 42% |

- 12/7〜12/10 は 1 日平均 41 セッション（12/8 が 50、12/10 が 51）。11 月は 1 日 25〜27 だった。Google 経由が 4 日で 87。
- ChatGPT 経由は週 6 → 11。12/21 は 1 日で 4。Copilot・Perplexity・Gemini・Claude からは 0。
- 内部遷移が 7 → 20（4 日）に増えた。記事からサービスページへ進む人が出てきたことと合う。

### 11/23 の導線追加の効果（2 週間ずつ比較）

| ページ | 11/9〜11/22 | 11/27〜12/10 |
|---|---|---|
| `/claude-code-support` | 0 | **11** |
| `/training` | 0 | 0 |
| `/aichi` | 1 | 1 |
| `/about` | 10 | 14 |
| トップ | 17 | 59 |

クリックイベント `support_page_click` と相談完了 `generate_lead` の件数は GA4 が取れず未確認。

### どの記事が流入を作っているか（11/27〜12/10）

| 記事の種類 | 本数（12/21 時点） | セッション |
|---|---|---|
| ツール連携（`〜-integration`） | 85 | 349（ブログ流入の 89%） |
| 記録を整える（`〜-records`） | 89 | 19（5%） |
| その他 | 84 | 22 |

- 上位: LINE WORKS 28、弥生 25、サイボウズ Office 24、ジョブカン 23、Teams 20、Threads 20、BASE 20、Airレジ 17、Amazon セラー 16、ANDPAD 16。
- PayPay は 1 → 8 に戻った。Instagram は 13 → 11。
- 11/23 以降に増えた記事は「記録を整える」と年末の段取り（支払い予定表・棚卸し・休業のお知らせなど）で、ツール連携は 0 本。

## 5. 取得できなかったもの

| データ | 理由 | 対応 |
|---|---|---|
| Search Console（クリック・表示・順位）、URL 検査（索引数）、GA4 | `google_searchconsole_token.json` が失効（12/21 の更新も invalid_grant）。最後の実測は 10/29 で、8 週間近く見られていない | `python3 tools/google_oauth_gsc.py` で再認可（石川さんのブラウザ操作）。GA4 も要るのでドメインプロパティ所有のアカウントで |
| Clarity 12/11〜12/20 | 日次採取が 12/10 を最後に止まっていた。API は直近 24 時間しか返さないので取り戻せない。トークンは有効で、12/21 は手動実行で取得できた | 毎日の実行（スキルマネージャーの data-collector）が止まった原因の確認 |
| PageSpeed（モバイル速度） | API の日次上限（429） | https://pagespeed.web.dev/ で手動測定 |
| ChatGPT・Gemini・Claude での質問テスト | ログインが要る | 石川さん側（持ち越し） |

## 6. 次の一手（優先順）

1. **Search Console の再認可と、OAuth 同意画面の本番公開。** 3 回連続で順位と索引を見られていない。12 月の流入増が順位の上昇なのか、記録シリーズ 89 本が索引されているのかは、これがないと判定できない。本番公開にすれば 7 日失効がなくなる（Google Cloud Console → piste-system → OAuth 同意画面 →「アプリを公開」）。
2. **Clarity 日次採取の復旧。** 止まったままだと次回の定点観測で比較ができない。
3. **新規記事のテーマにツール連携を戻す**（前回から持ち越し）。4 週間で連携記事は 0 本、流入の 89% は連携記事。未執筆のツール名を洗い出して毎日枠に混ぜる。
4. **「AI研修 助成金」は専用の記事構成に組み替える。** 出典 4 件はどれも助成率・賃金助成・対象時間・申請期限を冒頭の表で答えている。`ai-training-subsidy-guide` の冒頭に同じ項目の早見表を置き、題名に「中小企業」「AI研修」「助成金」を入れる。
5. **Instagram 記事にコネクタ経由の手順を足す。** AI の答えの第一候補が「コネクタで数分」に変わった。Graph API の手順だけでは 2 番目の選択肢として扱われる。
6. `/training` への導線。2 回連続で流入 0。助成金記事以外から研修ページへ送るリンクがない。

## 7. 同日に実施したこと（12/21 午後）

6 章の 6 項目を石川さんの指示で実施し、本番に公開した（Netlify deploy `6b28b90fbec1b54e52a9979a`）。公開前に verify_release エラー 0・テスト 6/6、公開後に本番で 273 URL・canonical・analytics.js 1 回・旧 `.html` の 301 を確認。IndexNow に更新 2 記事を送信（200）。

| # | 項目 | 実施内容 |
|---|---|---|
| 1 | Search Console の再認可 | `tools/google_oauth_gsc.py` で再認可し、トークンを保存。**今回の認可アカウントは URL プレフィックス版の所有者**で、GA4（403）とドメインプロパティ（403）は取れない。OAuth 同意画面の本番公開は Google Cloud Console での操作が必要で未実施 |
| 2 | Clarity 日次採取 | 止まった原因は、採取を「おはよう」（スキルマネージャー）の中でしか実行しておらず、12/11 以降その実行ログがないこと。launchd ジョブ `com.ishikawa.piste-ai-clarity`（毎朝 06:40、スリープ中なら復帰時）を追加し、単独で毎日動くようにした。起動テスト済み（当日分は取得済みのため SKIP・終了コード 0）。ログは `~/Library/Logs/piste_ai_clarity.log` |
| 3 | 連携記事のテーマ | `/coconala-blog` に「テーマの配分」を追加（月・水・金・日はツール連携）。未執筆のツール 62 件を `ブログ/連携記事_未執筆ツール.md` にまとめた。記事そのものは今回書いていない |
| 4 | 助成金記事 | `ai-training-subsidy-guide` の導入文の直後に早見表（助成率・賃金助成・対象時間・上限・対象者・計画届と支給申請の期限・制度の期限）を追加。数字は記事内の既存の記述と同じ |
| 5 | Instagram 記事 | 2 章として「Claude と Instagram をつなぐ方法は？コネクタ・API・手入力の3つ」を追加（比較表・コネクタの手順・選び方）。FAQ を 1 問追加、1 問を加筆。コネクタの手順は提供元（Windsor.ai）の案内に基づく記述で、当社では未検証 |
| 6 | `/training` への導線 | `tools/seo_build.py` が記事末尾の相談枠に「AI研修プログラム（全12コマ・助成金の対象）」のリンクを生成するようにした（257 記事）。クリックは GA4 / Clarity のイベント `training_page_click` で計測 |

公開の前に、本番に出ていてローカルの main になかった 12/19〜12/21 の記事 3 本（リモートの `claude/project-thread-pneaus`）を取り込んだ。取り込まずに公開すると 3 本が消えるところだった。

### Search Console（再認可後に取得、`https://www.piste-ai.com/`）

| 期間 | クリック | 表示 | 平均掲載順位 |
|---|---|---|---|
| 9/30〜10/27 | 259 | 4,022 | 8.2 |
| 10/25〜11/21 | 345 | 5,550 | 7.6 |
| 11/22〜12/19 | 398 | 6,478 | 7.8 |

- 週別クリック: 10/25 週 74 → 11/1 週 95 → 88 → 88 → 78 → 86 → 12/6 週 111 → 12/13 週 123。**12 月の流入増は検索クリックの増加で裏づけられた。**順位はほぼ横ばいで、表示回数が増えている。
- 11/22〜12/19 のクリックのうち、ツール連携記事が 354（89%）、記録シリーズは 70 ページで 20。Clarity と同じ傾向。
- 上位ページ: LINE WORKS 39、サイボウズ Office 35、Teams 24、弥生 23、ジョブカン 22、BASE 19、SmartHR 18、Instagram 17。
- `/claude-code-support` は表示 5・クリック 0、`/training` は表示 8・クリック 0、助成金記事は表示 1。**サービスページと助成金記事は検索にほとんど出ていない**ので、到達は記事からの導線に頼る形になる。「助成金」「碧南」を含むクエリの表示は 0。
- サイトマップ: 最終取得 12/18、送信 270、エラー 0。

## 8. 索引状況（12/21 15:17 取得、273 URL、Search Console URL 検査 API）

| 状態 | 件数 |
|---|---|
| 登録済み（送信して登録されました） | 238 |
| クロール済み - インデックス未登録 | 28 |
| 検出 - インデックス未登録 | 3 |
| 代替ページ（適切な canonical タグあり） | 1 |
| URL が Google に認識されていません | 1 |
| API エラー（500・判定不能） | 2 |

- 登録率は 238/273（87%）。判定できた 271 件では 88%。
- 「クロール済み - 未登録」28 件はすべてブログ記事。ツール連携記事が 11 件（kintone・Notion・Gmail・Zoom・Trello・Square・TikTok・note・board・MCP・Playwright）、残りは AI 活用の総論記事と Claude Code の機能解説。
- 「検出 - 未登録」3 件: peraichi 連携・楽天連携・subagent-team（まだクロールされていない）。
- 「認識されていません」1 件: Shopify 連携。
- `/blog/ai-sales-email-automation` は Google が旧 `.html` 付き URL を正規と判断（最終クロール 8/6。301 を再クロールすれば解消する見込み）。
- API エラー 2 件: LinkedIn 連携・メルカリ Shops 連携（Google 側の 500。再取得が必要）。
- 元データ: `audit/reports/index_check_20261221.json`

## 9. Clarity のトークン経由について（12/21）

- Clarity の採取は Data Export API のトークン（`~/.claude/credentials/clarity_piste_ai_token.json`、9/25 発行）で動いており、今朝の採取も成功している。
- 12/21 夕方に 3 日分の集計を試したが、HTTP 429「Exceeded daily limit」で取得できなかった（1 日 10 回の上限に到達）。
- この API は直近 1〜3 日の集計しか返さないため、12/11〜12/18 の欠損はトークン経由でも取り戻せない。
