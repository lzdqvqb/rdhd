# -*- coding: utf-8 -*-
"""用 novel-calendar 搜索补齐第二批缺的史低（限速 + 熔断，可反复跑）。

用法：python nc_search_line2.py [最多查询数，默认 12]
注意：本机 IP 目前在 novel-calendar 上返回 403，等解封或换网络后再跑。
"""
import io
import json
import os
import random
import re
import sys
import time
from urllib.parse import quote

from curl_cffi import requests as creq

HERE = os.path.dirname(os.path.abspath(__file__))
L2 = os.path.join(HERE, "line2.json")
BASE = "https://www.novel-calendar.com"
LIMIT = int(sys.argv[1]) if len(sys.argv) > 1 else 12

S = creq.Session(impersonate="chrome")
H = {"Referer": BASE + "/markdown", "Accept-Language": "ko-KR,ko;q=0.9"}


def norm(t):
    t = re.sub(r"\s*\(총\s*\d+\s*권\)", "", t)
    t = re.sub(r"\s*\d+\s*권\s*$", "", t)
    t = re.sub(r"[\s·:,.!?'\"()\[\]{}~\-–—]", "", t.lower())
    return t


def rows_in(html):
    out = []
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", html, re.S):
        tds = re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)
        if len(tds) < 5:
            continue
        title = re.sub(r"<[^>]+>", " ", tds[1]).strip()
        if not title or len(title) > 200:
            continue
        author = re.sub(r"<[^>]+>", " ", tds[2]).strip()
        dp_raw = re.sub(r"<[^>]+>", " ", tds[3]).strip().replace("%", "").strip()
        pm = re.sub(r"<[^>]+>", " ", tds[4])
        badges = re.findall(r"rounded-\[4px\][^>]*>([^<]{1,6})<", tds[4])
        pnum = re.search(r"([\d,]+)\s*원", pm)
        out.append({"t": title, "a": author,
                    "dp": int(dp_raw) if dp_raw.isdigit() else None,
                    "price": int(pnum.group(1).replace(",", "")) if pnum else None,
                    "badges": badges})
    return out


l2 = json.load(io.open(L2, encoding="utf-8"))
todo = []
for sec in l2:
    for it in sec["items"]:
        if not it.get("pl"):
            todo.append(it)
print("missing", len(todo), "will query", min(LIMIT, len(todo)))

done = 0
blocked = 0
for it in todo[:LIMIT]:
    q = re.sub(r"\s*\d+\s*권\s*$", "", it["t"]).strip()
    time.sleep(random.uniform(4.0, 9.0))
    try:
        r = S.get(BASE + "/markdown/search?q=" + quote(q), headers=H, timeout=45)
    except Exception as e:
        print("ERR", str(e)[:60])
        continue
    if r.status_code in (403, 429):
        blocked += 1
        print(f"BLOCKED {r.status_code} on {q[:24]}")
        if blocked >= 2:
            print("连续被拒，停止。")
            break
        continue
    rows = rows_in(r.text)
    want = norm(it["t"])
    hit = next((x for x in rows if norm(x["t"]) == want and x.get("price")), None)
    if not hit:
        print(f"  miss {q[:28]} ({len(rows)} rows)")
        continue
    it["pl"] = hit["price"]
    it["plk"] = "소장"
    it["plu"] = "整套" if "세트" in (hit.get("badges") or []) else "每卷"
    it["ple"] = None
    it["pld"] = hit.get("dp")
    it["hp"] = hit["price"]
    it["hk"] = "소장"
    it["hu"] = it["plu"]
    it["hd"] = hit.get("dp")
    it["hc"] = 1
    done += 1
    print(f"  HIT {q[:28]} dp={hit.get('dp')} price={hit['price']}")

if done:
    io.open(L2, "w", encoding="utf-8").write(json.dumps(l2, ensure_ascii=False, separators=(",", ":")))
print("filled", done)
