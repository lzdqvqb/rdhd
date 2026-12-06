# -*- coding: utf-8 -*-
"""抓 100832 的 4 个 tab（第二批内容），落盘 line2/tab_<id>.json。"""
import io
import json
import os
import time

from curl_cffi import requests as creq

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "line2")
os.makedirs(OUT, exist_ok=True)
Q = io.open(os.path.join(HERE, "..", "ridi-100832", "q_tab.graphql"), encoding="utf-8").read()
URL = "https://api.ridibooks.com/graphql"
S = creq.Session(impersonate="chrome")
H = {"Content-Type": "application/json", "Origin": "https://ridibooks.com",
     "Referer": "https://ridibooks.com/event/100832"}

TABS = [(2755, "판타지"), (2756, "BL소설"), (2757, "로맨스"), (2758, "로판")]

for tid, name in TABS:
    for attempt in range(3):
        try:
            r = S.post(URL, headers=H, json={"query": Q, "variables": {"eventId": 100832, "tabId": tid}},
                       timeout=60)
            j = r.json()
            if j.get("errors"):
                print(tid, name, "ERR", j["errors"][0].get("message", "")[:70])
                time.sleep(2)
                continue
            g = (j.get("data") or {}).get("eventGroupTab") or {}
            items = []
            for sg in (g.get("subGroups") or []):
                for it in (sg.get("items") or []):
                    bs = it.get("bookShell") or {}
                    bk = bs.get("book") or {}
                    rk = bk.get("ratings") or []
                    cnt = sum(x.get("count") or 0 for x in rk)
                    avg = round(sum((x.get("rating") or 0) * (x.get("count") or 0) for x in rk) / cnt, 1) if cnt else None
                    items.append({
                        "b": bk.get("id"),
                        "t": ((bk.get("title") or {}).get("main") or "").strip(),
                        "a": ", ".join(x.get("name", "") for x in (bk.get("authors") or []) if x.get("name")),
                        "r": avg, "rc": cnt,
                        "sg": sg.get("name"),
                        "sgOrder": sg.get("order"),
                    })
            data = {"tabId": tid, "name": name, "itemCount": g.get("itemCount"),
                    "subGroups": [{"id": sg.get("id"), "name": sg.get("name"), "n": len(sg.get("items") or [])}
                                  for sg in (g.get("subGroups") or [])],
                    "items": items}
            io.open(os.path.join(OUT, f"tab_{tid}.json"), "w", encoding="utf-8").write(
                json.dumps(data, ensure_ascii=False, indent=1))
            print(f"{tid} {name}: itemCount={g.get('itemCount')} items={len(items)} subs={len(data['subGroups'])}", flush=True)
            break
        except Exception as e:
            print(tid, name, "EXC", str(e)[:70])
            time.sleep(3)
    time.sleep(0.6)
