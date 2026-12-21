#!/usr/bin/env python3
"""Clarity の直近 3 日分（numOfDays=3）の集計を 1 回だけ取る補助スクリプト。

日次採取が止まった日の穴埋め用。全体と URL 別の 2 リクエストだけ使う
（日次の 5 リクエストと合わせて 7 回。上限は 10 回/日）。
出力: audit/clarity/raw/YYYYMMDD_3days_{total,url}.json
"""
import json
import sys
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import clarity_export as c


def main():
    token = c.load_token()
    ymd = datetime.now().strftime("%Y%m%d")
    c.RAW.mkdir(parents=True, exist_ok=True)
    for key, dim in (("total", None), ("url", "URL")):
        url = c.API + "?numOfDays=3" + (f"&dimension1={dim}" if dim else "")
        req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as res:
                payload = json.loads(res.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            sys.exit(f"3DAYS_ERROR: {dim or '全体'} HTTP {e.code}")
        out = c.RAW / f"{ymd}_3days_{key}.json"
        out.write_text(json.dumps(payload, ensure_ascii=False, indent=2))
        print(f"OK: {out}")


if __name__ == "__main__":
    main()
