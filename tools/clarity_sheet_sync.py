#!/usr/bin/env python3
"""GAS 版が書き込むスプレッドシートの daily シートを audit/clarity/daily_metrics.csv に写す。

Clarity の API は呼ばない（回数上限を消費しない）。
終了コード: 0 = 今日の行がシートにある / 3 = 今日の行がない（GAS が未実行か失敗）/ 1 = シートを読めない
"""
import csv
import json
import sys
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "audit" / "clarity" / "daily_metrics.csv"
IDS = ROOT / "tools" / "gas" / "ids.json"
TOKEN_PATH = Path.home() / ".claude" / "credentials" / "google_script_boss_token.json"


def access_token():
    t = json.loads(TOKEN_PATH.read_text())
    body = urllib.parse.urlencode({
        "client_id": t["client_id"], "client_secret": t["client_secret"],
        "refresh_token": t["refresh_token"], "grant_type": "refresh_token",
    }).encode()
    with urllib.request.urlopen(urllib.request.Request(t["token_uri"], data=body), timeout=60) as r:
        return json.load(r)["access_token"]


def main():
    sid = json.loads(IDS.read_text())["spreadsheetId"]
    try:
        url = f"https://sheets.googleapis.com/v4/spreadsheets/{sid}/values/daily!A1:N2000?valueRenderOption=UNFORMATTED_VALUE"
        req = urllib.request.Request(url, headers={"Authorization": "Bearer " + access_token()})
        with urllib.request.urlopen(req, timeout=60) as r:
            values = json.load(r).get("values", [])
    except Exception as e:  # noqa: BLE001
        print(f"SHEET_ERROR: {type(e).__name__}")
        sys.exit(1)
    if not values:
        print("SHEET_ERROR: daily シートが空です")
        sys.exit(1)
    fields = values[0]

    def cell(v):
        # 整数は 34.0 ではなく 34 と書く（ローカル採取の CSV と同じ表記）
        if isinstance(v, float) and v.is_integer():
            return str(int(v))
        return str(v)

    def day(v):
        # シートが日付型だと 46378 のような連番で返るので YYYY-MM-DD に戻す
        t = cell(v)
        return (date(1899, 12, 30) + timedelta(days=int(t))).isoformat() if t.isdigit() else t

    values = [fields] + [[day(r[0])] + [cell(v) for v in r[1:]] for r in values[1:] if r]
    sheet_rows = {r[0]: dict(zip(fields, r + [""] * (len(fields) - len(r)))) for r in values[1:] if r}

    rows = {}
    if CSV_PATH.exists():
        with CSV_PATH.open(newline="") as f:
            rows = {r["date"]: r for r in csv.DictReader(f) if not r["date"].isdigit()}  # 過去に連番で入った重複行は捨てる
    added = [d for d in sheet_rows if d not in rows]
    rows.update(sheet_rows)  # シートを正とする
    with CSV_PATH.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for d in sorted(rows):
            w.writerow(rows[d])
    today = datetime.now().strftime("%Y-%m-%d")
    print(f"SYNC: シート {len(sheet_rows)} 行 / CSV {len(rows)} 行 / 新規 {len(added)} 行 / 今日の行 {'あり' if today in sheet_rows else 'なし'}")
    sys.exit(0 if today in sheet_rows else 3)


if __name__ == "__main__":
    main()
