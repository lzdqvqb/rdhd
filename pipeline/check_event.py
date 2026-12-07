# -*- coding: utf-8 -*-
"""宽松比对：先取作品名（去括号段/卷号/총N권），再做前缀匹配。"""
import io
import json
import glob
import re
import unicodedata

HERE = r"G:\Deepseek harness工程文件\90-临时实验\ridi-all"


def base_title(t):
    t = unicodedata.normalize("NFKC", t or "")
    t = re.sub(r"\(총\s*\d+\s*권\)", " ", t)
    t = re.sub(r"\[[^\]]*\]|【[^】]*】|\([^)]*\)|（[^）]*）", " ", t)
    t = re.sub(r"\b\d+\s*[-~]\s*\d+(\.\d+)?\b", " ", t)
    t = re.sub(r"\b\d+(\.\d+)?\s*권\b", " ", t)
    t = re.sub(r"\b(완전판|개정판|외전|세트|합본)\b", " ", t)
    return t


def key(t):
    t = base_title(t).lower()
    t = re.sub(r"[^0-9a-z가-힣]", "", t)
    return t


def load_official(eid):
    rows = []
    for f in sorted(glob.glob(HERE + r"\official\%d_p*.json" % eid)):
        rows += json.load(io.open(f, encoding="utf-8"))
    return rows


h = io.open(HERE + r"\live_now5.html", encoding="utf-8").read()
i = h.find("SECTIONS = [")
j = h.find("];", i)
arr = json.loads(h[i + len("SECTIONS = "):j + 1])

for key_, eid in (("comic", 100796), ("light", 100801)):
    sec = next(s for s in arr if s["key"] == key_)
    pool = set()
    for it in sec["items"]:
        for v in (it.get("t"), it.get("z")):
            k = key(v) if v else ""
            if k:
                pool.add(k)
    off = load_official(eid)
    miss, fuzzy = [], 0
    for title, author in off:
        k = key(title)
        if not k:
            continue
        if k in pool:
            continue
        # 前缀/包含匹配
        hit = False
        for p in pool:
            if len(k) >= 8 and (p.startswith(k[:12]) or k.startswith(p[:12]) or k[:10] == p[:10]):
                hit = True
                break
        if hit:
            fuzzy += 1
            continue
        miss.append((title, author))
    print("==", key_, eid, "official", len(off), "site", len(sec["items"]),
          "miss", len(miss), "fuzzy-ok", fuzzy)
    for t, a in miss:
        print("   -", t[:78], "|", a)
    json.dump(miss, io.open(HERE + r"\miss_%d.json" % eid, "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
