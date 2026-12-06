# -*- coding: utf-8 -*-
"""抓第二批 359 本的 book-api 元数据（unit/卷数/价格/免费卷），产出 line2meta.json。"""
import glob
import io
import json
import os
import random
import threading
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "line2meta.json")
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")

ids = []
for f in sorted(glob.glob(os.path.join(HERE, "line2", "tab_*.json"))):
    for it in json.load(io.open(f, encoding="utf-8"))["items"]:
        ids.append(str(it["b"]))
ids = list(dict.fromkeys(ids))
print("targets", len(ids), flush=True)

res = json.load(io.open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
lock = threading.Lock()
stop = [False]


def fetch(b):
    req = urllib.request.Request(
        "https://book-api.ridibooks.com/books/%s" % b,
        headers={"User-Agent": UA, "Accept": "application/json",
                 "Referer": "https://ridibooks.com/"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode("utf-8"))


def work(chunk):
    for b in chunk:
        if stop[0]:
            return
        if b in res:
            continue
        try:
            d = fetch(b)
            sp = d.get("series") or {}
            pr = sp.get("property") or {}
            pi = sp.get("price_info") or {}
            buy = pi.get("buy") or {}
            rent = pi.get("rent") or {}
            bk = d.get("book") or {}
            cats = bk.get("categories") or []
            res[b] = {
                "u": pr.get("unit"),
                "n": buy.get("total_book_count") or pr.get("total_book_count"),
                "free": buy.get("free_book_count"),
                "freeRent": rent.get("free_book_count"),
                "reg": buy.get("regular_price"),
                "sale": buy.get("price"),
                "rreg": rent.get("regular_price"),
                "rp": rent.get("rent_price"),
                "rd": rent.get("rent_days"),
                "cat": (cats[0].get("name") if cats else None),
                "sid": (sp.get("id") or sp.get("series_id")),
                "adult": bk.get("is_adult_only"),
            }
        except urllib.error.HTTPError as e:
            if e.code in (403, 429):
                with lock:
                    stop[0] = True
                print("STOP", e.code, flush=True)
                return
            res[b] = None
        except Exception:
            res[b] = None
        time.sleep(random.uniform(0.08, 0.2))


chunks = [ids[k::6] for k in range(6)]
th = [threading.Thread(target=work, args=(c,)) for c in chunks]
t0 = time.time()
for x in th:
    x.start()
last = 0
while any(x.is_alive() for x in th):
    time.sleep(2)
    n = len(res)
    if n - last >= 100:
        last = n
        json.dump(res, io.open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
        print("saved", n, "%ds" % int(time.time() - t0), flush=True)
json.dump(res, io.open(OUT, "w", encoding="utf-8"), ensure_ascii=False)

cnt = {}
for v in res.values():
    k = (v["u"] if v else "ERR")
    cnt[k] = cnt.get(k, 0) + 1
print("done", len(res), cnt)
