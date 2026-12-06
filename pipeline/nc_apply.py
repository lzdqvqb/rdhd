# -*- coding: utf-8 -*-
"""把 nc2.json 的命中写回 line2.json 的档案字段。

映射：nc 行 dp=折扣%、price="세트 소장 32,157원" / "낱권 대여 200원"
→ hk=소장/대여、hu=整套/每卷、hp=金额、hd=折扣、hc=次数、ple=活动期（nc 不给，用 None）
pl/pld 取同一本书在档案里的最低：这里只有一次命中，pl=hp、pld=hd、plu=hu、plk=hk。
"""
import io
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
L2 = os.path.join(HERE, "line2.json")
NC = os.path.join(HERE, "nc2.json")


def parse(row):
    dp = int(re.sub(r"\D", "", row.get("dp") or "0") or 0)
    price = row.get("price") or ""
    m = re.search(r"(\d[\d,]*)\s*원", price)
    amount = int(m.group(1).replace(",", "")) if m else 0
    hk = "대여" if "대여" in price else "소장"
    hu = "每卷" if "낱권" in price else ("整套" if "세트" in price else "整套")
    hc = 0
    m2 = re.search(r"(\d+)\s*회", row.get("ev") or "")
    if m2:
        hc = int(m2.group(1))
    return amount, hk, hu, dp, hc


def main():
    hits = json.load(io.open(NC, encoding="utf-8"))
    d = json.load(io.open(L2, encoding="utf-8"))
    secs = d if isinstance(d, list) else d["sections"]
    n = 0
    for s in secs:
        for it in s["items"]:
            row = hits.get(it["b"])
            if not row or it.get("pl"):
                continue
            amount, hk, hu, dp, hc = parse(row)
            if not amount:
                continue
            it["pl"] = amount
            it["plk"] = hk
            it["plu"] = hu
            it["pld"] = dp
            it["ple"] = ""
            it["hp"] = amount
            it["hk"] = hk
            it["hu"] = hu
            it["hd"] = dp
            it["hc"] = hc
            n += 1
    json.dump(d, io.open(L2, "w", encoding="utf-8"), ensure_ascii=False)
    tot = sum(1 for s in secs for it in s["items"] if it.get("pl"))
    print("written", n, "with_archive", tot, "of", sum(len(s["items"]) for s in secs))


if __name__ == "__main__":
    main()
