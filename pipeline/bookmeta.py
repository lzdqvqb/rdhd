# -*- coding: utf-8 -*-
"""图书区元数据：官方一级分类 + 价格（纸质 / 电子书原价 / 销售价 / 折扣）。"""
import io
import json
import os
import random
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
HTML = os.path.join(HERE, "리디-2026-全分类图录.html")
DATA = os.path.join(HERE, "data.json")
OUT = os.path.join(HERE, "bookmeta.json")
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Referer": "https://ridibooks.com/"}
THREADS = 8
lock = threading.Lock()
res = {}
bad = []


def load():
    if os.path.exists(OUT):
        try:
            return json.load(io.open(OUT, encoding="utf-8"))
        except Exception:
            return {}
    return {}


def ids():
    if os.path.exists(DATA):
        rows = json.load(io.open(DATA, encoding="utf-8"))
        out = set()
        for r in rows:
            if str(r.get("eid")) == "100813":
                b = str(r.get("b_id") or "")
                if b.isdigit():
                    out.add(b)
        if out:
            return sorted(out)
    h = io.open(HTML, encoding="utf-8").read()
    i = h.find("SECTIONS = [")
    j = h.find("];", i)
    arr = json.loads(h[i + len("SECTIONS = "):j + 1])
    out = []
    for s in arr:
        if s["key"] in ("bk_kr", "bk_ot"):
            for it in (s.get("items") or []):
                b = str(it.get("b") or "")
                if b.isdigit():
                    out.append(b)
    return sorted(set(out))


def one(bid):
    if bid in res and res[bid].get("sale") is not None:
        return
    for _ in range(4):
        try:
            req = urllib.request.Request("https://book-api.ridibooks.com/books/%s" % bid, headers=H)
            d = json.load(urllib.request.urlopen(req, timeout=25))
            cats = d.get("categories") or []
            pi = d.get("price_info") or {}
            paper = (pi.get("paper") or {}).get("price")
            buy = pi.get("buy") or {}
            rec = {
                "cat": cats[0].get("name") if cats else None,
                "anc": cats[0].get("ancestor_ids") if cats else None,
                "paper": paper,
                "reg": buy.get("regular_price"),
                "sale": buy.get("price"),
                "off": buy.get("discount_percentage"),
            }
            with lock:
                res[bid] = rec
            time.sleep(random.uniform(0.03, 0.08))
            return
        except urllib.error.HTTPError as ex:
            if ex.code in (403, 429):
                time.sleep(6)
                continue
            with lock:
                bad.append((bid, ex.code))
            return
        except Exception:
            time.sleep(1.2)
    with lock:
        bad.append((bid, "fail"))


def main():
    global res
    res = load()
    print("already", len(res), flush=True)
    todo = [b for b in ids() if not (res.get(b) or {}).get("sale")]
    print("todo", len(todo), flush=True)
    n = 0
    with ThreadPoolExecutor(max_workers=THREADS) as ex:
        for _ in ex.map(one, todo):
            n += 1
            if n % 300 == 0:
                with lock:
                    json.dump(res, io.open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
                print("  %d/%d bad=%d" % (n, len(todo), len(bad)), flush=True)
    json.dump(res, io.open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
    print("done", len(res), "bad", len(bad), flush=True)


if __name__ == "__main__":
    main()
