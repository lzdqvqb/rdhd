# -*- coding: utf-8 -*-
"""抓取每本书的现价/原价/折扣与官方分类（book-api）→ price.json（断点续跑）

输出结构：{ "<b_id>": {"p": 现价, "rp": 原价, "dp": 折扣率, "cat": ["한국소설", ...], "pp": 纸书价} }
"""
import io, json, os, random, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from curl_cffi import requests as creq

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = r"G:\Deepseek harness工程文件\04-文档与资料\Ridibooks-2026-Mega-Markdown-All\data.json"
OUT = os.path.join(HERE, "price.json")
TPL = threading.local()
LOCK = threading.Lock()

data = json.load(io.open(MAIN, encoding="utf-8"))
bids = sorted({it["b_id"] for it in data if it.get("b_id")})
print("unique b_id:", len(bids), flush=True)

done = {}
if os.path.exists(OUT):
    try:
        done = json.load(io.open(OUT, encoding="utf-8"))
    except Exception:
        done = {}
todo = [b for b in bids if b not in done]
print("todo:", len(todo), flush=True)


def sess():
    s = getattr(TPL, "s", None)
    if s is None:
        s = creq.Session(impersonate="chrome")
        TPL.s = s
    return s


def one(bid):
    for attempt in range(3):
        try:
            r = sess().get("https://book-api.ridibooks.com/books/" + bid, timeout=25)
            if r.status_code == 404:
                return bid, {"p": None, "rp": None, "dp": None, "cat": [], "pp": None}
            if r.status_code == 429:
                time.sleep(8 + random.random() * 5)
                continue
            j = r.json()
            pi = j.get("price_info") or {}
            buy = pi.get("buy") or {}
            paper = (pi.get("paper") or {}).get("price")
            cats = [c.get("name") for c in (j.get("categories") or []) if c.get("name")]
            return bid, {"p": buy.get("price"), "rp": buy.get("regular_price"),
                         "dp": buy.get("discount_percentage"), "cat": cats, "pp": paper}
        except Exception:
            time.sleep(1.2 + random.random())
    return bid, {"p": None, "rp": None, "dp": None, "cat": [], "pp": None, "err": 1}


t0 = time.time()
cnt = 0
with ThreadPoolExecutor(max_workers=16) as ex:
    for bid, rec in ex.map(one, todo):
        with LOCK:
            done[bid] = rec
            cnt += 1
            if cnt % 200 == 0:
                json.dump(done, io.open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
                el = time.time() - t0
                print(f"{cnt}/{len(todo)} {el:.0f}s eta {(len(todo)-cnt)*el/max(cnt,1)/60:.1f}min", flush=True)

json.dump(done, io.open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
disc = sum(1 for v in done.values() if (v.get("dp") or 0) > 0)
print("DONE", len(done), "with discount:", disc, flush=True)
