# -*- coding: utf-8 -*-
"""补抓 format 缺失的书：只针对 cd 为空且有书号的条目。
输出 format2.json（结构与 genre.json 相同），失败项记录到 format2_bad.json。
安全措施：低并发、随机间隔、429/403 全局熔断、每 50 条落盘、断点续跑。
"""
import io
import json
import os
import random
import threading
import time

from curl_cffi import requests

D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, "format2.json")
BAD = os.path.join(D, "format2_bad.json")
HTML = r"G:\Deepseek harness工程文件\04-文档与资料\Ridibooks-2026-单文件版\리디-2026-全分类图录.html"

h = io.open(HTML, encoding="utf-8").read()
i = h.find("SECTIONS = [")
j = h.find("];", i)
secs = json.loads(h[i + len("SECTIONS = "):j + 1])

todo, seen = [], set()
for s in secs:
    for it in s.get("items") or []:
        b = it.get("b")
        if b and not it.get("cd") and b not in seen:
            seen.add(b)
            todo.append(b)
print("targets", len(todo), flush=True)

done = {}
if os.path.exists(OUT):
    try:
        done = json.load(open(OUT, encoding="utf-8"))
    except Exception:
        done = {}
left = [b for b in todo if b not in done]
print("resume, left", len(left), flush=True)

lock = threading.Lock()
tl = threading.local()
bad = []
HALT = threading.Event()


def sess():
    s = getattr(tl, "s", None)
    if s is None:
        s = requests.Session(impersonate="chrome")
        tl.s = s
    return s


def fetch(b):
    if HALT.is_set():
        return
    for attempt in range(2):
        try:
            r = sess().get("https://book-api.ridibooks.com/books/%s" % b, timeout=25)
            if r.status_code in (403, 429):
                print("rate limited -> pause 90s", flush=True)
                HALT.set()
                time.sleep(90)
                HALT.clear()
                continue
            if r.status_code != 200:
                bad.append(b)
                return
            d = r.json()
            f = d.get("file") or {}
            g = (d.get("categories") or [{}])[0].get("genre")
            with lock:
                done[b] = [g, f.get("is_manga"), f.get("is_novel"), f.get("is_webtoon"), f.get("format")]
            return
        except Exception:
            time.sleep(0.4 * (attempt + 1))
    bad.append(b)


def worker(chunk):
    for b in chunk:
        fetch(b)
        time.sleep(random.uniform(0.08, 0.2))


N = 6
chunks = [left[k::N] for k in range(N)]
ths = [threading.Thread(target=worker, args=(c,)) for c in chunks]
t0 = time.time()
for t in ths:
    t.start()
last = 0
while any(t.is_alive() for t in ths):
    time.sleep(2)
    if len(done) - last >= 50:
        last = len(done)
        with lock:
            json.dump(done, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
        print("saved", len(done), "/", len(todo), "%.0fs" % (time.time() - t0), flush=True)
for t in ths:
    t.join()

json.dump(done, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
json.dump(bad, open(BAD, "w", encoding="utf-8"), ensure_ascii=False)
print("done", len(done), "bad", len(bad), "%.1fs" % (time.time() - t0))
from collections import Counter
print("format 分布", Counter((v[4] or "None") for v in done.values()))
