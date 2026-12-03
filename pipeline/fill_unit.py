# -*- coding: utf-8 -*-
"""抓网络小说分区条目的 series.property.unit，判断哪些其实是电子书版（권）。"""
import io
import json
import os
import random
import threading
import time
import urllib.error
import urllib.request

HTML = r"G:\Deepseek harness工程文件\04-文档与资料\Ridibooks-2026-单文件版\리디-2026-全分类图录.html"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "unit.json")
S = {"fan_s", "rom_s", "rofan_s", "bl_s"}
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")

h = io.open(HTML, encoding="utf-8").read()
i = h.find("SECTIONS = [")
j = h.find("];", i)
arr = json.loads(h[i + len("SECTIONS = "):j + 1])
ids = []
for s in arr:
    if s["key"] in S:
        for it in s.get("items") or []:
            if it.get("b"):
                ids.append(str(it["b"]))
ids = list(dict.fromkeys(ids))
print("targets", len(ids))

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
            pi = (sp.get("price_info") or {})
            buy = pi.get("buy") or {}
            rent = pi.get("rent") or {}
            t = d.get("title") or {}
            res[b] = [
                pr.get("unit"),
                buy.get("total_book_count"),
                buy.get("free_book_count"),
                buy.get("regular_price"),
                buy.get("price"),
                rent.get("rent_price"),
                rent.get("regular_price"),
                rent.get("rent_days"),
                (t.get("main") or "")[:90],
            ]
        except urllib.error.HTTPError as e:
            if e.code in (403, 429):
                with lock:
                    stop[0] = True
                print("STOP", e.code)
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
    if n - last >= 200:
        last = n
        json.dump(res, io.open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
        print("saved", n, "%ds" % int(time.time() - t0))
json.dump(res, io.open(OUT, "w", encoding="utf-8"), ensure_ascii=False)

cnt = {}
for v in res.values():
    k = (v[0] if v else "ERR")
    cnt[k] = cnt.get(k, 0) + 1
print("done", len(res), cnt)
