# -*- coding: utf-8 -*-
"""把第二批 359 本整合成 line2.json（4 个分类，字段对齐第一批）。"""
import glob
import io
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
PIPE = r"G:\Deepseek harness工程文件\04-文档与资料\Ridibooks-2026-单文件版\pipeline"

meta = json.load(io.open(os.path.join(HERE, "line2meta.json"), encoding="utf-8"))
rows = json.load(io.open(os.path.join(PIPE, "nc.json"), encoding="utf-8"))["rows"]


def norm(t):
    t = re.sub(r"\s*\(총\s*\d+\s*권\)", "", t)
    t = re.sub(r"\s*\d+\s*권\s*$", "", t)
    t = re.sub(r"[\s·:,.!?'\"()\[\]{}~\-–—]", "", t.lower())
    return t


arc = {}
for r in rows:
    k = norm(r.get("t") or "")
    if not k:
        continue
    cur = arc.get(k)
    if not cur or (r.get("dp") or 0) > (cur.get("dp") or 0):
        arc[k] = r

TABS = [("tab_2755.json", "line2_fan", "奇幻", "판타지"),
        ("tab_2756.json", "line2_bl", "BL 小说", "BL소설"),
        ("tab_2757.json", "line2_rom", "浪漫", "로맨스"),
        ("tab_2758.json", "line2_rof", "罗曼", "로판")]

out = []
for fname, key, zh, kor in TABS:
    d = json.load(io.open(os.path.join(HERE, "line2", fname), encoding="utf-8"))
    items = []
    n_arc = 0
    for idx, it in enumerate(d["items"]):
        b = str(it["b"])
        m = meta.get(b) or {}
        n = m.get("n") or 1
        free = m.get("free") or 0
        reg = m.get("reg") or 0
        sale = m.get("sale") or 0
        pay = max(1, n - free)
        one = round(sale / pay) if sale else 0
        item = {
            "b": b, "t": it["t"], "a": it["a"],
            "n": n,
            "smin": one, "smax": one,
            "stot": sale, "sreg": reg,
            "xbp": sale, "xbr": reg, "xbn": n,
            "xrp": 0, "xrr": 0, "xrd": m.get("rd") or 0, "xrn": n, "xrdy": m.get("rd") or 0,
            "rd": m.get("rd") or 0,
            "r": it["r"], "rc": it["rc"],
            "rt": 0,
            "cg": [m.get("cat")] if m.get("cat") else [],
            "cd": "e",
            "ln": 1,
            "l2": 1,
        }
        a = arc.get(norm(it["t"]))
        if a:
            n_arc += 1
            price = a.get("price") or 0
            badges = a.get("badges") or []
            is_set = "세트" in badges
            item["pl"] = price
            item["plk"] = "소장"
            item["plu"] = "整套" if is_set else "每卷"
            item["ple"] = a.get("ev")
            item["pld"] = a.get("dp")
            item["hp"] = price
            item["hk"] = "소장"
            item["hu"] = item["plu"]
            item["hd"] = a.get("dp")
            item["hc"] = 1
        items.append(item)
    out.append({"key": key, "zh": zh, "kor": kor, "eid": 100854, "n": len(items),
                "arc": n_arc, "items": items})
    print(f"{key} {zh}: {len(items)} items, archive {n_arc}")

io.open(os.path.join(HERE, "line2.json"), "w", encoding="utf-8").write(
    json.dumps(out, ensure_ascii=False, separators=(",", ":")))
print("total", sum(x["n"] for x in out))
