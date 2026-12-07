# -*- coding: utf-8 -*-
"""合并 trans_1..5 → trans_line2.json，并生成 line2.json 的 z 字段。"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from trans_1 import T1
from trans_2 import T2
from trans_3 import T3
from trans_4 import T4
from trans_5 import T5

ALL = {}
for t in (T1, T2, T3, T4, T5):
    ALL.update(t)

src = [ln.split("\t") for ln in io.open(os.path.join(HERE, "z2_src.tsv"), encoding="utf-8").read().splitlines() if ln.strip()]
ids = [r[0] for r in src]
missing = [b for b in ids if b not in ALL]
extra = [b for b in ALL if b not in ids]
print("src", len(ids), "translated", len(ALL), "missing", len(missing), "extra", len(extra))
if extra:
    print("extra ids", extra[:5])

json.dump(ALL, io.open(os.path.join(HERE, "trans_line2.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)

# 写回 line2.json
L2 = os.path.join(HERE, "line2.json")
d = json.load(io.open(L2, encoding="utf-8"))
secs = d if isinstance(d, list) else d["sections"]
n = 0
for s in secs:
    for it in s["items"]:
        z = ALL.get(it["b"])
        if z:
            it["z"] = z
            n += 1
json.dump(d, io.open(L2, "w", encoding="utf-8"), ensure_ascii=False)
print("line2 items with z", n, "of", sum(len(s["items"]) for s in secs))
