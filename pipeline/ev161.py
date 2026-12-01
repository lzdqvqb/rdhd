# -*- coding: utf-8 -*-
"""抓活动 101161 全部书籍（search-api event_id 过滤）

- 输出到脚本同目录的 ev101161.json（可用 RIDI_EV_OUT 覆盖）
- 活动结束/接口异常时**不覆盖**已有文件，直接以 0 退出，保证每日任务不因活动下线而失败
"""
import json
import os
import sys
import time
from collections import Counter

from curl_cffi import requests as cr

EVENT_ID = int(os.environ.get("RIDI_EVENT_ID") or 101161)
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("RIDI_EV_OUT") or os.path.join(HERE, "ev101161.json")
API = "https://search-api.ridibooks.com/search"

s = cr.Session(impersonate="chrome")


def page(p, size=100):
    for attempt in range(4):
        try:
            r = s.get(
                API,
                params={"event_id": EVENT_ID, "keyword": "", "size": size, "start": (p - 1) * size},
                timeout=30,
            )
            if r.status_code == 200:
                return r.json()
            if r.status_code == 429:
                time.sleep(6 + attempt * 5)
                continue
            print("status", r.status_code, "page", p)
            return None
        except Exception as e:
            print("retry", p, str(e)[:60])
        time.sleep(1.5 + attempt)
    return None


def main():
    first = page(1)
    if not first or not first.get("total"):
        print("活动 %s 无书目（可能已结束），保留旧文件" % EVENT_ID)
        return 0
    total = first["total"]
    print("total", total)

    rows = {}
    p = 1
    while True:
        d = first if p == 1 else page(p)
        if not d:
            break
        books = d.get("books") or []
        if not books:
            break
        for b in books:
            ev = (b.get("events_info") or [{}])[0]
            rent = 0
            pdisc = 0
            for sp in (b.get("series_prices_info") or []):
                if sp.get("type") == "rent":
                    rent = max(rent, sp.get("series_discount_rate") or 0)
                elif sp.get("type") == "normal":
                    pdisc = max(pdisc, sp.get("series_discount_rate") or 0)
            rows[str(b["b_id"])] = {
                "b": str(b["b_id"]),
                "t": b.get("title"),
                "a": b.get("author"),
                "sub": ev.get("event_subgroup_name") or "其他",
                "subid": ev.get("event_subgroup_id"),
                "r": b.get("buyer_rating_score"),
                "rc": b.get("buyer_rating_count"),
                "p": b.get("price"),
                "rt": next((x.get("price") for x in (b.get("prices_info") or []) if x.get("type") == "rent"), None),
                "rd": rent,
                "pd": pdisc,
                "cat": b.get("category_name"),
            }
        print("page", p, "got", len(books), "acc", len(rows))
        if len(rows) >= total:
            break
        p += 1
        if p > 40:
            break

    if not rows:
        print("抓取结果为空，保留旧文件")
        return 0

    # 抓到大半才覆盖，避免半截数据把页面做坏
    if total >= 100 and len(rows) < total * 0.8:
        print("FAIL: 只拿到 %d/%d，放弃覆盖" % (len(rows), total))
        return 1

    tmp = OUT + ".tmp"
    json.dump(list(rows.values()), open(tmp, "w", encoding="utf-8"), ensure_ascii=False)
    os.replace(tmp, OUT)
    print("saved", len(rows), "→", OUT)

    c = Counter(v["sub"] for v in rows.values())
    for k, v in c.most_common():
        print("  %4d  %s" % (v, k))
    return 0


if __name__ == "__main__":
    sys.exit(main())
