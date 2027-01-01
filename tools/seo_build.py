#!/usr/bin/env python3
"""SEO / AIO 後処理ビルド（冪等）。site/ 配下を直接書き換える。

やること
 1. ブログ記事の <head> を正規化: GA4 + Clarity、短縮 title、canonical、OGP、Twitter Card、
    JSON-LD（Organization / Person / WebSite / BlogPosting / BreadcrumbList / FAQPage）、RSS alternate
 2. 記事本文にパンくず・公開日・著者・「この記事でわかること」・関連記事3本を挿入
 3. 記事内画像を WebP に差し替え、width / height / loading を付与
 4. ブログ一覧にカテゴリナビを追加し、カテゴリ別一覧ページを生成
 5. トップページ・ブログ一覧のカード画像を軽量 WebP に差し替え
 6. sitemap.xml / feed.xml / llms.txt を再生成
 7. 導入サポートへの導線（2026-11-23）: 記事中盤の案内枠（seo:midcta）、末尾相談枠の
    「導入サポートの内容と料金を見る」リンク（seo:ctasub）、自社フォーム行き相談枠の料金表記を
    「1時間 ¥10,000（税込）」に統一、claude-code-support.html の連携ツール一覧（seo:toollist）

使い方: python3 tools/seo_build.py   （tools/optimize_images.py を先に実行しておく）
"""
from __future__ import annotations
import html as H
import json
import os
import re
import sys
from datetime import datetime, timezone, timedelta
import subprocess
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent / "site"
BLOG = ROOT / "blog"
IMG = ROOT / "images"
SITE = "https://www.piste-ai.com"
BRAND = "Piste AI EVANGELISTS"
COMPANY = "株式会社Piste"
GA_ID = "G-LR35246V7B"
CLARITY_ID = "w54yutjekb"
JST = timezone(timedelta(hours=9))
ORG_ID = f"{SITE}/#organization"
PERSON_ID = f"{SITE}/about.html#person"
WEBSITE_ID = f"{SITE}/#website"
SAME_AS = [
    "https://x.com/piste_ai_boss",
    "https://www.instagram.com/piste_ai",
    "https://www.threads.com/@piste_ai",
    "https://coconala.com/users/2208051",
    "https://lin.ee/Pul5f6V",
]
PHONE = "+81-566-48-6580"
MODIFIED_FILE = Path(__file__).resolve().parent / "modified.json"   # {slug: "YYYY-MM-DD"} 実質的な内容変更日
MODIFIED = json.loads(MODIFIED_FILE.read_text()) if MODIFIED_FILE.exists() else {}
KEYPOINTS_DIR = Path(__file__).resolve().parent / "keypoints"       # {slug}.json {"target","outcome","requirement"}
ADDRESS = {
    "@type": "PostalAddress",
    "postalCode": "447-0042",
    "addressRegion": "愛知県",
    "addressLocality": "碧南市",
    "streetAddress": "中後町3-3 中央ビル1F",
    "addressCountry": "JP",
}

# ---------------------------------------------------------------- カテゴリ定義
CATEGORIES = [
    ("tool-integration", "ツール連携", "Claude Code と業務ツール（会計・EC・SNS・チャット・予約など）をつなぐ自動化ガイド"),
    ("claude-code-basics", "Claude Codeの使い方", "CLAUDE.md・権限・スキル・サブエージェントなど、Claude Code を業務で安全に使いこなすための基礎"),
    ("finance", "経理・財務・資金", "資金繰り・粗利・固定費・請求書・インボイス・補助金など、お金まわりの整理と判断材料づくり"),
    ("sales-customer", "営業・顧客対応", "失注分析・休眠顧客・クレーム対応・顧客名簿・アンケートなど、売上と顧客に関わる記録の整え方"),
    ("operations", "業務記録・現場改善", "ヒヤリハット・不良品・点検・納期・外注先・仕様変更など、現場の記録を一覧にして改善につなげる方法"),
    ("ai-basics", "AI導入の基礎", "AI導入の失敗パターン・費用対効果・プロンプト術・ツール選定など、これから AI を使う中小企業向けの入門"),
]
CAT_BY_SLUG = {c[0]: c for c in CATEGORIES}

CAT_RULES = {
    "claude-code-basics": [
        "business-guide", "claude-md-rules", "claudemd-memory", "context-management", "hooks-automation",
        "loop-scheduler", "model-cost", "permission-security", "plan-mode", "playwright-automation",
        "remote-control", "skills-knowledge", "slash-commands", "subagent-team", "team-parallel",
        "websearch-research", "troubleshooting", "task-delegation", "confidential-data", "backup-and-recovery",
        "deliverable-review", "automation-handover", "automation-inventory", "automation-effect", "request-phrase-book", "resume-work", "scheduled-tasks", "memory-year-end",
    ],
    "finance": [
        "cashflow", "gross-margin", "fixed-cost", "loan-repayment", "receivables", "invoice-amount",
        "invoice-registration", "denshi-chobo", "price-revision", "quote-comparison", "subsidy",
        "new-client-credit", "ai-accounting-automation", "ai-cost-roi", "discount-records", "purchase-price", "consumables", "vehicle-cost", "utility-usage", "business-trip", "entertainment-expense", "revenue-stamp", "shipping-cost", "payment-fee", "insurance-coverage", "membership-sponsorship", "reimbursement", "fixed-asset", "lease-asset", "year-end-adjustment", "unbilled-work", "payment-terms", "deposit-records", "company-card", "foreign-currency", "postage-giftcard", "year-end-payment",
    ],
    "sales-customer": [
        "lost-deal", "dormant-customer", "complaint-first", "complaint-records", "customer-list", "survey-freetext",
        "contract-renewal", "ai-sales-email", "ai-customer-support", "ai-sns-marketing", "ai-sales-growth",
        "ai-competitor", "promotion-campaign", "acquisition-channels", "sample-records", "customer-deposit", "prepaid-ticket", "faq-answer-book",
    ],
    "operations": [
        "change-fund", "new-year-template", "year-end-calendar-gift", "year-end-cleaning", "near-miss", "returns-defect", "equipment-inspection", "spec-change", "subcontractor", "license-expiry", "waste-loss",
        "delivery-delay", "paper-document", "bcp-", "ai-inventory", "lending-checkout", "job-hours", "paid-leave", "overtime-records", "device-inventory", "training-seminar", "ai-meeting-minutes", "ai-knowledge", "emergency-supplies", "key-holder", "new-year-card", "brochure-catalog", "document-retention",
        "ai-contract-review", "ai-presentation", "ai-data-analysis", "ai-recruitment", "condolence-celebration", "approval-records", "shareholder-board", "domain-server", "incoming-mail", "visitor-records", "supplier-delivery", "corporate-certificate", "industrial-waste", "parking-lot", "signboard", "trademark", "lost-property", "temporary-closure", "photo-permission", "message-callback", "cleaning-duty", "plant-care", "towel-laundry", "item-hold", "price-tag", "light-bulb", "heater-kerosene", "humidifier-humidity", "snow-removal-icing", "new-year-decoration", "year-end-party-booking", "lucky-bag", "supplier-year-end-holiday", "work-manual-drafting", "year-end-review", "new-year-restart", "year-end-stocktaking", "year-end-holiday-notice", "business-day-calendar", "shared-folder-cleanup", "new-year-speech", "holiday-emergency-contact", "new-year-greeting-visit", "store-daily-checks",
    ],
    "ai-basics": ["ai-adoption-mistakes", "ai-automation-one-person", "ai-prompt-techniques", "ai-tools-for-business"],
}

def categorize(slug: str) -> str:
    if "-integration" in slug or "discord-notification" in slug or slug == "moneyforward-mcp-accounting":
        return "tool-integration"
    for cat, keys in CAT_RULES.items():
        if any(k in slug for k in keys):
            return cat
    return "ai-basics"

# ---------------------------------------------------------------- 短縮タイトル
TITLE_OVERRIDES = {
    # 2026-12-28: 検索語（「claude teams 連携」等）と「できること・できないこと」に合わせた題名。効果は Search Console で前後比較する
    "claude-code-colorme-integration": "Claude×カラーミーショップ連携｜公式AIコネクターの使い方",
    "claude-code-slack-integration": "ClaudeとSlackの連携方法｜公式コネクタでできること",
    "claude-code-dropbox-integration": "ClaudeとDropboxの連携方法｜公式MCPでできること",
    "claude-code-youtube-integration": "ClaudeとYouTubeは連携できる？動画の読み込みと字幕の渡し方",
    "claude-code-paypay-integration": "ClaudeとPayPayは連携できる？売上CSVを集計する手順",
    "claude-code-microsoft-teams-integration": "ClaudeとMicrosoft Teamsの連携方法｜できること・設定手順",
    "claude-code-instagram-integration": "ClaudeとInstagramの連携方法｜コネクタ・API・手入力",
    "claude-code-kanjo-bugyo-integration": "Claude Code×勘定奉行連携｜仕訳CSVの作成と点検",
    "claude-code-freee-hr-integration": "Claude Code×freee人事労務連携｜給与計算前の点検",
    "claude-code-misoca-integration": "Claude Code×Misoca連携｜請求書づくりと未入金の確認",
    "claude-code-moneyforward-expense-integration": "Claude Code×マネーフォワード経費｜重複申請の探し方",
    "claude-code-bakuraku-integration": "Claude Code×バクラク連携｜仕訳CSVの点検と二重払い防止",
    "claude-code-store-daily-checks": "店の日々の点検・手入れの記録表の作り方｜Claude Code",
    "claude-code-king-of-time-integration": "Claude Code×KING OF TIME連携｜勤怠の締め作業",
    # 自動短縮で意味が落ちるものは手で指定
    "ai-training-subsidy-guide": "中小企業のAI研修に使える助成金｜助成率・要件・申請の流れ",
    "claude-code-change-fund-exchange-records": "Claude Codeで釣り銭と両替の記録を整える｜中小企業向け",
    "claude-code-price-tag-display-records": "Claude Codeで値札と値段の表示の記録を整える｜中小企業向け",
    "claude-code-item-hold-order-records": "Claude Codeで取り置きと取り寄せの記録を整える｜中小企業向け",
    "claude-code-cleaning-duty-records": "Claude Codeで店内の清掃と当番の記録を整える｜中小企業向け",
    "claude-code-message-callback-records": "Claude Codeで伝言と折り返しの記録を整える｜中小企業向け",
    "claude-code-photo-permission-records": "Claude Codeでお客様の写真と掲載許可の記録を整える｜中小企業向け",
    "claude-code-temporary-closure-records": "Claude Codeで臨時休業と営業時間変更の記録を整える｜中小企業向け",
    "claude-code-lost-property-records": "Claude Codeで忘れ物と落とし物の記録を整える｜中小企業向け",
    "claude-code-trademark-records": "Claude Codeで商標とロゴの登録の記録を整える｜中小企業向け",
    "claude-code-signboard-records": "Claude Codeで看板と広告物の記録を整える｜中小企業向け",
    "claude-code-parking-lot-records": "Claude Codeで駐車場の契約と利用の記録を整える｜中小企業向け",
    "claude-code-postage-giftcard-records": "Claude Codeで切手と商品券などの金券の記録を整える｜中小企業向け",
    "claude-code-company-card-records": "Claude Codeで会社カードの利用の記録を整える｜中小企業向け",
    "claude-code-shareholder-board-records": "Claude Codeで株主総会と取締役会の記録を整える｜中小企業向け",
    "claude-code-domain-server-records": "Claude Codeでドメインとサーバーの記録を整える｜中小企業向け",
    "claude-code-foreign-currency-records": "Claude Codeで外貨建ての取引の記録を整える｜中小企業向け",
    "claude-code-industrial-waste-records": "Claude Codeで産業廃棄物の処理委託の記録を整える｜中小企業向け",
    "claude-code-corporate-certificate-records": "Claude Codeで会社の証明書類の記録を整える｜中小企業向け",
    "claude-code-deposit-records": "Claude Codeで敷金・保証金・前払金の記録を整える｜中小企業向け",
    "claude-code-supplier-delivery-records": "Claude Codeで仕入先からの入荷の記録を整える｜中小企業向け",
    "claude-code-visitor-records": "Claude Codeで来客の記録を整える｜中小企業向け",
    "claude-code-incoming-mail-records": "Claude Codeで届いた郵便物の受け取り記録を整える｜中小企業向け",
    "claude-code-payment-terms-records": "Claude Codeで取引先ごとの支払条件を整える｜中小企業向け",
    "claude-code-approval-records": "Claude Codeで社内の決裁の記録を整える｜中小企業向け",
    "claude-code-unbilled-work-records": "Claude Codeで納品と請求の記録を整える｜中小企業向け",
    "claude-code-key-holder-records": "Claude Codeで会社の鍵と合鍵の記録を整える｜中小企業向け",
    "claude-code-new-year-card-list-records": "Claude Codeで年賀状の送り先と喪中の記録を整える｜中小企業向け",
    "claude-code-brochure-catalog-records": "Claude Codeでカタログとパンフレットの版と在庫を整える｜中小企業向け",
    "claude-code-document-retention-records": "Claude Codeで書類の保存期限と廃棄を整える｜中小企業向け",
    "claude-code-emergency-supplies-records": "Claude Codeで防災用品と備蓄品の記録を整える｜中小企業向け",
    "claude-code-year-end-adjustment-records": "Claude Codeで年末調整の書類集めを整える｜中小企業向け",
    "claude-code-prepaid-ticket-records": "Claude Codeで回数券と前払いの記録を整える｜中小企業向け",
    "claude-code-customer-deposit-items-records": "Claude Codeでお客様の預かり品の記録を整える｜中小企業向け",
    "claude-code-revenue-stamp-records": "Claude Codeで収入印紙の記録を整える｜中小企業向け",
    "claude-code-sample-records": "Claude Codeで見本と試供品の記録を整える｜中小企業向け",
    "claude-code-complaint-records": "Claude Codeで苦情・クレームの記録を整える｜中小企業向け",
    "claude-code-reimbursement-records": "Claude Codeで立替経費の記録を整える｜中小企業向け",
    "claude-code-overtime-records": "Claude Codeで残業の記録を整える｜中小企業向け",
    "claude-code-training-seminar-records": "Claude Codeで社員研修とセミナーの記録を整える｜中小企業向け",
    "claude-code-membership-sponsorship-records": "Claude Codeで会費と協賛金の記録を整える｜中小企業向け",
    "claude-code-device-inventory-records": "Claude Codeでパソコンとスマホの台帳を整える｜中小企業向け",
    "claude-code-insurance-coverage-records": "Claude Codeで保険の加入状況を整える｜中小企業向け",
    "claude-code-payment-fee-records": "Claude Codeで支払手数料の記録を整える｜中小企業向け",
    "claude-code-shipping-cost-records": "Claude Codeで送料と配送の記録を整える｜中小企業向け",
    "claude-code-entertainment-expense-records": "Claude Codeで交際費と手土産の記録を整える｜中小企業向け",
    "claude-code-business-trip-records": "Claude Codeで出張の費用と目的を整える｜中小企業向け",
    "claude-code-paid-leave-records": "Claude Codeで有給休暇の記録を整える｜中小企業向け",
    "claude-code-utility-usage-records": "Claude Codeで光熱費の記録を整える｜中小企業向け",
    "claude-code-cybozu-office-integration": "Claude Code × サイボウズ Office連携で申請・掲示板を自動化",
    "claude-code-google-business-profile-integration": "Claude Code × Googleビジネスプロフィールで口コミ返信を自動化",
    "claude-code-google-calendar-integration": "Claude Code × Googleカレンダー連携で予定調整を自動化",
    "claude-code-google-docs-integration": "Claude Code × Googleドキュメント連携で議事録作成を自動化",
    "claude-code-google-drive-integration": "Claude Code × Googleドライブ連携で資料整理を自動化",
    "claude-code-hotpepper-beauty-integration": "Claude Code × ホットペッパービューティーで口コミ返信を自動化",
    "claude-code-food-delivery-integration": "Claude Code × フードデリバリー連携でメニュー文を自動化",
    "claude-code-rakuraku-seisan-integration": "Claude Code × 楽楽精算連携で経費精算をAI自動化",
    "claude-code-timee-integration": "Claude Code × タイミー連携で募集文・手順書をAI自動化",
    "claude-code-zoho-integration": "Claude Code × Zoho連携で顧客管理・見積請求をAI自動化",
    "claude-code-etsy-integration": "Claude Code × Etsy連携で海外販売・英語商品ページを自動化",
    "claude-code-linkedin-integration": "Claude Code × LinkedIn連携で情報発信・B2Bリード獲得を自動化",
    "claude-code-wantedly-integration": "Claude Code × Wantedly連携で採用広報・記事作成を自動化",
    "claude-code-jalan-integration": "Claude Code × じゃらん連携で宿泊プラン・口コミ返信を自動化",
    "claude-code-andpad-integration": "Claude Code × ANDPAD連携で工事日報・写真整理を自動化",
    "claude-code-make-integration": "Claude Code × Make連携で複数ステップの業務自動化を設計",
    "claude-code-ga4-analytics-integration": "Claude Code × GA4連携でアクセス解析・改善提案を自動化",
    "claude-code-search-console-integration": "Claude Code × サーチコンソール連携でSEO改善を自動化",
    "claude-code-line-official-integration": "Claude Code × LINE公式アカウント連携で顧客対応を自動化",
    "claude-code-lineworks-integration": "Claude Code × LINE WORKS連携で社内チャットを自動化",
    "claude-code-mcp-integration": "Claude CodeのMCP連携で業務ツールを統合するガイド",
    "claude-code-playwright-automation": "Claude CodeのPlaywright連携でブラウザ業務を自動化",
    "claude-code-loop-scheduler-automation": "Claude Codeの/loop機能で業務を24時間自動運転する",
    "claude-code-model-cost-optimization": "Claude CodeのOpus・Sonnet・Haiku使い分けでコスト削減",
    "claude-code-context-management": "Claude Codeで作業が長引くと精度が落ちる原因とコンテキスト管理",
    "claude-code-troubleshooting-guide": "Claude Codeの自動化が止まった・結果がおかしいときの対処法",
    "claude-code-task-delegation-boundary": "Claude Codeに任せる仕事と人がやる仕事の線引きガイド",
    "claude-code-confidential-data-rules": "Claude Codeに社内のどの情報まで渡してよい？機密情報の取り扱い",
    "claude-code-deliverable-review-process": "Claude Codeが出した成果物は誰がどう確認する？検収体制づくり",
    "claude-code-automation-effect-tracking": "Claude Codeの自動化は結局どれだけ効いた？削減時間の記録ガイド",
    "claude-code-automation-handover": "Claude Codeで組んだ自動化を担当者以外でも動かせる引き継ぎ設計",
    "claude-code-automation-inventory-cleanup": "Claude Codeで増やした自動化を棚卸しする方法",
    "claude-code-backup-and-recovery": "Claude Codeに任せた作業を元に戻せるバックアップと復旧",
    "claude-code-denshi-chobo-compliance": "Claude Codeで電子帳簿保存法のファイル名づけを自動化",
    "claude-code-bcp-emergency-preparedness": "Claude CodeでBCP（事業継続計画）の下地をつくる",
    "claude-code-invoice-registration-check": "Claude Codeで受け取った請求書のインボイス登録番号を確かめる",
    "claude-code-invoice-amount-reconciliation": "Claude Codeで請求書と発注内容の食い違いを見つける",
    "moneyforward-mcp-accounting": "マネーフォワード×MCP連携でClaude Codeが会計業務を自動化",
    "ai-prompt-techniques-business": "ChatGPTへの指示の出し方で成果が変わる！ビジネスプロンプト術",
    "claude-code-work-manual-drafting": "Claude Codeでベテランの作業のやり方を手順書の下書きにする",
    "claude-code-year-end-review-next-year-plan": "Claude Codeで一年の記録から振り返りと来年の計画を下書きする",
    "claude-code-new-year-restart-plan": "Claude Codeで年末年始の休み明けの仕事始めの段取り表をつくる",
    "claude-code-year-end-stocktaking-count-sheet": "Claude Codeで年末の棚卸しの数え表と帳簿との差の一覧をつくる",
    "claude-code-year-end-payment-schedule": "Claude Codeで年末の支払い予定表をつくり払い忘れを防ぐ",
    "claude-code-year-end-holiday-notice-drafts": "Claude Codeで年末年始の休業のお知らせを作り分ける",
    "claude-code-next-year-business-day-calendar": "Claude Codeで来年の営業日カレンダーを元表から作る",
    "claude-code-year-end-faq-answer-book": "Claude Codeで一年分のお問い合わせから答えの元帳を作る",
    "claude-code-year-end-shared-folder-cleanup": "Claude Codeで年末に共有フォルダの置き場所の地図をつくる",
    "claude-code-new-year-speech-draft": "Claude Codeで仕事始めの社長の年頭あいさつの原稿をつくる",
    "claude-code-holiday-emergency-contact-sheet": "Claude Codeで年末年始のもしもの連絡表をつくる",
    "claude-code-new-year-greeting-visit-memo": "Claude Codeで年始の挨拶回りの訪問メモをつくる",
    "claude-code-request-phrase-book": "Claude Codeでうまくいった頼み方を「頼み方帳」に残す",
    "claude-code-new-year-template-date-check": "Claude Codeで書類のひな形に残った去年の日付を見つける",
    "claude-code-memory-year-end-check": "Claude Codeが覚えた去年の前提を年末に点検する方法",
    "claude-code-scheduled-tasks-holiday-shutdown": "Claude Codeの定期実行は年末年始にPCを切るとどうなる？",
    "claude-code-resume-work-after-holiday": "Claude Codeのやりかけの会話を年明けに続きから始める方法",
}

def disp_w(s: str) -> float:
    """半角 0.5 / 全角 1 で表示幅を数える（検索結果の表示目安は全角32文字前後）"""
    return sum(0.5 if ord(c) < 0x2E80 else 1 for c in s)

MAX_W = 33

def short_title(slug: str, title: str) -> str:
    if slug in TITLE_OVERRIDES:
        return TITLE_OVERRIDES[slug]
    t = title
    if disp_w(t) <= MAX_W:
        return t
    head = re.split(r"[！!]", t, maxsplit=1)[0]
    if disp_w(head) <= MAX_W:
        return head
    m = re.match(r"(Claude Code × .+?連携で)(.+?)(をAI自動化|を自動化|をAI自動運用|をAIに.+)$", head)
    if m:
        items = m.group(2).split("・")
        for n in range(len(items), 0, -1):
            cand = m.group(1) + "・".join(items[:n]) + "をAI自動化"
            if disp_w(cand) <= MAX_W:
                return cand
    return head

# ---------------------------------------------------------------- ユーティリティ
def strip_tags(s: str) -> str:
    s = re.sub(r"<br\s*/?>", "", s)
    s = re.sub(r"<[^>]+>", "", s)
    return H.unescape(s).strip()

def esc(s: str) -> str:
    return H.escape(s, quote=True)

def img_size(path: Path):
    try:
        with Image.open(path) as im:
            return im.width, im.height
    except Exception:
        return None

def jsonld(obj) -> str:
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "</script>"

def org_node():
    return {
        "@type": ["Organization", "ProfessionalService"],
        "@id": ORG_ID,
        "name": COMPANY,
        "alternateName": BRAND,
        "url": SITE + "/",
        "logo": {"@type": "ImageObject", "url": f"{SITE}/images/logo.png", "width": 640, "height": 640},
        "image": f"{SITE}/images/ogp.jpg",
        "email": "info@piste-ai.com",
        "telephone": PHONE,
        "address": ADDRESS,
        "areaServed": [{"@type": "Country", "name": "日本"}, {"@type": "AdministrativeArea", "name": "愛知県"}],
        "founder": {"@id": PERSON_ID},
        "sameAs": SAME_AS,
        "knowsAbout": ["AI導入コンサルティング", "Claude Code", "業務自動化", "AI研修", "中小企業のDX"],
        "description": "中小企業のためのAI導入コンサルティング。Claude Code を中心に、相談・実装・定着までマンツーマンで伴走します。Anthropic 公式パートナーネットワーク認定企業。",
    }

def person_node():
    return {
        "@type": "Person",
        "@id": PERSON_ID,
        "name": "石川 卓",
        "alternateName": "いしかわ すぐる",
        "url": f"{SITE}/about.html",
        "image": f"{SITE}/images/profile.jpg",
        "jobTitle": "代表取締役 / AIコンサルタント",
        "worksFor": {"@id": ORG_ID},
        "alumniOf": {"@type": "CollegeOrUniversity", "name": "岐阜大学大学院 工学研究科"},
        "knowsAbout": ["Claude Code", "生成AIの業務活用", "中小企業のAI導入", "業務自動化", "AI研修"],
        "description": "岐阜大学工学部修士課程修了後、大手鉄鋼メーカーで約8年エンジニアとして勤務。独立後、AIエンジニア・コンサルタントとして400社以上のAI導入を支援（2026年9月時点）。フィットネスクラブ経営者としても自社業務をAIで自動化している。",
        "sameAs": SAME_AS,
    }

def website_node():
    return {"@type": "WebSite", "@id": WEBSITE_ID, "url": SITE + "/", "name": BRAND, "publisher": {"@id": ORG_ID}, "inLanguage": "ja"}

TRACKING = f"""
  <!-- Google Analytics -->
  <script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){{dataLayer.push(arguments);}}
    gtag('js', new Date());
    gtag('config', '{GA_ID}');
  </script>
  <!-- Microsoft Clarity -->
  <script type="text/javascript">
    (function(c,l,a,r,i,t,y){{
      c[a]=c[a]||function(){{(c[a].q=c[a].q||[]).push(arguments)}};
      t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;
      y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);
    }})(window, document, "clarity", "script", "{CLARITY_ID}");
  </script>
"""

SEO_STYLE = """<style id="seo-style">
.seo-breadcrumb{font-size:13px;color:#9a9a9a;margin:0 0 6px;line-height:1.6}
.seo-breadcrumb a{color:#c4a24e;text-decoration:none;margin:0;font-size:13px}
.seo-breadcrumb a:hover{text-decoration:underline}
.seo-postmeta{font-size:13px;color:#9a9a9a;margin:0 0 18px;display:flex;flex-wrap:wrap;gap:6px 18px}
.seo-postmeta a{color:#d4b96a;text-decoration:underline;text-underline-offset:3px}
body > footer{color:#a9a9a9}
.seo-keypoints{background:#232323;border-left:4px solid #c4a24e;border-radius:8px;padding:16px 20px;margin:0 0 30px}
.seo-keypoints-title{font-weight:700;color:#d4b96a;margin:0 0 8px;font-size:15px}
.seo-keypoints ul{margin:0 0 0 20px;padding:0}
.seo-keypoints li{margin-bottom:4px;color:#e2e2e2;font-size:15px}
.seo-related{margin:52px 0 12px}
.seo-related h2{font-size:20px;color:#d4b96a;border-bottom:1px solid #3a3a3a;padding-bottom:8px;margin:0 0 16px}
.seo-related-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
@media(max-width:640px){.seo-related-grid{grid-template-columns:1fr}}
.seo-related-card{display:block;background:#2c2c2c;border:1px solid #444;border-radius:10px;overflow:hidden;text-decoration:none;color:#eee}
.seo-related-card:hover{border-color:#c4a24e}
.seo-related-card img{width:100%;height:auto;display:block;aspect-ratio:3/2;object-fit:cover}
.seo-related-cat{display:block;font-size:11px;color:#c4a24e;padding:10px 12px 0;letter-spacing:.04em}
.seo-related-title{display:block;font-size:14px;line-height:1.5;padding:4px 12px 12px;font-weight:600}
.seo-related-more{margin:14px 0 0;font-size:14px}
.seo-related-more a{color:#c4a24e}
.seo-midcta{background:#232323;border:1px solid #c4a24e;border-radius:10px;padding:18px 22px;margin:36px 0}
.seo-midcta p{margin:0 0 12px;color:#e2e2e2;font-size:15px;line-height:1.8}
.seo-midcta p.seo-midcta-lead{font-weight:700;color:#d4b96a;margin:0 0 6px;font-size:16px}
.seo-midcta a.seo-midcta-btn{display:inline-block;background:#c4a24e;color:#1a1a1a;font-weight:700;padding:10px 22px;border-radius:999px;text-decoration:none;font-size:15px;margin:0}
.seo-midcta a.seo-midcta-btn:hover{background:#d4b96a}
.seo-midcta-actions{display:flex;flex-wrap:wrap;gap:10px;margin:4px 0 12px}
.seo-midcta a.seo-midcta-line{display:inline-block;background:#06c755;color:#10240f;font-weight:700;padding:10px 22px;border-radius:999px;text-decoration:none;font-size:15px;margin:0}
.seo-midcta a.seo-midcta-line:hover{background:#2fd873}
.seo-midcta p.seo-midcta-more{margin:0;font-size:14px}
.seo-midcta p.seo-midcta-more a{color:#d4b96a;text-decoration:underline;text-underline-offset:4px;margin:0;font-size:14px}
@media(max-width:480px){.seo-midcta-actions a{flex:1 1 100%;text-align:center}}
.seo-cta-sub{margin:14px 0 0;font-size:15px}
.seo-cta-training{margin-top:8px;font-size:14px}
.seo-cta-sub a{display:inline!important;background:none!important;padding:0!important;margin:0!important;border:0!important;color:inherit!important;text-decoration:underline!important;text-underline-offset:4px;font-weight:700}
</style>"""

# ---------------------------------------------------------------- 記事の読み込み
class Article:
    def __init__(self, path: Path, dates: dict, thumbs: dict | None = None):
        self.path = path
        self.slug = path.stem
        self.url = f"{SITE}/blog/{self.slug}.html"
        s = path.read_text(encoding="utf-8")
        self.src = s
        m = re.search(r"<title>(.*?)</title>", s, re.S)
        t = strip_tags(m.group(1)) if m else self.slug
        t = re.sub(r"\s*\|\s*(Piste AI EVANGELISTS|Piste)\s*$", "", t).strip()
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S)
        self.title = strip_tags(h1.group(1)) if h1 and len(strip_tags(h1.group(1))) >= len(t) - 2 else t
        self.short = short_title(self.slug, self.title)
        d = re.search(r'name="description"\s+content="([^"]*)"', s)
        self.description = H.unescape(d.group(1)) if d else ""
        k = re.search(r'name="keywords"\s+content="([^"]*)"', s)
        self.keywords = [x.strip() for x in H.unescape(k.group(1)).split(",") if x.strip()] if k else []
        published = re.search(r'"datePublished"\s*:\s*"(\d{4}-\d{2}-\d{2})', s)
        self.date = dates.get(self.slug) or (published[1].replace('-', '.') if published else None)
        if not self.date:
            raise ValueError(f"公開日が不明です。ブログ一覧の日付を確認してください: {self.slug}")
        y, mo, dd = self.date.split(".")
        self.iso = f"{y}-{mo}-{dd}"
        self.iso_dt = f"{self.iso}T09:00:00+09:00"
        modified = re.search(r'"dateModified"\s*:\s*"([^"]+)"', s)
        self.modified_dt = modified[1] if modified else self.iso_dt
        mod_override = MODIFIED.get(self.slug)
        if mod_override and mod_override > self.modified_dt[:10]:
            self.modified_dt = f"{mod_override}T09:00:00+09:00"
        self.category = categorize(self.slug)
        self.cat_name = CAT_BY_SLUG[self.category][1]
        thumb = IMG / f"blog-{self.slug}.jpg"
        if thumb.exists():
            self.thumb_base = f"blog-{self.slug}"
        elif thumbs and thumbs.get(self.slug) and (IMG / (thumbs[self.slug] + ".jpg")).exists():
            self.thumb_base = thumbs[self.slug]
        else:
            self.thumb_base = "ogp"
        body = s.split("<body", 1)[1] if "<body" in s else s
        # 生成した導線ブロックは本文の文字数・見出しに数えない（実行のたびに wordCount が変わらないように）
        body = re.sub(r"<!-- seo:(topcta|midcta|ctasub|floatcta) -->.*?<!-- /seo:\1 -->", "", body, flags=re.S)
        self.h2s = [strip_tags(x) for x in re.findall(r"<h2[^>]*>(.*?)</h2>", body, re.S)]
        self.points = [h for h in self.h2s if h and not re.search(r"目次|よくある|まとめ|導入サポート|関連記事|相談", h)][:3]
        self.faq = self._faq(body)
        self.wordcount = len(re.sub(r"\s", "", strip_tags(re.sub(r"<(script|style)[^>]*>.*?</\1>", "", body, flags=re.S))))

    def _faq(self, body: str):
        m = re.search(r"<h2[^>]*>[^<]*(?:よくある質問|よくあるご質問|FAQ)[^<]*</h2>(.*?)(?=<h2|<div class=\"cta\"|<footer|<!-- seo:related -->)", body, re.S)
        if not m:
            return []
        out = []
        # 形式B: <div class="faq-item"><p class="q">…</p><p class="a">…</p></div>
        for q, a in re.findall(r'<p class="q">(.*?)</p>\s*<p class="a">(.*?)</p>', m.group(1), re.S):
            q, a = strip_tags(q), strip_tags(a)
            q = re.sub(r"^Q[.．:：]?\s*", "", q); a = re.sub(r"^A[.．:：]?\s*", "", a)
            if q and a:
                out.append((q, a))
        if out:
            return out
        # 形式C: <p><strong>質問</strong></p><p>回答</p>  形式D: <p><strong>Q. 質問</strong><br>回答</p>
        for mm in re.finditer(r"<p[^>]*>\s*<strong>(.*?)</strong>\s*(?:<br\s*/?>\s*(.*?)</p>|</p>\s*<p[^>]*>(?!\s*<strong>)(.*?)</p>)", m.group(1), re.S):
            q = re.sub(r"^Q[.．:：]?\s*", "", strip_tags(mm.group(1)))
            a = strip_tags(mm.group(2) or mm.group(3) or "")
            a = re.sub(r"^A[.．:：]?\s*", "", a)
            if q and a and len(q) < 120:
                out.append((q, a))
        if out:
            return out
        for q, a in re.findall(r"<h3[^>]*>(.*?)</h3>\s*((?:<p[^>]*>.*?</p>\s*)+)", m.group(1), re.S):
            q = re.sub(r"^Q[.．:：]?\s*", "", strip_tags(q))
            a = " ".join(strip_tags(p) for p in re.findall(r"<p[^>]*>(.*?)</p>", a, re.S))
            a = re.sub(r"^A[.．:：]?\s*", "", a)
            if q and a:
                out.append((q, a))
        return out

    # ---- 画像
    def og_image(self):
        og = IMG / f"{self.thumb_base}-og.jpg"
        if og.exists():
            return f"{SITE}/images/{self.thumb_base}-og.jpg", img_size(og)
        return f"{SITE}/images/{self.thumb_base}.jpg", img_size(IMG / f"{self.thumb_base}.jpg")

    def card_image(self):
        c = IMG / f"{self.thumb_base}-card.webp"
        if c.exists():
            return f"{self.thumb_base}-card.webp", img_size(c)
        return f"{self.thumb_base}.jpg", img_size(IMG / f"{self.thumb_base}.jpg")


def load_dates() -> dict:
    idx = (BLOG / "index.html").read_text(encoding="utf-8")
    return {m.group(1): m.group(2) for m in re.finditer(r'<div class="blog-card"[^>]*>\s*<a href="([a-z0-9-]+)(?:\.html)?">.*?class="blog-date">([0-9.]+)<', idx, re.S)}

def load_thumbs() -> dict:
    """ブログ一覧のカード画像からスラッグ→画像ベース名を得る（jpg / -card.webp どちらでも）"""
    idx = (BLOG / "index.html").read_text(encoding="utf-8")
    out = {}
    for m in re.finditer(r'<div class="blog-card"[^>]*>\s*<a href="([a-z0-9-]+)(?:\.html)?">\s*<div class="blog-thumb"><img src="\.\./images/([^"]+?)(?:-card)?\.(?:jpg|webp)"', idx, re.S):
        out[m.group(1)] = m.group(2)
    return out


# ---------------------------------------------------------------- 関連記事
def related(a: Article, arts: list[Article], n=3):
    def score(b: Article):
        s = 0
        if b.category == a.category:
            s += 3
        s += len(set(a.keywords) & set(b.keywords))
        ta = set(re.findall(r"[一-龠ぁ-んァ-ヶA-Za-z0-9]{2,}", a.title))
        tb = set(re.findall(r"[一-龠ぁ-んァ-ヶA-Za-z0-9]{2,}", b.title))
        s += len(ta & tb) * 0.5
        return s
    cands = [b for b in arts if b.slug != a.slug]
    cands.sort(key=lambda b: (-score(b), b.iso), reverse=False)
    cands.sort(key=lambda b: -score(b))
    return cands[:n]


# ---------------------------------------------------------------- head の正規化
HEAD_STRIP = [
    r"<!--\s*Google Analytics\s*-->",
    r"<!--\s*Microsoft Clarity\s*-->",
    r'<script[^>]*src="https://www\.googletagmanager\.com/gtag/js[^"]*"[^>]*>\s*</script>',
    r"<script>\s*window\.dataLayer[^<]*?gtag\('config'[^<]*?</script>",
    r"<script[^>]*>\s*\(function\(c,l,a,r,i,t,y\).*?</script>",
    r'<link rel="canonical"[^>]*>',
    r'<meta property="og:[^>]*>',
    r'<meta name="twitter:[^>]*>',
    r'<link rel="alternate" type="application/rss\+xml"[^>]*>',
    r'<script type="application/ld\+json">.*?</script>',
    r"<!-- seo:head -->.*?<!-- /seo:head -->",
    r'<style id="seo-style">.*?</style>',
]

def build_head(a: Article, rel: list[Article]) -> str:
    og_url, og_wh = a.og_image()
    cat_slug, cat_name, _ = CAT_BY_SLUG[a.category]
    graph = [org_node(), person_node(), website_node()]
    post = {
        "@type": "BlogPosting",
        "@id": a.url + "#article",
        "mainEntityOfPage": {"@type": "WebPage", "@id": a.url},
        "url": a.url,
        "headline": a.title[:110],
        "alternativeHeadline": a.short,
        "description": a.description,
        "image": {"@type": "ImageObject", "url": og_url, **({"width": og_wh[0], "height": og_wh[1]} if og_wh else {})},
        "datePublished": a.iso_dt,
        "dateModified": a.modified_dt,
        "author": {"@id": PERSON_ID},
        "publisher": {"@id": ORG_ID},
        "isPartOf": {"@id": WEBSITE_ID},
        "inLanguage": "ja",
        "articleSection": cat_name,
        "keywords": a.keywords,
        "wordCount": a.wordcount,
        "isAccessibleForFree": True,
        "audience": {"@type": "BusinessAudience", "audienceType": "中小企業・個人事業主"},
    }
    if "Claude Code" in a.title:
        post["about"] = [{
            "@type": "SoftwareApplication", "name": "Claude Code", "applicationCategory": "DeveloperApplication",
            "operatingSystem": "macOS, Windows, Linux",
            "creator": {"@type": "Organization", "name": "Anthropic", "url": "https://www.anthropic.com/"},
        }]
    graph.append(post)
    graph.append({
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "ホーム", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "ブログ", "item": SITE + "/blog/"},
            {"@type": "ListItem", "position": 3, "name": cat_name, "item": f"{SITE}/blog/category-{cat_slug}.html"},
            {"@type": "ListItem", "position": 4, "name": a.short, "item": a.url},
        ],
    })
    if a.faq:
        graph.append({
            "@type": "FAQPage",
            "@id": a.url + "#faq",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}} for q, ans in a.faq],
        })
    ld = jsonld({"@context": "https://schema.org", "@graph": graph})
    return f"""<!-- seo:head -->
  <link rel="canonical" href="{a.url}">
  <link rel="alternate" type="application/rss+xml" title="{BRAND} ブログ" href="{SITE}/feed.xml">
  <meta name="author" content="石川 卓">
  <meta property="og:type" content="article">
  <meta property="og:title" content="{esc(a.short)}">
  <meta property="og:description" content="{esc(a.description)}">
  <meta property="og:url" content="{a.url}">
  <meta property="og:image" content="{og_url}">{f'''
  <meta property="og:image:width" content="{og_wh[0]}">
  <meta property="og:image:height" content="{og_wh[1]}">''' if og_wh else ''}
  <meta property="og:site_name" content="{BRAND}">
  <meta property="og:locale" content="ja_JP">
  <meta property="article:published_time" content="{a.iso_dt}">
  <meta property="article:author" content="{SITE}/about.html">
  <meta property="article:section" content="{esc(cat_name)}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(a.short)}">
  <meta name="twitter:description" content="{esc(a.description)}">
  <meta name="twitter:image" content="{og_url}">
  {ld}
  {SEO_STYLE}
<!-- /seo:head -->"""


def normalize_head(a: Article, rel: list[Article]) -> str:
    s = a.src
    head, rest = s.split("</head>", 1)
    for pat in HEAD_STRIP:
        head = re.sub(pat, "", head, flags=re.S | re.I)
    head = re.sub(r"\n(?:[ \t]*\n){2,}", "\n\n", head)  # 空白だけの行も詰める（実行のたびに空行が増えていた）
    head = re.sub(r"<title>.*?</title>", f"<title>{esc(a.short)}</title>", head, count=1, flags=re.S)
    head = re.sub(r'(<meta charset="UTF-8">)', r"\1" + TRACKING.replace("\\", "\\\\"), head, count=1, flags=re.I)
    head = head.rstrip() + "\n" + build_head(a, rel) + "\n"
    return head + "</head>" + rest


# ---------------------------------------------------------------- body の加工
def fmt_jp(iso: str) -> str:
    y, m, d = iso.split("-")
    return f"{int(y)}年{int(m)}月{int(d)}日"

def modified_html(a: Article) -> str:
    m = a.modified_dt[:10]
    if m and m > a.iso:
        return f'<time datetime="{m}">更新日：{fmt_jp(m)}</time>'
    return ""

def meta_block(a: Article) -> str:
    cat_slug, cat_name, _ = CAT_BY_SLUG[a.category]
    return f"""<!-- seo:meta -->
<nav class="seo-breadcrumb" aria-label="パンくずリスト"><a href="../index.html">ホーム</a> › <a href="index.html">ブログ</a> › <a href="category-{cat_slug}.html">{esc(cat_name)}</a></nav>
<p class="seo-postmeta"><time datetime="{a.iso}">公開日：{fmt_jp(a.iso)}</time>{modified_html(a)}<span>著者：<a href="../about.html" rel="author">石川 卓</a>（{COMPANY}）</span></p>
<!-- /seo:meta -->"""

def keypoints_block(a: Article) -> str:
    kp_file = KEYPOINTS_DIR / f"{a.slug}.json"
    if kp_file.exists():
        try:
            kp = json.loads(kp_file.read_text())
        except json.JSONDecodeError:
            kp = {}
        if kp.get("target") and kp.get("outcome") and kp.get("requirement"):
            return f"""<!-- seo:points -->
<div class="seo-keypoints"><p class="seo-keypoints-title">この記事の要点</p><ul><li><strong>対象：</strong>{esc(kp["target"])}</li><li><strong>できるようになること：</strong>{esc(kp["outcome"])}</li><li><strong>必要なもの：</strong>{esc(kp["requirement"])}</li></ul></div>
<!-- /seo:points -->"""
    if not a.points:
        return ""
    lis = "".join(f"<li>{esc(p)}</li>" for p in a.points)
    return f"""<!-- seo:points -->
<div class="seo-keypoints"><p class="seo-keypoints-title">この記事でわかること</p><ul>{lis}</ul></div>
<!-- /seo:points -->"""

def related_block(a: Article, rel: list[Article]) -> str:
    cat_slug, cat_name, _ = CAT_BY_SLUG[a.category]
    cards = []
    for b in rel:
        img, wh = b.card_image()
        wh_attr = f' width="{wh[0]}" height="{wh[1]}"' if wh else ""
        cards.append(
            f'<a class="seo-related-card" href="{b.slug}.html"><img src="../images/{img}" alt=""{wh_attr} loading="lazy">'
            f'<span class="seo-related-cat">{esc(b.cat_name)}</span><span class="seo-related-title">{esc(b.short)}</span></a>'
        )
    return f"""<!-- seo:related -->
<section class="seo-related" aria-labelledby="seo-related-h"><h2 id="seo-related-h">関連記事</h2><div class="seo-related-grid">{''.join(cards)}</div>
<p class="seo-related-more"><a href="category-{cat_slug}.html">「{esc(cat_name)}」の記事一覧を見る</a></p></section>
<!-- /seo:related -->"""

IMG_RE = re.compile(r'<img\b([^>]*?)\s*/?>', re.S)

def swap_images(html: str, prefix: str, first_eager=True) -> str:
    """images/*.jpg|png を WebP へ差し替え、width/height/loading を付与。prefix は "../images/" or "images/"。"""
    count = [0]
    def repl(m):
        attrs = m.group(1)
        sm = re.search(r'src="' + re.escape(prefix) + r'([^"]+?)\.(jpe?g|png|webp)"', attrs)
        if not sm:
            return m.group(0)
        base = sm.group(1)
        if base.endswith("-og"):
            return m.group(0)
        webp = IMG / f"{base}.webp"
        if not webp.exists():
            return m.group(0)
        wh = img_size(webp)
        attrs = attrs.replace(sm.group(0), f'src="{prefix}{base}.webp"')
        attrs = re.sub(r'\s(width|height)="[^"]*"', "", attrs)
        if wh:
            attrs += f' width="{wh[0]}" height="{wh[1]}"'
        count[0] += 1
        is_first = count[0] == 1 and first_eager
        if not re.search(r"\bloading=", attrs):
            attrs += ' loading="eager" fetchpriority="high"' if is_first else ' loading="lazy"'
        elif is_first and 'loading="lazy"' in attrs:
            attrs = attrs.replace('loading="lazy"', 'loading="eager" fetchpriority="high"')
        return f"<img{attrs}>"
    return IMG_RE.sub(repl, html)

def link_toc(body: str) -> str:
    """目次の項目がリンクになっていない記事で、見出し H2 に id を振って目次から飛べるようにする（Clarity でデッドクリックになっていた）。"""
    m = re.search(r'<h2[^>]*>目次</h2>\s*<(ol|ul)>(.*?)</\1>', body, re.S)
    if not m or "<a " in m.group(2):
        return body
    norm = lambda s: re.sub(r"^\s*\d+\s*[.．、]\s*", "", strip_tags(s)).strip()
    heads = list(re.finditer(r"<h2(\s[^>]*)?>(.*?)</h2>", body[m.end():], re.S))
    used, ids, pos = set(re.findall(r'\sid="([^"]+)"', body)), {}, 0
    items = re.findall(r"<li>(.*?)</li>", m.group(2), re.S)
    for n, item in enumerate(items, 1):
        for k in range(pos, len(heads)):
            h, t = norm(heads[k].group(2)), norm(item)
            if h == t or (min(len(h), len(t)) >= 6 and (h.startswith(t) or t.startswith(h))):
                idm = re.search(r'\sid="([^"]+)"', heads[k].group(1) or "")
                hid = idm.group(1) if idm else next(f"toc-{i}" for i in range(n, n + 999) if f"toc-{i}" not in used)
                used.add(hid); ids[n] = (k, hid); pos = k + 1
                break
    # 見出しのない「導入サポートのご案内」は末尾の相談枠へ
    cta = re.search(r'<div class="cta"( id="([^"]+)")?>', body[m.end():])
    for n, item in enumerate(items, 1):
        if n not in ids and cta and "導入サポート" in item:
            ids[n] = (None, cta.group(2) or "cta")
    if not ids:
        return body
    rest, out, last = body[m.end():], [], 0
    if cta and not cta.group(1) and any(v == (None, "cta") for v in ids.values()):
        rest = rest.replace('<div class="cta">', '<div class="cta" id="cta">', 1)
        heads = list(re.finditer(r"<h2(\s[^>]*)?>(.*?)</h2>", rest, re.S))
    for k, hid in sorted(v for v in ids.values() if v[0] is not None):
        h = heads[k]
        out.append(rest[last:h.start()])
        out.append(h.group(0) if 'id="' in (h.group(1) or "") else f'<h2{h.group(1) or ""} id="{hid}">{h.group(2)}</h2>')
        last = h.end()
    out.append(rest[last:])
    n_iter = iter(range(1, len(items) + 1))
    def li(mm):
        n = next(n_iter)
        if n in ids:
            return f'<li><a href="#{ids[n][1]}">{mm.group(1)}</a></li>'
        # 本文に節がもうない「まとめ」は目次から外す（押しても飛べない項目を残さない）
        return "" if strip_tags(mm.group(1)).startswith("まとめ") else mm.group(0)
    toc = re.sub(r"<li>(.*?)</li>", li, m.group(0), flags=re.S)
    return body[:m.start()] + toc + "".join(out)

# ---------------------------------------------------------------- 導入サポートへの導線（2026-11-23）
# Clarity（10/26〜11/22）で記事流入 618 セッションに対し /claude-code-support への到達が 2 週で 0。
# 記事から同ページへのリンクが 1 本もなく、相談ボタンは末尾（本文の 93〜96% 地点）の /#contact だけだった。
SUPPORT_HREF = "../claude-code-support.html"
TRAINING_HREF = "../training.html"
CONTACT_HREF = "../#contact"
LINE_HREF = "https://lin.ee/Pul5f6V"
SUPPORT_PRICE = "1時間 ¥10,000（税込）"
CTA_OPEN_RE = re.compile(r'<(div|section) class="(?:cta|article-cta)(?:\s[^"]*)?"[^>]*>')
SKIP_H2_RE = re.compile(r"目次|よくある|FAQ|まとめ|導入サポート|関連記事|相談|お問い合わせ|おわりに")


def cta_span(body: str):
    """記事末尾の相談枠（div.cta / section.cta / div.article-cta）の開始・終了位置。入れ子の div を数える。"""
    m = CTA_OPEN_RE.search(body)
    if not m:
        return None
    tag, depth = m.group(1), 0
    for t in re.finditer(rf"<(/?){tag}\b[^>]*>", body[m.start():]):
        depth += -1 if t.group(1) else 1
        if depth == 0:
            return m.start(), m.start() + t.end()
    return None


def cta_kind(body: str) -> str:
    """相談枠の遷移先: coconala / training / contact"""
    sp = cta_span(body)
    seg = body[sp[0]:sp[1]] if sp else ""
    # 自動で足す補助リンク（研修ページ行きを含む）は判定に入れない
    seg = re.sub(r"<!-- seo:ctasub -->.*?<!-- /seo:ctasub -->", "", seg, flags=re.S)
    if "coconala.com" in seg:
        return "coconala"
    if "training" in seg:  # 助成金記事は AI 研修ページへ送る
        return "training"
    return "contact"


def cta_topic(a: Article):
    """案内文に入れる話題。ツール連携記事はツール名、「〜を整える」記事はその対象。なければ None。"""
    if re.search(r"integration|notification", a.slug):
        m = re.search(r"×\s*(.+?)\s*(?:連携|×|で|を|の|と|API|MCP)", a.title)
        if m:
            return "tool", m.group(1).strip()
    m = re.search(r"Claude Code\s*で\s*(.+?)を整える", a.title)
    if m and len(m.group(1)) <= 24:
        return "records", m.group(1).strip()
    return None, None


def normalize_cta_price(body: str) -> str:
    """自社フォーム行きの相談枠に残っていた旧料金（ココナラ出品の ¥3,000）を、サイトの表記
    「1時間 ¥10,000（税込）」にそろえる。ココナラへ送る相談枠はココナラの料金なので触らない。"""
    sp = cta_span(body)
    if not sp or cta_kind(body) != "contact":
        return body
    seg = body[sp[0]:sp[1]]
    seg = re.sub(r"税込\s?3,000円|¥\s?3,000〜?", SUPPORT_PRICE, seg)
    return body[:sp[0]] + seg + body[sp[1]:]


def cta_sub_block() -> str:
    return (f'<!-- seo:ctasub --><p class="seo-cta-sub"><a href="{SUPPORT_HREF}" data-cta="end">'
            "導入サポートの内容と料金を見る</a></p>"
            # 研修ページへの導線（2026-12-21）。記事から /training へのリンクが助成金記事にしかなく、流入が 0 だった
            f'<p class="seo-cta-sub seo-cta-training">社員にまとめて教えたい場合は <a href="{TRAINING_HREF}" data-cta="end">'
            "AI研修プログラム（全12コマ・助成金の対象になる場合あり）</a></p><!-- /seo:ctasub -->")


def add_cta_sub(body: str) -> str:
    """末尾の相談枠の中に、サービスページへの2つ目の導線を足す（料金を知らないまま問い合わせへ送らない）。"""
    sp = cta_span(body)
    if not sp or cta_kind(body) == "training":
        return body
    seg = body[sp[0]:sp[1]]
    close = seg.rfind("</")
    seg = seg[:close].rstrip() + "\n" + cta_sub_block() + "\n" + seg[close:]
    return body[:sp[0]] + seg + body[sp[1]:]


# 流入の多い連携記事（2026-12-28、GA4 と Search Console の上位）。記事から入った人の問い合わせ完了が 28 日で 0 件だったため、
# 冒頭の答えの直後（目次の前）にも相談と LINE の入口を置く。効果を見て対象を増減する。
TOPCTA_SLUGS = {f"claude-code-{t}-integration" for t in (
    "lineworks", "cybozu-office", "microsoft-teams", "yayoi", "amazon-seller",
    "jobcan", "base", "smarthr", "instagram", "airregi")}


def add_topcta(body: str, a: Article) -> str:
    """目次（なければ最初の H2）の直前に置く短い案内枠。1時間で約束する範囲は midcta_block と同じ。"""
    if a.slug not in TOPCTA_SLUGS or cta_kind(body) != "contact":
        return body
    start = re.search(r"</h1>", body)
    pos = start.end() if start else 0
    m = (re.compile(r'<(?:div|nav) class="toc').search(body, pos)
         or re.compile(r"<h2\b[^>]*>\s*目次").search(body, pos) or re.compile(r"<h2\b").search(body, pos))
    if not m:
        return body
    topic = cta_topic(a)[1] or "業務ツール"
    block = ("<!-- seo:topcta -->\n"
             '<aside class="seo-midcta seo-topcta" aria-label="無料相談と無料ガイドのご案内">'
             f'<p class="seo-midcta-lead">{esc(topic)}で試す前の準備を、1時間で一緒に済ませませんか</p>'
             f'<p>Claude Code のインストール・認証・安全な設定を、画面共有でマンツーマンで進めます（1時間 ¥10,000・税込）。'
             "自分で進めたい方には、画面つきのセットアップガイド（PDF・全11ページ）を LINE で無料でお渡ししています。</p>"
             f'<div class="seo-midcta-actions"><a class="seo-midcta-btn" href="{CONTACT_HREF}" data-cta="top">無料で相談する</a>'
             f'<a class="seo-midcta-line" href="{LINE_HREF}" target="_blank" rel="noopener" data-cta="top">LINEで無料ガイドを受け取る</a></div></aside>\n'
             "<!-- /seo:topcta -->\n")
    return body[:m.start()] + block + body[m.start():]


def midcta_block(a: Article, kind: str) -> str:
    """記事中盤の案内枠。1時間でできる範囲はサービスページの FAQ に合わせる
    （インストール・認証・最初の指示・安全な設定まで。業務への組み込みは継続プラン）。"""
    t, topic = cta_topic(a)
    price = "" if kind == "coconala" else "（1時間 ¥10,000・税込）"
    if t == "tool":
        lead = f"{topic}との連携は、まず Claude Code のセットアップから"
        text = (f"{topic}とつなぐ前に必要なインストール・認証・安全な設定を、画面共有でマンツーマンで一緒に進めます{price}。"
                "業務への組み込みは継続プランで伴走します。")
    elif t == "records":
        lead = f"{topic}の整理を、Claude Code で始めるなら"
        text = (f"最初につまずきやすいインストール・認証・安全な設定を、画面共有でマンツーマンで一緒に進めます{price}。"
                "非エンジニアの方が前提です。")
    else:
        lead = "Claude Code を自社の業務で使い始めるなら"
        text = (f"インストール・認証・最初の指示の出し方・安全な設定を、画面共有でマンツーマンで一緒に進めます{price}。"
                "非エンジニアの方が前提です。")
    return ("<!-- seo:midcta -->\n"
            f'<aside class="seo-midcta" aria-label="Claude Code 導入サポートのご案内">'
            f'<p class="seo-midcta-lead">{esc(lead)}</p><p>{esc(text)}</p>'
            # 無料相談と LINE（2026-12-21）。記事流入 488 に対し /#contact への移動が 3。相談ボタンは末尾（91% 地点）にしかなく、
            # 平均スクロール 55% の読者に届いていなかった。記事ページには LINE の入口もなかった。
            '<p>ご相談は無料です。フォームでも LINE でも受け付けています。</p>'
            f'<div class="seo-midcta-actions"><a class="seo-midcta-btn" href="{CONTACT_HREF}" data-cta="mid">無料で相談する</a>'
            f'<a class="seo-midcta-line" href="{LINE_HREF}" target="_blank" rel="noopener" data-cta="mid">LINEで相談する</a></div>'
            f'<p class="seo-midcta-more"><a href="{SUPPORT_HREF}" data-cta="mid">導入サポートの内容と料金を見る</a></p></aside>\n'
            "<!-- /seo:midcta -->\n")


def add_midcta(body: str, a: Article) -> str:
    """本文の 40% 地点を過ぎた最初の見出し（目次・FAQ・まとめ等を除く 2 本目以降の H2）の直前に案内枠を置く。
    読者の半数が末尾まで読まない（Clarity の平均スクロール 50% 前後）ため、末尾の相談枠だけでは届かない。"""
    kind = cta_kind(body)
    if kind == "training":
        return body
    h1 = re.search(r"</h1>", body)
    sp = cta_span(body)
    start = h1.end() if h1 else 0
    end = sp[0] if sp else len(body)
    def textlen(s):
        return len(re.sub(r"\s", "", strip_tags(re.sub(r"<(script|style)[^>]*>.*?</\1>", "", s, flags=re.S))))
    total = textlen(body[start:end])
    if total == 0:
        return body
    cands = [m for m in re.finditer(r"<h2\b[^>]*>(.*?)</h2>", body[start:end], re.S)
             if not SKIP_H2_RE.search(strip_tags(m.group(1)))]
    target = None
    for i, m in enumerate(cands):
        if i >= 1 and textlen(body[start:start + m.start()]) >= total * (0.6 if a.slug in TOPCTA_SLUGS else 0.4):
            target = start + m.start()
            break
    if target is None:  # 見出しが少ない記事は FAQ の直前、それもなければ相談枠の直前
        faq = re.search(r"<h2\b[^>]*>[^<]*(?:よくある|FAQ)", body[start:end])
        target = start + faq.start() if faq else end
    return body[:target] + midcta_block(a, kind) + body[target:]


def build_support_toollist(arts: list[Article]):
    """claude-code-support.html に「連携の解説記事があるツール」一覧を生成する（記事が増えると自動で増える）。"""
    page = ROOT / "claude-code-support.html"
    if not page.exists():
        return 0
    s = page.read_text(encoding="utf-8")
    s = re.sub(r"\s*<!-- seo:toollist -->.*?<!-- /seo:toollist -->", "", s, flags=re.S)
    tools = sorted({(cta_topic(a)[1], a.slug) for a in arts if cta_topic(a)[0] == "tool"}, key=lambda x: x[0].lower())
    if not tools:
        return 0
    chips = "".join(f'<li><a href="blog/{slug}.html">{esc(name)}</a></li>' for name, slug in tools)
    block = (
        "\n      <!-- seo:toollist -->\n"
        '      <h2 id="tools">連携の解説記事があるツール</h2>\n'
        f"      <p>導入サポートで Claude Code が動く状態になったあと、次のような業務ツールとつないで使えます。ツール名から、できることと進め方の解説記事を読めます（{len(tools)}ツール）。</p>\n"
        '      <ul class="seo-toollist" style="list-style:none;padding:0;margin:0 0 8px;display:flex;flex-wrap:wrap;gap:8px">'
        + chips.replace("<li>", '<li style="margin:0">').replace('<a href', '<a style="display:inline-block;padding:6px 14px;border:1px solid #c4a24e;border-radius:999px;background:#fff;color:#1a1a1a;text-decoration:none;font-size:14px" href')
        + "</ul>\n"
        '      <p style="font-size:14px"><a href="blog/category-tool-integration.html">「ツール連携」カテゴリの記事一覧</a></p>\n'
        "      <!-- /seo:toollist -->"
    )
    anchor = re.search(r"\n\s*<h2>まず読んでおくと理解が早い記事</h2>", s)
    if not anchor:
        return 0
    s = s[:anchor.start()] + block + s[anchor.start():]
    page.write_text(s, encoding="utf-8")
    return len(tools)


def float_cta_block(body: str) -> str:
    """スマホだけ画面下に常時出す相談ボタン。遷移先と文言は記事末尾の相談枠に合わせる（ココナラ記事はココナラへ）。
    表示・非表示は css/blog-accessibility.css。末尾の相談枠が見えている間は重ならないよう隠す。"""
    if cta_kind(body) == "coconala":
        href, label = "https://coconala.com/users/2208051", "ココナラで相談する"
    else:
        href, label = "../#contact", "導入サポートを相談する"
    return (
        "<!-- seo:floatcta -->\n"
        f'<div class="float-cta" data-float-cta><a href="{href}">{label}</a></div>\n'
        "<script>(()=>{const f=document.querySelector('[data-float-cta]'),c=document.querySelector('.cta,.article-cta');"
        "if(!f||!c||!('IntersectionObserver' in window))return;"
        "new IntersectionObserver(e=>f.classList.toggle('is-hidden',e[0].isIntersecting)).observe(c)})();</script>\n"
        "<!-- /seo:floatcta -->\n"
    )

def process_article(a: Article, arts: list[Article]) -> str:
    rel = related(a, arts)
    s = normalize_head(a, rel)
    head, body = s.split("</head>", 1)
    for pat in (r"<!-- seo:meta -->.*?<!-- /seo:meta -->\n?", r"<!-- seo:points -->.*?<!-- /seo:points -->\n?", r"<!-- seo:related -->.*?<!-- /seo:related -->\n?", r"<!-- seo:floatcta -->.*?<!-- /seo:floatcta -->\n?",
                r"<!-- seo:topcta -->.*?<!-- /seo:topcta -->\n?", r"<!-- seo:midcta -->.*?<!-- /seo:midcta -->\n?", r"\n?<!-- seo:ctasub -->.*?<!-- /seo:ctasub -->"):
        body = re.sub(pat, "", body, flags=re.S)
    # メタ（h1 直後）
    body = re.sub(r"(</h1>)", r"\1\n" + meta_block(a).replace("\\", "\\\\"), body, count=1)
    # 要点（ヒーロー画像の後、なければメタの後）
    kp = keypoints_block(a)
    if kp:
        hero = re.search(r'<div class="blog-hero-image".*?</div>\s*', body, re.S)
        ab = re.search(r'<article class="article-body">\s*', body)
        if hero:
            body = body[:hero.end()] + kp + "\n" + body[hero.end():]
        elif ab:
            body = body[:ab.end()] + kp + "\n" + body[ab.end():]
        else:
            body = body.replace("<!-- /seo:meta -->", "<!-- /seo:meta -->\n" + kp, 1)
    # 関連記事（CTA の前、なければ footer の前）
    rb = related_block(a, rel) + "\n"
    if '<div class="cta">' in body:
        body = body.replace('<div class="cta">', rb + '<div class="cta">', 1)
    elif re.search(r'<section class="cta', body):
        body = re.sub(r'(<section class="cta)', rb.replace("\\", "\\\\") + r"\1", body, count=1)
    else:
        body = re.sub(r"(<footer)", rb.replace("\\", "\\\\") + r"\1", body, count=1)
    # main ランドマーク
    if "<main" not in body and 'role="main"' not in body:
        if '<div class="wrap">' in body:
            body = body.replace('<div class="wrap">', '<div class="wrap" role="main">', 1)
        elif '<article class="article-body">' in body:
            body = body.replace('<article class="article-body">', '<article class="article-body" role="main">', 1)
    body = link_toc(body)
    # 導入サポートへの導線（料金表記の統一 → 末尾枠の2つ目のリンク → 中盤の案内枠）
    body = normalize_cta_price(body)
    body = add_cta_sub(body)
    body = add_midcta(body, a)
    body = add_topcta(body, a)  # 冒頭に枠がある記事は、中盤の枠を 60% 地点へ下げて間隔を空ける
    body = body.replace("</body>", float_cta_block(body) + "</body>", 1)
    # 画像
    body = swap_images(body, "../images/", first_eager=True)
    return head + "</head>" + body


# ---------------------------------------------------------------- ブログ一覧 / カテゴリページ
CARD_RE = re.compile(r'<div class="blog-card"[^>]*>\s*<a href="([^"]+)">.*?</a>\s*</div>', re.S)
CATNAV_STYLE = """
    /* seo:catnav */
    .cat-nav{display:flex;flex-wrap:wrap;gap:10px;justify-content:center;margin:24px 0 8px}
    .cat-nav a{font-size:0.85em;padding:7px 16px;border:1px solid rgba(196,162,78,0.5);border-radius:999px;color:#e0e0e0;text-decoration:none;background:rgba(196,162,78,0.06)}
    .cat-nav a:hover,.cat-nav a.is-current{background:var(--gold);color:#1a1a1a;border-color:var(--gold)}
    .cat-count{font-size:0.8em;color:#9a9a9a;text-align:center;margin-top:12px}
"""

def cat_nav(current: str | None, counts: dict) -> str:
    links = [f'<a href="index.html"{" class=\"is-current\"" if current is None else ""}>すべて（{sum(counts.values())}）</a>']
    for slug, name, _ in CATEGORIES:
        cur = ' class="is-current"' if slug == current else ""
        links.append(f'<a href="category-{slug}.html"{cur}>{esc(name)}（{counts.get(slug, 0)}）</a>')
    return '<nav class="cat-nav" aria-label="カテゴリ">' + "".join(links) + "</nav>"

def rebuild_card(card: str, a: Article) -> str:
    img, wh = a.card_image()
    def repl(m):
        attrs = m.group(1)
        attrs = re.sub(r'src="[^"]*"', f'src="../images/{img}"', attrs)
        attrs = re.sub(r'\s(width|height|loading)="[^"]*"', "", attrs)
        if wh:
            attrs += f' width="{wh[0]}" height="{wh[1]}"'
        return f'<img{attrs} loading="lazy">'
    card = IMG_RE.sub(repl, card, count=1)
    card = re.sub(r'<div class="blog-card"[^>]*>', f'<div class="blog-card" data-category="{a.category}">', card, count=1)
    return card

def build_blog_index(arts: list[Article], by_slug: dict):
    p = BLOG / "index.html"
    s = p.read_text(encoding="utf-8")
    # 既存のカテゴリナビ・件数表示を除去
    s = re.sub(r'<nav class="cat-nav".*?</nav>\s*', "", s, flags=re.S)
    s = re.sub(r'<p class="cat-count">.*?</p>\s*', "", s, flags=re.S)
    s = re.sub(r"\n\s*/\* seo:catnav \*/.*?(?=\n\s*</style>)", "", s, flags=re.S)
    s = s.replace("</style>", CATNAV_STYLE + "  </style>", 1)
    counts = {}
    for a in arts:
        counts[a.category] = counts.get(a.category, 0) + 1
    cards = {}
    def collect(m):
        slug = re.sub(r"\.html$", "", m.group(1))
        a = by_slug.get(slug)
        if a:
            cards[slug] = rebuild_card(m.group(0), a)
            return cards[slug]
        return m.group(0)
    s = CARD_RE.sub(collect, s)
    s = s.replace('<div class="blog-grid">', cat_nav(None, counts) + '\n    <div class="blog-grid">', 1)
    # head の補強
    s = re.sub(r'<script type="application/ld\+json">.*?</script>\s*', "", s, flags=re.S)
    s = re.sub(r'<link rel="alternate" type="application/rss\+xml"[^>]*>\s*', "", s)
    s = re.sub(r'<meta property="og:image"[^>]*>\s*', "", s)
    ld = jsonld({"@context": "https://schema.org", "@graph": [org_node(), website_node(), {
        "@type": "CollectionPage", "@id": f"{SITE}/blog/", "url": f"{SITE}/blog/", "name": f"ブログ | {BRAND}",
        "isPartOf": {"@id": WEBSITE_ID}, "inLanguage": "ja",
        "description": "中小企業向けの Claude Code・AI活用ガイド。ツール連携、経理・財務、営業・顧客対応、業務記録・現場改善、AI導入の基礎を毎日更新。",
    }, {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "ホーム", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "ブログ", "item": SITE + "/blog/"}]}]})
    extra = (f'<link rel="alternate" type="application/rss+xml" title="{BRAND} ブログ" href="{SITE}/feed.xml">\n'
             f'  <meta property="og:image" content="{SITE}/images/ogp.jpg">\n  {ld}\n')
    s = s.replace('<meta property="og:url" content="https://www.piste-ai.com/blog/">', '<meta property="og:url" content="https://www.piste-ai.com/blog/">\n  ' + extra, 1)
    p.write_text(s, encoding="utf-8")
    # カテゴリページ
    for slug, name, desc in CATEGORIES:
        cs = s
        cs = re.sub(r"<title>.*?</title>", f"<title>{esc(name)}の記事一覧 | {BRAND}</title>", cs, count=1, flags=re.S)
        cs = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{esc(desc)}。{BRAND} のブログ「{esc(name)}」カテゴリの記事一覧です。">', cs, count=1)
        cs = cs.replace('<link rel="canonical" href="https://www.piste-ai.com/blog/">', f'<link rel="canonical" href="{SITE}/blog/category-{slug}.html">')
        cs = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{esc(name)}の記事一覧 | {BRAND}">', cs)
        cs = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{esc(desc)}">', cs)
        cs = cs.replace('<meta property="og:url" content="https://www.piste-ai.com/blog/">', f'<meta property="og:url" content="{SITE}/blog/category-{slug}.html">')
        cs = re.sub(r'<script type="application/ld\+json">.*?</script>', jsonld({"@context": "https://schema.org", "@graph": [org_node(), website_node(), {
            "@type": "CollectionPage", "@id": f"{SITE}/blog/category-{slug}.html", "url": f"{SITE}/blog/category-{slug}.html",
            "name": f"{name}の記事一覧", "description": desc, "isPartOf": {"@id": WEBSITE_ID}, "inLanguage": "ja"},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "ホーム", "item": SITE + "/"},
                {"@type": "ListItem", "position": 2, "name": "ブログ", "item": SITE + "/blog/"},
                {"@type": "ListItem", "position": 3, "name": name, "item": f"{SITE}/blog/category-{slug}.html"}]}]}).replace("\\", "\\\\"), cs, count=1, flags=re.S)
        cs = re.sub(r"(<div class=\"page-hero\">\s*<div class=\"container\">\s*<p class=\"section-title\">)Blog(</p>\s*<h1>)[^<]*(</h1>\s*<p>)[^<]*(</p>)",
                    lambda m: m.group(1) + "Category" + m.group(2) + esc(name) + m.group(3) + esc(desc) + m.group(4), cs, count=1, flags=re.S)
        cs = re.sub(r'<nav class="cat-nav".*?</nav>', cat_nav(slug, counts).replace("\\", "\\\\"), cs, count=1, flags=re.S)
        def keep(m):
            a = by_slug.get(re.sub(r"\.html$", "", m.group(1)))
            return m.group(0) if (a and a.category == slug) else ""
        cs = CARD_RE.sub(keep, cs)
        cs = re.sub(r"\n(\s*\n){2,}", "\n", cs)
        (BLOG / f"category-{slug}.html").write_text(cs, encoding="utf-8")
    return counts


# ---------------------------------------------------------------- トップページ等の画像差し替え
def swap_top_images():
    for name in ("index.html", "training.html", "about.html", "claude-code-support.html", "aichi.html", "hekinan.html", "tokyo.html", "osaka.html", "yokohama.html", "nagoya.html"):
        p = ROOT / name
        if not p.exists():
            continue
        s = p.read_text(encoding="utf-8")
        # ブログカードは軽量版
        def card(m):
            attrs = m.group(1)
            sm = re.search(r'src="images/(blog-[^"]+?)(?:-card)?\.(?:jpg|webp)"', attrs)
            if not sm:
                return m.group(0)
            base = sm.group(1)
            c = IMG / f"{base}-card.webp"
            if not c.exists():
                return m.group(0)
            wh = img_size(c)
            attrs = attrs.replace(sm.group(0), f'src="images/{base}-card.webp"')
            attrs = re.sub(r'\s(width|height)="[^"]*"', "", attrs)
            if wh:
                attrs += f' width="{wh[0]}" height="{wh[1]}"'
            return f"<img{attrs}>"
        s = IMG_RE.sub(card, s)
        s = swap_images(s, "images/", first_eager=False)
        p.write_text(s, encoding="utf-8")


# ---------------------------------------------------------------- sitemap / feed / llms.txt
def file_lastmod(p: Path) -> str:
    # ビルドで書き直すだけで mtime は今日になる。未変更なら最後にコミットした日を使う
    try:
        run = lambda *a: subprocess.run(["git", *a, "--", p.name], cwd=p.parent, capture_output=True, text=True, check=True).stdout.strip()
        if not run("status", "--porcelain"):
            committed = run("log", "-1", "--format=%cs")
            if committed: return committed
    except (OSError, subprocess.CalledProcessError):
        pass
    return datetime.fromtimestamp(p.stat().st_mtime, JST).strftime("%Y-%m-%d")

def build_sitemap(arts: list[Article]):
    today = datetime.now(JST).strftime("%Y-%m-%d")
    latest = max(a.iso for a in arts) if arts else today
    urls = [(SITE + "/", latest, "daily", "1.0")]
    for name, pr in (("training.html", "0.8"), ("about.html", "0.7"), ("claude-code-support.html", "0.8"), ("aichi.html", "0.6"), ("hekinan.html", "0.6"), ("tokyo.html", "0.6"), ("osaka.html", "0.6"), ("yokohama.html", "0.6"), ("nagoya.html", "0.6")):
        if (ROOT / name).exists():
            urls.append((f"{SITE}/{name}", file_lastmod(ROOT / name), "monthly", pr))
    urls.append((f"{SITE}/blog/", latest, "daily", "0.9"))
    for slug, name, _ in CATEGORIES:
        cat_latest = max([a.iso for a in arts if a.category == slug] or [latest])
        urls.append((f"{SITE}/blog/category-{slug}.html", cat_latest, "weekly", "0.7"))
    for a in sorted(arts, key=lambda x: x.iso, reverse=True):
        # 公開日ではなく実質的な更新日（tools/modified.json → dateModified）を伝える
        urls.append((a.url, max(a.iso, a.modified_dt[:10]), "monthly", "0.7"))
    for name in ("privacy.html", "terms.html", "tokushoho.html"):
        if (ROOT / name).exists():
            urls.append((f"{SITE}/{name}", file_lastmod(ROOT / name), "yearly", "0.3"))
    body = "".join(f"  <url>\n    <loc>{u}</loc>\n    <lastmod>{d}</lastmod>\n    <changefreq>{c}</changefreq>\n    <priority>{p}</priority>\n  </url>\n" for u, d, c, p in urls)
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + body + "</urlset>\n", encoding="utf-8")
    return len(urls)

def build_feed(arts: list[Article], n=30):
    items = []
    for a in sorted(arts, key=lambda x: x.iso, reverse=True)[:n]:
        dt = datetime.strptime(a.iso, "%Y-%m-%d").replace(hour=9, tzinfo=JST)
        og, _ = a.og_image()
        items.append(
            f"  <item>\n    <title>{esc(a.title)}</title>\n    <link>{a.url}</link>\n    <guid isPermaLink=\"true\">{a.url}</guid>\n"
            f"    <pubDate>{dt.strftime('%a, %d %b %Y %H:%M:%S %z')}</pubDate>\n    <category>{esc(a.cat_name)}</category>\n"
            f"    <description>{esc(a.description)}</description>\n    <enclosure url=\"{og}\" type=\"image/jpeg\" length=\"0\"/>\n  </item>\n")
    now = datetime.now(JST).strftime("%a, %d %b %Y %H:%M:%S %z")
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">\n<channel>\n'
           f"  <title>{BRAND} ブログ</title>\n  <link>{SITE}/blog/</link>\n  <atom:link href=\"{SITE}/feed.xml\" rel=\"self\" type=\"application/rss+xml\"/>\n"
           f"  <description>中小企業のための Claude Code・AI活用ガイド。ツール連携、経理・財務、営業・顧客対応、業務記録・現場改善、AI導入の基礎を毎日更新。</description>\n"
           f"  <language>ja</language>\n  <lastBuildDate>{now}</lastBuildDate>\n" + "".join(items) + "</channel>\n</rss>\n")
    (ROOT / "feed.xml").write_text(xml, encoding="utf-8")

def build_llms(arts: list[Article]):
    lines = [
        f"# {BRAND}（{COMPANY}）",
        "",
        f"> 中小企業のためのAI導入コンサルティング。Anthropic 公式パートナーネットワーク認定企業。代表・石川 卓が Claude Code を中心に、相談・実装・定着までマンツーマンで伴走します。所在地は愛知県碧南市、全国オンライン対応。",
        "",
        "## 会社・サービス",
        "",
        f"- [トップページ]({SITE}/): サービス概要、料金プラン、ご利用の流れ、最新AIニュース、お問い合わせ",
        f"- [Claude Code 導入サポート]({SITE}/claude-code-support.html): Claude Code のセットアップから業務への組み込みまでのマンツーマン支援（¥10,000税込/1時間）",
        f"- [AI研修プログラム]({SITE}/training.html): 従業員向け Claude Code 実践研修（全12コマ）。厚生労働省「人材開発支援助成金」の対象",
        f"- [愛知県・西三河の中小企業向けAI導入支援]({SITE}/aichi.html): 地域の事業者向けの案内",
        f"- [碧南市の会社・お店向けAI導入支援]({SITE}/hekinan.html): 碧南市の事業者向けの案内（訪問・オンライン）",
        f"- [東京の中小企業向けAI導入支援]({SITE}/tokyo.html): 東京の事業者向けの案内（オンライン）と、使える公的支援",
        f"- [大阪の中小企業向けAI導入支援]({SITE}/osaka.html): 大阪の事業者向けの案内（オンライン）と、使える公的支援",
        f"- [横浜の中小企業向けAI導入支援]({SITE}/yokohama.html): 横浜の事業者向けの案内（オンライン）と、使える公的支援",
        f"- [名古屋の中小企業向けAI導入支援]({SITE}/nagoya.html): 名古屋の事業者向けの案内（訪問・オンライン）と、使える公的支援",
        f"- [代表プロフィール]({SITE}/about.html): 石川 卓（岐阜大学大学院修了、大手鉄鋼メーカーで約8年勤務、400社以上のAI導入支援（2026年9月時点））",
        f"- [ブログ一覧]({SITE}/blog/): 毎日更新。{len(arts)}記事",
        f"- [RSS]({SITE}/feed.xml) / [サイトマップ]({SITE}/sitemap.xml)",
        "",
        "## 料金（税込）",
        "",
        "- Claude Code 導入サポート: ¥10,000 / 1時間",
        "- 動画レッスン「Claude Code 基礎＆セットアップ」: ¥5,000",
        "- ライトプラン: ¥20,000 / 月（週1時間×2回のマンツーマン指導）",
        "- スタンダードプラン: ¥40,000 / 月（週1時間×4回のマンツーマン相談・ハンズオン支援・業務テンプレート作成）",
        "",
        "## ブログ記事（カテゴリ別）",
        "",
    ]
    for slug, name, desc in CATEGORIES:
        lines.append(f"### {name}")
        lines.append("")
        lines.append(f"{desc}。一覧: {SITE}/blog/category-{slug}.html")
        lines.append("")
        for a in sorted([x for x in arts if x.category == slug], key=lambda x: x.iso, reverse=True):
            lines.append(f"- [{a.title}]({a.url}) ({a.iso}): {a.description}")
        lines.append("")
    lines += [
        "## 利用上の注意",
        "",
        "- 記事の内容は公開日時点の情報です。引用する際は記事URLと公開日を併記してください。",
        f"- 会社情報・法的表記: [特定商取引法に基づく表記]({SITE}/tokushoho.html) / [プライバシーポリシー]({SITE}/privacy.html) / [利用規約]({SITE}/terms.html)",
        "",
    ]
    (ROOT / "llms.txt").write_text("\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------- main
def main():
    dates = load_dates()
    thumbs = load_thumbs()
    paths = sorted(p for p in BLOG.glob("*.html") if p.name != "index.html" and not p.name.startswith("category-"))
    # まとめ記事へ統合した記事が /sync-blog などで戻ってきたら止める（転送と本体が両立しないため）
    merged_file = Path(__file__).resolve().parent / "merged.json"
    merged = json.loads(merged_file.read_text()) if merged_file.exists() else {}
    revived = [p.name for p in paths if p.stem in merged]
    if revived:
        raise SystemExit(f"統合済みの記事が site/blog にあります。削除してください（tools/merged.json 参照）: {revived}")
    arts = [Article(p, dates, thumbs) for p in paths]
    by_slug = {a.slug: a for a in arts}
    for a in arts:
        out = process_article(a, arts)
        a.path.write_text(out, encoding="utf-8")
    counts = build_blog_index(arts, by_slug)
    n_tools = build_support_toollist(arts)
    swap_top_images()
    n = build_sitemap(arts)
    build_feed(arts)
    build_llms(arts)
    from theme_build import apply_theme
    apply_theme()
    faq = sum(1 for a in arts if a.faq)
    print(f"articles: {len(arts)} / with FAQ schema: {faq} / sitemap urls: {n}")
    mid = sum(1 for a in arts if "<!-- seo:midcta -->" in a.path.read_text(encoding="utf-8"))
    print(f"support links: midcta {mid} / support page tools {n_tools}")
    print("categories:", {CAT_BY_SLUG[k][1]: v for k, v in counts.items()})
    long_titles = [(a.slug, disp_w(a.short)) for a in arts if disp_w(a.short) > MAX_W + 1]
    if long_titles:
        print("titles wider than %s:" % (MAX_W + 1), long_titles)

if __name__ == "__main__":
    main()
