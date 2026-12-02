# -*- coding: utf-8 -*-
"""把 nc.json 的活动行按「作品家族（小说/漫画）× 计价单位（整套/单卷）」重新索引。

输出 archive2.json：
  set  : norm(title)#fam#kind  -> 套装最低价行（badges 含 세트）
  unit : norm(title)#fam#kind  -> 单卷/单话最低价行
  mx   : norm(title)#fam#kind  -> 该组合出现过的最高折扣、次数
"""
import json, os, re, collections

D = os.path.dirname(os.path.abspath(__file__))
rows = json.load(open(os.path.join(D, "nc.json"), encoding="utf-8"))["rows"]

NOVEL = {"romance", "fantasy", "bl-novel", "romance-fantasy", "general", "gl"}
COMIC = {"comics", "bl-comics", "webtoon", "bl-webtoon"}


def norm(s):
    return re.sub(r"\s+", "", (s or "")).lower()


out = {"set": {}, "unit": {}, "mx": {}}
evs = collections.defaultdict(set)

for r in rows:
    cat = r.get("cat") or ""
    fam = "novel" if cat in NOVEL else ("comic" if cat in COMIC else None)
    if not fam or not r.get("price"):
        continue
    bg = r.get("badges") or []
    kind = "대여" if "대여" in bg else ("소장" if "소장" in bg else None)
    if not kind:
        continue
    key = norm(r["t"]) + "#" + fam + "#" + kind
    unit = "set" if "세트" in bg else "unit"
    slot = out[unit].get(key)
    row = {"p": r["price"], "ev": r["ev"], "dp": r.get("dp"), "a": norm(r["a"]),
           "cat": cat, "bg": bg}
    if slot is None or r["price"] < slot["p"]:
        out[unit][key] = row
    mx = out["mx"].get(key)
    dp = r.get("dp") or 0
    if mx is None or dp > mx["dp"]:
        out["mx"][key] = {"dp": dp, "p": r["price"], "ev": r["ev"], "kind": kind, "unit": unit}
    evs[key].add(r["ev"])

for k, s in evs.items():
    if k in out["mx"]:
        out["mx"][k]["c"] = len(s)

json.dump(out, open(os.path.join(D, "archive2.json"), "w", encoding="utf-8"), ensure_ascii=False)
print("set", len(out["set"]), "unit", len(out["unit"]), "mx", len(out["mx"]))
