# AIO・SEO 実施記録（2026-12-25）

対象: https://www.piste-ai.com/ ／ 12/25 の調査で挙げた 4 項目の実施結果。

| # | 項目 | 結果 |
|---|---|---|
| 1 | Search Console の AI レポート | 閲覧できた。28 日で 52 クリック・865 表示（CTR 約 6%）。見方を定点観測の手順に追加 |
| 2 | 記録シリーズの停止と統合 | 新規の追加を停止（ルールを変更）。統合は案まで。**記事の削除・転送はしていない** |
| 3 | 上位の連携記事の更新 | 5 本を更新して本番公開 |
| 4 | サービスページの強化 | `/claude-code-support` と `/training` を更新して本番公開 |

## 1. Google の AI 検索での表示（Search Console「検索パフォーマンス > 生成 AI」、ベータ版）

場所: ドメインプロパティ `sc-domain:piste-ai.com` → 検索パフォーマンス → 生成 AI。12/25 に閲覧。

| 期間 | クリック | 表示 | CTR | ページ数 |
|---|---|---|---|---|
| 28 日（11/26〜12/23） | 52 | 865 | 約 6% | 90 |
| 3 か月（9/24〜12/23） | 86 | 1,626 | 5.3% | 115 |

- 3 か月のクリックの 6 割が直近 28 日に集まっている。1 日の表示は 12 月初めの 20 前後から、中旬以降は 40〜50 の日が増えた。
- 28 日の上位（クリック / 表示）: ジョブカン 7/41、STORES 6/33、サイボウズ Office 5/56、弥生 4/44、ANDPAD 4/35、BASE 3/36、Airレジ 3/26、LINE WORKS 2/65、SmartHR 2/34、楽楽精算 2/27。**すべてツール連携記事。**
- 表示が多いのに選ばれていない記事（3 か月）: YouTube 0/71、Teams 1/77、PayPay 1/59、Instagram 6/218。
- `/claude-code-support` は一覧に見当たらず、`/training` は 0/1、助成金記事は 0/3。
- Google の AI 検索だけの数字で、ChatGPT・Copilot は含まない。ChatGPT での質問テストはログインが要るため今回も未実施。

## 2. 記録シリーズ

### 停止したこと

`/coconala-blog` の「テーマの配分」と `HP/CLAUDE.md` に、「〜の記録を整える」型の新規記事を書かないルールを入れた。火・木・土は、Claude Code の使い方・業務の段取り・連携記事から選ぶ。

### 統合案（未実施・石川さんの判断待ち）

- 対象は題名が「〜を整える」型の 97 本（`-records` で終わる 89 本＋同じ型の 8 本）。11/25〜12/23 の通常検索で合計 20 クリック・544 表示。
- 同じ期間に**クリックが 1 回以上、または表示が 10 回以上**の 20 本は残す。残り 77 本を 9 本のまとめ記事に移し、元の URL はまとめ記事へ 301 転送する。
- まとめ記事は全文の貼り合わせにしない。「何を記録するか」の一覧表、共通の手順、記録ごとに違う点だけを残す。

| 分類（まとめ記事 1 本ずつ） | 本数 | 残す | まとめる | クリック / 表示 |
|---|---|---|---|---|
| A 経費・支払いの記録 | 15 | 6 | 9 | 6 / 96 |
| B 契約・届出・会社書類の期限 | 12 | 3 | 9 | 3 / 47 |
| C 従業員まわりの記録 | 8 | 2 | 6 | 7 / 94 |
| D 物・設備の台帳 | 8 | 2 | 6 | 0 / 58 |
| E 仕入・外注・取引先 | 11 | 1 | 10 | 1 / 34 |
| F お客様対応・受付 | 14 | 3 | 11 | 0 / 76 |
| G 売上・販促・値段 | 13 | 1 | 12 | 2 / 48 |
| H 店舗の日々の点検・手入れ | 11 | 0 | 11 | 0 / 35 |
| I 年末年始の準備 | 5 | 2 | 3 | 1 / 56 |

進め方の案:

1. **H（店舗の日々の点検・手入れ、11 本）だけで試す。** クリック 0・表示 35 で、失うものがいちばん少ない。
2. 4 週間、まとめ記事の表示と、サイト全体・連携記事のクリックを見る。
3. 悪化がなければ残りの分類を進める。コアアップデートの展開中は動かさない（原因を切り分けられなくなるため）。

注意: 89 本は 12/21 の点検で全件が索引に登録済みで、手動による対策も出ていない。「今すぐ消さないと危ない」状態ではない。まとめても流入が増える保証はなく、狙いは似た記事を減らして更新の手間を連携記事に回すこと。12 月公開の記事は日が浅いので、実施の直前に数字を取り直す。

## 3. 更新した連携記事

LINE WORKS・サイボウズ Office・Teams・弥生・ジョブカンの 5 本。目次の前に「連携できますか？」への答え（結論・早見表・手順・指示の例）を置き、FAQ を 1 問ずつ足した。

| 記事 | 確認して書いた事実（12/25 時点の公式情報） |
|---|---|
| LINE WORKS | 公式の WORKS MCP はメール・カレンダー・タスクが対象。トーク・掲示板は載っていない |
| サイボウズ Office | クラウド版の API は利用不可（公式コミュニティの 2017 年の回答）。CSV は予定・タイムカード・カスタムアプリ |
| Teams | Microsoft 365 コネクタで読める。職場・学校アカウントと管理者の承認が必要。文字起こしは既定でオフ |
| 弥生 | 弥生会計 Next の MCP 連携は「2026年12月以降リリース予定」 |
| ジョブカン | 公式の MCP は見つからず。CSV / Excel のダウンロードを使う |

- 実態と合わない旧記述を 2 か所直した（サイボウズの Make 連携、ジョブカンの Zapier 連携）。
- 接続手順は公式情報に基づくもので、**当社では実際につないで試していない**。
- 弥生は提供が始まったら更新が必要。

## 4. サービスページ

- `/claude-code-support`: 対応範囲の表、料金表（抜けていたプラチナ ¥100,000 を追加）、当社での使用例、FAQ 2 問。スマホでは表をカード型で表示する。
- `/training`: 題名と見出しに「中小企業向け」、費用と助成金の表、受講までの流れ。
- 更新前の実績（11/25〜12/23 の通常検索）: `/claude-code-support` 0 クリック / 7 表示（平均 50.6 位）、`/training` 0 / 8。次回はこの値と比べる。

## 公開と確認

- Netlify deploy `6b2e08e907f61b726e365015`。公開前: verify_release エラー 0、テスト 7/7、確認 URL で表示・転送・フォームの入力エラーを確認。
- 公開後: サイトマップの 277 URL がすべて 200。更新 7 ページで canonical・analytics.js 1 回・旧 `.html` の 301 を確認。IndexNow に 7 URL を送信（200）。

## 残っていること

- 統合案の判断（2 章）。
- `/aichi` の料金表は、スマホで列見出しと値の対応が分かりにくい（以前からの表示。今回は未修正）。
- 12/25 の記事「頼み方帳」（`claude-code-request-phrase-book`）は `origin/claude/blog-request-phrase-book-9w7jr7` にあり、main にも本番にも入っていない。
- 次回の定点観測（1 月下旬の目安）で、AI レポート・更新 7 ページ・サービスページの表示回数を比べる。

## 付録: 記録シリーズの一覧と案（11/25〜12/23 の通常検索）

### A 経費・支払いの記録

| 記事（`claude-code-` を省略） | 内容 | クリック / 表示 | 案 |
|---|---|---|---|
| `petty-cash-record` | 小口現金と現金払いの記録を整える | 2 / 21 | 残す |
| `parking-lot-records` | 駐車場の契約と利用の記録を整える | 2 / 8 | 残す |
| `reimbursement-records` | 立替経費の記録を整える | 1 / 21 | 残す |
| `company-vehicle-cost-records` | 社用車の燃料と走行の記録を整える | 1 / 1 | 残す |
| `postage-giftcard-records` | 切手と商品券などの金券の記録を整える | 0 / 14 | 残す |
| `foreign-currency-records` | 外貨建ての取引の記録を整える | 0 / 11 | 残す |
| `deposit-records` | 敷金・保証金・前払金の記録を整える | 0 / 8 | まとめ記事へ |
| `business-trip-records` | 出張の費用と目的の記録を整える | 0 / 4 | まとめ記事へ |
| `revenue-stamp-records` | 収入印紙の記録を整える | 0 / 4 | まとめ記事へ |
| `company-card-records` | 会社カードの利用の記録を整える | 0 / 2 | まとめ記事へ |
| `membership-sponsorship-records` | 会費と協賛金の記録を整える | 0 / 2 | まとめ記事へ |
| `entertainment-expense-records` | 交際費と手土産の記録を整える | 0 / 0 | まとめ記事へ |
| `payment-fee-records` | 支払手数料の記録を整える | 0 / 0 | まとめ記事へ |
| `utility-usage-records` | 電気・ガス・水道の使用量と料金の記録を整える | 0 / 0 | まとめ記事へ |
| `consumables-purchase-records` | 消耗品の購入記録を整える | 0 / 0 | まとめ記事へ |

### B 契約・届出・会社書類の期限

| 記事（`claude-code-` を省略） | 内容 | クリック / 表示 | 案 |
|---|---|---|---|
| `trademark-records` | 商標とロゴの登録の記録を整える | 2 / 6 | 残す |
| `insurance-coverage-records` | 保険の加入状況を整える | 1 / 12 | 残す |
| `domain-server-records` | ドメインとサーバーの契約の記録を整える | 0 / 13 | 残す |
| `shareholder-board-records` | 株主総会と取締役会の記録を整える | 0 / 7 | まとめ記事へ |
| `lease-asset-records` | リース物件の記録を整える | 0 / 6 | まとめ記事へ |
| `business-license-records` | 会社の許認可と届出の記録を整える | 0 / 1 | まとめ記事へ |
| `seal-stamping-records` | 社印と代表印の押印記録を整える | 0 / 1 | まとめ記事へ |
| `approval-records` | 社内の決裁の記録を整える | 0 / 1 | まとめ記事へ |
| `warranty-records` | 保証書と保証期間の記録を整える | 0 / 0 | まとめ記事へ |
| `document-retention-records` | 書類の保存期限と廃棄の記録を整える | 0 / 0 | まとめ記事へ |
| `corporate-certificate-records` | 会社の証明書類の取り寄せと提出の記録を整える | 0 / 0 | まとめ記事へ |
| `signboard-records` | 看板と広告物の記録を整える | 0 / 0 | まとめ記事へ |

### C 従業員まわりの記録

| 記事（`claude-code-` を省略） | 内容 | クリック / 表示 | 案 |
|---|---|---|---|
| `year-end-adjustment-records` | 年末調整の書類集めの記録を整える | 6 / 86 | 残す |
| `commuting-allowance-records` | 通勤手当と通勤経路の記録を整える | 1 / 1 | 残す |
| `overtime-records` | 残業の記録を整える | 0 / 2 | まとめ記事へ |
| `health-checkup-records` | 健康診断の受診記録を整える | 0 / 2 | まとめ記事へ |
| `job-hours-tracking` | 案件ごとの作業時間を整える | 0 / 2 | まとめ記事へ |
| `training-seminar-records` | 社員研修とセミナー参加の記録を整える | 0 / 1 | まとめ記事へ |
| `paid-leave-records` | 有給休暇の取得記録を整える | 0 / 0 | まとめ記事へ |
| `uniform-records` | 制服・作業着の支給記録を整える | 0 / 0 | まとめ記事へ |

### D 物・設備の台帳

| 記事（`claude-code-` を省略） | 内容 | クリック / 表示 | 案 |
|---|---|---|---|
| `brochure-catalog-records` | カタログとパンフレットの版と在庫の記録を整える | 0 / 30 | 残す |
| `key-holder-records` | 会社の鍵と合鍵の記録を整える | 0 / 14 | 残す |
| `fixed-asset-inventory-records` | 固定資産の現物の記録を整える | 0 / 7 | まとめ記事へ |
| `security-camera-footage-records` | 防犯カメラの映像の記録を整える | 0 / 4 | まとめ記事へ |
| `equipment-inspection-records` | 設備・備品の点検記録を整える | 0 / 1 | まとめ記事へ |
| `device-inventory-records` | 会社のパソコンとスマホの台帳を整える | 0 / 1 | まとめ記事へ |
| `lending-checkout-records` | 貸出・持ち出しの記録を整える | 0 / 1 | まとめ記事へ |
| `emergency-supplies-records` | 防災用品と備蓄品の記録を整える | 0 / 0 | まとめ記事へ |

### E 仕入・外注・取引先

| 記事（`claude-code-` を省略） | 内容 | クリック / 表示 | 案 |
|---|---|---|---|
| `vendor-bank-account-records` | 取引先の振込先の記録を整える | 1 / 14 | 残す |
| `supplier-year-end-holiday-records` | 取引先の年末年始の休みと最終の受付日の記録を整える | 0 / 5 | まとめ記事へ |
| `supplier-delivery-records` | 仕入先からの入荷の記録を整える | 0 / 3 | まとめ記事へ |
| `unbilled-work-records` | 納品と請求の記録を整える | 0 / 3 | まとめ記事へ |
| `vendor-contact-change-records` | 取引先の担当者交代の記録を整える | 0 / 3 | まとめ記事へ |
| `payment-terms-records` | 取引先ごとの支払条件の記録を整える | 0 / 2 | まとめ記事へ |
| `incoming-mail-records` | 届いた郵便物の受け取り記録を整える | 0 / 2 | まとめ記事へ |
| `industrial-waste-records` | 産業廃棄物の処理委託の記録を整える | 0 / 1 | まとめ記事へ |
| `shipping-cost-records` | 送料と配送の記録を整える | 0 / 1 | まとめ記事へ |
| `purchase-price-history` | 仕入単価の推移を整える | 0 / 0 | まとめ記事へ |
| `subcontractor-track-record` | 外注先・協力会社の依頼記録を整える | 0 / 0 | まとめ記事へ |

### F お客様対応・受付

| 記事（`claude-code-` を省略） | 内容 | クリック / 表示 | 案 |
|---|---|---|---|
| `item-hold-order-records` | お客様の取り置きと取り寄せの記録を整える | 0 / 22 | 残す |
| `photo-permission-records` | お客様の写真と掲載の許可の記録を整える | 0 / 18 | 残す |
| `waiting-queue-records` | 店頭の順番待ちと待ち時間の記録を整える | 0 / 17 | 残す |
| `message-callback-records` | 不在時の伝言と折り返しの記録を整える | 0 / 7 | まとめ記事へ |
| `lost-property-records` | お客様の忘れ物と落とし物の記録を整える | 0 / 4 | まとめ記事へ |
| `gift-wrapping-noshi-records` | 贈り物の包装とのしの記録を整える | 0 / 3 | まとめ記事へ |
| `measurement-alteration-records` | お客様の採寸とお直しの記録を整える | 0 / 2 | まとめ記事へ |
| `complaint-records` | お客様からの苦情・クレームの記録を整える | 0 / 1 | まとめ記事へ |
| `allergy-request-records` | お客様のアレルギーの申し出の記録を整える | 0 / 1 | まとめ記事へ |
| `condolence-celebration-records` | 慶弔の記録を整える | 0 / 1 | まとめ記事へ |
| `customer-list-deduplication` | 顧客名簿の重複と表記ゆれを整える | 0 / 0 | まとめ記事へ |
| `customer-acquisition-channels` | お客様の来た経路を整える | 0 / 0 | まとめ記事へ |
| `visitor-records` | 来客の記録を整える | 0 / 0 | まとめ記事へ |
| `customer-deposit-items-records` | お客様からの預かり品の記録を整える | 0 / 0 | まとめ記事へ |

### G 売上・販促・値段

| 記事（`claude-code-` を省略） | 内容 | クリック / 表示 | 案 |
|---|---|---|---|
| `change-fund-exchange-records` | レジの釣り銭と両替の記録を整える | 2 / 33 | 残す |
| `shelf-display-change-records` | 売り場の陳列替えの記録を整える | 0 / 4 | まとめ記事へ |
| `stamp-point-card-records` | お客様のスタンプカードとポイントの記録を整える | 0 / 3 | まとめ記事へ |
| `lucky-bag-records` | 店の初売りの福袋の記録を整える | 0 / 3 | まとめ記事へ |
| `price-tag-display-records` | 値札と店頭の値段の表示の記録を整える | 0 / 2 | まとめ記事へ |
| `weather-customer-count-records` | 天気と客数の記録を整える | 0 / 2 | まとめ記事へ |
| `prepaid-ticket-records` | 回数券と前払いの記録を整える | 0 / 1 | まとめ記事へ |
| `discount-records` | 値引きの記録を整える | 0 / 0 | まとめ記事へ |
| `promotion-campaign-results` | 販促・キャンペーンの結果を整える | 0 / 0 | まとめ記事へ |
| `waste-loss-records` | 廃棄・ロスの記録を整える | 0 / 0 | まとめ記事へ |
| `returns-defect-log` | 返品・不良品の記録を整える | 0 / 0 | まとめ記事へ |
| `near-miss-records` | ヒヤリハットの記録を整える | 0 / 0 | まとめ記事へ |
| `sample-records` | 見本と試供品の記録を整える | 0 / 0 | まとめ記事へ |

### H 店舗の日々の点検・手入れ

| 記事（`claude-code-` を省略） | 内容 | クリック / 表示 | 案 |
|---|---|---|---|
| `heater-kerosene-records` | 店の暖房器具と灯油の補充の記録を整える | 0 / 9 | まとめ記事へ |
| `light-bulb-replacement-records` | 店の照明の球切れと交換の記録を整える | 0 / 8 | まとめ記事へ |
| `fridge-temperature-records` | 冷蔵庫と冷凍庫の温度の記録を整える | 0 / 6 | まとめ記事へ |
| `pest-inspection-records` | 害虫とねずみの見回りの記録を整える | 0 / 5 | まとめ記事へ |
| `closing-lockup-fire-check-records` | 閉店時の戸締りと火の元の確認の記録を整える | 0 / 3 | まとめ記事へ |
| `snow-removal-icing-records` | 店先の雪かきと凍結の手当ての記録を整える | 0 / 3 | まとめ記事へ |
| `plant-care-records` | 店先の植木と観葉植物の手入れの記録を整える | 0 / 1 | まとめ記事へ |
| `cleaning-duty-records` | 店内の清掃と当番の記録を整える | 0 / 0 | まとめ記事へ |
| `temporary-closure-records` | 臨時休業と営業時間の変更の記録を整える | 0 / 0 | まとめ記事へ |
| `towel-laundry-records` | 店で使うタオルとおしぼりの洗い替えの記録を整える | 0 / 0 | まとめ記事へ |
| `humidifier-humidity-records` | 店の加湿器と室内の湿度の記録を整える | 0 / 0 | まとめ記事へ |

### I 年末年始の準備

| 記事（`claude-code-` を省略） | 内容 | クリック / 表示 | 案 |
|---|---|---|---|
| `new-year-card-list-records` | 年賀状の送り先と喪中の記録を整える | 1 / 15 | 残す |
| `year-end-calendar-gift-records` | 店の年末に配るカレンダーと粗品の記録を整える | 0 / 25 | 残す |
| `year-end-cleaning-records` | 年末の大掃除の記録を整える | 0 / 7 | まとめ記事へ |
| `new-year-decoration-records` | 店の正月飾りの出し入れの記録を整える | 0 / 6 | まとめ記事へ |
| `year-end-party-booking-records` | 店の忘年会と新年会の団体予約の記録を整える | 0 / 3 | まとめ記事へ |
