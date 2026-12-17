# -*- coding: utf-8 -*-
"""单文件 HTML 生成器 v4
新增：活动名/日期/文字链接、暖白主题+更大字号、封面点击放大预览、可折叠目录、
      封面尺寸四档、收藏选择导出图片、封面补全数据合并。
"""
import json, os, re, hashlib
from datetime import datetime as _dt, timedelta as _td, timezone as _tz

_HERE = os.path.dirname(os.path.abspath(__file__))


def _pick(name, fallback):
    """优先用脚本同目录的文件（CI / 迁移后），否则退回本地 G 盘原路径"""
    p = os.path.join(_HERE, name)
    return p if os.path.exists(p) else fallback


DATA_MAIN = _pick("data.json", r"G:\Deepseek harness工程文件\04-文档与资料\Ridibooks-2026-Mega-Markdown-All\data.json")
DATA_LINE = _pick("books_100832.json", r"G:\Deepseek harness工程文件\90-临时实验\ridi-100832\books.json")
FILL2 = _pick("fill2.json", r"G:\Deepseek harness工程文件\90-临时实验\ridi-all\fill2.json")
OUT = os.environ.get("RIDI_OUT") or r"G:\Deepseek harness工程文件\04-文档与资料\Ridibooks-2026-单文件版\리디-2026-全分类图录.html"
os.makedirs(os.path.dirname(OUT), exist_ok=True) if os.path.dirname(OUT) else None

CODE = {100796: "m", 100812: "m", 100802: "w", 100803: "w",
        100804: "e", 100806: "e", 100808: "e", 100810: "e",
        100805: "s", 100807: "s", 100809: "s", 100811: "s",
        100801: "l", 100813: "g"}
CODE_ZH = {"m": "漫画", "w": "网漫", "e": "电子书", "s": "网络小说", "l": "轻小说", "g": "图书"}

EVID = "https://ridibooks.com/event/%d"

SPEC = [
    ("comic",     "图画类", "만화 · 웹툰", "img", "",      "漫画",          "만화 e북",      100796),
    ("webtoon",   "图画类", "만화 · 웹툰", "img", "",      "网漫",          "웹툰",          100802),
    ("blcomic",   "图画类", "만화 · 웹툰", "img", "",      "BL 漫画",       "BL 만화 e북",   100812),
    ("blwebtoon", "图画类", "만화 · 웹툰", "img", "",      "BL 网漫",       "BL 웹툰",       100803),
    ("fan_e",     "文字类", "웹소설 · e북", "txt", "奇幻",      "电子书",   "판타지 e북",    100804),
    ("fan_s",     "文字类", "웹소설 · e북", "txt", "奇幻",      "网络小说", "판타지 웹소설",  100805),
    ("rom_e",     "文字类", "웹소설 · e북", "txt", "浪漫",      "电子书",   "로맨스 e북",    100808),
    ("rom_s",     "文字类", "웹소설 · e북", "txt", "浪漫",      "网络小说", "로맨스 웹소설",  100809),
    ("rofan_e",   "文字类", "웹소설 · e북", "txt", "罗曼",      "电子书",   "로판 e북",      100810),
    ("rofan_s",   "文字类", "웹소설 · e북", "txt", "罗曼",      "网络小说", "로판 웹소설",    100811),
    ("bl_e",      "文字类", "웹소설 · e북", "txt", "BL 小说",   "电子书",   "BL 소설 e북",   100806),
    ("bl_s",      "文字类", "웹소설 · e북", "txt", "BL 小说",   "网络小说", "BL 웹소설",     100807),
    ("light",     "文字类", "웹소설 · e북", "txt", "",          "轻小说",   "라이트노벨",     100801),
    ("book",      "文字类", "웹소설 · e북", "txt", "",          "图书",     "일반도서",       100813),
]

LINE_SPEC = [
    ("line_fan", "限时 0 元租赁", "웹소설 0원 대여", "line", "", "奇幻",   "판타지"),
    ("line_bl",  "限时 0 元租赁", "웹소설 0원 대여", "line", "", "BL 小说", "BL소설"),
    ("line_rom", "限时 0 元租赁", "웹소설 0원 대여", "line", "", "浪漫",   "로맨스"),
    ("line_rof", "限时 0 元租赁", "웹소설 0원 대여", "line", "", "罗曼",   "로판"),
]

GROUP_META = {
    "限时 0 元租赁 第三批": {
        "kor": "웹소설 0원 대여 3차",
        "desc": "原文活动名《[웹소설 0원 대여] 2026 리디 메가 마크다운 미리보기》第 3 波（原文 3차）· 2026.12.14 00:00 ~ 12.16 23:59 · 借阅期 7 天",
        "url": "https://ridibooks.com/event/100832",
        "link": "查看活动页：限时 0 元租赁 第三批",
    },
    "限时 0 元租赁 第二批": {
        "kor": "웹소설 0원 대여 2차",
        "desc": "原文活动名《[웹소설 0원 대여] 2026 리디 메가 마크다운 미리보기》第 2 波（原文 2차）· 借阅期 7 天",
        "url": "https://ridibooks.com/event/100854",
        "link": "查看活动页：限时 0 元租赁 第二批",
    },
    "图画类": {"kor": "만화 · 웹툰", "desc": "", "url": "", "link": ""},
    "文字类": {"kor": "웹소설 · e북", "desc": "", "url": "", "link": ""},
    "图书": {"kor": "일반도서", "desc": "", "url": "", "link": ""},
    "限时 0 元租赁": {
        "kor": "웹소설 0원 대여 · 미리보기",
        "desc": "原文活动名《[웹소설 0원 대여] 2026 리디 메가 마크다운 미리보기》 · 第 1 波 2026.12.01 00:00 ~ 12.03 23:59（原文 1차）· 借阅期 7 天",
        "url": "https://ridibooks.com/event/100832",
        "link": "查看活动页：限时 0 元租赁",
    },
}


def norm(s):
    return re.sub(r"\s+", "", (s or "")).lower()


rows = json.load(open(DATA_MAIN, encoding="utf-8"))

# 补丁：按官方活动 lineup 核对结果修正（eventfix.json）
EVF2 = os.path.join(_HERE, "eventfix.json")
if os.path.exists(EVF2):
    _ef = json.load(open(EVF2, encoding="utf-8"))
    _mv = _ef.get("move") or {}
    _dr = _ef.get("drop") or []
    _moved = 0
    for _r in rows:
        _b = str(_r.get("b_id") or "")
        if _b and _b in _mv and int(_r.get("eid") or 0) != int(_mv[_b]):
            _r["eid"] = int(_mv[_b])
            _r["fix2"] = 1
            _moved += 1
    _keep = []
    _dropped = 0
    for _r in rows:
        _hit = False
        for _d in _dr:
            if int(_r.get("eid") or 0) != int(_d["eid"]):
                continue
            if _d.get("b_id"):
                if str(_r.get("b_id") or "") == _d["b_id"]:
                    _hit = True
                    break
            elif not _r.get("b_id") and (_r.get("title") or "").strip() == _d.get("title"):
                _hit = True
                break
        if _hit:
            _dropped += 1
        else:
            _keep.append(_r)
    rows = _keep
    _added = 0
    for _a in (_ef.get("add") or []):
        rows.append(dict(_a))
        _added += 1
    # 跨活动保留：官方同一本书参加多个活动时，各分区都放一份
    _dup = 0
    _byb = {}
    for _r in rows:
        _b = str(_r.get("b_id") or "")
        if _b:
            _byb.setdefault(_b, []).append(_r)
    for _dd in (_ef.get("dup") or []):
        _b = str(_dd.get("b_id") or "")
        _eid = int(_dd.get("eid") or 0)
        if not _b or not _eid:
            continue
        if any(int(x.get("eid") or 0) == _eid for x in _byb.get(_b, [])):
            continue
        _srcs = _byb.get(_b)
        if not _srcs:
            continue
        _new = dict(_srcs[0])
        _new["eid"] = _eid
        _new["fix3"] = 1
        rows.append(_new)
        _byb[_b].append(_new)
        _dup += 1
    _bp = 0
    for _r in rows:
        if int(_r.get("eid") or 0) != 100813:
            continue
        if _r.get("bp"):
            continue
        _reg = int(_r.get("reg") or 0)
        _sale = int(_r.get("sale") or _reg)
        if _reg <= 0:
            continue
        _r["bp"] = [int(_r.get("paper") or 0), _reg, _sale, int(_r.get("off") or 0)]
        _r["p"] = _sale
        _r["rp"] = _reg
        _r["dp"] = int(_r.get("off") or 0)
        _bp += 1
    print("eventfix moved", _moved, "dropped", _dropped, "added", _added, "dup", _dup, "bp", _bp)

# 补丁：第二轮封面匹配结果
if os.path.exists(FILL2):
    fill = json.load(open(FILL2, encoding="utf-8"))
    fixed = 0
    for r in rows:
        if r.get("b_id"):
            continue
        k = "%d|%s|%s" % (r["eid"], r["title"], r["author"])
        v = fill.get(k)
        if v and v.get("b"):
            r["b_id"] = str(v["b"])
            r["fill"] = 1
            fixed += 1
    print("补全 bookId:", fixed, "/", sum(1 for r in rows if not r.get("b_id")) + fixed)

# 补丁：第三轮封面匹配（放宽标题变体，但结果要过保守校验）
FILL3 = _pick("fill3.json", r"G:\Deepseek harness工程文件\90-临时实验\ridi-all\fill3.json")
if os.path.exists(FILL3):
    f3 = json.load(open(FILL3, encoding="utf-8"))
    _strip = re.compile(r"\s*(개정판|개정|완전판|애장판|합본|특정판|세트)\s*", re.I)

    def _clean(x):
        x = (x or "").replace("|", " ")
        x = _strip.sub("", x)
        return re.sub(r"[\s\[\]\(\)（）【】\.,·:;'\"!?~♥★☆\-…]+", "", x).lower()

    fixed3 = 0
    for r in rows:
        if r.get("b_id"):
            continue
        v = f3.get("%d|%s" % (r["eid"], r["title"]))
        if not v or not v.get("b_id"):
            continue
        same = _clean(v.get("stitle")) == _clean(r["title"])
        same_au = _clean(v.get("sauthor")) == _clean(r["author"]) or _clean(r["author"]) in _clean(v.get("sauthor"))
        ok = same or (v.get("score", 0) >= 0.9 and same_au) or (v.get("score", 0) >= 0.95)
        if not ok:
            continue
        r["b_id"] = str(v["b_id"])
        r["fill"] = 2
        fixed3 += 1
    print("第三轮补全:", fixed3, " 仍缺封面:", sum(1 for r in rows if not r.get("b_id")))

idx = {}
for r in rows:
    idx.setdefault(norm(r["title"]) + "|" + norm(r["author"]), set()).add(CODE[r["eid"]])
by_eid = {}
for r in rows:
    by_eid.setdefault(r["eid"], []).append(r)
main_by_id = {r["b_id"]: CODE[r["eid"]] for r in rows if r.get("b_id")}

secs = []
multi = 0
for key, grp, gkor, gk, mid, name, kor, eid in SPEC:
    code = CODE[eid]
    items = []
    for r in by_eid.get(eid, []):
        k = norm(r["title"]) + "|" + norm(r["author"])
        fs = sorted(idx.get(k, {code}))
        if len(fs) > 1:
            multi += 1
        _it0 = {"b": r.get("b_id") or "", "t": r["title"], "z": r.get("zh") or "",
                "a": r.get("author") or "", "f": fs}
        if r.get("set"):
            _it0["set"] = 1
        if r.get("bp"):
            _it0["bp"] = r["bp"]
        if r.get("lnk"):
            _it0["lnk"] = r["lnk"]
        if r.get("nb"):
            _it0["nb"] = 1
        items.append(_it0)
    secs.append({"key": key, "g": grp, "gk": gk, "gkor": gkor, "mid": mid, "name": name,
                 "kor": kor, "code": code, "eid": eid, "n": len(items), "items": items})

linedata = json.load(open(DATA_LINE, encoding="utf-8"))
by_cat = {}
for b in linedata:
    by_cat.setdefault(b["category"], []).append(b)
line_total = 0
for key, grp, gkor, gk, mid, name, kcat in LINE_SPEC:
    items = []
    for b in sorted(by_cat.get(kcat, []), key=lambda x: x["no"]):
        bid = str(b["bookId"])
        fmt = main_by_id.get(bid)
        items.append({"b": bid, "t": b["titleKo"], "z": b["titleZh"], "a": b["author"],
                      "f": [fmt] if fmt else [], "r": str(b.get("rating") or "").strip(),
                      "rc": b.get("ratingCount"), "no": b["no"], "big": 1 if fmt else 0})
    line_total += len(items)
    secs.append({"key": key, "g": grp, "gk": gk, "gkor": gkor, "mid": mid, "name": name,
                 "kor": kcat, "code": "", "eid": 100832, "n": len(items), "items": items})

# ---- 限时 0 元租赁 第二批（event 100854 / tab 2755-2758）----
L2 = _pick("line2.json", os.path.join(os.path.dirname(os.path.abspath(__file__)), "line2.json"))
line2_total = 0
if os.path.exists(L2):
    _l2 = json.load(open(L2, encoding="utf-8"))
    _l2g = "限时 0 元租赁 第二批"
    for _sec in _l2:
        secs.append({"key": _sec["key"], "g": _l2g, "gk": "line2", "gkor": GROUP_META[_l2g]["kor"],
                     "mid": "", "name": _sec["zh"], "kor": _sec["kor"],
                     "code": "", "eid": _sec["eid"], "n": len(_sec["items"]),
                     "items": _sec["items"]})
        line2_total += len(_sec["items"])
    print("line2_total", line2_total)

# ---- 限时 0 元租赁 第三批（event 100832 / tab 2755-2758）----
L3 = _pick("line3.json", os.path.join(os.path.dirname(os.path.abspath(__file__)), "line3.json"))
line3_total = 0
if os.path.exists(L3):
    _l3 = json.load(open(L3, encoding="utf-8"))
    _l3g = "限时 0 元租赁 第三批"
    for _sec in _l3:
        secs.append({"key": _sec["key"], "g": _l3g, "gk": "line3", "gkor": GROUP_META[_l3g]["kor"],
                     "mid": "", "name": _sec["zh"], "kor": _sec["kor"],
                     "code": "", "eid": _sec["eid"], "n": len(_sec["items"]),
                     "items": _sec["items"]})
        line3_total += len(_sec["items"])
    print("line3_total", line3_total)

# ---- 活动 101161：2026 대여 피날레（按折扣档分组，同时并入文字类）----
EVF = _pick("ev101161.json", os.path.join(os.path.dirname(os.path.abspath(__file__)), "ev101161.json"))
if os.path.exists(EVF):
    _ev = json.load(open(EVF, encoding="utf-8"))
    _ev = [x for x in _ev if x.get("sub") != "테스트"]
    EV_MID = "[最高 90% 折扣] 2026 租赁收官"
    _kst_now = _dt.now(_tz(_td(hours=9))).replace(tzinfo=None)
    EV_END = _dt(2026, 12, 14, 23, 59)
    EV_CLOSED = _kst_now > EV_END
    EV_HIDE = _kst_now > EV_END + _td(days=1)
    EV_KEY = "ev161"
    EV_BUCKETS = [(90, "90% 折扣"), (80, "80% 折扣"), (70, "70% 折扣"),
                  (60, "60% 折扣"), (50, "50% 折扣"), (1, "50% 以下")]
    _buckets = {k: [] for k, _ in EV_BUCKETS}
    for x in _ev:
        d_ = x.get("rd") or 0
        for k, _ in EV_BUCKETS:
            if d_ >= k:
                _buckets[k].append(x)
                break
    ev_added = 0
    fan_e = next((x for x in secs if x["key"] == "fan_e"), None)
    have = {it.get("b") for x in secs for it in x["items"] if x.get("b")}
    have_t = {norm(it.get("t") or "") for x in secs for it in x["items"]}
    for k, label in EV_BUCKETS:
        arr = _buckets[k]
        if not arr:
            continue
        items = []
        for x in arr:
            bid = str(x["b"])
            it = {"b": bid, "t": x.get("t") or "", "z": "", "a": x.get("a") or "",
                  "f": ["奇幻"], "r": str(x.get("r") or "").strip() or "",
                  "rc": x.get("rc")}
            if x.get("p"):
                it["p"] = x["p"]
            if x.get("pd"):
                it["dp"] = x["pd"]
            if x.get("rt") is not None:
                it["rt"] = x["rt"]
            if x.get("rd"):
                it["rtd"] = x["rd"]
            items.append(it)
            if bid not in have and norm(x.get("t")) not in have_t and fan_e is not None:
                fan_e["items"].append({"b": bid, "t": x.get("t") or "", "z": "", "a": x.get("a") or "",
                                       "f": ["奇幻"], "r": str(x.get("r") or "").strip() or "",
                                       "rc": x.get("rc"), "ev161": 1})
                have.add(bid)
                have_t.add(norm(x.get("t")))
                ev_added += 1
        items.sort(key=lambda i: -(i.get("rtd") or 0))
        if EV_HIDE:
            continue
        sec = {"key": "%s_%d" % (EV_KEY, k), "g": "限时折扣活动",
                     "gk": "ev", "gkor": "할인 이벤트", "mid": EV_MID,
               "name": label, "kor": label, "code": "", "eid": 101161,
               "n": len(items), "items": items}
        if EV_CLOSED:
            sec["end"] = 1
        secs.append(sec)
    if fan_e is not None:
        fan_e["n"] = len(fan_e["items"])


# ---- 活动新书中文译名（trans_ev.json: b_id -> 中文名）----
TREV = _pick("trans_ev.json", os.path.join(os.path.dirname(os.path.abspath(__file__)), "trans_ev.json"))
if os.path.exists(TREV):
    _tz_map = json.load(open(TREV, encoding="utf-8"))
    _zfill = 0
    for _sc in secs:
        for _it in _sc["items"]:
            if (_it.get("z") or "").strip():
                continue
            _zh = _tz_map.get(str(_it.get("b")))
            if _zh:
                _it["z"] = _zh
                _zfill += 1
    print("zfill", _zfill)
    print("活动 101161:", len(_ev), "册，并入文字类补充", ev_added,
          "| 已结束" if EV_CLOSED else "| 进行中", "| 隐藏" if EV_HIDE else "")

# 分卷价格（series.json：n 卷数 / smin,smax 单卷区间 / stot,sreg 全卷现价与原价）
SERF = _pick("series.json", os.path.join(os.path.dirname(os.path.abspath(__file__)), "series.json"))
SERIES = json.load(open(SERF, encoding="utf-8")) if os.path.exists(SERF) else {}
ser_hit = 0
for s_ in secs:
    for it_ in s_["items"]:
        b_ = it_.get("b")
        sv = SERIES.get(b_) if b_ else None
        if not sv:
            continue
        if sv.get("n"):
            it_["n"] = sv["n"]
        if sv.get("smin") is not None:
            it_["smin"] = sv["smin"]
        if sv.get("smax") is not None:
            it_["smax"] = sv["smax"]
        if sv.get("stot"):
            it_["stot"] = sv["stot"]
        if sv.get("sreg"):
            it_["sreg"] = sv["sreg"]
        ser_hit += 1
print("series_hit", ser_hit)

# 全卷价格（series2.json：book-api 的 series.price_info，含全卷租赁 권당价与租期）
_S2 = _pick("series2.json", os.path.join(os.path.dirname(os.path.abspath(__file__)), "series2.json"))
SER2 = {}
try:
    SER2 = json.load(open(_S2, encoding="utf-8"))
except Exception as _e2:
    print("series2 load fail:", _S2, type(_e2).__name__)
x2_hit = 0
for s_ in secs:
    for it_ in s_["items"]:
        b_ = it_.get("b")
        v = SER2.get(b_) if b_ else None
        if not v:
            continue
        sb = v.get("sb") or []   # [price, reg, dp, count, free, -, -]
        sr = v.get("sr") or []   # [price, reg, dp, count, free, rent_price, rent_days]
        if len(sb) >= 5 and sb[0]:
            it_["xbp"] = sb[0]
            if sb[1]: it_["xbr"] = sb[1]
            if sb[2]: it_["xbd"] = sb[2]
            if sb[3]: it_["xbn"] = sb[3]
        if len(sr) >= 7 and sr[5]:
            it_["xrp"] = sr[5]
            if sr[1]: it_["xrr"] = sr[1]
            if sr[2]: it_["xrd"] = sr[2]
            if sr[3]: it_["xrn"] = sr[3]
            if sr[6]: it_["xrdy"] = sr[6]
        # 单卷租期缺失时，用 book 级 rent_days 补上（灯箱「单卷 ₩900 3日」）
        pr = v.get("pr") or []
        if len(pr) >= 7 and pr[6] and not it_.get("rd"):
            it_["rd"] = pr[6]
        x2_hit += 1
print("series2_hit", x2_hit)

# 限时 0 元租赁排在最前（查阅量最大）
ORDER = ["line_fan", "line_bl", "line_rom", "line_rof",
         "line2_fan", "line2_bl", "line2_rom", "line2_rof",
         "line3_fan", "line3_bl", "line3_rom", "line3_rof",
         "fan_e", "fan_s", "rom_e", "rom_s", "rofan_e", "rofan_s", "bl_e", "bl_s",
         "bk_kr", "bk_otn", "bk_oto", "light",
         "comic", "webtoon", "blcomic", "blwebtoon"]
# ---- 书号 -> 作品家族（novel / comic），用于把活动历史按作品类型分开 ----
_FAM_OF = {}
for _sc in secs:
    _k = _sc.get("key") or ""
    _fam = "comic" if _k in ("comic", "webtoon", "blcomic", "blwebtoon") else "novel"
    for _it in _sc.get("items") or []:
        _b = _it.get("b")
        if _b and _k in ("comic", "webtoon", "blcomic", "blwebtoon", "fan_e", "fan_s", "rom_e",
                         "rom_s", "rofan_e", "rofan_s", "bl_e", "bl_s", "light", "book"):
            if _fam == "comic":
                _FAM_OF[_b] = "comic"
            elif _b not in _FAM_OF:
                _FAM_OF[_b] = "novel"

def amatch(a, b):
    if not a or not b:
        return True
    if a == b or a in b or b in a:
        return True
    return bool(set(a.split(",")) & set(b.split(",")))

def famof(it):
    cd = it.get("cd") or code_of(it.get("b"))
    if cd:
        return "comic" if cd in ("m", "w") else "novel"
    return _FAM_OF.get(it.get("b") or "") or "novel"

def unit_label(fam, unit):
    if unit == "set":
        return "整套"
    return "每话" if fam == "comic" else "每卷"

print("fam_map", len(_FAM_OF))

# ---- 书名归一化（title_fix.json → titlenorm.json，去掉 1권/완전판/세트 等后缀）----
TNF = _pick("titlenorm.json", os.path.join(os.path.dirname(os.path.abspath(__file__)), "titlenorm.json"))
TN = json.load(open(TNF, encoding="utf-8")) if os.path.exists(TNF) else {}
_tn = 0
for _sc in secs:
    for _it in _sc["items"]:
        _t0 = _it.get("t") or ""
        _t1 = TN.get(_t0)
        if _t1 and _t1 != _t0:
            _it["ot"] = _t0
            _it["t"] = _t1
            _tn += 1
print("title_norm", _tn)

# ---- 同一作品跨分区合并：以 b_id 优先，其次 规范书名+作者 ----
_MERGE_FIELDS = ("b", "p", "rp", "dp", "rt", "rtp", "rd", "n", "smin", "smax", "stot",
                 "sreg", "pl", "plk", "ple", "pld", "plp", "hp", "hk", "hd", "hdp",
                 "hc", "hs", "r", "rc", "z", "ot", "a", "t", "nb")


def _mkey(it_):
    b_ = it_.get("b")
    if b_:
        return "b:" + str(b_)
    return "t:" + ((it_.get("t") or "").strip().lower() + "\u0001" + (it_.get("a") or "").strip().lower())


_master = {}
_merged = 0
for _sc in secs:
    _kept = []
    _seen = set()
    for _it in _sc["items"]:
        _k = _mkey(_it)
        if _k in _seen:            # 同分区内重复
            _merged += 1
            _src = _master.get(_k)
            if _src is not None and _src is not _it:
                for _f in _MERGE_FIELDS:
                    if _src.get(_f) in (None, "") and _it.get(_f) not in (None, ""):
                        _src[_f] = _it[_f]
            continue
        _seen.add(_k)
        _src = _master.get(_k)
        if _src is None:
            _master[_k] = _it
        else:
            for _f in _MERGE_FIELDS:
                if _src.get(_f) in (None, "") and _it.get(_f) not in (None, ""):
                    _src[_f] = _it[_f]
            _it = _src
        _kept.append(_it)
    _sc["items"] = _kept
    _sc["n"] = len(_kept)
print("merge_drop", _merged)

_rank = {k: i for i, k in enumerate(ORDER)}
for _i, _k in enumerate(["line2_fan", "line2_bl", "line2_rom", "line2_rof"]):
    _rank[_k] = 3.2 + _i * 0.001
for _i, _k in enumerate(["line3_fan", "line3_bl", "line3_rom", "line3_rof"]):
    _rank[_k] = 3.3 + _i * 0.001
# 限时折扣活动紧跟在「限时 0 元租赁」之后
_ev_seq = [("ev161_%d" % k) for k in (90, 80, 70, 60, 50, 1)]
for _i, _k in enumerate(_ev_seq):
    _rank.setdefault(_k, 3.5 + _i * 0.001)
secs.sort(key=lambda x: _rank.get(x["key"], 99))

# 评分与评分人数（官方 schema.org aggregateRating 口径：5 分制 + 人数）
SCOREF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "score.json")
SCORE = json.load(open(SCOREF, encoding="utf-8")) if os.path.exists(SCOREF) else {}
cnt_by_id = {}
for r_ in rows:
    if r_.get("b_id"):
        cnt_by_id[str(r_["b_id"])] = r_.get("rating")
for s_ in secs:
    for it_ in s_["items"]:
        b_ = it_.get("b")
        if not b_:
            continue
        v_ = SCORE.get(b_)
        if v_ and v_[0] is not None and "r" not in it_:
            try:
                it_["r"] = round(float(v_[0]), 1)
            except Exception:
                pass
        rc_ = v_[1] if (v_ and len(v_) > 1 and v_[1] is not None) else cnt_by_id.get(b_)
        if rc_:
            it_["rc"] = rc_

# ---- 现价 / 折扣 / 档案最低价 ----
FILLF = _pick("fill5.json", os.path.join(os.path.dirname(os.path.abspath(__file__)), "fill5.json"))
FILL = json.load(open(FILLF, encoding="utf-8")) if os.path.exists(FILLF) else {}
FILL7F = _pick("fill7.json", os.path.join(os.path.dirname(os.path.abspath(__file__)), "fill7.json"))
FILL7 = json.load(open(FILL7F, encoding="utf-8")) if os.path.exists(FILL7F) else {}

PRICEF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "price.json")
NCF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "nc.json")
PRICE = json.load(open(PRICEF, encoding="utf-8")) if os.path.exists(PRICEF) else {}

EV_ZH = {"2025-12": "2025 메가 마크다운", "2026-02-100y": "8대 브랜드 백년대여",
         "2026-05": "웹쏘 타이쿤", "2026-07": "웹쏘 백년대여",
         "2026-09": "뿌리를 찾아서", "2026-12": "2026 메가 마크다운"}
EV_DATE = {"2025-12": "2025.12", "2026-02-100y": "2026.02", "2026-05": "2026.05",
           "2026-07": "2026.07", "2026-09": "2026.09", "2026-12": "2026.12"}

ARCH2 = {}
A2F = _pick("archive2.json", os.path.join(os.path.dirname(os.path.abspath(__file__)), "archive2.json"))
try:
    ARCH2 = json.load(open(A2F, encoding="utf-8"))
except Exception as _e:
    print("archive2 load fail:", A2F, type(_e).__name__)
    ARCH2 = {}
GENRE = {}
_GF = _pick("genre.json", os.path.join(os.path.dirname(os.path.abspath(__file__)), "genre.json"))
try:
    GENRE = json.load(open(_GF, encoding="utf-8"))
except Exception as _e:
    print("genre load fail:", _GF, type(_e).__name__)
    GENRE = {}

def code_of(b):
    g = GENRE.get(b or "")
    if not g:
        return None
    fmt = (g + [None] * 5)[4]
    if fmt == "webtoon":
        return "w"
    if fmt == "bom":
        return "m"
    if fmt in ("epub", "pdf"):
        return "e"
    if g[3]:
        return "w"
    if g[1]:
        return "m"
    return None

print("genre", len(GENRE))

# 补抓回来的 format（原 genre.json 里这些书 format 为空）
_F2 = {}
_f2p = _pick("format2.json", os.path.join(os.path.dirname(os.path.abspath(__file__)), "format2.json"))
try:
    _F2 = json.load(open(_f2p, encoding="utf-8"))
except Exception as _e:
    print("format2 load fail:", _f2p, type(_e).__name__)
    _F2 = {}
for _b2, _v2 in _F2.items():
    _old = GENRE.get(_b2)
    if _old is None:
        GENRE[_b2] = _v2
    elif not _old[4] and _v2[4]:
        _v2 = list(_v2)
        if _v2[1] is None:
            _v2[1] = _old[1]
        if _v2[3] is None:
            _v2[3] = _old[3]
        GENRE[_b2] = _v2
print("format2", len(_F2), "genre_after", len(GENRE))

CPAIR = {}
_CF = _pick("cpair.json", os.path.join(os.path.dirname(os.path.abspath(__file__)), "cpair.json"))
try:
    CPAIR = json.load(open(_CF, encoding="utf-8"))
except Exception as _e:
    print("cpair load fail:", _CF, type(_e).__name__)
    CPAIR = {}
print("cpair", len(CPAIR))

PIC_KEYS = ("comic", "webtoon", "blcomic", "blwebtoon")
_cpair_hit = 0
for _s in secs:
    if (_s.get("key") or "") not in PIC_KEYS:
        continue
    _items = _s.get("items") or []
    for _i, _it in enumerate(_items):
        _cp = CPAIR.get(_it.get("b") or "")
        if not _cp:
            continue
        _it = dict(_it)
        _items[_i] = _it
        _fmt, _n = _cp[1], _cp[2] or 1
        _buy, _buy_reg, _buy_dp = _cp[3], _cp[4], _cp[5]
        _rt, _rt_reg, _rt_days = _cp[6], _cp[7], _cp[9]
        _it["b"] = _cp[0]
        _it["cd"] = "w" if _fmt == "webtoon" else "m"
        _it["n"] = _n
        if _buy:
            _it["p"] = _buy
            if _buy_reg and _buy_reg > _buy:
                _it["rp"] = _buy_reg
            if _buy_dp:
                _it["dp"] = _buy_dp
        if _rt is not None:
            _it["rt"] = _rt
            if _rt_reg and _rt_reg > _rt:
                _it["rtp"] = _rt_reg
            if _rt_days:
                _it["rd"] = _rt_days
        _it.pop("stot", None); _it.pop("sreg", None); _it.pop("f7", None)
        _it.pop("xbp", None); _it.pop("xbr", None); _it.pop("xbd", None); _it.pop("xbn", None)
        _it.pop("xrp", None); _it.pop("xrr", None); _it.pop("xrd", None)
        _it.pop("xrn", None); _it.pop("xrdy", None)
        if _buy:
            _it["stot"] = _buy * _n
            _it["smin"] = _buy
            _it["smax"] = _buy
        if _rt:
            _it["xrp"] = _rt * _n
            _it["xbn"] = _n
            _it["xrdy"] = _rt_days or 3
        _it["ln"] = 0
        _cpair_hit += 1
print("cpair_hit", _cpair_hit)

# ---- 活动核对补录的书：价格来自 book-api 快照 ----
_ADDMAP = {}
try:
    _ADD_EVF = os.path.join(_HERE, "eventfix.json")
    if os.path.exists(_ADD_EVF):
        _ef2 = json.load(open(_ADD_EVF, encoding="utf-8"))
        for _a in (_ef2.get("add") or []):
            if _a.get("b_id"):
                _ADDMAP[str(_a["b_id"])] = _a
except Exception as _e:
    print("eventfix add load fail:", type(_e).__name__)
_afix = 0
for _s in secs:
    _items = _s.get("items") or []
    for _i, _it in enumerate(_items):
        _a = _ADDMAP.get(_it.get("b") or "")
        if not _a:
            continue
        _it = dict(_it)
        _items[_i] = _it
        _sale, _reg, _off = _a.get("sale"), _a.get("reg"), _a.get("off")
        _cnt = _a.get("book_count") or 1
        if _sale:
            _it["p"] = _sale
            if _reg and _reg > _sale:
                _it["rp"] = _reg
            if _off:
                _it["dp"] = _off
            if _it.get("n") is None:
                _it["n"] = _cnt
            _it["stot"] = _sale * _cnt
            _it["smin"] = _sale
            _it["smax"] = _sale
        _afix += 1
print("eventfix_price", _afix)

# ---- 文字类分区里实为漫画的条目：换源为文字版，或迁入图画类 ----
_CP2 = {}
_c2f = _pick("cpair2.json", os.path.join(os.path.dirname(os.path.abspath(__file__)), "cpair2.json"))
try:
    _CP2 = json.load(open(_c2f, encoding="utf-8"))
except Exception as _e:
    print("cpair2 load fail:", _c2f, type(_e).__name__)
    _CP2 = {}
print("cpair2", len(_CP2))

TEXT_KEYS = ("fan_e", "fan_s", "rom_e", "rom_s", "rofan_e", "rofan_s", "bl_e", "bl_s", "light", "gen")
_BL_TXT = ("bl_e", "bl_s")
_secmap = {(_s.get("key") or ""): _s for _s in secs}
_swapped = _moved = 0
for _key in TEXT_KEYS:
    _s = _secmap.get(_key)
    if not _s:
        continue
    _keep = []
    for _it in (_s.get("items") or []):
        _b = _it.get("b") or ""
        _cdx = _it.get("cd") or code_of(_b) or ""
        if _cdx != "m" or _b not in _CP2:
            _keep.append(_it)
            continue
        _v = _CP2.get(_b)
        if not _v:
            _tgt = _secmap.get("blcomic" if _key in _BL_TXT else "comic")
            if _tgt is not None:
                _titems = _tgt.setdefault("items", [])
                if not any((x.get("b") or "") == _b for x in _titems):
                    _mv = dict(_it)
                    _mv["cd"] = "m"
                    _titems.append(_mv)
                    _moved += 1
                continue
            _keep.append(_it)
            continue
        _it = dict(_it)
        _fmt, _n = _v[1], _v[2] or 1
        _it["b"] = _v[0]
        _it["cd"] = "m" if _fmt == "bom" else "e"
        _it["n"] = _n
        if _v[3]:
            _it["p"] = _v[3]
            if _v[4] and _v[4] > _v[3]:
                _it["rp"] = _v[4]
            if _v[5]:
                _it["dp"] = _v[5]
        if _v[6] is not None:
            _it["rt"] = _v[6]
            if _v[7] and _v[7] > _v[6]:
                _it["rtp"] = _v[7]
            if _v[8]:
                _it["rd"] = _v[9] or 3
        for _k in ("stot", "sreg", "f7", "xbp", "xbr", "xbd", "xbn", "xrp", "xrr", "xrd", "xrn", "xrdy"):
            _it.pop(_k, None)
        if _v[3]:
            _it["stot"] = _v[3] * _n
            _it["smin"] = _v[3]
            _it["smax"] = _v[3]
        if _v[6]:
            _it["xrp"] = _v[6] * _n
            _it["xbn"] = _n
            _it["xrdy"] = _v[9] or 3
        _it["ln"] = 0
        _keep.append(_it)
        _swapped += 1
    _s["items"] = _keep
print("cpair2_swapped", _swapped, "cpair2_moved", _moved)

# ---- 文字类分区里实为漫画/网漫的条目：迁到图画类对应分区（图画类已有同书则只从原分区移除）----
_wmoved = _wdropped = 0
_PIC_ALL = ("comic", "webtoon", "blcomic", "blwebtoon")
_pic_have = set()
for _pk in _PIC_ALL:
    for _x in ((_secmap.get(_pk) or {}).get("items") or []):
        _pic_have.add(_x.get("b") or "")
for _key in TEXT_KEYS:
    _s = _secmap.get(_key)
    if not _s:
        continue
    _is_bl = _key in _BL_TXT
    _keep = []
    for _it in (_s.get("items") or []):
        _b = _it.get("b") or ""
        _cdx = _it.get("cd") or code_of(_b) or ""
        if _cdx not in ("m", "w") or not _b:
            _keep.append(_it)
            continue
        _tgt = _secmap.get(("bl" if _is_bl else "") + ("comic" if _cdx == "m" else "webtoon"))
        if _tgt is None:
            _keep.append(_it)
            continue
        if _b in _pic_have:
            _wdropped += 1
            _keep.append(_it)      # 跨活动不去重：原目录也保留
            continue
        _mv = dict(_it)
        _mv["cd"] = _cdx
        _tgt.setdefault("items", []).append(_mv)
        _pic_have.add(_b)
        _wmoved += 1
        _keep.append(_it)          # 跨活动不去重：原目录也保留
    _s["items"] = _keep
print("webtoon_moved", _wmoved, "webtoon_dropped", _wdropped)

for _s in secs:
    _s["n"] = len(_s.get("items") or [])

A2_SET = ARCH2.get("set") or {}
A2_UNIT = ARCH2.get("unit") or {}
A2_MX = ARCH2.get("mx") or {}
print("archive2", len(A2_SET), len(A2_UNIT), len(A2_MX))

NC = {}
if os.path.exists(NCF):
    _nc = json.load(open(NCF, encoding="utf-8"))
    for r_ in _nc.get("rows", []):
        if not r_.get("price"):
            continue
        bg_ = r_.get("badges") or []
        if "세트" in bg_:          # 套装价与单卷价不可比，直接排除
            continue
        kind_ = "대여" if "대여" in bg_ else ("소장" if "소장" in bg_ else None)
        if not kind_:
            continue
        k_ = norm(r_["t"]) + "#" + kind_
        slot = NC.setdefault(k_, {"p": r_["price"], "ev": r_["ev"], "dp": r_.get("dp"),
                                  "bg": bg_, "a": norm(r_["a"]), "k": kind_})
        if r_["price"] < slot["p"]:
            slot.update({"p": r_["price"], "ev": r_["ev"], "dp": r_.get("dp"),
                         "bg": bg_, "a": norm(r_["a"]), "k": kind_})

_rf = _pick("rentfree.json", os.path.join(_HERE, "rentfree.json"))
try:
    RENTF = json.load(open(_rf, encoding="utf-8"))
except Exception as _e:
    print("rentfree load fail:", _rf, type(_e).__name__)
    RENTF = {}
print("rent_hit", len(RENTF))
NC3F = _pick("nc3.json", os.path.join(os.path.dirname(os.path.abspath(__file__)), "nc3.json"))
NC3 = {}
if os.path.exists(NC3F):
    try:
        _n3 = json.load(open(NC3F, encoding="utf-8"))
        for k_, v_ in _n3.items():
            if not v_ or not v_[1]:
                continue
            NC3[k_] = v_
    except Exception:
        NC3 = {}
# 用 archive2 的「家族 + 种类」口径覆盖 NC3：值 = [dp, price, kind, 活动次数, ev, unit]
NC3 = {}
for _k, _v in A2_MX.items():
    NC3[_k] = [_v.get("dp") or 0, _v.get("p"), _v.get("kind"), _v.get("c") or 0,
               EV_DATE.get(_v.get("ev"), _v.get("ev")), _v.get("unit")]

LOWH = {}
_LH_F = _pick("lowhist.json", os.path.join(os.path.dirname(os.path.abspath(__file__)), "lowhist.json"))
if _LH_F:
    try:
        import json as _json
        LOWH = _json.load(open(_LH_F, encoding="utf-8"))
        print("lowhist", len(LOWH))
    except Exception as _e:
        print("lowhist load fail:", type(_e).__name__)

NORM_LOOSE = re.compile(r"개정판|완전판|외전|합본|특별판|무삭제|19금|\s|\[|\]|\(|\)|（|）|\||·|:|-")
def _loose(x):
    return NORM_LOOSE.sub("", (x or "").lower())

price_hit = 0
low_hit = 0
fill_p = fill_r = fill_s = fill_b = 0
f7_hit = 0
for s_ in secs:
    for it_ in s_["items"]:
        b_ = it_.get("b")
        pv = PRICE.get(b_) if b_ else None
        if pv:
            if pv.get("p"):
                it_["p"] = pv["p"]
                price_hit += 1
            if pv.get("rp") and pv.get("p") and pv["rp"] > pv["p"]:
                it_["rp"] = pv["rp"]
            if (pv.get("dp") or 0) > 0:
                it_["dp"] = round(float(pv["dp"]), 1)
            if pv.get("cat"):
                it_["cg"] = pv["cat"][:3]
            if pv.get("rt") is not None:
                it_["rt"] = pv["rt"]
                if pv.get("rtp") and pv["rtp"] > pv["rt"]:
                    it_["rtp"] = pv["rtp"]
                if (pv.get("rtd") or 0) > 0:
                    it_["rtd"] = round(float(pv["rtd"]), 1)
                if pv.get("rd"):
                    it_["rd"] = pv["rd"]
        # ---- 人工回填：搜索接口补齐缺失价格 / 书号 ----
        fv = FILL.get(b_) if b_ else None
        if fv is None and not b_:
            want = _loose(it_["t"])
            cand = [v_ for v_ in FILL.values() if _loose(v_.get("t") or "") == want]
            if len(cand) == 1:
                fv = cand[0]
        if fv:
            if fv.get("b") and not it_.get("b"):
                it_["b"] = fv["b"]
                fill_b += 1
            if it_.get("p") is None and fv.get("p") is not None:
                it_["p"] = fv["p"]
                if fv.get("rp") and fv["rp"] > fv["p"]:
                    it_["rp"] = fv["rp"]
                if (fv.get("dp") or 0) > 0:
                    it_["dp"] = fv["dp"]
                fill_p += 1
            if it_.get("rt") is None and fv.get("rt") is not None:
                it_["rt"] = fv["rt"]
                if fv.get("rtp") and fv["rtp"] > fv["rt"]:
                    it_["rtp"] = fv["rtp"]
                if fv.get("rd"):
                    it_["rd"] = fv["rd"]
                fill_r += 1
            if it_.get("stot") is None and fv.get("stot"):
                it_["stot"] = fv["stot"]
                if fv.get("sreg"):
                    it_["sreg"] = fv["sreg"]
                if fv.get("n") and not it_.get("n"):
                    it_["n"] = fv["n"]
                if fv.get("smin"):
                    it_["smin"] = fv["smin"]
                if fv.get("smax"):
                    it_["smax"] = fv["smax"]
                fill_s += 1
        # ---- fill7：按书名回查（换号重上架 / 19금 也在内） ----
        f7 = FILL7.get(b_) if b_ else None
        if f7:
            got = False
            if it_.get("p") is None and f7.get("p"):
                it_["p"] = f7["p"]
                if f7.get("rp") and f7["rp"] > f7["p"]:
                    it_["rp"] = f7["rp"]
                got = True
            if it_.get("rt") is None and f7.get("rt") is not None:
                it_["rt"] = f7["rt"]
                if f7.get("rd"):
                    it_["rd"] = f7["rd"]
                got = True
            if it_.get("stot") is None and f7.get("stot"):
                it_["stot"] = f7["stot"]
                if f7.get("sreg"):
                    it_["sreg"] = f7["sreg"]
                if f7.get("n") and not it_.get("n"):
                    it_["n"] = f7["n"]
                if f7.get("smin"):
                    it_["smin"] = f7["smin"]
                if f7.get("smax"):
                    it_["smax"] = f7["smax"]
                got = True
            if got:
                it_["f7"] = 1
                f7_hit += 1
        _lh = LOWH.get(b_ or "")
        if _lh:
            for _k1, _k2, _vv in (("pld", "plp", _lh.get("rent")), ("hd", "hdp", _lh.get("buy"))):
                if _vv:
                    _cur = max(it_.get(_k1) or 0, it_.get(_k2) or 0)
                    if _cur < _vv:
                        it_[_k1] = _vv
        _cd = code_of(it_.get("b"))
        if _cd:
            it_["cd"] = _cd
        _fam = famof(it_)
        _tn_ = norm(it_["t"])
        for kd in ("소장", "대여"):
            _kk = _tn_ + "#" + _fam + "#" + kd
            _set_r = A2_SET.get(_kk)
            _unit_r = A2_UNIT.get(_kk)
            _multi = (it_.get("n") or 1) > 1
            # 多卷作品优先比「整套」价，单卷作品优先比「单卷价」
            _order = ("set", "unit") if (_multi and kd == "소장") else ("unit", "set")
            nc_ = None
            for _u in _order:
                cand = _set_r if _u == "set" else _unit_r
                if not cand:
                    continue
                if not amatch(cand["a"], norm(it_["a"])):
                    continue
                nc_ = cand
                it_["plt"] = _u
                break
            if not nc_:
                continue
            cur_ = it_.get("p") if kd == "소장" else it_.get("rt")
            it_["pl"] = nc_["p"]
            it_["plk"] = kd
            it_["plu"] = unit_label(_fam, it_.get("plt") or "unit")
            it_["ple"] = EV_DATE.get(nc_["ev"], nc_["ev"])
            if nc_.get("dp"):
                it_["pld"] = nc_["dp"]
            else:
                _unit_ = it_.get("plt") or "unit"
                _multi_ = (it_.get("n") or 1) > 1
                if _unit_ == "set":
                    _base = it_.get("xbp") or it_.get("stot") or it_.get("rp")
                elif not _multi_ and _fam != "comic":
                    _base = it_.get("p") or it_.get("xbp") or it_.get("rp")
                else:
                    _base = None      # 单话价 vs 整套原价，不可折算
                if _base and _base > it_["pl"]:
                    _p_ = int(round(100.0 * (_base - it_["pl"]) / _base))
                    if 0 < _p_ < 100:
                        it_["plp"] = _p_
            low_hit += 1
            break
hd_hit = 0
if NC3:
    for s_ in secs:
        for it_ in s_["items"]:
            v_ = NC3.get(norm(it_["t"]) + "#" + famof(it_) + "#" + "소장")
            if not v_:
                v_ = NC3.get(norm(it_["t"]) + "#" + famof(it_) + "#" + "대여")
            if not v_:
                continue
            _dp, _pr, _kd, _ct = v_[0], v_[1], v_[2], v_[3]
            if len(v_) > 5 and v_[5]:
                it_["hu"] = unit_label(famof(it_), v_[5])
            if _pr is None or _pr <= 0:
                continue
            it_["hd"] = _dp
            it_["hp"] = _pr
            it_["hk"] = _kd or ""
            if not _dp:
                _b2 = it_.get("rtp") if (_kd == "대여") else it_.get("rp")
                if _b2 and _b2 > _pr:
                    it_["hdp"] = int(round(100.0 * (_b2 - _pr) / _b2))
            if "총 " in (v_[4] or "") or "세트" in (v_[4] or ""):
                it_["hs"] = 1
            if _ct:
                it_["hc"] = _ct
            hd_hit += 1
print("hd_hit", hd_hit)
print("price_hit", price_hit, "low_hit", low_hit, "nc_keys", len(NC), "fill", fill_p, fill_r, fill_s, fill_b, "f7", f7_hit)

# ---- 图书区：官网价格框 + 官方分类，再二分 ----
_BOOKMETA = {}
try:
    _bm_path = os.path.join(_HERE, "bookmeta.json")
    if os.path.exists(_bm_path):
        _BOOKMETA = json.load(open(_bm_path, encoding="utf-8"))
except Exception:
    _BOOKMETA = {}
print("bookmeta", len(_BOOKMETA))

_NOVEL_KW = ("소설", "문학", "추리", "미스터리", "스릴러", "고전", "희곡", "시나리오")


def _is_novel(it_):
    cat = it_.get("bcat") or ""
    if cat:
        return any(k in cat for k in _NOVEL_KW)
    cats = " ".join(it_.get("cg") or [])
    if any(k in cats for k in _NOVEL_KW):
        return True
    return "소설" in (it_.get("t") or "")


_split = []
_bp_fix = _bp_add = _bp_off = 0
for s_ in secs:
    if s_["eid"] == 100813 and s_.get("key") == "book":
        for it_ in s_["items"]:
            m = _BOOKMETA.get(str(it_.get("b") or ""))
            if not m:
                continue
            sale = m.get("sale")
            reg = m.get("reg")
            off = m.get("off") or 0
            paper = m.get("paper")
            it_["bcat"] = m.get("cat")
            it_["bp"] = [paper, reg, sale, off]
            it_.pop("cd", None)
            if sale:
                if it_.get("p") != sale:
                    _bp_fix += 1
                it_["p"] = sale
                if reg and reg > sale:
                    it_["rp"] = reg
                    it_["dp"] = off or int(round(100.0 * (reg - sale) / reg))
                else:
                    it_.pop("rp", None)
                    it_.pop("dp", None)
                if paper and paper > sale:
                    it_["poff"] = int(round(100.0 * (paper - sale) / paper))
                    _bp_off += 1
                if paper:
                    _bp_add += 1
        kr, otn, oto = [], [], []
        for it_ in s_["items"]:
            it_.pop("cd", None)
            cats = " ".join(it_.get("cg") or [])
            if "한국" in cats:
                kr.append(it_)
            elif _is_novel(it_):
                otn.append(it_)
            else:
                oto.append(it_)
        a_ = dict(s_, key="bk_kr", g="图书", gkor="일반도서", name="韩国小说", kor="한국소설", mid="图书", items=kr, n=len(kr))
        b_ = dict(s_, key="bk_otn", g="图书", gkor="일반도서", name="其他小说", kor="해외소설", mid="图书", items=otn, n=len(otn))
        c_ = dict(s_, key="bk_oto", g="图书", gkor="일반도서", name="其他", kor="기타", mid="图书", items=oto, n=len(oto))
        _split.extend([a_, b_, c_])
    else:
        _split.append(s_)
secs = _split
print("book_price_fix", _bp_fix, "paper", _bp_add, "paper_off", _bp_off)

line_ids = set()
for s in secs:
    if s["gk"] in ("line", "line2", "line3"):
        line_ids.update(it["b"] for it in s["items"] if it["b"])
for s in secs:
    if s["gk"] != "line":
        for it in s["items"]:
            if it["b"] and it["b"] in line_ids:
                it["ln"] = 1

total = sum(s["n"] for s in secs)
nocover = sum(1 for s in secs for it in s["items"] if not it["b"])
print("total", total, "lineup", line_total, "multi", multi, "nocover", nocover)
for s in secs:
    print("  %-12s %-8s %-10s %d" % (s["g"], s["mid"] or "-", s["name"], s["n"]))

# ── 网络小说分区：unit=='화' 的条目按话计价；unit=='권' 的换成同名 화 版 ──
_wn_swap = _wn_own = _wn_miss = 0
if os.path.exists(os.path.join(_HERE, "wnovel.json")) and os.path.exists(os.path.join(_HERE, "unit.json")):
    _WN = json.load(open(os.path.join(_HERE, "wnovel.json"), encoding="utf-8"))
    _UN = json.load(open(os.path.join(_HERE, "unit.json"), encoding="utf-8"))
    for _s in secs:
        if _s.get("key") not in ("fan_s", "rom_s", "rofan_s", "bl_s"):
            continue
        _items = _s.get("items") or []
        for _i, _it in enumerate(_items):
            _b = str(_it.get("b") or "")
            _v = _WN.get(_b)
            _own = False
            if not _v:
                _u = _UN.get(_b)
                if _u and _u[0] == "화":
                    _v = [_b] + list(_u[:9])
                    _own = True
            if not (_v and _v[1] == "화"):
                _wn_miss += 1
                continue
            _nit = dict(_it)
            _tot = _v[2] or 0
            _free = _v[3] or 0
            _reg = _v[4] or 0
            _cur = _v[5] or 0
            _paid = _tot - _free if _tot > _free else max(1, _tot)
            _nit["b"] = int(_v[0]) if str(_v[0]).isdigit() else _v[0]
            _nit["cd"] = "s"
            _nit["n"] = _tot
            _nit["p"] = int(round(_cur / _paid)) if _cur else None
            _nit["rp"] = int(round(_reg / _paid)) if _reg else None
            _nit["dp"] = 0
            _nit["stot"] = _cur or None
            _nit["sreg"] = _reg or _cur or None
            _nit["rt"] = int(round(_v[6] / _paid)) if _v[6] else None
            _nit["rtp"] = int(round(_v[7] / _paid)) if _v[7] else None
            _nit["rd"] = _v[8] or 3
            for _k in ("xbp", "xbr", "xbd", "xbn", "xrp", "xrr", "xrd", "xrn", "xrdy", "smin", "smax", "f",
                       "pl", "plk", "pld", "plp", "ple", "plu", "pll", "ev", "ek",
                       "hp", "hk", "hd", "hdp", "he", "hu", "hl"):
                _nit.pop(_k, None)
            _items[_i] = _nit
            if _own:
                _wn_own += 1
            else:
                _wn_swap += 1
    print("wnovel_swap", _wn_swap, "wnovel_own", _wn_own, "wnovel_miss", _wn_miss)

# 限时 0 元租赁 / 限时折扣活动：最终统一按电子书标注（序列化前，避免被后续 code_of 覆盖）
_ev_like = 0
for _s in secs:
    if _s.get("gk") not in ("line", "line2", "line3", "ev"):
        continue
    for _it in _s.get("items") or []:
        _it["cd"] = "e"
        _it.pop("f", None)
        _ev_like += 1
print("ebook_only", _ev_like)

# 活动页遗漏书补录（extra_items.json: secKey -> [item...]，已在分区里的跳过）
_EXP = os.path.join(_HERE, "extra_items.json")
if os.path.exists(_EXP):
    _ex = json.load(open(_EXP, encoding="utf-8"))
    _exn = 0
    for _s2 in secs:
        _dr = (_ex.get("__drop") or {}).get(_s2.get("key"))
        if _dr:
            _ds = set(str(x) for x in _dr)
            _s2["items"] = [x for x in (_s2.get("items") or []) if str(x.get("b") or "") not in _ds]
        _have = {str(x.get("b") or "") for x in (_s2.get("items") or [])}
        for _add in (_ex.get(_s2.get("key")) or []):
            _b = str(_add.get("b") or "")
            if _b and _b in _have:
                if _add.get("force"):
                    for _x in (_s2.get("items") or []):
                        if str(_x.get("b") or "") == _b:
                            for _k in ("t", "z", "a", "cg", "cd", "n", "p", "smin", "smax", "stot", "sreg",
                                       "xbp", "xbr", "xbn", "r", "rc", "rt", "rtp", "rd", "rp", "dp", "f"):
                                if _k in _add:
                                    _x[_k] = _add[_k]
                            _exn += 1
                            break
                continue
            _s2.setdefault("items", []).append(dict(_add))
            _have.add(_b)
            _exn += 1
        _s2["n"] = len(_s2.get("items") or [])
    print("extra_items_added", _exn)

# —— 折扣自洽化：dp 必须能被「官网价」或「价格差」证明，否则清零 ——
def _num(v):
    try:
        return int(float(v))
    except Exception:
        return 0

_PRICE = {}
try:
    _PRICE = json.load(io.open(os.path.join(HERE, "price.json"), encoding="utf-8"))
except Exception:
    _PRICE = {}

DP_FIXED = 0
DP_ZERO = 0
for _sec in secs:
    for _it in _sec["items"]:
        _b = str(_it.get("b") or "")
        _dp = _num(_it.get("dp"))
        _pj = _PRICE.get(_b) if _b else None
        if _pj and _num(_pj.get("p")) > 0:
            _p2, _rp2, _dp2 = _num(_pj.get("p")), _num(_pj.get("rp")), _num(_pj.get("dp"))
            _it["p"] = _p2
            if _rp2:
                _it["rp"] = _rp2
            _it["dp"] = _dp2 if (_dp2 and _p2 and _rp2 and _rp2 > _p2) else 0
        else:
            _p2, _rp2 = _num(_it.get("p")), _num(_it.get("rp"))
            _st, _sr = _num(_it.get("stot")), _num(_it.get("sreg"))
            if _rp2 and _p2 and _rp2 > _p2:
                _it["dp"] = int(round((1 - _p2 / float(_rp2)) * 100))
            elif _st and _sr and _sr > _st:
                _it["dp"] = int(round((1 - _st / float(_sr)) * 100))
            else:
                _it["dp"] = 0
        _now = _num(_it.get("dp"))
        if _dp and not _now:
            DP_ZERO = DP_ZERO + 1
        elif _dp and _now and abs(_now - _dp) > 2:
            DP_FIXED = DP_FIXED + 1
print("dp_fixed", DP_FIXED, "dp_zeroed", DP_ZERO)

# 限时 0 元租赁活动条目一律按活动口径补租赁价 0 / 7 天
_line_force = 0
for _sec in secs:
    if _sec.get("gk") in ("line", "line2", "line3"):
        for _it in _sec["items"]:
            if _it.get("rt") != 0:
                _it["rt"] = 0
                _it["rd"] = _it.get("rd") or 7
                _line_force += 1
print("line_free_force", _line_force)

# 最终分区内去重（补丁阶段换 b / 回填 b 可能引入同书重复）
_final_dup = 0
for _sec in secs:
    _seen2 = {}
    _keep2 = []
    for _it in _sec["items"]:
        _k2 = _mkey(_it)
        if _k2 in _seen2:
            _src2 = _seen2[_k2]
            for _f2 in _MERGE_FIELDS:
                if _src2.get(_f2) in (None, "") and _it.get(_f2) not in (None, ""):
                    _src2[_f2] = _it[_f2]
            _final_dup += 1
            continue
        _seen2[_k2] = _it
        _keep2.append(_it)
    _sec["items"] = _keep2
    _sec["n"] = len(_keep2)
print("final_dedupe", _final_dup)

DATA = json.dumps(secs, ensure_ascii=False, separators=(",", ":"))
STAMP = _dt.now(_tz(_td(hours=9))).strftime("%Y-%m-%d %H:%M") + "（韩国时间）"
META = json.dumps({"cz": CODE_ZH, "gm": GROUP_META, "stamp": STAMP}, ensure_ascii=False, separators=(",", ":"))

TPL = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<link rel="preconnect" href="https://img.ridicdn.net" crossorigin>
<link rel="dns-prefetch" href="https://img.ridicdn.net">
<title>RIDI 2026 年度大降价 · 全分类作品图录</title>
<style>
:root{
  --bg:#f5f2ec; --panel:#fbf9f5; --card:#ffffff; --line:#e4ded3; --line2:#d3cabc;
  --txt:#1e2733; --txt2:#44505f; --dim:#6a7686; --dim2:#8b96a4;
  --acc:#1f5fd0; --acc-bg:#e8effc; --gold:#9a6210; --gold-bg:#fbf1dd;
  --fav:#d81e46; --line-c:#6b34b8; --line-bg:#f0e9fb;
  --cw:124px; --tf:12.6px;
  --r:10px; --sh:0 1px 2px rgba(45,35,20,.07),0 1px 4px rgba(45,35,20,.05);
}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--txt);
  font:15px/1.62 "Microsoft YaHei","PingFang SC","Hiragino Sans GB","Malgun Gothic",system-ui,sans-serif;
  font-weight:400}
a{color:inherit;text-decoration:none}
button{font:inherit;color:inherit;background:none;border:0;cursor:pointer}
img{display:block}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}

header{position:sticky;top:0;z-index:50;background:rgba(251,249,245,.95);
  backdrop-filter:blur(12px);border-bottom:1px solid var(--line)}
.hbar{display:flex;align-items:center;gap:12px;padding:12px clamp(12px,2.4vw,22px)}
.icobtn{border:1px solid var(--line2);border-radius:9px;padding:8px 12px;font-size:13.5px;flex:none;
  background:var(--card);color:var(--txt2);display:flex;align-items:center;gap:6px}
.icobtn:hover{color:var(--acc);border-color:var(--acc)}
.brand{min-width:0;flex:1}
.brand b{display:flex;align-items:center;gap:2px;min-width:0;font-size:clamp(15px,2.2vw,18.5px);letter-spacing:.2px;font-weight:700;
  white-space:nowrap;overflow:hidden;text-overflow:ellipsis;color:var(--txt)}
.brand b i{font-style:normal;color:var(--acc)}
#sitetitle{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0;font-size:clamp(16px,1.55vw,21px);letter-spacing:.2px}
.brand span{display:block;margin-top:3px;font-size:clamp(11px,1.5vw,12.5px);color:var(--dim);
  white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.brand span em{font-style:normal;color:var(--gold);font-weight:600}
#q{width:clamp(160px,26vw,330px);flex:none;padding:10px 13px;border-radius:10px;
  border:1px solid var(--line2);background:var(--card);color:var(--txt);font-size:14px;outline:none;box-shadow:var(--sh)}
#q:focus{border-color:var(--acc);box-shadow:0 0 0 3px var(--acc-bg)}

.wrap{display:flex;align-items:flex-start}
aside{position:sticky;top:var(--hh,64px);width:clamp(250px,20vw,290px);flex:none;
  height:calc(100vh - var(--hh,64px));overflow-y:auto;border-right:1px solid var(--line);
  padding:13px 11px 28px;background:var(--panel)}
body.toc-closed aside{display:none}
.toc-h{display:flex;align-items:center;gap:8px;padding:2px 6px 10px;font-size:13px;color:var(--dim)}
.toc-h b{font-size:14px;color:var(--txt);flex:1;font-weight:700}
.toc-h button{border:1px solid var(--line2);border-radius:7px;padding:4px 9px;font-size:12px;
  color: var(--txt2);background:var(--card)}
.toc-h button:hover{color:var(--acc);border-color:var(--acc)}
details.grp{border:1px solid var(--line);border-radius:10px;margin-bottom:10px;background:var(--card);overflow:hidden;box-shadow:var(--sh)}
details.grp>summary{list-style:none;cursor:pointer;display:flex;align-items:center;gap:8px;padding:11px 11px;font-size:14px;font-weight:600}
details.grp>summary::-webkit-details-marker{display:none}
details.grp .tag{font-size:11px;color:var(--dim);border:1px solid var(--line);border-radius:20px;padding:1px 8px;font-weight:400}
details.grp em{margin-left:auto;font-style:normal;font-size:11.5px;color:var(--dim);font-weight:400;white-space:nowrap}
details.grp summary .gt{flex:0 0 auto;white-space:nowrap}
details.grp summary .tag{flex:1 1 auto;min-width:0;max-width:none;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.arw{width:7px;height:7px;border-right:1.7px solid var(--dim2);border-bottom:1.7px solid var(--dim2);
  transform:rotate(45deg);transition:.2s;margin-left:2px;flex:none}
details[open]>summary .arw{transform:rotate(-135deg)}
.subs{padding:2px 7px 9px}
details.mid{border-top:1px dashed var(--line);padding:1px 0}
details.mid>summary{list-style:none;cursor:pointer;display:flex;align-items:center;gap:6px;
  padding:8px 7px;font-size:13.5px;color:var(--txt2);border-radius:7px;font-weight:600}
details.mid>summary::-webkit-details-marker{display:none}
details.mid>summary:hover{background:var(--bg)}
details.mid em{margin-left:auto;font-style:normal;font-size:11.5px;color:var(--dim2);font-weight:400}
.mids{padding-left:7px}
label.sub{display:flex;align-items:center;gap:9px;padding:7px 7px;border-radius:8px;font-size:13.5px;cursor:pointer}
label.sub:hover{background:var(--bg)}
label.sub input{accent-color:var(--acc);width:16px;height:16px;flex:none;margin:0}
label.sub span{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
label.sub i{font-style:normal;font-size:12px;color:var(--dim2)}
label.sub.off span,label.sub.off i{opacity:.42}
.toolbar .tg{display:inline-flex;align-items:center;gap:6px;white-space:nowrap;flex:0 0 auto;max-width:100%}
.toolbar .tg .seg{flex:0 0 auto}
.toolbar .tg .lab{flex:0 0 auto}
#upd{font-weight:400;color:var(--dim)}
#updline{font-size:11.5px;color:var(--dim);margin:6px 0 10px;line-height:1.55;padding:0 2px}
#updline b{color:var(--txt2);font-weight:600}
header .brand span{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;display:block}
header .brand .sub2{font-size:11.5px;color:var(--dim);margin-top:1px}
.expname{width:266px;min-width:0;box-sizing:border-box;padding:5px 9px;border:1px solid var(--line);border-radius:8px;background:#fff;font:inherit;font-size:12.5px;color:var(--ink);outline:none}
.expname:focus{border-color:var(--acc);box-shadow:0 0 0 3px var(--acc-bg)}
.howto{margin:0 0 10px;border:1px solid var(--line);border-radius:10px;background:var(--panel);font-size:12.5px;color:var(--ink2)}
.howto>summary{list-style:none;cursor:pointer;padding:9px 11px;font-weight:600;color:var(--ink);display:flex;align-items:center;gap:6px}
.howto>summary::-webkit-details-marker{display:none}
.howto>summary::before{content:"?";display:inline-flex;width:16px;height:16px;border-radius:50%;background:var(--acc);color:#fff;align-items:center;justify-content:center;font-size:11px}
.howto .hi{margin-left:auto;font-weight:400;font-size:11px;color:var(--dim)}
.howto ol{margin:2px 0 6px;padding:0 12px 0 28px;line-height:1.75}
.howto li{margin:2px 0}
.howto b{color:var(--ink)}
.howto .hint{margin:6px 12px 10px;padding-top:7px;border-top:1px dashed var(--line);color:var(--dim);line-height:1.65;font-size:11.5px}
.favrow{display:flex;align-items:center;gap:9px;padding:10px 11px;border:1px solid var(--line);
  border-radius:10px;background:var(--card);font-size:14px;cursor:pointer;margin-bottom:10px;
  box-shadow:var(--sh);font-weight:600}
.favrow.on{border-color:var(--fav);color:var(--fav);background:#fff6f8}
.favrow i{margin-left:auto;font-style:normal;font-size:12px;color:var(--dim);font-weight:400}
.gnote{font-size:12px;color:var(--txt2);line-height:1.65;padding:8px 10px;margin:0 0 10px;
  overflow-wrap:anywhere;word-break:break-word;min-width:0;
  border-left:3px solid var(--line-c);background:var(--line-bg);border-radius:0 8px 8px 0}
.gnote a{color:var(--acc);text-decoration:underline;text-underline-offset:2px;font-weight:600}
.note{border:1px dashed var(--line2);border-radius:10px;padding:10px 11px;font-size:11.5px;
  color:var(--dim);line-height:1.75;background:var(--card)}
.note b{color:var(--txt2);font-weight:600}

main{min-width:0;padding:0 clamp(11px,2.2vw,24px) 80px}
.maincol{flex:1;min-width:0;display:flex;flex-direction:column}
.toolbar{border-bottom:1px solid var(--line);background:var(--panel);
  margin:0 calc(clamp(11px,2.2vw,24px) * -1) clamp(10px,1.6vw,16px);
  padding:10px clamp(11px,2.2vw,24px)}
.toolbar{display:flex;flex-wrap:wrap;align-items:center;gap:8px;row-gap:9px}
.toolbar .lab{font-size:12.5px;color:var(--dim)}
.seg{display:flex;flex:0 0 auto;border:1px solid var(--line2);border-radius:9px;overflow:hidden;background:var(--card)}
.seg button{flex:0 0 auto;padding:6px 10px;font-size:12.5px;color:var(--txt2);border-right:1px solid var(--line);white-space:nowrap}
.seg button:last-child{border-right:0}
.seg button.on{background:var(--acc);color:#fff;font-weight:600}
.act{border:1px solid var(--line2);border-radius:9px;padding:7px 13px;font-size:13px;background:var(--card);
  color:var(--txt2);box-shadow:var(--sh)}
.act:hover{color:var(--acc);border-color:var(--acc)}
.act.primary{background:var(--acc);color:#fff;border-color:var(--acc);font-weight:600}
.act.primary:hover{background:#1a52b8;color:#fff}
.act:disabled{opacity:.45;cursor:default}

section.sc{margin-bottom:clamp(22px,2.8vw,34px);scroll-margin-top:calc(var(--hh,64px) + 12px)}
#main section.sc{content-visibility:auto;contain-intrinsic-size:auto 1200px}
.sh{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap;padding:0 0 10px;
  border-bottom:1px solid var(--line);margin-bottom:16px}
.sh h2{margin:0;font-size:clamp(15.5px,2vw,18px);font-weight:700;color:var(--txt)}
.sh .gr{font-size:12px;color:var(--dim);border:1px solid var(--line);border-radius:20px;padding:2px 9px;background:var(--panel)}
.sh .ev{font-size:12px;color:var(--acc)}
.sh .endtag{display:inline-block;padding:2px 8px;border-radius:999px;background:#efe6df;color:#8a4a33;font-size:11.5px;font-weight:600;flex:0 0 auto}
.sh .ev a{text-decoration:underline;text-underline-offset:2px}
.sh .cnt{margin-left:auto;font-size:12.5px;color:var(--dim)}
.ghead{margin:2px 0 14px;padding-top:4px}
.ghead h1{margin:0;font-size:clamp(17px,2.4vw,21px);font-weight:700;letter-spacing:.2px}
.ghead .k{font-size:12.5px;color:var(--dim);margin-top:3px}
.ghead .d{font-size:12.5px;color:var(--txt2);margin-top:8px;line-height:1.75;max-width:820px;
  background:var(--line-bg);border:1px solid #e2d6f3;border-radius:9px;padding:9px 12px;
  max-width:100%;overflow-wrap:anywhere;word-break:break-word}
.ghead .d b{color:var(--line-c)}
.ghead .d a{color:var(--acc);font-weight:600;text-decoration:underline;text-underline-offset:2px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(var(--cw),1fr));
  gap:clamp(12px,1.7vw,18px) clamp(9px,1.3vw,14px)}
.card{position:relative;display:flex;flex-direction:column;min-width:0}
.th{position:relative;display:block;width:100%;padding:0;border:0;background:var(--card);
  border-radius:var(--r);overflow:hidden;aspect-ratio:225/319;box-shadow:var(--sh);cursor:zoom-in}
.th img{width:100%;height:100%;object-fit:cover;transition:transform .25s}
.card:hover .th img{transform:scale(1.03)}
#toc .gtog{flex:none;margin-left:auto;margin-right:6px;font-size:10.5px;line-height:1;padding:3px 7px;
  border:1px solid var(--line2);border-radius:999px;background:var(--card);color:var(--txt2);cursor:pointer}
#toc .gtog:hover{border-color:var(--acc);color:var(--acc)}
#toc .gtog.on{background:var(--acc);border-color:transparent;color:#fff}
.card{content-visibility:auto;contain-intrinsic-size:auto 300px}
.th .ph{width:100%;height:100%;display:flex;align-items:center;justify-content:center;color:var(--dim2);
  font-size:11.5px;background:repeating-linear-gradient(45deg,#efe9df,#efe9df 8px,#e6dfd3 8px,#e6dfd3 16px)}
.ctl{display:flex;flex-wrap:wrap;gap:2px;margin-top:7px}
.ctl:empty{display:none}
.ctl .chip{position:static}
.chip{font-size:9.5px;line-height:1.55;padding:0 5px;border-radius:5px;background:rgba(255,255,255,.93);
  border:1px solid var(--line2);color:var(--txt2);white-space:nowrap}
.chip.own{background:var(--acc);border-color:transparent;color:#fff;font-weight:600}
.chip.alt{border-style:dashed;border-color:#d9a441;color:var(--gold);background:rgba(251,241,221,.95)}
.chip.line{background:var(--line-c);border-color:transparent;color:#fff;font-weight:600}
.chip.off{background:#c0392b;border-color:transparent;color:#fff;font-weight:700}
.chip.set{background:#5b3a8e;color:#fff;border-color:#5b3a8e}
.chip.new{background:#e8f4f8;border-color:#a9d3e0;color:#175d78;font-weight:700}
.chip.unk{background:#f3e8ff;border-color:#c4a5e0;color:#5b2d82;font-weight:700}
.lsetnote{font-size:12.5px;line-height:1.7;color:#6b4c9a;background:#f6f1fb;border:1px dashed #c9b6e4;border-radius:8px;padding:8px 10px;margin-bottom:6px}
.chip.ev{background:#6a4bb8;border-color:transparent;color:#fff;font-weight:600}
.chip.lowd.hit{background:#1f7a4d;border-color:#166b41;color:#fff}
.chip.lowd{background:#e8f4ee;border-color:#b6ddc8;color:#1f7a4d;font-weight:700}
.tnote{font-size:12px;line-height:1.55;color:var(--dim);flex:1 1 320px;min-width:220px;max-width:640px}
.lgw{position:relative;margin-left:auto}
.lgb{border:1px solid var(--line2);background:var(--card);color:var(--txt2);border-radius:999px;
  padding:4px 11px;font-size:12px;cursor:pointer;font-family:inherit}
.lgb:hover{color:var(--txt);border-color:var(--line)}
.lgp{position:absolute;right:0;top:calc(100% + 7px);z-index:7;width:min(404px,92vw);
  background:var(--card);border:1px solid var(--line2);border-radius:13px;
  box-shadow:0 12px 34px rgba(0,0,0,.26);padding:12px 13px;max-height:72vh;overflow:auto;
  display:block;font-size:12px;color:var(--txt2)}
.lgp[hidden]{display:none}
.lgp b{display:block;margin:2px 0 4px;font-size:11px;color:var(--dim);font-weight:700;letter-spacing:.02em}
.lgp .lgr{display:flex;align-items:flex-start;gap:9px;margin:7px 0}
.lgp .lgr .chip{position:static;flex:0 0 auto;font-size:10px;white-space:nowrap}
.lgp .lgr u{flex:1 1 auto;min-width:0}
.lgp .lgsub{margin:12px 0 2px}
.lgp u{text-decoration:none;line-height:1.5}
.lgp .note{grid-column:1/-1;color:var(--dim);font-size:11px;line-height:1.6;
  border-top:1px solid var(--line);padding-top:8px;margin-top:3px}
.chip.low{background:#1f7a4d;border-color:transparent;color:#fff;font-weight:700}
.pr{display:flex;flex-wrap:wrap;gap:3px 7px;margin-top:3px;font-size:11.5px;color:var(--txt2);line-height:1.5}
.pr .pb{white-space:nowrap}
.pr .pb.off{color:#c0392b;font-weight:600}
.tools{display:flex;flex-direction:column;gap:8px}
.trow{display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px}
.tl{font-size:12.5px;color:var(--dim);flex:0 0 auto}
.tmore>summary{list-style:none;display:inline-flex;align-items:center;gap:6px;cursor:pointer;
  font-size:12.5px;color:var(--dim);user-select:none;flex:0 0 auto}
.tmore>summary::-webkit-details-marker{display:none}
.tmore>summary:after{content:"▾";font-size:10px;transition:transform .18s}
.tmore[open]>summary:after{transform:rotate(180deg)}
.tgrid{display:flex;flex-wrap:wrap;gap:9px 20px;padding-top:9px}
.tf{display:inline-flex;align-items:center;gap:8px}
.tf>span{font-size:12.5px;color:var(--dim);flex:0 0 auto}
.lbprice{margin-top:6px;font-size:13px;line-height:1.8;color:var(--txt2);border-top:1px dashed var(--line);padding-top:8px}
.lbalt{font-size:11.5px;color:var(--dim);margin:-2px 0 6px}
.lpg{display:grid;grid-template-columns:auto 1fr;gap:5px 14px;align-items:start}
.lpg .k{color:var(--txt);font-weight:600}
.lpg .r{display:flex;flex-wrap:wrap;align-items:baseline;gap:2px 9px}
.lpg .r i{font-style:normal;color:var(--dim);font-size:12px;min-width:32px}
.lpg .r i.nw{min-width:auto}
.lpg .r b{color:#c0392b;font-weight:600}
.lpg .r s{color:var(--dim2);text-decoration:line-through;font-size:12px}
.lpg .free{color:#1f7a4d;font-weight:600}
.pb.low{color:#1f7a4d}
.pb.low.hit{background:#e7f5ec;border-radius:5px;padding:0 4px;font-weight:700}
.lbprice b{color:#c0392b}
.lbprice .lp{color:#1f7a4d;font-weight:600}
.fav{position:absolute;right:4px;top:4px;width:28px;height:28px;border-radius:50%;
  background:rgba(255,255,255,.92);color:var(--dim);font-size:15px;line-height:1;display:flex;
  align-items:center;justify-content:center;box-shadow:var(--sh);opacity:.8;transition:.15s}
.fav:hover,.card:hover .fav,.fav.on{opacity:1}
.fav.on{color:var(--fav);background:#fff}
.selbox{position:absolute;left:5px;bottom:5px;width:24px;height:24px;border-radius:6px;
  border:2px solid #fff;background:rgba(30,39,51,.35);color:#fff;font-size:14px;display:flex;
  align-items:center;justify-content:center;box-shadow:var(--sh)}
.selbox.on{background:var(--acc);border-color:#fff}
.tt{display:block;margin-top:8px;font-size:var(--tf);line-height:1.45;font-weight:600;
  width:100%;text-align:left;padding:0;border:0;background:none;cursor:copy;
  display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;color:var(--txt)}
.tt:hover{color:var(--acc)}
.tz{margin-top:3px;font-size:calc(var(--tf) - 1.1px);color:var(--txt2);line-height:1.42;
  display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.rt{margin-top:4px;font-size:11.5px;color:var(--gold);font-weight:600}
.au{margin-top:2px;font-size:11.5px;color:var(--dim2);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.go{margin-top:5px;align-self:flex-start;font-size:11.5px;color:var(--acc);border:1px solid var(--acc-bg);
  background:var(--acc-bg);border-radius:6px;padding:2px 8px}
.go:hover{background:var(--acc);color:#fff;border-color:var(--acc)}
.more{display:block;width:100%;margin-top:16px;padding:10px;border:1px dashed var(--line2);
  border-radius:10px;color:var(--dim);font-size:13px;background:var(--panel)}
.more:hover{color:var(--acc);border-color:var(--acc);background:var(--card)}
.empty{padding:28px 0;color:var(--dim);font-size:13.5px}

#jump{position:fixed;right:clamp(10px,1.6vw,18px);bottom:clamp(12px,2vw,22px);
  display:flex;flex-direction:column;gap:8px;z-index:60}
#jump button{width:42px;height:42px;border-radius:50%;background:var(--card);border:1px solid var(--line2);
  color:var(--txt2);font-size:16px;display:flex;align-items:center;justify-content:center;
  box-shadow:0 4px 14px rgba(45,35,20,.16);opacity:0;pointer-events:none;transition:.2s}
#jump.show button{opacity:1;pointer-events:auto}
#jump button:hover{color:var(--acc);border-color:var(--acc)}

/* 灯箱 */
#lb{position:fixed;inset:0;z-index:90;display:none;background:rgba(28,22,14,.62);
  backdrop-filter:blur(3px);padding:clamp(10px,3vw,32px)}
#lb.on{display:flex;align-items:center;justify-content:center}
.lbcard{background:var(--card);border-radius:14px;max-width:min(920px,96vw);max-height:94vh;overflow:auto;
  display:flex;gap:clamp(12px,2.4vw,24px);padding:clamp(12px,2.4vw,22px);box-shadow:0 18px 60px rgba(0,0,0,.35)}
.lbcard img{width:clamp(180px,26vw,300px);height:auto;border-radius:10px;flex:none;box-shadow:var(--sh)}
.lbinfo{min-width:0;display:flex;flex-direction:column;gap:8px;font-size:14px}
.lbinfo h3{margin:0;font-size:clamp(15px,2vw,19px);font-weight:700;line-height:1.4;word-break:keep-all}
.lbinfo .zh{color:var(--txt2)}
.lbinfo .au{color:var(--dim);font-size:13px;white-space:normal}
.lbinfo .meta{font-size:12.5px;color:var(--dim)}
.lbbtns{display:flex;flex-wrap:wrap;gap:8px;margin-top:auto;padding-top:10px}
.lbclose{position:fixed;top:max(10px,env(safe-area-inset-top));right:10px;z-index:96;
  width:42px;height:42px;border-radius:50%;border:0;padding:0;
  background:rgba(22,17,10,.55);color:#fff;font-size:24px;line-height:42px;text-align:center;
  backdrop-filter:blur(4px);-webkit-backdrop-filter:blur(4px);cursor:pointer;touch-action:manipulation}
.lbclose:active{background:rgba(22,17,10,.78)}
@media (max-width:700px){.lbclose{width:46px;height:46px;font-size:26px;line-height:46px;right:12px}}

#toast{position:fixed;left:50%;bottom:26px;transform:translate(-50%,14px);z-index:120;
  background:#1e2733;color:#fff;font-size:13.5px;padding:9px 16px;border-radius:10px;opacity:0;
  transition:.22s;pointer-events:none;max-width:86vw}
#toast.on{opacity:1;transform:translate(-50%,0)}

footer{border-top:1px solid var(--line);padding:20px clamp(12px,2.4vw,24px) 34px;
  font-size:12px;color:var(--dim);line-height:1.85;background:var(--panel)}
footer b{color:var(--txt2)}
footer .contact{margin-top:14px;padding-top:12px;border-top:1px dashed var(--line);
  font-size:12.5px;color:var(--txt2);letter-spacing:.02em}
footer a.mail{color:var(--acc2);text-decoration:none;border-bottom:1px dashed currentColor}
footer a.mail:hover{color:var(--txt)}
.disc{margin-top:10px;padding:10px 12px;border:1px solid var(--line);border-radius:9px;
  background:var(--card);color:var(--dim);max-width:980px;font-size:11.5px}
.card{contain:layout paint}
.overlay{position:fixed;inset:0;background:rgba(28,22,14,.42);z-index:40;opacity:0;visibility:hidden;transition:opacity .18s,visibility .18s;will-change:opacity}

@media (max-width:1000px){
  header{backdrop-filter:none;background:#fbf9f5}
  .th img,.fav,.selbox{transition:none}
  .lb{backdrop-filter:none;background:rgba(24,18,12,.72)}
  #main section.sc{content-visibility:auto;contain-intrinsic-size:auto 900px}

  aside{position:fixed;left:0;top:0;bottom:0;height:100%;z-index:45;width:min(88vw,330px);
    transform:translateX(-102%);transition:transform .22s ease-out;padding-top:calc(var(--hh,72px) + 12px);
    box-shadow:2px 0 10px rgba(45,35,20,.10);will-change:transform;backface-visibility:hidden}
  body.toc-open aside{transform:none}
  body.toc-open .overlay{opacity:1;visibility:visible}
  body.toc-closed aside{display:none}
  .hbar{padding:10px clamp(10px,3vw,16px) 11px;flex-wrap:wrap}
  .brand{order:1}
  #q{order:3;flex:1 1 100%;width:100%;font-size:15px}
  .lbfcard{flex-direction:column}
  .lbcard{flex-direction:column;align-items:center;text-align:center}
  .lbinfo{align-items:center;text-align:center}
  .lbbtns{justify-content:center}
}
@media (max-width:620px){ .grid{gap:12px 8px} }
@media (max-width:760px){
  .hbar{row-gap:8px}
  .brand{flex:1 1 100%;order:2}
  #sitetitle{white-space:normal;overflow:visible;text-overflow:clip;line-height:1.28;
    font-size:15.5px;display:block}
  .brand span{white-space:normal;font-size:11px;line-height:1.35;margin-top:2px}
  #q{order:3}
}
@media (max-width:760px){
  .tools{gap:7px;min-width:0}
  .trow{gap:7px 10px;min-width:0;max-width:100%}
  .seg{flex-wrap:wrap;min-width:0}
  .lgw{margin-left:0}
  .tl{font-size:12px}
  .tgrid{gap:8px 14px}
  .tf>span{font-size:12px}
  .seg button{padding:5px 9px;font-size:12px}
}
@media (max-width:700px){ .toolbar .lab.sz,.toolbar .lab.st,.toolbar .lab.dl{display:none}
 .toolbar{gap:7px;row-gap:7px;padding:8px clamp(9px,2.4vw,12px);margin:0 0 10px}
 .toolbar .seg button{padding:6px 9px;font-size:12px}
 #boot{position:fixed;inset:0;z-index:9999;display:flex;flex-direction:column;align-items:center;
  justify-content:center;gap:10px;background:#fbf8f3;color:#4a4137}
#boot .bt{font-size:15px;font-weight:700;letter-spacing:.3px}
#boot .bs{font-size:12.5px;color:#9a8f80}
#boot.gone{opacity:0;pointer-events:none;transition:opacity .25s}
.toolbar .tg{flex-wrap:wrap;row-gap:4px} .toolbar .wname{flex:1 1 100%} .expname{width:100%;flex:1} .toolbar .lab{font-size:11.5px} #favview .toolbar .lab:last-of-type{display:none} }
/* v5 */
.ren{border:0;background:none;color:var(--dim2);font-size:12px;cursor:pointer;padding:0 0 0 6px;vertical-align:1px}
.ren:hover{color:var(--acc)}
#sitetitle{outline:none}
body.nozh .tz,body.nozh .lbz{display:none}
body.nogo .acts .go{display:none}
.rt{display:flex;gap:6px;align-items:center;flex-wrap:wrap}
.rt .rk{color:var(--line-c);font-size:11px;font-weight:600}
.gbar{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:2px 0 14px}
.gchip{border:1px solid var(--line2);background:var(--card);border-radius:999px;padding:5px 12px;font-size:12.5px;
  cursor:pointer;color:var(--txt2);display:inline-flex;gap:6px;align-items:center}
.gchip.on{background:var(--acc-bg);border-color:#bcd0f2;color:var(--acc);font-weight:600}
.gchip i{font-style:normal;color:var(--dim2);font-size:11px;font-weight:400}
.gchip.add{border-style:dashed;color:var(--dim)}
.gchip.act2{background:none;border-color:var(--line);font-size:12px;color:var(--dim)}
.acts{display:flex;gap:6px;align-items:center;margin-top:6px}
.acts .go{margin-top:0}
.mv{border:1px solid var(--line);background:var(--card);border-radius:7px;padding:3px 8px;font-size:11.5px;
  color:var(--txt2);cursor:pointer;white-space:nowrap}
.mv:hover{border-color:#bcd0f2;color:var(--acc)}
#gmenu{position:fixed;z-index:90;background:var(--card);border:1px solid var(--line);border-radius:10px;
  box-shadow:0 12px 30px rgba(30,40,60,.18);padding:6px;min-width:180px;display:none;max-height:62vh;overflow:auto}
#gmenu.on{display:block}
#gmenu button{display:block;width:100%;text-align:left;border:0;background:none;padding:8px 10px;font-size:13px;
  border-radius:7px;cursor:pointer;color:var(--txt)}
#gmenu button:hover{background:var(--bg)}
#gmenu .sep{height:1px;background:var(--line);margin:4px 2px}
.bk{display:flex;gap:7px;margin-top:9px}
.bk button{flex:1;font-size:11.5px;padding:5px 0;border:1px solid var(--line2);background:var(--card);
  border-radius:6px;cursor:pointer;color:var(--dim)}
.bk button:hover{color:var(--acc);border-color:#bcd0f2}
.sub2 .warn{color:#a97d5f;font-weight:500;font-size:10.5px}
.sec{content-visibility:auto;contain-intrinsic-size:auto 900px}
/* BZ_ANIM_START */
#bz{--ramp: repeating-linear-gradient(90deg,
      #ff2d6f 0%, #ff7a18 7.14%, #f0a200 14.28%, #22c55e 21.42%,
      #06b6d4 28.57%, #3b5bff 35.71%, #a855f7 42.85%, #ff2d6f 50%);

  --w: min(88vw, 140vh, 1320px);
  --u: calc(var(--w) / 1500);

  --t-badge: 1.32s;
  --t-title: 1.54s;
  --t-sub:   2.74s;

  --ink: #14110f;
  --paper: #ffffff;

  --hot-pink:#ff2d6f;
  --hot-cyan:#00d5ff;
  --hot-yellow:#ffd400;
  --hot-green:#00e07a;
  --hot-violet:#8b3dff;
  --plum:#3d0040;
    --mask-title: url("data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAxNTAwIDMzNSI+PHBhdGggZD0iTTE1Mi41IDMzMy4yQzE1Mi4wIDMzMS4yIDE1Mi4wIDMzMS4yIDE1NS4zIDMyOC42QzE1Ni41IDMyNy43IDE1Ny43IDMyNy4wIDE1OC4yIDMyNy4wQzE1OC42IDMyNy4wIDE1OS4wIDMyNi44IDE1OS4xIDMyNi42QzE1OS4yIDMyNi40IDE2MC4zIDMyNS40IDE2MS41IDMyNC41QzE2Mi43IDMyMy41IDE2NC40IDMyMi4xIDE2NS4yIDMyMS40QzE2Ni4wIDMyMC42IDE2Ny4wIDMyMC4wIDE2Ny40IDMyMC4wQzE2Ny45IDMyMC4wIDE2OS4yIDMxOS4yIDE3MC4yIDMxOC4yQzE3MS4zIDMxNy4yIDE3My4wIDMxNS44IDE3NC4wIDMxNS4xQzE3NS4wIDMxNC4zIDE3NS45IDMxMy42IDE3Ni4wIDMxMy41QzE3Ni4xIDMxMy40IDE3Ny41IDMxMi4yIDE3OS4wIDMxMS4wQzE4MC41IDMwOS44IDE4My4xIDMwNy4zIDE4NC45IDMwNS42QzE4Ni42IDMwMy45IDE4OC43IDMwMi4xIDE4OS41IDMwMS43QzE5MC4zIDMwMS4yIDE5MS4wIDMwMC40IDE5MS4wIDMwMC4wQzE5MS4wIDI5OS42IDE5Mi4yIDI5OC41IDE5My41IDI5Ny41QzE5NC45IDI5Ni41IDE5Ni4wIDI5NS41IDE5Ni4wIDI5NS4yQzE5Ni4wIDI5NC44IDE5Ni45IDI5My45IDE5OC4wIDI5My4yQzE5OS4xIDI5Mi40IDIwMC4wIDI5MS41IDIwMC4wIDI5MS4xQzIwMC4wIDI5MC44IDIwMC43IDI5MC4wIDIwMS41IDI4OS40QzIwMi4zIDI4OC44IDIwMy4wIDI4OC4xIDIwMy4wIDI4Ny45QzIwMy4wIDI4Ny43IDIwNC4xIDI4Ni4zIDIwNS41IDI4NS4wQzIwNi45IDI4My42IDIwOC4wIDI4Mi4yIDIwOC4wIDI4Mi4wQzIwOC4wIDI4MS44IDIwOC43IDI4MS4xIDIwOS41IDI4MC41QzIxMC4zIDI3OS45IDIxMS4wIDI3OS4xIDIxMS4wIDI3OC43QzIxMS4wIDI3OC4zIDIxMS4yIDI3OC4wIDIxMS41IDI3OC4wQzIxMS44IDI3OC4wIDIxMi4wIDI3Ny43IDIxMi4wIDI3Ny4zQzIxMi4wIDI3Ni45IDIxMi40IDI3Ni4zIDIxMy4wIDI3Ni4wQzIxMy42IDI3NS43IDIxNC4wIDI3NS4xIDIxNC4wIDI3NC43QzIxNC4wIDI3NC4zIDIxNC4yIDI3NC4wIDIxNC41IDI3NC4wQzIxNC44IDI3NC4wIDIxNS4wIDI3My43IDIxNS4wIDI3My40QzIxNS4wIDI3My4wIDIxNS40IDI3Mi40IDIxNS45IDI3MS45QzIxNy4yIDI3MC42IDIxOC4wIDI2OS42IDIxOC4wIDI2OS4wQzIxOC4wIDI2OC44IDIxOC43IDI2OC4wIDIxOS41IDI2Ny40QzIyMC4zIDI2Ni44IDIyMS4wIDI2Ni4wIDIyMS4wIDI2NS43QzIyMS4wIDI2NS4zIDIyMS4yIDI2NS4wIDIyMS41IDI2NS4wQzIyMS43IDI2NS4wIDIyMi4xIDI2NC4zIDIyMi40IDI2My41QzIyMi43IDI2Mi43IDIyMy4yIDI2Mi4wIDIyMy41IDI2Mi4wQzIyMy44IDI2Mi4wIDIyNC4wIDI2MS42IDIyNC4wIDI2MS4wQzIyNC4wIDI2MC40IDIyNC4yIDI2MC4wIDIyNC41IDI2MC4wQzIyNC44IDI2MC4wIDIyNS4zIDI1OS4zIDIyNS42IDI1OC41QzIyNS45IDI1Ny43IDIyNi4zIDI1Ny4wIDIyNi41IDI1Ny4wQzIyNi44IDI1Ny4wIDIyNy4wIDI1Ni43IDIyNy4wIDI1Ni40QzIyNy4wIDI1Ni4wIDIyNy43IDI1NS4wIDIyOC41IDI1NC4xQzIyOS4zIDI1My4yIDIzMC4wIDI1Mi4wIDIzMC4wIDI1MS41QzIzMC4wIDI1MS4wIDIzMC40IDI1MC4zIDIzMS4wIDI1MC4wQzIzMS42IDI0OS43IDIzMi4wIDI0OS4wIDIzMi4wIDI0OC4yQzIzMi4wIDI0Ny42IDIzMi4yIDI0Ny4wIDIzMi41IDI0Ny4wQzIzMi44IDI0Ny4wIDIzMy4zIDI0Ni4zIDIzMy42IDI0NS41QzIzMy45IDI0NC43IDIzNC4zIDI0NC4wIDIzNC41IDI0NC4wQzIzNC44IDI0NC4wIDIzNS4wIDI0My41IDIzNS4wIDI0My4wQzIzNS4wIDI0Mi40IDIzNS40IDI0MS42IDIzNi4wIDI0MS4xQzIzNi42IDI0MC43IDIzNy4wIDIzOS43IDIzNy4wIDIzOC45QzIzNy4wIDIzOC4wIDIzNy40IDIzNy4zIDIzOC4wIDIzNy4wQzIzOC42IDIzNi43IDIzOS4wIDIzNi4wIDIzOS4wIDIzNS4xQzIzOS4wIDIzNC4zIDIzOS40IDIzMy4yIDI0MC4wIDIzMi44QzI0MC41IDIzMi4zIDI0MS4wIDIzMS41IDI0MS4wIDIzMS4xQzI0MS4wIDIzMC43IDI0MS4zIDIzMC4xIDI0MS43IDIyOS43QzI0Mi4yIDIyOS4zIDI0Mi42IDIyOC4xIDI0Mi44IDIyNy4wQzI0My4wIDIyNS45IDI0My40IDIyNC45IDI0My44IDIyNC44QzI0NC4xIDIyNC43IDI0NC42IDIyMy43IDI0NC44IDIyMi43QzI0NS4wIDIyMS42IDI0NS42IDIyMC4yIDI0Ni4xIDIxOS42QzI0Ni42IDIxOC45IDI0Ny4wIDIxNy43IDI0Ny4wIDIxNi45QzI0Ny4wIDIxNi4xIDI0Ny40IDIxNS4xIDI0Ny45IDIxNC42QzI0OC40IDIxNC4xIDI0OS4xIDIxMi40IDI0OS41IDIxMC45QzI0OS45IDIwOS4zIDI1MC4zIDIwOC4wIDI1MC41IDIwOC4wQzI1MS4wIDIwOC4wIDI1MS44IDIwNS42IDI1Mi4yIDIwMi45QzI1Mi40IDIwMS45IDI1Mi44IDIwMC43IDI1My4yIDIwMC40QzI1My41IDIwMC4wIDI1NC4wIDE5OC44IDI1NC40IDE5Ny44QzI1NS42IDE5My41IDI1Ni4wIDE5MS42IDI1Ni4wIDE5MC42QzI1Ni4wIDE5MC4wIDI1Ni40IDE4OS4zIDI1Ni45IDE4OS4wQzI1Ny41IDE4OC43IDI1OC4wIDE4Ny44IDI1OC4yIDE4Ni42QzI1OC4zIDE4NS42IDI1OC42IDE4My44IDI1OC45IDE4Mi44QzI1OS40IDE4MC42IDI2MC40IDE3Ni4zIDI2MS4wIDE3My40QzI2MS4yIDE3Mi4zIDI2MS43IDE3MS4yIDI2Mi4xIDE3MC45QzI2Mi42IDE3MC41IDI2My4wIDE2OS42IDI2My4yIDE2OC44QzI2My4zIDE2Ny45IDI2My43IDE2Ni4zIDI2My45IDE2NS4yQzI2NC4yIDE2NC4yIDI2NC43IDE2Mi4wIDI2NS4wIDE2MC41QzI2NS44IDE1Ni44IDI2Ni42IDE1My41IDI2Ny44IDE0OC4zTDI2OC4xIDE0Ni45TDI1OS43IDE0Ny4yQzI0OS44IDE0Ny41IDI0Mi4zIDE0OC40IDIzNS41IDE1MC4wQzIzNC4zIDE1MC4zIDIzMi40IDE1MC43IDIzMS40IDE1MC44QzIzMC4zIDE1MS4wIDIyOS40IDE1MS4zIDIyOS4yIDE1MS42QzIyOS4xIDE1MS44IDIyOC41IDE1Mi4wIDIyNy45IDE1Mi4wQzIyNi44IDE1Mi4wIDIyMy44IDE1Mi44IDIyMi40IDE1My42QzIyMS45IDE1My44IDIyMS4xIDE1NC4wIDIyMC41IDE1NC4wQzIyMC4wIDE1NC4wIDIxOS40IDE1NC4yIDIxOS4zIDE1NC40QzIxOS4yIDE1NC42IDIxNy45IDE1NS4xIDIxNi41IDE1NS41QzIxNS4xIDE1NS45IDIxMy44IDE1Ni40IDIxMy43IDE1Ni42QzIxMy4xIDE1Ny42IDIxMi4xIDE1Ni44IDIxMS44IDE1NS4yQzIxMS4xIDE1MS41IDIwOC40IDE0OC41IDIwMy44IDE0Ni4yQzIwMi43IDE0NS43IDIwMS4xIDE0NC43IDIwMC4zIDE0NC4xQzE5OS42IDE0My41IDE5OC40IDE0My4wIDE5Ny44IDE0My4wQzE5Ny4xIDE0My4wIDE5Ni41IDE0Mi41IDE5Ni4xIDE0MS43QzE5NS40IDE0MC4yIDE5NS41IDE0MC4xIDIwMC4wIDEzOS44QzIwMS44IDEzOS43IDIwNC4zIDEzOS4zIDIwNS42IDEzOS4wQzIwOC41IDEzOC40IDIxMS4zIDEzNy44IDIxNS4yIDEzNy4wQzIxOC4xIDEzNi40IDIxOS43IDEzNi4yIDIyOS4wIDEzNS4wQzIzNC41IDEzNC4yIDI1OC43IDEzMy45IDI2My4wIDEzNC41QzI2NC44IDEzNC44IDI2OC4xIDEzNS4yIDI3MC4yIDEzNS41QzI3NS44IDEzNi4zIDI4MC42IDEzNy4zIDI4NS4yIDEzOC43QzI4Ny40IDEzOS40IDI5MC4xIDE0MC4wIDI5MS4xIDE0MC4wQzI5Mi4xIDE0MC4wIDI5My4xIDE0MC4yIDI5My4yIDE0MC40QzI5My40IDE0MC43IDI5NC44IDE0MS40IDI5Ni40IDE0Mi4wQzI5OS40IDE0My4yIDMwMi45IDE0NS40IDMwNS4wIDE0Ny40QzMwNi4yIDE0OC42IDMwOC4yIDE0OS43IDMxNy41IDE1NC42QzMyOS45IDE2MS4xIDMzMi43IDE2Mi4yIDM0My41IDE2NC41QzM0Ni4zIDE2NS4xIDM2MS4wIDE2NC45IDM2NS40IDE2NC4yQzM2Ny4wIDE2NC4wIDM2Ny41IDE2NC4wIDM2Ny4zIDE2NC40QzM2Ny4xIDE2NC43IDM2Ni40IDE2NS4wIDM2NS44IDE2NS4wQzM2NS4xIDE2NS4wIDM2NC40IDE2NS4yIDM2NC4zIDE2NS40QzM2NC4xIDE2NS43IDM2My4zIDE2Ni4wIDM2Mi40IDE2Ni4yQzM2MS41IDE2Ni40IDM1OS43IDE2Ni43IDM1OC41IDE2Ny4wQzM0OS4zIDE2OS4yIDMzNC42IDE2OS41IDMyNy4yIDE2Ny41QzMyNi40IDE2Ny4zIDMyNC40IDE2Ni44IDMyMi44IDE2Ni41QzMxOC4yIDE2NS41IDMxMC44IDE2Mi4zIDMwNi40IDE1OS41QzMwNC4yIDE1OC4xIDMwMC41IDE1NS45IDI5OC4xIDE1NC43TDI5My44IDE1Mi41TDI5Mi45IDE1My42QzI5Mi40IDE1NC4xIDI5Mi4wIDE1NS4yIDI5Mi4wIDE1Ni4wQzI5Mi4wIDE1Ni43IDI5MS42IDE1Ny45IDI5MS4xIDE1OC42QzI5MC42IDE1OS4yIDI4OS45IDE2MS4xIDI4OS41IDE2Mi44QzI4OS4yIDE2NC40IDI4OC43IDE2Ni4zIDI4OC41IDE2Ny4wQzI4OC4zIDE2Ny43IDI4Ny45IDE2OS40IDI4Ny42IDE3MC45QzI4Ni4yIDE3Ny4xIDI4NS43IDE3OC44IDI4NS4yIDE3OS4xQzI4NC44IDE3OS40IDI4NC40IDE4MC40IDI4NC4yIDE4MS40QzI4NC4xIDE4Mi40IDI4My43IDE4My44IDI4My41IDE4NC41QzI4My4zIDE4NS4yIDI4Mi44IDE4Ny4xIDI4Mi41IDE4OC44QzI4Mi4xIDE5MC40IDI4MS41IDE5Mi4wIDI4MS4yIDE5Mi4yQzI4MC44IDE5Mi41IDI4MC4zIDE5My44IDI4MC4xIDE5NS4wQzI3OS44IDE5Ni4yIDI3OS41IDE5Ny42IDI3OS40IDE5OC4wQzI3OS4zIDE5OC43IDI4Mi44IDE5OC44IDMwOC45IDE5OC45TDMzOC42IDE5OS4wTDM0MC43IDE5Ny40QzM0MS44IDE5Ni41IDM0My4xIDE5NS41IDM0My40IDE5NS4xQzM0My44IDE5NC44IDM0NC45IDE5My45IDM0NS45IDE5My4xQzM0Ni45IDE5Mi40IDM0OC4xIDE5MS40IDM0OC41IDE5MS4wQzM0OC45IDE5MC42IDM1MC4xIDE4OS42IDM1MS4xIDE4OC45QzM1Mi4xIDE4OC4xIDM1My4zIDE4Ny4xIDM1My43IDE4Ni43QzM1NC42IDE4NS44IDM1NC43IDE4NS45IDM1Ni44IDE4OC45QzM1Ny4zIDE4OS41IDM1Ny44IDE5MC4wIDM1OC4xIDE5MC4wQzM1OC43IDE5MC4wIDM1OS4zIDE5MC42IDM2MS41IDE5My42QzM2Mi41IDE5NC45IDM2My41IDE5Ni4wIDM2My44IDE5Ni4wQzM2NC4xIDE5Ni4wIDM2NS4wIDE5Ni44IDM2NS44IDE5Ny45QzM2Ni41IDE5OC45IDM2OC40IDIwMC45IDM2OS44IDIwMi4zQzM3MS4zIDIwMy44IDM3Mi41IDIwNS4xIDM3Mi41IDIwNS40QzM3Mi41IDIwNS45IDM2OC43IDIwOC4wIDM2Ny43IDIwOC4wQzM2Ny4zIDIwOC4wIDM2Ny4wIDIwOC4yIDM2Ny4wIDIwOC41QzM2Ny4wIDIwOC44IDM2NS45IDIwOS4wIDM2NC41IDIwOS4wTDM2Mi4wIDIwOS4wTDM2MS41IDIxMS4xQzM2MS4yIDIxMi4zIDM2MC43IDIxNC4xIDM2MC40IDIxNS4xQzM2MC4yIDIxNi4yIDM1OS44IDIxNy4wIDM1OS41IDIxNy4wQzM1OS4zIDIxNy4wIDM1OC45IDIxOC4xIDM1OC41IDIxOS40QzM1OC4yIDIyMC43IDM1Ny43IDIyMi42IDM1Ny41IDIyMy42QzM1Ny4yIDIyNC42IDM1Ny4wIDIyNS44IDM1Ny4wIDIyNi40QzM1Ny4wIDIyNy4wIDM1Ni42IDIyNy45IDM1Ni4wIDIyOC41QzM1NS40IDIyOS4xIDM1NS4wIDIyOS45IDM1NS4wIDIzMC41QzM1NS4wIDIzMS4wIDM1NC44IDIzMi4wIDM1NC41IDIzMi42QzM1NC4zIDIzMy4yIDM1My44IDIzNS4xIDM1My40IDIzNi44QzM1My4xIDIzOC40IDM1Mi41IDI0MC4wIDM1Mi4yIDI0MC4yQzM1MS42IDI0MC43IDM1MS4xIDI0Mi4zIDM1MC4yIDI0Ny4yQzM1MC4wIDI0OC4wIDM0OS40IDI0OS4xIDM0OC45IDI0OS42QzM0OC40IDI1MC4xIDM0OC4wIDI1MC45IDM0OC4wIDI1MS41QzM0OC4wIDI1Mi45IDM0Ni45IDI1Ny4wIDM0Ni40IDI1Ny4wQzM0Ni4wIDI1Ny4wIDM0NS4wIDI1OS45IDM0NS4wIDI2MS4zQzM0NS4wIDI2Mi4wIDM0NC42IDI2Mi45IDM0NC4xIDI2My40QzM0My42IDI2My45IDM0Mi45IDI2NS42IDM0Mi41IDI2Ny4xQzM0Mi4xIDI2OC43IDM0MS43IDI3MC4wIDM0MS41IDI3MC4wQzM0MS4wIDI3MC4wIDM0MC4wIDI3Mi45IDM0MC4wIDI3NC4zQzM0MC4wIDI3NS4wIDMzOS42IDI3NS43IDMzOS4wIDI3Ni4wQzMzOC4zIDI3Ni40IDMzOC4wIDI3Ny4wIDMzOC4wIDI3OC4yQzMzOC4wIDI3OS4yIDMzNy42IDI4MC4yIDMzNy4wIDI4MC44QzMzNi40IDI4MS4yIDMzNi4wIDI4Mi4zIDMzNi4wIDI4My4xQzMzNi4wIDI4NC4wIDMzNS42IDI4NC43IDMzNS4wIDI4NS4wQzMzNC40IDI4NS4zIDMzNC4wIDI4Ni4wIDMzNC4wIDI4Ny4wQzMzNC4wIDI4Ny43IDMzMy42IDI4OC45IDMzMy4wIDI4OS42QzMzMi40IDI5MC4zIDMzMi4wIDI5MS4yIDMzMi4wIDI5MS42QzMzMi4wIDI5Mi4wIDMzMS42IDI5Mi44IDMzMS4wIDI5My4yQzMzMC40IDI5My44IDMzMC4wIDI5NC44IDMzMC4wIDI5NS42QzMzMC4wIDI5Ni40IDMyOS44IDI5Ny4wIDMyOS41IDI5Ny4wQzMyOS4yIDI5Ny4wIDMyOC43IDI5Ny42IDMyOC40IDI5OC40QzMyOC4wIDI5OS4xIDMyNy42IDI5OS45IDMyNy41IDMwMC4wQzMyNy40IDMwMC4xIDMyNy4wIDMwMC44IDMyNi42IDMwMS41QzMyNS44IDMwMy4xIDMyNC45IDMwNC41IDMyNC4xIDMwNS40QzMyMy44IDMwNS44IDMyMy41IDMwNi40IDMyMy41IDMwNi44QzMyMy41IDMwNy4yIDMyMy4yIDMwNy43IDMyMi44IDMwNy44QzMyMi4zIDMwOC4wIDMyMi4wIDMwOC40IDMyMi4wIDMwOC44QzMyMi4wIDMwOS4yIDMyMS4zIDMxMC4yIDMyMC41IDMxMS4wQzMxOS43IDMxMS44IDMxOS4wIDMxMi44IDMxOS4wIDMxMy4xQzMxOS4wIDMxMy41IDMxOC40IDMxNC4xIDMxNy44IDMxNC41QzMxNy4xIDMxNC45IDMxNi41IDMxNS4zIDMxNi41IDMxNS42QzMxNi41IDMxNi4xIDMxNC40IDMxOC4xIDMxMi4xIDMxOS44QzMxMS4xIDMyMC42IDMwOS42IDMyMS45IDMwOC44IDMyMi42QzMwOC4wIDMyMy40IDMwNy4xIDMyNC4wIDMwNi43IDMyNC4wQzMwNi4zIDMyNC4wIDMwNS4yIDMyNC40IDMwNC4yIDMyNS4wQzMwMy4zIDMyNS42IDMwMi4xIDMyNi4wIDMwMS43IDMyNi4wQzMwMS4zIDMyNi4wIDMwMS4wIDMyNi4yIDMwMS4wIDMyNi41QzMwMS4wIDMyNi44IDMwMC43IDMyNy4wIDMwMC4yIDMyNy4wQzI5OS44IDMyNy4wIDI5OS4xIDMyNy4yIDI5OC42IDMyNy40QzI5Ny4xIDMyOC4yIDI5NC4yIDMyOS4wIDI5Mi45IDMyOS4wQzI5Mi4xIDMyOS4wIDI5MS40IDMyOS4yIDI5MS4yIDMyOS41QzI5MS4xIDMyOS44IDI4OS42IDMzMC4wIDI4OC4wIDMzMC4wQzI4Ni4zIDMzMC4wIDI4NS4wIDMzMC4yIDI4NS4wIDMzMC41QzI4NS4wIDMzMC44IDI4My4yIDMzMS4wIDI4MC41IDMzMS4wQzI3NS44IDMzMS4wIDI3NS43IDMzMC45IDI3Ni41IDMyOC44QzI3Ni45IDMyNy42IDI3Ny4xIDMyNS45IDI3Ny4wIDMyMy4yQzI3Ni44IDMxOS4zIDI3NC4zIDMxNC4wIDI3Mi42IDMxNC4wQzI3Mi4zIDMxNC4wIDI3Mi4wIDMxMy44IDI3Mi4wIDMxMy41QzI3Mi4wIDMxMy4yIDI3MS42IDMxMy4wIDI3MS4wIDMxMy4wQzI3MC40IDMxMy4wIDI3MC4wIDMxMi44IDI3MC4wIDMxMi42QzI3MC4wIDMxMi40IDI2OS4zIDMxMS45IDI2OC40IDMxMS42QzI2Ny41IDMxMS4yIDI2Ni40IDMxMC43IDI2NS45IDMxMC41QzI2NS40IDMxMC4yIDI2NC42IDMxMC4wIDI2NC4wIDMxMC4wQzI2My41IDMxMC4wIDI2Mi45IDMwOS44IDI2Mi44IDMwOS41QzI2Mi42IDMwOS4yIDI2MS45IDMwOS4wIDI2MS4yIDMwOS4wQzI2MC41IDMwOS4wIDI2MC4wIDMwOC44IDI2MC4wIDMwOC41QzI2MC4wIDMwOC4yIDI1OS4yIDMwOC4wIDI1OC4zIDMwOC4wQzI1Ny4zIDMwOC4wIDI1Ni40IDMwNy44IDI1Ni4yIDMwNy41QzI1Ni4xIDMwNy4yIDI1NS4xIDMwNy4wIDI1NC4wIDMwNy4wQzI1Mi45IDMwNy4wIDI1MS45IDMwNi44IDI1MS44IDMwNi41QzI1MS42IDMwNi4yIDI1MC43IDMwNi4wIDI0OS43IDMwNi4wQzI0Ny45IDMwNi4wIDI0Ny41IDMwNC45IDI0OC4zIDMwMi44QzI0OC43IDMwMS45IDI1My43IDMwMS42IDI1NC4yIDMwMi41QzI1NC40IDMwMi44IDI1Ni44IDMwMy4wIDI1OS44IDMwMy4wQzI2Mi43IDMwMy4wIDI2NS4xIDMwMy4yIDI2NS4yIDMwMy41QzI2NS40IDMwMy44IDI2OC4yIDMwNC4wIDI3MS44IDMwNC4wQzI3NS42IDMwNC4wIDI3OC4wIDMwNC4yIDI3OC4wIDMwNC41QzI3OC4wIDMwNC44IDI4MS4wIDMwNS4wIDI4Ni4wIDMwNS4wQzI5MS4wIDMwNS4wIDI5NC4wIDMwNC44IDI5NC4wIDMwNC41QzI5NC4wIDMwNC4yIDI5NC4zIDMwNC4wIDI5NC43IDMwNC4wQzI5Ni45IDMwNC4wIDMwNS4wIDI5Ny42IDMwNS4wIDI5NS44QzMwNS4wIDI5NS40IDMwNS4yIDI5NS4wIDMwNS41IDI5NS4wQzMwNS44IDI5NS4wIDMwNi4zIDI5NC4zIDMwNi42IDI5My41QzMwNi45IDI5Mi43IDMwNy4zIDI5Mi4wIDMwNy41IDI5Mi4wQzMwNy44IDI5Mi4wIDMwOC4wIDI5MS41IDMwOC4wIDI5MS4wQzMwOC4wIDI5MC40IDMwOC40IDI4OS42IDMwOS4wIDI4OS4xQzMwOS42IDI4OC43IDMxMC4wIDI4Ny44IDMxMC4wIDI4Ny4yQzMxMC4wIDI4Ni42IDMxMC4zIDI4Ni4wIDMxMC43IDI4NS44QzMxMS4xIDI4NS43IDMxMS42IDI4NC44IDMxMS44IDI4My45QzMxMi4wIDI4My4wIDMxMi40IDI4Mi4wIDMxMi44IDI4MS44QzMxMy4yIDI4MS41IDMxMy43IDI4MC40IDMxMy44IDI3OS4zQzMxNC4wIDI3OC4yIDMxNC42IDI3Ni45IDMxNS4xIDI3Ni40QzMxNS42IDI3NS45IDMxNi4wIDI3NC45IDMxNi4wIDI3NC4xQzMxNi4wIDI3My4zIDMxNi40IDI3Mi4zIDMxNy4wIDI3MS45QzMxNy42IDI3MS40IDMxOC4wIDI3MC40IDMxOC4wIDI2OS41QzMxOC4wIDI2OC42IDMxOC40IDI2Ny42IDMxOS4wIDI2Ny4xQzMxOS42IDI2Ni43IDMyMC4wIDI2NS44IDMyMC4wIDI2NS4yQzMyMC4wIDI2NC4xIDMyMC45IDI2MS41IDMyMS41IDI2MS4wQzMyMi4wIDI2MC42IDMyMy4wIDI1Ny40IDMyMy4wIDI1Ni4yQzMyMy4wIDI1NS41IDMyMy40IDI1NC42IDMyNC4wIDI1NC4xQzMyNC42IDI1My43IDMyNS4wIDI1Mi44IDMyNS4wIDI1Mi4zQzMyNS4xIDI1MC40IDMyNi4zIDI0Ni40IDMyNy4wIDI0Ni4wQzMyNy42IDI0NS42IDMyOC4xIDI0My43IDMyOC44IDIzOS40QzMyOS4wIDIzOC4zIDMyOS41IDIzNy4zIDMzMC4xIDIzNy4wQzMzMC42IDIzNi43IDMzMS4wIDIzNS45IDMzMS4wIDIzNS4xQzMzMS4wIDIzNC40IDMzMS4yIDIzMy4xIDMzMS41IDIzMi4zQzMzMS43IDIzMS40IDMzMi4yIDIyOS43IDMzMi41IDIyOC40QzMzMi45IDIyNy4xIDMzMy4zIDIyNi4wIDMzMy41IDIyNi4wQzMzMy45IDIyNi4wIDMzNC4zIDIyNC40IDMzNS41IDIxOS4yQzMzNi40IDIxNS4zIDMzNy4xIDIxMy4wIDMzNy41IDIxMy4wQzMzNy45IDIxMy4wIDMzOC45IDIwOS42IDMzOS4xIDIwNy41TDMzOS4yIDIwNi4yTDMwNy41IDIwNi4xQzI3NC4xIDIwNi4wIDI3NS4wIDIwNS45IDI3NS4wIDIwOC4yQzI3NS4wIDIwOC43IDI3NC42IDIwOS43IDI3NC4wIDIxMC40QzI3My40IDIxMS4xIDI3My4wIDIxMi4zIDI3My4wIDIxMy4xQzI3My4wIDIxMy45IDI3Mi42IDIxNS4wIDI3Mi4wIDIxNS41QzI3MS40IDIxNi4xIDI3MS4wIDIxNi45IDI3MS4wIDIxNy40QzI3MS4wIDIxNy45IDI3MC42IDIxOC45IDI3MC4xIDIxOS42QzI2OS42IDIyMC4yIDI2OS4wIDIyMS42IDI2OC44IDIyMi43QzI2OC42IDIyMy43IDI2OC4xIDIyNC43IDI2Ny43IDIyNC44QzI2Ny4zIDIyNS4wIDI2Ny4wIDIyNS42IDI2Ny4wIDIyNi4zQzI2Ny4wIDIyNy4wIDI2Ni42IDIyNy43IDI2Ni4wIDIyOC4wQzI2NS40IDIyOC4zIDI2NS4wIDIyOS4wIDI2NS4wIDIyOS45QzI2NS4wIDIzMC43IDI2NC42IDIzMS43IDI2NC4wIDIzMi4xQzI2My40IDIzMi42IDI2My4wIDIzMy40IDI2My4wIDIzNC4wQzI2My4wIDIzNC41IDI2Mi44IDIzNS4wIDI2Mi41IDIzNS4wQzI2Mi4zIDIzNS4wIDI2MS45IDIzNS43IDI2MS42IDIzNi41QzI2MS4zIDIzNy4zIDI2MC44IDIzOC4wIDI2MC41IDIzOC4wQzI2MC4yIDIzOC4wIDI2MC4wIDIzOC41IDI2MC4wIDIzOS4yQzI2MC4wIDIzOS44IDI1OS42IDI0MC45IDI1OS4wIDI0MS42QzI1OC40IDI0Mi4zIDI1OC4wIDI0My4yIDI1OC4wIDI0My41QzI1OC4wIDI0My44IDI1Ny44IDI0NC4wIDI1Ny41IDI0NC4wQzI1Ny4zIDI0NC4wIDI1Ni45IDI0NC43IDI1Ni42IDI0NS41QzI1Ni4zIDI0Ni4zIDI1NS44IDI0Ny4wIDI1NS41IDI0Ny4wQzI1NS4yIDI0Ny4wIDI1NS4wIDI0Ny4zIDI1NS4wIDI0Ny44QzI1NS4wIDI0OC4yIDI1NC42IDI0OS4wIDI1NC4wIDI0OS41QzI1My40IDI1MC4xIDI1My4wIDI1MC44IDI1My4wIDI1MS4zQzI1My4wIDI1MS43IDI1Mi44IDI1Mi4wIDI1Mi41IDI1Mi4wQzI1Mi4yIDI1Mi4wIDI1Mi4wIDI1Mi4zIDI1Mi4wIDI1Mi42QzI1Mi4wIDI1My4wIDI1MS42IDI1My42IDI1MS4xIDI1NC4xQzI0OS43IDI1NS41IDI0OS4yIDI1Ni4yIDI0OC44IDI1Ny42QzI0OC43IDI1OC4yIDI0OC4wIDI1OS4xIDI0Ny4zIDI1OS41QzI0Ni42IDI1OS45IDI0Ni4wIDI2MC41IDI0Ni4wIDI2MC45QzI0Ni4wIDI2MS4yIDI0NS4zIDI2Mi4yIDI0NC41IDI2My4wQzI0My43IDI2My44IDI0My4wIDI2NC43IDI0My4wIDI2NS4wQzI0My4wIDI2NS4yIDI0Mi4zIDI2Ni4yIDI0MS41IDI2Ny4xQzI0MC43IDI2OC4wIDI0MC4wIDI2OC45IDI0MC4wIDI2OS4xQzI0MC4wIDI2OS4zIDIzOS4xIDI3MC4zIDIzOC4wIDI3MS40QzIzNi45IDI3Mi42IDIzNi4wIDI3My44IDIzNi4wIDI3NC4xQzIzNi4wIDI3NC41IDIzNS4zIDI3NS4yIDIzNC41IDI3NS43QzIzMy43IDI3Ni4yIDIzMy4wIDI3Ni44IDIzMy4wIDI3Ny4yQzIzMy4wIDI3Ny41IDIzMi40IDI3OC4yIDIzMS43IDI3OC44QzIzMC4yIDI3OS45IDIyOS44IDI4MC4yIDIyOC4wIDI4Mi41QzIyNy4zIDI4My40IDIyNi4zIDI4NC41IDIyNS44IDI4NC45QzIyNS4zIDI4NS40IDIyMy41IDI4Ny4xIDIyMS44IDI4OC44QzIyMC4xIDI5MC40IDIxNy43IDI5Mi42IDIxNi41IDI5My41QzIxNS4zIDI5NC40IDIxMy4wIDI5Ni41IDIxMS40IDI5OC4xQzIwOS45IDI5OS43IDIwOC4zIDMwMS4wIDIwOC4wIDMwMS4wQzIwNy4zIDMwMS4wIDIwNS40IDMwMi40IDIwMy4wIDMwNC41QzIwMi4zIDMwNS4xIDIwMS4wIDMwNi4yIDIwMC4wIDMwNi45QzE5OS4wIDMwNy43IDE5Ny42IDMwOC45IDE5Ni44IDMwOS42QzE5NS45IDMxMC40IDE5NC45IDMxMS4wIDE5NC41IDMxMS4wQzE5NC4xIDMxMS4wIDE5Mi43IDMxMS45IDE5MS41IDMxMy4wQzE5MC4zIDMxNC4xIDE4OC45IDMxNS4wIDE4OC41IDMxNS4wQzE4OC4xIDMxNS4wIDE4Ny4wIDMxNS43IDE4Ni4yIDMxNi41QzE4NS4zIDMxNy4zIDE4NC4zIDMxOC4wIDE4My45IDMxOC4wQzE4My41IDMxOC4wIDE4Mi41IDMxOC43IDE4MS41IDMxOS41QzE4MC42IDMyMC4zIDE3OS40IDMyMS4wIDE3OS4wIDMyMS4wQzE3OC42IDMyMS4wIDE3Ny45IDMyMS40IDE3Ny41IDMyMi4wQzE3Ny4xIDMyMi42IDE3Ni41IDMyMy4wIDE3Ni4xIDMyMy4wQzE3NS43IDMyMy4wIDE3NC44IDMyMy40IDE3NC4xIDMyMy45QzE3My4zIDMyNC40IDE3Mi4xIDMyNS4xIDE3MS40IDMyNS41QzE3MC42IDMyNS45IDE3MC4wIDMyNi40IDE3MC4wIDMyNi42QzE3MC4wIDMyNi44IDE2OS42IDMyNy4wIDE2OS4wIDMyNy4wQzE2OC41IDMyNy4wIDE2Ny45IDMyNy4yIDE2Ny43IDMyNy41QzE2Ny40IDMyOC4xIDE2My41IDMzMC4wIDE2Mi43IDMzMC4wQzE2Mi4zIDMzMC4wIDE2Mi4wIDMzMC4yIDE2Mi4wIDMzMC40QzE2Mi4wIDMzMC44IDE2MC40IDMzMS43IDE1Ni4xIDMzMy42QzE1NS41IDMzMy45IDE1NS4wIDMzNC40IDE1NS4wIDMzNC42QzE1NS4wIDMzNi4wIDE1My4wIDMzNC44IDE1Mi41IDMzMy4yWk0xMjE3LjAgMzAwLjVDMTIxNy4wIDI5OS45IDEyMTcuMiAyOTguNiAxMjE3LjUgMjk3LjZDMTIxOC4wIDI5NS43IDEyMTkuNyAyODguNiAxMjIwLjUgMjg0LjZDMTIyMC44IDI4My41IDEyMjEuMiAyODEuNSAxMjIxLjUgMjgwLjRDMTIyMS43IDI3OS4yIDEyMjIuNCAyNzYuMiAxMjIzLjAgMjczLjhDMTIyNC4xIDI2OS4xIDEyMjQuNyAyNjYuNCAxMjI1LjYgMjYyLjVDMTIyNS44IDI2MS4zIDEyMjYuMyAyNTkuNSAxMjI2LjUgMjU4LjVDMTIyNi43IDI1Ny41IDEyMjcuMiAyNTUuNyAxMjI3LjQgMjU0LjVDMTIyOC4zIDI1MC42IDEyMjguOSAyNDcuOSAxMjMwLjAgMjQzLjJDMTIzMC42IDI0MC44IDEyMzEuMyAyMzcuOCAxMjMxLjUgMjM2LjhDMTIzMi4yIDIzMy40IDEyMzIuOSAyMzAuNSAxMjM0LjAgMjI1LjhDMTIzNC42IDIyMy4zIDEyMzUuMyAyMjAuMyAxMjM1LjUgMjE5LjJDMTIzNi4yIDIxNS44IDEyMzcuMCAyMTIuMyAxMjM3LjUgMjEwLjVDMTIzOC4wIDIwOC43IDEyMzguOCAyMDUuMiAxMjM5LjUgMjAxLjhDMTIzOS43IDIwMC43IDEyNDAuNCAxOTcuNyAxMjQxLjAgMTk1LjJDMTI0MS42IDE5Mi44IDEyNDIuMyAxODkuOCAxMjQyLjUgMTg4LjZDMTI0Mi44IDE4Ny41IDEyNDMuMiAxODUuNSAxMjQzLjUgMTg0LjRDMTI0My43IDE4My4yIDEyNDQuNCAxODAuMiAxMjQ1LjAgMTc3LjhDMTI0Ni4xIDE3My4xIDEyNDYuNyAxNzAuNCAxMjQ3LjYgMTY2LjVDMTI0Ny44IDE2NS4zIDEyNDguMyAxNjMuNSAxMjQ4LjUgMTYyLjVDMTI0OC43IDE2MS41IDEyNDkuMiAxNTkuNyAxMjQ5LjUgMTU4LjRDMTI0OS44IDE1Ny4xIDEyNTAuMiAxNTUuMCAxMjUwLjUgMTUzLjlDMTI1MC43IDE1Mi43IDEyNTEuMyAxNTAuMSAxMjUxLjggMTQ4LjBDMTI1Mi4zIDE0NS45IDEyNTMuMiAxNDMuMyAxMjUzLjkgMTQyLjFDMTI1NS41IDEzOS40IDEyNTQuOSAxMzguNCAxMjUyLjggMTQwLjRDMTI1Mi4wIDE0MS4yIDEyNTAuOSAxNDIuMCAxMjUwLjUgMTQyLjFDMTI0OS4yIDE0Mi40IDEyNDQuNSAxNDUuMiAxMjQxLjIgMTQ3LjZDMTIzOS41IDE0OC44IDEyMzcuNiAxNTAuMCAxMjM2LjkgMTUwLjJDMTIzNi4zIDE1MC4zIDEyMzMuNCAxNTIuMSAxMjMwLjUgMTU0LjJDMTIyNy42IDE1Ni4zIDEyMjQuMSAxNTguNiAxMjIyLjggMTU5LjNDMTIyMS40IDE2MC4xIDEyMTkuMiAxNjEuNSAxMjE4LjAgMTYyLjVDMTIxNS45IDE2NC4yIDEyMTQuMSAxNjUuNCAxMjEwLjIgMTY3LjZDMTIwOS40IDE2OC4xIDEyMDYuMCAxNjkuOCAxMjAyLjYgMTcxLjVMMTE5Ni41IDE3NC41TDExOTUuNyAxNzcuNEMxMTk1LjMgMTc5LjAgMTE5NC41IDE4MS43IDExOTQuMCAxODMuNUMxMTkzLjUgMTg1LjMgMTE5Mi42IDE4OC42IDExOTIuMCAxOTAuOEMxMTkxLjQgMTkyLjkgMTE5MC4zIDE5Ny4wIDExODkuNCAxOTkuOEMxMTg1LjYgMjEyLjIgMTE4My44IDIxOC4wIDExODIuNCAyMjEuOUMxMTc3LjQgMjM2LjMgMTE3Ny44IDIzNS4zIDExNzMuNyAyNDQuOEMxMTY1LjkgMjYyLjkgMTE1OC43IDI3MS4zIDExNDguMCAyNzQuNUMxMTQ2LjggMjc0LjggMTE0NS4yIDI3NS4zIDExNDQuNSAyNzUuNUMxMTM5LjYgMjc3LjAgMTEyOS42IDI3Ny40IDExMjkuOSAyNzYuMEMxMTMwLjUgMjczLjQgMTEzMC4xIDI2OC42IDExMjkuMiAyNjcuMEMxMTI3LjMgMjYzLjYgMTEyMC4wIDI2MC4zIDExMTAuNiAyNTguNEMxMTA3LjcgMjU3LjggMTEwNy41IDI1Ny43IDExMDcuNiAyNTYuNUMxMTA3LjggMjU1LjAgMTEwOC40IDI1NS4wIDExMjAuNSAyNTUuOUMxMTM1LjAgMjU3LjEgMTE0MC44IDI1Ny4yIDExNDMuMyAyNTYuNUMxMTQ5LjYgMjU0LjcgMTE1NS4xIDI0NS4zIDExNjMuNCAyMjEuNUMxMTY1LjYgMjE1LjMgMTE3MS40IDE5Ni44IDExNzIuNyAxOTIuMEMxMTczLjEgMTkwLjUgMTE3NC4wIDE4Ny40IDExNzQuNyAxODUuMUMxMTc1LjMgMTgyLjkgMTE3NS43IDE4MS4wIDExNzUuNiAxODAuOUMxMTc1LjQgMTgwLjkgMTE3Mi4yIDE4MC45IDExNjguNSAxODEuMEMxMTUzLjUgMTgxLjIgMTE0MC4wIDE3Ni44IDExMzIuMSAxNjkuMUMxMTI4LjMgMTY1LjUgMTEyOC4zIDE2NS41IDExMjcuMyAxNjcuOUMxMTI2LjIgMTcwLjYgMTExOS40IDE4My4yIDExMTUuMSAxOTAuOEMxMTExLjkgMTk2LjQgMTExMC45IDE5OC4yIDExMTAuMyAxOTkuMkMxMTEwLjAgMTk5LjggMTEwOS4xIDIwMS4zIDExMDguMyAyMDIuNUMxMTA3LjUgMjAzLjcgMTEwNS44IDIwNi4zIDExMDQuNiAyMDguMkMxMDg5LjAgMjMyLjcgMTA3NC4wIDI1MC45IDEwNjEuNyAyNjAuM0MxMDU3LjggMjYzLjMgMTA1OC44IDI2MS45IDEwNjUuNCAyNTUuMkMxMDc0LjEgMjQ2LjMgMTA4NC4yIDIzMi4zIDEwODguOCAyMjIuNUMxMDg5LjYgMjIxLjAgMTA5MC40IDIxOS4yIDEwOTAuOCAyMTguNUMxMDkzLjcgMjEzLjMgMTA5OS4xIDIwMC44IDExMDEuMyAxOTQuMkMxMTAyLjggMTg5LjYgMTEwNC42IDE4My4xIDExMDUuOCAxNzguM0MxMTA5LjUgMTYyLjkgMTEwOS43IDE2MS4xIDExMDcuNSAxNjEuNUMxMTA2LjggMTYxLjYgMTA5MS44IDE2MS43IDEwNzQuMiAxNjEuOEwxMDQyLjEgMTYyLjBMMTA0MS45IDE1OS45QzEwNDEuOCAxNTguNyAxMDQxLjggMTU3LjUgMTA0MS45IDE1Ny4xQzEwNDIuMSAxNTYuNiAxMDQ5LjYgMTU2LjUgMTA3Ni4yIDE1Ni40TDExMTAuMiAxNTYuMkwxMTExLjEgMTU0LjRDMTExMi4yIDE1Mi4xIDExMTEuOCAxNTEuMSAxMTA5LjQgMTQ5LjZDMTEwNS45IDE0Ny40IDExMDMuOCAxNDcuNCAxMDk4LjAgMTQ5LjNDMTA5Mi42IDE1MS4yIDEwOTIuNCAxNTEuMiAxMDg1LjUgMTUwLjFDMTA4NC4wIDE0OS45IDEwODEuOSAxNDkuMiAxMDgwLjkgMTQ4LjZMMTA3OS4wIDE0Ny40TDEwNzkuMCAxNDMuMUMxMDc5LjAgMTM0LjcgMTA3NC42IDEyMC42IDEwNjkuOSAxMTMuOUMxMDY3LjAgMTA5LjggMTA3MS41IDEwOS45IDEwODAuOCAxMTQuMkMxMDg4LjggMTE4LjAgMTA5NC40IDEyMi44IDEwOTYuOSAxMjguMEMxMDk4LjIgMTMwLjkgMTA5OC4zIDEzMS4wIDExMDEuNyAxMzIuMUMxMTA3LjIgMTMzLjkgMTEwOS40IDEzNS42IDExMTEuOCAxNDAuMUMxMTE0LjMgMTQ1LjEgMTExNC4yIDE0NS4xIDExMTUuMiAxNDEuMUMxMTE1LjcgMTM5LjMgMTExNy4yIDEzNC41IDExMTguNiAxMzAuNUMxMTIwLjAgMTI2LjUgMTEyMS41IDEyMS45IDExMjIuMCAxMjAuM0MxMTIyLjUgMTE4LjcgMTEyMy4xIDExNy4yIDExMjMuNCAxMTYuOEMxMTIzLjcgMTE2LjUgMTEyNC4yIDExNS4yIDExMjQuNyAxMTQuMEMxMTI2LjAgMTEwLjEgMTEyOC4wIDEwNC44IDExMjkuMCAxMDIuNkMxMTI5LjYgMTAxLjUgMTEzMC4wIDEwMC4zIDExMzAuMCAxMDAuMUMxMTMwLjAgOTkuNCAxMTMzLjggOTIuMSAxMTM1LjUgODkuN0MxMTQwLjAgODMuMSAxMTQ3LjUgNzUuMSAxMTU2LjUgNjcuM0MxMTU5LjAgNjUuMSAxMTYyLjYgNjEuOSAxMTY0LjUgNjAuM0MxMTcyLjIgNTMuNCAxMTkwLjQgNDguMiAxMTk4LjYgNTAuN0MxMjEyLjUgNTQuOSAxMjEyLjMgNjcuNyAxMTk4LjIgNzcuMkMxMTk0LjEgODAuMCAxMTk0LjEgODAuMiAxMTk3LjQgODAuOEMxMjExLjYgODMuNSAxMjE2LjYgOTUuNiAxMjA3LjQgMTA1LjNDMTIwNi4wIDEwNi44IDEyMDQuMCAxMDguMyAxMjAyLjQgMTA5LjBDMTIwMC45IDEwOS42IDExOTkuNCAxMTAuMyAxMTk4LjkgMTEwLjZDMTE5Ny41IDExMS4yIDExODkuNSAxMTEuMSAxMTg3LjAgMTEwLjNDMTE4NS44IDEwOS45IDExODAuNSAxMDcuNiAxMTc1LjQgMTA1LjBDMTE3MC4yIDEwMi41IDExNjUuMCAxMDAuMyAxMTYzLjcgMTAwLjBDMTE2MC42IDk5LjUgMTE2MC41IDk5LjIgMTE2My4xIDk4LjVDMTE2NS45IDk3LjcgMTE3MC4xIDk4LjIgMTE3Mi40IDk5LjVDMTE4MS45IDEwNC44IDExODkuOCAxMDcuNyAxMTkzLjEgMTA2LjhDMTE5NS44IDEwNi4yIDExOTkuMSAxMDMuMCAxMjAwLjYgOTkuNkMxMjA0LjkgOTAuNCAxMTk5LjUgODMuMCAxMTg3LjkgODEuOEMxMTg2LjAgODEuNiAxMTg0LjUgODEuMyAxMTg0LjUgODEuM0MxMTg0LjUgODEuMiAxMTg2LjcgNzguOSAxMTg5LjQgNzYuMkMxMTk4LjMgNjcuMSAxMTk5LjAgNjEuNCAxMTkxLjQgNTcuOUMxMTg1LjggNTUuMiAxMTgzLjYgNTUuNiAxMTczLjUgNjEuMUMxMTU2LjAgNzAuNSAxMTQwLjkgODUuOCAxMTMxLjkgMTAzLjVDMTEyOS4xIDEwOS4xIDExMjYuMSAxMjAuMyAxMTI2LjggMTIyLjlDMTEyNy4wIDEyMy41IDExMjYuNyAxMjYuMSAxMTI2LjMgMTI4LjZDMTEyNS4wIDEzNS42IDExMjUuNCAxMzYuNyAxMTI3LjQgMTMxLjVDMTEyOC4zIDEyOS4yIDExMjkuNyAxMjUuOSAxMTMwLjUgMTI0LjJDMTEzMS4zIDEyMi42IDExMzIuMCAxMjEuMCAxMTMyLjAgMTIwLjlDMTEzMi4wIDEyMC4yIDExMzQuNCAxMTcuMSAxMTM0LjcgMTE3LjNDMTEzNC44IDExNy41IDExMzQuNSAxMTguNCAxMTM0LjAgMTE5LjRDMTEzMS44IDEyMy45IDExMjkuNSAxMzEuMiAxMTI4LjIgMTM4LjRDMTEyNy4wIDE0NS4wIDExMjYuOSAxNDYuMiAxMTI3LjcgMTUxLjBDMTEyOS42IDE2Mi42IDExMzcuMiAxNzAuMiAxMTQ5LjggMTczLjBDMTE1NS4zIDE3NC4yIDExNjMuNiAxNzQuOCAxMTY2LjIgMTc0LjFDMTE3MS4wIDE3Mi45IDExNzUuNCAxNzEuNCAxMTc3LjggMTcwLjNDMTE3OS4yIDE2OS42IDExODAuNiAxNjkuMCAxMTgxLjAgMTY5LjBDMTE4Mi44IDE2OS4wIDExOTcuNiAxNjAuNSAxMjAwLjggMTU3LjVDMTIwMS42IDE1Ni44IDEyMDMuOCAxNTQuOSAxMjA1LjggMTUzLjVDMTIyMy44IDEzOS44IDEyNDIuOCAxMTkuMyAxMjYxLjAgOTMuOEMxMjY1LjggODcuMCAxMjc3LjAgNzAuMiAxMjc3LjAgNjkuN0MxMjc3LjAgNjkuNiAxMjc4LjIgNjcuNiAxMjc5LjcgNjUuM0MxMjgyLjAgNjEuOSAxMjg2LjMgNTQuNCAxMjk0LjEgNDAuNkMxMjk1LjUgMzguMSAxMjk2LjYgMzcuNCAxMjk3LjIgMzguNUMxMjk4LjEgNDAuMCAxMzA0LjEgNDIuOCAxMzEwLjEgNDQuNUMxMzIxLjAgNDcuNyAxMzI0LjAgNDguNyAxMzI0LjAgNDkuMkMxMzI0LjAgNDkuNiAxMzIxLjQgNTUuNCAxMzIwLjUgNTcuMEMxMzE3LjYgNjEuOSAxMzA4LjIgNzYuMiAxMzAyLjUgODQuMkMxMjk5LjggODguMSAxMjkwLjEgMTAxLjEgMTI4NC42IDEwOC4yQzEyODIuNiAxMTAuOCAxMjgyLjYgMTEwLjcgMTI4NS4xIDExMS41QzEyODguNiAxMTIuNyAxMjg4LjYgMTEyLjggMTI4Ni43IDExOS4xQzEyODUuOCAxMjIuMiAxMjg0LjggMTI2LjAgMTI4NC41IDEyNy41QzEyODMuOCAxMzAuOCAxMjgzLjEgMTM0LjEgMTI4Mi41IDEzNi41QzEyODIuMyAxMzcuNSAxMjgxLjggMTM5LjMgMTI4MS41IDE0MC42QzEyODEuMiAxNDEuOSAxMjgwLjggMTQ0LjEgMTI4MC41IDE0NS40QzEyODAuMiAxNDYuNyAxMjc5LjcgMTQ4LjUgMTI3OS41IDE0OS41QzEyNzkuMCAxNTEuNSAxMjc4LjIgMTU1LjIgMTI3Ny41IDE1OC4yQzEyNzYuOCAxNjEuMyAxMjc2LjAgMTY1LjAgMTI3NS41IDE2Ny4wQzEyNzUuMCAxNjkuMCAxMjc0LjIgMTcyLjcgMTI3My41IDE3NS44QzEyNzIuOCAxNzguOCAxMjcyLjAgMTgyLjUgMTI3MS41IDE4NC41QzEyNzEuMSAxODYuMyAxMjcwLjMgMTg5LjUgMTI2OS40IDE5My41QzEyNjkuMiAxOTQuNyAxMjY4LjcgMTk2LjUgMTI2OC41IDE5Ny41QzEyNjguMSAxOTkuMSAxMjY3LjcgMjAwLjggMTI2Ni41IDIwNi4yQzEyNjUuMyAyMTEuNyAxMjY0LjkgMjEzLjQgMTI2NC41IDIxNS4wQzEyNjQuMSAyMTYuNyAxMjYzLjQgMjE5LjQgMTI2Mi41IDIyMy42QzEyNjEuOCAyMjcuMiAxMjYxLjAgMjMwLjcgMTI2MC41IDIzMi41QzEyNjAuMyAyMzMuNSAxMjU5LjggMjM1LjMgMTI1OS42IDIzNi41QzEyNTguNyAyNDAuNSAxMjU3LjkgMjQzLjcgMTI1Ny41IDI0NS41QzEyNTcuMCAyNDcuNyAxMjU2LjEgMjUxLjMgMTI1NC40IDI1OS4wQzEyNTQuMiAyNjAuMiAxMjUzLjcgMjYyLjAgMTI1My41IDI2My4wQzEyNTMuMyAyNjQuMCAxMjUyLjggMjY1LjggMTI1Mi42IDI2Ny4wQzEyNTIuMyAyNjguMiAxMjUxLjggMjcwLjQgMTI1MS41IDI3MS44QzEyNTEuMiAyNzMuMSAxMjUwLjcgMjc1LjMgMTI1MC40IDI3Ni41QzEyNTAuMiAyNzcuNyAxMjQ5LjcgMjc5LjUgMTI0OS41IDI4MC41QzEyNDkuMyAyODEuNSAxMjQ4LjggMjgzLjMgMTI0OC42IDI4NC41QzEyNDYuMyAyOTQuMyAxMjQ2LjYgMjkzLjggMTI0MS4yIDI5Ni40QzEyMzUuMCAyOTkuNCAxMjI5LjUgMzAwLjggMTIyMi4xIDMwMS4zQzEyMTcuMCAzMDEuNiAxMjE3LjAgMzAxLjYgMTIxNy4wIDMwMC41Wk0xMzMzLjAgMjk0LjZDMTMzMy4wIDI4NS41IDEzMzIuMyAyODMuMiAxMzI4LjggMjc5LjdDMTMyNS4xIDI3Ni4xIDEzMTguNSAyNzMuMyAxMzA5LjggMjcxLjhDMTMwNi40IDI3MS4yIDEzMDYuMCAyNzAuOCAxMzA2LjYgMjY4LjdMMTMwNy4yIDI2Ni45TDEzMTIuMiAyNjcuMkMxMzE5LjMgMjY3LjcgMTMzMi4wIDI2OC40IDEzNDAuMyAyNjguOEMxMzQ3LjcgMjY5LjIgMTM0OS4xIDI2OC45IDEzNTEuMSAyNjYuN0MxMzUyLjAgMjY1LjcgMTM1Mi41IDI2My44IDEzNTcuNSAyNDEuOEMxMzU4LjcgMjM2LjcgMTM1OS42IDIzMi44IDEzNjAuMiAyMjkuOUMxMzYwLjYgMjI4LjIgMTM2MS40IDIyNC42IDEzNjIuMCAyMjIuMEMxMzYzLjMgMjE2LjMgMTM2NC44IDIwOS45IDEzNjUuOCAyMDUuNkMxMzY2LjUgMjAyLjcgMTM2Ny41IDE5OC4yIDEzNjguNSAxOTMuOEMxMzY5LjUgMTg5LjMgMTM3MC41IDE4NC44IDEzNzEuMiAxODEuOUMxMzcyLjIgMTc3LjYgMTM3My43IDE3MS4yIDEzNzUuMCAxNjUuNUMxMzc1LjYgMTYyLjkgMTM3Ni40IDE1OS4zIDEzNzYuOCAxNTcuNkMxMzc3LjQgMTU0LjcgMTM3OC4zIDE1MC44IDEzNzkuNSAxNDUuOEMxMzgwLjcgMTQwLjcgMTM4MS42IDEzNi44IDEzODIuMiAxMzMuOUMxMzgyLjYgMTMyLjIgMTM4My40IDEyOC42IDEzODQuMCAxMjYuMEMxMzg1LjcgMTE4LjggMTM4Ny4wIDExMy4xIDEzODcuOCAxMDkuOEMxMzg4LjEgMTA4LjEgMTM4OC44IDEwNS4xIDEzODkuMyAxMDMuMUwxMzkwLjEgOTkuNEwxMzk0LjQgOTkuN0MxMzk2LjggOTkuOSAxNDAwLjggMTAwLjIgMTQwMy4yIDEwMC41QzE0MDcuNyAxMDAuOSAxNDE1LjcgMTAxLjcgMTQyMi45IDEwMi4zQzE0MjcuMyAxMDIuNyAxNDI3LjggMTAzLjMgMTQyNS43IDEwNS44QzE0MjMuOSAxMDguMCAxNDIwLjkgMTA5LjggMTQxOC4xIDExMC4yQzE0MTUuNiAxMTAuNyAxNDE1LjMgMTExLjAgMTQxNC41IDExNC44QzE0MTQuMiAxMTYuNCAxNDEzLjcgMTE4LjMgMTQxMy41IDExOS4wQzE0MTMuMyAxMTkuNyAxNDEyLjkgMTIxLjUgMTQxMi41IDEyMy4wQzE0MTEuNCAxMjguNiAxNDEwLjIgMTMzLjkgMTQwOS41IDEzNi41QzE0MDkuMSAxMzguMyAxNDA4LjMgMTQxLjUgMTQwNy40IDE0NS41QzE0MDcuMiAxNDYuNyAxNDA2LjcgMTQ4LjUgMTQwNi41IDE0OS41QzE0MDYuMyAxNTAuNSAxNDA1LjggMTUyLjMgMTQwNS42IDE1My41QzE0MDUuMyAxNTQuNyAxNDA0LjggMTU2LjggMTQwNC41IDE1OC4xQzE0MDQuMiAxNTkuNCAxNDAzLjggMTYxLjYgMTQwMy41IDE2Mi45QzE0MDMuMiAxNjQuMiAxNDAyLjcgMTY2LjAgMTQwMi41IDE2Ny4wQzE0MDIuMyAxNjguMCAxNDAxLjggMTY5LjggMTQwMS42IDE3MS4wQzE0MDEuMyAxNzIuMiAxNDAwLjggMTc0LjQgMTQwMC41IDE3NS44QzE0MDAuMiAxNzcuMSAxMzk5LjcgMTc5LjMgMTM5OS40IDE4MC41QzEzOTkuMiAxODEuNyAxMzk4LjcgMTgzLjUgMTM5OC41IDE4NC41QzEzOTguMSAxODYuMyAxMzk3LjMgMTg5LjUgMTM5Ni40IDE5My41QzEzOTYuMiAxOTQuNyAxMzk1LjcgMTk2LjUgMTM5NS41IDE5Ny41QzEzOTUuMyAxOTguNSAxMzk0LjggMjAwLjMgMTM5NC41IDIwMS42QzEzOTQuMiAyMDIuOSAxMzkzLjggMjA1LjEgMTM5My41IDIwNi40QzEzOTMuMiAyMDcuNyAxMzkyLjcgMjA5LjggMTM5Mi40IDIxMS4wQzEzOTIuMiAyMTIuMiAxMzkxLjcgMjE0LjAgMTM5MS41IDIxNS4wQzEzOTEuMCAyMTYuOCAxMzkwLjIgMjIwLjMgMTM4OS41IDIyMy45QzEzODguNiAyMjguMSAxMzg3LjkgMjMwLjggMTM4Ny41IDIzMi41QzEzODcuMyAyMzMuNSAxMzg2LjggMjM1LjMgMTM4Ni41IDIzNi42QzEzODYuMiAyMzcuOSAxMzg1LjggMjQwLjEgMTM4NS41IDI0MS40QzEzODUuMiAyNDIuNyAxMzg0LjcgMjQ0LjUgMTM4NC41IDI0NS41QzEzODQuMSAyNDcuMSAxMzgzLjcgMjQ4LjggMTM4Mi41IDI1NC4yQzEzODEuMyAyNTkuOCAxMzgwLjkgMjYxLjQgMTM4MC41IDI2My4wQzEzODAuMiAyNjQuMCAxMzc5LjUgMjY2LjggMTM3OC45IDI2OS4yQzEzNzQuMCAyODkuNSAxMzYyLjAgMjk4LjMgMTMzNS40IDMwMS4yTDEzMzMuMCAzMDEuNUwxMzMzLjAgMjk0LjZaTTYzMy40IDI5MS4wQzYzNC4wIDI3Ny45IDYzMC40IDI3My42IDYxNi4xIDI3MC41QzYxMi45IDI2OS44IDYxMi45IDI2OS44IDYxMy4yIDI2OC4zQzYxMy43IDI2NS45IDYxMy45IDI2NS44IDYyMS44IDI2Ni41QzY0My40IDI2OC4xIDY0NS43IDI2OC4xIDY0Ny44IDI2NS43QzY0OC45IDI2NC42IDY0OS40IDI2Mi41IDY1NS4wIDIzOC4yQzY1Ny4xIDIyOC45IDY1OS4xIDIyMC41IDY2MC44IDIxMy4wTDY2Mi43IDIwNS4zTDY2MS41IDIwNC40QzY2MC40IDIwMy41IDY1OS43IDIwMy40IDY1Ni41IDIwMy42QzY1My4wIDIwMy44IDY1MC41IDIwMy41IDY0OC4yIDIwMi41QzY0Ny43IDIwMi4zIDY0NS43IDIwMS42IDY0My44IDIwMS4wQzY0MS41IDIwMC4zIDYzOS42IDE5OS4zIDYzOC40IDE5OC4yQzYzNy40IDE5Ny4zIDYzNS45IDE5Ni40IDYzNS4xIDE5Ni4yQzYzNC40IDE5Ni4wIDYzMy4wIDE5NS40IDYzMi4xIDE5NC45QzYzMS4yIDE5NC40IDYyOS43IDE5My41IDYyOC42IDE5My4wQzYyNy42IDE5Mi40IDYyNS41IDE5MS4wIDYyNC4wIDE4OS44QzYyMS40IDE4Ny45IDYyMC4xIDE4Ni43IDYxNS4zIDE4Mi40QzYxMy4wIDE4MC40IDYwOS45IDE3NS41IDYwOC4xIDE3MS4wQzYwNi41IDE2Ny4yIDYwNS4wIDE2Mi43IDYwNS4wIDE2MS44QzYwNS4wIDE2MS4zIDYwNC44IDE2MC42IDYwNC42IDE2MC4xQzYwMy45IDE1OC44IDYwMi41IDE0OS4yIDYwMi44IDE0OC4zQzYwMy4yIDE0Ny4xIDYwNC4wIDE0Ny44IDYwNC4wIDE0OS40QzYwNC4wIDE1MS4yIDYwNS45IDE1Ni42IDYwNy42IDE1OS44QzYwNy45IDE2MC4zIDYwOC41IDE2MS40IDYwOC45IDE2Mi4yQzYxMi42IDE2OS42IDYyMy4xIDE3OS40IDYzMS4yIDE4My4yQzY0MS4yIDE4Ny45IDY1OC4yIDE5MC41IDY2NC44IDE4OC4zQzY2Ni45IDE4Ny43IDY2Ny4wIDE4Ny41IDY2Ny43IDE4My40QzY2OC4zIDE4MC4wIDY3MC4zIDE3MS40IDY3NC4wIDE1NS4yQzY3NC44IDE1MS43IDY3NS43IDE0Ny44IDY3NS45IDE0Ni44QzY3Ni4yIDE0NS43IDY3Ny4xIDE0MS42IDY3OC4wIDEzNy44QzY3OS4yIDEzMi4zIDY3OS40IDEzMC43IDY3OC45IDEzMC40QzY3OC41IDEzMC4yIDY2OS42IDEzMC4wIDY1OS4xIDEzMC4wQzY0OC41IDEzMC4xIDYzOS44IDEzMC4wIDYzOS43IDEyOS45QzYzOS43IDEyOS44IDYzOS41IDEyOC4zIDYzOS40IDEyNi41TDYzOS4yIDEyMy4yTDY2MC40IDEyMy4xQzY3Mi4wIDEyMy4wIDY4MS41IDEyMi44IDY4MS41IDEyMi42QzY4MS41IDEyMi40IDY4Mi4wIDEyMC4zIDY4Mi41IDExOC4wQzY4NC42IDEwOC44IDY4Ni42IDEwMC4yIDY4Ny4wIDk4LjVDNjg3LjIgOTcuNSA2ODguMSA5My42IDY4OS4wIDg5LjhDNjg5LjkgODUuOSA2OTEuNSA3OS4wIDY5Mi41IDc0LjNDNjkzLjYgNjkuNyA2OTQuNyA2NS42IDY5NC45IDY1LjRDNjk1LjMgNjUuMCA2OTcuMSA2NS4wIDcwMS4xIDY1LjRDNzA0LjIgNjUuOCA3MDguNyA2Ni4zIDcxMS4wIDY2LjVDNzI0LjAgNjcuOSA3MjYuMCA2OC4yIDcyNi4wIDY4LjhDNzI2LjAgNjkuOCA3MjMuNSA3Mi41IDcyMS44IDczLjJDNzE4LjMgNzQuNyA3MTcuNCA3NS4wIDcxNi41IDc1LjBDNzE1LjggNzUuMCA3MTUuNCA3NS40IDcxNS4yIDc2LjRDNzE1LjEgNzcuMSA3MTQuNyA3OC44IDcxNC40IDgwLjBDNzE0LjIgODEuMiA3MTMuNyA4My4yIDcxMy41IDg0LjJDNzEzLjMgODUuMyA3MTIuNiA4OC4zIDcxMi4wIDkwLjhDNzEwLjkgOTUuNSA3MTAuMiA5OC40IDcwOS41IDEwMS44QzcwOS4zIDEwMi44IDcwOC42IDEwNS43IDcwOC4xIDEwOC4wQzcwNy41IDExMC4zIDcwNi44IDExMy41IDcwNi41IDExNS4wQzcwNi4xIDExNi41IDcwNS43IDExOC40IDcwNS40IDExOS4yQzcwNC40IDEyMi41IDcwNC43IDEyMy4wIDcwNy43IDEyMy4wQzcxMC40IDEyMy4wIDcxMC40IDEyMy4wIDcxMy42IDExOS42QzcxOS44IDExMy4xIDcyMy45IDEwOC43IDcyNS41IDEwNi45QzcyNi40IDEwNS44IDcyNy40IDEwNS4wIDcyNy43IDEwNS4wQzcyOC41IDEwNS4wIDczNy44IDExNS43IDc0NC4xIDEyMy45TDc0Ni4xIDEyNi41TDc0NS4wIDEyNy43Qzc0My4wIDEyOS45IDc0Mi4xIDEzMC4wIDcyMi4zIDEzMC4xTDcwMy4zIDEzMC4yTDcwMi43IDEzMi4wQzcwMi4xIDEzMy43IDcwMS4xIDEzOC4wIDY5OC41IDE0OS42QzY5OC4zIDE1MC44IDY5Ny42IDE1My44IDY5Ny4wIDE1Ni4yQzY5Ni40IDE1OC43IDY5NS43IDE2MS43IDY5NS41IDE2Mi45QzY5NC41IDE2Ny4yIDY5NC4wIDE2OS4zIDY5My4zIDE3Mi41QzY5Mi44IDE3NC4zIDY5Mi41IDE3Ni4yIDY5Mi41IDE3Ni43QzY5Mi41IDE3Ny42IDY5Mi4yIDE3Ny43IDY5OC4wIDE3Ni4wQzY5OS44IDE3NS40IDcwMi4xIDE3NC43IDcwMy4yIDE3NC40QzcwNC40IDE3NC4xIDcwNS44IDE3My43IDcwNi41IDE3My41QzcwNy4yIDE3My4zIDcwOC44IDE3Mi44IDcxMC4wIDE3Mi41QzcxMS4yIDE3Mi4yIDcxMi44IDE3MS43IDcxMy41IDE3MS41QzcxNC44IDE3MS4xIDcyMC4wIDE2OS42IDcyNS44IDE2Ny45QzcyNy43IDE2Ny40IDcyOS44IDE2Ni43IDczMC40IDE2Ni41QzczMi43IDE2NS41IDczMy42IDE2NS45IDczMy40IDE2Ny42QzczMy4zIDE2OS4xIDczMi45IDE2OS40IDcyNy44IDE3Mi4wQzcyNC43IDE3My42IDcyMS41IDE3NS4zIDcyMC41IDE3NS44QzcxMS4zIDE4MS4yIDcwOS4wIDE4Mi40IDcwMy40IDE4NC45QzY5OC4xIDE4Ny4zIDY4OS41IDE5MS42IDY4OS4xIDE5Mi4yQzY4OC44IDE5Mi41IDY4OC40IDE5My40IDY4OC4zIDE5NC4zQzY4Ny43IDE5Ny4wIDY4Ny4xIDE5OS43IDY4Ni4wIDIwNC4yQzY4NS40IDIwNi43IDY4NC43IDIwOS43IDY4NC41IDIxMC45QzY4NC4yIDIxMi4wIDY4My44IDIxNC4wIDY4My41IDIxNS4xQzY4My4zIDIxNi4zIDY4Mi42IDIxOS4zIDY4Mi4wIDIyMS44QzY4MS40IDIyNC4yIDY4MC43IDIyNy4yIDY4MC41IDIyOC4yQzY4MC4zIDIyOS4zIDY3OS42IDIzMi4zIDY3OS4wIDIzNC44QzY3Ny45IDIzOS41IDY3Ny4yIDI0Mi40IDY3Ni41IDI0NS44QzY3Ni4zIDI0Ni44IDY3NS42IDI0OS44IDY3NS4wIDI1Mi4yQzY3NC40IDI1NC43IDY3My43IDI1Ny42IDY3My41IDI1OC44QzY2OS41IDI3Ni4zIDY2Ny43IDI4MC44IDY2Mi4yIDI4Ni4yQzY1Ni42IDI5MS44IDY1MS4yIDI5NC4xIDYzNy44IDI5Ni41QzYzMi43IDI5Ny40IDYzMy4xIDI5Ny44IDYzMy40IDI5MS4wWk03MTIuMiAyOTEuMEM3MTIuMyAyOTAuMCA3MTIuNyAyODguNCA3MTIuOSAyODcuMkM3MTMuOSAyODIuOSA3MTQuNiAyODAuMiA3MTUuMCAyNzguNUM3MTUuMiAyNzcuNSA3MTUuNyAyNzUuNSA3MTYuMCAyNzQuMEM3MTYuMyAyNzIuNSA3MTYuOCAyNzAuNSA3MTcuMCAyNjkuNUM3MTguMiAyNjQuMiA3MTguNiAyNjIuNiA3MTkuMCAyNjEuMEM3MTkuNCAyNTkuMiA3MjAuMCAyNTYuOCA3MjEuMCAyNTIuMEM3MjEuMyAyNTAuNSA3MjEuOCAyNDguNCA3MjIuMSAyNDcuNEM3MjIuMyAyNDYuMyA3MjIuNyAyNDQuNyA3MjIuOSAyNDMuNkM3MjMuMiAyNDIuNiA3MjMuNyAyNDAuNSA3MjQuMCAyMzkuMEM3MjQuMyAyMzcuNSA3MjQuOCAyMzUuNSA3MjUuMCAyMzQuNUM3MjUuNCAyMzIuOSA3MjUuOCAyMzEuMyA3MjcuMCAyMjYuMEM3MjcuMiAyMjUuMCA3MjcuNyAyMjMuMCA3MjguMCAyMjEuNUM3MjguMyAyMjAuMCA3MjguOCAyMTguMCA3MjkuMCAyMTcuMEM3MjkuOCAyMTMuOCA3MzAuNCAyMTEuMyA3MzEuMCAyMDguNUM3MzEuMyAyMDcuMCA3MzEuOCAyMDUuMCA3MzIuMCAyMDQuMEM3MzMuMiAxOTguNyA3MzMuNiAxOTcuMSA3MzQuMCAxOTUuNUM3MzQuMiAxOTQuNSA3MzQuNyAxOTIuNSA3MzUuMCAxOTEuMEM3MzUuMyAxODkuNSA3MzUuOCAxODcuNCA3MzYuMSAxODYuNEM3MzYuMyAxODUuMyA3MzYuNyAxODMuNyA3MzYuOSAxODIuNkM3MzcuMiAxODEuNiA3MzcuNyAxNzkuNSA3MzguMCAxNzguMEM3MzkuMSAxNzMuMiA3MzkuNiAxNzAuOCA3NDAuMCAxNjkuMEM3NDAuOCAxNjUuOSA3NDEuNCAxNjMuMyA3NDIuMCAxNjAuNUM3NDMuMCAxNTUuOCA3NDMuNiAxNTMuMyA3NDQuMCAxNTEuNEM3NDQuMyAxNTAuMyA3NDQuNyAxNDguNyA3NDQuOSAxNDcuNkM3NDUuMiAxNDYuNiA3NDUuNyAxNDQuNSA3NDYuMCAxNDMuMEM3NDYuNiAxNDAuMiA3NDcuMiAxMzcuNyA3NDguMCAxMzQuNUM3NDguMiAxMzMuNSA3NDguNyAxMzEuNSA3NDkuMCAxMzAuMEM3NTAuMyAxMjMuOCA3NTAuOSAxMjEuMyA3NTIuMCAxMTcuMEM3NTIuMiAxMTYuMCA3NTIuNyAxMTQuMCA3NTMuMCAxMTIuNUM3NTQuMCAxMDcuNyA3NTQuNiAxMDUuMyA3NTUuMCAxMDMuNUM3NTUuNCAxMDEuOCA3NTYuMCA5OS4yIDc1Ny4xIDk0LjhDNzU3LjMgOTMuNyA3NTcuNiA5Mi4wIDc1Ny44IDkxLjBDNzU4LjQgODcuOCA3NTguMyA4Ny44IDc3MC4wIDkzLjZMNzgxLjAgOTkuMEw4MDkuNyA5OS4wTDgzOC4zIDk5LjBMODQ2LjAgOTIuMEw4NTMuNyA4NS4wTDg1Ni41IDg3LjZDODU4LjAgODkuMSA4NjIuNiA5My41IDg2Ni43IDk3LjZMODc0LjEgMTA0LjlMODcxLjkgMTA2LjRDODY5LjggMTA3LjkgODY0LjQgMTEwLjAgODYyLjkgMTEwLjBDODYxLjkgMTEwLjAgODYxLjYgMTExLjAgODU5LjIgMTIxLjJDODU4LjIgMTI1LjcgODU3LjAgMTMxLjEgODU2LjUgMTMzLjJDODU2LjAgMTM1LjQgODU0LjkgMTQwLjMgODU0LjAgMTQ0LjBDODUzLjIgMTQ3LjcgODUxLjYgMTU0LjcgODUwLjUgMTU5LjVDODQ5LjQgMTY0LjMgODQ3LjggMTcxLjMgODQ2LjkgMTc1LjBDODQ2LjEgMTc4LjcgODQ0LjUgMTg1LjUgODQzLjUgMTkwLjBDODQyLjUgMTk0LjUgODQwLjkgMjAxLjMgODQwLjEgMjA1LjBDODM5LjIgMjA4LjcgODM3LjYgMjE1LjcgODM2LjUgMjIwLjVDODM1LjQgMjI1LjMgODMzLjggMjMyLjMgODMzLjAgMjM2LjBDODMyLjEgMjM5LjcgODMxLjEgMjQ0LjEgODMwLjcgMjQ1LjhDODMwLjMgMjQ3LjQgODI4LjcgMjU0LjcgODI3LjAgMjYyLjBDODIyLjkgMjgwLjIgODIzLjUgMjc4LjYgODIwLjEgMjgwLjRDODE1LjMgMjgzLjAgODA4LjMgMjg1LjAgODAzLjEgMjg1LjNMNzk4LjQgMjg1LjdMNzk4LjggMjgzLjdDNzk4LjkgMjgyLjYgNzk5LjMgMjgxLjIgNzk5LjUgMjgwLjVDNzk5LjcgMjc5LjggODAwLjIgMjc3LjkgODAwLjUgMjc2LjJDODAwLjggMjc0LjYgODAxLjMgMjcyLjYgODAxLjUgMjcxLjhDODAxLjcgMjcwLjkgODAyLjIgMjY4LjkgODAyLjUgMjY3LjJDODAyLjggMjY1LjYgODAzLjMgMjYzLjcgODAzLjUgMjYzLjFDODAzLjggMjYyLjUgODA0LjAgMjYxLjMgODA0LjAgMjYwLjVMODA0LjAgMjU5LjBMNzczLjEgMjU5LjFMNzQyLjMgMjU5LjJMNzQxLjQgMjYzLjBDNzQwLjkgMjY1LjEgNzQwLjMgMjY3LjggNzQwLjAgMjY5LjBDNzM2LjkgMjgzLjUgNzM2LjcgMjg0LjIgNzM0LjYgMjg2LjBDNzMwLjUgMjg5LjcgNzI0LjYgMjkxLjggNzE2LjggMjkyLjNMNzExLjggMjkyLjdMNzEyLjIgMjkxLjBaTTEwMDAuMiAyOTEuNUM5OTkuMSAyOTEuMyA5OTcuMSAyOTEuMCA5OTUuOCAyOTEuMEM5OTMuNyAyOTEuMCA5ODUuMCAyODkuNyA5NzEuNSAyODcuNUM5NjkuNyAyODcuMiA5NjYuMyAyODYuNCA5NjQuMCAyODUuN0M5NTkuNyAyODQuNSA5NTkuMCAyODQuMiA5NDUuMiAyNzcuNEM5NDAuNyAyNzUuMyA5MzcuMCAyNzMuNSA5MzYuOCAyNzMuNUM5MzYuNSAyNzMuNSA5MzEuMyAyNzEuMiA5MjkuOCAyNzAuNEM5MjguMiAyNjkuNSA5MjAuNiAyNjcuMiA5MTYuMiAyNjYuMkM5MTMuMyAyNjUuNSA5MTAuMSAyNjUuMyA5MDQuNCAyNjUuM0M4OTUuNiAyNjUuMiA4OTQuNiAyNjQuNSA5MDIuMiAyNjMuNkM5MTIuNSAyNjIuMyA5MjQuMiAyNjQuNiA5MzYuNyAyNzAuNEM5MzkuMSAyNzEuNiA5NDEuMSAyNzIuNSA5NDEuMiAyNzIuNUM5NDEuNCAyNzIuNSA5NDYuMCAyNzQuNSA5NDkuOCAyNzYuM0M5NjUuOSAyODMuNyA5OTQuMCAyODguNCAxMDExLjAgMjg2LjVDMTAxNi4yIDI4NS45IDEwMjguNSAyODMuMiAxMDI5LjIgMjgyLjVDMTAyOS41IDI4Mi4yIDEwMzAuMCAyODIuMCAxMDMwLjQgMjgyLjBDMTAzMy4wIDI4Mi4wIDEwNDYuOCAyNzQuNiAxMDU0LjAgMjY5LjNDMTA2My4zIDI2Mi40IDEwNzMuOCAyNTIuMCAxMDg0LjQgMjM5LjFDMTA4Ni43IDIzNi4zIDEwODguNyAyMzQuMSAxMDg4LjkgMjM0LjJDMTA4OS4wIDIzNC4zIDEwODcuNCAyMzYuOSAxMDg1LjIgMjM5LjlDMTA2Mi41IDI3MS4xIDEwNDQuMSAyODUuOSAxMDIyLjIgMjkwLjVDMTAxNy4xIDI5MS42IDEwMDMuNCAyOTIuMiAxMDAwLjIgMjkxLjVaTTg4My4yIDI2My45Qzg4MC44IDI1OS4yIDg4OC4wIDI1Ny4wIDkwMS4wIDI1OC41QzkxMS4xIDI1OS42IDkxMi4yIDI2MC43IDkwMy40IDI2MC44Qzg5Ni44IDI2MC44IDg5My4yIDI2MS42IDg4Ny44IDI2NC4zQzg4NC43IDI2NS45IDg4NC4yIDI2NS44IDg4My4yIDI2My45Wk0xNDUwLjIgMjU3LjFDMTQ0OS4zIDI1Ni40IDE0NDguNSAyNTUuMSAxNDQ4LjMgMjU0LjBDMTQ0OC4zIDI1My45IDE0NDguMSAyNTMuNSAxNDQ3LjkgMjUzLjJDMTQ0Ny4zIDI1Mi4yIDE0NDYuMCAyNDQuMyAxNDQ2LjAgMjQxLjJDMTQ0Ni4wIDIzOS40IDE0NDUuOCAyMzguMCAxNDQ1LjUgMjM4LjBDMTQ0NS4yIDIzOC4wIDE0NDUuMCAyMzguNCAxNDQ1LjAgMjM5LjBDMTQ0NS4wIDIzOS41IDE0NDQuOCAyNDAuMSAxNDQ0LjUgMjQwLjNDMTQ0NC4xIDI0MC41IDE0NDMuNiAyNDEuMyAxNDQzLjMgMjQyLjFDMTQ0Mi41IDI0NC4wIDE0MzIuNSAyNTMuMCAxNDMxLjIgMjUzLjBDMTQzMC42IDI1My4wIDE0MjkuOSAyNTMuMiAxNDI5LjcgMjUzLjVDMTQyOS4wIDI1NC43IDE0MjMuMCAyNTIuNSAxNDIzLjAgMjUxLjBDMTQyMy4wIDI1MC41IDE0MjIuNSAyNDkuNyAxNDIyLjAgMjQ5LjJDMTQyMS40IDI0OC43IDE0MjEuMSAyNDguMiAxNDIxLjIgMjQ4LjFDMTQyMS40IDI0OC4wIDE0MjEuMyAyNDcuNiAxNDIxLjAgMjQ3LjNDMTQyMC40IDI0Ni41IDE0MTkuNiAyNDEuNCAxNDE5LjkgMjM5LjlDMTQyMC4wIDIzOS4xIDE0MTkuOSAyMzguMiAxNDE5LjYgMjM3LjlDMTQxOS4zIDIzNy41IDE0MTkuMiAyMzYuNCAxNDE5LjUgMjM0LjhDMTQxOS44IDIzMy40IDE0MjAuMyAyMzAuMCAxNDIwLjggMjI3LjNDMTQyMS4zIDIyNC42IDE0MjEuOSAyMjIuMyAxNDIyLjMgMjIyLjJDMTQyMi42IDIyMi4wIDE0MjMuMCAyMjAuOCAxNDIzLjIgMjE5LjNDMTQyMy40IDIxNy45IDE0MjMuOSAyMTYuNCAxNDI0LjIgMjE2LjBDMTQyNC42IDIxNS42IDE0MjUuMCAyMTQuMiAxNDI1LjIgMjEzLjBDMTQyNS40IDIxMS44IDE0MjUuOCAyMTAuNCAxNDI2LjIgMjEwLjBDMTQyNi44IDIwOS4zIDE0MjcuNSAyMDYuNyAxNDI4LjIgMjAxLjlDMTQyOC40IDIwMC44IDE0MjguMyAxOTkuOSAxNDI4LjAgMTk5LjdDMTQyNy43IDE5OS42IDE0MjcuNiAxOTkuMCAxNDI3LjcgMTk4LjZDMTQyOC4yIDE5Ny4wIDE0MjcuOSAxODcuNCAxNDI3LjQgMTg2LjBDMTQyNy4yIDE4NS42IDE0MjcuMSAxODQuOSAxNDI3LjAgMTg0LjVDMTQyNy4wIDE4My4wIDE0MjYuNSAxODAuNiAxNDI1LjUgMTc2LjBDMTQyNC45IDE3My40IDE0MjQuMiAxNzAuMyAxNDI0LjAgMTY5LjJDMTQyMy44IDE2OC4yIDE0MjMuMyAxNjYuNiAxNDIzLjAgMTY1LjlDMTQyMi44IDE2NS4xIDE0MjIuNSAxNjQuMyAxNDIyLjYgMTY0LjFDMTQyMi42IDE2My45IDE0MjIuNSAxNjMuMyAxNDIyLjMgMTYyLjhDMTQyMi4xIDE2Mi4yIDE0MjEuOCAxNjEuNCAxNDIxLjYgMTYxLjBDMTQyMS4xIDE1OS42IDE0MjEuMCAxNTcuMCAxNDIxLjUgMTU3LjBDMTQyMS44IDE1Ny4wIDE0MjIuMCAxNTcuMiAxNDIyLjAgMTU3LjRDMTQyMi4wIDE1Ny42IDE0MjIuNSAxNTguMSAxNDIzLjEgMTU4LjRDMTQyMy43IDE1OC44IDE0MjYuNyAxNjEuNyAxNDI5LjcgMTY1LjBDMTQzMi43IDE2OC4zIDE0MzUuNSAxNzEuMCAxNDM1LjggMTcxLjBDMTQzNi4yIDE3MS4wIDE0MzYuNyAxNzEuNCAxNDM3LjAgMTcxLjlDMTQzNy42IDE3Mi45IDE0MzkuNyAxNzUuMSAxNDQ0LjAgMTc4LjdDMTQ0NS44IDE4MC4zIDE0NDguNSAxODIuOCAxNDUwLjAgMTg0LjNDMTQ1MS41IDE4NS44IDE0NTIuOSAxODcuMCAxNDUzLjIgMTg3LjBDMTQ1My40IDE4Ny4wIDE0NTQuMiAxODcuNiAxNDU0LjkgMTg4LjRDMTQ1Ny42IDE5MS41IDE0NTkuNSAxOTMuOSAxNDU5LjUgMTk0LjJDMTQ1OS41IDE5NC41IDE0NjAuMyAxOTUuNyAxNDYxLjQgMTk2LjlDMTQ2My4zIDE5OS4yIDE0NjQuMiAyMDAuNiAxNDY0LjggMjAyLjBDMTQ2NC45IDIwMi40IDE0NjUuMyAyMDMuMiAxNDY1LjYgMjAzLjdDMTQ2NS45IDIwNC4yIDE0NjYuNSAyMDUuMyAxNDY2LjkgMjA2LjJDMTQ2Ny44IDIwNy44IDE0NjkuNiAyMTMuMSAxNDcwLjMgMjE1LjhDMTQ3MC42IDIxNy4zIDE0NzAuOCAyMTguNCAxNDcxLjIgMjIyLjBDMTQ3MS4zIDIyMy4yIDE0NzEuNiAyMjQuNiAxNDcxLjcgMjI1LjFDMTQ3Mi40IDIyNi42IDE0NjkuMyAyNDQuMCAxNDY4LjQgMjQ0LjBDMTQ2OC4yIDI0NC4wIDE0NjguMCAyNDQuNCAxNDY4LjAgMjQ0LjlDMTQ2OC4wIDI0NS40IDE0NjcuMyAyNDYuOCAxNDY2LjUgMjQ3LjlDMTQ2NS43IDI0OS4xIDE0NjUuMCAyNTAuMiAxNDY1LjAgMjUwLjRDMTQ2NC45IDI1MS41IDE0NjEuOCAyNTQuMiAxNDU4LjQgMjU2LjBDMTQ1NC4yIDI1OC4yIDE0NTEuOSAyNTguNSAxNDUwLjIgMjU3LjFaTTEyNzAuMCAyNTEuOEwxMjY4LjkgMjUwLjVMMTI3My44IDI0NC42QzEyODUuMyAyMzEuMSAxMzAxLjEgMjA4LjMgMTMxMC44IDE5MS42QzEzMTIuNSAxODguNiAxMzE3LjIgMTgwLjIgMTMxOC43IDE3Ny41QzEzMjEuNSAxNzIuNSAxMzMxLjYgMTUyLjIgMTMzMy41IDE0Ny45QzEzMzQuNCAxNDUuNyAxMzM1LjQgMTQ0LjAgMTMzNS42IDE0NC4wQzEzMzYuMyAxNDQuMCAxMzY3LjYgMTU0LjUgMTM2OC43IDE1NS4xQzEzNjkuNyAxNTUuNiAxMzY5LjYgMTU1LjggMTM2Ny40IDE1Ny43QzEzNjUuMCAxNTkuOSAxMzYyLjIgMTYxLjAgMTM1OS4wIDE2MS4wQzEzNTcuMSAxNjEuMCAxMzU3LjAgMTYxLjEgMTM1NC45IDE2NC40QzEzNDQuNyAxODAuMiAxMzMzLjQgMTk1LjMgMTMyMS41IDIwOS4xQzEzMTIuNyAyMTkuMiAxMjkyLjAgMjM4LjggMTI4My4yIDI0NS4zQzEyODEuNiAyNDYuNiAxMjc5LjkgMjQ3LjggMTI3OS41IDI0OC4yQzEyNzcuMyAyNDkuOSAxMjcyLjUgMjUzLjAgMTI3MS45IDI1My4wQzEyNzEuNSAyNTMuMCAxMjcwLjcgMjUyLjQgMTI3MC4wIDI1MS44Wk04MDYuNSAyNDkuNkM4MDcuNyAyNDQuNiA4MDguMCAyNDMuNyA4MDguNSAyNDEuNEM4MDguOCAyNDAuMSA4MDkuMiAyMzcuOSA4MDkuNSAyMzYuNkM4MDkuOCAyMzUuMyA4MTAuMyAyMzMuNSA4MTAuNSAyMzIuNUM4MTAuNyAyMzEuNSA4MTEuMiAyMjkuNyA4MTEuNSAyMjguNEM4MTEuOCAyMjcuMSA4MTIuMiAyMjQuOSA4MTIuNSAyMjMuNkM4MTIuOCAyMjIuMyA4MTMuMyAyMjAuMiA4MTMuNiAyMTkuMEM4MTMuOCAyMTcuOCA4MTQuMyAyMTYuMCA4MTQuNSAyMTUuMEM4MTQuOSAyMTMuNCA4MTUuMyAyMTEuNyA4MTYuNSAyMDYuMkM4MTcuNyAyMDAuOCA4MTguMSAxOTkuMSA4MTguNSAxOTcuNUM4MTguNyAxOTYuNSA4MTkuMiAxOTQuNyA4MTkuNSAxOTMuNEM4MTkuOCAxOTIuMSA4MjAuMiAxODkuOSA4MjAuNSAxODguNkM4MjAuOCAxODcuMyA4MjEuMyAxODUuNSA4MjEuNSAxODQuNUM4MjEuOSAxODIuOSA4MjIuMyAxODEuMiA4MjMuNSAxNzUuOEM4MjQuNyAxNzAuMyA4MjUuMSAxNjguNiA4MjUuNSAxNjcuMEM4MjUuNyAxNjYuMCA4MjYuMiAxNjQuMiA4MjYuNCAxNjMuMEM4MjYuNyAxNjEuOCA4MjcuMiAxNTkuNyA4MjcuNSAxNTguNEM4MjcuOCAxNTcuMSA4MjguMiAxNTQuOSA4MjguNSAxNTMuNkM4MjguOCAxNTIuMyA4MjkuMyAxNTAuNSA4MjkuNSAxNDkuNUM4MjkuNyAxNDguNSA4MzAuMiAxNDYuNyA4MzAuNSAxNDUuNEM4MzAuOCAxNDQuMSA4MzEuMiAxNDEuOSA4MzEuNSAxNDAuNkM4MzEuOCAxMzkuMyA4MzIuMyAxMzcuNSA4MzIuNSAxMzYuNUM4MzIuNyAxMzUuNSA4MzMuMiAxMzMuNyA4MzMuNSAxMzIuNEM4MzMuOCAxMzEuMSA4MzQuMiAxMjkuMCA4MzQuNSAxMjcuOUM4MzQuNyAxMjYuNyA4MzUuMiAxMjQuNSA4MzUuNSAxMjMuMEM4MzUuOSAxMjEuNSA4MzYuMyAxMTkuNyA4MzYuNSAxMTkuMEM4MzYuNyAxMTguMyA4MzcuMiAxMTYuNCA4MzcuNSAxMTQuOEM4MzcuOSAxMTMuMSA4MzguNCAxMTAuNiA4MzguOCAxMDkuMkM4MzkuMSAxMDcuOSA4MzkuMiAxMDYuNiA4MzkuMCAxMDYuNEM4MzguOSAxMDYuMiA4MjQuOSAxMDYuMSA4MDguMCAxMDYuMUw3NzcuMyAxMDYuMkw3NzYuMiAxMTEuMkM3NzUuNSAxMTQuMCA3NzQuNSAxMTguMyA3NzQuMCAxMjAuOEM3NzMuNCAxMjMuMiA3NzIuNSAxMjcuMCA3NzIuMCAxMjkuMkM3NzEuNSAxMzEuNCA3NzAuNiAxMzUuNCA3NzAuMCAxMzguMEM3NjkuNCAxNDAuNiA3NjguNiAxNDQuMiA3NjguMiAxNDUuOUM3NjYuNSAxNTMuMiA3NjUuMSAxNTkuMyA3NjMuMCAxNjguNUM3NjIuNCAxNzEuMSA3NjEuNSAxNzUuMSA3NjEuMCAxNzcuMkM3NjAuNSAxNzkuNCA3NTkuNiAxODMuNCA3NTkuMCAxODYuMEM3NTguNCAxODguNiA3NTcuNiAxOTIuMiA3NTcuMiAxOTQuMEM3NTYuMCAxOTkuMCA3NTQuMiAyMDcuMSA3NTIuMCAyMTYuNUM3NTEuNCAyMTkuMSA3NTAuNSAyMjMuMSA3NTAuMCAyMjUuMkM3NDguNiAyMzEuNiA3NDcuMSAyMzguMSA3NDYuMCAyNDMuMUM3NDUuNCAyNDUuNyA3NDQuNyAyNDguNSA3NDQuNCAyNDkuNEM3NDQuMSAyNTAuMyA3NDQuMSAyNTEuMiA3NDQuMiAyNTEuNUM3NDQuNSAyNTEuOCA3NTQuOSAyNTIuMCA3NzUuMiAyNTIuMEw4MDUuOSAyNTIuMEw4MDYuNSAyNDkuNlpNMTQ1OC42IDIzOS42QzE0NjEuNCAyMzYuNiAxNDYzLjQgMjI5LjIgMTQ2My4wIDIyMy4yQzE0NjIuNyAyMTcuOCAxNDYyLjYgMjE3LjQgMTQ2MS4yIDIxNC4yQzE0NjAuOCAyMTMuMyAxNDYwLjUgMjEyLjMgMTQ2MC41IDIxMS44QzE0NjAuNSAyMTEuNCAxNDYwLjMgMjEwLjkgMTQ2MC4wIDIxMC43QzE0NTkuNyAyMTAuNiAxNDU5LjYgMjEwLjMgMTQ1OS43IDIxMC4wQzE0NTkuOSAyMDkuOCAxNDU5LjUgMjA5LjIgMTQ1OS4wIDIwOC42QzE0NTguNCAyMDguMCAxNDU4LjAgMjA3LjQgMTQ1OC4xIDIwNy4xQzE0NTguNSAyMDUuMyAxNDQ3LjcgMTkzLjAgMTQ0NS42IDE5My4wQzE0NDUuNCAxOTMuMCAxNDQ0LjcgMTkyLjYgMTQ0NC4yIDE5Mi4wQzE0NDMuOCAxOTEuNSAxNDQzLjEgMTkxLjAgMTQ0Mi44IDE5MS4wQzE0NDIuNCAxOTEuMCAxNDQxLjcgMTkwLjYgMTQ0MS4yIDE5MC4wQzE0NDAuOCAxODkuNCAxNDQwLjEgMTg5LjAgMTQzOS44IDE4OS4wQzE0MzkuNSAxODkuMCAxNDM3LjkgMTg4LjMgMTQzNi4zIDE4Ny41QzE0MzQuNiAxODYuNyAxNDMzLjAgMTg2LjAgMTQzMi42IDE4Ni4wQzE0MzEuOCAxODYuMCAxNDMxLjggMTg2LjcgMTQzMi44IDE4Ny41QzE0MzMuMiAxODcuOCAxNDMzLjUgMTg4LjUgMTQzMy41IDE4OS4wQzE0MzMuNSAxODkuNSAxNDMzLjggMTkwLjEgMTQzNC4yIDE5MC41QzE0MzUuMyAxOTEuNCAxNDM2LjkgMTk1LjkgMTQzNy41IDE5OS44QzE0MzguMSAyMDMuNiAxNDM2LjggMjEyLjcgMTQzNS4yIDIxNS42QzE0MzQuOCAyMTYuMyAxNDM0LjUgMjE3LjUgMTQzNC41IDIxOC4yQzE0MzQuNSAyMTguOSAxNDM0LjMgMjE5LjYgMTQzNC4wIDIxOS43QzE0MzMuMCAyMjAuMyAxNDMyLjAgMjI1LjQgMTQzMi4yIDIyOC44QzE0MzIuNSAyMzQuOSAxNDM0LjYgMjM4LjAgMTQzOC40IDIzOC4wQzE0MzkuNyAyMzguMCAxNDQ1LjYgMjMzLjAgMTQ0NS45IDIzMS42QzE0NDYuMCAyMzEuMiAxNDQ2LjUgMjMxLjAgMTQ0Ni45IDIzMS4xQzE0NDcuNSAyMzEuMiAxNDQ3LjkgMjMyLjIgMTQ0OC4zIDIzNC41QzE0NDkuMiAyNDAuMCAxNDUwLjEgMjQxLjAgMTQ1NC4wIDI0MS4wQzE0NTcuMCAyNDEuMCAxNDU3LjQgMjQwLjkgMTQ1OC42IDIzOS42Wk00MjMuMyAyMzMuNkM0MjMuOSAyMjIuNCA0MjAuNiAyMTguNCA0MDguMSAyMTUuNUM0MDUuNSAyMTQuOSA0MDUuNCAyMTQuOSA0MDUuOCAyMTMuM0M0MDYuMyAyMTEuMSA0MDYuMyAyMTEuMSA0MTEuOCAyMTEuNUM0MjMuMSAyMTIuNSA0MzIuMiAyMTIuOSA0MzMuOSAyMTIuM0M0MzYuMyAyMTEuNiA0MzYuNyAyMTAuOCA0MzguNSAyMDIuOEM0MzkuNCAxOTguOSA0NDAuNSAxOTMuOSA0NDEuMSAxOTEuNkM0NDIuMiAxODYuNSA0NDMuNiAxODAuNyA0NDQuOSAxNzQuNkM0NDUuNSAxNzIuMSA0NDYuNCAxNjguMCA0NDcuMCAxNjUuNkM0NDcuNSAxNjMuMiA0NDguNyAxNTguNCA0NDkuNSAxNTUuMEM0NTEuMyAxNDcuMiA0NTEuOCAxNDQuMyA0NTEuMiAxNDQuNkM0NTEuMCAxNDQuNyA0NTAuMiAxNDUuMSA0NDkuNSAxNDUuNEM0NDcuOCAxNDYuMSA0MzcuMiAxNTEuMSA0MzIuNSAxNTMuNEM0MzAuMCAxNTQuNiA0MjguMCAxNTYuMCA0MjYuNiAxNTcuNkM0MjQuMiAxNjAuMiA0MjEuOCAxNjEuNyA0MjAuOCAxNjEuM0M0MjAuNCAxNjEuMiA0MjAuMCAxNTkuNSA0MTkuOCAxNTYuOUM0MTkuNiAxNTQuNiA0MTkuMSAxNDguNCA0MTguNiAxNDMuMEM0MTcuNiAxMzIuNiA0MTcuNiAxMzIuNyA0MjAuMCAxMzIuMkM0MjAuNyAxMzIuMSA0MjIuNCAxMzEuNyA0MjMuOCAxMzEuNUM0MjkuNiAxMzAuMyA0NDQuMSAxMjYuOCA0NDguOCAxMjUuNUM0NDkuNiAxMjUuMyA0NTEuNSAxMjQuOCA0NTMuMCAxMjQuNUM0NTYuNiAxMjMuNiA0NTYuNyAxMjMuNiA0NTguMCAxMTcuOEM0NTguNiAxMTUuMCA0NTkuOCAxMDkuOSA0NjAuNiAxMDYuNUM0NjEuNCAxMDMuMSA0NjIuNSA5OC4yIDQ2My4wIDk1LjhDNDY0LjIgOTAuNSA0NjUuNCA4NS4yIDQ2Ny4wIDc4LjRDNDY4LjEgNzMuNiA0NjguMSA3MS45IDQ2Ni45IDcyLjBDNDY2LjUgNzIuMSA0NTkuNiA3Mi4xIDQ1MS40IDcyLjFMNDM2LjUgNzIuMEw0MzYuNSA2OC41TDQzNi41IDY1LjBMNDUzLjIgNjUuMEM0NjguNyA2NS4wIDQ3MC4wIDY0LjkgNDcwLjIgNjQuMUM0NzAuNSA2My4wIDQ3Mi40IDU0LjkgNDc2LjEgMzguOEM0NzYuNiAzNi4zIDQ3Ny41IDMyLjUgNDc4LjAgMzAuMkM0NzguNSAyOC4xIDQ3OS40IDI0LjIgNDgwLjAgMjEuOEM0ODAuNSAxOS4zIDQ4MS41IDE1LjAgNDgyLjIgMTIuMkw0ODMuMyA3LjJMNDg1LjUgNy4xQzQ4Ni44IDcuMCA0ODkuNyA3LjEgNDkyLjAgNy40QzQ5NC4zIDcuNyA0OTguOCA4LjIgNTAyLjAgOC41QzUwOS40IDkuMiA1MTQuMSA5LjkgNTE0LjQgMTAuMkM1MTUuNCAxMS4zIDUxMC4xIDE1LjUgNTA2LjQgMTYuNUM1MDMuOCAxNy4yIDUwMy45IDE3LjEgNTAyLjYgMjMuMEM1MDIuMyAyNC4yIDUwMS42IDI3LjMgNTAxLjAgMjkuOEM1MDAuNCAzMi4yIDQ5OS43IDM1LjEgNDk5LjUgMzYuMkM0OTkuMyAzNy40IDQ5OC42IDQwLjMgNDk4LjAgNDIuOEM0OTcuNCA0NS4yIDQ5Ni43IDQ4LjIgNDk2LjUgNDkuNEM0OTUuNiA1My40IDQ5NS4wIDU1LjcgNDk0LjAgNjAuMUM0OTMuNSA2Mi41IDQ5My4wIDY0LjYgNDkzLjAgNjQuN0M0OTMuMCA2NC45IDQ5NC4wIDY1LjAgNDk1LjIgNjUuMEw0OTcuNCA2NS4wTDUwNS4wIDU2LjVDNTA5LjIgNTEuOCA1MTIuOCA0OC4wIDUxMy4wIDQ4LjFDNTEzLjMgNDguMiA1MjQuMCA2MS4wIDUyNy40IDY1LjRDNTI5LjcgNjguNCA1MjkuNSA2OS41IDUyNi4xIDcxLjRDNTI1LjMgNzEuOCA1MjAuOCA3Mi4wIDUwOC42IDcyLjBDNDk5LjYgNzIuMCA0OTIuMCA3Mi4yIDQ5MS43IDcyLjRDNDkxLjMgNzIuNyA0OTAuMiA3Ni42IDQ4OC41IDg0LjJDNDg4LjMgODUuMyA0ODcuNiA4OC4zIDQ4Ny4wIDkwLjhDNDg1LjkgOTUuNSA0ODUuMiA5OC40IDQ4NC41IDEwMS44QzQ4My44IDEwNS4xIDQ4Mi4wIDExMi43IDQ4MS41IDExNC42QzQ4MC44IDExNy4wIDQ4MC44IDExNy4yIDQ4Mi4xIDExNi44QzQ4My41IDExNi41IDQ5MC42IDExNC42IDQ5Mi45IDExNC4wQzQ5My44IDExMy43IDQ5NS4yIDExMy4zIDQ5Ni4xIDExMy4wQzQ5Ny4wIDExMi44IDQ5OS42IDExMi4xIDUwMS44IDExMS41QzUwNS42IDExMC41IDUwNy4zIDExMC4wIDUxMS4wIDEwOC45QzUxNS44IDEwNy42IDUxNi43IDEwNy40IDUxNy4xIDEwOC4xQzUxNy45IDEwOS4zIDUxNy4yIDExMC42IDUxNS4yIDExMS43QzUxMC4yIDExNC41IDQ5Ni40IDEyMS44IDQ4NC44IDEyNy43QzQ3OC42IDEzMC44IDQ3Ny43IDEzMS41IDQ3Ny40IDEzMi44QzQ3Ni45IDEzNC45IDQ3NS4wIDE0Mi45IDQ3NC41IDE0NS40QzQ3NC4yIDE0Ni41IDQ3My44IDE0OC41IDQ3My41IDE0OS42QzQ3My4zIDE1MC44IDQ3Mi42IDE1My44IDQ3Mi4wIDE1Ni4yQzQ3MS40IDE1OC43IDQ3MC43IDE2MS43IDQ3MC41IDE2Mi45QzQ3MC4yIDE2NC4wIDQ2OS44IDE2Ni4wIDQ2OS41IDE2Ny4xQzQ2OS4zIDE2OC4zIDQ2OC42IDE3MS4zIDQ2OC4wIDE3My44QzQ2Ny40IDE3Ni4yIDQ2Ni43IDE3OS4yIDQ2Ni41IDE4MC4yQzQ2Ni4zIDE4MS4zIDQ2NS42IDE4NC4zIDQ2NS4wIDE4Ni44QzQ2My45IDE5MS41IDQ2My4yIDE5NC40IDQ2Mi41IDE5Ny44QzQ2MS45IDIwMC41IDQ2MC4xIDIwOC4wIDQ1OS4wIDIxMi44QzQ1Ny44IDIxNy40IDQ1Ni4yIDIyMS43IDQ1NC45IDIyMy42QzQ1NC40IDIyNC4zIDQ1NC4wIDIyNS4xIDQ1NC4wIDIyNS4yQzQ1NC4wIDIyNi4xIDQ1MC4wIDIzMC4zIDQ0Ny41IDIzMi4wQzQ0My4zIDIzNC44IDQzOS43IDIzNi4zIDQzNC4yIDIzNy40QzQzMi45IDIzNy43IDQzMC43IDIzOC4yIDQyOS40IDIzOC41QzQyOC4xIDIzOC44IDQyNi4yIDIzOS4wIDQyNS4xIDIzOS4wTDQyMy4xIDIzOS4wTDQyMy4zIDIzMy42Wk00NjQuMCAyMzcuOEw0NjIuOSAyMzYuNUw0NjguMCAyMzEuMUM0NzcuMSAyMjEuNSA0ODcuMyAyMDguMSA0OTMuMyAxOTcuOEM0OTQuMSAxOTYuNCA0OTUuMSAxOTQuNiA0OTUuNiAxOTMuOEM0OTguMSAxODkuNSA1MDYuMiAxNzIuNCA1MDguNCAxNjYuOEM1MTIuNiAxNTUuNyA1MTMuMyAxNTQuMCA1MTUuNiAxNDYuNUM1MTkuMiAxMzUuMSA1MjEuNCAxMjcuMyA1MjMuMyAxMTkuNUM1MjMuNyAxMTcuNyA1MjQuMiAxMTUuNSA1MjQuNSAxMTQuNUM1MjQuNyAxMTMuNSA1MjUuMiAxMTEuNyA1MjUuNCAxMTAuNUM1MjYuMyAxMDYuNSA1MjcuMSAxMDMuMyA1MjcuNSAxMDEuNUM1MjcuNyAxMDAuNSA1MjguMiA5OC43IDUyOC41IDk3LjRDNTI4LjggOTYuMSA1MjkuMiA5My45IDUyOS41IDkyLjZDNTI5LjggOTEuMyA1MzAuMyA4OS41IDUzMC41IDg4LjVDNTMwLjcgODcuNSA1MzEuMiA4NS43IDUzMS40IDg0LjVDNTMxLjcgODMuMyA1MzIuMiA4MS4xIDUzMi41IDc5LjhDNTMyLjggNzguNCA1MzMuMyA3Ni4yIDUzMy42IDc1LjBDNTMzLjggNzMuOCA1MzQuMyA3Mi4wIDUzNC41IDcxLjBDNTM1LjAgNjguOCA1MzUuOSA2NS4yIDUzNy42IDU3LjVDNTM3LjggNTYuMyA1MzguMyA1NC41IDUzOC41IDUzLjVDNTM4LjcgNTIuNSA1MzkuMiA1MC43IDUzOS41IDQ5LjRDNTM5LjggNDguMSA1NDAuMiA0NS45IDU0MC41IDQ0LjZDNTQxLjEgNDIuMyA1NDEuMyA0MS4yIDU0Mi42IDM2LjNDNTQzLjIgMzMuOSA1NDMuMSAzMy44IDU0Mi4wIDMzLjBDNTM4LjggMzEuMCA1MzYuNiAyOS4wIDUzNC45IDI2LjdDNTMyLjIgMjMuMSA1MzIuNiAyMi45IDUzNS45IDI2LjFDNTM5LjcgMjkuNyA1NDEuNCAzMC43IDU0Ni42IDMxLjlDNTUzLjcgMzMuNyA1NjIuMiAzMy4yIDU3NS44IDMwLjJDNTc4LjggMjkuNiA1ODguOSAyNi41IDU5MS4yIDI1LjVDNTkxLjggMjUuMyA1OTMuMCAyNC44IDU5NC4wIDI0LjVDNTk2LjEgMjMuOCA1OTcuMSAyMy40IDU5OS41IDIyLjNDNjAyLjcgMjAuOSA2MDYuNiAxOS41IDYwNi43IDE5LjZDNjA2LjkgMTkuOCA2MDkuMCAyOC4wIDYwOS4wIDI4LjRDNjA5LjAgMjguNyA2MDguMSAyOS4xIDYwNi45IDI5LjVDNjA1LjggMjkuOSA2MDMuOCAzMS4xIDYwMi42IDMyLjFDNTk4LjUgMzUuNSA1ODguMSA0MC4yIDU3OC41IDQzLjBDNTc2LjQgNDMuNiA1NzMuOSA0NC41IDU3Mi44IDQ1LjBDNTcxLjYgNDUuNSA1NjkuMSA0Ni4zIDU2Ny4wIDQ2LjZDNTYyLjggNDcuNCA1NjMuMiA0Ni45IDU2MS44IDUzLjJDNTYwLjYgNTguNiA1NTUuMSA4Mi43IDU1NC4wIDg3LjJDNTUzLjUgODkuNSA1NTIuOSA5Mi4xIDU1Mi43IDkzLjFMNTUyLjQgOTUuMEw1ODguMSA5NS4wTDYyMy44IDk1LjBMNjMzLjIgODUuNUM2MzguNCA4MC4zIDY0Mi45IDc2LjAgNjQzLjEgNzYuMEM2NDMuNSA3Ni4wIDY1NS4zIDg4LjUgNjU5LjkgOTMuOUM2NjMuOSA5OC41IDY2NC4wIDk5LjEgNjYwLjggMTAxLjBDNjU5LjMgMTAxLjkgNjU4LjIgMTAyLjAgNjM5LjcgMTAyLjBDNjI0LjYgMTAyLjAgNjIwLjAgMTAyLjEgNjE5LjYgMTAyLjZDNjE5LjQgMTAzLjAgNjE4LjYgMTA1LjYgNjE4LjAgMTA4LjRDNjE2LjkgMTEyLjkgNjE2LjYgMTEzLjYgNjE1LjUgMTEzLjlMNjE0LjIgMTE0LjRMNjE1LjggMTE0LjdDNjIwLjggMTE1LjkgNjI0LjcgMTE5LjggNjI5LjQgMTI4LjdDNjMxLjUgMTMyLjUgNjMyLjEgMTM1LjMgNjMwLjIgMTMyLjJDNjIzLjQgMTIxLjIgNjE5LjkgMTE3LjcgNjE0LjkgMTE2LjdDNjA2LjIgMTE1LjEgNTk3LjggMTI4LjggNTk3LjggMTQ0LjVDNTk3LjkgMTUwLjcgNTk4LjEgMTUxLjYgNjAyLjUgMTYyLjhDNjA0LjIgMTY3LjEgNjA0LjMgMTcwLjMgNjAyLjggMTc1LjBDNjAyLjQgMTc2LjIgNjAxLjkgMTc4LjUgNjAxLjUgMTgwLjBDNjAxLjIgMTgxLjUgNjAwLjUgMTg0LjcgNTk5LjkgMTg3LjBDNTk4LjkgMTkxLjUgNTk4LjIgMTk0LjQgNTk3LjUgMTk3LjhDNTk3LjMgMTk4LjggNTk2LjYgMjAxLjggNTk2LjAgMjA0LjJDNTk0LjkgMjA5LjAgNTk0LjIgMjExLjkgNTkzLjUgMjE1LjJDNTkzLjMgMjE2LjMgNTkyLjYgMjE5LjIgNTkyLjEgMjIxLjVDNTkxLjUgMjIzLjggNTkwLjggMjI3LjAgNTkwLjUgMjI4LjVDNTkwLjEgMjMwLjAgNTg5LjcgMjMxLjggNTg5LjQgMjMyLjVDNTg5LjAgMjMzLjggNTg2LjEgMjM2LjAgNTg0LjkgMjM2LjBDNTg0LjUgMjM2LjAgNTg0LjAgMjM2LjIgNTgzLjcgMjM2LjRDNTgzLjMgMjM2LjggNTgyLjEgMjM3LjIgNTc3LjIgMjM4LjVDNTc2LjEgMjM4LjggNTcyLjcgMjM5LjAgNTY5LjggMjM5LjBMNTY0LjQgMjM5LjBMNTY0LjggMjM2LjlDNTY1LjAgMjM1LjcgNTY1LjUgMjMzLjEgNTY2LjAgMjMxLjBDNTY2LjggMjI3LjUgNTY3LjUgMjI0LjcgNTcwLjAgMjEzLjVDNTcwLjYgMjExLjIgNTcxLjcgMjA2LjMgNTcyLjUgMjAyLjhDNTczLjMgMTk5LjIgNTc0LjUgMTk0LjIgNTc1LjAgMTkxLjhDNTc1LjYgMTg5LjMgNTc2LjUgMTg1LjQgNTc3LjAgMTgzLjJDNTc3LjUgMTgxLjEgNTc4LjQgMTc3LjIgNTc4LjkgMTc0LjZDNTc5LjUgMTcyLjEgNTgwLjQgMTY4LjAgNTgxLjAgMTY1LjZDNTgxLjUgMTYzLjIgNTgyLjcgMTU4LjMgNTgzLjUgMTU0LjhDNTg0LjMgMTUxLjIgNTg1LjUgMTQ2LjMgNTg2LjAgMTQzLjlDNTg2LjYgMTQxLjUgNTg3LjUgMTM3LjQgNTg4LjEgMTM0LjlDNTg4LjYgMTMyLjMgNTg5LjUgMTI4LjQgNTkwLjAgMTI2LjJDNTkwLjUgMTI0LjAgNTkxLjQgMTIwLjIgNTkyLjAgMTE3LjhDNTkyLjUgMTE1LjMgNTkzLjUgMTEwLjkgNTk0LjIgMTA4LjBDNTk0LjkgMTA1LjIgNTk1LjMgMTAyLjYgNTk1LjIgMTAyLjRDNTk0LjkgMTAxLjkgNTUxLjkgMTAxLjkgNTUxLjEgMTAyLjRDNTUwLjggMTAyLjYgNTUwLjIgMTA0LjIgNTQ5LjggMTA1LjhDNTQzLjUgMTMxLjUgNTQxLjcgMTM3LjggNTM2LjQgMTUxLjhDNTMwLjUgMTY3LjUgNTIxLjggMTgzLjkgNTEzLjQgMTk1LjJDNTEyLjEgMTk3LjAgNTA2LjggMjAzLjggNTA2LjUgMjA0LjBDNTA2LjQgMjA0LjEgNTA0LjYgMjA2LjIgNTAyLjUgMjA4LjVDNDkzLjQgMjE4LjggNDgzLjIgMjI3LjYgNDcwLjYgMjM1LjlDNDY1LjQgMjM5LjQgNDY1LjUgMjM5LjQgNDY0LjAgMjM3LjhaTTQ4LjIgMjMwLjFDNDguMyAyMjkuMSA0OC43IDIyNy4zIDQ4LjkgMjI2LjJDNDkuMiAyMjUuMiA0OS43IDIyMy4wIDUwLjAgMjIxLjVDNTAuMyAyMjAuMCA1MC44IDIxOC4wIDUxLjAgMjE3LjBDNTEuNCAyMTUuNCA1MS44IDIxMy44IDUzLjAgMjA4LjVDNTMuMiAyMDcuNSA1My43IDIwNS41IDU0LjAgMjA0LjBDNTQuMyAyMDIuNSA1NC44IDIwMC40IDU1LjEgMTk5LjRDNTUuMyAxOTguMyA1NS43IDE5Ni43IDU1LjkgMTk1LjZDNTYuMiAxOTQuNiA1Ni43IDE5Mi41IDU3LjAgMTkxLjBDNTcuMyAxODkuNSA1Ny44IDE4Ny41IDU4LjAgMTg2LjVDNTguOCAxODMuMyA1OS40IDE4MC44IDYwLjAgMTc4LjBDNjEuMCAxNzMuMyA2MS42IDE3MC44IDYyLjAgMTY4LjlDNjIuMyAxNjcuOCA2Mi43IDE2Ni4yIDYyLjkgMTY1LjFDNjMuMiAxNjQuMSA2My43IDE2Mi4wIDY0LjAgMTYwLjVDNjUuMCAxNTUuOCA2NS42IDE1My4zIDY2LjAgMTUxLjRDNjYuMyAxNTAuMyA2Ni43IDE0OC43IDY2LjkgMTQ3LjZDNjcuMiAxNDYuNiA2Ny43IDE0NC41IDY4LjAgMTQzLjBDNjguMyAxNDEuNSA2OC44IDEzOS40IDY5LjEgMTM4LjRDNjkuMyAxMzcuMyA2OS43IDEzNS43IDY5LjkgMTM0LjZDNzAuMiAxMzMuNiA3MC43IDEzMS41IDcxLjAgMTMwLjBDNzIuMCAxMjUuMiA3Mi42IDEyMi44IDczLjAgMTIxLjBDNzMuMyAxMjAuMCA3My43IDExOC4xIDc0LjEgMTE2LjhDNzQuNCAxMTUuNCA3NC43IDExMy41IDc0LjcgMTEyLjVDNzQuOCAxMTEuNSA3NS4xIDExMC4yIDc1LjMgMTA5LjVDNzYuMCAxMDguMSA3NS40IDEwNi41IDc0LjIgMTA2LjVDNzMuOCAxMDYuNSA3Mi4wIDEwNy4zIDcwLjEgMTA4LjNDNjguMyAxMDkuMyA2NS42IDExMC44IDY0LjEgMTExLjZDNjIuNiAxMTIuMyA2MC44IDExMy40IDYwLjAgMTE0LjBDNTkuMiAxMTQuNSA1OC4yIDExNS4wIDU3LjcgMTE1LjBDNTcuMiAxMTUuMCA1My4yIDExNi44IDQ4LjggMTE5LjFDNDQuNCAxMjEuMyAzOS4wIDEyNC4xIDM2LjkgMTI1LjFDMzAuNCAxMjguNCAyNC44IDEzNC41IDIxLjEgMTQyLjJDMTYuNiAxNTEuNiAxNC4wIDE1Ny44IDE0LjAgMTU5LjBDMTQuMCAxNTkuNCAxMy44IDE2MC4wIDEzLjYgMTYwLjNDMTMuMyAxNjAuNSAxMi42IDE2Mi40IDEyLjAgMTY0LjVDMTEuNCAxNjYuNiAxMC43IDE2OC43IDEwLjUgMTY5LjJDMTAuMSAxNzAuMiA4LjcgMTc1LjMgOC4xIDE3OC4wQzguMCAxNzguNyA3LjcgMTc5LjUgNy41IDE3OS44QzcuMyAxODAuMCA2LjggMTgyLjAgNi41IDE4NC4xQzYuMCAxODYuNyA1LjYgMTg4LjAgNS4xIDE4OC4wQzQuNyAxODguMCA0LjUgMTg3LjYgNC43IDE4Ny4xQzUuMyAxODQuOSA2LjEgMTgxLjIgNy4zIDE3NS42QzguOCAxNjguNiAxMS4xIDE1OS4yIDEzLjAgMTUyLjlDMTMuMiAxNTIuMCAxMy44IDE1MC4wIDE0LjIgMTQ4LjZDMTQuNiAxNDcuMSAxNS4yIDE0NS42IDE1LjQgMTQ1LjNDMTUuNyAxNDUuMCAxNi4xIDE0My45IDE2LjMgMTQyLjhDMTYuNSAxNDEuNyAxNy4yIDEzOS44IDE3LjggMTM4LjVDMTguNCAxMzcuMyAxOS44IDEzNC4xIDIxLjAgMTMxLjVDMjIuMSAxMjguOSAyMy4zIDEyNi41IDIzLjcgMTI2LjBDMjQuMCAxMjUuNiAyNS4xIDEyMy45IDI2LjAgMTIyLjJDMzAuNSAxMTQuMSAzOS40IDEwNC41IDQ3LjUgOTguOUM1MC43IDk2LjggNTQuMyA5NC4zIDU1LjUgOTMuNEM2MS43IDg5LjAgNzIuMiA3OS44IDc2LjYgNzUuMEM3OC42IDcyLjggODAuNCA3MS4wIDgwLjcgNzEuMEM4MS4zIDcxLjAgNzguNiA3NS42IDc2LjAgNzguOEM3Mi43IDgyLjggNjcuNSA4OS41IDY3LjUgODkuOEM2Ny41IDkwLjcgNzMuOCA4Ny4yIDc2LjQgODQuOEM3Ny43IDgzLjcgODIuMyA3OC40IDg0LjUgNzUuNUM4NS4yIDc0LjYgODYuMCA3My42IDg2LjQgNzMuMkM4Ni43IDcyLjkgODcuMCA3Mi4zIDg3LjAgNzIuMEM4Ny4wIDcxLjcgODcuMyA3MS4zIDg3LjcgNzEuMkM4OS40IDcwLjYgOTMuNiA2MC45IDk1LjYgNTMuMEM5OC44IDQwLjYgOTkuMSAzOC41IDk4LjkgMzEuMEM5OC41IDIwLjYgOTYuMCAxNC42IDkwLjYgMTEuNkM4OS4zIDEwLjkgODEuNyAxMC44IDgxLjMgMTEuNUM4MS4xIDExLjggODAuNiAxMi4wIDgwLjIgMTIuMEM3OS4zIDEyLjAgNzQuOCAxNS4wIDcyLjQgMTcuMUM2OS4yIDIwLjEgNjEuMCAzMS4yIDYwLjIgMzMuN0M2MC4wIDM0LjMgNTkuNSAzNS4yIDU5LjAgMzUuOEM1OC4xIDM2LjggNTYuOSA0MC42IDU2LjAgNDUuMkM1NS40IDQ4LjAgNTUuOCA1Ni4yIDU2LjUgNTcuNUM1Ny42IDU5LjYgNTYuMiA1OS41IDU0LjEgNTcuNUM1MC40IDUzLjYgNTAuNyA0NC41IDU0LjggMzUuMEM1NS44IDMyLjcgNTcuMCAzMC4yIDU3LjUgMjkuNUM1OC4wIDI4LjggNTkuMiAyNy4wIDYwLjIgMjUuNUM2Mi42IDIxLjkgNjkuNCAxMy44IDcxLjAgMTIuNUM3Ni40IDguNSA3OC4wIDcuNCA4MS40IDUuOEM4My41IDQuNyA4NS42IDMuNyA4Ni4xIDMuNEM4Ni42IDMuMiA4Ny40IDMuMCA4OC4wIDMuMEM4OC41IDMuMCA4OS4xIDIuOCA4OS4yIDIuNkM5MC4zIDAuNyAxMDUuNyAwLjggMTA3LjcgMi42QzEwOC4wIDIuOCAxMDguNiAzLjAgMTA5LjAgMy4wQzEwOS41IDMuMCAxMTEuMyA0LjMgMTEzLjEgNi4wQzExNi41IDkuMSAxMTkuMiAxMy40IDEyMS4wIDE4LjhDMTIxLjYgMjAuNCAxMjIuNCAyMS45IDEyMi44IDIyLjNDMTIzLjkgMjMuMCAxMjQuNCAyOS4wIDEyNC4zIDQwLjJDMTI0LjIgNDguMCAxMjQuMSA0OC40IDEyMi40IDUzLjJDMTE4LjkgNjMuMCAxMTYuMiA2OC45IDExNC4wIDcxLjNDMTEzLjQgNzEuOCAxMTMuMCA3Mi41IDExMy4wIDcyLjdDMTEzLjAgNzMuMSAxMDkuMSA3Ny45IDEwNi4zIDgxLjBDMTAyLjggODQuOCAxMDEuMyA4OC43IDEwMC41IDk1LjdDMTAwLjIgOTguMiA5OS44IDEwMC44IDk5LjUgMTAxLjVDOTkuMyAxMDIuMiA5OC45IDEwNC4wIDk4LjUgMTA1LjVDOTguMiAxMDcuMCA5Ny43IDEwOS4yIDk3LjUgMTEwLjRDOTcuMiAxMTEuNSA5Ni44IDExMy42IDk2LjUgMTE0LjlDOTYuMiAxMTYuMiA5NS43IDExOC4wIDk1LjUgMTE5LjBDOTUuMCAxMjEuMCA5NC4yIDEyNC43IDkzLjUgMTI3LjhDOTIuOCAxMzAuOCA5Mi4wIDEzNC41IDkxLjUgMTM2LjVDOTEuMSAxMzguMyA5MC4zIDE0MS41IDg5LjQgMTQ1LjVDODkuMiAxNDYuNyA4OC43IDE0OC41IDg4LjUgMTQ5LjVDODguMyAxNTAuNSA4Ny44IDE1Mi4zIDg3LjYgMTUzLjVDODcuMyAxNTQuNyA4Ni44IDE1Ni44IDg2LjUgMTU4LjFDODYuMiAxNTkuNCA4NS44IDE2MS42IDg1LjUgMTYyLjlDODUuMiAxNjQuMiA4NC43IDE2Ni4wIDg0LjUgMTY3LjBDODQuMCAxNjkuMiA4My4xIDE3Mi44IDgxLjQgMTgwLjVDODEuMiAxODEuNyA4MC43IDE4My41IDgwLjUgMTg0LjVDODAuMyAxODUuNSA3OS44IDE4Ny4zIDc5LjYgMTg4LjVDNzguNyAxOTIuNSA3Ny45IDE5NS43IDc3LjUgMTk3LjVDNzcuMyAxOTguNSA3Ni44IDIwMC4zIDc2LjYgMjAxLjVDNzYuMyAyMDIuNyA3NS44IDIwNC44IDc1LjUgMjA2LjFDNzUuMiAyMDcuNCA3NC44IDIwOS42IDc0LjUgMjEwLjlDNzQuMiAyMTIuMiA3My43IDIxNC4wIDczLjUgMjE1LjBDNzMuMyAyMTYuMCA3Mi44IDIxNy45IDcyLjUgMjE5LjJDNzEuMyAyMjQuNiA3MC44IDIyNS44IDY5LjYgMjI2LjlDNjguOCAyMjcuNSA2OC4wIDIyOC4wIDY3LjYgMjI4LjBDNjcuMyAyMjguMCA2Ni4yIDIyOC40IDY1LjIgMjI5LjBDNjQuMyAyMjkuNiA2Mi45IDIzMC4wIDYyLjIgMjMwLjBDNjEuNiAyMzAuMCA2MS4wIDIzMC4yIDYxLjAgMjMwLjVDNjEuMCAyMzAuOCA2MC4xIDIzMS4wIDU5LjAgMjMxLjBDNTcuOSAyMzEuMCA1Ni45IDIzMS4yIDU2LjggMjMxLjVDNTYuNiAyMzEuOCA1NC41IDIzMi4wIDUyLjIgMjMyLjBMNDcuOSAyMzIuMEw0OC4yIDIzMC4xWk04NTEuMyAyMjcuN0M4NTAuNSAyMjYuOCA4NTEuMSAyMjUuNSA4NTMuMCAyMjQuM0M4NTQuMSAyMjMuNiA4NTUuMSAyMjMuMCA4NTUuMyAyMjMuMEM4NTUuNiAyMjMuMCA4NzAuMCAyMTMuNCA4NzEuNCAyMTIuM0M4NzEuOSAyMTEuOSA4NzQuMyAyMTAuMSA4NzYuOCAyMDguMkM4OTEuNSAxOTcuMiA5MDcuNiAxODIuNSA5MTkuMyAxNjkuM0M5MjEuMiAxNjcuMiA5MjIuOSAxNjUuMiA5MjMuMSAxNjQuOUM5MjMuNCAxNjQuMyA5MjMuOCAxNjQuNSA5MzIuMCAxNjkuNEM5MzUuNCAxNzEuNSA5MzkuMCAxNzMuNiA5MzkuOCAxNzQuMEM5NDIuOCAxNzUuNyA5NDMuNSAxNzYuMiA5NDMuNSAxNzYuOUM5NDMuNSAxNzcuOSA5NDAuNyAxNzkuMCA5MzguMSAxNzkuMEM5MzYuMCAxNzkuMCA5MzUuNSAxNzkuMyA5MzMuNCAxODEuM0M5MzIuMCAxODIuNSA5MzAuMSAxODQuMSA5MjkuMSAxODQuOUM5MjguMSAxODUuNiA5MjcuMSAxODYuNCA5MjcuMCAxODYuNUM5MjQuNiAxODkuMiA5MDIuNiAyMDMuOCA4OTEuOCAyMDkuOEM4ODguOCAyMTEuNSA4NzAuMiAyMjAuNyA4NjguMiAyMjEuNUM4NjcuNyAyMjEuNyA4NjYuNSAyMjIuMiA4NjUuNSAyMjIuN0M4NjMuMyAyMjMuNiA4NjEuNyAyMjQuMyA4NTcuMCAyMjYuMEM4NTQuOSAyMjYuOCA4NTIuOSAyMjcuNSA4NTIuNSAyMjcuN0M4NTIuMCAyMjcuOSA4NTEuNSAyMjcuOSA4NTEuMyAyMjcuN1pNMTAwOS4xIDIyNy4wQzEwMDMuMyAyMjUuNSA5OTkuMCAyMjEuNyA5OTUuNCAyMTQuOEM5OTQuNiAyMTMuMyA5OTQuMyAyMTMuMCA5OTQuMSAyMTMuNkM5OTMuOSAyMTQuOCA5OTQuOCAyMTcuNyA5OTYuMyAyMjAuNUM5OTcuOSAyMjMuMyA5OTcuNiAyMjMuNSA5OTUuMyAyMjEuMEM5OTEuNSAyMTYuNyA5OTAuMCAyMTIuNSA5ODkuNyAyMDQuNUM5ODkuNSAxOTcuNiA5ODguOCAxOTQuMSA5ODYuNSAxODkuNUM5ODMuMCAxODIuMyA5NzcuNSAxNzcuMCA5NzAuOSAxNzQuOEM5NjkuNSAxNzQuNCA5NjkuOCAxNzMuOCA5NzIuNCAxNzEuN0M5NzMuNyAxNzAuNiA5NzQuOCAxNjkuNiA5NzQuOSAxNjkuNEM5NzUuMiAxNjguNiA5NzYuOCAxNjkuMCA5NzkuNyAxNzAuNUM5ODYuMyAxNzMuOSA5OTAuOSAxNzguNiA5OTMuOSAxODUuMEM5OTQuOCAxODcuMCA5OTYuMiAxODkuNSA5OTcuMCAxOTAuNUM5OTcuOCAxOTEuNSA5OTkuMiAxOTQuMiAxMDAwLjAgMTk2LjZDMTAwMC45IDE5OC45IDEwMDEuOSAyMDEuMSAxMDAyLjIgMjAxLjVDMTAwMi42IDIwMS45IDEwMDMuOCAyMDMuOCAxMDA1LjAgMjA1LjhDMTAwOC41IDIxMS42IDEwMTAuNSAyMTMuMyAxMDE0LjYgMjE0LjBDMTAxOS4zIDIxNC44IDEwMjIuMiAyMTQuNSAxMDI1LjggMjEyLjdDMTAyOS42IDIxMC43IDEwMzIuMCAyMDcuNyAxMDMyLjAgMjA1LjBDMTAzMi4wIDIwMy45IDEwMzIuMyAyMDIuNiAxMDMyLjYgMjAyLjFDMTAzMy45IDIwMC4wIDEwMzAuMiAxOTUuNyAxMDI0LjkgMTkzLjBDMTAxOC4wIDE4OS40IDEwMTMuMyAxODAuNCAxMDE1LjUgMTc0LjlDMTAxOC4yIDE2OC4zIDEwMjYuNCAxNjMuNSAxMDMyLjMgMTY1LjFDMTAzNC45IDE2NS44IDEwMzUuNyAxNjguMyAxMDM0LjUgMTcxLjlDMTAzMy43IDE3NC4wIDEwMzMuMyAxNzMuOSAxMDMyLjYgMTcxLjZDMTAzMS41IDE2OC4zIDEwMzAuNyAxNjcuNyAxMDI3LjYgMTY3LjlDMTAyNi4zIDE2OC4wIDEwMjIuMSAxNzIuMiAxMDIwLjQgMTc1LjFDMTAxNi4yIDE4Mi40IDEwMTguNCAxODcuOSAxMDI3LjQgMTkyLjRDMTAyOS4xIDE5My4zIDEwMzAuOCAxOTQuMCAxMDMxLjIgMTk0LjBDMTAzMi42IDE5NC4wIDEwMzUuMCAxOTYuNiAxMDM2LjAgMTk5LjNDMTAzNy43IDIwMy45IDEwMzcuMSAyMTEuNyAxMDM0LjcgMjE1LjNDMTAzNC4zIDIxNi4wIDEwMzQuMCAyMTYuOCAxMDM0LjAgMjE3LjJDMTAzNC4wIDIxNy43IDEwMzMuOCAyMTguMCAxMDMzLjYgMjE4LjBDMTAzMy40IDIxOC4wIDEwMzIuNiAyMTguOSAxMDMxLjggMjIwLjFDMTAyOC45IDIyMy45IDEwMjQuMyAyMjYuNCAxMDE3LjggMjI3LjVDMTAxMy45IDIyOC4yIDEwMTMuNCAyMjguMSAxMDA5LjEgMjI3LjBaTTExMzkuOCAyMjcuNUMxMTM4LjAgMjI2LjggMTEzNy4wIDIyNS4yIDExMzYuMyAyMjIuMEwxMTM1LjcgMjE4LjlMMTEzNC40IDIyMC4wQzExMjMuNyAyMjguNCAxMTE2LjcgMjE3LjkgMTEyNi4wIDIwNy4zQzExMzAuOSAyMDEuOCAxMTMxLjIgMTk0LjggMTEyNi45IDE5MC4yQzExMjMuOCAxODYuOSAxMTMyLjAgMTg5LjkgMTEzOC45IDE5NC42QzExNDIuMSAxOTYuOCAxMTQ1LjcgMjAwLjYgMTE0Ny42IDIwMy44QzExNTIuOSAyMTIuNyAxMTUyLjYgMjI0LjEgMTE0Ni45IDIyNy4wQzExNDUuMCAyMjguMCAxMTQxLjUgMjI4LjMgMTEzOS44IDIyNy41Wk0xMzQuOCAyMjMuNUMxMzQuNiAyMjMuMiAxMzIuNiAyMjMuMCAxMzAuMiAyMjMuMEMxMjcuOSAyMjMuMCAxMjUuOSAyMjIuOCAxMjUuOCAyMjIuNUMxMjUuNiAyMjIuMiAxMjQuNCAyMjIuMCAxMjMuMiAyMjIuMEMxMjIuMCAyMjIuMCAxMjEuMCAyMjEuOCAxMjEuMCAyMjEuNUMxMjEuMCAyMjEuMiAxMjAuMiAyMjEuMCAxMTkuMyAyMjEuMEMxMTguMyAyMjEuMCAxMTcuNCAyMjAuOCAxMTcuMiAyMjAuNUMxMTcuMSAyMjAuMiAxMTYuNSAyMjAuMCAxMTYuMCAyMjAuMEMxMTUuNCAyMjAuMCAxMTQuNiAyMTkuOCAxMTQuMSAyMTkuNUMxMTMuNiAyMTkuMyAxMTIuNSAyMTguOCAxMTEuNiAyMTguNEMxMTAuNyAyMTguMSAxMTAuMCAyMTcuNiAxMTAuMCAyMTcuNEMxMTAuMCAyMTcuMiAxMDkuNyAyMTcuMCAxMDkuMyAyMTcuMEMxMDcuOSAyMTcuMCAxMDIuMCAyMTAuNSAxMDIuMCAyMDkuMEMxMDIuMCAyMDguNiAxMDEuNiAyMDcuOSAxMDEuMiAyMDcuNUMxMDAuMCAyMDYuMSA5OS40IDE5Ny45IDEwMC4zIDE5NC4yQzEwMC42IDE5Mi45IDEwMS4xIDE5MC40IDEwMS41IDE4OC44QzEwMS45IDE4Ny4xIDEwMi42IDE4NS4zIDEwMy4xIDE4NC43QzEwMy42IDE4NC4yIDEwNC4wIDE4My4yIDEwNC4wIDE4Mi42QzEwNC4wIDE4Mi4wIDEwNC41IDE4MS4xIDEwNS4wIDE4MC41QzEwNS41IDE4MC4wIDEwNi4wIDE3OS4xIDEwNi4wIDE3OC41QzEwNi4wIDE3OC4wIDEwNi43IDE3Ni44IDEwNy41IDE3NS45QzEwOC4zIDE3NS4wIDEwOS4wIDE3My45IDEwOS4wIDE3My41QzEwOS4wIDE3My4xIDEwOS43IDE3Mi4wIDExMC41IDE3MS4xQzExMS4zIDE3MC4yIDExMi4wIDE2OS4yIDExMi4wIDE2OS4wQzExMi4wIDE2OC43IDExMi43IDE2Ny44IDExMy41IDE2Ny4wQzExNC4zIDE2Ni4yIDExNS4wIDE2NS4zIDExNS4wIDE2NS4wQzExNS4wIDE2NC44IDExNS43IDE2My44IDExNi41IDE2Mi45QzExNy4zIDE2Mi4wIDExOC4wIDE2MS4xIDExOC4wIDE2MC45QzExOC4wIDE2MC43IDExOC45IDE1OS43IDEyMC4wIDE1OC42QzEyMS4xIDE1Ny40IDEyMi4wIDE1Ni4zIDEyMi4wIDE1Ni4wQzEyMi4wIDE1NS43IDEyMi45IDE1NC42IDEyNC4wIDE1My40QzEyNS4xIDE1Mi4zIDEyNi4wIDE1MS4yIDEyNi4wIDE1MS4wQzEyNi4wIDE1MC44IDEyNi43IDE1MC4xIDEyNy41IDE0OS41QzEyOC4zIDE0OC45IDEyOS4wIDE0OC4yIDEyOS4wIDE0OC4wQzEyOS4wIDE0Ny44IDEzMC4xIDE0Ni40IDEzMS41IDE0NS4wQzEzMi45IDE0My43IDEzNC4wIDE0Mi4zIDEzNC4wIDE0Mi4xQzEzNC4wIDE0MS45IDEzNC43IDE0MS4yIDEzNS41IDE0MC42QzEzNi4zIDE0MC4wIDEzNy4wIDEzOS4yIDEzNy4wIDEzOC45QzEzNy4wIDEzOC41IDEzNy45IDEzNy42IDEzOS4wIDEzNi44QzE0MC4xIDEzNi4xIDE0MS4wIDEzNS4yIDE0MS4wIDEzNS4wQzE0MS4wIDEzNC44IDE0My4wIDEzMi42IDE0NS40IDEzMC4xQzE0Ny45IDEyNy42IDE1MC4wIDEyNS4yIDE1MC4yIDEyNC44QzE1MC4zIDEyNC40IDE1MS4yIDEyMy41IDE1Mi4yIDEyMi45QzE1My4yIDEyMi4zIDE1NC4wIDEyMS40IDE1NC4wIDEyMS4wQzE1NC4wIDEyMC42IDE1NC45IDExOS43IDE1Ni4wIDExOS4wQzE1Ny4xIDExOC4zIDE1OC4wIDExNy40IDE1OC4wIDExNy4wQzE1OC4wIDExNi42IDE1OC45IDExNS42IDE2MC4wIDExNC45QzE2MS4xIDExNC4xIDE2Mi4wIDExMy4yIDE2Mi4wIDExMi45QzE2Mi4wIDExMi41IDE2Mi45IDExMS42IDE2NC4wIDExMC44QzE2NS4xIDExMC4wIDE2Ni4wIDEwOS4xIDE2Ni4wIDEwOC44QzE2Ni4wIDEwOC4zIDE2Ny43IDEwNi43IDE2OS42IDEwNS42QzE3MC40IDEwNS4yIDE3MS4wIDEwNC40IDE3MS4wIDEwNC4wQzE3MS4wIDEwMy42IDE3MS45IDEwMi42IDE3My4wIDEwMS44QzE3NC4xIDEwMS4xIDE3NS4wIDEwMC4yIDE3NS4wIDk5LjhDMTc1LjAgOTkuNSAxNzUuOSA5OC42IDE3Ny4wIDk3LjhDMTc4LjEgOTcuMCAxNzkuMCA5Ni4xIDE3OS4wIDk1LjlDMTc5LjAgOTUuMyAxNzkuNyA5NC43IDE4Mi4xIDkyLjhDMTgzLjIgOTIuMSAxODQuMCA5MS4yIDE4NC4wIDkwLjhDMTg0LjAgOTAuNSAxODQuOSA4OS42IDE4Ni4wIDg4LjhDMTg3LjEgODguMSAxODguMCA4Ny4yIDE4OC4wIDg2LjhDMTg4LjAgODYuNSAxODkuMSA4NS41IDE5MC41IDg0LjVDMTkxLjggODMuNSAxOTMuMCA4Mi40IDE5My4wIDgyLjBDMTkzLjAgODEuNiAxOTMuOSA4MC42IDE5NS4wIDc5LjlDMTk2LjEgNzkuMSAxOTcuMCA3OC4yIDE5Ny4wIDc3LjlDMTk3LjAgNzcuNSAxOTguMSA3Ni41IDE5OS41IDc1LjVDMjAwLjggNzQuNSAyMDIuMCA3My40IDIwMi4wIDczLjBDMjAyLjAgNzIuNiAyMDMuMiA3MS41IDIwNC41IDcwLjVDMjA1LjkgNjkuNSAyMDcuMCA2OC41IDIwNy4wIDY4LjJDMjA3LjAgNjcuOSAyMDcuOSA2Ny4wIDIwOS4wIDY2LjJDMjEwLjEgNjUuNCAyMTEuMCA2NC41IDIxMS4wIDY0LjJDMjExLjAgNjMuOCAyMTEuOCA2Mi45IDIxMi45IDYyLjJDMjE1LjMgNjAuMyAyMTYuMCA1OS43IDIxNi4wIDU5LjFDMjE2LjAgNTguOSAyMTYuOSA1OC4wIDIxOC4wIDU3LjJDMjE5LjEgNTYuNCAyMjAuMCA1NS42IDIyMC4wIDU1LjRDMjIwLjAgNTUuMiAyMDEuNSA1NS4wIDE3OC44IDU1LjBDMTM0LjQgNTUuMCAxMzUuOSA1NS4xIDEzNi44IDUyLjVDMTM3LjAgNTEuOCAxMzYuOSA1MS4yIDEzNi41IDUxLjBDMTM1LjkgNTAuNyAxMzUuOSA1MC4zIDEzNi40IDQ5LjNMMTM3LjAgNDguMEwxODAuOCA0OC4wQzIyMi4wIDQ4LjAgMjI0LjcgNDcuOSAyMjUuNCA0Ny4xQzIyNS45IDQ2LjYgMjI3LjEgNDUuNiAyMjguMSA0NC44QzIyOS44IDQzLjYgMjMxLjEgNDIuNCAyMzIuOCA0MC40QzIzMy4xIDQwLjAgMjMzLjkgMzkuMyAyMzQuNiAzOC44QzIzNS4yIDM4LjMgMjM2LjIgMzcuNCAyMzYuOCAzNi45TDIzNy45IDM1LjlMMjQwLjMgMzkuMUMyNDEuNyA0MC44IDI0My45IDQzLjQgMjQ1LjMgNDQuOEMyNDYuNiA0Ni4xIDI0OC40IDQ4LjEgMjQ5LjIgNDkuMkMyNTAuMCA1MC40IDI1MS45IDUyLjQgMjUzLjQgNTMuOUMyNTYuMSA1Ni41IDI1Ni42IDU4LjAgMjU0LjUgNTguMEMyNTQuMCA1OC4wIDI1My40IDU4LjIgMjUzLjIgNTguNUMyNTMuMSA1OC44IDI1Mi4zIDU5LjAgMjUxLjUgNTkuMEMyNTAuNyA1OS4wIDI1MC4wIDU5LjIgMjUwLjAgNTkuNUMyNTAuMCA1OS44IDI0OC43IDYwLjAgMjQ3LjAgNjAuMEMyNDUuMyA2MC4wIDI0NC4wIDYwLjIgMjQ0LjAgNjAuNUMyNDQuMCA2MC44IDI0My42IDYxLjAgMjQzLjEgNjEuMEMyNDIuNiA2MS4wIDI0MS43IDYxLjUgMjQxLjIgNjIuMEMyMzguMyA2NS4xIDIzNi42IDY2LjcgMjM1LjQgNjcuNEMyMzQuNiA2Ny44IDIzNC4wIDY4LjYgMjM0LjAgNjkuMEMyMzQuMCA2OS40IDIzMy40IDcwLjIgMjMyLjYgNzAuNkMyMzEuOSA3MS4wIDIyOS41IDczLjEgMjI3LjMgNzUuMkMyMjUuMSA3Ny40IDIyMi44IDc5LjQgMjIyLjIgNzkuOEMyMjEuNSA4MC4zIDIyMS4wIDgwLjggMjIxLjAgODEuMUMyMjEuMCA4MS43IDIxOS4zIDgzLjMgMjE3LjQgODQuNEMyMTYuNiA4NC44IDIxNi4wIDg1LjYgMjE2LjAgODYuMEMyMTYuMCA4Ni40IDIxNS4yIDg3LjMgMjE0LjMgODcuOUMyMTIuOCA4OC45IDIxMS43IDg5LjkgMjA5LjIgOTIuNUMyMDYuNSA5NS4zIDE5Ni4wIDEwNS4zIDE5NS4xIDEwNS45QzE5NC41IDEwNi4zIDE5NC4wIDEwNi44IDE5NC4wIDEwNy4xQzE5NC4wIDEwNy43IDE5My40IDEwOC4zIDE5MC45IDExMC4yQzE4OS44IDExMC45IDE4OS4wIDExMS44IDE4OS4wIDExMi4yQzE4OS4wIDExMi41IDE4OC4xIDExMy40IDE4Ny4wIDExNC4yQzE4NS45IDExNS4wIDE4NS4wIDExNS45IDE4NS4wIDExNi4yQzE4NS4wIDExNi41IDE4My45IDExNy41IDE4Mi41IDExOC41QzE4MS4yIDExOS41IDE4MC4wIDEyMC42IDE4MC4wIDEyMS4wQzE4MC4wIDEyMS40IDE3OS4xIDEyMi40IDE3OC4wIDEyMy4xQzE3Ni45IDEyMy45IDE3Ni4wIDEyNC44IDE3Ni4wIDEyNS4xQzE3Ni4wIDEyNS41IDE3NS4xIDEyNi40IDE3NC4wIDEyNy4yQzE3Mi45IDEyOC4wIDE3Mi4wIDEyOC45IDE3Mi4wIDEyOS4xQzE3Mi4wIDEyOS43IDE3MS4xIDEzMC42IDE2OS40IDEzMS43QzE2OC42IDEzMi4yIDE2OC4wIDEzMi44IDE2OC4wIDEzMy4xQzE2OC4wIDEzMy4zIDE2Ni42IDEzNS4wIDE2NC45IDEzNi43QzE2My4yIDEzOC41IDE2MS41IDE0MC4zIDE2MS4yIDE0MC42QzE2MC45IDE0MS4wIDE2MC4xIDE0MS43IDE1OS4zIDE0Mi4yQzE1OC42IDE0Mi44IDE1OC4wIDE0My41IDE1OC4wIDE0My44QzE1OC4wIDE0NC4xIDE1Ny4zIDE0NC44IDE1Ni41IDE0NS40QzE1NS43IDE0Ni4wIDE1NS4wIDE0Ni43IDE1NS4wIDE0Ny4wQzE1NS4wIDE0Ny4yIDE1My45IDE0OC42IDE1Mi41IDE1MC4wQzE1MS4xIDE1MS4zIDE1MC4wIDE1Mi43IDE1MC4wIDE1My4wQzE1MC4wIDE1My4yIDE0OS4zIDE1My44IDE0OC41IDE1NC4zQzE0Ny43IDE1NC44IDE0Ny4wIDE1NS42IDE0Ny4wIDE1Ni4wQzE0Ny4wIDE1Ni41IDE0Ni40IDE1Ny4xIDE0NS44IDE1Ny41QzE0NS4xIDE1Ny45IDE0NC40IDE1OC42IDE0NC4yIDE1OS4xQzE0NC4xIDE1OS42IDE0My43IDE2MC4wIDE0My41IDE2MC4wQzE0My4yIDE2MC4wIDE0My4wIDE2MC4zIDE0My4wIDE2MC43QzE0My4wIDE2MS4xIDE0Mi4zIDE2Mi4wIDE0MS41IDE2Mi42QzE0MC43IDE2My4yIDE0MC4wIDE2NC4wIDE0MC4wIDE2NC4zQzE0MC4wIDE2NC43IDEzOS44IDE2NS4wIDEzOS41IDE2NS4wQzEzOS4yIDE2NS4wIDEzOS4wIDE2NS4zIDEzOS4wIDE2NS43QzEzOS4wIDE2Ni4xIDEzOC42IDE2Ni43IDEzOC4wIDE2Ny4wQzEzNy40IDE2Ny4zIDEzNy4wIDE2Ny43IDEzNy4wIDE2OC4wQzEzNy4wIDE2OC4zIDEzNi4xIDE2OS40IDEzNS4wIDE3MC42QzEzMy45IDE3MS43IDEzMy4wIDE3My4wIDEzMy4wIDE3My4zQzEzMy4wIDE3My43IDEzMi44IDE3NC4wIDEzMi41IDE3NC4wQzEzMi4zIDE3NC4wIDEzMS45IDE3NC43IDEzMS42IDE3NS41QzEzMS4zIDE3Ni4zIDEzMC44IDE3Ny4wIDEzMC41IDE3Ny4wQzEzMC4yIDE3Ny4wIDEzMC4wIDE3Ny40IDEzMC4wIDE3OC4wQzEzMC4wIDE3OC42IDEyOS44IDE3OS4wIDEyOS41IDE3OS4wQzEyOS4yIDE3OS4wIDEyOC43IDE3OS43IDEyOC40IDE4MC41QzEyOC4xIDE4MS4zIDEyNy43IDE4Mi4wIDEyNy41IDE4Mi4wQzEyNy4yIDE4Mi4wIDEyNy4wIDE4Mi40IDEyNy4wIDE4Mi44QzEyNy4wIDE4My4zIDEyNi42IDE4NC4xIDEyNi4xIDE4NC42QzEyNS4wIDE4NS45IDEyMy41IDE5Mi4wIDEyNC4xIDE5Mi45QzEyNC40IDE5My4yIDEyNC40IDE5My43IDEyNC4yIDE5NC4wQzEyNC4wIDE5NC40IDEyNC4xIDE5NC44IDEyNC4zIDE5NC45QzEyNC42IDE5NS4xIDEyNS4wIDE5NS45IDEyNS4zIDE5Ni43QzEyNS41IDE5Ny41IDEyNi4yIDE5OC40IDEyNi44IDE5OC43QzEyNy4zIDE5OS4wIDEyNy45IDE5OS40IDEyOC4wIDE5OS41QzEyOC44IDIwMC4zIDEzMC43IDIwMS4wIDEzMi4wIDIwMS4wQzEzMi44IDIwMS4wIDEzMy42IDIwMS4yIDEzMy44IDIwMS41QzEzMy45IDIwMS44IDEzNS40IDIwMi4wIDEzNy4wIDIwMi4wQzEzOC42IDIwMi4wIDE0MC4xIDIwMi4yIDE0MC4yIDIwMi41QzE0MC41IDIwMi44IDE1MS43IDIwMy4wIDE3Mi4yIDIwMy4wQzE5Mi44IDIwMy4wIDIwNC4wIDIwMi44IDIwNC4yIDIwMi41QzIwNC40IDIwMi4yIDIwNS44IDIwMi4wIDIwNy4zIDIwMi4wQzIwOS4wIDIwMi4wIDIxMC42IDIwMS43IDIxMS44IDIwMS4wQzIxMi43IDIwMC40IDIxMy45IDIwMC4wIDIxNC4zIDIwMC4wQzIxNC43IDIwMC4wIDIxNS4wIDE5OS43IDIxNS4wIDE5OS4zQzIxNS4wIDE5OC45IDIxNS43IDE5OC4xIDIxNi41IDE5Ny41QzIxNy4zIDE5Ni45IDIxOC4wIDE5Ni4yIDIxOC4wIDE5NS45QzIxOC4wIDE5NS40IDIxOC44IDE5NC40IDIyMC4xIDE5My4xQzIyMC42IDE5Mi42IDIyMS4wIDE5MS45IDIyMS4wIDE5MS40QzIyMS4wIDE5MC45IDIyMS43IDE4OS44IDIyMi41IDE4OC45QzIyMy4zIDE4OC4wIDIyNC4wIDE4Ni45IDIyNC4wIDE4Ni41QzIyNC4wIDE4Ni4wIDIyNC40IDE4NS4yIDIyNS4wIDE4NC44QzIyNS41IDE4NC4zIDIyNi4wIDE4My40IDIyNi4wIDE4Mi45QzIyNi4wIDE4Mi40IDIyNi4yIDE4Mi4wIDIyNi41IDE4Mi4wQzIyNi43IDE4Mi4wIDIyNy4yIDE4MS4xIDIyNy42IDE4MC4wQzIyNy45IDE3OC45IDIyOC4zIDE3OC4wIDIyOC42IDE3OC4wQzIyOC44IDE3OC4wIDIyOS4wIDE3Ny43IDIyOS4wIDE3Ny4zQzIyOS4wIDE3Ni45IDIyOS41IDE3Ni4xIDIzMC4wIDE3NS40QzIzMC42IDE3NC43IDIzMS4wIDE3My42IDIzMS4wIDE3My4wQzIzMS4wIDE3Mi41IDIzMS40IDE3MS42IDIzMi4wIDE3MS4xQzIzMi42IDE3MC43IDIzMy4wIDE2OS43IDIzMy4wIDE2OC45QzIzMy4wIDE2OC4wIDIzMy40IDE2Ny4zIDIzNC4wIDE2Ny4wQzIzNC42IDE2Ni43IDIzNS4wIDE2Ni4wIDIzNS4wIDE2NS4xQzIzNS4wIDE2NC4zIDIzNS40IDE2My40IDIzNS45IDE2Mi45QzIzNi41IDE2Mi41IDIzNy4wIDE2MS44IDIzNy4xIDE2MS41QzIzNy4yIDE2MS4xIDIzNy43IDE2MS4wIDIzOC4xIDE2MS4xQzIzOC44IDE2MS40IDIzOC44IDE2MS43IDIzOC40IDE2My4zQzIzNy41IDE2Ni43IDIzNy4xIDE2OC4zIDIzNS41IDE3NS44QzIzNC4zIDE4MS4yIDIzMy45IDE4Mi45IDIzMy41IDE4NC41QzIzMy4wIDE4Ni43IDIzMi4yIDE4OS45IDIzMS41IDE5My41QzIzMS4xIDE5NS4wIDIzMC43IDE5Ni43IDIzMC41IDE5Ny4zQzIyOS45IDE5OC44IDIzMi4yIDIwMS4wIDIzNC40IDIwMS4wQzIzNC45IDIwMS4wIDIzNi4xIDIwMS43IDIzNy4xIDIwMi42QzIzOS4yIDIwNC43IDIzOS44IDIwOS40IDIzOC4wIDIxMC45QzIzNy40IDIxMS4zIDIzNy4wIDIxMi4wIDIzNy4wIDIxMi40QzIzNy4wIDIxMi43IDIzNi44IDIxMy4wIDIzNi41IDIxMy4wQzIzNi4yIDIxMy4wIDIzNi4wIDIxMy4zIDIzNi4wIDIxMy43QzIzNi4wIDIxNC41IDIzMy45IDIxNi4wIDIzMi45IDIxNi4wQzIzMi41IDIxNi4wIDIzMS45IDIxNi40IDIzMS41IDIxNy4wQzIzMS4xIDIxNy42IDIzMC41IDIxOC4wIDIzMC4xIDIxOC4wQzIyOS44IDIxOC4wIDIyOS4wIDIxOC4yIDIyOC41IDIxOC41QzIyNy45IDIxOC44IDIyNy4xIDIxOS4yIDIyNi41IDIxOS41QzIyNi4wIDIxOS44IDIyNS4xIDIyMC4wIDIyNC41IDIyMC4wQzIyNC4wIDIyMC4wIDIyMy40IDIyMC4yIDIyMy4yIDIyMC41QzIyMy4xIDIyMC44IDIyMS44IDIyMS4wIDIyMC41IDIyMS4wQzIxOS4xIDIyMS4wIDIxOC4wIDIyMS4yIDIxOC4wIDIyMS41QzIxOC4wIDIyMS44IDIxNi43IDIyMi4wIDIxNS4wIDIyMi4wQzIxMy40IDIyMi4wIDIxMS45IDIyMi4yIDIxMS44IDIyMi41QzIxMS42IDIyMi44IDIwOS4zIDIyMy4wIDIwNi44IDIyMy4wQzIwNC4yIDIyMy4wIDIwMS45IDIyMy4yIDIwMS44IDIyMy41QzIwMS41IDIyMy44IDE4OS44IDIyNC4wIDE2OC4yIDIyNC4wQzE0Ni43IDIyNC4wIDEzNS4wIDIyMy44IDEzNC44IDIyMy41Wk00LjAgMTkwLjBDNC4wIDE4OS41IDQuMiAxODkuMCA0LjUgMTg5LjBDNC44IDE4OS4wIDUuMCAxODkuMyA1LjAgMTg5LjdDNS4wIDE5MC4xIDQuOCAxOTAuNiA0LjUgMTkwLjhDNC4yIDE5MC45IDQuMCAxOTAuNiA0LjAgMTkwLjBaTTEwMzAuOCAxODYuMUMxMDMxLjkgMTg1LjEgMTAzMy40IDE4NC40IDEwMzYuMiAxODMuNUMxMDM5LjYgMTgyLjUgMTA0MS41IDE4MC4wIDEwNDEuOCAxNzYuNkMxMDQyLjEgMTczLjEgMTAzOS41IDE3MS45IDEwMzYuNSAxNzQuMEMxMDM0LjcgMTc1LjMgMTAzNC41IDE3NC42IDEwMzYuMSAxNzMuMUMxMDM5LjIgMTcwLjMgMTA0NS4wIDE2OS4xIDEwNDYuNiAxNzAuOUMxMDQ3LjUgMTcxLjggMTA0Ny4zIDE3NS43IDEwNDYuNCAxNzYuM0MxMDQ2LjIgMTc2LjQgMTA0Ni4wIDE3Ni45IDEwNDYuMCAxNzcuNEMxMDQ2LjAgMTgwLjAgMTA0MC4xIDE4NS4wIDEwMzcuMCAxODUuMEMxMDM1LjMgMTg1LjAgMTAzMS44IDE4Ni4wIDEwMzEuMiAxODYuN0MxMDMxLjAgMTg2LjggMTAzMC42IDE4Ny4wIDEwMzAuMyAxODcuMEMxMDMwLjAgMTg3LjAgMTAzMC4yIDE4Ni42IDEwMzAuOCAxODYuMVpNNC4wIDE3Ny41QzQuMCAxNzYuNiA0LjEgMTc2LjQgNC42IDE3Ni45QzUuMSAxNzcuNCA1LjEgMTc3LjYgNC42IDE3OC4xQzQuMSAxNzguNiA0LjAgMTc4LjQgNC4wIDE3Ny41Wk00LjcgMTc0LjZDNC44IDE3My45IDUuMiAxNzEuNCA1LjUgMTY5LjJDNi4xIDE2NC43IDYuOSAxNjAuOSA4LjggMTUyLjJDOS41IDE0OC45IDEwLjIgMTQ1LjkgMTAuMiAxNDUuNUMxMC4zIDE0NS4xIDEwLjUgMTQ0LjQgMTAuNiAxNDQuMEMxMC44IDE0My42IDExLjAgMTQyLjcgMTEuMiAxNDIuMEMxMi4xIDEzNy41IDEzLjIgMTMzLjAgMTMuOCAxMzEuMkMxNC4yIDEzMC4yIDE0LjUgMTI4LjggMTQuNSAxMjguMkMxNC41IDEyNy43IDE0LjkgMTI2LjggMTUuMyAxMjYuM0MxNS43IDEyNS43IDE2LjAgMTI0LjggMTYuMCAxMjQuMUMxNi4wIDEyMy41IDE2LjQgMTIyLjAgMTcuMCAxMjAuOUMxNy42IDExOS43IDE4LjAgMTE4LjQgMTguMCAxMTcuOUMxOC4wIDExNi4yIDIxLjMgMTEwLjEgMjMuNSAxMDcuN0MyNS4zIDEwNS45IDI3LjEgMTA1LjAgMjkuNSAxMDUuMEMzMi4xIDEwNS4wIDMyLjEgMTA1LjcgMjkuMiAxMDkuMkMyOC4wIDExMC43IDI3LjAgMTEyLjEgMjcuMCAxMTIuNEMyNy4wIDExMi42IDI2LjUgMTEzLjMgMjYuMCAxMTMuOEMyNS40IDExNC4yIDI1LjAgMTE0LjkgMjUuMCAxMTUuM0MyNS4wIDExNS42IDI0LjYgMTE2LjQgMjQuMCAxMTcuMUMyMy41IDExNy44IDIyLjIgMTIwLjIgMjEuMiAxMjIuNkMyMC4yIDEyNC45IDE5LjAgMTI3LjcgMTguNCAxMjguOUMxNy45IDEzMC4wIDE3LjMgMTMxLjcgMTcuMiAxMzIuNkMxNy4wIDEzMy41IDE2LjUgMTM1LjAgMTYuMCAxMzYuMEMxNS41IDEzNy4wIDE1LjAgMTM4LjUgMTQuOCAxMzkuNUMxNC42IDE0MC41IDE0LjEgMTQxLjcgMTMuOCAxNDIuMkMxMy40IDE0Mi44IDEzLjAgMTQzLjkgMTIuOSAxNDQuOEMxMi43IDE0NS42IDEyLjMgMTQ3LjIgMTIuMCAxNDguMkMxMS43IDE0OS4zIDExLjMgMTUwLjggMTEuMiAxNTEuNUMxMS4wIDE1Mi4yIDEwLjcgMTUzLjIgMTAuNSAxNTMuOEMxMC4zIDE1NC4zIDEwLjAgMTU1LjMgOS44IDE1Ni4wQzkuNyAxNTYuNyA5LjIgMTU4LjcgOC43IDE2MC41QzguMyAxNjIuMyA3LjMgMTY2LjUgNi42IDE2OS45QzUuOSAxNzMuMiA1LjEgMTc2LjAgNC44IDE3Ni4wQzQuNiAxNzYuMCA0LjUgMTc1LjQgNC43IDE3NC42Wk04OTIuMiAxNjQuMUM4OTIuNCAxNjMuNiA4OTIuOCAxNjIuMiA4OTMuMCAxNjEuMEM4OTMuMyAxNTkuOCA4OTMuOSAxNTYuOCA4OTQuNSAxNTQuNUM4OTUuMSAxNTIuMiA4OTUuOCAxNDkuMSA4OTYuMSAxNDcuOEM4OTcuMCAxNDMuNCA4OTcuNCAxNDEuOSA4OTguNSAxMzcuMEM4OTkuMSAxMzQuNCA4OTkuOCAxMzEuNSA5MDAuMCAxMzAuNUM5MDAuMiAxMjkuNSA5MDEuMSAxMjUuNiA5MDIuMCAxMjEuOEM5MDIuOSAxMTcuOSA5MDMuOCAxMTQuMCA5MDQuMCAxMTMuMEM5MDQuMiAxMTIuMCA5MDQuOSAxMDkuMSA5MDUuNSAxMDYuNUM5MDYuNyAxMDEuNiA5MDcuMCA5OS45IDkwNy45IDk2LjBDOTA4LjIgOTQuOCA5MDguOSA5MS42IDkwOS41IDg5LjBDOTEwLjEgODYuNCA5MTAuOCA4My41IDkxMS4wIDgyLjVDOTExLjIgODEuNSA5MTIuMSA3Ny42IDkxMy4wIDczLjhDOTEzLjkgNjkuOSA5MTQuOCA2Ni4wIDkxNC45IDY1LjFDOTE1LjIgNjIuNyA5MTUuOCA2Mi43IDkyMC44IDY1LjBDOTIzLjIgNjYuMSA5MjYuMCA2Ny40IDkyNy4wIDY3LjlDOTI4LjAgNjguMyA5MjkuOSA2OS4yIDkzMS4yIDY5LjhMOTMzLjcgNzEuMEw5NzUuMSA3MS4wTDEwMTYuNiA3MS4wTDEwMjAuMiA2Ny45QzEwMjIuMSA2Ni4yIDEwMjQuNiA2My45IDEwMjUuNyA2Mi45QzEwMjguMCA2MC43IDEwMjguMyA2MC43IDEwMjkuNCA2MS45QzEwMjkuOSA2Mi40IDEwMzMuNCA2NS43IDEwMzcuMiA2OS4zTDEwNDQuMSA3NS43TDEwNDIuNyA3Ni44QzEwNDIuMCA3Ny40IDEwNDAuMiA3OC4zIDEwMzguNyA3OC43QzEwMzUuNyA3OS43IDEwMzUuMyA4MC4xIDEwMzQuOCA4Mi41QzEwMzQuNSA4NC4xIDEwMzQuMiA4NS40IDEwMzMuMSA5MC40QzEwMzIuOCA5MS40IDEwMzIuMyA5My41IDEwMzIuMCA5NS4wQzEwMzEuNyA5Ni41IDEwMzEuMiA5OC42IDEwMzAuOSA5OS42QzEwMzAuNyAxMDAuNyAxMDMwLjMgMTAyLjMgMTAzMC4xIDEwMy40QzEwMjkuOCAxMDQuNCAxMDI5LjMgMTA2LjUgMTAyOS4wIDEwOC4wQzEwMjguMCAxMTIuNyAxMDI3LjQgMTE1LjIgMTAyNy4wIDExNy4xQzEwMjYuNyAxMTguMiAxMDI2LjMgMTE5LjggMTAyNi4xIDEyMC45QzEwMjUuOCAxMjEuOSAxMDI1LjMgMTI0LjAgMTAyNS4wIDEyNS41QzEwMjMuNyAxMzEuNyAxMDIzLjEgMTM0LjIgMTAyMi4wIDEzOC41QzEwMjEuOCAxMzkuNSAxMDIxLjMgMTQxLjUgMTAyMS4wIDE0My4wQzEwMjAuNyAxNDQuNSAxMDIwLjIgMTQ2LjUgMTAyMC4wIDE0Ny41QzEwMTguOSAxNTIuMCAxMDE4LjUgMTUzLjkgMTAxOC4yIDE1NS43QzEwMTcuOCAxNTcuNyAxMDE2LjAgMTU5LjAgMTAxMS4wIDE2MC40QzEwMDkuOCAxNjAuOCAxMDA4LjMgMTYxLjMgMTAwNy43IDE2MS41QzEwMDcuMSAxNjEuOCAxMDA0LjYgMTYyLjEgMTAwMi4yIDE2Mi4zTDk5Ny45IDE2Mi42TDk5OC4yIDE2MC40Qzk5OC4zIDE1OS4yIDk5OC43IDE1Ny4yIDk5OS4wIDE1Ni4wQzk5OS4zIDE1NC44IDk5OS42IDE1My4wIDk5OS44IDE1Mi4xTDEwMDAuMSAxNTAuNUw5NTcuMiAxNTAuNkw5MTQuNCAxNTAuOEw5MTMuNyAxNTMuMEM5MTMuNCAxNTQuMiA5MTMuMCAxNTYuMSA5MTIuOCAxNTcuMUM5MTIuMyAxNTkuNyA5MDkuOSAxNjEuNyA5MDUuMiAxNjMuM0M4OTkuNSAxNjUuMiA4OTEuNiAxNjUuNyA4OTIuMiAxNjQuMVpNMzY4LjAgMTYzLjVDMzY4LjAgMTYzLjIgMzY4LjQgMTYzLjAgMzY5LjAgMTYzLjBDMzY5LjYgMTYzLjAgMzcwLjAgMTYzLjIgMzcwLjAgMTYzLjVDMzcwLjAgMTYzLjggMzY5LjYgMTY0LjAgMzY5LjAgMTY0LjBDMzY4LjQgMTY0LjAgMzY4LjAgMTYzLjggMzY4LjAgMTYzLjVaTTM0Mi4wIDE1OS41QzM0MS4wIDE1OS4yIDMzOC45IDE1OC44IDMzNy4yIDE1OC40QzMzNS42IDE1OC4xIDMzNC4wIDE1Ny43IDMzMy44IDE1Ny40QzMzMy41IDE1Ny4yIDMzMi45IDE1Ny4wIDMzMi40IDE1Ny4wQzMzMS45IDE1Ny4wIDMzMS41IDE1Ni44IDMzMS41IDE1Ni41QzMzMS41IDE1NS45IDMzMi44IDE1NS44IDMzMy4yIDE1Ni40QzMzMy42IDE1Ny4xIDM1Mi4wIDE1Ny4xIDM1NS42IDE1Ni41QzM2MS45IDE1NS4zIDM2Ni41IDE1NC4xIDM3MC4yIDE1Mi41QzM3MS4xIDE1Mi4yIDM3Mi4yIDE1MS43IDM3Mi44IDE1MS41QzM3OC4zIDE0OS40IDM4Ny4wIDE0My42IDM5Mi43IDEzOC4xQzM5OS40IDEzMS41IDQwMC4zIDEyNi4yIDM5NS43IDEyMS4xTDM5My43IDExOC45TDM4OS4yIDExOC45QzM4Ni44IDExOS4wIDM4NC4yIDExOS4yIDM4My41IDExOS40QzM4Mi44IDExOS43IDM4MS4yIDEyMC4yIDM4MC4wIDEyMC41QzM3Ni4yIDEyMS41IDM3My40IDEyMi41IDM3MS40IDEyMy42QzM3MC45IDEyMy44IDM3MC4zIDEyNC4wIDM3MC4wIDEyNC4wQzM2OS43IDEyNC4wIDM2Ny4wIDEyNS4xIDM2NC4xIDEyNi41QzM2MS4yIDEyNy45IDM1OC4zIDEyOS4yIDM1Ny44IDEyOS41QzM1Ny4yIDEyOS43IDM1Ni4xIDEzMC4yIDM1NS4yIDEzMC41QzM1NC40IDEzMC44IDM1My4yIDEzMS40IDM1Mi41IDEzMS42QzM1MS44IDEzMS45IDM1MC45IDEzMi4zIDM1MC40IDEzMi42QzM0OS45IDEzMi44IDM0OS4xIDEzMy4wIDM0OC41IDEzMy4wQzM0OC4wIDEzMy4wIDM0Ny40IDEzMy4yIDM0Ny4zIDEzMy40QzM0Ny4xIDEzMy43IDM0Ni40IDEzNC4wIDM0NS42IDEzNC4yQzM0NC45IDEzNC4zIDM0My41IDEzNC42IDM0Mi41IDEzNC45QzMyMi43IDE0MC42IDMwOS4yIDE0MC4wIDI5OC42IDEzMy4xQzI4Ny42IDEyNS45IDI4OS4xIDEwOS4xIDMwMS4xIDEwMy4zQzMwNy41IDEwMC4zIDMxMS4wIDEwMC4zIDMxNy42IDEwMy4yQzMyMi4xIDEwNS4xIDMyMi4yIDEwNi40IDMxNy44IDEwNC45QzMxMy44IDEwMy42IDMwOS4zIDEwNC4wIDMwNS4wIDEwNi4yQzMwNC4xIDEwNi42IDMwMy4xIDEwNy4wIDMwMi44IDEwNy4wQzMwMS43IDEwNy4wIDI5Ny4yIDExMi4zIDI5Ni42IDExNC4zQzI5NS42IDExNy43IDI5Ni4yIDEyNC4yIDI5Ny42IDEyNS43QzI5Ny44IDEyNi4wIDI5OC4wIDEyNi42IDI5OC4wIDEyNy4wQzI5OC4wIDEyOC41IDMwMS45IDEzMi40IDMwNC43IDEzMy43QzMxMC4zIDEzNi40IDMyMS43IDEzNi4xIDMzMi4yIDEzMy4wQzMzMy40IDEzMi43IDMzNC45IDEzMi4zIDMzNS42IDEzMi4yQzMzNi40IDEzMi4wIDMzNy4xIDEzMS43IDMzNy4zIDEzMS40QzMzNy40IDEzMS4yIDMzOC4xIDEzMS4wIDMzOC44IDEzMS4wQzMzOS40IDEzMS4wIDM0MC4xIDEzMC44IDM0MC4yIDEzMC41QzM0MC40IDEzMC4yIDM0MS4wIDEzMC4wIDM0MS41IDEzMC4wQzM0Mi4xIDEzMC4wIDM0Mi45IDEyOS44IDM0My40IDEyOS41QzM0My45IDEyOS4zIDM0Ni45IDEyOC4wIDM1MC4yIDEyNi43QzM1Ni4zIDEyNC40IDM2OS42IDExOC4xIDM2OS45IDExNy40QzM3MC4wIDExNy4yIDM3MC40IDExNy4wIDM3MC43IDExNy4wQzM3MS4xIDExNy4wIDM3Mi40IDExNi41IDM3My42IDExNS45QzM3Ni42IDExNC40IDM3OC45IDExMy42IDM4Mi44IDExMi42QzM4My45IDExMi4zIDM4NS43IDExMS44IDM4Ni44IDExMS41QzM5Mi41IDExMC4xIDQwMC42IDExMS40IDQwNC41IDExNC42QzQwOS4yIDExOC4zIDQwOS41IDEyNS45IDQwNS4yIDEzNC44QzQwMy45IDEzNy42IDM5NS4xIDE0Ny4wIDM5My45IDE0Ny4wQzM5My42IDE0Ny4wIDM5Mi40IDE0Ny43IDM5MS4yIDE0OC41QzM5MC4xIDE0OS4zIDM4OC44IDE1MC4wIDM4OC41IDE1MC4wQzM4OC4yIDE1MC4wIDM4OC4wIDE1MC4yIDM4OC4wIDE1MC40QzM4OC4wIDE1MC42IDM4Ny4zIDE1MS4xIDM4Ni40IDE1MS41QzM4NS41IDE1MS44IDM4NC4yIDE1Mi41IDM4My41IDE1My4wQzM4Mi44IDE1My41IDM4MS41IDE1NC4xIDM4MC41IDE1NC41QzM3OC4yIDE1NS4zIDM3Ni40IDE1Ni4wIDM3NS40IDE1Ni42QzM3NC45IDE1Ni44IDM3NC4xIDE1Ny4wIDM3My41IDE1Ny4wQzM3My4wIDE1Ny4wIDM3Mi40IDE1Ny4yIDM3Mi4zIDE1Ny40QzM3Mi4xIDE1Ny43IDM3MS4zIDE1OC4wIDM3MC40IDE1OC4yQzM2OS41IDE1OC4zIDM2Ny41IDE1OC43IDM2Ni4wIDE1OS4wQzM2Mi42IDE1OS43IDM0NC40IDE2MC4xIDM0Mi4wIDE1OS41Wk0xMjkyLjYgMTU1LjVDMTI5Mi4wIDE1NS4wIDEyOTEuNSAxNTQuNCAxMjkxLjUgMTU0LjJDMTI5MS41IDE1My45IDEyOTYuNiAxNDcuOCAxMjk3LjUgMTQ3LjBDMTI5OC4wIDE0Ni42IDEzMDYuOSAxMzUuNSAxMzEwLjMgMTMxLjJDMTMxNC45IDEyNS4yIDEzMTkuMSAxMTkuMyAxMzI3LjcgMTA2LjdDMTMyOC45IDEwNS4xIDEzMzAuMCAxMDMuNCAxMzMwLjEgMTAzLjBDMTMzMC4zIDEwMi42IDEzMzIuMSA5OS45IDEzMzQuMCA5Ny4wQzEzMzUuOSA5NC4xIDEzMzcuNyA5MS40IDEzMzcuOCA5MS4wQzEzMzguMCA5MC42IDEzMzguOCA4OS4zIDEzMzkuNiA4OC4yQzEzNDAuNCA4Ny4wIDEzNDEuMCA4Ni4wIDEzNDEuMCA4NS44QzEzNDEuMCA4NS43IDEzNDEuOSA4NC4xIDEzNDMuMCA4Mi4yQzEzNDUuMSA3OC45IDEzNDYuMSA3Ny4xIDEzNDguMyA3My4xQzEzNDkuMCA3Mi4wIDEzNTAuMSA2OS45IDEzNTAuOCA2OC42QzEzNTUuMCA2MS4yIDEzNjYuOSAzNy43IDEzNjguNSAzMy42QzEzNjkuNCAzMS4zIDEzNzAuMiAzMS40IDEzODAuMiAzNS41QzEzODAuOCAzNS43IDEzODMuMSAzNi42IDEzODUuNCAzNy41QzEzODcuNiAzOC4zIDEzOTEuMiAzOS43IDEzOTMuNCA0MC41QzE0MDUuOCA0NS4xIDE0MDUuMCA0NC43IDE0MDQuMCA0Ni41QzE0MDMuMCA0OC40IDEzOTcuMSA1MC45IDEzOTMuNSA1MS4wQzEzOTIuNCA1MS4wIDEzOTEuMiA1Mi43IDEzODQuOSA2Mi4xQzEzODAuOSA2OC4zIDEzNzUuNCA3Ni4yIDEzNzIuNyA3OS44QzEzNzAuMSA4My4zIDEzNjcuOCA4Ni41IDEzNjcuNiA4Ni45QzEzNjcuNCA4Ny40IDEzNzYuOCA4Ny41IDE0MTMuNCA4Ny41TDE0NTkuNCA4Ny41TDE0NjYuMSA4Mi4yQzE0NjkuNyA3OS4yIDE0NzIuOSA3Ni43IDE0NzMuMCA3Ni41QzE0NzMuMSA3Ni40IDE0NzQuNCA3NS4zIDE0NzUuOCA3NC4xTDE0NzguNCA3Mi4wTDE0ODAuNiA3NC42QzE0ODMuMCA3Ny40IDE0OTguNCA5Ni40IDE0OTkuMSA5Ny4zQzE1MDAuMiA5OC44IDE0OTYuNCAxMDAuNSAxNDkwLjIgMTAxLjNDMTQ4Ny44IDEwMS42IDE0ODcuNSAxMDEuOCAxNDc4LjUgMTEwLjdDMTQ2NS45IDEyMy4xIDE0NTIuNiAxMzQuNiAxNDQ1LjYgMTM5LjJDMTQ0My41IDE0MC42IDE0NDMuNSAxNDAuNiAxNDQyLjQgMTM5LjdDMTQ0MS44IDEzOS4yIDE0NDEuMiAxMzguNyAxNDQxLjEgMTM4LjdDMTQ0MS4wIDEzOC43IDE0NDEuNiAxMzcuMyAxNDQyLjQgMTM1LjdDMTQ0My4zIDEzNC4xIDE0NDUuNyAxMjguNiAxNDQ4LjAgMTIzLjVDMTQ1MC4yIDExOC40IDE0NTIuMiAxMTMuOCAxNDUyLjUgMTEzLjJDMTQ1Mi43IDExMi43IDE0NTMuNyAxMTAuMyAxNDU0LjcgMTA4LjBDMTQ1NS42IDEwNS43IDE0NTcuMSAxMDIuMSAxNDU3LjkgMTAwLjFDMTQ1OC43IDk4LjIgMTQ1OS4zIDk2LjQgMTQ1OS4xIDk2LjNDMTQ1OS4wIDk2LjEgMTQzNi42IDk2LjAgMTQwOS41IDk2LjBMMTM2MC4xIDk2LjBMMTM1Ny40IDk5LjFDMTM1NS45IDEwMC44IDEzNTMuMCAxMDQuMiAxMzUxLjAgMTA2LjVDMTM0Ni41IDExMS42IDEzMjcuMSAxMzEuMSAxMzIyLjIgMTM1LjRDMTMxMS4wIDE0NS4xIDEyOTUuOSAxNTYuNSAxMjk0LjMgMTU2LjVDMTI5NC4wIDE1Ni41IDEyOTMuMiAxNTYuMCAxMjkyLjYgMTU1LjVaTTYwMi4wIDE0Ni4yQzYwMi4wIDE0NS44IDYwMi4yIDE0NS41IDYwMi41IDE0NS41QzYwMi44IDE0NS41IDYwMy4wIDE0NS44IDYwMy4wIDE0Ni4yQzYwMy4wIDE0Ni43IDYwMi44IDE0Ny4wIDYwMi41IDE0Ny4wQzYwMi4yIDE0Ny4wIDYwMi4wIDE0Ni43IDYwMi4wIDE0Ni4yWk0xMDAxLjcgMTQ0LjRDMTAwMS44IDE0NC4wIDEwMDIuMSAxNDIuNSAxMDAyLjUgMTQxLjBDMTAwMy4zIDEzNy4yIDEwMDMuOCAxMzUuMCAxMDA1LjAgMTI5LjhDMTAwNS42IDEyNy4zIDEwMDYuMyAxMjQuMyAxMDA2LjUgMTIzLjFDMTAwNy43IDExNy43IDEwMDguMSAxMTYuMSAxMDA4LjUgMTE0LjVDMTAwOC45IDExMi45IDEwMDkuMyAxMTEuMyAxMDEwLjUgMTA1LjlDMTAxMC43IDEwNC43IDEwMTEuNCAxMDEuNyAxMDEyLjAgOTkuMkMxMDEzLjEgOTQuNSAxMDEzLjYgOTIuNSAxMDE0LjYgODguMEMxMDE0LjkgODYuNSAxMDE1LjYgODMuNiAxMDE2LjEgODEuNkMxMDE2LjYgNzkuNiAxMDE3LjAgNzcuNyAxMDE3LjAgNzcuM0MxMDE3LjAgNzYuNiAxMDEyLjMgNzYuNSA5NzQuMiA3Ni42TDkzMS40IDc2LjhMOTMwLjcgNzkuMEM5MzAuNCA4MC4yIDkyOS45IDgyLjYgOTI5LjUgODQuMkM5MjkuMiA4NS45IDkyOC43IDg3LjggOTI4LjUgODguNUM5MjguMyA4OS4yIDkyNy45IDkxLjAgOTI3LjUgOTIuNUM5MjYuNyA5Ni4yIDkyNi4wIDk5LjQgOTI1LjUgMTAxLjVDOTI1LjEgMTAzLjEgOTI0LjcgMTA0LjggOTIzLjUgMTEwLjJDOTIyLjMgMTE1LjcgOTIxLjkgMTE3LjQgOTIxLjUgMTE5LjBDOTIxLjMgMTIwLjAgOTIwLjggMTIxLjggOTIwLjYgMTIzLjBDOTIwLjMgMTI0LjIgOTE5LjggMTI2LjMgOTE5LjUgMTI3LjZDOTE5LjIgMTI4LjkgOTE4LjggMTMxLjEgOTE4LjUgMTMyLjRDOTE4LjIgMTMzLjcgOTE3LjcgMTM1LjUgOTE3LjUgMTM2LjVDOTE2LjMgMTQxLjMgOTE1LjYgMTQ0LjMgOTE1LjggMTQ0LjZDOTE2LjIgMTQ1LjMgMTAwMS41IDE0NS4xIDEwMDEuNyAxNDQuNFpNNjMxLjYgMTM1LjBDNjMxLjMgMTM0LjQgNjMxLjIgMTM0LjAgNjMxLjQgMTM0LjBDNjMxLjYgMTM0LjAgNjMyLjAgMTM0LjQgNjMyLjQgMTM1LjBDNjMyLjcgMTM1LjYgNjMyLjggMTM2LjAgNjMyLjYgMTM2LjBDNjMyLjQgMTM2LjAgNjMyLjAgMTM1LjYgNjMxLjYgMTM1LjBaTTM1MC41IDEyMi41QzM1MC41IDEyMi4yIDM1MC44IDEyMi4wIDM1MS4yIDEyMi4wQzM1My44IDEyMi4wIDM2My44IDExNS42IDM2OC42IDExMS4wQzM3MC44IDEwOC45IDM3Mi40IDEwNy44IDM3NS41IDEwNi42QzM3Ni4yIDEwNi40IDM3Ny4zIDEwNS45IDM3OC4wIDEwNS42QzM4MC44IDEwNC41IDM4NC45IDEwMy45IDM4OS4wIDEwNC4yQzM5Ny45IDEwNC43IDM5OS4yIDEwNS44IDM5MC45IDEwNS44QzM4NC42IDEwNS44IDM4Mi43IDEwNi4zIDM3Ni40IDEwOS4yQzM3NC44IDExMC4wIDM3Mi4zIDExMS41IDM3MC45IDExMi43QzM2Ni4yIDExNi41IDM2MC43IDExOS43IDM1NS44IDEyMS41QzM1NS4yIDEyMS43IDM1NC4xIDEyMi4xIDM1My40IDEyMi40QzM1MS42IDEyMy4xIDM1MC41IDEyMy4yIDM1MC41IDEyMi41Wk02MTQuMCAyNi44QzYxNC4wIDI2LjcgNjEzLjYgMjQuOSA2MTMuMCAyMi43QzYxMS43IDE3LjUgNjExLjcgMTcuNiA2MTMuOSAxNi43QzYzMS44IDkuMiA2NTUuMiA2LjkgNjY4LjIgMTEuM0M2NzEuNCAxMi4zIDY3Mi41IDEzLjMgNjcwLjAgMTIuOEM2NjQuMSAxMS42IDY1MS45IDEyLjAgNjQ2LjggMTMuNUM2MzQuNCAxNy4xIDYyNy4xIDIwLjAgNjE3LjggMjUuMUM2MTQuNCAyNy4wIDYxNC4wIDI3LjIgNjE0LjAgMjYuOFoiIGZpbGw9IiNmZmYiIGZpbGwtcnVsZT0iZXZlbm9kZCIvPjwvc3ZnPg==");
    --mask-badge: url("data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCA0ODAgMTMzIj48cGF0aCBkPSJNNTkuMSAxMjMuOEM1Ni43IDEyMy40IDUzLjMgMTIyLjcgNTEuMiAxMjIuMUM1MC4xIDEyMS44IDQ5LjAgMTIxLjUgNDguOCAxMjEuNUM0OC41IDEyMS41IDQ3LjggMTIxLjIgNDcuMCAxMjAuOUM0Ni4zIDEyMC41IDQ1LjUgMTIwLjIgNDUuMiAxMjAuMkM0NC45IDEyMC4yIDQ0LjIgMTIwLjAgNDMuNiAxMTkuNkM0My4xIDExOS4zIDQyLjQgMTE5LjAgNDIuMiAxMTkuMEM0Mi4wIDExOS4wIDQxLjUgMTE4LjggNDEuMiAxMTguNUM0MC45IDExOC4zIDQwLjMgMTE4LjAgMzkuOSAxMTcuOUMzOS42IDExNy44IDM4LjkgMTE3LjUgMzguNCAxMTcuMkMzNi4yIDExNS44IDM1LjMgMTE1LjIgMzUuMSAxMTUuMkMzNC45IDExNS4yIDM0LjYgMTE1LjAgMzQuNCAxMTQuOEMzNC4xIDExNC41IDMzLjggMTE0LjIgMzMuNiAxMTQuMkMzMy40IDExNC4yIDMyLjkgMTEzLjkgMzIuNSAxMTMuNkMzMi4xIDExMy4yIDMxLjQgMTEyLjYgMzAuOSAxMTIuMkMyNi40IDEwOS4yIDIwLjQgMTAyLjggMTcuMiA5Ny43QzE2LjggOTcuMCAxNi4yIDk2LjAgMTUuNyA5NS4zQzE1LjMgOTQuNyAxNS4wIDk0LjAgMTUuMCA5My45QzE1LjAgOTMuNyAxNC44IDkzLjQgMTQuNSA5My4xQzE0LjIgOTIuOSAxNC4wIDkyLjUgMTQuMCA5Mi4yQzE0LjAgOTIuMCAxMy43IDkxLjQgMTMuNCA5MC45QzEzLjAgOTAuMyAxMi44IDg5LjggMTIuNyA4OS42QzEyLjcgODkuNCAxMi41IDg4LjcgMTIuMSA4OC4xQzExLjggODcuNCAxMS41IDg2LjYgMTEuNSA4Ni40QzExLjUgODYuMSAxMS4zIDg1LjQgMTEuMCA4NC45QzEwLjcgODQuMyAxMC40IDgzLjIgMTAuMiA4Mi40QzEwLjEgODEuNiA5LjggODAuNiA5LjYgODAuMkM5LjQgNzkuOCA5LjEgNzguNSA5LjAgNzcuNEM4LjkgNzYuMyA4LjYgNzQuOSA4LjQgNzQuNEM3LjkgNzIuNyA4LjAgNTkuNCA4LjUgNTcuMUM4LjggNTYuMiA5LjAgNTQuNyA5LjEgNTQuMEM5LjIgNTMuMiA5LjUgNTIuMSA5LjcgNTEuNUMxMC4wIDUwLjkgMTAuMiA1MC4wIDEwLjIgNDkuNkMxMC4zIDQ5LjIgMTAuNSA0OC4zIDEwLjkgNDcuNUMxMS4yIDQ2LjggMTEuNSA0Ni4wIDExLjUgNDUuOEMxMS41IDQ1LjUgMTEuOCA0NC44IDEyLjEgNDQuMkMxMi40IDQzLjYgMTIuNyA0Mi44IDEyLjggNDIuNEMxMi45IDQyLjAgMTMuMiA0MS40IDEzLjUgNDEuMEMxMy44IDQwLjcgMTQuMCA0MC4yIDE0LjAgNDAuMEMxNC4wIDM5LjcgMTQuMiAzOS40IDE0LjQgMzkuMkMxNC42IDM4LjkgMTQuOSAzOC40IDE1LjEgMzcuOUMxNS4zIDM3LjQgMTUuNiAzNy4wIDE1LjcgMzYuOUMxNS45IDM2LjggMTYuMiAzNi4zIDE2LjUgMzUuOEMxOC4wIDMzLjIgMTguNSAzMi40IDIxLjkgMjguM0MyNC4xIDI1LjcgMjguMiAyMS43IDI5LjkgMjAuNkMzMC4zIDIwLjQgMzEuMiAxOS43IDMxLjkgMTkuMUMzMi42IDE4LjUgMzMuMyAxOC4wIDMzLjUgMTguMEMzMy42IDE4LjAgMzMuOSAxNy45IDM0LjAgMTcuN0MzNC41IDE3LjMgMzcuNCAxNS41IDM3LjYgMTUuNUMzNy43IDE1LjUgMzguMiAxNS4yIDM4LjYgMTQuOUMzOS4xIDE0LjUgMzkuNiAxNC4yIDM5LjcgMTQuMkMzOS45IDE0LjIgNDAuNiAxNC4wIDQxLjIgMTMuNkM0MS44IDEzLjMgNDIuNSAxMy4wIDQyLjcgMTMuMEM0Mi45IDEzLjAgNDMuMyAxMi44IDQzLjcgMTIuNUM0NC4wIDEyLjMgNDQuNyAxMi4wIDQ1LjMgMTEuOUM0NS45IDExLjggNDYuNyAxMS41IDQ3LjEgMTEuMkM0Ny41IDExLjAgNDguMSAxMC44IDQ4LjQgMTAuOEM0OC43IDEwLjggNDkuOSAxMC41IDUwLjkgMTAuMUM1Mi4wIDkuOCA1My40IDkuNCA1NC4wIDkuNEM1NC42IDkuMyA1NS45IDkuMCA1Ni45IDguN0M1OC41IDguMiA1OS4yIDguMSA2NS45IDguMUM3Mi42IDguMSA3My4yIDguMiA3NC44IDguN0M3NS42IDkuMCA3Ni45IDkuMyA3Ny41IDkuNEM3OC4xIDkuNSA3OS41IDkuOCA4MC42IDEwLjFDODEuNiAxMC41IDgyLjggMTAuOCA4My4xIDEwLjhDODMuNCAxMC44IDg0LjAgMTEuMCA4NC40IDExLjJDODQuOSAxMS41IDg1LjYgMTEuOCA4Ni4yIDExLjlDODYuNyAxMi4wIDg3LjQgMTIuMyA4Ny44IDEyLjVDODguMiAxMi44IDg4LjcgMTMuMCA4OS4wIDEzLjBDODkuMiAxMy4wIDg5LjggMTMuMyA5MC40IDEzLjZDOTAuOSAxNC4wIDkxLjQgMTQuMiA5MS42IDE0LjJDOTEuNyAxNC4yIDkyLjMgMTQuNSA5Mi44IDE0LjlDOTMuMyAxNS4yIDkzLjggMTUuNSA5My45IDE1LjVDOTQuMiAxNS41IDk3LjkgMTcuOSA5OS44IDE5LjNDMTA0LjAgMjIuMyAxMDkuOSAyOC4wIDExMS4wIDI5LjlDMTExLjEgMzAuMiAxMTEuOCAzMS4yIDExMi41IDMyLjBDMTEzLjIgMzIuOCAxMTMuNyAzMy42IDExMy44IDMzLjdDMTEzLjggMzMuOCAxMTQuMCAzNC4yIDExNC4zIDM0LjdDMTE1LjkgMzcuMiAxMTYuNSAzOC4yIDExNy42IDQwLjNDMTE5LjQgNDQuMSAxMjAuMCA0NS40IDEyMC4wIDQ2LjBDMTIwLjAgNDYuMyAxMjAuMiA0Ni44IDEyMC41IDQ3LjJDMTIwLjcgNDcuNiAxMjEuMCA0OC40IDEyMS4xIDQ5LjFDMTIxLjIgNDkuOCAxMjEuNSA1MC45IDEyMS44IDUxLjVDMTIyLjAgNTIuMSAxMjIuMyA1My4yIDEyMi40IDUzLjlDMTIyLjYgNTYuMCAxMjIuNyA1Ni40IDEyMy4zIDU3LjJDMTIzLjggNTguMCAxMjQuMyA1OC4xIDEyNC42IDU3LjNDMTI0LjcgNTcuMSAxMjQuOSA1NS45IDEyNS4wIDU0LjdDMTI1LjEgNTMuNSAxMjUuNSA1Mi4xIDEyNS43IDUxLjVDMTI2LjAgNTAuOSAxMjYuMiA1MC4wIDEyNi4yIDQ5LjZDMTI2LjMgNDkuMiAxMjYuNSA0OC4zIDEyNi45IDQ3LjVDMTI3LjIgNDYuOCAxMjcuNSA0Ni4wIDEyNy41IDQ1LjhDMTI3LjUgNDUuNSAxMjcuOCA0NC44IDEyOC4xIDQ0LjJDMTI4LjQgNDMuNiAxMjguNyA0Mi44IDEyOC44IDQyLjRDMTI4LjkgNDIuMCAxMjkuMiA0MS40IDEyOS41IDQxLjBDMTI5LjggNDAuNyAxMzAuMCA0MC4yIDEzMC4wIDQwLjBDMTMwLjAgMzkuNyAxMzAuMiAzOS40IDEzMC40IDM5LjJDMTMwLjYgMzguOSAxMzAuOSAzOC40IDEzMS4xIDM3LjlDMTMxLjMgMzcuNCAxMzEuNiAzNy4wIDEzMS43IDM2LjlDMTMxLjkgMzYuOCAxMzIuMiAzNi4zIDEzMi41IDM1LjhDMTM0LjAgMzMuMiAxMzQuNSAzMi40IDEzNy45IDI4LjNDMTQwLjEgMjUuNyAxNDQuMiAyMS43IDE0NS45IDIwLjZDMTQ2LjMgMjAuNCAxNDcuMiAxOS43IDE0Ny45IDE5LjFDMTQ4LjYgMTguNSAxNDkuMyAxOC4wIDE0OS41IDE4LjBDMTQ5LjYgMTguMCAxNDkuOSAxNy45IDE1MC4wIDE3LjdDMTUwLjUgMTcuMyAxNTMuNCAxNS41IDE1My42IDE1LjVDMTUzLjcgMTUuNSAxNTQuMiAxNS4yIDE1NC42IDE0LjlDMTU1LjEgMTQuNSAxNTUuNiAxNC4zIDE1NS43IDE0LjNDMTU1LjkgMTQuMiAxNTYuNiAxNC4wIDE1Ny4yIDEzLjZDMTU3LjggMTMuMyAxNTguNSAxMy4wIDE1OC43IDEzLjBDMTU4LjkgMTMuMCAxNTkuMyAxMi44IDE1OS43IDEyLjVDMTYwLjAgMTIuMyAxNjAuNyAxMi4wIDE2MS4zIDExLjlDMTYxLjkgMTEuOCAxNjIuNyAxMS41IDE2My4xIDExLjJDMTYzLjUgMTEuMCAxNjQuMSAxMC44IDE2NC40IDEwLjhDMTY0LjcgMTAuOCAxNjUuOSAxMC41IDE2Ni45IDEwLjFDMTY4LjAgOS44IDE2OS40IDkuNCAxNzAuMCA5LjRDMTcwLjYgOS4zIDE3MS45IDkuMCAxNzIuOSA4LjdDMTc0LjUgOC4yIDE3NS4yIDguMSAxODEuOSA4LjFDMTg4LjYgOC4xIDE4OS4yIDguMiAxOTAuOCA4LjdDMTkxLjYgOS4wIDE5Mi45IDkuMyAxOTMuNSA5LjRDMTk0LjEgOS41IDE5NS41IDkuOCAxOTYuNiAxMC4xQzE5Ny42IDEwLjUgMTk4LjggMTAuOCAxOTkuMSAxMC44QzE5OS40IDEwLjggMjAwLjAgMTEuMCAyMDAuNCAxMS4yQzIwMC45IDExLjUgMjAxLjYgMTEuOCAyMDIuMiAxMS45QzIwMi43IDEyLjAgMjAzLjQgMTIuMyAyMDMuOCAxMi41QzIwNC4yIDEyLjggMjA0LjcgMTMuMCAyMDUuMCAxMy4wQzIwNS4yIDEzLjAgMjA1LjggMTMuMyAyMDYuNCAxMy42QzIwNi45IDE0LjAgMjA3LjQgMTQuMyAyMDcuNiAxNC4zQzIwNy43IDE0LjMgMjA4LjMgMTQuNSAyMDguOCAxNC45QzIwOS4zIDE1LjIgMjA5LjggMTUuNSAyMDkuOSAxNS41QzIxMC4yIDE1LjUgMjEzLjkgMTcuOSAyMTUuOCAxOS4zQzIyMC4wIDIyLjMgMjI1LjkgMjguMCAyMjcuMCAyOS45QzIyNy4xIDMwLjIgMjI3LjggMzEuMiAyMjguNSAzMi4wQzIyOS4yIDMyLjggMjI5LjggMzMuNiAyMjkuOCAzMy43QzIyOS44IDMzLjggMjMwLjAgMzQuMiAyMzAuMyAzNC43QzIzMS45IDM3LjIgMjMyLjUgMzguMiAyMzMuNiA0MC4zQzIzNS40IDQ0LjEgMjM2LjAgNDUuNCAyMzYuMCA0Ni4wQzIzNi4wIDQ2LjMgMjM2LjIgNDYuOCAyMzYuNSA0Ny4yQzIzNi43IDQ3LjYgMjM3LjAgNDguNCAyMzcuMSA0OS4xQzIzNy4yIDQ5LjggMjM3LjUgNTAuOSAyMzcuOCA1MS41QzIzOC4wIDUyLjEgMjM4LjMgNTMuMiAyMzguNCA1My45QzIzOC42IDU2LjAgMjM4LjcgNTYuNCAyMzkuMyA1Ny4yQzIzOS44IDU4LjAgMjQwLjMgNTguMSAyNDAuNiA1Ny4zQzI0MC43IDU3LjEgMjQwLjkgNTUuOSAyNDEuMCA1NC43QzI0MS4xIDUzLjUgMjQxLjUgNTIuMSAyNDEuNyA1MS41QzI0Mi4wIDUwLjkgMjQyLjIgNTAuMCAyNDIuMiA0OS42QzI0Mi4zIDQ5LjIgMjQyLjUgNDguMyAyNDIuOSA0Ny41QzI0My4yIDQ2LjggMjQzLjUgNDYuMCAyNDMuNSA0NS44QzI0My41IDQ1LjUgMjQzLjggNDQuOCAyNDQuMSA0NC4yQzI0NC40IDQzLjYgMjQ0LjcgNDIuOCAyNDQuOCA0Mi40QzI0NC45IDQyLjAgMjQ1LjIgNDEuNCAyNDUuNSA0MS4wQzI0NS44IDQwLjcgMjQ2LjAgNDAuMiAyNDYuMCA0MC4wQzI0Ni4wIDM5LjcgMjQ2LjIgMzkuNCAyNDYuNCAzOS4yQzI0Ni42IDM4LjkgMjQ2LjkgMzguNCAyNDcuMSAzNy45QzI0Ny4zIDM3LjQgMjQ3LjYgMzcuMCAyNDcuNyAzNi45QzI0Ny45IDM2LjggMjQ4LjIgMzYuMyAyNDguNSAzNS44QzI1MC4wIDMzLjIgMjUwLjUgMzIuNCAyNTMuOSAyOC4zQzI1Ni4xIDI1LjcgMjYwLjIgMjEuNyAyNjEuOSAyMC42QzI2Mi4zIDIwLjQgMjYzLjIgMTkuNyAyNjMuOSAxOS4xQzI2NC42IDE4LjUgMjY1LjMgMTguMCAyNjUuNSAxOC4wQzI2NS42IDE4LjAgMjY1LjkgMTcuOSAyNjYuMCAxNy43QzI2Ni41IDE3LjMgMjY5LjQgMTUuNSAyNjkuNiAxNS41QzI2OS43IDE1LjUgMjcwLjIgMTUuMiAyNzAuNiAxNC45QzI3MS4xIDE0LjUgMjcxLjYgMTQuMiAyNzEuNyAxNC4yQzI3MS45IDE0LjIgMjcyLjYgMTQuMCAyNzMuMiAxMy42QzI3My44IDEzLjMgMjc0LjUgMTMuMCAyNzQuNyAxMy4wQzI3NC45IDEzLjAgMjc1LjMgMTIuOCAyNzUuNyAxMi41QzI3Ni4wIDEyLjMgMjc2LjcgMTIuMCAyNzcuMyAxMS45QzI3Ny45IDExLjggMjc4LjcgMTEuNSAyNzkuMSAxMS4yQzI3OS41IDExLjAgMjgwLjEgMTAuOCAyODAuNCAxMC44QzI4MC43IDEwLjggMjgxLjkgMTAuNSAyODIuOSAxMC4xQzI4NC4wIDkuOCAyODUuNCA5LjQgMjg2LjAgOS40QzI4Ni42IDkuMyAyODcuOSA5LjAgMjg4LjkgOC43QzI5MC41IDguMiAyOTEuMiA4LjEgMjk3LjkgOC4xQzMwNC42IDguMSAzMDUuMiA4LjIgMzA2LjggOC43QzMwNy42IDkuMCAzMDguOSA5LjMgMzA5LjUgOS40QzMxMC4xIDkuNSAzMTEuNSA5LjggMzEyLjYgMTAuMUMzMTMuNiAxMC41IDMxNC44IDEwLjggMzE1LjEgMTAuOEMzMTUuNCAxMC44IDMxNi4wIDExLjAgMzE2LjQgMTEuMkMzMTYuOSAxMS41IDMxNy42IDExLjggMzE4LjIgMTEuOUMzMTguNyAxMi4wIDMxOS40IDEyLjMgMzE5LjggMTIuNUMzMjAuMiAxMi44IDMyMC43IDEzLjAgMzIxLjAgMTMuMEMzMjEuMiAxMy4wIDMyMS44IDEzLjMgMzIyLjQgMTMuNkMzMjIuOSAxNC4wIDMyMy40IDE0LjIgMzIzLjYgMTQuMkMzMjMuNyAxNC4yIDMyNC4zIDE0LjUgMzI0LjggMTQuOUMzMjUuMyAxNS4yIDMyNS44IDE1LjUgMzI1LjkgMTUuNUMzMjYuMiAxNS41IDMyOS45IDE3LjkgMzMxLjggMTkuM0MzMzYuMCAyMi4zIDM0MS45IDI4LjAgMzQzLjAgMjkuOUMzNDMuMSAzMC4yIDM0My44IDMxLjIgMzQ0LjUgMzIuMEMzNDUuMiAzMi44IDM0NS44IDMzLjYgMzQ1LjggMzMuN0MzNDUuOCAzMy44IDM0Ni4wIDM0LjIgMzQ2LjMgMzQuN0MzNDcuOSAzNy4yIDM0OC41IDM4LjIgMzQ5LjYgNDAuM0MzNTEuNCA0NC4xIDM1Mi4wIDQ1LjQgMzUyLjAgNDYuMEMzNTIuMCA0Ni4zIDM1Mi4yIDQ2LjggMzUyLjUgNDcuMkMzNTIuNyA0Ny42IDM1My4wIDQ4LjQgMzUzLjEgNDkuMUMzNTMuMiA0OS44IDM1My41IDUwLjkgMzUzLjggNTEuNUMzNTQuMCA1Mi4xIDM1NC4zIDUzLjIgMzU0LjQgNTMuOUMzNTQuNiA1Ni4wIDM1NC43IDU2LjQgMzU1LjMgNTcuMkMzNTUuOCA1OC4wIDM1Ni4zIDU4LjEgMzU2LjYgNTcuM0MzNTYuNyA1Ny4xIDM1Ni45IDU1LjkgMzU3LjAgNTQuN0MzNTcuMSA1My41IDM1Ny41IDUyLjEgMzU3LjcgNTEuNUMzNTguMCA1MC45IDM1OC4yIDUwLjAgMzU4LjIgNDkuNkMzNTguMyA0OS4yIDM1OC41IDQ4LjMgMzU4LjkgNDcuNUMzNTkuMiA0Ni44IDM1OS41IDQ2LjAgMzU5LjUgNDUuOEMzNTkuNSA0NS41IDM1OS44IDQ0LjggMzYwLjEgNDQuMkMzNjAuNCA0My42IDM2MC43IDQyLjggMzYwLjggNDIuNEMzNjAuOSA0Mi4wIDM2MS4yIDQxLjQgMzYxLjUgNDEuMEMzNjEuOCA0MC43IDM2Mi4wIDQwLjIgMzYyLjAgNDAuMEMzNjIuMCAzOS43IDM2Mi4yIDM5LjQgMzYyLjQgMzkuMkMzNjIuNiAzOC45IDM2Mi45IDM4LjQgMzYzLjEgMzcuOUMzNjMuMyAzNy40IDM2My42IDM3LjAgMzYzLjcgMzYuOUMzNjMuOSAzNi44IDM2NC4yIDM2LjMgMzY0LjUgMzUuOEMzNjYuMCAzMy4yIDM2Ni41IDMyLjQgMzY5LjkgMjguM0MzNzIuMSAyNS43IDM3Ni4yIDIxLjcgMzc3LjkgMjAuNkMzNzguMyAyMC40IDM3OS4yIDE5LjcgMzc5LjkgMTkuMUMzODAuNiAxOC41IDM4MS4zIDE4LjAgMzgxLjUgMTguMEMzODEuNiAxOC4wIDM4MS45IDE3LjkgMzgyLjAgMTcuN0MzODIuNSAxNy4zIDM4NS40IDE1LjUgMzg1LjYgMTUuNUMzODUuNyAxNS41IDM4Ni4yIDE1LjIgMzg2LjYgMTQuOUMzODcuMSAxNC41IDM4Ny42IDE0LjIgMzg3LjcgMTQuMkMzODcuOSAxNC4yIDM4OC42IDE0LjAgMzg5LjIgMTMuNkMzODkuOCAxMy4zIDM5MC41IDEzLjAgMzkwLjcgMTMuMEMzOTAuOSAxMy4wIDM5MS4zIDEyLjggMzkxLjcgMTIuNUMzOTIuMCAxMi4zIDM5Mi43IDEyLjAgMzkzLjMgMTEuOUMzOTMuOSAxMS44IDM5NC43IDExLjUgMzk1LjEgMTEuMkMzOTUuNSAxMS4wIDM5Ni4xIDEwLjggMzk2LjQgMTAuOEMzOTYuNyAxMC44IDM5Ny45IDEwLjUgMzk4LjkgMTAuMUM0MDAuMCA5LjggNDAxLjQgOS40IDQwMi4wIDkuNEM0MDIuNiA5LjMgNDAzLjkgOS4wIDQwNC45IDguN0M0MDYuNSA4LjIgNDA3LjIgOC4xIDQxMy45IDguMUM0MjAuNiA4LjEgNDIxLjIgOC4yIDQyMi44IDguN0M0MjMuNiA5LjAgNDI0LjkgOS4zIDQyNS41IDkuNEM0MjYuMSA5LjUgNDI3LjUgOS44IDQyOC42IDEwLjFDNDI5LjYgMTAuNSA0MzAuOCAxMC44IDQzMS4xIDEwLjhDNDMxLjQgMTAuOCA0MzIuMCAxMS4wIDQzMi40IDExLjJDNDMyLjkgMTEuNSA0MzMuNiAxMS44IDQzNC4yIDExLjlDNDM0LjcgMTIuMCA0MzUuNCAxMi4zIDQzNS44IDEyLjVDNDM2LjIgMTIuOCA0MzYuNyAxMy4wIDQzNy4wIDEzLjBDNDM3LjIgMTMuMCA0MzcuOCAxMy4zIDQzOC40IDEzLjZDNDM4LjkgMTQuMCA0MzkuNCAxNC4zIDQzOS42IDE0LjNDNDM5LjcgMTQuMyA0NDAuMyAxNC41IDQ0MC44IDE0LjlDNDQxLjMgMTUuMiA0NDEuOCAxNS41IDQ0MS45IDE1LjVDNDQyLjIgMTUuNSA0NDUuOSAxNy45IDQ0Ny44IDE5LjNDNDUyLjAgMjIuMyA0NTcuOSAyOC4wIDQ1OS4wIDI5LjlDNDU5LjEgMzAuMiA0NTkuOCAzMS4yIDQ2MC41IDMyLjBDNDYxLjIgMzIuOCA0NjEuOCAzMy42IDQ2MS44IDMzLjdDNDYxLjggMzMuOCA0NjIuMCAzNC4yIDQ2Mi4zIDM0LjdDNDYzLjkgMzcuMiA0NjQuNSAzOC4yIDQ2NS42IDQwLjNDNDY3LjQgNDQuMSA0NjguMCA0NS40IDQ2OC4wIDQ2LjBDNDY4LjAgNDYuMyA0NjguMiA0Ni44IDQ2OC41IDQ3LjJDNDY4LjcgNDcuNiA0NjkuMCA0OC40IDQ2OS4xIDQ5LjFDNDY5LjIgNDkuOCA0NjkuNSA1MC45IDQ2OS44IDUxLjVDNDcwLjAgNTIuMSA0NzAuMyA1My4zIDQ3MC40IDU0LjFDNDcwLjUgNTUuMCA0NzAuOCA1Ni4xIDQ3MS4wIDU2LjZDNDcxLjggNTguMSA0NzIuMSA2MS41IDQ3MS45IDY3LjlDNDcxLjggNzMuMyA0NzEuOCA3My43IDQ3MS4yIDc1LjJDNDcwLjggNzYuMSA0NzAuNSA3Ny41IDQ3MC40IDc4LjJDNDcwLjMgNzkuMCA0NzAuMCA4MC4xIDQ2OS44IDgwLjhDNDY5LjUgODEuNCA0NjkuMiA4Mi40IDQ2OS4xIDgzLjBDNDY5LjEgODMuNiA0NjguOCA4NC40IDQ2OC41IDg0LjlDNDY4LjMgODUuMyA0NjguMCA4Ni4xIDQ2Ny45IDg2LjZDNDY3LjggODcuMSA0NjcuNiA4Ny43IDQ2Ny40IDg4LjBDNDY3LjIgODguMiA0NjYuOSA4OC44IDQ2Ni44IDg5LjRDNDY2LjYgOTAuMCA0NjYuMyA5MC42IDQ2Ni4xIDkwLjdDNDY2LjAgOTAuOSA0NjUuNyA5MS4zIDQ2NS42IDkxLjdDNDY1LjUgOTIuMSA0NjUuMiA5Mi44IDQ2NC45IDkzLjNDNDY0LjUgOTMuOCA0NjQuMyA5NC4zIDQ2NC4zIDk0LjRDNDY0LjMgOTQuNiA0NjMuOSA5NS4yIDQ2MS43IDk4LjRDNDU4LjEgMTAzLjggNDUzLjMgMTA4LjkgNDQ4LjUgMTEyLjRDNDQ3LjkgMTEyLjggNDQ3LjMgMTEzLjMgNDQ3LjEgMTEzLjZDNDQ2LjggMTEzLjggNDQ2LjUgMTE0LjAgNDQ2LjQgMTE0LjBDNDQ2LjMgMTE0LjAgNDQ1LjIgMTE0LjYgNDQ0LjEgMTE1LjRDNDQzLjAgMTE2LjEgNDQxLjkgMTE2LjggNDQxLjcgMTE2LjhDNDQxLjUgMTE2LjcgNDQxLjEgMTE3LjAgNDQwLjkgMTE3LjJDNDQwLjYgMTE3LjUgNDQwLjEgMTE3LjggNDM5LjcgMTE3LjlDNDM5LjMgMTE4LjAgNDM4LjggMTE4LjIgNDM4LjQgMTE4LjVDNDM4LjEgMTE4LjcgNDM3LjUgMTE5LjAgNDM3LjAgMTE5LjFDNDM2LjYgMTE5LjIgNDM1LjkgMTE5LjUgNDM1LjYgMTE5LjdDNDM1LjIgMTIwLjAgNDM0LjcgMTIwLjIgNDM0LjMgMTIwLjJDNDM0LjAgMTIwLjIgNDMzLjMgMTIwLjUgNDMyLjcgMTIwLjhDNDMyLjIgMTIxLjAgNDMxLjEgMTIxLjQgNDMwLjMgMTIxLjVDNDI5LjUgMTIxLjcgNDI4LjYgMTIyLjAgNDI4LjEgMTIyLjJDNDI3LjcgMTIyLjQgNDI2LjYgMTIyLjcgNDI1LjUgMTIyLjhDNDI0LjUgMTIyLjkgNDIzLjEgMTIzLjIgNDIyLjQgMTIzLjVDNDIwLjIgMTI0LjIgNDA4LjAgMTI0LjEgNDA0LjQgMTIzLjNDMzk5LjMgMTIyLjIgMzk1LjkgMTIxLjMgMzk0LjcgMTIwLjdDMzk0LjIgMTIwLjUgMzkzLjUgMTIwLjIgMzkzLjIgMTIwLjJDMzkyLjkgMTIwLjIgMzkyLjIgMTIwLjAgMzkxLjYgMTE5LjZDMzkxLjEgMTE5LjMgMzkwLjQgMTE5LjAgMzkwLjIgMTE5LjBDMzkwLjAgMTE5LjAgMzg5LjUgMTE4LjggMzg5LjIgMTE4LjVDMzg4LjkgMTE4LjMgMzg4LjMgMTE4LjAgMzg3LjkgMTE3LjlDMzg3LjYgMTE3LjggMzg2LjkgMTE3LjUgMzg2LjQgMTE3LjJDMzg0LjIgMTE1LjggMzgzLjMgMTE1LjIgMzgzLjEgMTE1LjJDMzgyLjkgMTE1LjIgMzgyLjYgMTE1LjAgMzgyLjQgMTE0LjhDMzgyLjEgMTE0LjUgMzgxLjggMTE0LjIgMzgxLjYgMTE0LjJDMzgxLjQgMTE0LjIgMzgwLjkgMTEzLjkgMzgwLjUgMTEzLjZDMzgwLjEgMTEzLjIgMzc5LjQgMTEyLjYgMzc4LjkgMTEyLjJDMzc0LjQgMTA5LjIgMzY4LjQgMTAyLjggMzY1LjIgOTcuNkMzNjQuOCA5Ni45IDM2NC4xIDk1LjkgMzYzLjcgOTUuM0MzNjMuMyA5NC43IDM2My4wIDk0LjAgMzYzLjAgOTMuOUMzNjMuMCA5My43IDM2Mi44IDkzLjQgMzYyLjUgOTMuMUMzNjIuMiA5Mi45IDM2Mi4wIDkyLjUgMzYyLjAgOTIuMkMzNjIuMCA5Mi4wIDM2MS43IDkxLjQgMzYxLjQgOTAuOUMzNjEuMCA5MC4zIDM2MC44IDg5LjggMzYwLjggODkuNkMzNjAuOCA4OS40IDM2MC41IDg4LjcgMzYwLjEgODguMUMzNTkuOCA4Ny40IDM1OS41IDg2LjYgMzU5LjUgODYuNEMzNTkuNSA4Ni4xIDM1OS4zIDg1LjQgMzU5LjAgODQuOUMzNTguNyA4NC4zIDM1OC40IDgzLjIgMzU4LjIgODIuNEMzNTguMSA4MS42IDM1Ny44IDgwLjYgMzU3LjYgODAuMkMzNTcuNCA3OS44IDM1Ny4xIDc4LjUgMzU3LjAgNzcuNEMzNTYuNiA3My4xIDM1NS4xIDczLjIgMzU0LjUgNzcuNUMzNTQuMyA3OC41IDM1NC4wIDgwLjAgMzUzLjggODAuOEMzNTMuNSA4MS41IDM1My4yIDgyLjYgMzUzLjEgODMuMUMzNTMuMCA4My43IDM1Mi44IDg0LjUgMzUyLjUgODQuOUMzNTIuMyA4NS4zIDM1Mi4wIDg2LjEgMzUxLjkgODYuNkMzNTEuOCA4Ny4xIDM1MS42IDg3LjcgMzUxLjQgODguMEMzNTEuMiA4OC4yIDM1MC45IDg4LjggMzUwLjggODkuNEMzNTAuNiA5MC4wIDM1MC4zIDkwLjYgMzUwLjEgOTAuN0MzNTAuMCA5MC45IDM0OS43IDkxLjMgMzQ5LjYgOTEuN0MzNDkuNSA5Mi4xIDM0OS4yIDkyLjggMzQ4LjkgOTMuM0MzNDguNSA5My44IDM0OC4yIDk0LjMgMzQ4LjIgOTQuNEMzNDguMyA5NC42IDM0Ny45IDk1LjIgMzQ1LjcgOTguNEMzNDIuMSAxMDMuOCAzMzcuMyAxMDguOSAzMzIuNSAxMTIuNEMzMzEuOSAxMTIuOCAzMzEuMyAxMTMuMyAzMzEuMSAxMTMuNkMzMzAuOCAxMTMuOCAzMzAuNSAxMTQuMCAzMzAuNCAxMTQuMEMzMzAuMyAxMTQuMCAzMjkuMiAxMTQuNiAzMjguMSAxMTUuNEMzMjcuMCAxMTYuMSAzMjUuOSAxMTYuOCAzMjUuNyAxMTYuOEMzMjUuNSAxMTYuOCAzMjUuMSAxMTcuMCAzMjQuOSAxMTcuMkMzMjQuNiAxMTcuNSAzMjQuMSAxMTcuOCAzMjMuNyAxMTcuOUMzMjMuMyAxMTguMCAzMjIuOCAxMTguMiAzMjIuNCAxMTguNUMzMjIuMSAxMTguNyAzMjEuNSAxMTkuMCAzMjEuMCAxMTkuMUMzMjAuNiAxMTkuMiAzMTkuOSAxMTkuNSAzMTkuNiAxMTkuN0MzMTkuMiAxMjAuMCAzMTguNyAxMjAuMiAzMTguMyAxMjAuMkMzMTguMCAxMjAuMiAzMTcuMyAxMjAuNSAzMTYuNyAxMjAuOEMzMTYuMiAxMjEuMCAzMTUuMSAxMjEuNCAzMTQuMyAxMjEuNUMzMTMuNSAxMjEuNyAzMTIuNiAxMjIuMCAzMTIuMSAxMjIuMkMzMTEuNyAxMjIuNCAzMTAuNiAxMjIuNyAzMDkuNSAxMjIuOEMzMDguNSAxMjIuOSAzMDcuMSAxMjMuMiAzMDYuNCAxMjMuNUMzMDQuMiAxMjQuMiAyOTIuMCAxMjQuMSAyODguNCAxMjMuM0MyODMuMyAxMjIuMiAyNzkuOSAxMjEuMyAyNzguNyAxMjAuN0MyNzguMiAxMjAuNSAyNzcuNSAxMjAuMiAyNzcuMiAxMjAuMkMyNzYuOSAxMjAuMiAyNzYuMiAxMjAuMCAyNzUuNiAxMTkuNkMyNzUuMSAxMTkuMyAyNzQuNCAxMTkuMCAyNzQuMiAxMTkuMEMyNzQuMCAxMTkuMCAyNzMuNSAxMTguOCAyNzMuMiAxMTguNUMyNzIuOSAxMTguMyAyNzIuMyAxMTguMCAyNzEuOSAxMTcuOUMyNzEuNiAxMTcuOCAyNzAuOSAxMTcuNSAyNzAuNCAxMTcuMkMyNjguMiAxMTUuOCAyNjcuMyAxMTUuMiAyNjcuMSAxMTUuMkMyNjYuOSAxMTUuMiAyNjYuNiAxMTUuMCAyNjYuNCAxMTQuOEMyNjYuMSAxMTQuNSAyNjUuOCAxMTQuMiAyNjUuNiAxMTQuMkMyNjUuNCAxMTQuMyAyNjQuOSAxMTMuOSAyNjQuNSAxMTMuNkMyNjQuMSAxMTMuMiAyNjMuNCAxMTIuNiAyNjIuOSAxMTIuMkMyNTguNCAxMDkuMiAyNTIuNCAxMDIuNyAyNDkuMyA5Ny44QzI0OC45IDk3LjEgMjQ4LjIgOTYuMSAyNDcuOCA5NS40QzI0Ny40IDk0LjcgMjQ3LjAgOTQuMCAyNDcuMCA5My45QzI0Ny4wIDkzLjcgMjQ2LjggOTMuNCAyNDYuNSA5My4xQzI0Ni4yIDkyLjkgMjQ2LjAgOTIuNSAyNDYuMCA5Mi4yQzI0Ni4wIDkyLjAgMjQ1LjcgOTEuNCAyNDUuNCA5MC45QzI0NS4wIDkwLjMgMjQ0LjggODkuOCAyNDQuOCA4OS42QzI0NC44IDg5LjQgMjQ0LjUgODguNyAyNDQuMSA4OC4xQzI0My44IDg3LjQgMjQzLjUgODYuNiAyNDMuNSA4Ni40QzI0My41IDg2LjEgMjQzLjMgODUuNCAyNDMuMCA4NC45QzI0Mi43IDg0LjMgMjQyLjQgODMuMiAyNDIuMiA4Mi40QzI0Mi4xIDgxLjYgMjQxLjggODAuNiAyNDEuNiA4MC4yQzI0MS40IDc5LjggMjQxLjEgNzguNSAyNDEuMCA3Ny40QzI0MC42IDczLjEgMjM5LjEgNzMuMiAyMzguNSA3Ny41QzIzOC4zIDc4LjUgMjM4LjAgODAuMCAyMzcuOCA4MC44QzIzNy41IDgxLjUgMjM3LjIgODIuNiAyMzcuMSA4My4xQzIzNy4wIDgzLjcgMjM2LjggODQuNSAyMzYuNSA4NC45QzIzNi4zIDg1LjMgMjM2LjAgODYuMSAyMzUuOSA4Ni42QzIzNS44IDg3LjEgMjM1LjYgODcuNyAyMzUuNCA4OC4wQzIzNS4yIDg4LjIgMjM0LjkgODguOCAyMzQuOCA4OS40QzIzNC42IDkwLjAgMjM0LjMgOTAuNiAyMzQuMSA5MC43QzIzNC4wIDkwLjkgMjMzLjcgOTEuMyAyMzMuNiA5MS43QzIzMy41IDkyLjEgMjMzLjIgOTIuOCAyMzIuOSA5My4zQzIzMi41IDkzLjggMjMyLjIgOTQuMyAyMzIuMiA5NC40QzIzMi4yIDk0LjYgMjMxLjkgOTUuMiAyMjkuNyA5OC40QzIyNi4xIDEwMy44IDIyMS4zIDEwOC45IDIxNi41IDExMi40QzIxNS45IDExMi44IDIxNS4zIDExMy4zIDIxNS4xIDExMy42QzIxNC44IDExMy44IDIxNC41IDExNC4wIDIxNC40IDExNC4wQzIxNC4zIDExNC4wIDIxMy4yIDExNC42IDIxMi4xIDExNS40QzIxMS4wIDExNi4xIDIwOS45IDExNi44IDIwOS43IDExNi44QzIwOS41IDExNi44IDIwOS4xIDExNy4wIDIwOC45IDExNy4yQzIwOC42IDExNy41IDIwOC4xIDExNy44IDIwNy43IDExNy45QzIwNy4zIDExOC4wIDIwNi44IDExOC4yIDIwNi40IDExOC41QzIwNi4xIDExOC43IDIwNS41IDExOS4wIDIwNS4wIDExOS4xQzIwNC42IDExOS4yIDIwMy45IDExOS41IDIwMy42IDExOS43QzIwMy4yIDEyMC4wIDIwMi43IDEyMC4yIDIwMi4zIDEyMC4yQzIwMi4wIDEyMC4yIDIwMS4zIDEyMC41IDIwMC43IDEyMC44QzIwMC4yIDEyMS4wIDE5OS4xIDEyMS40IDE5OC4zIDEyMS41QzE5Ny41IDEyMS43IDE5Ni42IDEyMi4wIDE5Ni4xIDEyMi4yQzE5NS43IDEyMi40IDE5NC42IDEyMi43IDE5My41IDEyMi44QzE5Mi41IDEyMi45IDE5MS4xIDEyMy4yIDE5MC40IDEyMy41QzE4OC4yIDEyNC4yIDE3Ni4wIDEyNC4xIDE3Mi40IDEyMy4zQzE2Ny4zIDEyMi4yIDE2My45IDEyMS4zIDE2Mi43IDEyMC43QzE2Mi4yIDEyMC41IDE2MS41IDEyMC4yIDE2MS4yIDEyMC4yQzE2MC45IDEyMC4yIDE2MC4yIDEyMC4wIDE1OS42IDExOS42QzE1OS4xIDExOS4zIDE1OC40IDExOS4wIDE1OC4yIDExOS4wQzE1OC4wIDExOS4wIDE1Ny41IDExOC44IDE1Ny4yIDExOC41QzE1Ni45IDExOC4zIDE1Ni4zIDExOC4wIDE1NS45IDExNy45QzE1NS42IDExNy44IDE1NC45IDExNy41IDE1NC40IDExNy4yQzE1Mi4yIDExNS44IDE1MS4zIDExNS4yIDE1MS4xIDExNS4yQzE1MC45IDExNS4yIDE1MC42IDExNS4wIDE1MC40IDExNC44QzE1MC4xIDExNC41IDE0OS44IDExNC4yIDE0OS42IDExNC4yQzE0OS40IDExNC4yIDE0OC45IDExMy45IDE0OC41IDExMy42QzE0OC4xIDExMy4yIDE0Ny40IDExMi42IDE0Ni45IDExMi4yQzE0Mi40IDEwOS4yIDEzNi40IDEwMi44IDEzMy4yIDk3LjdDMTMyLjggOTcuMCAxMzIuMiA5Ni4wIDEzMS44IDk1LjNDMTMxLjMgOTQuNyAxMzEuMCA5NC4wIDEzMS4wIDkzLjlDMTMxLjAgOTMuNyAxMzAuOCA5My40IDEzMC41IDkzLjFDMTMwLjIgOTIuOSAxMzAuMCA5Mi41IDEzMC4wIDkyLjJDMTMwLjAgOTIuMCAxMjkuNyA5MS40IDEyOS40IDkwLjlDMTI5LjAgOTAuMyAxMjguOCA4OS44IDEyOC44IDg5LjZDMTI4LjggODkuNCAxMjguNSA4OC43IDEyOC4xIDg4LjFDMTI3LjggODcuNCAxMjcuNSA4Ni42IDEyNy41IDg2LjRDMTI3LjUgODYuMSAxMjcuMyA4NS40IDEyNy4wIDg0LjlDMTI2LjcgODQuMyAxMjYuNCA4My4yIDEyNi4yIDgyLjRDMTI2LjEgODEuNiAxMjUuOCA4MC42IDEyNS42IDgwLjJDMTI1LjQgNzkuOCAxMjUuMSA3OC41IDEyNS4wIDc3LjRDMTI0LjYgNzMuMSAxMjMuMSA3My4yIDEyMi41IDc3LjVDMTIyLjMgNzguNSAxMjIuMCA4MC4wIDEyMS44IDgwLjhDMTIxLjUgODEuNSAxMjEuMiA4Mi42IDEyMS4xIDgzLjFDMTIxLjAgODMuNyAxMjAuOCA4NC41IDEyMC41IDg0LjlDMTIwLjMgODUuMyAxMjAuMCA4Ni4xIDExOS45IDg2LjZDMTE5LjggODcuMSAxMTkuNiA4Ny43IDExOS40IDg4LjBDMTE5LjIgODguMiAxMTguOSA4OC44IDExOC44IDg5LjRDMTE4LjYgOTAuMCAxMTguMyA5MC42IDExOC4xIDkwLjdDMTE4LjAgOTAuOSAxMTcuNyA5MS4zIDExNy42IDkxLjdDMTE3LjUgOTIuMSAxMTcuMiA5Mi44IDExNi45IDkzLjNDMTE2LjUgOTMuOCAxMTYuMiA5NC4zIDExNi4yIDk0LjRDMTE2LjIgOTQuNiAxMTUuOSA5NS4yIDExMy43IDk4LjRDMTEwLjEgMTAzLjggMTA1LjMgMTA4LjkgMTAwLjUgMTEyLjRDOTkuOSAxMTIuOCA5OS4zIDExMy4zIDk5LjEgMTEzLjZDOTguOCAxMTMuOCA5OC41IDExNC4wIDk4LjQgMTE0LjBDOTguMyAxMTQuMCA5Ny4yIDExNC42IDk2LjEgMTE1LjRDOTUuMCAxMTYuMSA5My45IDExNi44IDkzLjcgMTE2LjhDOTMuNSAxMTYuOCA5My4xIDExNy4wIDkyLjkgMTE3LjJDOTIuNiAxMTcuNSA5Mi4xIDExNy44IDkxLjcgMTE3LjlDOTEuMyAxMTguMCA5MC44IDExOC4yIDkwLjQgMTE4LjVDOTAuMSAxMTguNyA4OS41IDExOS4wIDg5LjAgMTE5LjFDODguNiAxMTkuMiA4Ny45IDExOS41IDg3LjYgMTE5LjdDODcuMiAxMjAuMCA4Ni43IDEyMC4yIDg2LjMgMTIwLjJDODYuMCAxMjAuMiA4NS4zIDEyMC41IDg0LjcgMTIwLjhDODQuMiAxMjEuMCA4My4xIDEyMS40IDgyLjMgMTIxLjVDODEuNSAxMjEuNyA4MC42IDEyMi4wIDgwLjEgMTIyLjJDNzkuNyAxMjIuNCA3OC42IDEyMi43IDc3LjUgMTIyLjhDNzYuNSAxMjIuOSA3NS4xIDEyMy4yIDc0LjUgMTIzLjRDNzMuMiAxMjMuOSA2MS41IDEyNC4xIDU5LjEgMTIzLjhaTTI3OS4xIDEwMy40QzI4MC4xIDEwMy4xIDI4MS4xIDEwMi43IDI4MS41IDEwMi41QzI4MS44IDEwMi4yIDI4Mi4yIDEwMi4wIDI4Mi4zIDEwMi4wQzI4Mi41IDEwMi4wIDI4My4xIDEwMS42IDI4My44IDEwMS4wQzI4NS42IDk5LjQgMjg3LjQgOTUuMiAyODguMCA5MS4xQzI4OC4xIDkwLjMgMjg4LjMgODguOSAyODguNSA4OC4wQzI4OC43IDg2LjggMjg5LjUgNzYuMyAyODkuNSA3NS4xQzI4OS41IDc1LjAgMjkwLjEgNzQuNyAyOTAuOSA3NC4zQzI5Mi40IDczLjcgMjkyLjQgNzMuNiAyOTEuOSA3Mi44QzI5MS42IDcyLjIgMjg0LjggNjYuOCAyODQuNCA2Ni44QzI4NC4wIDY2LjggMjgxLjkgNjguNCAyODAuNSA2OS44TDI3OS40IDcxLjBMMjc2LjUgNzEuMEMyNzQuOCA3MS4wIDI3My41IDcwLjkgMjczLjQgNzAuOEMyNzMuMyA3MC43IDI3My40IDY5LjUgMjczLjUgNjguM0MyNzMuNiA2Ny4wIDI3My45IDY0LjAgMjc0LjAgNjEuN0MyNzQuMSA1OS40IDI3NC4zIDU3LjQgMjc0LjQgNTcuM0MyNzQuNiA1Ni45IDI3OS4yIDU2LjkgMjc5LjQgNTcuM0MyNzkuNSA1Ny41IDI3OS42IDU4LjIgMjc5LjUgNTguOUMyNzkuNSA2MC42IDI3OS44IDYwLjkgMjgxLjkgNjAuNkMyODQuMyA2MC40IDI4Ny45IDU5LjQgMjg4LjcgNTguN0MyODguOSA1OC41IDI4OS4wIDU2LjggMjg5LjAgNTAuMkwyODkuMCA0Mi4wTDI5MC41IDQxLjNDMjkyLjUgNDAuNSAyOTIuNSAzOS45IDI5MC42IDM4LjZDMjg5LjggMzguMSAyODkuMCAzNy41IDI4OC45IDM3LjRDMjg1LjYgMzQuOSAyODMuNCAzMy41IDI4My4wIDMzLjZDMjgyLjcgMzMuNyAyODEuNyAzNC43IDI4MC42IDM1LjlMMjc4LjcgMzguMEwyNzEuNCAzOC4xQzI2NC44IDM4LjEgMjY0LjEgMzguMiAyNjQuMSAzOC41QzI2NC4wIDM4LjggMjY0LjIgMzkuMiAyNjQuNSAzOS41QzI2NS4wIDQwLjAgMjY1LjMgNDAuMCAyNzEuOSA0MC4wQzI3NS44IDQwLjAgMjc5LjAgNDAuMSAyNzkuMiA0MC4yQzI3OS41IDQwLjQgMjc5LjcgNTQuMiAyNzkuNCA1NC44QzI3OS4xIDU1LjIgMjc2LjEgNTUuMCAyNzUuMSA1NC41QzI3NC42IDU0LjIgMjc0LjAgNTQuMCAyNzMuOCA1NC4wQzI3My42IDU0LjAgMjczLjEgNTMuOCAyNzIuNSA1My41QzI3Mi4wIDUzLjMgMjcxLjEgNTIuOCAyNzAuNSA1Mi42QzI2OS45IDUyLjMgMjY4LjcgNTEuOCAyNjcuOSA1MS40QzI2Ny4wIDUwLjkgMjY2LjQgNTAuNyAyNjYuMyA1MC45QzI2Ni4yIDUxLjAgMjY1LjkgNTMuOSAyNjUuOCA1Ny40QzI2NS42IDYwLjggMjY1LjQgNjUuMSAyNjUuMiA2Ny4wTDI2NC45IDcwLjRMMjYzLjkgNzEuM0MyNjIuNyA3Mi41IDI2Mi43IDcyLjUgMjY1LjYgNzQuMEMyNjYuMiA3NC4zIDI2Ny4wIDc0LjcgMjY3LjQgNzUuMEMyNjcuOCA3NS4zIDI2OC41IDc1LjcgMjY4LjkgNzUuOUMyNjkuMyA3Ni4xIDI2OS44IDc2LjQgMjcwLjEgNzYuNkMyNzAuNiA3Ni45IDI3MS40IDc2LjIgMjcyLjggNzQuMEwyNzMuNSA3My4wTDI3Ni43IDczLjFMMjc5LjkgNzMuMUwyNzkuOCA3NS45QzI3OS43IDc5LjUgMjc5LjEgODYuNCAyNzguNiA4OC42QzI3OC40IDg5LjYgMjc4LjEgOTAuOCAyNzguMCA5MS4zQzI3Ny45IDkxLjggMjc3LjUgOTIuNiAyNzcuMSA5My4xQzI3Ni4yIDk0LjMgMjc1LjQgOTQuNCAyNzAuMCA5NC4wQzI2NS42IDkzLjggMjY0LjkgOTMuOCAyNjUuMiA5NC42QzI2NS4yIDk0LjggMjY1LjYgOTUuMCAyNjUuOSA5NS4wQzI2Ni44IDk1LjAgMjY5LjUgOTYuMCAyNzAuNyA5Ni44QzI3Mi4zIDk3LjkgMjcyLjkgOTkuMCAyNzMuMyAxMDEuNUMyNzMuNSAxMDIuNyAyNzMuNyAxMDMuNyAyNzMuOSAxMDMuOEMyNzQuMiAxMDQuMSAyNzcuMSAxMDMuOSAyNzkuMSAxMDMuNFpNMjk1LjUgMTAzLjBDMjk2LjMgMTAyLjIgMjk3LjggMTAxLjYgMzAyLjIgMTAwLjRDMzAzLjYgMTAwLjAgMzA1LjEgOTkuNiAzMDUuNiA5OS40QzMwNi4yIDk5LjIgMzA3LjQgOTguOCAzMDguNCA5OC42QzMxNS41IDk2LjQgMzE3LjkgOTUuNiAzMjAuOSA5NC41QzMyMy4yIDkzLjYgMzIzLjYgOTMuOSAzMjQuMCA5OC4wQzMyNC40IDEwMS4zIDMyNC40IDEwMS41IDMyNi4wIDEwMi4zQzMyOC43IDEwMy43IDMzMS4zIDEwMy4wIDMzMy4wIDEwMC41QzMzMy44IDk5LjMgMzMzLjkgOTkuMCAzMzQuMCA5Ny4wQzMzNC4xIDk0LjYgMzMzLjUgOTIuOSAzMzEuOSA5MC45QzMzMS4yIDkwLjAgMzI3LjcgODcuMCAzMjcuMyA4Ny4wQzMyNy4yIDg3LjAgMzI2LjggODYuOCAzMjYuNSA4Ni42QzMyNS44IDg2LjEgMzI1LjYgODYuMCAzMjIuMyA4NC44QzMxOS4zIDgzLjcgMzE3LjkgODMuOCAzMTguOCA4NS4xQzMyMC43IDg3LjYgMzIxLjAgODguMiAzMjEuMCA4OC41QzMyMS4wIDg4LjYgMzIxLjIgODkuMSAzMjEuNSA4OS40QzMyMi42IDkwLjggMzIyLjAgOTEuMiAzMTguNSA5MS4zTDMxNi4xIDkxLjRMMzE2LjEgODUuNkwzMTYuMSA3OS45TDMxOC4wIDc5LjhDMzIwLjIgNzkuNyAzMjAuNSA3OS45IDMyMC41IDgxLjRDMzIwLjUgODIuNCAzMjAuNiA4Mi41IDMyMS4xIDgyLjdDMzIyLjUgODMuMCAzMjcuMyA4Mi4xIDMyOS4wIDgxLjJMMzMwLjAgODAuN0wzMzAuMCA3My41QzMzMC4wIDY5LjIgMzMwLjEgNjYuMCAzMzAuMiA2NS44QzMzMC40IDY1LjUgMzMwLjggNjUuMiAzMzEuMiA2NS4wQzMzMi42IDY0LjYgMzMyLjMgNjQuMCAzMjguMiA2MC44QzMyNi4xIDU5LjEgMzI0LjIgNTcuOCAzMjQuMCA1Ny44QzMyMy44IDU3LjggMzIyLjggNTguNyAzMjEuOSA1OS45QzMyMC4wIDYyLjIgMzE5LjggNjIuMyAzMTcuNiA2Mi4yTDMxNi4xIDYyLjFMMzE2LjEgNTguMEMzMTYuMCA1My4xIDMxNi4wIDUyLjggMzE2LjkgNTIuOEMzMTguMSA1Mi44IDMxOC41IDUzLjIgMzE4LjUgNTQuM0MzMTguNSA1NC45IDMxOC42IDU1LjUgMzE4LjggNTUuN0MzMTkuMiA1Ni4xIDMyMi4xIDU2LjEgMzIzLjkgNTUuNkMzMjQuNyA1NS40IDMyNS44IDU1LjEgMzI2LjMgNTUuMEMzMjYuOCA1NC45IDMyNy42IDU0LjYgMzI3LjkgNTQuMkwzMjguNSA1My42TDMyOC41IDQ3LjVDMzI4LjUgNDEuOSAzMjguNSA0MS40IDMyOC45IDQxLjFDMzI5LjEgNDEuMCAzMjkuNyA0MC42IDMzMC4xIDQwLjJMMzMwLjggMzkuNkwzMjkuNyAzOC43QzMyOS4xIDM4LjMgMzI4LjMgMzcuNyAzMjguMCAzNy41QzMyNy43IDM3LjMgMzI2LjMgMzYuMyAzMjUuMCAzNS4zQzMyMy4zIDM0LjAgMzIyLjQgMzMuNSAzMjIuMCAzMy42QzMyMS44IDMzLjcgMzIwLjcgMzQuNyAzMTkuNyAzNS44TDMxNy44IDM3LjhMMzEwLjYgMzcuN0MzMDMuMiAzNy42IDMwMy4yIDM3LjYgMzAwLjYgMzYuNUMyOTkuNiAzNi4xIDI5OC45IDM1LjggMjk2LjggMzUuMUMyOTYuMSAzNC44IDI5NS40IDM0LjUgMjk1LjIgMzQuM0MyOTUuMCAzNC4xIDI5NC42IDM0LjAgMjk0LjQgMzQuMUMyOTQuMCAzNC4yIDI5NC4wIDM1LjYgMjk0LjAgNDUuM0MyOTQuMCA1MS41IDI5NC4xIDU2LjYgMjk0LjIgNTYuOUMyOTQuNSA1Ny43IDMwMC4zIDU2LjYgMzAyLjUgNTUuM0MzMDMuMSA1NC45IDMwMy40IDU0LjUgMzAzLjUgNTMuOUMzMDMuNyA1My4wIDMwNC42IDUyLjUgMzA1LjcgNTIuOUwzMDYuNCA1My4xTDMwNi40IDU3LjNDMzA2LjUgNjAuNCAzMDYuNCA2MS43IDMwNi4yIDYxLjlDMzA1LjcgNjIuNiAzMDEuMyA2Mi4zIDMwMC40IDYxLjZDMzAwLjAgNjEuMyAyOTkuNSA2MS4wIDI5OS40IDYxLjBDMjk5LjIgNjEuMCAyOTcuOCA2MC40IDI5Ni4zIDU5LjdDMjk0LjAgNTguNyAyOTMuNCA1OC41IDI5My4yIDU4LjhDMjkzLjAgNTkuMSAyOTIuOSA2Ni4wIDI5My4wIDc4LjlDMjkzLjAgODUuMCAyOTMuMSA4NS4xIDI5NC42IDg0LjhDMjk3LjAgODQuNCAyOTkuMyA4My43IDMwMC40IDgzLjJDMzAxLjggODIuNSAzMDEuOSA4Mi4yIDMwMi4xIDgwLjZMMzAyLjEgNzkuOUwzMDQuMCA3OS44QzMwNS40IDc5LjggMzA2LjAgNzkuOCAzMDYuMiA4MC4xQzMwNi42IDgwLjYgMzA2LjYgOTEuNSAzMDYuMiA5MS44QzMwNS44IDkyLjAgMzAyLjIgOTIuMiAyOTUuMCA5Mi41TDI4OS4xIDkyLjZMMjg5LjAgOTMuM0MyODkuMCA5My43IDI4OS4xIDk0LjIgMjg5LjMgOTQuNEMyODkuNiA5NC44IDI5MC42IDk2LjcgMjkyLjQgMTAwLjJDMjkzLjYgMTAyLjcgMjk0LjMgMTAzLjggMjk0LjUgMTAzLjhDMjk0LjYgMTAzLjggMjk1LjEgMTAzLjQgMjk1LjUgMTAzLjBaTTM4MC45IDEwMi42QzM4MS40IDEwMi40IDM4Mi41IDEwMS45IDM4My4yIDEwMS42QzM4Ni40IDEwMC4xIDM4OC45IDk4LjkgMzg5LjIgOTguN0MzODkuNSA5OC42IDM5MC4wIDk4LjMgMzkwLjQgOTguMUMzOTEuNyA5Ny40IDM5NC4xIDk1LjkgMzk2LjEgOTQuNUMzOTcuMSA5My44IDQwMS4xIDkwLjEgNDAyLjIgODguOUM0MDMuOCA4Ny4yIDQwNi41IDgzLjEgNDA3LjQgODEuMUM0MDguOSA3Ny44IDQwOS4zIDc2LjggNDA5LjggNzUuMEM0MDkuOSA3NC41IDQxMC4yIDczLjUgNDEwLjQgNzIuOEM0MTAuNiA3Mi4wIDQxMC45IDcwLjcgNDExLjAgNjkuOUM0MTEuMiA2OS4xIDQxMS40IDY3LjQgNDExLjYgNjYuMkw0MTEuOSA2NC4xTDQxMy40IDY0LjFMNDE0LjkgNjQuMUw0MTQuOSA3NS4zTDQxNS4wIDg2LjVMNDEyLjcgODguNUM0MTEuNCA4OS42IDQxMC4xIDkwLjcgNDA5LjggOTEuMEM0MDkuNCA5MS4yIDQwOS4xIDkxLjQgNDA5LjAgOTEuNUM0MDguOSA5MS42IDQwOC42IDkxLjggNDA4LjIgOTIuMUM0MDcuOSA5Mi4zIDQwNy4wIDkyLjkgNDA2LjIgOTMuNUM0MDUuNSA5NC4wIDQwNC41IDk0LjcgNDA0LjAgOTUuMEM0MDMuNSA5NS4zIDQwMi44IDk1LjcgNDAyLjQgOTYuMEM0MDIuMCA5Ni4zIDQwMS4yIDk2LjcgNDAwLjYgOTcuMEMzOTcuNyA5OC41IDM5Ni4xIDk5LjQgMzk2LjEgOTkuOUMzOTYuMSAxMDAuNSAzOTYuOSAxMDAuNSAzOTkuOSA5OS42QzQwMy4yIDk4LjcgNDA3LjIgOTcuMiA0MDguNSA5Ni41QzQwOS4xIDk2LjIgNDA5LjYgOTYuMCA0MDkuNyA5Ni4wQzQwOS45IDk2LjAgNDEwLjkgOTUuNSA0MTIuMSA5NS4wQzQxNC41IDkzLjggNDE0LjkgOTMuOCA0MTUuMSA5NS4yQzQxNS43IDk3LjkgNDE2LjkgOTkuNCA0MTkuNCAxMDAuNEM0MjAuNiAxMDAuOCA0MjEuMiAxMDAuOSA0MzAuOCAxMDAuOUM0NDEuOSAxMDAuOSA0NDQuMiAxMDAuNyA0NDYuOSA5OS4zQzQ0OS4yIDk4LjIgNDUwLjEgOTYuNSA0NDkuNSA5NC40QzQ0OS4yIDkzLjQgNDQ4LjEgOTIuMCA0NDcuNyA5Mi4wQzQ0Ny41IDkyLjAgNDQ3LjEgOTEuNyA0NDYuNyA5MS4zTDQ0Ni4wIDkwLjdMNDQ2LjAgODYuNkM0NDYuMCA4NC40IDQ0NS45IDgyLjUgNDQ1LjggODIuM0M0NDUuNCA4MS43IDQ0NC44IDgyLjMgNDQ0LjQgODMuNUM0NDMuOCA4NS4wIDQ0My4zIDg2LjIgNDQyLjAgODguOEM0NDAuNCA5Mi4xIDQ0MC42IDkyLjAgNDMzLjAgOTIuMEM0MjUuNyA5Mi4wIDQyNi4wIDkyLjEgNDI1LjggODkuN0M0MjUuNiA4Ny4zIDQyNS44IDg3LjAgNDI3LjggODUuM0M0MzAuMSA4My41IDQzMy4wIDgwLjggNDM1LjcgNzcuOUM0MzkuOSA3My41IDQzOS45IDczLjUgNDQwLjcgNzMuNUM0NDIuMyA3My41IDQ0My40IDcyLjUgNDQyLjMgNzIuMUM0NDEuOSA3MS45IDQ0MC44IDcxLjMgNDM4LjMgNjkuOEM0MzcuOCA2OS41IDQzNi45IDY5LjEgNDM2LjMgNjguOEM0MzUuNyA2OC41IDQzNC45IDY4LjAgNDM0LjQgNjcuNkM0MzMuOSA2Ny4zIDQzMy4zIDY3LjAgNDMzLjAgNjYuOUM0MzIuOCA2Ni44IDQzMi40IDY2LjYgNDMyLjIgNjYuNEM0MzIuMSA2Ni4yIDQzMS42IDY2LjAgNDMxLjIgNjYuMEM0MzAuNiA2Ni4wIDQzMC40IDY2LjIgNDI5LjYgNjcuN0M0MjguMyA3MC4yIDQyNi43IDcyLjggNDI2LjMgNzIuOUM0MjUuOCA3My4xIDQyNS43IDcyLjEgNDI1LjggNjguMEw0MjUuOSA2NC4xTDQzNi42IDY0LjBDNDQyLjUgNjMuOSA0NDcuNSA2My44IDQ0Ny43IDYzLjdDNDQ4LjUgNjMuMSA0NDguMCA2Mi40IDQ0NS40IDYwLjNDNDQ0LjAgNTkuMiA0NDIuNSA1Ny45IDQ0Mi4wIDU3LjVDNDQxLjUgNTcuMSA0NDAuNyA1Ni40IDQ0MC4yIDU2LjBDNDM5LjYgNTUuNyA0MzkuMCA1NS4zIDQzOC44IDU1LjFDNDM4LjQgNTQuOCA0MzcuNSA1NS44IDQzNC44IDU5LjVMNDMzLjEgNjEuOUw0MjIuOCA2MS45QzQxMy43IDYyLjAgNDEyLjUgNjIuMCA0MTIuMyA2MS42QzQxMi4zIDYxLjQgNDEyLjMgNTkuMCA0MTIuNSA1Ni4zTDQxMi44IDUxLjRMNDEzLjkgNTAuNEM0MTQuNyA0OS43IDQxNS4wIDQ5LjIgNDE0LjkgNDkuMEM0MTQuNyA0OC41IDQxNC44IDQ4LjYgNDA3LjAgNDcuOUM0MDQuNyA0Ny43IDQwMi41IDQ3LjQgNDAyLjEgNDcuNEM0MDEuNyA0Ny4zIDQwMS4yIDQ3LjMgNDAxLjIgNDcuNEM0MDEuMSA0Ny41IDQwMS4wIDUwLjcgNDAxLjAgNTQuNEM0MDAuOSA1OC4xIDQwMC44IDYxLjMgNDAwLjcgNjEuNkM0MDAuNSA2Mi4wIDM5OS43IDYyLjAgMzkwLjggNjIuMUMzODEuMiA2Mi4xIDM4MS4xIDYyLjEgMzgxLjEgNjIuNkMzODAuOSA2My44IDM4MS4yIDYzLjkgMzkxLjIgNjQuMEw0MDAuNiA2NC4xTDQwMC42IDY1LjRDNDAwLjMgNzAuNSAzOTguNCA3OC4zIDM5Ni40IDgyLjVDMzkzLjAgODkuNyAzODcuMyA5Ni4yIDM4MC4yIDEwMS4xQzM3OC4wIDEwMi43IDM3OC41IDEwMy42IDM4MC45IDEwMi42Wk03Mi41IDkyLjRDNzQuNyA5MS45IDc1LjAgOTEuNiA3NC44IDkwLjNDNzQuNiA4OS40IDc0LjYgODkuNCA3My40IDg5LjJDNzIuNyA4OS4xIDcxLjMgODkuMCA3MC4zIDg5LjBDNjkuMiA4OS4wIDY4LjUgODguOSA2OC4zIDg4LjdDNjguMSA4OC4zIDY3LjYgODYuMyA2Ny4xIDgzLjZDNjYuMCA3Ny4wIDY1LjEgNzMuMiA2NC4yIDcxLjNDNjIuOSA2OC4zIDU5LjMgNjUuNSA1Ni4xIDY0LjlDNTMuNyA2NC41IDUzLjggNjMuOCA1Ni40IDYzLjFDNTcuNyA2Mi44IDU5LjAgNjIuMyA2MC4wIDYxLjdDNjAuMiA2MS42IDYwLjggNjEuMyA2MS4yIDYxLjFDNjIuNyA2MC40IDY2LjAgNTcuNiA2Ni4wIDU2LjlDNjYuMCA1Ni44IDY2LjIgNTYuNCA2Ni41IDU2LjBDNjcuMyA1NS4wIDY4LjAgNTIuMSA2OC4wIDUwLjFDNjguMCA0OC4wIDY3LjMgNDUuNSA2Ni4yIDQzLjZDNjUuNCA0Mi4xIDYyLjIgMzkuMCA2MS41IDM5LjBDNjEuMyAzOS4wIDYwLjggMzguOCA2MC41IDM4LjZDNTkuOCAzOC4xIDU3LjggMzcuMyA1Ni40IDM3LjBDNTIuNSAzNi4xIDUwLjYgMzYuMCAzNS44IDM2LjFMMjEuMSAzNi4xTDIxLjAgMzcuMkMyMS4wIDM3LjggMjEuMSAzOC40IDIxLjIgMzguNkMyMS4zIDM4LjcgMjIuNCAzOC45IDIzLjcgMzguOUMyNy4zIDM5LjEgMjcuNiAzOS4yIDI3LjggNDAuNEMyOC4wIDQxLjcgMjguMCA4Ni4zIDI3LjggODcuNkwyNy42IDg4LjZMMjUuOSA4OC44QzI0LjkgODguOSAyMy40IDg5LjEgMjIuNiA4OS4yTDIxLjEgODkuNEwyMS4xIDkwLjZMMjEuMSA5MS45TDM0LjIgOTEuOUM0OC45IDkyLjAgNDguMSA5Mi4xIDQ3LjggOTAuM0M0Ny42IDg5LjIgNDcuMyA4OS4yIDQzLjIgODguOUM0MS41IDg4LjcgNDEuMCA4OC42IDQwLjkgODguM0M0MC44IDg4LjEgNDAuNiA4My4wIDQwLjYgNzcuMUw0MC40IDY2LjNMNDEuMCA2Ni4wQzQxLjQgNjUuOCA0Mi40IDY1LjcgNDQuMiA2NS44QzQ3LjIgNjUuOSA0OC44IDY2LjUgNTAuMCA2Ny45QzUxLjIgNjkuMiA1Mi41IDcyLjYgNTIuOSA3NS4yQzUzLjAgNzUuOSA1My4yIDc3LjMgNTMuNSA3OC41QzU0LjggODQuMiA1NS4wIDg1LjIgNTUuMCA4NS45QzU1LjAgODkuMiA1OC4wIDkyLjAgNjIuMiA5Mi44QzYzLjYgOTMuMSA3MC43IDkyLjggNzIuNSA5Mi40Wk0xNjkuMSA5Mi42QzE3NC43IDkxLjcgMTc2LjEgOTEuMyAxNzkuNSA4OS43QzE4Mi4zIDg4LjMgMTgyLjQgODguMyAxODQuNCA4Ni43QzE4Ny4xIDg0LjYgMTkwLjMgODAuNiAxOTEuMSA3OC40QzE5MS4yIDc4LjAgMTkxLjQgNzcuNSAxOTEuNSA3Ny40QzE5Mi41IDc2LjAgMTkzLjggNzAuMiAxOTMuOSA2NS45QzE5NC4yIDU4LjAgMTkyLjAgNTEuMSAxODcuNSA0NS44QzE4Ni4wIDQ0LjAgMTgyLjUgNDEuMyAxODEuMyA0MC45QzE4MS4wIDQwLjggMTgwLjcgNDAuNiAxODAuNSA0MC40QzE4MC4zIDQwLjIgMTgwLjAgNDAuMCAxNzkuOCA0MC4wQzE3OS42IDQwLjAgMTc5LjAgMzkuOCAxNzguNiAzOS42QzE3Ny40IDM5LjAgMTc0LjMgMzguMSAxNzEuNiAzNy42QzE2OS40IDM3LjIgMTY3LjYgMzcuMSAxNTQuNiAzNy4xTDE0MC4xIDM3LjFMMTQwLjAgMzguMkMxNDAuMCAzOC44IDE0MC4xIDM5LjQgMTQwLjIgMzkuNkMxNDAuMyAzOS43IDE0MS40IDM5LjkgMTQyLjcgMzkuOUMxNDYuMyA0MC4xIDE0Ni42IDQwLjIgMTQ2LjggNDEuNEMxNDcuMSA0My4wIDE0Ny4wIDg3LjcgMTQ2LjcgODguOEMxNDYuNCA4OS45IDE0Ni40IDg5LjkgMTQzLjIgOTAuMUMxNDEuNyA5MC4yIDE0MC43IDkwLjQgMTQwLjQgOTAuN0MxNDAuMCA5MS4xIDEzOS44IDkyLjUgMTQwLjIgOTIuOEMxNDAuMyA5Mi45IDE0Ni4yIDkzLjAgMTUzLjUgOTMuMEMxNjQuMyA5My4wIDE2Ny4xIDkyLjkgMTY5LjEgOTIuNlpNMjI2LjIgOTIuN0MyMjYuNiA5Mi4zIDIyNi42IDkwLjkgMjI2LjEgOTAuNUMyMjUuOSA5MC4zIDIyNC42IDkwLjEgMjIzLjEgOTAuMEMyMjEuNiA4OS44IDIyMC4zIDg5LjYgMjIwLjEgODkuNUMyMjAuMCA4OS4zIDIxOS45IDgxLjMgMjE5LjkgNjUuMEMyMTkuOSAzNy4xIDIxOS41IDQwLjEgMjIyLjcgNDAuMEMyMjQuOCA0MC4wIDIyNS43IDM5LjggMjI2LjIgMzkuNEMyMjYuNiAzOS4xIDIyNi42IDM3LjYgMjI2LjIgMzcuM0MyMjUuOSAzNy4xIDIyMi4zIDM3LjAgMjEzLjAgMzcuMUwyMDAuMSAzNy4xTDIwMC4xIDM4LjRMMjAwLjEgMzkuNkwyMDEuOSAzOS44QzIwMi44IDM5LjkgMjA0LjMgNDAuMSAyMDUuMSA0MC4yTDIwNi42IDQwLjRMMjA2LjggNDMuNkMyMDYuOSA0NS40IDIwNi45IDU1LjAgMjA2LjkgNjUuMEMyMDYuOSA3NS4wIDIwNi45IDg0LjYgMjA2LjggODYuNEwyMDYuNiA4OS42TDIwNS42IDg5LjhDMjA1LjEgODkuOSAyMDMuNyA5MC4wIDIwMi42IDkwLjFDMjAxLjUgOTAuMSAyMDAuNCA5MC4zIDIwMC4zIDkwLjRDMjAwLjAgOTAuNSAxOTkuOSA5Mi42IDIwMC4yIDkyLjhDMjAwLjUgOTMuMiAyMjUuOSA5My4wIDIyNi4yIDkyLjdaTTEwNS4yIDkxLjdDMTA1LjYgOTEuMyAxMDUuNiA4OS45IDEwNS4xIDg5LjVDMTA0LjkgODkuMyAxMDMuNiA4OS4xIDEwMi4xIDg5LjBDMTAwLjYgODguOCA5OS4zIDg4LjYgOTkuMSA4OC41Qzk5LjAgODguMyA5OC45IDgwLjMgOTguOSA2NC4wQzk4LjkgMzYuMSA5OC41IDM5LjEgMTAxLjcgMzkuMEMxMDMuOCAzOS4wIDEwNC43IDM4LjggMTA1LjIgMzguNEMxMDUuNiAzOC4xIDEwNS42IDM2LjYgMTA1LjIgMzYuM0MxMDQuOSAzNi4xIDEwMS4zIDM2LjAgOTIuMCAzNi4xTDc5LjEgMzYuMUw3OS4xIDM3LjRMNzkuMSAzOC42TDgwLjkgMzguOEM4MS44IDM4LjkgODMuMyAzOS4xIDg0LjEgMzkuMkw4NS42IDM5LjRMODUuOCA0Mi42Qzg2LjAgNDYuOCA4Ni4wIDgxLjIgODUuOCA4NS40TDg1LjYgODguNkw4NC42IDg4LjhDODQuMSA4OC45IDgyLjcgODkuMCA4MS42IDg5LjFDODAuNSA4OS4xIDc5LjQgODkuMyA3OS4zIDg5LjRDNzkuMCA4OS41IDc4LjkgOTEuNiA3OS4yIDkxLjhDNzkuNSA5Mi4yIDEwNC45IDkyLjAgMTA1LjIgOTEuN1pNMTYwLjEgODkuOEMxNTkuOCA4OS4zIDE1OS43IDQ1LjIgMTU5LjkgNDIuMkwxNjAuMSA0MC4xTDE2My4wIDQwLjFDMTY1LjkgNDAuMCAxNjkuMSA0MC42IDE3MC41IDQxLjVDMTcwLjggNDEuNyAxNzEuNSA0Mi4xIDE3Mi4xIDQyLjRDMTc1LjYgNDQuMyAxNzkuMSA1MC4wIDE4MC4wIDU1LjJDMTgwLjEgNTYuMCAxODAuNCA1Ny4yIDE4MC41IDU3LjlDMTgwLjkgNjAuMSAxODEuMSA2Ni45IDE4MC44IDY5LjlDMTgwLjIgNzUuNCAxNzguOSA3OS42IDE3Ni42IDgzLjBDMTc1LjUgODQuNiAxNzIuMiA4OC4wIDE3MS43IDg4LjBDMTcxLjUgODguMCAxNzEuMSA4OC4yIDE3MC43IDg4LjRDMTY5LjMgODkuNCAxNjcuMCA5MC4wIDE2My42IDkwLjJDMTYwLjYgOTAuMyAxNjAuMyA5MC4zIDE2MC4xIDg5LjhaTTMwMi4xIDc3LjRDMzAyLjAgNzcuMyAzMDIuMCA3NC4yIDMwMi4xIDcwLjdMMzAyLjEgNjQuNEwzMDQuMCA2NC4zQzMwNS4xIDY0LjMgMzA1LjkgNjQuMyAzMDYuMSA2NC41QzMwNi42IDY0LjkgMzA2LjcgNzcuMCAzMDYuMiA3Ny40QzMwNS44IDc3LjkgMzAyLjMgNzcuOSAzMDIuMSA3Ny40Wk0zMTYuMSA3Ny40QzMxNi4wIDc3LjMgMzE2LjAgNzQuMiAzMTYuMSA3MC43TDMxNi4xIDY0LjRMMzE4LjAgNjQuM0MzMTkuMSA2NC4zIDMxOS45IDY0LjMgMzIwLjEgNjQuNUMzMjAuNiA2NC45IDMyMC43IDc3LjAgMzIwLjIgNzcuNEMzMTkuOCA3Ny45IDMxNi4zIDc3LjkgMzE2LjEgNzcuNFpNNDAuNyA2Mi43QzQwLjIgNjIuMiA0MC41IDM5LjYgNDEuMCAzOS4yQzQxLjYgMzguOCA0Ny43IDM5LjEgNDkuMiAzOS42QzUyLjIgNDAuNiA1NC40IDQyLjggNTUuMiA0NS41QzU1LjkgNDguMCA1Ni4wIDQ4LjUgNTYuMCA1MC42QzU2LjAgNTMuNCA1NS4zIDU2LjMgNTQuMyA1Ny45QzUyLjYgNjAuNyA1MC45IDYxLjkgNDcuNSA2Mi44QzQ2LjEgNjMuMSA0MS4xIDYzLjEgNDAuNyA2Mi43Wk00MzAuMSA2MC4xQzQzMi4wIDU5LjMgNDMzLjUgNTYuNiA0MzMuMSA1NC40QzQzMi40IDUwLjMgNDI4LjAgNDguMiA0MjAuNyA0OC42QzQxNi4yIDQ4LjggNDE2LjEgNDguOSA0MTguNyA1MS4zQzQyMC45IDUzLjUgNDIzLjAgNTYuMSA0MjQuMyA1OC4zQzQyNC43IDU5LjIgNDI1LjQgNjAuMCA0MjUuOCA2MC4yQzQyNi42IDYwLjYgNDI5LjAgNjAuNiA0MzAuMSA2MC4xWk0zODguMiA1Ni4zQzM5MC43IDU0LjkgMzkyLjAgNTIuMCAzOTIuMSA0Ny45TDM5Mi4yIDQ1LjFMNDE0LjQgNDUuMUw0MzYuNiA0NS4xTDQzNi41IDQ3LjVDNDM2LjUgNDguOCA0MzYuNCA1MC43IDQzNi4yIDUxLjhDNDM1LjkgNTQuOSA0MzYuMiA1NS4xIDQzOS4wIDUzLjRDNDM5LjcgNTMuMCA0NDAuNyA1Mi40IDQ0MS4yIDUyLjFDNDQxLjcgNTEuOCA0NDIuNSA1MS4zIDQ0Mi45IDUxLjFDNDQzLjMgNTAuOSA0NDQuNCA1MC4xIDQ0NS4zIDQ5LjNDNDQ2LjQgNDguNCA0NDcuNiA0Ny44IDQ0OC40IDQ3LjVDNDUwLjggNDYuOCA0NTAuOCA0Ni42IDQ0Ny44IDQzLjlDNDQ2LjYgNDIuOSA0NDQuNyA0MS4xIDQ0My41IDQwLjBDNDQyLjMgMzguOSA0NDEuMyAzOC4wIDQ0MS4zIDM4LjBDNDQxLjMgMzguMCA0NDAuMCAzOS4xIDQzOC42IDQwLjVMNDM1LjkgNDMuMEw0MjcuNCA0Mi45QzQxOC40IDQyLjkgNDE3LjkgNDIuOCA0MTkuNiA0MS44QzQyMS44IDQwLjUgNDIyLjcgMzcuMyA0MjEuNCAzNS40QzQxOS44IDMzLjEgNDE2LjQgMzIuMCA0MTAuNiAzMi4wQzQwNy4xIDMyLjAgNDA2LjcgMzIuMiA0MDcuOCAzMy41QzQwOS4zIDM1LjMgNDEwLjUgMzguMiA0MTAuOCA0MS4wQzQxMC44IDQxLjQgNDExLjEgNDEuNyA0MTEuNSA0MS45QzQxMS44IDQyLjEgNDEyLjEgNDIuNCA0MTIuMSA0Mi42QzQxMi4xIDQzLjAgMzkyLjUgNDMuMiAzOTEuOCA0Mi44QzM5MS41IDQyLjYgMzkxLjIgNDEuOSAzOTAuOSA0MS4wQzM5MC4zIDM4LjggMzg5LjQgMzguMSAzODguOSAzOS42QzM4OC4yIDQyLjAgMzg2LjggNDMuNyAzODQuMiA0NS40QzM4MS4wIDQ3LjUgMzc5LjkgNDkuMSAzNzkuOSA1MS43QzM4MC4wIDU1LjkgMzg0LjUgNTguNSAzODguMiA1Ni4zWk0zMDMuOCA1MC41QzMwMy40IDUwLjAgMzAzLjQgNDAuNSAzMDMuOCA0MC4wQzMwNC4yIDM5LjYgMzE3LjggMzkuNiAzMTguMiA0MC4wQzMxOC42IDQwLjUgMzE4LjYgNTAuMCAzMTguMiA1MC40QzMxNy44IDUwLjkgMzA0LjIgNTAuOSAzMDMuOCA1MC41WiIgZmlsbD0iI2ZmZiIgZmlsbC1ydWxlPSJldmVub2RkIi8+PC9zdmc+");}
#bz{position:fixed; inset:0; z-index:9999;
  display:flex; align-items:center; justify-content:center;
  background:linear-gradient(150deg,#fff1f7 0%,#fffdf0 44%,#e9fbff 100%);
  overflow:hidden;
  opacity:1;
  transition:opacity .72s ease, visibility .72s;}
#bz[hidden]{display:none}
#bz.is-out{opacity:0; visibility:hidden}
#bz .lockup{position:relative;
  width:var(--w);
  display:flex; flex-direction:column; align-items:center;
  transform:translateY(-1.2vh) rotate(-1.2deg);
  z-index:5;}
#bz .rays{position:absolute; left:50%; top:46%;
  width:150vmax; aspect-ratio:1;
  transform:translate(-50%,-50%);
  background:repeating-conic-gradient(from 0deg at 50% 50%,
      rgba(255,45,111,.17) 0 3.6deg,
      rgba(0,0,0,0) 3.6deg 7.2deg,
      rgba(255,180,0,.14) 7.2deg 10.8deg,
      rgba(0,0,0,0) 10.8deg 14.4deg);
  opacity:0;
  pointer-events:none;
  will-change:transform;}
#bz.play .rays{animation:spin 72s linear infinite, fadeIn 1.6s ease-out .1s forwards}
@keyframes spin{to{transform:translate(-50%,-50%) rotate(360deg)}}
@keyframes fadeIn{to{opacity:1}}
#bz .glare{position:absolute; inset:0; z-index:1; pointer-events:none;
  background:
    radial-gradient(circle at 50% 44%,
      #fff 0 22%, rgba(255,255,255,.97) 34%, rgba(255,238,250,.9) 44%,
      rgba(255,255,255,.96) 52%, rgba(255,250,255,.7) 70%,
      rgba(252,242,255,.4) 86%, rgba(255,255,255,0) 100%);
  opacity:1;
  will-change:opacity;}
#bz .glare i{position:absolute; display:block; font-style:normal}
#bz .glare .flash{inset:0; background:#fff; opacity:0}
#bz.play .glare{animation:glareDissolve 1.16s cubic-bezier(.32,.42,.4,1) .14s both}
#bz.play .glare .flash{animation:flashOut .38s ease-out both}
@keyframes flashOut{0%{opacity:.82} 55%{opacity:.5} 100%{opacity:0}}
@keyframes glareDissolve{
  0%  {opacity:1}
  40% {opacity:.97}
  72% {opacity:.62}
  100%{opacity:0}
}
#bz .vignette{position:absolute; inset:0; pointer-events:none;
  background:radial-gradient(66% 62% at 50% 45%,
     #fff 0 30%, rgba(255,255,255,.72) 48%, rgba(255,255,255,.18) 68%, rgba(255,255,255,0) 86%);}
#bz .checker{position:absolute; left:0; right:0; height:3.1vmin; pointer-events:none;
  background-image:conic-gradient(var(--hot-pink) 0 25%, #fff 0 50%, var(--hot-pink) 0 75%, #fff 0);
  background-size:3.1vmin 3.1vmin;
  opacity:.5;}
#bz .checker.top{top:0}
#bz .checker.bottom{bottom:0; opacity:.45;
  background-image:conic-gradient(var(--hot-cyan) 0 25%, #fff 0 50%, var(--hot-cyan) 0 75%, #fff 0);}
#bz .dots{position:absolute; inset:0; pointer-events:none;
  background-image:radial-gradient(rgba(255,45,111,.9) 1.2px, transparent 1.4px);
  background-size:12px 12px;
  opacity:.16;}
#bz .spark{font-style:normal; line-height:1;
  color:#fff;
  text-shadow:0 0 6px currentColor;
  animation:sparkTwinkle 2.6s ease-in-out infinite;}
@keyframes sparkTwinkle{
  0%,100%{opacity:.35; transform:scale(.85) rotate(0deg)}
  50%    {opacity:1;   transform:scale(1.15) rotate(18deg)}
}
#bz .mask-title{-webkit-mask-image:var(--mask-title);
  mask-image:var(--mask-title);
  -webkit-mask-size:100% 100%;
  mask-size:100% 100%;
  -webkit-mask-repeat:no-repeat;
  mask-repeat:no-repeat;}
#bz .mask-badge{-webkit-mask-image:var(--mask-badge);
  mask-image:var(--mask-badge);
  -webkit-mask-size:100% 100%;
  mask-size:100% 100%;
  -webkit-mask-repeat:no-repeat;
  mask-repeat:no-repeat;}
#bz .ink{position:absolute; inset:-2px 0; width:200%;
  background-image:var(--ramp);
  animation:flow 14s linear infinite;}
@keyframes flow{to{transform:translateX(-50%)}}
#bz .title-shape .ink{background-image:repeating-linear-gradient(102deg,
     #ff2d6f 0%, #ff7a18 1.786%, #ffc400 3.571%, #35d07f 5.357%,
     #06b6d4 7.143%, #3b5bff 8.929%, #a855f7 10.714%, #ff2d6f 12.5%);
  animation:flow 6s linear infinite;}
#bz .sheen{position:absolute; inset:0; width:200%;
  background:linear-gradient(100deg,
     transparent 0 42%, rgba(255,255,255,.85) 50%, transparent 58% 100%);
  mix-blend-mode:screen;
  opacity:.9;
  pointer-events:none;}
#bz .shadow{filter:drop-shadow(calc(var(--w)*.0042) calc(var(--w)*.005) 0 rgba(61,0,64,.22))}
#bz .title-box{width:100%; margin:0; z-index:1;
  filter: drop-shadow(calc(var(--w)*.0058) calc(var(--w)*.0076) 0 rgba(43,0,60,.50));}
#bz .badge-box{width:32.00%;
  z-index:2;
  transform:rotate(-2.2deg);}
#bz .badge-wipe{position:relative; aspect-ratio:480 / 133}
#bz .badge-shape{position:absolute; inset:0}
#bz .badge-shape .ink{animation-delay:-2.2s}
#bz .title-wipe{position:relative; aspect-ratio:1500 / 335}
#bz .title-shape{position:absolute; inset:0}
#bz .title-shape .sheen{animation:sheenPass 7s cubic-bezier(.45,.1,.35,1) 2.35s infinite}
@keyframes sheenPass{
  0%   {transform:translateX(-60%)}
  22%  {transform:translateX(30%)}
  30%,100%{transform:translateX(30%)}
}
#bz .sub{position:relative;
  margin:calc(var(--w) * .012) 0 0;
  display:flex; align-items:center; justify-content:center;
  gap:.18em;
  opacity:0;
  transform:rotate(-2.6deg);}
#bz .sub .spark{position:static; font-size:calc(var(--w) * .030); text-shadow:0 0 3px #fff, 0 0 10px #fff}
#bz .sub .spark.pink{color:var(--hot-pink)}
#bz .sub .spark.cyan{color:var(--hot-cyan); animation-delay:.9s}
#bz .sub-txt{position:relative;
  display:inline-block;
  font-family:"STHupo","华文琥珀","STYuanti","Yuanti SC","PingFang SC","Noto Sans SC","Microsoft YaHei",sans-serif;
  font-weight:400;
  font-size:calc(var(--w) * .045);
  line-height:1.3;
  letter-spacing:.042em;
  white-space:nowrap;
  background-image:var(--ramp);
  background-size:200% 100%;
  background-position:0% 50%;
  animation:subFlow 6s linear infinite;
  will-change:background-position;
  -webkit-background-clip:text; background-clip:text;
  -webkit-text-fill-color:transparent; color:transparent;
  text-shadow:calc(var(--w)*.0014) calc(var(--w)*.0038) 0 rgba(120,70,140,.16);}
@keyframes subFlow{to{background-position:200% 50%}}
#bz .sub-txt::before{content:attr(data-txt);
  position:absolute; left:0; top:0;
  z-index:-1;
  background:none;
  text-shadow:none;
  -webkit-text-stroke:calc(var(--w) * .0028) #4a2d63;
  -webkit-text-fill-color:transparent;
  color:transparent;}
#bz.play .badge-box{animation:badgePop .85s cubic-bezier(.18,.9,.24,1) var(--t-badge) both;}
@keyframes badgePop{
  0%  {opacity:0; transform:rotate(-7deg) scale(.7)}
  55% {opacity:1}
  100%{opacity:1; transform:rotate(-2.2deg) scale(1)}
}
#bz.play .title-wipe{-webkit-mask-image:linear-gradient(90deg,#000 0 52%,transparent 100%);
  mask-image:linear-gradient(90deg,#000 0 52%,transparent 100%);
  -webkit-mask-repeat:no-repeat; mask-repeat:no-repeat;
  -webkit-mask-position:left center; mask-position:left center;
  animation:wipe 1.7s cubic-bezier(.24,.62,.22,1) var(--t-title) both;}
@keyframes wipe{
  from{-webkit-mask-size:0% 100%; mask-size:0% 100%}
  to  {-webkit-mask-size:200% 100%; mask-size:200% 100%}
}
#bz.play .title-box{animation:emerge 1.35s cubic-bezier(.2,.7,.2,1) var(--t-title) both;}
@keyframes emerge{
  0%  {opacity:0; transform:translateY(1.6%)}
  100%{opacity:1; transform:none}
}
#bz.play .sub{animation:subPop .7s cubic-bezier(.2,1.6,.35,1) var(--t-sub) both;}
@keyframes subPop{
  0%  {opacity:0; transform:rotate(-11deg) scale(.5)}
  55% {opacity:1}
  100%{opacity:1; transform:rotate(-2.6deg) scale(1)}
}
@media (max-aspect-ratio: 3/4){#bz{--w: 96vw}
#bz .badge-box{width:42%}
#bz .sub{margin-top:calc(var(--w) * .028)}
#bz .sub-txt{font-size:calc(var(--w) * .076)}
#bz .sub-txt::before{-webkit-text-stroke:calc(var(--w) * .0028) #4a2d63}
#bz .sub .spark{font-size:calc(var(--w) * .042)}}
@media (max-width: 620px){#bz .checker{height:16px; background-size:16px 16px}}
@media (prefers-reduced-motion: reduce){#bz *,#bz *::before,#bz *::after{animation:none !important;
    transition:none !important;}
#bz .rays{opacity:1}
#bz .glare,#bz canvas.dust,#bz .sheen{display:none}
#bz .badge-box{opacity:1; transform:rotate(-2.2deg)}
#bz .title-box{opacity:1}
#bz.play .title-wipe{-webkit-mask-image:none; mask-image:none}
#bz .sub{opacity:1; transform:rotate(-2.6deg)}}
#bz canvas.dust{position:absolute; inset:0; width:100%; height:100%;
  z-index:4; pointer-events:none;
  animation:dustOut .95s ease-out .52s both;}
@keyframes dustOut{from{opacity:1} to{opacity:.28}}
/* ===== 开屏翻新（bz2）：挂载到图录 ===== */
#bz{position:fixed;inset:0;z-index:99999;display:none;align-items:center;justify-content:center;overflow:hidden;
  background:linear-gradient(150deg,#fff1f7 0%,#fffdf0 44%,#e9fbff 100%);cursor:pointer;
  -webkit-tap-highlight-color:transparent;overscroll-behavior:contain;user-select:none;
  font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;
  transition:opacity .32s ease,visibility .32s ease}
#bz:not(.on){display:none!important}
#bz.on{display:flex!important}
#bz.out{opacity:0;visibility:hidden}
#bz *{box-sizing:border-box}
#bz .bzhint{position:absolute;left:0;right:0;bottom:max(14px,env(safe-area-inset-bottom));text-align:center;
  font:600 12.5px/1.4 "Microsoft YaHei","PingFang SC",sans-serif;color:#6b4a3a;opacity:.72;z-index:12;letter-spacing:.02em}
@media (prefers-reduced-motion:reduce){#bz *{animation:none!important;transition:none!important}}
/* BZ_ANIM_END */
</style>
</head>
<body>
<!-- BZ_HTML_START -->
<div id="bz" role="dialog" aria-label="RIDI 强宠大促 开屏">
  <div class="rays" aria-hidden="true"></div>
  <div class="glare" aria-hidden="true"><i class="flash"></i><i class="bokeh b1"></i><i class="bokeh b2"></i><i class="bokeh b3"></i></div>
  <div class="vignette" aria-hidden="true"></div>
  <div class="dots" aria-hidden="true"></div>
  <div class="checker top" aria-hidden="true"></div>
  <div class="checker bottom" aria-hidden="true"></div>
  <i class="spark" style="position:absolute;left:13%;top:32%;font-size:28px;color:#ffffff" aria-hidden="true">✦</i>
  <i class="spark" style="position:absolute;right:11%;top:26%;font-size:21px;color:#ffffff;animation-delay:.7s" aria-hidden="true">✦</i>
  <i class="spark" style="position:absolute;left:21%;bottom:21%;font-size:16px;color:#ffffff;animation-delay:1.3s" aria-hidden="true">✦</i>
  <i class="spark" style="position:absolute;right:19%;bottom:17%;font-size:23px;color:#ffffff;animation-delay:.4s" aria-hidden="true">✦</i>
  <canvas class="dust" id="bzDust" aria-hidden="true"></canvas>

  <div class="lockup">
    <div class="shadow badge-box">
      <div class="badge-wipe">
        <div class="badge-shape mask-badge"><i class="ink"></i></div>
      </div>
    </div>

    <h1 class="shadow title-box" aria-label="亿万折扣只为你">
      <div class="title-wipe">
        <div class="title-shape mask-title"><i class="ink"></i><i class="sheen"></i></div>
      </div>
    </h1>

    <p class="sub" aria-label="第三批书目已上线">
      <i class="spark pink" aria-hidden="true">✦</i>
      <span class="sub-txt" data-txt="第三批书目已上线">第三批书目已上线</span>
      <i class="spark cyan" aria-hidden="true">✦</i>
    </p>
  </div>

  <div class="bzhint">点一下任意处关闭</div>
</div>
<!-- BZ_HTML_END -->
<div id="boot"><div class="bt">RIDI 2026 年度大降价 · 全分类作品图录</div><div class="bs">载入中…</div></div>
<header>
  <div class="hbar">
    <button class="icobtn" id="tocToggle" title="展开/收起目录">☰ 目录</button>
    <div class="brand">
      <b><span id="sitetitle">RIDI 2026 年度大降价 · 全分类作品图录</span></b>
      <span class="sub1">메가 마크다운 · <b id="hdrMeta">—</b> · <em>中文译名仅供参考</em></span>
      <span class="sub2" id="upd">数据更新 __BUILD_STAMP__ · <b class="warn">非实时更新，价格与折扣可能有误，请以官方售价为准</b></span>
    </div>
    <input id="q" type="search" placeholder="搜韩语原名 / 中文译名 / 作者" autocomplete="off">
  </div>
</header>
<div class="wrap">
  <aside id="side">
    <details class="howto" id="howto">
      <summary>使用说明 <span class="hi">点开看 8 条</span></summary>
      <ol>
        <li><b>找书</b>：页头搜索框输入韩语原名、中文译名或作者。</li>
        <li><b>按分类看</b>：目录里点分类名跳到该区块；点分类左边的小箭头能整段收起。</li>
        <li><b>筛选</b>：顶部「范围」三档——全部、打折中、史低。史低指历史活动档案里的最低价。</li>
        <li><b>排序</b>：默认为官网顺序；评分、人数、综合（评分与人数加权计算）、折扣高低，可以自行切换。</li>
        <li><b>看大图</b>：点封面开大图，里面有分卷价格、「打开官网」「复制书名」「收藏」。</li>
        <li><b>复制书名</b>：点书名文字即复制，方便去官网粘贴搜索。</li>
        <li><b>收藏</b>：封面右上 ♡，数据仅保存在本设备，不上传云端。收藏页能自建书单，同时可自选收藏书目导出为长图片（单图上限 60 本）。</li>
        <li><b>调外观</b>：「显示设置」里可更改封面大小、是否显示中文译名、史低价及官网跳转按钮；左上「☰ 目录」收起整栏。</li>
      </ol>
    </details>
    <div class="toc-h"><b>目录</b><button id="all">全选</button><button id="none">清空</button></div>
    <div class="favrow" id="favrow"><span>★ 我的收藏</span><i id="favcnt">0</i></div>
    <div id="toc"></div>
    <div class="upd" id="updline">数据抓取：<b>__BUILD_STAMP__</b>　折扣与价格以官网实时为准。</div>
    <div class="note"><b>关于本站</b><br>
      非官方粉丝整理，只为方便检索活动书目与跳转购买，不涉及任何盈利行为，与 리디주식회사（RIDI Corp.）无隶属关系。书名、封面、评分等权利归原作者与权利方，点击「官网」即回到官方页面。
      <div class="bk"><button id="bkexp">导出我的数据</button><button id="bkimp">导入数据</button></div></div>
  </aside>
  <div class="maincol">
    <div class="toolbar" id="scalebar"></div>
    <main id="main"></main>
    <div id="favview" hidden></div>
  </div>
</div>
<div class="overlay" id="ov"></div>
<div id="jump"><button id="top" title="回到顶部">↑</button><button id="bot" title="到底部">↓</button></div>

<div id="lb"><button class="lbclose" id="lbClose" aria-label="关闭">×</button>
  <div class="lbcard">
    <img id="lbimg" alt="">
    <div class="lbinfo">
      <h3 id="lbt"></h3>
      <div class="zh" id="lbz"></div>
      <div class="au" id="lba"></div>
      <div class="meta" id="lbm"></div>
      <div class="lbprice" id="lbp"></div>
      <div class="lbbtns">
        <a class="act primary" id="lbgo" target="_blank" rel="noopener">打开官网 ↗</a>
        <button class="act" id="lbcopy">复制书名</button>
        <button class="act" id="lbsave">保存本页</button>
        <button class="act" id="lbfav">收藏</button>
      </div>
    </div>
  </div>
</div>
<div id="toast"></div>

<script>
window.addEventListener("load", function () {
  function fillHdr() {
    var e = document.getElementById("hdrMeta");
    if (!e || typeof SECTIONS === "undefined") return;
    var t = SECTIONS.reduce(function (a, x) { return a + x.items.length; }, 0);
    e.textContent = t.toLocaleString() + " 册 · " + SECTIONS.length + " 个分类";
  }
  fillHdr();
  setTimeout(fillHdr, 50);
});

/* BZ_JS_START */

/* ============================================================
   开屏动效脚本
   - 光点（canvas）：飘浮、闪烁、开场加速
   - 自动结束 / 点击跳过 / 重播
   ============================================================ */
(function () {
  "use strict";
  var BZ_VER = "__BZ_VER__";

  var CFG = {
    duration: 5150,       // 自动结束（毫秒）
    dust: 320,             // 光点数量上限
    colors: ["#ffffff"]   // 文字浮现前只用白色星光；想回到彩色把色值加回数组即可
  };

  var splash = document.getElementById("bz");
  var canvas = document.getElementById("bzDust");
  if (!splash || !canvas) return;

  var reduce = window.matchMedia &&
               window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- canvas 基础 ---------- */
  var ctx = canvas.getContext("2d");
  var W = 0, H = 0, dpr = 1;
  var sprites = [], halos = [], parts = [], stars = [];
  var raf = 0, t0 = 0, running = false, scale = 1;

  function hex2rgb(h) {
    return [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];
  }
  function rgba(c, a) { return "rgba(" + c[0] + "," + c[1] + "," + c[2] + "," + a + ")"; }

  /* 每种颜色预渲染一张光点贴图，比每帧画渐变快得多 */
  function buildSprites() {
    halos = ["#dcc2ff", "#ffc6e6"].map(function (hex) {
      var c = hex2rgb(hex), sz = 96, cv = document.createElement("canvas");
      cv.width = cv.height = sz;
      var g = cv.getContext("2d");
      var grd = g.createRadialGradient(sz / 2, sz / 2, 0, sz / 2, sz / 2, sz / 2);
      grd.addColorStop(0, rgba(c, .95));
      grd.addColorStop(.42, rgba(c, .55));
      grd.addColorStop(1, rgba(c, 0));
      g.fillStyle = grd;
      g.fillRect(0, 0, sz, sz);
      return cv;
    });
    sprites = CFG.colors.map(function (hex) {
      var c = hex2rgb(hex);
      var soft = [Math.round(c[0] + (255 - c[0]) * .55),
                  Math.round(c[1] + (255 - c[1]) * .55),
                  Math.round(c[2] + (255 - c[2]) * .55)];
      var s = 96, cv = document.createElement("canvas");
      cv.width = cv.height = s;
      var g = cv.getContext("2d");
      var grd = g.createRadialGradient(s / 2, s / 2, 0, s / 2, s / 2, s / 2);
      grd.addColorStop(0,   rgba(c, 1));
      grd.addColorStop(.2,  rgba(soft, .8));
      grd.addColorStop(.55, rgba(c, .22));
      grd.addColorStop(1,   rgba(c, 0));
      g.fillStyle = grd;
      g.fillRect(0, 0, s, s);
      return cv;
    });
  }

  function rnd(a, b) { return a + Math.random() * (b - a); }

  function makePart(spawnBottom) {
    return {
      x: rnd(0, W),
      y: spawnBottom ? H + rnd(20, 160) : rnd(H * .05, H * 1.02),
      r: rnd(1.5, 2.8) * (Math.random() < .1 ? rnd(1.6, 2.4) : 1),
      vy: -rnd(9, 26),
      vx: rnd(-4, 4),
      ci: (Math.random() * CFG.colors.length) | 0,
      a: rnd(.5, .95),
      ph: rnd(0, 6.283),
      tw: rnd(.5, 1.7),
      delay: rnd(0, 900),
      age: 0
    };
  }

  function makeStar() {
    return {
      x: rnd(0, W), y: rnd(H * .05, H * .95),
      s: rnd(7, 16),
      ci: (Math.random() * CFG.colors.length) | 0,
      a: rnd(.55, .95),
      ph: rnd(0, 6.283),
      tw: rnd(.35, .9),
      delay: rnd(120, 1100),
      vy: -rnd(2, 7)
    };
  }

  function resize() {
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    W = canvas.clientWidth || window.innerWidth;
    H = canvas.clientHeight || window.innerHeight;
    canvas.width = Math.round(W * dpr);
    canvas.height = Math.round(H * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    // 小屏按比例缩小光点，免得喧宾夺主
    scale = Math.max(.55, Math.min(1, W / 900));

    var n = Math.max(60, Math.min(CFG.dust, Math.round(W / 6)));
    parts = [];
    for (var i = 0; i < n; i++) parts.push(makePart(false));
    stars = [];
    if (!reduce) for (var j = 0; j < 24; j++) stars.push(makeStar());
  }

  function drawStar(x, y, s, a, c) {
    ctx.save();
    ctx.translate(x, y);
    ctx.globalAlpha = a;
    ctx.fillStyle = c;
    ctx.beginPath();
    ctx.moveTo(0, -s);
    ctx.quadraticCurveTo(s * .12, -s * .12, s, 0);
    ctx.quadraticCurveTo(s * .12, s * .12, 0, s);
    ctx.quadraticCurveTo(-s * .12, s * .12, -s, 0);
    ctx.quadraticCurveTo(-s * .12, -s * .12, 0, -s);
    ctx.fill();
    ctx.restore();
  }

  var last = 0;
  function tick(now) {
    if (!running) return;
    var t = now - t0;
    var dt = Math.min((now - last) / 1000, .05);
    last = now;

    ctx.clearRect(0, 0, W, H);

    // 开场 0–1.6s 速度更快，之后转安静
    var boost = t < 1600 ? 1 + (1 - t / 1600) * 1.5 : 1;

    for (var i = 0; i < parts.length; i++) {
      var p = parts[i];
      p.age += dt * 1000;
      p.y += p.vy * dt * boost;
      p.x += (Math.sin(p.ph + t * .0007) * 7 + p.vx) * dt;

      if (p.y < -40) { parts[i] = makePart(true); continue; }
      if (p.x < -40) p.x = W + 40;
      if (p.x > W + 40) p.x = -40;

      var fade = Math.min(1, Math.max(0, (p.age - p.delay) / 800));
      if (fade <= 0) continue;
      var sp = sprites[p.ci];
      if (!sp) continue;
      var tw = .62 + .38 * Math.sin(p.ph + t * p.tw * .0016);
      var r = p.r * 1.55 * scale;             // 贴图含光晕，绘制尺寸放大
      var hl = halos[p.ci % halos.length];
      if (hl) {
        ctx.globalAlpha = p.a * fade * tw * .46;
        ctx.drawImage(hl, p.x - r * 2.4, p.y - r * 2.4, r * 4.8, r * 4.8);
      }
      ctx.globalAlpha = p.a * fade * tw;
      ctx.drawImage(sp, p.x - r, p.y - r, r * 2, r * 2);
    }

    for (var k = 0; k < stars.length; k++) {
      var s = stars[k];
      s.y += s.vy * dt;
      if (s.y < -30) { stars[k] = makeStar(); stars[k].y = H + 30; continue; }
      var f2 = Math.min(1, Math.max(0, (t - s.delay) / 900));
      if (f2 <= 0) continue;
      var tw2 = .35 + .65 * Math.abs(Math.sin(s.ph + t * s.tw * .0012));
      var gr = s.s * 3.4 * scale;
      var gh = halos[s.ci % halos.length];
      ctx.globalAlpha = s.a * f2 * tw2 * .42;
      ctx.drawImage(gh, s.x - gr, s.y - gr, gr * 2, gr * 2);
      ctx.globalAlpha = 1;
      drawStar(s.x, s.y, s.s * scale, s.a * f2 * tw2, CFG.colors[s.ci]);
    }

    ctx.globalAlpha = 1;
    raf = requestAnimationFrame(tick);
  }

  /* ---------- 生命周期（挂载版：入场结束后保持动态，等待点击） ---------- */
  var KEY = 'rd_bz_seen_v4';
  var timer = 0, hideTimer = 0, finished = false;

  function start() {
    buildSprites();
    resize();
    if (reduce) return;
    t0 = performance.now();
    last = t0;
    running = true;
    raf = requestAnimationFrame(tick);
  }

  function stop() {
    running = false;
    if (raf) cancelAnimationFrame(raf);
    raf = 0;
    try { ctx.clearRect(0, 0, W, H); } catch (e) {}
  }

  function endAnim() {
    if (finished) return;
    finished = true;
    clearTimeout(timer);
    /* 入场结束只收尾计时器；字色、放射光晕、星光继续运行，直到玩家点击关闭 */
  }

  function show() {
    finished = false;
    clearTimeout(timer);
    clearTimeout(hideTimer);
    stop();
    bz.classList.remove('out', 'done', 'play');
    bz.classList.add('on');
    document.body.style.overflow = 'hidden';
    void bz.offsetWidth;
    bz.classList.add('play');
    start();
    timer = setTimeout(endAnim, CFG.duration);
  }

  function hide() {
    if (!bz.classList.contains('on')) return;
    bz.classList.add('out');
    bz.classList.remove('play');
    stop();
    clearTimeout(timer);
    try { localStorage.setItem(KEY, BZ_VER); } catch (e) {}
    hideTimer = setTimeout(function () {
      bz.classList.remove('on', 'out', 'done');
      document.body.style.overflow = '';
    }, 320);
  }

  bz.addEventListener('click', hide);
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && bz.classList.contains('on')) hide();
  });
  document.addEventListener('click', function (e) {
    var t = e.target && e.target.closest ? e.target.closest('#bzb') : null;
    if (t) { e.preventDefault(); e.stopPropagation(); show(); }
  }, true);
  window.addEventListener('resize', function () {
    if (running) resize();
  });

  var first = false;
  try { first = localStorage.getItem(KEY) !== BZ_VER; } catch (e) { first = true; }
  if (first) show();
  window.RidiSplash = { finish: hide, play: show };
})();
/* BZ_JS_END */

</script>
<footer>
  数据抓取于 __BUILD_STAMP__ · 共 <b id="totalvis">—</b> 册 · 当前视图 <b id="viewname">全部</b><br>
  封面与作品页链接均指向 Ridibooks 官方 CDN · 中文译名仅供参考 · 收藏与阅读位置只保存在本机浏览器
  <div class="disc">声明：本页为非官方的书目检索辅助页面，仅为提供活动购买检索便利，不提供任何内容下载、不涉及任何盈利行为，与 리디주식회사（RIDI Corp.）及其关联方无隶属或合作关系。页面所展示的作品名称、作者、封面、评分等著作权与商标权归原权利人所有；如有权利人提出下架要求，将立即移除相关内容。</div>
  <div class="disc"><b>时效性说明：</b>本页面为静态快照，<b>并非实时更新</b>；价格、折扣、活动资格都可能在打开页面的这一刻已经变化，页面内容仅供参考，<b>下单前请以 Ridibooks 官网显示的售价与条款为准</b>。若发现价格与官网不一致，以官网为准。</div>
  <div class="disc"><b>价格与折扣说明：</b>页面中的现价、折扣率与「档案最低价」均为抓取时刻的官方页面快照，活动期间可能随时变动，<b>下单前请以官网页面显示为准</b>。「档案最低价」= 本站历次抓取与公开活动档案中见过的最低价，不等于官方全量历史最低价。</div>
  <div class="contact">联系方式 · 邮箱 <a class="mail" href="mailto:1462688766@qq.com">1462688766@qq.com</a></div>
</footer>
<script>
const SECTIONS = __DATA__;
const META = __META__;
const RENTF = __RENTF__;
const PAGE = innerWidth <= 700 ? 12 : (innerWidth <= 1100 ? 20 : 24), STEP = 144;
const SCALES = [[96, "紧凑", 10.8], [124, "标准", 12.4], [156, "大", 13.8], [196, "特大", 15.4]];

const LS = "ridi.v3";
const OLD_FAV = "ridi_fav_v2", OLD_POS = "ridi_pos_v2";

const state = {
  sel: new Set(SECTIONS.map(s => s.key)), q: "", cap: {}, fav: {}, favOnly: false, hideGo: false, expName: "",
  scale: 1, tocClosed: false, pick: new Set(), hideZh: false, fg: "", ft: "", shownMain: 0, sort: "def", scope: "all", showLow: true
};
SECTIONS.forEach(s => state.cap[s.key] = PAGE);

const byKey = {};
SECTIONS.forEach(s => s.items.forEach(it => { const _k = keyOf(it, s); byKey[_k] = { it: it, sec: s }; if (!byKey[keyOf(it)]) byKey[keyOf(it)] = { it: it, sec: s }; }));

function favKeyOf(k) {
  const s = String(k || "");
  const i = s.lastIndexOf("|");
  return i >= 0 ? s.slice(i + 1) : s;
}
function readStore() {
  let d = null;
  try { d = JSON.parse(localStorage.getItem(LS) || "null"); } catch (e) {}
  const hadFav = !!(d && typeof d === "object" && d.fav && typeof d.fav === "object");
  if (!d || typeof d !== "object") d = {};
  if (!d.fav || typeof d.fav !== "object") d.fav = {};
  if (!hadFav && !Object.keys(d.fav).length) {
    try {
      const old = JSON.parse(localStorage.getItem(OLD_FAV) || "[]");
      if (Array.isArray(old)) old.forEach(k => { if (typeof k === "string") d.fav[k] = { k: k }; });
    } catch (e) {}
  }
  const favNorm = {};
  Object.keys(d.fav).forEach(_fk => {
    const _v = d.fav[_fk];
    if (!_v) return;
    const _k = favKeyOf(_fk);
    if (!_k) return;
    if (!favNorm[_k]) {
      favNorm[_k] = (_v && typeof _v === "object") ? Object.assign({}, _v, { k: _k }) : { k: _k };
    } else if (_v && typeof _v === "object") {
      const cur = favNorm[_k];
      if (!cur.g && _v.g) cur.g = _v.g;
      if (!cur.t && _v.t) cur.t = _v.t;
      if (!cur.z && _v.z) cur.z = _v.z;
      if (!cur.a && _v.a) cur.a = _v.a;
    }
  });
  d.fav = favNorm;
  if (!d.pos) {
    try {
      const p = JSON.parse(localStorage.getItem(OLD_POS) || "null");
      if (p && typeof p === "object") d.pos = p;
    } catch (e) {}
  }
  if (!d.ui || typeof d.ui !== "object") d.ui = {};
  if (!Array.isArray(d.groups)) d.groups = [];
  return d;
}
const store = readStore();
state.fav = store.fav;
if (store.pos) {
  if (Array.isArray(store.pos.sel) && store.pos.sel.length) {
    const set = new Set(store.pos.sel.filter(k => SECTIONS.some(s => s.key === k)));
    if (set.size) state.sel = set;
  }
  if (store.pos.q) state.q = store.pos.q;
  if (store.pos.cap) for (const k in store.pos.cap) if (state.cap[k] != null) state.cap[k] = Math.max(PAGE, store.pos.cap[k] | 0);
  if (typeof store.pos.scale === "number") state.scale = Math.max(0, Math.min(3, store.pos.scale));
  if (store.pos.tocClosed) state.tocClosed = true;
  if (store.pos.hideZh) state.hideZh = true;
  if (store.ui && store.ui.hideGo) state.hideGo = true;
  if (store.ui && store.ui.expName) state.expName = store.ui.expName;
  if (store.ui && store.ui.sort) state.sort = store.ui.sort;
  if (store.ui && typeof store.ui.scope === "string") state.scope = store.ui.scope;
  else if (store.ui && store.ui.dl === true) state.scope = "dl";
  if (store.ui && store.ui.sv === 2 && typeof store.ui.showLow === "boolean") state.showLow = store.ui.showLow;
}

let saveT = 0;
function favSignature(f) {
  try { return JSON.stringify(f || {}); } catch (e) { return ""; }
}
function refreshFavUI() {
  const count = Object.keys(state.fav).length;
  const cnt = document.getElementById("favcnt");
  if (cnt) cnt.textContent = count;
  document.querySelectorAll(".fav[data-fk]").forEach(x => {
    const k = favKeyOf(x.dataset.fk || x.dataset.k);
    const on = !!state.fav[k];
    x.classList.toggle("on", on);
    x.textContent = on ? "♥" : "♡";
  });
  const lbf = document.getElementById("lbfav");
  if (lbf && lbf.dataset.fk) lbf.textContent = state.fav[favKeyOf(lbf.dataset.fk)] ? "取消收藏" : "收藏";
  if (state.fg && state.fg !== "__none" && !store.groups.some(g => g.id === state.fg)) state.fg = "";
  if (state.favOnly) apply();
}
function syncSharedFromStorage(render) {
  let fresh;
  try { fresh = readStore(); } catch (e) { return false; }
  const oldFav = favSignature(store.fav), oldGroups = favSignature(store.groups);
  store.fav = fresh.fav;
  store.groups = fresh.groups;
  state.fav = store.fav;
  store.v = fresh.v || store.v;
  if (state.fg && state.fg !== "__none" && !store.groups.some(g => g.id === state.fg)) state.fg = "";
  const changed = oldFav !== favSignature(store.fav) || oldGroups !== favSignature(store.groups);
  if (changed && render !== false) refreshFavUI();
  return changed;
}
function commitShared(mutator) {
  const fresh = readStore();
  fresh.fav = fresh.fav || {};
  fresh.groups = Array.isArray(fresh.groups) ? fresh.groups : [];
  mutator(fresh);
  fresh.fav = fresh.fav || {};
  fresh.groups = Array.isArray(fresh.groups) ? fresh.groups : [];
  fresh.v = 5;
  localStorage.setItem(LS, JSON.stringify(fresh));
  const oldFav = favSignature(store.fav), oldGroups = favSignature(store.groups);
  store.fav = fresh.fav;
  store.groups = fresh.groups;
  state.fav = store.fav;
  store.ui = fresh.ui || store.ui;
  store.pos = fresh.pos || store.pos;
  store.v = fresh.v;
  if (state.fg && state.fg !== "__none" && !store.groups.some(g => g.id === state.fg)) state.fg = "";
  const changed = oldFav !== favSignature(store.fav) || oldGroups !== favSignature(store.groups);
  if (changed) refreshFavUI();
  return fresh;
}
function firstVisibleKey() {
  const hh = (document.querySelector("header") || { offsetHeight: 60 }).offsetHeight + 10;
  const nodes = document.querySelectorAll("#main .card");
  for (let i = 0; i < nodes.length; i++) {
    const r = nodes[i].getBoundingClientRect();
    if (r.bottom > hh + 4) return nodes[i].dataset.k || "";
  }
  return "";
}
function saveNow() {
  try {
    const fresh = readStore();
    fresh.fav = fresh.fav || {};
    fresh.groups = Array.isArray(fresh.groups) ? fresh.groups : [];
    fresh.ui = fresh.ui || {};
    fresh.ui.hideZh = state.hideZh;
    fresh.ui.hideGo = state.hideGo;
    fresh.ui.expName = state.expName || "";
    fresh.ui.sort = state.sort;
    fresh.ui.scope = state.scope;
    fresh.ui.showLow = state.showLow; fresh.ui.sv = 2;
    fresh.pos = { y: Math.round(window.scrollY), k: state.favOnly ? "" : firstVisibleKey(),
                  q: state.q, sel: [...state.sel], cap: state.cap,
                  scale: state.scale, tocClosed: state.tocClosed, hideZh: state.hideZh, v: 5 };
    fresh.v = 5;
    localStorage.setItem(LS, JSON.stringify(fresh));
    store.fav = fresh.fav;
    store.groups = fresh.groups;
    state.fav = store.fav;
    store.ui = fresh.ui;
    store.pos = fresh.pos;
    store.v = fresh.v;
    if (state.fg && state.fg !== "__none" && !store.groups.some(g => g.id === state.fg)) state.fg = "";
  } catch (e) {}
}
function saveLater() { clearTimeout(saveT); saveT = setTimeout(saveNow, 350); }
addEventListener("scroll", saveLater, { passive: true });
addEventListener("beforeunload", saveNow);
addEventListener("pagehide", saveNow);
addEventListener("storage", e => { if (e.key === LS || e.key === null) syncSharedFromStorage(true); });
addEventListener("focus", () => syncSharedFromStorage(true));
document.addEventListener("visibilitychange", () => {
  if (document.hidden) saveNow(); else syncSharedFromStorage(true);
});

const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
function keyOf(it, sec) { if (!it._k) it._k = it.b || ("x" + (it.t + it.a).split("").reduce((a, c) => (a * 31 + c.charCodeAt(0)) >>> 0, 7)); return sec ? (sec.key + "|" + it._k) : it._k; }
const urlOf = it => it.b ? ("https://ridibooks.com/books/" + it.b)
  : it.lnk ? it.lnk
  : (it.set || it.q)
    ? "https://ridibooks.com/search?q=" + encodeURIComponent(it.q || it.t)
    : "https://ridibooks.com/search?q=" + encodeURIComponent(it.t);
const COVER_SZ = ["medium", "large", "xlarge", "xxlarge"];
const szIdx = () => Math.min(3, (state.scale || 0) + (devicePixelRatio >= 2 ? 1 : 0));
const imgOf = it => { const b = it.cov || it.cb || it.b; return b ? "https://img.ridicdn.net/cover/" + b + "/" + COVER_SZ[szIdx()] : ""; };
function match(it, q) {
  if (!it._s) it._s = (it.t + "\u0001" + it.z + "\u0001" + it.a).toLowerCase();
  return it._s.indexOf(q) >= 0;
}

function chips(it, sec) {
  const out = [];
  if (it.nb) out.push(["书号不明", "unk",
    "该书籍无法直接通过活动链接或搜索书名得到对应书号，于是仅提供作者主页链接/对应活动分区链接/活动跳转链接自行搜索。"]);
  else if (!it.b && !it.set) out.push(["新书", "new",
    "新书无链接，作者如有旧作官网链接指向作者主页。无主页指向对应活动分区搜索页。"]);
  const isWeb = sec.key === "webtoon" || sec.key === "blwebtoon";
  const partFree = (it.rt === 0 && (it.n || 0) > 1);
  const lineTxt = partFree ? "部分0元租赁" : "0元租赁";
  const lineTip = partFree ? "官网免费租赁只覆盖部分卷（如第 1、2 卷），并非全部"
    : "整本可 0 元租赁";
  if (!isWeb) {
    if (sec.gk === "line" || sec.gk === "line2" || sec.gk === "line3") {
      const _l2 = sec.gk === "line2" ? "（第二批）" : (sec.gk === "line3" ? "（第三批）" : "");
      out.push([lineTxt, "line", lineTip + _l2 + (it.big ? "；本书也收录于主线活动" : "")]);
    }
    else if (sec.gk === "ev") out.push(["活动书", "ev", "来自限时折扣活动" + (it.ln ? "；本书也在限时 0 元租赁里" : "")]);
    else if (it.ln || it.rt === 0) out.push([lineTxt, "line", lineTip + "；本书也出现在限时 0 元租赁活动页"]);
  }
  if (it.set === "系列丛书") out.push(["系列丛书", "set", "官网按系列/合集整包上架，没有单品页，点官网按钮跳该系列页"]);
  else if (it.set) out.push([it.set === "系列" ? "系列" : (it.set === "合本" ? "合本" : "套装"), "set",
    it.set === "系列" ? "官网按单卷上架，点官网按钮打开该卷页面"
      : (it.set === "合本" ? "活动页把多部作品合成一条，官网没有单独定价，点官网按钮搜索该合本"
        : "官网以套装形式出售，价格是整套价")]);
  if (it.dp > 0) out.push(["-" + (Math.round(it.dp * 10) / 10) + "%", "off",
    "官网现价 " + won(it.p) + (it.rp ? "（原价 " + won(it.rp) + "）" : "") + " · 抓取时折扣，以官网为准"]);
  if (state.showLow) {
    const lows = [];
    if (it.pl) lows.push([it.plk === "대여" ? "租赁" : "收藏", it.pl, it.pld || it.plp || 0,
      (it.ple || "") + " 活动档案" + (it.plu ? " · " + it.plu : ""), "pl", it.plu || ""]);
    if (it.hp) lows.push([it.hk === "대여" ? "租赁" : "收藏", it.hp, it.hd || it.hdp || 0,
      "历届活动" + (it.hc ? " " + it.hc + " 次" : "") + (it.hu ? " · " + it.hu : ""), "hp", it.hu || ""]);
    const lbest = {};
    lows.forEach(x => { if (!lbest[x[0]] || x[1] < lbest[x[0]][1]) lbest[x[0]] = x; });
    const curRate = { "租赁": Math.max(_rtdOk(it) || 0, it.xrd || 0), "收藏": it.dp || 0 };
    ["租赁", "收藏"].forEach(kd => {
      const b = lbest[kd];
      const cr = curRate[kd] || 0;
      if (!b) return;
      const ar = b ? (b[2] || 0) : 0;
      const useCur = ar > 0 && cr >= 10 && cr >= ar;
      const rate = useCur ? cr : ar;
      const usuf = { "整套": "/套", "每卷": "/卷", "每话": "/话" }[b && b[5] || ""] || "";
      if (isWeb && kd === "租赁") return;
      const label = rate > 0 ? rate + "%" : won(b[1]) + usuf;
      out.push([kd + "史低 " + label, useCur ? "lowd hit" : "lowd",
        (useCur ? "当前" + kd + "折扣 " + cr + "%" : "已知历史最低" + kd + "折扣 " + ar + "%") +
        (b ? "；档案记录 " + won(b[1]) + (ar > 0 ? "（" + ar + "%）" : "") + " · " + b[3] : "") +
        (useCur ? "。当前折扣已达到或超过历史最低折扣" : "。当前折扣未达到历史最低，仅供参考")]);
    });
  }
  if (it.cd || sec.code) {
    const _c2 = it.cd || sec.code;
    const _nm = META.cz[_c2] || _c2;
    const _diff = !!(it.cd && META.cz[sec.code] && it.cd !== sec.code);
    out.push([_nm, _diff ? "alt" : "own",
      "该书在对应分区为" + _nm + "（即出售方式）" +
      (_diff ? "；本分区标签为" + META.cz[sec.code] : "")]);
  }
  return out.map(c => '<span class="chip ' + c[1] + '" title="' + esc(c[2]) + '">' + esc(c[0]) + "</span>").join("");
}

function won(v) { return v == null ? "-" : "₩" + Number(v).toLocaleString("en-US"); }
function priceHtml(it) {
  const bits = [];
  const UA = it.cd === "w" ? "全本" : "全卷";
  if (it.p) {
    const d = (it.dp || 0) > 0;
    bits.push('<span class="pb' + (d ? " off" : "") + '">收藏 ' + won(it.p) + (d ? " -" + it.dp + "%" : "") + "</span>");
  }
  if (it.rt != null) {
    const free = it.rt === 0;
    const _rd = _rtdOk(it); const d = (_rd || 0) > 0;
    bits.push('<span class="pb' + (d ? " off" : "") + '">' + (free ? '租赁 <span class="free">免费</span>' : "租赁 " + won(it.rt) + (d ? " -" + _rd + "%" : "")) +
      (it.rd ? " · " + it.rd + "天" : "") + "</span>");
  }
  if (!bits.length && (it.n || 0) > 1 && it.stot != null) {
    bits.push('<span class="pb">' + UA + " " + won(it.stot) + "</span>");
  }
  return bits.length ? '<div class="pr">' + bits.join("") + "</div>" : "";
}

function ratingHtml(it) {
  if (!it.r) return "";
  const n = Number(it.rc);
  const cnt = it.rc && isFinite(n) ? " (" + n.toLocaleString("en-US") + ")" : "";
  return '<div class="rt">★ ' + esc(it.r) + cnt + "</div>";
}

function card(it, sec, opts) {
  const k = keyOf(it, sec), fk = keyOf(it), on = !!state.fav[fk], img = imgOf(it);
  const th = img ? '<img loading="lazy" decoding="async" src="' + img + '" alt="">' : '<div class="ph">无封面</div>';
  const rt = ratingHtml(it, sec);
  const pick = (opts && opts.pick) ? '<span class="selbox' + (state.pick.has(fk) ? " on" : "") + '">' + (state.pick.has(fk) ? "✓" : "") + "</span>" : "";
  return '<article class="card" data-k="' + esc(k) + '" data-fk="' + esc(fk) + '" data-sec="' + esc(sec.key) + '">' +
    '<button class="th" data-k="' + esc(k) + '" title="点击放大封面">' + th +
      pick + "</button>" +
    '<button class="fav' + (on ? " on" : "") + '" data-fk="' + esc(fk) + '" title="收藏 / 取消收藏">' + (on ? "♥" : "♡") + "</button>" +
    (function () { const c = chips(it, sec); return c ? '<div class="ctl">' + c + "</div>" : ""; })() +
    '<button class="tt" data-k="' + esc(k) + '" title="点击复制书名">' + esc(it.t) + "</button>" +
    (it.z ? '<div class="tz">' + esc(it.z) + "</div>" : "") + rt + priceHtml(it) +
    '<div class="au">' + esc(it.a) + "</div>" +
    '<div class="acts"><a class="go" href="' + esc(urlOf(it)) + '" target="_blank" rel="noopener">官网 ↗</a>' +
    ((opts && opts.move) ? '<button class="mv" data-fk="' + esc(fk) + '" title="移动到收藏分类">归类</button>' : "") +
    "</div></article>";
}

const mainEl = document.getElementById("main");
const titleOf = sec => sec.mid ? sec.mid + " · " + sec.name : sec.name;

const LAZY = {}, LAZY_SEC = {};
function gridHtml(sec, list) {
  const cap = state.cap[sec.key] || PAGE, slice = list.slice(0, cap);
  let h = '<div class="grid">' + slice.map(it => card(it, sec)).join("") + "</div>";
  if (list.length > cap) h += '<button class="more" data-k="' + sec.key + '">显示更多（还有 ' + (list.length - cap) + " 册）</button>";
  return h;
}
function sectionHtml(sec, list, lazy) {
  const ev = (sec.eid ? '<span class="ev"><a href="https://ridibooks.com/event/' + sec.eid +
    '" target="_blank" rel="noopener">活动页</a></span>' : "") +
    (sec.end ? '<span class="endtag">活动已结束</span>' : "");
  let h = '<section class="sc" id="sec-' + sec.key + '"' + (lazy ? ' data-lazy="1"' : "") +
    '><div class="sh"><h2>' + esc(titleOf(sec)) +
    '</h2><span class="gr">' + esc(sec.kor) + "</span>" + ev + '<span class="cnt">' + list.length + " 册</span></div>";
  if (lazy) {
    LAZY[sec.key] = list; LAZY_SEC[sec.key] = sec;
    h += '<div class="grid pend"></div>';
  } else {
    h += gridHtml(sec, list);
  }
  if (!list.length) h += '<div class="empty">没有匹配的作品</div>';
  return h + "</section>";
}
let LAZYOBS = null;
function fillLazy(sec) {
  if (!sec) return;
  const el = document.getElementById("sec-" + sec.key);
  if (!el || el.dataset.lazy !== "1") return;
  el.dataset.lazy = "0";
  const pend = el.querySelector(".grid.pend");
  const list = LAZY[sec.key] || [];
  if (pend) pend.outerHTML = gridHtml(sec, list);
}
function hookLazy() {
  const els = [].slice.call(mainEl.querySelectorAll('section[data-lazy="1"]'));
  if (!els.length) return;
  if (!("IntersectionObserver" in window)) { els.forEach(el => fillLazy(LAZY_SEC[el.id.slice(4)])); return; }
  if (LAZYOBS) LAZYOBS.disconnect();
  LAZYOBS = new IntersectionObserver(es => {
    es.forEach(e => {
      if (!e.isIntersecting) return;
      const k = e.target.id.slice(4);
      LAZYOBS.unobserve(e.target);
      fillLazy(LAZY_SEC[k]);
    });
  }, { rootMargin: "800px 0px" });
  els.forEach(el => LAZYOBS.observe(el));
}

function favItems() {
  const out = [], seen = new Set();
  Object.keys(state.fav).forEach(k => {
    const fk = favKeyOf(k);
    if (!fk || seen.has(fk)) return;
    seen.add(fk);
    const hit = byKey[fk];
    if (hit) out.push(hit);
    else {
      const m = state.fav[k];
      if (m && m.t) out.push({ it: { b: /^\d+$/.test(fk) ? fk : "", t: m.t, z: m.z || "", a: m.a || "", f: [], _k: fk },
                               sec: { key: "x", gk: "x", code: "", kor: "" } });
    }
  });
  return out;
}

function groupsOf() {
  if (!Array.isArray(store.groups)) store.groups = [];
  return store.groups;
}
function fgroupOf(k) { const f = state.fav[k]; return (f && f.g) || ""; }
function favTypeOf(x) {
  const c = (x.it && x.it.cd) || (x.sec && x.sec.code) || "";
  if (c === "g") return "g";
  if (c === "s") return "s";
  if (c === "m" || c === "w") return "m";
  if (c === "e" || c === "l") return "e";
  return "";
}
function visibleFav() {
  const all = favItems();
  let arr = all;
  if (state.fg) {
    arr = state.fg === "__none" ? arr.filter(x => !fgroupOf(keyOf(x.it)))
      : arr.filter(x => fgroupOf(keyOf(x.it)) === state.fg);
  }
  if (state.ft) arr = arr.filter(x => favTypeOf(x) === state.ft);
  return arr;
}
function renderFav() {
  const all = favItems(), arr = visibleFav(), gs = groupsOf(), fg = state.fg || "", ft = state.ft || "";
  const pickAll = arr.length > 0 && arr.every(x => state.pick.has(keyOf(x.it)));
  const inGroup = fg ? (fg === "__none" ? all.filter(x => !fgroupOf(keyOf(x.it))) : all.filter(x => fgroupOf(keyOf(x.it)) === fg)) : all;
  let gbar = '<div class="gbar"><span style="font-size:12.5px;color:var(--dim)">收藏分类</span>';
  gbar += '<button class="gchip' + (fg === "" ? " on" : "") + '" data-g="">全部 <i>' + all.length + "</i></button>";
  const un = all.filter(x => !fgroupOf(keyOf(x.it))).length;
  gbar += '<button class="gchip' + (fg === "__none" ? " on" : "") + '" data-g="__none">未分类 <i>' + un + "</i></button>";
  gs.forEach(g => {
    const n = all.filter(x => fgroupOf(keyOf(x.it)) === g.id).length;
    gbar += '<button class="gchip' + (fg === g.id ? " on" : "") + '" data-g="' + esc(g.id) + '">' + esc(g.name) + " <i>" + n + "</i></button>";
  });
  gbar += '<button class="gchip add" id="gNew">＋ 新建分类</button>';
  if (fg && fg !== "__none") gbar += '<button class="gchip act2" id="gRen">重命名</button><button class="gchip act2" id="gDel">删除</button>';
  gbar += "</div>";
  let fbar = '<div class="gbar"><span style="font-size:12.5px;color:var(--dim)">媒介类型</span>';
  fbar += '<button class="gchip' + (ft === "" ? " on" : "") + '" data-ft="">全部 <i>' + inGroup.length + "</i></button>";
  [["g", "图书"], ["e", "电子书"], ["s", "网络小说"], ["m", "图画"]].forEach(t => {
    const n = inGroup.filter(x => favTypeOf(x) === t[0]).length;
    fbar += '<button class="gchip' + (ft === t[0] ? " on" : "") + '" data-ft="' + t[0] + '">' + t[1] + " <i>" + n + "</i></button>";
  });
  fbar += "</div>";

  const bar = '<div class="toolbar"><span class="lab">分享：</span>' +
    '<button class="act" id="pickAll">' + (pickAll ? "取消全选" : "全选收藏") + "</button>" +
    '<button class="act" id="pickNone">清空选择</button>' +
    '<button class="act primary" id="pickExport"' + (state.pick.size ? "" : " disabled") + ">导出图片（" + state.pick.size + " 册）</button>" +
    '<span class="tg wname"><span class="lab">书单名</span><input id="expName" class="expname" maxlength="40" ' +
    'placeholder="默认：' + SHARE_TITLE_DEF + '" value="' + esc(state.expName || "") + '"></span>' +
    '<span class="lab">点封面左下角方框选择</span></div>';

  const head = '<section class="sc" id="sec-fav"><div class="sh"><h2>★ 我的收藏</h2>' +
    '<span class="gr">本机保存 · 不上传</span><span class="cnt">' + (arr.length !== all.length ? arr.length + " / " : "") + all.length + " 册</span></div>" + gbar + fbar;
  if (!all.length) return head + bar + '<div class="empty">还没有收藏。点封面右上角的 ♡ 加进来，只存在你自己的浏览器里；收藏后可用「归类」分到自建分类。</div></section>';
  if (!arr.length) return head + bar + '<div class="empty">当前筛选条件下没有收藏。切换收藏分类或媒介类型试试。</div></section>';
  return head + bar + '<div class="grid">' + arr.map(x => card(x.it, x.sec, { pick: 1, move: 1 })).join("") + "</div></section>";
}

function bindFavBar() {
  const g = id => document.getElementById(id);
  if (g("pickAll")) g("pickAll").onclick = () => {
    const arr = visibleFav();
    const all = arr.every(x => state.pick.has(keyOf(x.it)));
    arr.forEach(x => all ? state.pick.delete(keyOf(x.it)) : state.pick.add(keyOf(x.it)));
    apply();
  };
  if (g("pickNone")) g("pickNone").onclick = () => { state.pick.clear(); apply(); };
  if (g("pickExport")) g("pickExport").onclick = () => exportShare();
  if (g("expName")) {
    g("expName").value = state.expName || "";
    g("expName").oninput = e => { state.expName = e.target.value; saveLater(); };
  }
  document.querySelectorAll("#favview .gchip[data-g]").forEach(b => { b.onclick = () => { state.fg = b.dataset.g; apply(); }; });
  document.querySelectorAll("#favview .gchip[data-ft]").forEach(b => { b.onclick = () => { state.ft = b.dataset.ft; apply(); }; });
  if (g("gNew")) g("gNew").onclick = () => {
    const name = prompt("新建收藏分类的名称：", "");
    if (!name || !name.trim()) return;
    const id = "g" + Date.now().toString(36);
    commitShared(fresh => {
      fresh.groups.push({ id: id, name: name.trim() });
      state.fg = id;
    });
  };
  if (g("gRen")) g("gRen").onclick = () => {
    const grp = groupsOf().find(x => x.id === state.fg); if (!grp) return;
    const name = prompt("重命名分类：", grp.name);
    if (!name || !name.trim()) return;
    commitShared(fresh => {
      const cur = fresh.groups.find(x => x.id === grp.id);
      if (cur) cur.name = name.trim();
    });
  };
  if (g("gDel")) g("gDel").onclick = () => {
    const grp = groupsOf().find(x => x.id === state.fg); if (!grp) return;
    if (!confirm("删除分类「" + grp.name + "」？里面的书会回到「未分类」。")) return;
    commitShared(fresh => {
      fresh.groups = fresh.groups.filter(x => x.id !== grp.id);
      Object.keys(fresh.fav).forEach(k => { if (fresh.fav[k] && fresh.fav[k].g === grp.id) delete fresh.fav[k].g; });
      state.fg = "";
    });
  };
}

function syncTocCounts(q) {
  SECTIONS.forEach(sec => {
    const el = document.getElementById("n-" + sec.key);
    if (el) {
      const n = q ? sec.items.filter(it => match(it, q)).length : sec.n;
      el.textContent = q ? n + " / " + sec.items.length : sec.items.length;
      const lab = el.closest(".sub");
      if (lab) lab.classList.toggle("off", !state.sel.has(sec.key));
    }
  });
  document.querySelectorAll(".mid").forEach(d => {
    const em = d.querySelector("em");
    if (!em) return;
    const keys = d.dataset.keys.split(",");
    let hit = 0, all = 0;
    keys.forEach(k => {
      const s = SECTIONS.find(x => x.key === k);
      if (!s) return;
      all += s.items.length;
      hit += q ? s.items.filter(it => match(it, q)).length : s.items.length;
    });
    em.textContent = q ? hit + " / " + all : String(all);
  });
}

let _applyPend = false, _applyRebuild = false;
function apply(rebuild) {
  _applyRebuild = _applyRebuild || !!rebuild;
  if (_applyPend) return;
  _applyPend = true;
  setTimeout(() => {
    _applyPend = false;
    const rb = _applyRebuild; _applyRebuild = false;
    applyNow(rb);
  }, 0);
}

function applyNow(rebuild) {
  const q = state.q.toLowerCase().trim();
  const favEl = document.getElementById("favview");
  document.getElementById("favrow").classList.toggle("on", state.favOnly);
  document.getElementById("favcnt").textContent = Object.keys(state.fav).length;
  syncTocCounts(q);
  if (state.favOnly) {
    mainEl.hidden = true; favEl.hidden = false;
    favEl.innerHTML = renderFav();
    bindFavBar();
    document.getElementById("totalvis").textContent = visibleFav().length.toLocaleString();
    document.getElementById("viewname").textContent = "我的收藏";
    return;
  }
  favEl.hidden = true; mainEl.hidden = false;
  if (rebuild === false && mainEl.dataset.painted === "1" && mainEl.dataset.q === q) {
    document.getElementById("totalvis").textContent = state.shownMain.toLocaleString();
  if (document.getElementById("hdrMeta")) {
    const _t = SECTIONS.reduce((a, x) => a + x.items.length, 0);
    document.getElementById("hdrMeta").textContent = _t.toLocaleString() + " 册 · " + SECTIONS.length + " 个分类";
  }
    document.getElementById("viewname").textContent = q ? "搜索「" + state.q + "」" : "全部";
    return;
  }
  paintMain(q);
  mainEl.dataset.painted = "1"; mainEl.dataset.q = q;
  document.getElementById("totalvis").textContent = state.shownMain.toLocaleString();
  document.getElementById("viewname").textContent = q ? "搜索「" + state.q + "」" : "全部";
}

let BAYES_C = 0, BAYES_N = 0;
(function () {
  let w = 0, t = 0;
  SECTIONS.forEach(s2 => s2.items.forEach(it => {
    const v = +it.r, c = +it.rc;
    if (isFinite(v) && v > 0 && isFinite(c) && c > 0) { w += v * c; t += c; }
  }));
  BAYES_C = t ? w / t : 4.0;
  BAYES_N = 30;
})();
function bayes(it) {
  const v = +it.r || 0, c = +it.rc || 0;
  if (!v) return -1;
  return (v * c + BAYES_N * BAYES_C) / (c + BAYES_N);
}
function order(list) {
  if (state.sort === "def" || typeof list.slice !== "function") return list;
  const arr = list.slice();
  if (state.sort === "score") arr.sort((a, b) => (+b.r || 0) - (+a.r || 0) || (+b.rc || 0) - (+a.rc || 0));
  else if (state.sort === "count") arr.sort((a, b) => (+b.rc || 0) - (+a.rc || 0) || (+b.r || 0) - (+a.r || 0));
  else if (state.sort === "bayes") arr.sort((a, b) => bayes(b) - bayes(a));
  else if (state.sort === "off") arr.sort((a, b) => (+b.dp || 0) - (+a.dp || 0));
  return arr;
}

function isDisc(it) { return (it.dp || 0) > 0 || (_rtdOk(it) || 0) > 0; }
function _rtdOk(it) {
  const v = it.rtd;
  return (typeof v === "number" && v > 0 && v < 100) ? v : null;
}
function plCur(it) {
  if (!it.pl) return null;
  return it.plk === "대여" ? (it.rt == null ? null : it.rt) : (it.p == null ? null : it.p);
}
function isLow(it) { return (it.pl || 0) > 0 || (it.hp || 0) > 0; }
// 当前是否正处在史低价：与卡片深绿判定完全同源，保证「筛出来的都变色」
function atLow(it, sec) {
  const isWeb = !!sec && (sec.key === "webtoon" || sec.key === "blwebtoon");
  const lows = [];
  if (it.pl) lows.push([it.plk === "대여" ? "租赁" : "收藏", it.pl, it.pld || it.plp || 0]);
  if (it.hp) lows.push([it.hk === "대여" ? "租赁" : "收藏", it.hp, it.hd || it.hdp || 0]);
  if (!lows.length) return false;
  const lbest = {};
  lows.forEach(x => { if (!lbest[x[0]] || x[1] < lbest[x[0]][1]) lbest[x[0]] = x; });
  const curRate = { "租赁": Math.max(_rtdOk(it) || 0, it.xrd || 0), "收藏": it.dp || 0 };
  for (const kd of ["租赁", "收藏"]) {
    const b = lbest[kd]; if (!b) continue;
    if (isWeb && kd === "租赁") continue;
    const cr = curRate[kd] || 0, ar = b[2] || 0;
    if (ar > 0 && cr >= 10 && cr >= ar) return true;
  }
  return false;
}
function applyScope(list, sec) {
  if (state.scope === "dl") return list.filter(isDisc);
  if (state.scope === "low") return list.filter(it => atLow(it, sec));
  return list;
}

function paintMain(q) {
  let html = "", shown = 0, inlineN = 0;
  {
    let lastG = "", headDone = {};
    for (const sec of SECTIONS) {
      if (!state.sel.has(sec.key)) { lastG = sec.g; continue; }
      let list = q ? sec.items.filter(it => match(it, q)) : sec.items;
      list = applyScope(list, sec);
      list = order(list);
      if (!list.length) { lastG = sec.g; continue; }
      if (sec.g !== lastG) {
        if (lastG) html += "</div>";
        const gm = META.gm[sec.g] || {};
        html += '<div class="gwrap" data-g="' + esc(sec.g) + '"><div class="ghead"><h1>' + esc(sec.g) + '</h1><div class="k">' + esc(sec.gkor) + "</div>" +
          (gm.desc ? '<div class="d">' + esc(gm.desc) + (gm.url ? '<br><a href="' + gm.url + '" target="_blank" rel="noopener">' + esc(gm.link) + " ↗</a>" : "") + "</div>" : "") +
          "</div>";
        lastG = sec.g;
      }
      const lazy = !q && inlineN >= 2 && list.length > 30;
      if (!lazy) inlineN += 1;
      html += sectionHtml(sec, list, lazy);
      shown += list.length;
    }
    if (lastG) html += "</div>";
    if (!shown) {
      const noData = !SECTIONS.length || SECTIONS.every(s2 => !(s2.items || []).length);
      html = noData
        ? '<div class="empty" style="padding:60px 0;text-align:center;line-height:2">' +
          "书目数据没有加载出来——多半是页面刚更新、浏览器还拿着旧版。<br>" +
          '<button class="act" onclick="location.replace(location.pathname + \'?v=\' + Date.now())">重新加载</button>' +
          "</div>"
        : '<div class="empty" style="padding:60px 0;text-align:center">没有匹配的作品。换个词，或在左侧勾选更多分类。</div>';
    }
  }
  mainEl.innerHTML = html;
  state.shownMain = shown;
  hookLazy();
  refreshGtog();
}

function refreshGtog() {
  document.querySelectorAll("#toc .gtog").forEach(b => {
    const keys = (b.dataset.keys || "").split(",").filter(Boolean);
    const all = keys.length && keys.every(k => state.sel.has(k));
    b.textContent = all ? "全不选" : "全选";
    b.classList.toggle("on", !!all);
  });
}

function setKeys(keys, on) {
  keys.forEach(k => {
    if (on) state.sel.add(k); else state.sel.delete(k);
    const box = document.querySelector('#toc input[data-key="' + k + '"]');
    if (box) box.checked = on;
  });
}

function syncSel() {
  const wraps = mainEl.querySelectorAll(".gwrap");
  let shown = 0;
  for (const w of wraps) {
    let any = 0;
    for (const el of w.querySelectorAll(".sc")) {
      const on = state.sel.has(el.id.slice(4));
      if (on) { el.style.display = ""; any += 1; } else el.style.display = "none";
    }
    w.style.display = any ? "" : "none";
    if (any) shown += any;
  }
  state.shownMain = shown;
}

function buildToc() {
  const groups = [];
  SECTIONS.forEach(s => {
    let g = groups.find(x => x.name === s.g);
    if (!g) { g = { name: s.g, kor: s.gkor, gk: s.gk, items: [] }; groups.push(g); }
    g.items.push(s);
  });
  let h = "";
  for (const g of groups) {
    const gm = META.gm[g.name] || {};
    h += '<details class="grp" open><summary><span class="gt">' + esc(g.name) + '</span><span class="tag">' + esc(g.kor) +
      '</span><button class="gtog" data-keys="' + g.items.map(x => x.key).join(",") + '" title="全选 / 全不选这一组">全选</button>' +
      '<span class="arw"></span></summary><div class="subs">';
    if (gm.url) h += '<div class="gnote">' + esc(gm.desc || "") + '<br><a href="' + gm.url + '" target="_blank" rel="noopener">' + esc(gm.link) + "</a></div>";
    const mids = [];
    g.items.forEach(s => {
      if (!s.mid || s.mid === s.g) { mids.push({ name: "", items: [s] }); return; }
      let m = mids.find(x => x.name === s.mid);
      if (!m) { m = { name: s.mid, items: [] }; mids.push(m); }
      m.items.push(s);
    });
    mids.forEach(m => {
      if (!m.name) {
        m.items.forEach(s => {
          h += '<label class="sub" data-for="' + s.key + '"><input type="checkbox"' + (state.sel.has(s.key) ? " checked" : "") + ' data-key="' + s.key +
            '"><span>' + esc(s.name) + '</span><i id="n-' + s.key + '">' + s.items.length + "</i></label>";
        });
      } else {
        h += '<details class="mid" open data-keys="' + m.items.map(s => s.key).join(",") + '"><summary>' +
          "<span>" + esc(m.name) + "</span><em>" + m.items.reduce((a, b) => a + b.items.length, 0) + "</em>" +
          '<button class="gtog" data-keys="' + m.items.map(s => s.key).join(",") + '" title="全选 / 全不选">全选</button>' +
          '<span class="arw"></span></summary><div class="mids">';
        m.items.forEach(s => {
          h += '<label class="sub" data-for="' + s.key + '"><input type="checkbox"' + (state.sel.has(s.key) ? " checked" : "") + ' data-key="' + s.key +
            '"><span>' + esc(s.name) + '</span><i id="n-' + s.key + '">' + s.items.length + "</i></label>";
        });
        h += "</div></details>";
      }
    });
    h += "</div></details>";
  }
  document.getElementById("toc").innerHTML = h;
}

/* ---------- 交互 ---------- */
function hh() { return (document.querySelector('header') ? document.querySelector('header').offsetHeight : 60); }
document.getElementById("toc").addEventListener("change", e => {
  const cb = e.target.closest("input[data-key]");
  if (!cb) return;
  if (cb.checked) state.sel.add(cb.dataset.key); else state.sel.delete(cb.dataset.key);
  apply(true);
  refreshGtog(); saveLater();
});
document.getElementById("toc").addEventListener("click", e => {
  const tog = e.target.closest(".gtog");
  if (tog) {
    e.preventDefault(); e.stopPropagation();
    const keys = (tog.dataset.keys || "").split(",").filter(Boolean);
    const all = keys.length && keys.every(k => state.sel.has(k));
    if (state.favOnly) { state.favOnly = false; state.pick.clear(); }
    setKeys(keys, !all);
    apply(true);
    refreshGtog(); saveLater();
    return;
  }
  const lab = e.target.closest(".sub");
  if (!lab) return;
  if (e.target.tagName === "INPUT") return;
  e.preventDefault();
  const k = lab.dataset.for;
  let dirty = false;
  const box = lab.querySelector("input");
  if (!state.sel.has(k)) { state.sel.add(k); if (box) box.checked = true; dirty = true; }
  if (state.favOnly) { state.favOnly = false; state.pick.clear(); dirty = true; }
  document.body.classList.remove("toc-open");
  if (dirty) { apply(true); saveLater(); }
  // 等抽屉收起、布局稳定后再定位；两帧加一次延时校正
  const go = () => {
    const el = document.getElementById("sec-" + k);
    if (!el) return;
    const top = window.scrollY + el.getBoundingClientRect().top - hh() - 8;
    window.scrollTo({ top: Math.max(0, top), behavior: "auto" });
  };
  requestAnimationFrame(() => { requestAnimationFrame(go); });
  setTimeout(go, 260);
});
document.getElementById("all").onclick = () => {
  if (state.favOnly) { state.favOnly = false; state.pick.clear(); }
  state.sel = new Set(SECTIONS.map(s => s.key));
  document.querySelectorAll("#toc input[data-key]").forEach(cb => cb.checked = true);
  apply(true); refreshGtog(); saveLater();
};
document.getElementById("none").onclick = () => {
  if (state.favOnly) { state.favOnly = false; state.pick.clear(); }
  state.sel = new Set();
  document.querySelectorAll("#toc input[data-key]").forEach(cb => cb.checked = false);
  apply(true); refreshGtog(); saveLater();
};
document.getElementById("favrow").onclick = () => {
  state.favOnly = !state.favOnly; state.pick.clear(); apply(true); saveLater();
  scrollTo({ top: 0, behavior: "smooth" });
};

function bumpPick(btn) {
  if (btn) { btn.disabled = !state.pick.size; btn.textContent = "导出图片（" + state.pick.size + " 册）"; }
  const all = document.getElementById("pickAll");
  if (all && all.dataset.hit === "1") all.dataset.hit = "0";
}
document.addEventListener("click", e => {
  if (e.target.closest("#toc,#lb,#scalebar,#gmenu,.favbar,.howto")) return;

  const more = e.target.closest(".more");
  if (more) {
    const key = more.dataset.k;
    const sec = SECTIONS.find(x => x.key === key);
    if (!sec) return;
    let list = state.q ? sec.items.filter(it => match(it, state.q)) : sec.items;
    list = order(applyScope(list, sec));
    const oldCap = state.cap[key] || PAGE, newCap = oldCap + STEP;
    state.cap[key] = newCap;
    const el = document.getElementById("sec-" + key);
    if (el) {
      const tmp = document.createElement("div");
      tmp.innerHTML = sectionHtml(sec, list, false);
      const fresh = tmp.firstElementChild;
      if (fresh) el.replaceWith(fresh);
    } else {
      const grid = more.parentNode.querySelector(".grid");
      const box = document.createElement("div");
      box.innerHTML = list.slice(oldCap, newCap).map(it => card(it, sec)).join("");
      const frag = document.createDocumentFragment();
      while (box.firstChild) frag.appendChild(box.firstChild);
      grid.appendChild(frag);
    }
    saveLater();
    return;
  }

  const f = e.target.closest(".fav");
  if (f) { e.preventDefault(); toggleFav(f.dataset.fk || favKeyOf(f.dataset.k)); return; }

  const sb = e.target.closest(".selbox");
  if (sb) {
    e.preventDefault();
    const cardEl = sb.closest(".card");
    const k = cardEl.dataset.fk || cardEl.dataset.k;
    if (state.pick.has(k)) { state.pick.delete(k); sb.classList.remove("on"); sb.textContent = ""; }
    else { state.pick.add(k); sb.classList.add("on"); sb.textContent = "✓"; }
    bumpPick(document.getElementById("pickExport"));
    return;
  }

  const th = e.target.closest(".th");
  if (th) { const c0 = th.closest(".card"); openLb(th.dataset.k, c0 && c0.dataset.sec); return; }

  const tt = e.target.closest(".tt");
  if (tt) { const h = byKey[tt.dataset.k]; if (h) copyText(h.it.t, "书名已复制：" + h.it.t); return; }
});

function toggleFav(k) {
  k = favKeyOf(k);
  commitShared(fresh => {
    if (fresh.fav[k]) delete fresh.fav[k];
    else {
      const it = byKey[k] && byKey[k].it;
      fresh.fav[k] = it ? { k: k, t: it.t, z: it.z, a: it.a } : { k: k };
    }
  });
}

/* 灯箱 */
const lb = document.getElementById("lb");
function openLb(k, secKey) {
  const h = byKey[k];
  if (!h) return;
  const sec = (secKey && SECTIONS.find(x => x.key === secKey)) || h.sec;
  const it = h.it, img = document.getElementById("lbimg");
  const _ihwa = it.cd === "w" || it.cd === "s";
  const U1 = _ihwa ? "单话" : "单卷";
  const UA = _ihwa ? "全本" : "全卷";
  const UC = _ihwa ? "话" : "卷";
  const US = _ihwa ? "每话" : "每卷";
  const _cvb = it.cb || it.b;
  if (_cvb) { img.src = "https://img.ridicdn.net/cover/" + _cvb + "/xxlarge"; img.style.display = ""; }
  else { img.removeAttribute("src"); img.style.display = "none"; }
  document.getElementById("lbt").textContent = it.t;
  document.querySelectorAll("#lb .lbalt").forEach(x => x.remove());
  if (it.ot) {
    const _ot = document.createElement("div");
    _ot.className = "lbalt";
    _ot.textContent = "原名：" + it.ot;
    document.getElementById("lbt").after(_ot);
  }
  document.getElementById("lbz").textContent = it.z || "";
  document.getElementById("lba").textContent = it.a || "";
  const metaBits = [];
  const _cd = it.cd || (sec && sec.code) || "";
  if (it.set) metaBits.push(it.set === "系列丛书" ? "系列丛书" : (it.set === "系列" ? "系列" : (it.set === "合本" ? "合本" : "套装")));
  if (_cd && META.cz[_cd]) metaBits.push(META.cz[_cd]);
  else if (sec && sec.kor) metaBits.push(sec.kor);
  if (it.cd && sec && META.cz[sec.code] && it.cd !== sec.code)
    metaBits.push("本分区：" + META.cz[sec.code]);
  if (it.r) metaBits.push("★ " + it.r + (it.rc ? "（" + it.rc + " 人评分）" : ""));
  document.getElementById("lbm").textContent = metaBits.join(" · ");
  const rows = [];
  const _bpv = (sec && sec.mid === "图书" && Array.isArray(it.bp)) ? it.bp : null;
  if (it.set === "合本" || it.set === "系列" || it.set === "系列丛书") {
    rows.push('<div class="lsetnote">' + (it.set === "系列丛书" ? "系列丛书条目" : (it.set === "系列" ? "系列条目" : "合本条目")) +
      '：活动页把多部作品列成一行，官网不单独标价，点「打开官网 ↗」按书名搜索</div>');
  }
  else if (_bpv) {
    const _pb = _bpv[0], _rg = _bpv[1], _sl = _bpv[2], _of = _bpv[3] || 0;
    if (_pb) rows.push('<span class="k">价格</span><div class="r"><i>纸质书价格</i><b>' + won(_pb) + "</b></div>");
    if (_rg) rows.push('<span class="k"></span><div class="r"><i>电子书价格</i><b>' + won(_rg) + "</b></div>");
    if (_sl) {
      rows.push('<span class="k"></span><div class="r"><i>销售价格</i><b>' + won(_sl) + "</b>" +
        ((_of > 0 && _rg > _sl) ? ' <s>' + won(_rg) + '</s> <i class="nw">-' + _of + "%</i>" : "") + "</div>");
    }
  } else if (it.rt != null) {
    const free = it.rt === 0;
    const multi = (it.n || 0) > 1;
    const rf = (typeof RENTF === "object" && RENTF && RENTF[it.t]) || null;
    const paidRent = !!(rf && rf.mnp > 0);
    const rdsc = (it.rtp || 0) > it.rt ? Math.round((1 - it.rt / it.rtp) * 1000) / 10 : 0;
    const days = it.rd ? it.rd + "日" : "";
    let unit;
    if (free) {
      unit = '<span class="free">' + (multi ? "部分免费" : "免费") + "</span>" +
             (multi && days ? ' <i style="min-width:auto">' + days + "</i>" : "");
      if (multi && paidRent) unit += ' <i class="nw" style="color:#1f7a4d">部分免费中</i>';
    } else {
      unit = '<b>' + won(it.rt) + "</b>" +
        ((it.rtp || 0) > it.rt ? ' <s>' + won(it.rtp) + '</s> <i class="nw">-' + rdsc + "%</i>" : "") +
        (days ? ' <i style="min-width:auto">' + days + "</i>" : "");
    }
    rows.push('<span class="k">租赁</span><div class="r"><i>' + U1 + "</i>" + unit + "</div>");
    if (multi && it.xrp != null && it.xrp > 0) {
      const xd = it.xrd > 0 ? ' <s>' + won(it.xrr) + '</s> <i class="nw">-' + it.xrd + "%</i>" : "";
      rows.push('<span class="k"></span><div class="r"><i>' + UA + "</i><b>" + won(it.xrp) + "</b>" + xd +
        ' <span style="color:var(--dim)">' + US + ' · ' + (it.xbn || it.n) + UC +
        (it.xrdy ? " · " + it.xrdy + "日" : " · 期限以官网为准") + "</span></div>");
    } else if (multi) {
      if (!free) {
        rows.push('<span class="k"></span><div class="r"><i>' + UA + "</i><b>" + won(it.rt) + "</b>" +
          ((it.rtp || 0) > it.rt ? ' <s>' + won(it.rtp) + '</s> <i class="nw">-' + rdsc + "%</i>" : "") +
          ' <span style="color:var(--dim)">' + US + ' · ' + it.n + UC + (days ? " · " + days : "") + "</span></div>");
      } else if (paidRent) {
        const bc = rf.bc || it.n;
        const unitP = rf.mnp;
        const regP = (rf.rp && rf.rp > 0 && bc > 0) ? Math.round(rf.rp / bc) : 0;
        rows.push('<span class="k"></span><div class="r"><i>' + UA + "</i><b>" + won(unitP) + "</b>" +
          (regP > unitP ? ' <s>' + won(regP) + '</s> <i class="nw">-' + (Math.round((1 - unitP / regP) * 1000) / 10) + "%</i>" : "") +
          ' <span style="color:var(--dim)">' + US + ' · ' + bc + UC + "</span>" +
          ' <i class="nw" style="color:var(--dim)">期限以官网为准</i></div>');
      } else if (rf) {
        rows.push('<span class="k"></span><div class="r" style="color:var(--dim)"><i>' + UA + "</i>仅部分免费，不提供付费租赁</div>");
      } else {
        rows.push('<span class="k"></span><div class="r" style="color:var(--dim)"><i>注</i>免费仅限部分' + UC + "，具体" + UC + "数以官网为准</div>");
      }
    }
  }
  if (it.p != null && !_bpv) {
    const d = (it.dp || 0) > 0;
    const lo = (it.smin != null ? it.smin : it.p), hi = (it.smax != null ? it.smax : it.p);
    const range = (lo && hi && lo !== hi) ? (won(lo) + " ~ " + won(hi)) : won(it.p);
    rows.push('<span class="k">收藏</span><div class="r"><i>' + U1 + "</i><b>" + range + "</b>" +
      (d ? ' <s>' + won(it.rp) + '</s> <i class="nw">-' + it.dp + "%</i>" : "") + "</div>");
    if ((it.n || 0) > 1 && (it.xbp != null || it.stot != null)) {
      const tp = it.xbp != null ? it.xbp : it.stot;
      const tr = it.xbp != null ? (it.xbr || 0) : (it.sreg || 0);
      const tc = it.xbp != null ? (it.xbd || 0) : 0;
      const dd = (tr && tp < tr) ? (tc > 0 ? tc : Math.round((1 - tp / tr) * 1000) / 10) : 0;
      rows.push('<span class="k"></span><div class="r"><i>' + UA + "</i><b>" + won(tp) + "</b>" +
        (dd > 0 ? ' <s>' + won(tr) + '</s> <i class="nw">-' + dd + "%</i>" : "") +
        ' <i class="nw">（' + (it.xbn || it.n) + " " + UC + "）</i></div>");
    }
  }
  if (it.p == null && (it.n || 0) > 1 && it.stot != null) {
    const dd0 = (it.sreg && it.stot < it.sreg) ? Math.round((1 - it.stot / it.sreg) * 1000) / 10 : 0;
    let r0 = "以官网为准", dim0 = true;
    const lo0 = it.smin, hi0 = it.smax;
    if (lo0 != null && hi0 != null) { r0 = (lo0 === hi0) ? won(lo0) : (won(lo0) + " ~ " + won(hi0)); dim0 = false; }
    else if (lo0 != null) { r0 = won(lo0); dim0 = false; }
    rows.push('<span class="k">收藏</span><div class="r"' + (dim0 ? ' style="color:var(--dim)"' : "") +
      "><i>" + U1 + "</i>" + (dim0 ? r0 : "<b>" + r0 + "</b>") + "</div>");
    rows.push('<span class="k"></span><div class="r"><i>' + UA + "</i><b>" + won(it.stot) + "</b>" +
      (dd0 > 0 ? ' <s>' + won(it.sreg) + '</s> <i class="nw">-' + dd0 + "%</i>" : "") +
      ' <i class="nw">（' + it.n + " 卷）</i></div>");
  }
  if (!rows.length) rows.push('<span class="k">价格</span><div class="r">官网未给出售价</div>');
  let pb = ['<div class="lpg">' + rows.join("") + "</div>"];
  const L2 = [];
  if (it.pl) L2.push([it.plk === "대여" ? "租赁" : "收藏", it.pl, it.pld || it.plp || 0,
    (it.ple ? it.ple + " 活动期" : "活动档案"), (it.ple ? "活动档案" + (it.plu ? " · " + it.plu : "") : (it.plu ? it.plu : ""))]);
  if (it.hp) L2.push([it.hk === "대여" ? "租赁" : "收藏", it.hp, it.hd || it.hdp || 0,
    (it.hc ? it.hc + " 次活动" : "历届活动"), "历届活动记录"]);
  const B2 = {};
  L2.forEach(x => { if (!B2[x[0]] || x[1] < B2[x[0]][1]) B2[x[0]] = x; });
  const CR2 = { "租赁": Math.max(_rtdOk(it) || 0, it.xrd || 0), "收藏": it.dp || 0 };
  ["租赁", "收藏"].forEach(kd => {
    const b = B2[kd];
    const cr = CR2[kd] || 0;
    if (!b) return;
    const ar = b ? (b[2] || 0) : 0;
    const useCur = ar > 0 && cr >= 10 && cr > ar;
    const rate = useCur ? cr : ar;
    const head = '<span class="lp">' + kd + "史低 " + (rate > 0 ? rate + "%" : won(b[1])) + "</span>";
    let tail;
    if (useCur) {
      tail = "（当前折扣 " + cr + "%" + (b ? " · 档案 " + won(b[1]) + (ar > 0 ? " / " + ar + "%" : "") + " · " + b[3] : "") + "）";
    } else {
      tail = "（" + b[3] + " · " + b[4] + "）";
    }
    pb.push(head + tail);
  });
  pb.push('<span style="font-size:11.5px;color:var(--dim)">价格抓取于 ' + (META.stamp || "") + "，以官网实时为准</span>");
  document.getElementById("lbp").innerHTML = pb.join("<br>");
  document.getElementById("lbgo").href = urlOf(it);
  (function () {
    const lines = [];
    const segs = el => {
      const out = [];
      (function walk(n) {
        for (const ch of n.childNodes) {
          if (ch.nodeType === 3) { const t = ch.textContent.trim(); if (t) out.push(t); }
          else walk(ch);
        }
      })(el);
      return out.join(" ").replace(/\s+（/g, "（").replace(/\s+/g, " ").trim();
    };
    [...document.getElementById("lbp").childNodes].forEach(el => {
      if (el.nodeType === 3) {
        const t = (el.textContent || "").replace(/\s+/g, " ").trim();
        if (!t) return;
        const last = lines[lines.length - 1];
        if (last && /史低/.test(last[1])) last[1] = last[1] + t;
        else lines.push(["", t]);
        return;
      }
      if (el.nodeType !== 1 || el.tagName === "BR") return;
      if (el.classList.contains("lpg")) {
        let cur = "";
        [...el.children].forEach(ch => {
          if (ch.classList.contains("k")) cur = (ch.textContent || "").trim();
          else if (ch.classList.contains("r")) {
            const v = segs(ch);
            if (v) { lines.push([cur, v]); cur = ""; }
          }
        });
        if (cur) lines.push([cur, ""]);
      } else {
        const t = segs(el);
        if (t && !/价格抓取于/.test(t)) lines.push(["", t]);
      }
    });
    LB_SAVE = { it: it, cd: it.cd, sec: sec, title: it.t, zh: it.z || "", au: it.a || "",
                meta: metaBits.join(" · "), lines: lines, url: urlOf(it) };
  })();
  document.getElementById("lbsave").onclick = saveLb;
  document.getElementById("lbcopy").onclick = () => copyText(it.t, "书名已复制");
  const fb = document.getElementById("lbfav");
  const fk = keyOf(it);
  fb.dataset.fk = fk;
  fb.textContent = state.fav[fk] ? "取消收藏" : "收藏";
  fb.onclick = () => { toggleFav(fk); fb.textContent = state.fav[fk] ? "取消收藏" : "收藏"; };
  lb.classList.add("on");
  document.body.style.overflow = "hidden";
}
let LB_SAVE = null;

function _wrap(ctx, text, maxW) {
  const out = []; let line = "";
  for (const ch of String(text || "")) {
    const nx = line + ch;
    if (ctx.measureText(nx).width > maxW && line) { out.push(line); line = ch; } else line = nx;
  }
  if (line) out.push(line);
  return out;
}
function _round(ctx, x, y, w, h, r) {
  const rr = Math.min(r, w / 2, h / 2);
  ctx.beginPath();
  ctx.moveTo(x + rr, y);
  ctx.arcTo(x + w, y, x + w, y + h, rr);
  ctx.arcTo(x + w, y + h, x, y + h, rr);
  ctx.arcTo(x, y + h, x, y, rr);
  ctx.arcTo(x, y, x + w, y, rr);
  ctx.closePath();
}
function _coverProxy() {
  try {
    const q = new URLSearchParams(location.search).get("cp");
    if (q) { const v = q.replace(/\/+$/, ""); localStorage.setItem("ridi_cp", v); return v; }
    return localStorage.getItem("ridi_cp") || "";
  } catch (e) { return ""; }
}
const COVER_LOCAL = "/rdhd-covers/c/";
async function _fetchDataURL(url) {
  try {
    const r = await fetch(url, { cache: "force-cache" });
    if (!r.ok) return "";
    const b = await r.blob();
    if (!b || b.size < 512) return "";
    return await new Promise(res => {
      const fr = new FileReader();
      fr.onload = () => res(String(fr.result || ""));
      fr.onerror = () => res("");
      fr.readAsDataURL(b);
    });
  } catch (e) { return ""; }
}
async function _coverDataURL(id) {
  const du = await _fetchDataURL(COVER_LOCAL + id + ".webp");
  if (du) return du;
  const cp = _coverProxy();
  if (!cp) return "";
  try {
    const r = await fetch(cp + "/cover/" + id + "/xxlarge");
    if (!r.ok) return "";
    const b = await r.blob();
    if (!b || b.size < 512) return "";
    return await new Promise(res => {
      const fr = new FileReader();
      fr.onload = () => res(String(fr.result || ""));
      fr.onerror = () => res("");
      fr.readAsDataURL(b);
    });
  } catch (e) { return ""; }
}
function _loadCover(src) {
  return new Promise(res => {
    const im = new Image();
    im.crossOrigin = "anonymous";
    im.onload = () => res(im);
    im.onerror = () => res(null);
    im.src = src;
  });
}
async function _renderLbCard(d) {
  const W = 900, PAD = 44, COVW = 252, DPR = 2;
  const FONT = "-apple-system,'Segoe UI','Malgun Gothic',AppleGothic,'Microsoft YaHei',sans-serif";
  const F = (sz, wt) => (wt ? wt + " " : "") + sz + "px " + FONT;
  const CC = { tx: "#1e1a14", dim: "#6f6a60", line: "#e4ded3", acc: "#2b4c7e", grn: "#1f7a4d", red: "#a8372a" };

  const _cd0 = d.it.b ? await _coverDataURL(d.it.b) : "";
  const cover = _cd0 ? await _loadCover(_cd0) : null;
  const covH = Math.round(COVW * 1.42);
  const rx = PAD + COVW + 30, rw = W - rx - PAD;

  const m = document.createElement("canvas").getContext("2d");
  m.font = F(27, "700"); const tL = _wrap(m, d.title, rw).slice(0, 3);
  m.font = F(15);        const zL = d.zh ? _wrap(m, d.zh, rw).slice(0, 2) : [];
  m.font = F(14);        const mL = d.meta ? _wrap(m, d.meta, rw).slice(0, 2) : [];

  const rightH = tL.length * 36 + (zL.length ? zL.length * 23 + 4 : 0) +
                 (d.au ? 24 : 0) + mL.length * 22;
  const headH = Math.max(covH, rightH);
  const priceTop = PAD + 30 + headH + 26;
  const lineH = 27;
  let nPrice = 0;
  d.lines.forEach(([k, v]) => {
    m.font = F(15, /史低/.test(v) ? "600" : "400");
    nPrice += Math.max(1, _wrap(m, v, /史低/.test(v) ? W - 2 * PAD : W - PAD - 74 - PAD).length);
  });
  const priceH = nPrice * lineH;
  const H = priceTop + priceH + 74;

  const cv = document.createElement("canvas");
  cv.width = W * DPR; cv.height = H * DPR;
  const c = cv.getContext("2d");
  c.scale(DPR, DPR);
  c.fillStyle = "#ffffff"; c.fillRect(0, 0, W, H);
  c.fillStyle = CC.acc; c.fillRect(0, 0, W, 6);

  // 品牌行
  c.font = F(13, "600"); c.fillStyle = CC.dim;
  c.fillText("RIDI 2026 年度大降价 · 全分类作品图录", PAD, PAD + 8);

  const top = PAD + 30;
  // 封面
  if (cover) {
    c.save(); _round(c, PAD, top, COVW, covH, 10); c.clip();
    const sc = Math.max(COVW / cover.width, covH / cover.height);
    const dw = cover.width * sc, dh = cover.height * sc;
    c.drawImage(cover, PAD + (COVW - dw) / 2, top + (covH - dh) / 2, dw, dh);
    c.restore();
  } else {
    const g = c.createLinearGradient(PAD, top, PAD + COVW, top + covH);
    g.addColorStop(0, "#efe9dd"); g.addColorStop(1, "#ded5c4");
    _round(c, PAD, top, COVW, covH, 10); c.fillStyle = g; c.fill();
    c.fillStyle = "rgba(43,76,126,.30)";
    c.font = F(72, "700"); c.textAlign = "center";
    c.fillText((d.title || "?").slice(0, 1), PAD + COVW / 2, top + covH / 2 + 24);
    c.textAlign = "left";
  }
  c.strokeStyle = "rgba(0,0,0,.07)"; c.lineWidth = 1;
  _round(c, PAD + .5, top + .5, COVW - 1, covH - 1, 10); c.stroke();

  // 右侧文字
  let y = top + 26;
  c.fillStyle = CC.tx; c.font = F(27, "700");
  tL.forEach((ln, i) => { c.fillText(ln, rx, y + i * 36); });
  y += tL.length * 36;
  if (zL.length) {
    c.fillStyle = CC.dim; c.font = F(15);
    zL.forEach((ln, i) => c.fillText(ln, rx, y + 16 + i * 23));
    y += zL.length * 23 + 4;
  }
  if (d.au) { c.fillStyle = CC.dim; c.font = F(14); c.fillText(d.au, rx, y + 16); y += 24; }
  if (mL.length) {
    c.fillStyle = CC.acc; c.font = F(14, "600");
    mL.forEach((ln, i) => c.fillText(ln, rx, y + 16 + i * 22));
  }

  // 分隔线
  c.strokeStyle = CC.line; c.beginPath();
  c.moveTo(PAD, priceTop - 14); c.lineTo(W - PAD, priceTop - 14); c.stroke();

  // 价格行
  let py = priceTop + 8;
  const vMaxW = W - PAD - 74 - PAD;
  d.lines.forEach(([k, v]) => {
    const isLow = /史低/.test(v);
    c.font = F(15, isLow ? "600" : "400");
    const segs2 = isLow ? _wrap(c, v, W - 2 * PAD) : _wrap(c, v, vMaxW);
    c.font = F(14, "600"); c.fillStyle = isLow ? CC.grn : CC.dim;
    if (k) c.fillText(k, PAD, py + 15);
    c.font = F(15, isLow ? "600" : "400"); c.fillStyle = isLow ? CC.grn : CC.tx;
    const vx = isLow ? PAD : PAD + 74;
    segs2.forEach((ln, i) => c.fillText(ln, vx, py + 15 + i * lineH));
    py += lineH * segs2.length;
  });

  // 底部
  c.fillStyle = CC.dim; c.font = F(12);
  c.fillText("价格抓取于 " + (META.stamp || "") + " · 以官网实时为准", PAD, H - 34);
  c.fillStyle = CC.acc; c.font = F(12, "600");
  c.fillText("lzdqvqb.github.io/rdhd", PAD, H - 16);
  c.fillStyle = CC.dim; c.font = F(12);
  c.textAlign = "right";
  c.fillText("本图由 RIDI 2026 图录生成 · 邮箱 1462688766@qq.com", W - PAD, H - 16);
  c.textAlign = "left";

  return await new Promise(r => cv.toBlob(r, "image/png"));
}
async function _saveBlob(blob, name) {
  const isMobile = /Mobi|Android|iPhone|iPad|iPod/i.test(navigator.userAgent) ||
                   (navigator.maxTouchPoints > 1 && /Mac/.test(navigator.platform));
  if (!isMobile && window.showSaveFilePicker) {
    try {
      const h = await window.showSaveFilePicker({
        id: "ridi-lb-save",
        suggestedName: name,
        types: [{ description: "PNG 图片", accept: { "image/png": [".png"] } }]
      });
      const w = await h.createWritable();
      await w.write(blob); await w.close();
      toast("已保存：" + name);
      return;
    } catch (e) { if (e && e.name === "AbortError") return; }
  }
  try {
    const file = new File([blob], name, { type: "image/png" });
    if (navigator.canShare && navigator.canShare({ files: [file] })) {
      await navigator.share({ files: [file], title: name });
      return;
    }
  } catch (e) { if (e && e.name === "AbortError") return; }
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob); a.download = name;
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 5000);
  toast("已保存到下载目录：" + name);
}
function _stripAt(css) {
  let out = "", i = 0;
  while (i < css.length) {
    const at = css.indexOf("@", i);
    if (at < 0) { out += css.slice(i); break; }
    out += css.slice(i, at);
    const m = /^@(media|supports|keyframes|-webkit-keyframes|font-face)/.exec(css.slice(at));
    if (!m) { out += "@"; i = at + 1; continue; }
    let depth = 0, k = css.indexOf("{", at);
    for (; k < css.length; k++) {
      if (css[k] === "{") depth++;
      else if (css[k] === "}") { depth--; if (!depth) { k++; break; } }
    }
    i = k;
  }
  return out;
}
const SNAP_W = 720;
const SNAP_CSS = ".lbcard{width:720px !important;max-width:none !important;max-height:none !important;" +
  "overflow:visible !important;box-shadow:none !important;border-radius:12px !important}" +
  ".lbcard img{width:236px !important;height:340px !important;max-height:340px !important;" +
  "object-fit:cover !important;object-position:center top !important;border-radius:10px !important}" +
  ".lbinfo{gap:7px !important;font-size:14px !important}" +
  ".lbinfo h3{font-size:19px !important;line-height:1.4 !important}" +
  ".lbinfo .zh{font-size:14px !important}.lbinfo .au{font-size:12.5px !important}" +
  ".lbinfo .meta{font-size:12.5px !important}.lbprice{font-size:13px !important}";
async function _snapLbCard(d) {
  const card = document.querySelector(".lbcard");
  if (!card) return null;
  const btns = card.querySelector(".lbbtns");

  const clone = card.cloneNode(true);
  const cb = clone.querySelector(".lbbtns"); if (cb) cb.remove();
  const cimg = clone.querySelector("img");
  if (cimg) {
    const du = d.it.b ? await _coverDataURL(d.it.b) : "";
    if (du) {
      cimg.setAttribute("src", du);
    } else {
      const ph = document.createElement("div");
      ph.setAttribute("style", "width:236px;height:340px;flex:none;border-radius:10px;" +
        "background:linear-gradient(160deg,#efe9dd,#ddd2bf);display:flex;align-items:center;" +
        "justify-content:center;font-size:64px;font-weight:700;color:rgba(43,76,126,.26)");
      ph.textContent = (d.title || "?").slice(0, 1);
      cimg.replaceWith(ph);
    }
  }
  clone.style.cssText = "position:fixed;left:-99999px;top:0;width:" + SNAP_W + "px;" +
    "max-height:none!important;height:auto!important;overflow:visible!important";
  document.body.appendChild(clone);
  const H = Math.max(160, clone.offsetHeight);
  document.body.removeChild(clone);
  clone.style.cssText = "";

  const W = SNAP_W;
  const css = _stripAt([...document.querySelectorAll("style")].map(x => x.textContent).join("\n")) + SNAP_CSS;
  const xml = new XMLSerializer().serializeToString(clone);
  const svg = '<svg xmlns="http://www.w3.org/2000/svg" width="' + W + '" height="' + H + '">' +
    '<foreignObject x="0" y="0" width="' + W + '" height="' + H + '">' +
    '<div xmlns="http://www.w3.org/1999/xhtml" style="width:' + W + 'px">' +
    "<style><![CDATA[" + css.replace(/]]>/g, "]]]]><![CDATA[>") + "]]></style>" +
    xml + "</div></foreignObject></svg>";
  const im = new Image();
  await new Promise((res, rej) => {
    im.onload = res; im.onerror = rej;
    im.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(svg);
  });
  const DPR = 2;
  const cv = document.createElement("canvas");
  cv.width = W * DPR; cv.height = H * DPR;
  const c = cv.getContext("2d");
  c.fillStyle = "#ffffff"; c.fillRect(0, 0, cv.width, cv.height);
  c.drawImage(im, 0, 0, cv.width, cv.height);
  return await new Promise(r => cv.toBlob(r, "image/png"));
}
async function saveLb() {
  const d = LB_SAVE;
  if (!d) return;
  const btn = document.getElementById("lbsave");
  const old = btn.textContent;
  btn.disabled = true; btn.textContent = "生成中…";
  try {
    let blob = null;
    try { blob = await _snapLbCard(d); } catch (e) { blob = null; }
    if (!blob) blob = await _renderLbCard(d);
    const kind = (META.cz && META.cz[d.cd]) || (d.sec && d.sec.name) || "详情";
    const safe = (d.title + "（" + kind + "）").replace(/[\\/:*?"<>|]/g, "_").slice(0, 120) + ".png";
    await _saveBlob(blob, safe);
  } catch (e) {
    toast("生成失败：" + ((e && e.message) || e));
  } finally {
    btn.disabled = false; btn.textContent = old;
  }
}

function closeLb() { lb.classList.remove("on"); document.body.style.overflow = ""; }
document.getElementById("lbClose").onclick = closeLb;
lb.addEventListener("click", e => { if (e.target === lb) closeLb(); });
addEventListener("keydown", e => { if (e.key === "Escape") closeLb(); });

function toast(msg) {
  const t = document.getElementById("toast");
  t.textContent = msg; t.classList.add("on");
  clearTimeout(t._t); t._t = setTimeout(() => t.classList.remove("on"), 1800);
}
function copyText(s, msg) {
  const ok = () => toast(msg || "已复制");
  const bad = () => toast("复制失败，请长按书名手动选择");
  const fallback = () => {
    const ta = document.createElement("textarea");
    ta.value = s;
    ta.style.cssText = "position:fixed;left:-9999px;top:0;opacity:0";
    document.body.appendChild(ta);
    ta.focus(); ta.select();
    let done = false;
    try { done = document.execCommand("copy"); } catch (e) { done = false; }
    ta.remove();
    done ? ok() : bad();
  };
  if (navigator.clipboard && navigator.clipboard.writeText) {
    let settled = false;
    const guard = setTimeout(() => { if (!settled) { settled = true; fallback(); } }, 700);
    navigator.clipboard.writeText(s).then(() => {
      if (settled) return;
      settled = true; clearTimeout(guard); ok();
    }).catch(() => {
      if (settled) return;
      settled = true; clearTimeout(guard); fallback();
    });
  } else fallback();
}

/* 缩放档位 */
function applyScale() {
  const [w, name, fs] = SCALES[state.scale];
  document.documentElement.style.setProperty("--cw", w + "px");
  document.documentElement.style.setProperty("--tf", fs + "px");
  document.querySelectorAll("#scales button").forEach((b, i) => b.classList.toggle("on", i === state.scale));
}
function buildScaleBar() {
  const bar = document.getElementById("scalebar");
  const SCOPES = [["all", "全部"], ["dl", "打折中"], ["low", "史低"]];
  const SORTS = [["def", "默认"], ["score", "评分"], ["count", "人数"], ["bayes", "综合"], ["off", "折扣"]];
  const seg = (id, arr, cur, attr) => '<div class="seg" id="' + id + '">' +
    arr.map(o2 => '<button data-' + attr + '="' + o2[0] + '"' + (cur === o2[0] ? ' class="on"' : "") + ">" + o2[1] + "</button>").join("") +
    "</div>";
  bar.innerHTML =
    '<div class="tools">' +
      '<div class="trow"><span class="tl">范围</span>' + seg("scopeseg", SCOPES, state.scope, "v") +
        '<span class="tl">排序</span>' + seg("sortseg", SORTS, state.sort, "s") +
      "</div>" +
      '<details class="tmore" id="tdisp"' + (innerWidth > 760 ? " open" : "") + '><summary>显示设置</summary>' +
        '<div class="tgrid">' +
          '<div class="tf"><span>封面大小</span>' + seg("scales", SCALES.map((s2, i) => [String(i), s2[1]]), String(state.scale), "i") + "</div>" +
          '<div class="tf"><span>中文译名</span>' + seg("zhseg", [["0", "显示"], ["1", "隐藏"]], state.hideZh ? "1" : "0", "h") + "</div>" +
          '<div class="tf"><span>史低折扣</span>' + seg("lowseg", [["0", "隐藏"], ["1", "显示"]], state.showLow ? "1" : "0", "l") + "</div>" +
          '<div class="tf"><span>官网按钮</span>' + seg("goseg", [["0", "显示"], ["1", "隐藏"]], state.hideGo ? "1" : "0", "g") + "</div>" +
        "</div></details>" +
      '<div class="lgw">' +
        '<button class="lgb" id="bzb">公告</button>' +
        '<button class="lgb" id="lgb" aria-expanded="false">标签说明</button>' +
        '<div class="lgp" id="lgp" hidden>' +
          '<b>封面上的标签</b>' +
          '<div class="lgr"><i class="chip line">0元租赁</i><u>整本可免费租赁</u></div>' +
          '<div class="lgr"><i class="chip line">部分0元租赁</i><u>只有部分卷可免费租赁（如第 1、2 卷），其余卷正常收费</u></div>' +
          '<div class="lgr"><i class="chip ev">活动书</i><u>来自「限时折扣活动」</u></div>' +
          '<div class="lgr"><i class="chip new">新书</i><u>新书无链接，作者如有旧作官网链接指向作者主页。无主页指向对应活动分区搜索页。</u></div>' +
          '<div class="lgr"><i class="chip unk">书号不明</i><u>该书籍无法直接通过活动链接或搜索书名得到对应书号，于是仅提供作者主页链接/对应活动分区链接/活动跳转链接自行搜索。</u></div>' +
          '<div class="lgr"><i class="chip off">-30%</i><u>当前的折扣比例</u></div>' +
          '<div class="lgr"><i class="chip lowd">租赁史低 30%</i><u>已知历史最低租赁价对应的折扣</u></div>' +
          '<div class="lgr"><i class="chip lowd">收藏史低 30%</i><u>已知历史最低收藏价对应的折扣</u></div>' +
          
          '<b class="lgsub">售卖形式</b>' +
          '<div class="lgr"><i class="chip own">电子书</i><u>该书在这个分区以电子书出售（标签以分区为单位，不是官网类型）</u></div>' +
          '<div class="lgr"><i class="chip own">网漫</i><u>以网漫出售，按「话」计价：灯箱显示单话／全本</u></div>' +
          '<div class="lgr"><i class="chip alt">漫画</i><u>灰色＝该书在这个分区的售卖形式与分区原分类不同，鼠标悬停可看具体说明</u></div>' +
          '<b class="lgsub">说明</b>' +
          '<u>史低标签由「显示设置 → 史低折扣」控制开关；点击封面显示具体金额与来源（活动档案／历届活动记录）</u>' +
          '<u>限时 0 元租赁与限时折扣活动两个分区里的书一律为电子书</u>' +
        "</div></div></div>";

  function repaint(keepCap) {
    if (!keepCap) { state.cap = {}; SECTIONS.forEach(s2 => state.cap[s2.key] = PAGE); }
    const _sy = window.scrollY || document.documentElement.scrollTop || 0;
    const _my = mainEl.scrollTop || 0;
    paintMain(state.q); mainEl.dataset.painted = "1"; saveLater();
    document.getElementById("totalvis").textContent = (state.favOnly ? visibleFav().length : state.shownMain).toLocaleString();
    document.getElementById("viewname").textContent = state.favOnly ? "我的收藏" : (state.q.trim() ? "搜索「" + state.q + "」" : "全部");
    if (keepCap) requestAnimationFrame(() => {
      window.scrollTo(0, _sy);
      mainEl.scrollTop = _my;
    });
  }
  document.getElementById("scopeseg").addEventListener("click", e => {
    const b = e.target.closest("button");
    if (!b) return;
    state.scope = b.dataset.v;
    document.querySelectorAll("#scopeseg button").forEach(x => x.classList.toggle("on", x.dataset.v === state.scope));
    repaint();
  });
  document.getElementById("lowseg").addEventListener("click", e => {
    const b = e.target.closest("button");
    if (!b) return;
    state.showLow = b.dataset.l === "1";
    document.querySelectorAll("#lowseg button").forEach(x => x.classList.toggle("on", (x.dataset.l === "1") === state.showLow));
    repaint();
  });
  document.getElementById("scales").addEventListener("click", e => {
    const b = e.target.closest("button");
    if (!b) return;
    state.scale = +b.dataset.i;
    document.querySelectorAll("#scales button").forEach(x => x.classList.toggle("on", +x.dataset.i === state.scale));
    applyScale(); repaint();
  });
  document.getElementById("sortseg").addEventListener("click", e => {
    const b = e.target.closest("button");
    if (!b) return;
    state.sort = b.dataset.s;
    document.querySelectorAll("#sortseg button").forEach(x => x.classList.toggle("on", x.dataset.s === state.sort));
    repaint(true);
  });
  document.getElementById("zhseg").addEventListener("click", e => {
    const b = e.target.closest("button");
    if (!b) return;
    state.hideZh = b.dataset.h === "1";
    document.body.classList.toggle("nozh", state.hideZh);
    document.querySelectorAll("#zhseg button").forEach(x => x.classList.toggle("on", (x.dataset.h === "1") === state.hideZh));
    saveLater();
  });
  document.getElementById("goseg").addEventListener("click", e => {
    const b = e.target.closest("button");
    if (!b) return;
    state.hideGo = b.dataset.g === "1";
    document.body.classList.toggle("nogo", state.hideGo);
    document.querySelectorAll("#goseg button").forEach(x => x.classList.toggle("on", (x.dataset.g === "1") === state.hideGo));
    saveLater();
  });
}

/* 收藏导出图片 */
const PROXIES = [
  u => "https://wsrv.nl/?output=jpg&w=300&url=" + encodeURIComponent(u),
  u => "https://images.weserv.nl/?output=jpg&w=300&url=" + encodeURIComponent(u),
  u => "https://wsrv.nl/?output=webp&w=300&url=" + encodeURIComponent(u)
];
let proxyIdx = 0;                       // 记住哪个还活着，下次先用它
async function loadCover(u, ms) {
  const order = PROXIES.map((f, i) => [i, f]).slice(proxyIdx).concat(PROXIES.map((f, i) => [i, f]).slice(0, proxyIdx));
  for (const [i, mk] of order) {
    const im = await loadImg(mk(u), ms || 12000);
    if (im) { proxyIdx = i; return im; }
  }
  return null;
}
function loadImg(url, ms) {
  return new Promise(res => {
    const im = new Image();
    let done = false;
    const fin = v => { if (!done) { done = true; res(v); } };
    const t = setTimeout(() => fin(null), ms || 12000);
    im.crossOrigin = "anonymous";
    im.onload = () => { clearTimeout(t); fin(im); };
    im.onerror = () => { clearTimeout(t); fin(null); };
    im.src = url;
  });
}
function wrap(ctx, text, maxW, maxLines) {
  const out = []; let line = "";
  for (const ch of text) {
    const t = line + ch;
    if (ctx.measureText(t).width > maxW && line) { out.push(line); line = ch; if (out.length === maxLines) break; }
    else line = t;
  }
  if (out.length < maxLines && line) out.push(line);
  return out;
}
async function exportShare() {
  const keys = [...state.pick];
  if (!keys.length) return toast("先选中要分享的书");
  if (keys.length > 60) return toast("一次最多导出 60 册，可分几次来");
  toast("正在生成图片…");
  const items = keys.map(k => byKey[k]).filter(Boolean);
  const COLS = items.length <= 6 ? 2 : (items.length <= 12 ? 3 : 4);
  const TW = 232, TH = 329, GAP = 16, PAD = 28, TITLE_H = 52;
  const rows = Math.ceil(items.length / COLS);
  const W = PAD * 2 + COLS * TW + (COLS - 1) * GAP;
  const HEAD = 96, FOOT = 44;
  const H = HEAD + rows * (TH + TITLE_H + GAP) + FOOT;

  const cvs = document.createElement("canvas");
  cvs.width = W * 2; cvs.height = H * 2;
  const ctx = cvs.getContext("2d");
  ctx.scale(2, 2);
  ctx.fillStyle = "#f7f4ee"; ctx.fillRect(0, 0, W, H);

  const shareTitle = (state.expName || "").trim() || SHARE_TITLE_DEF;
  ctx.fillStyle = "#1e2733";
  ctx.font = "700 24px 'Microsoft YaHei','PingFang SC',sans-serif";
  ctx.fillText(wrap(ctx, shareTitle, W - PAD * 2, 1)[0] || SHARE_TITLE_DEF, PAD, 46);
  ctx.fillStyle = "#6a7686";
  ctx.font = "400 14px 'Microsoft YaHei','PingFang SC',sans-serif";
  ctx.fillText(items.length + " 册 · 2026 리디 메가 마크다운 · 中文译名仅供参考", PAD, 72);

  // 并行取图（走支持 CORS 的图片代理），单张 12s 超时
  const imgs = await Promise.all(items.map(x => x.it.b
    ? loadCover("https://img.ridicdn.net/cover/" + x.it.b + "/xlarge", 12000)
    : Promise.resolve(null)));

  for (let i = 0; i < items.length; i++) {
    const it = items[i].it;
    const cx = PAD + (i % COLS) * (TW + GAP);
    const cy = HEAD + Math.floor(i / COLS) * (TH + TITLE_H + GAP);
    ctx.fillStyle = "#e8e2d8";
    ctx.fillRect(cx, cy, TW, TH);
    const im = imgs[i];
    if (im) ctx.drawImage(im, cx, cy, TW, TH);
    else {
      ctx.fillStyle = "#8b96a4"; ctx.font = "400 13px sans-serif";
      ctx.fillText(it.b ? "封面加载失败" : "无封面", cx + 16, cy + 28);
    }
    ctx.fillStyle = "#1e2733";
    ctx.font = "600 14px 'Microsoft YaHei','PingFang SC',sans-serif";
    const lines = wrap(ctx, it.t, TW, 2);
    lines.forEach((l, j) => ctx.fillText(l, cx, cy + TH + 22 + j * 19));
    ctx.fillStyle = "#6a7686"; ctx.font = "400 12px sans-serif";
    ctx.fillText(wrap(ctx, it.a || "", TW, 1)[0] || "", cx, cy + TH + 22 + lines.length * 19 + 2);
  }
  ctx.fillStyle = "#8b96a4"; ctx.font = "400 12px sans-serif";
  ctx.fillText("非官方粉丝整理 · 不涉及盈利 · 作品与封面版权归原权利人", PAD, H - 16);

  const blob = await new Promise(r => cvs.toBlob(r, "image/png"));
  if (!blob) return toast("生成失败，请重试");
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  const d = new Date(), p = n => String(n).padStart(2, "0");
  const safe = ((state.expName || "").trim() || "ridi-fav").replace(/[\\/:*?"<>|\s]+/g, "-").slice(0, 40);
  a.download = safe + "-" + d.getFullYear() + p(d.getMonth() + 1) + p(d.getDate()) + ".png";
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 4000);
  toast("已导出 " + items.length + " 册");
}

window.__exportShare = exportShare;

/* 搜索 / 目录开关 / 跳跃 */
let qt = 0;
document.getElementById("q").addEventListener("input", e => {
  if (state.favOnly) { state.favOnly = false; state.pick.clear(); }
  clearTimeout(qt);
  qt = setTimeout(() => { state.q = e.target.value.trim(); apply(true); saveLater(); }, 160);
});
function setToc(closed) {
  state.tocClosed = closed;
  document.body.classList.toggle("toc-closed", closed);
  saveLater();
}
document.getElementById("tocToggle").onclick = () => {
  if (innerWidth <= 1000) document.body.classList.toggle("toc-open");
  else setToc(!state.tocClosed);
};
document.getElementById("ov").onclick = () => document.body.classList.remove("toc-open");

const jump = document.getElementById("jump");
addEventListener("scroll", () => { jump.classList.toggle("show", window.scrollY > 500); }, { passive: true });
document.getElementById("top").onclick = () => scrollTo({ top: 0, behavior: "smooth" });
document.getElementById("bot").onclick = () => scrollTo({ top: document.body.scrollHeight, behavior: "smooth" });

function fitHeader() {
  document.documentElement.style.setProperty("--hh", document.querySelector("header").offsetHeight + "px");
}
addEventListener("resize", fitHeader);

/* 书单名自定义 */
const DEFAULT_TITLE = "RIDI 2026 年度大降价 · 全分类作品图录";
const SHARE_TITLE_DEF = "我的 RIDI 年度大降价书单";
function applyTitle() {
  const el = document.getElementById("sitetitle");
  if (el) el.textContent = DEFAULT_TITLE;
  document.title = DEFAULT_TITLE;
}

/* 数据备份 */
const bkexp = document.getElementById("bkexp");
if (bkexp) bkexp.onclick = () => {
  const blob = new Blob([JSON.stringify(store, null, 1)], { type: "application/json" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  const d = new Date(), p = n => String(n).padStart(2, "0");
  a.download = "ridi-backup-" + d.getFullYear() + p(d.getMonth() + 1) + p(d.getDate()) + ".json";
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 3000);
  toast("已导出备份，换浏览器时可用「导入数据」还原");
};
const bkimp = document.getElementById("bkimp");
if (bkimp) bkimp.onclick = () => {
  const inp = document.createElement("input");
  inp.type = "file"; inp.accept = ".json,application/json";
  inp.onchange = () => {
    const f = inp.files && inp.files[0];
    if (!f) return;
    const fr = new FileReader();
    fr.onload = () => {
      try {
        const d = JSON.parse(String(fr.result));
        if (!d || typeof d !== "object" || !d.fav) throw new Error("bad");
        localStorage.setItem(LS, JSON.stringify(d));
        toast("已导入，正在刷新");
        setTimeout(() => location.reload(), 600);
      } catch (e) { toast("文件格式不对，需要本站导出的备份文件"); }
    };
    fr.readAsText(f);
  };
  inp.click();
};

/* 收藏归类菜单 */
const gmenu = document.createElement("div");
gmenu.id = "gmenu";
document.body.appendChild(gmenu);
function closeGMenu() { gmenu.classList.remove("on"); gmenu.onclick = null; }
function openGMenu(anchor, k) {
  const gs = groupsOf();
  let h = '<button data-g="">未分类</button>';
  gs.forEach(g => { h += '<button data-g="' + esc(g.id) + '">' + esc(g.name) + "</button>"; });
  h += '<div class="sep"></div><button data-new="1">＋ 新建分类并移入…</button>';
  gmenu.innerHTML = h;
  gmenu.classList.add("on");
  const r = anchor.getBoundingClientRect();
  const gw = gmenu.offsetWidth, gh = gmenu.offsetHeight;
  let top = r.bottom + 6, left = r.left;
  if (top + gh > innerHeight - 8) top = Math.max(8, r.top - gh - 6);
  if (left + gw > innerWidth - 8) left = Math.max(8, innerWidth - gw - 8);
  gmenu.style.top = top + "px"; gmenu.style.left = left + "px";
  gmenu.onclick = ev => {
    const b = ev.target.closest("button");
    if (!b) return;
    if (b.dataset.new) {
      const name = prompt("新建收藏分类的名称：", "");
      if (!name || !name.trim()) { closeGMenu(); return; }
      const id = "g" + Date.now().toString(36);
      const gname = name.trim();
      commitShared(fresh => {
        fresh.fav[k] = fresh.fav[k] || { k: k };
        fresh.groups.push({ id: id, name: gname });
        fresh.fav[k].g = id;
      });
      closeGMenu();
      toast("已归类：" + gname);
      return;
    }
    let gname = "";
    commitShared(fresh => {
      fresh.fav[k] = fresh.fav[k] || { k: k };
      if (b.dataset.g) {
        fresh.fav[k].g = b.dataset.g;
        const gg = fresh.groups.find(g => g.id === b.dataset.g);
        gname = gg ? gg.name : "";
      } else {
        delete fresh.fav[k].g;
      }
    });
    closeGMenu();
    toast("已归类：" + (gname || "未分类"));
  };
}
document.addEventListener("click", e => {
  const mv = e.target.closest(".mv");
  if (mv) { e.preventDefault(); openGMenu(mv, mv.dataset.fk || favKeyOf(mv.dataset.k)); return; }
  if (!e.target.closest("#gmenu")) closeGMenu();
});

buildToc();
buildScaleBar();
document.addEventListener("click", function (e) {
  const bb = e.target.closest ? e.target.closest("#lgb") : null;
  const pn = document.getElementById("lgp");
  if (bb && pn) {
    pn.hidden = !pn.hidden;
    bb.setAttribute("aria-expanded", pn.hidden ? "false" : "true");
    e.stopPropagation();
    return;
  }
  if (pn && !pn.hidden && !(e.target.closest && e.target.closest(".lgw"))) {
    pn.hidden = true;
    const b2 = document.getElementById("lgb");
    if (b2) b2.setAttribute("aria-expanded", "false");
  }
});
applyScale();
applyTitle();
if (state.hideZh) document.body.classList.add("nozh");
{ const bb = document.getElementById("boot"); if (bb) { bb.classList.add("gone"); setTimeout(() => bb.remove(), 300); } }
if (state.hideGo) document.body.classList.add("nogo");
if (state.tocClosed) document.body.classList.add("toc-closed");
document.getElementById("q").value = state.q;
apply();
fitHeader();

if (store.pos && (store.pos.k || store.pos.y > 0)) {
  const wantK = store.pos.k || "", targetY = store.pos.y || 0;
  const hh = () => (document.querySelector("header") || { offsetHeight: 60 }).offsetHeight + 8;
  let bump = 0;
  const settle = () => {
    if (wantK) {
      const el = document.querySelector('#main .card[data-k="' + CSS.escape(wantK) + '"]');
      if (el) {
        const delta = el.getBoundingClientRect().top - hh();
        if (Math.abs(delta) > 20 && bump < 8) { bump++; window.scrollBy(0, delta); setTimeout(settle, 130); return; }
        if (scrollY > 600) toast("已回到上次浏览的位置");
        return;
      }
      if (bump < 8) {
        bump++;
        for (const kk in state.cap) state.cap[kk] += 400;
        apply();
        setTimeout(settle, 160);
        return;
      }
    }
    if (targetY > 0) {
      const delta = targetY - scrollY;
      if (Math.abs(delta) > 20 && bump < 8) { bump++; window.scrollBy(0, delta); setTimeout(settle, 130); return; }
      if (targetY > 600) toast("已回到上次浏览的位置");
    }
  };
  setTimeout(settle, 120);
}
</script>
</body>
</html>
"""

def _bz_ver(t):
    """开屏版本号：只看动画 CSS/HTML/JS 三段内容，未更新不重播。"""
    parts = []
    for a, b in [("/* BZ_ANIM_START */", "/* BZ_ANIM_END */"),
                 ("<!-- BZ_HTML_START -->", "<!-- BZ_HTML_END -->"),
                 ("/* BZ_JS_START */", "/* BZ_JS_END */")]:
        i = t.index(a)
        j = t.index(b, i) + len(b)
        parts.append(t[i:j])
    return hashlib.sha1("\n".join(parts).encode("utf-8")).hexdigest()[:12]

out = TPL.replace("__BZ_VER__", _bz_ver(TPL)).replace("__DATA__", DATA).replace("__RENTF__", json.dumps(RENTF, ensure_ascii=False, separators=(",", ":"))).replace("__META__", META).replace("__BUILD_STAMP__", STAMP)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, "w", encoding="utf-8").write(out)
print("saved", OUT, round(os.path.getsize(OUT) / 1048576, 2), "MB")
