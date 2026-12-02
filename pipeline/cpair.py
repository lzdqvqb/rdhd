# -*- coding: utf-8 -*-
"""为图画类分区里「实为电子书」的条目找同名漫画/网漫版本，输出 cpair.json。
值：{b: [new_id, fmt, n, buy_reg, buy_cur, buy_dp, rent_reg, rent_cur, rent_dp, rent_days, free_rent]}
"""
import json, os, re, time, random, threading
from concurrent.futures import ThreadPoolExecutor
from curl_cffi import requests

D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, "cpair.json")
HTML = r"G:\Deepseek harness工程文件\04-文档与资料\Ridibooks-2026-单文件版\리디-2026-全分类图录.html"

h = open(HTML, encoding="utf-8").read()
i = h.find("SECTIONS = [")
j = h.find("];", i)
secs = json.loads(h[i + len("SECTIONS = "):j + 1])

PIC = {"comic", "webtoon", "blcomic", "blwebtoon"}
todo, seen = [], set()
for s in secs:
    if s.get("key") not in PIC:
        continue
    for it in s.get("items") or []:
        b = it.get("b")
        if not b or b in seen:
            continue
        if it.get("cd") in (None, "m", "w"):
            continue          # 本来就是漫画/网漫
        seen.add(b)
        todo.append((b, it.get("t") or ""))

res = {}
if os.path.exists(OUT):
    res = json.load(open(OUT, encoding="utf-8"))
todo = [x for x in todo if x[0] not in res]
print("todo", len(todo), "done", len(res), flush=True)

lock = threading.Lock()
tl = threading.local()
BAD = []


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
    pr = (s.get("price_info") or {})
    n = (s.get("property") or {}).get("total_book_count") or 1
    buy = pr.get("buy") or {}
    rent = pr.get("rent") or {}
    fb = buy.get("free_book_count") or 0
    fr = rent.get("free_book_count") or 0
    buy_cur = buy.get("price")
    buy_reg = buy.get("regular_price")
    rent_cur = rent.get("rent_price")
    rent_reg = rent.get("regular_price")
    per = lambda tot, free: (int(round(tot / (n - free))) if tot and n - free > 0 else None)
    return {"fmt": f, "n": n,
            "buy_cur": per(buy_cur, fb), "buy_reg": per(buy_reg, fb), "buy_dp": buy.get("discount_percentage"),
            "rent_cur": per(rent_cur, fr), "rent_reg": per(rent_reg, fr), "rent_dp": rent.get("discount_percentage"),
            "rent_days": rent.get("rent_days"), "free_rent": fr}


def one(args):
    b, t = args
    for att in range(3):
        try:
            r = sess().get("https://search-api.ridibooks.com/search",
                           params={"keyword": t, "limit": 30}, timeout=25)
            if r.status_code != 200:
                time.sleep(1 + att)
                continue
            j = r.json()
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
            walk(j)
            key = re.sub(r"\s+", "", t).lower()
            picked = None
            for cid, ct in cands:
                if cid == b:
                    continue
                if re.sub(r"\s+", "", ct).lower() != key:
                    continue
                d = api(cid)
                if not d:
                    continue
                dd = describe(d)
                if dd["fmt"] in ("webtoon", "bom"):
                    picked = [cid] + [dd[k] for k in ("fmt", "n", "buy_cur", "buy_reg", "buy_dp",
                                                      "rent_cur", "rent_reg", "rent_dp", "rent_days", "free_rent")]
                    break
            with lock:
                res[b] = picked
            time.sleep(random.uniform(0.05, 0.15))
            return
        except Exception:
            time.sleep(1 + att)
    with lock:
        BAD.append(b)


CH = [todo[i:i + 40] for i in range(0, len(todo), 40)]
done = 0
with ThreadPoolExecutor(max_workers=8) as ex:
    for _ in ex.map(one, [x for ch in CH for x in ch]):
        done += 1
json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
hit = sum(1 for v in res.values() if v)
print("done", len(res), "hit", hit, "bad", len(BAD), flush=True)
