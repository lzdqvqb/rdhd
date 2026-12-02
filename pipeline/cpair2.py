# -*- coding: utf-8 -*-
"""表情类分区里实为漫画的条目：找同名电子书/网络小说版本。
输出 cpair2.json：{b: [目标id, fmt, ...] | null}，null 表示只有漫画版。
"""
import json
import os
import re
import time
import threading

from curl_cffi import requests

D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, "cpair2.json")
HTML = r"G:\Deepseek harness工程文件\04-文档与资料\Ridibooks-2026-单文件版\리디-2026-全分类图录.html"

h = open(HTML, encoding="utf-8").read()
i = h.find("SECTIONS = [")
j = h.find("];", i)
secs = json.loads(h[i + len("SECTIONS = "):j + 1])

TEXT = {"fan_e", "fan_s", "rom_e", "rom_s", "rofan_e", "rofan_s", "bl_e", "bl_s", "light", "gen"}
todo, seen, home = [], set(), {}
for s in secs:
    if s.get("key") not in TEXT:
        continue
    for it in s.get("items") or []:
        b = it.get("b")
        if not b or b in seen or it.get("cd") != "m":
            continue
        seen.add(b)
        todo.append((b, it.get("t") or ""))
        home[b] = s["key"]

print("todo", len(todo), flush=True)
lock = threading.Lock()
tl = threading.local()
res = {}


def sess():
    s = getattr(tl, "s", None)
    if s is None:
        s = requests.Session(impersonate="chrome")
        tl.s = s
    return s


def api(b):
    r = sess().get("https://book-api.ridibooks.com/books/%s" % b, timeout=25)
    if r.status_code != 200:
        return None
    return r.json()


def describe(j):
    f = (j.get("file") or {}).get("format")
    s = j.get("series") or {}
    pr = s.get("price_info") or {}
    n = (s.get("property") or {}).get("total_book_count") or 1
    buy = pr.get("buy") or {}
    rent = pr.get("rent") or {}
    fb = buy.get("free_book_count") or 0
    fr = rent.get("free_book_count") or 0
    per = lambda tot, free: (int(round(tot / (n - free))) if tot and n - free > 0 else None)
    return {"fmt": f, "n": n,
            "buy_cur": per(buy.get("price"), fb), "buy_reg": per(buy.get("regular_price"), fb),
            "buy_dp": buy.get("discount_percentage"),
            "rent_cur": per(rent.get("rent_price"), fr), "rent_reg": per(rent.get("regular_price"), fr),
            "rent_dp": rent.get("discount_percentage"),
            "rent_days": rent.get("rent_days"), "free_rent": fr}


def one(args):
    b, t = args
    out = None
    try:
        r = sess().get("https://search-api.ridibooks.com/search",
                       params={"keyword": t, "limit": 30}, timeout=25)
        cands = []

        def walk(o):
            if isinstance(o, dict):
                if o.get("b_id"):
                    cands.append((str(o["b_id"]), o.get("title") or ""))
                for v in o.values():
                    walk(v)
            elif isinstance(o, list):
                for v in o:
                    walk(v)
        walk(r.json())
        key = re.sub(r"\s+", "", t).lower()
        for cid, ct in cands:
            if cid == b:
                continue
            if re.sub(r"\s+", "", ct).lower() != key:
                continue
            d = api(cid)
            if not d:
                continue
            dd = describe(d)
            if dd["fmt"] in ("epub", "pdf"):
                out = [cid] + [dd[k] for k in ("fmt", "n", "buy_cur", "buy_reg", "buy_dp",
                                               "rent_cur", "rent_reg", "rent_dp", "rent_days", "free_rent")]
                break
    except Exception as e:
        print("err", b, type(e).__name__, flush=True)
    with lock:
        res[b] = out


for x in todo:
    one(x)

json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
print("---")
for b, t in todo:
    v = res.get(b)
    print(home[b], b, t, "->", (v[0] + " " + str(v[1])) if v else "NO_TEXT_EDITION")
