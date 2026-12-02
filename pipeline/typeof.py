# -*- coding: utf-8 -*-
"""抓 book-api 的作品类型（小说 / 漫画），输出 genre.json。
值：[genre, is_manga, is_novel, is_webtoon, format]
"""
import json, os, time, random, threading
from concurrent.futures import ThreadPoolExecutor
from curl_cffi import requests

D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, "genre.json")
SRC = r"G:\Deepseek harness工程文件\04-文档与资料\Ridibooks-2026-Mega-Markdown-All\data.json"

ids, seen = [], set()
for it in json.load(open(SRC, encoding="utf-8")):
    b = (it.get("b_id") or "").strip()
    if b and b not in seen:
        seen.add(b)
        ids.append(b)

res = {}
if os.path.exists(OUT):
    res = json.load(open(OUT, encoding="utf-8"))
todo = [b for b in ids if b not in res]
print("total", len(ids), "done", len(res), "todo", len(todo), flush=True)

lock = threading.Lock()
tl = threading.local()
bad = []


def sess():
    s = getattr(tl, "s", None)
    if s is None:
        s = requests.Session(impersonate="chrome")
        tl.s = s
    return s


def one(b):
    for att in range(3):
        try:
            r = sess().get("https://book-api.ridibooks.com/books/%s" % b, timeout=25)
            if r.status_code == 200:
                j = r.json()
                c = (j.get("categories") or [{}])[0]
                f = j.get("file") or {}
                p = j.get("property") or {}
                v = [c.get("genre"), bool(f.get("is_manga")), bool(p.get("is_novel")),
                     bool(f.get("is_webtoon")), f.get("format")]
                with lock:
                    res[b] = v
                return
            time.sleep(1.0 + att)
        except Exception:
            time.sleep(1.0 + att)
    with lock:
        bad.append(b)


def worker(chunk):
    for b in chunk:
        one(b)
        time.sleep(random.uniform(0.01, 0.05))


CH = [todo[i:i + 200] for i in range(0, len(todo), 200)]
done = 0
with ThreadPoolExecutor(max_workers=16) as ex:
    for _ in ex.map(worker, CH):
        done += 200
        if done % 2000 == 0:
            with lock:
                snap = dict(res)
            json.dump(snap, open(OUT + ".tmp", "w", encoding="utf-8"), ensure_ascii=False)
            os.replace(OUT + ".tmp", OUT)
            print("saved", len(snap), flush=True)
with lock:
    snap = dict(res)
json.dump(snap, open(OUT + ".tmp", "w", encoding="utf-8"), ensure_ascii=False)
os.replace(OUT + ".tmp", OUT)
print("done", len(snap), "bad", len(bad), flush=True)
