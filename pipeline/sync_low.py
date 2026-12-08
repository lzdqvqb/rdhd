# -*- coding: utf-8 -*-
"""把「当前折扣 > 档案折扣」的折扣并入 lowhist.json，作为新的历史最低。
用法: python sync_low.py [html]
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LH = os.path.join(HERE, "lowhist.json")
H = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    r"G:\Deepseek harness工程文件\04-文档与资料\Ridibooks-2026-单文件版",
    "리디-2026-全分类图录.html")

h = io.open(H, encoding="utf-8").read()
i = h.find("SECTIONS = [")
j = h.find("];", i)
arr = json.loads(h[i + len("SECTIONS = "):j + 1])

old = {}
if os.path.exists(LH):
    old = json.load(io.open(LH, encoding="utf-8"))

new = dict(old)
added_r = added_b = 0
for s in arr:
    for it in s.get("items") or []:
        b = it.get("b")
        if not b:
            continue
        cr_r = max(it.get("rtd") or 0, it.get("xrd") or 0)
        cr_b = it.get("dp") or 0
        ar_r = max(it.get("pld") or 0, it.get("plp") or 0)
        ar_b = max(it.get("hd") or 0, it.get("hdp") or 0)
        rec = new.setdefault(b, {})
        if cr_r >= 10 and cr_r > ar_r and cr_r > (rec.get("rent") or 0):
            rec["rent"] = round(float(cr_r), 1)
            added_r += 1
        if cr_b >= 10 and cr_b > ar_b and cr_b > (rec.get("buy") or 0):
            rec["buy"] = round(float(cr_b), 1)
            added_b += 1
        if not rec:
            new.pop(b, None)

json.dump(new, io.open(LH, "w", encoding="utf-8"), ensure_ascii=False)
print("lowhist %d -> %d（租赁 +%d，收藏 +%d）" % (len(old), len(new), added_r, added_b))
