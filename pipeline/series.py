# -*- coding: utf-8 -*-
"""抓「全卷 / 单卷价格」所需的分卷信息（search-api 的 series_prices_info）→ series.json

输出：{ "<b_id>": {"n": 卷数, "smin": 单卷最低价, "smax": 单卷最高价,
                  "stot": 全卷现价, "sreg": 全卷原价, "ser": series_id} }
"""
import io, json, os, random, re, threading, time
from concurrent.futures import ThreadPoolExecutor
from curl_cffi import requests as creq

HERE = os.path.dirname(os.path.abspath(__file__))


def _pick(name, fallback):
    p = os.path.join(HERE, name)
    return p if os.path.exists(p) else fallback


MAIN = _pick("data.json", r"G:\Deepseek harness工程文件\04-文档与资料\Ridibooks-2026-Mega-Markdown-All\data.json")
OUT = os.path.join(HERE, "series.json")
FORCE = os.environ.get("RIDI_SERIES_FORCE") == "1"
TPL = threading.local()
LOCK = threading.Lock()

data = json.load(io.open(MAIN, encoding="utf-8"))
pairs = {}
for it in data:
    b, t = it.get("b_id"), it.get("title")
    if b and t and b not in pairs:
        pairs[b] = t
print("books:", len(pairs), flush=True)

done = {}
if os.path.exists(OUT) and not FORCE:
    try:
        done = json.load(io.open(OUT, encoding="utf-8"))
    except Exception:
        done = {}
todo = [(b, t) for b, t in pairs.items() if b not in done]
print("todo:", len(todo), flush=True)


def sess():
    s = getattr(TPL, "s", None)
    if s is None:
        s = creq.Session(impersonate="chrome", headers={"Accept-Language": "ko-KR"})
        TPL.s = s
    return s


def one(arg):
    bid, title = arg
    for attempt in range(3):
        try:
            r = sess().get("https://search-api.ridibooks.com/search",
                           params={"keyword": title[:80], "size": 10}, timeout=25)
            if r.status_code == 429:
                time.sleep(8 + random.random() * 5)
                continue
            if r.status_code != 200:
                time.sleep(1.5)
                continue
            for bk in r.json().get("books") or []:
                if str(bk.get("b_id")) != bid:
                    continue
                spi = (bk.get("series_prices_info") or [])
                if not spi:
                    return bid, {"n": bk.get("book_count"), "smin": None, "smax": None,
                                 "stot": None, "sreg": None, "ser": None}
                s0 = spi[0]
                return bid, {"n": s0.get("book_count") or bk.get("book_count"),
                             "smin": s0.get("min_nonzero_price"), "smax": s0.get("max_price"),
                             "stot": s0.get("total_price"), "sreg": s0.get("total_regular_price"),
                             "ser": s0.get("series_id")}
            return bid, {"n": None, "smin": None, "smax": None, "stot": None, "sreg": None, "ser": None}
        except Exception:
            time.sleep(1.2 + random.random())
    return bid, {"n": None, "smin": None, "smax": None, "stot": None, "sreg": None, "ser": None, "err": 1}


t0 = time.time()
cnt = 0
with ThreadPoolExecutor(max_workers=14) as ex:
    for bid, rec in ex.map(one, todo):
        with LOCK:
            done[bid] = rec
            cnt += 1
            if cnt % 300 == 0:
                json.dump(done, io.open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
                el = time.time() - t0
                print(f"{cnt}/{len(todo)} {el:.0f}s eta {(len(todo)-cnt)*el/max(cnt,1)/60:.1f}min", flush=True)

json.dump(done, io.open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
multi = sum(1 for v in done.values() if (v.get("n") or 0) > 1)
print("DONE", len(done), "multi-volume:", multi, flush=True)
