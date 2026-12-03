# -*- coding: utf-8 -*-
"""为「网络小说分区里其实是电子书」的条目找同名的 화(网络小说) 版本。"""
import io
import json
import os
import random
import re
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
UNIT = os.path.join(HERE, "unit.json")
OUT = os.path.join(HERE, "wnovel.json")
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")

unit = json.load(io.open(UNIT, encoding="utf-8"))
targets = {b: v for b, v in unit.items() if v and v[0] != "화"}
print("targets", len(targets))

res = json.load(io.open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
lock = threading.Lock()
stop = [False]


def get(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA, "Accept": "application/json", "Referer": "https://ridibooks.com/"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode("utf-8"))


def clean(t):
    t = re.sub(r"^\s*\[[^\]]{1,8}\]\s*", "", t or "")
    t = re.sub(r"\s+\d+\s*(권|화)\s*$", "", t)
    return t.strip()


def series_of(b):
    d = get("https://book-api.ridibooks.com/books/%s" % b)
    sp = d.get("series") or {}
    pr = sp.get("property") or {}
    pi = (sp.get("price_info") or {})
    buy = pi.get("buy") or {}
    rent = pi.get("rent") or {}
    return [pr.get("unit"), buy.get("total_book_count"), buy.get("free_book_count"),
            buy.get("regular_price"), buy.get("price"),
            rent.get("rent_price"), rent.get("regular_price"), rent.get("rent_days"),
            (d.get("title") or {}).get("main")]


def work(chunk):
    for b in chunk:
        if stop[0]:
            return
        if b in res:
            continue
        title = clean((targets[b][8] or ""))
        found = None
        if title:
            try:
                d = get("https://search-api.ridibooks.com/search?keyword=%s&limit=30"
                        % urllib.parse.quote(title))
                cands = [x for x in (d.get("books") or [])
                         if clean(x.get("title")) == title and str(x.get("b_id")) != b]
                cands.sort(key=lambda x: -(x.get("book_count") or 0))
                for c in cands[:3]:
                    time.sleep(random.uniform(0.08, 0.2))
                    s = series_of(str(c.get("b_id")))
                    if s[0] == "화":
                        found = [str(c.get("b_id"))] + s
                        break
            except urllib.error.HTTPError as e:
                if e.code in (403, 429):
                    with lock:
                        stop[0] = True
                    print("STOP", e.code)
                    return
            except Exception:
                pass
        res[b] = found
        time.sleep(random.uniform(0.08, 0.2))


chunks = [list(targets)[k::6] for k in range(6)]
th = [threading.Thread(target=work, args=(c,)) for c in chunks]
t0 = time.time()
for x in th:
    x.start()
last = 0
while any(x.is_alive() for x in th):
    time.sleep(3)
    n = len(res)
    if n - last >= 100:
        last = n
        json.dump(res, io.open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
        print("saved", n, "%ds" % int(time.time() - t0))
json.dump(res, io.open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
hit = sum(1 for v in res.values() if v)
print("done", len(res), "hit", hit, "miss", len(res) - hit)
