# -*- coding: utf-8 -*-
"""发布前校验：抓价失败率过高就不发布。

对比 price.json（本次）与 price_prev.json（上次基线，仓库里保存）：
  - 有售价比例低于基线 95%  → 判定异常，退出码 1
  - 抓取条数少于基线 98%     → 判定异常，退出码 1
  - 任一项通过则把本次结果写成基线副本 price_prev.json（由 workflow 提交）
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CUR = os.path.join(HERE, "price.json")
PREV = os.path.join(HERE, "price_prev.json")

cur = json.load(io.open(CUR, encoding="utf-8"))
total = len(cur)
withp = sum(1 for v in cur.values() if v.get("p"))
ratio = withp / total if total else 0
print("current: total=%d with_price=%d ratio=%.3f" % (total, withp, ratio))

if os.path.exists(PREV):
    prev = json.load(io.open(PREV, encoding="utf-8"))
    ptotal = len(prev)
    pwith = sum(1 for v in prev.values() if v.get("p"))
    pratio = pwith / ptotal if ptotal else 0
    print("baseline: total=%d with_price=%d ratio=%.3f" % (ptotal, pwith, pratio))
    if ptotal and total < ptotal * 0.98:
        print("FAIL: 抓取条数比基线少 %.1f%%" % ((1 - total / ptotal) * 100))
        sys.exit(1)
    if pratio and ratio < pratio * 0.95:
        print("FAIL: 有价比例从 %.3f 掉到 %.3f" % (pratio, ratio))
        sys.exit(1)
else:
    print("no baseline yet, writing one")

# 通过：写新基线
io.open(PREV, "w", encoding="utf-8").write(json.dumps(cur, ensure_ascii=False))
print("OK: baseline updated")
