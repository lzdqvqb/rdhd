# -*- coding: utf-8 -*-
"""补齐 6+2 本遗漏书的元数据（book-api）。"""
import io
import json
import urllib.request

H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Referer": "https://ridibooks.com/"}
IDS = {
    "comic": ["505013505", "505013537", "862000695", "297082958", "297062214", "297066248"],
    "light": ["777087010", "777050267"],
}


def get(b):
    r = urllib.request.Request("https://book-api.ridibooks.com/books/%s" % b, headers=H)
    return json.load(urllib.request.urlopen(r, timeout=25))


out = {}
for sec, ids in IDS.items():
    for b in ids:
        d = get(b)
        t = d.get("title") or {}
        ser = d.get("series") or {}
        prop = ser.get("property") or {}
        p = d.get("price_info") or {}
        buy = p.get("buy") or {}
        rent = p.get("rent") or {}
        cats = [c.get("name") for c in (d.get("categories") or [])]
        out[b] = {
            "sec": sec,
            "title": t.get("main"),
            "prefix": t.get("prefix"),
            "authors": [a.get("name") for a in (d.get("authors") or [])],
            "cat": cats[0] if cats else "",
            "cats": cats,
            "fmt": (d.get("file") or {}).get("format"),
            "publisher": (d.get("publisher") or {}).get("name") if isinstance(d.get("publisher"), dict) else d.get("publisher"),
            "series_title": prop.get("title"),
            "count": prop.get("total_book_count"),
            "unit": prop.get("unit"),
            "buy_reg": buy.get("regular_price"),
            "buy": buy.get("price"),
            "buy_off": buy.get("discount_percentage"),
            "rent_reg": rent.get("regular_price"),
            "rent": rent.get("price"),
            "rent_days": rent.get("rent_days"),
            "rent_off": rent.get("discount_percentage"),
        }
        print(b, out[b]["title"], "|", out[b]["fmt"], "|", out[b]["count"], out[b]["unit"],
              "| buy", out[b]["buy_reg"], out[b]["buy"], out[b]["buy_off"],
              "| rent", out[b]["rent_reg"], out[b]["rent"], out[b]["rent_days"])

json.dump(out, io.open(r"G:\Deepseek harness工程文件\90-临时实验\ridi-all\missing_meta.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("saved", len(out))
