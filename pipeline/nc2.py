# -*- coding: utf-8 -*-
"""novel-calendar 全量档案抓取（带分页、磁盘缓存、断点续跑）→ nc.json

目录结构：nc_cache/<event>/<cat>/p<N>.html
输出：{"events": {ev: {"from","to","count"}}, "rows": [{ev,cat,t,a,dp,price,badges}]}
"""
import io, json, os, random, re, time
from concurrent.futures import ThreadPoolExecutor
from curl_cffi import requests as creq

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "nc_cache")
OUT = os.path.join(HERE, "nc.json")
BASE = "https://www.novel-calendar.com"
os.makedirs(CACHE, exist_ok=True)


def sess():
    return creq.Session(impersonate="chrome")


S = sess()


def fetch(path, tries=3):
    """带缓存抓取，返回 html 字符串"""
    fp = os.path.join(CACHE, path.strip("/").replace("/", "__").replace("?", "_") + ".html")
    if os.path.exists(fp) and os.path.getsize(fp) > 5000:
        return io.open(fp, encoding="utf-8", errors="ignore").read()
    url = BASE + path
    for i in range(tries):
        try:
            r = S.get(url, timeout=45)
            if r.status_code == 200 and len(r.text) > 5000:
                io.open(fp, "w", encoding="utf-8").write(r.text)
                return r.text
        except Exception:
            pass
        time.sleep(2 + i * 2 + random.random())
    return ""


def rows_in(html):
    out = []
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", html, re.S):
        tds = re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)
        if len(tds) < 5:
            continue
        title = re.sub(r"<[^>]+>", "", tds[1]).strip()
        if not title or len(title) > 200:
            continue
        author = re.sub(r"<[^>]+>", "", tds[2]).strip()
        dp_raw = re.sub(r"<[^>]+>", "", tds[3]).strip().replace("%", "")
        pm = re.sub(r"<[^>]+>", " ", tds[4])
        badges = re.findall(r'rounded-\[4px\][^>]*>([^<]{1,6})<', tds[4])
        pnum = re.search(r"([\d,]+)\s*원", pm)
        out.append({
            "t": title, "a": author,
            "dp": int(dp_raw) if dp_raw.isdigit() else None,
            "price": int(pnum.group(1).replace(",", "")) if pnum else None,
            "badges": badges,
        })
    return out


def pages_of(html):
    ps = set(int(x) for x in re.findall(r"[?&]page=(\d+)", html))
    return (max(ps) + 1) if ps else 1


index = fetch("/markdown")
events = sorted(set(re.findall(r'href="(/markdown/\d{4}-\d{2}[^"]*)?"', index)) - {""})
# 事件根路径形如 /markdown/2025-12 或 /markdown/2026-02-100y
roots = sorted({re.match(r"/markdown/(\d{4}-\d{2}(?:-[a-z0-9]+)?)", p).group(1)
                for p in re.findall(r'href="(/markdown/[^"]+)"', index) if re.match(r"/markdown/\d{4}-\d{2}", p)})
print("event roots:", roots, flush=True)

CATS = ["romance", "romance-fantasy", "bl-novel", "bl-webtoon", "bl-comics", "comics",
        "fantasy", "general", "gl", "webtoon"]

tasks = []
for ev in roots:
    for cat in CATS:
        p0 = f"/markdown/{ev}/{cat}"
        h0 = fetch(p0)
        if not h0:
            continue
        n = pages_of(h0)
        tasks.append((ev, cat, n))
        print(f"{ev}/{cat} pages={n}", flush=True)

results = []
lock = []
meta = {}


def work(t):
    ev, cat, n = t
    got = []
    for p in range(n):
        h = fetch(f"/markdown/{ev}/{cat}" + (f"?page={p}" if p else ""))
        if not h:
            continue
        for r in rows_in(h):
            r["ev"] = ev
            r["cat"] = cat
            got.append(r)
        time.sleep(0.15 + random.random() * 0.25)
    return got


total_pages = sum(t[2] for t in tasks)
print("total pages:", total_pages, flush=True)
t0 = time.time()
with ThreadPoolExecutor(max_workers=5) as ex:
    for i, got in enumerate(ex.map(work, tasks), 1):
        results.extend(got)
        el = time.time() - t0
        print(f"cat {i}/{len(tasks)} rows={len(results)} {el:.0f}s", flush=True)

json.dump({"events": {ev: {} for ev in roots}, "rows": results},
          io.open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
print("DONE rows:", len(results), flush=True)
