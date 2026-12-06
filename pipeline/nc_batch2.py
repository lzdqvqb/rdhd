# -*- coding: utf-8 -*-
"""novel-calendar 批量补档案 v2：去重、等渲染、限速、一次 403 停。"""
import io
import json
import os
import re
import subprocess
import sys
import time

CLI = os.path.join(os.environ["LOCALAPPDATA"], "Tabbit", "LocalAgent", "bin", "tabbit-cli.exe")
ENV = dict(os.environ, TABBIT_PLAYWRIGHT_INSTANCE="B060B72D1A780184")
HERE = os.path.dirname(os.path.abspath(__file__))
L2 = os.path.join(HERE, "line2.json")
OUT = os.path.join(HERE, "nc2.json")

VOL = re.compile(r"\s*(총\s*\d+권|\d+\s*[-~]\s*\d+\s*권|전\s*\d+권|상권|중권|하권|\d+권|\d+화)\s*$")
PAREN = re.compile(r"\s*[\(\[]([^\)\]]*)[\)\]]")
NOISE = re.compile(r"(개정판|완전판|애장판|합본|외전증보판|외전|신장판|단편집|증보판|삽화본|무삭제|19세|15세|19금|포함|세트)")


def norm(t):
    s = (t or "").lower()
    s = PAREN.sub(" ", s)
    s = VOL.sub("", s)
    s = NOISE.sub(" ", s)
    s = re.sub(r"[^\w가-힣]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def short(t):
    s = PAREN.sub("", t or "")
    s = VOL.sub("", s)
    return s.strip()


def load_miss():
    d = json.load(io.open(L2, encoding="utf-8"))
    secs = d if isinstance(d, list) else d["sections"]
    seen, out = set(), []
    for sec in secs:
        for it in sec["items"]:
            if it.get("pl"):
                continue
            if it["b"] in seen:
                continue
            seen.add(it["b"])
            out.append({"sec": sec["key"], "b": it["b"], "t": it["t"], "a": it.get("a", "")})
    return out


CODE = r"""const words = __WORDS__;
const t = await context.newPage();
const out = [];
for (const w of words) {
  try {
    await t.goto("https://www.novel-calendar.com/markdown/search?q=" + encodeURIComponent(w), { waitUntil: "domcontentloaded" });
    let ready = false, blocked = false;
    for (let i = 0; i < 24; i++) {
      await t.waitForTimeout(320);
      const st = await t.evaluate(() => {
        const body = document.body.innerText || "";
        return {
          blocked: /차단|Access denied|403 Forbidden/i.test(body.slice(0, 500)),
          empty: /검색 결과가 없습니다/.test(body),
          rows: document.querySelectorAll("table tbody tr").length
        };
      });
      if (st.blocked) { blocked = true; break; }
      if (st.rows > 0 || st.empty) { ready = true; break; }
    }
    if (blocked) { out.push({ w, blocked: true }); break; }
    const rows = await t.evaluate(() => [...document.querySelectorAll("table tbody tr")].map(tr =>
      [...tr.querySelectorAll("td")].map(td => (td.innerText || "").replace(/\s+/g, " ").trim())));
    out.push({ w, blocked: false, ok: ready, rows: rows.filter(a => a.length >= 3 && a[1]) });
  } catch (e) { out.push({ w, err: String(e).slice(0, 60) }); }
}
return out;"""


def run(words):
    code = CODE.replace("__WORDS__", json.dumps(words, ensure_ascii=False))
    p = subprocess.run([CLI, "nodejs", "--task", "RIDI活动核对"], input=code.encode("utf-8"),
                       capture_output=True, env=ENV, timeout=260)
    txt = p.stdout.decode("utf-8", "replace")
    i = txt.find('"value"')
    if i < 0:
        return None, txt[-300:]
    try:
        val, _ = json.JSONDecoder().raw_decode(txt[i + 8:])
        return val, None
    except Exception as e:
        return None, str(e)


def main():
    start = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    count = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    miss = load_miss()
    print("miss unique", len(miss))
    todo = miss[start:start + count]
    words, meta = [], {}
    for m in todo:
        w = short(m["t"])
        words.append(w)
        meta[w] = m
    hits = {}
    if os.path.exists(OUT):
        hits = json.load(io.open(OUT, encoding="utf-8"))
    blocked = False
    for i in range(0, len(words), 2):
        batch = words[i:i + 2]
        res, err = run(batch)
        if res is None:
            print("ERR", err)
            break
        for item in res:
            w = item.get("w")
            m = meta.get(w)
            if item.get("blocked"):
                blocked = True
                print("BLOCKED", w)
                break
            if not m:
                continue
            tgt = norm(m["t"])
            best = None
            for a in (item.get("rows") or []):
                if norm(a[1]) == tgt:
                    best = a
                    break
            if best:
                hits[m["b"]] = {"t": best[1], "a": best[2] if len(best) > 2 else "",
                                "cat": best[3] if len(best) > 3 else "",
                                "dp": best[4] if len(best) > 4 else "",
                                "price": best[5] if len(best) > 5 else "",
                                "ev": best[6] if len(best) > 6 else ""}
                print("HIT", m["b"], "|", best[1], "|", best[4], "|", best[5])
            else:
                print("miss", m["b"], m["t"][:36], "rows", len(item.get("rows") or []))
        json.dump(hits, io.open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        if blocked:
            break
        time.sleep(2.5)
    print("hits", len(hits), "blocked", blocked)


if __name__ == "__main__":
    main()
