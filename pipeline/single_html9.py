# -*- coding: utf-8 -*-
"""单文件 HTML 生成器 v4
新增：活动名/日期/文字链接、暖白主题+更大字号、封面点击放大预览、可折叠目录、
      封面尺寸四档、收藏选择导出图片、封面补全数据合并。
"""
import json, os, re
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
/* ===== 开屏动画（burst） ===== */
#bz{position:fixed;inset:0;z-index:99999;display:none;cursor:pointer;overscroll-behavior:contain}
#bz.on{display:grid}
#bz .bzs{position:relative;display:grid;place-items:center;min-height:100%;padding:6vmin 4vmin;overflow:hidden;
  background:radial-gradient(70% 60% at 50% 42%,#fffdf0 0%,#fff6cc 55%,#ffeeb4 100%);
  animation:bzIn .28s ease-out both}
#bz.out .bzs{animation:bzOut .3s ease-in both}
@keyframes bzIn{from{opacity:0;transform:scale(.96)}to{opacity:1;transform:none}}
@keyframes bzOut{to{opacity:0;transform:scale(1.04)}}
#bz .bzrays{position:absolute;left:50%;top:44%;width:180vmax;height:180vmax;translate:-50% -50%;pointer-events:none;
  background:repeating-conic-gradient(from 0deg,rgba(255,214,0,.30) 0deg 2.4deg,rgba(255,214,0,0) 2.4deg 7deg);
  mask-image:radial-gradient(circle,#000 10%,rgba(0,0,0,.45) 38%,transparent 66%);
  -webkit-mask-image:radial-gradient(circle,#000 10%,rgba(0,0,0,.45) 38%,transparent 66%);
  animation:bzSpin 70s linear infinite}
@keyframes bzSpin{to{transform:rotate(1turn)}}
#bz .bzfw{position:absolute;inset:8% 5% 10% 5%;filter:drop-shadow(0 14px 26px rgba(232,16,43,.22));
  animation:bzLife 9s cubic-bezier(.36,.07,.19,.97) infinite;will-change:transform}
#bz .bzf{position:absolute;inset:0;background:#e8102b}
#bz .bzfi{position:absolute;inset:0;background:#ffd400;transform:scale(.9)}
#bz .bzfi::after{content:"";position:absolute;inset:0;
  background:radial-gradient(60% 55% at 50% 45%,#fff0a0 0%,rgba(255,240,160,0) 70%)}
@keyframes bzLife{
  0%,100%{transform:scale(1) translate(0,0) rotate(0)}
  38%{transform:scale(1.012) translate(0,-.35%) rotate(0)}
  85.6%{transform:scale(1.018)}
  86.6%{transform:scale(1.02) translate(-.7%,.45%) rotate(-.7deg)}
  88%{transform:scale(1.02) translate(.9%,-.5%) rotate(.8deg)}
  89.4%{transform:scale(1.018) translate(-.45%,.6%) rotate(-.3deg)}
  91%,100%{transform:scale(1) translate(0,0) rotate(0)}}
#bz .bzw{position:relative;z-index:3;display:flex;flex-direction:column;align-items:center;text-align:center;
  font-weight:900;line-height:1.2;font-size:clamp(2.2rem,13vw,11rem);
  animation:bzPulse 4.2s ease-in-out infinite;
  filter:drop-shadow(0 0 .016em #fff) drop-shadow(0 0 .045em #fff) drop-shadow(0 .022em .016em rgba(20,20,20,.5))}
@keyframes bzPulse{0%,100%{transform:scale(1) rotate(0)}50%{transform:scale(1.028) rotate(-.5deg)}}
#bz .bzw>span{display:flex;flex-wrap:wrap;justify-content:center;align-items:baseline;gap:0 .10em;width:100%}
#bz .bzw .w{display:inline-block;white-space:nowrap;font-style:normal}
#bz .bzch{display:inline-block;color:transparent;
  background-image:linear-gradient(100deg,#ff1f6b 0%,#ff8a00 14%,#ffe500 28%,#6dff3a 42%,#00e8ff 56%,#8a6bff 70%,#ff38cc 84%,#ff1f6b 100%);
  background-size:200% 100%;-webkit-background-clip:text;background-clip:text;
  -webkit-text-stroke:.022em #141414;paint-order:stroke fill;
  transform:rotate(var(--r,0deg)) translateY(var(--y,0));
  animation:bzFlow 2.4s linear infinite;animation-delay:var(--d,0s)}
@keyframes bzFlow{to{background-position:200% 50%}}
#bz .bzhint{position:absolute;left:0;right:0;bottom:max(14px,env(safe-area-inset-bottom));text-align:center;
  font:600 12.5px/1.4 "Microsoft YaHei","PingFang SC",sans-serif;color:#8a3b00;opacity:.72;z-index:4;letter-spacing:.02em}
@media (max-width:560px){#bz .bzfw{inset:8% 3% 10% 3%}#bz .bzw{font-size:clamp(1.4rem,10vw,3.2rem);padding:0;width:100%;max-width:100%}#bz .bzw>span{max-width:100%}#bz .bzhint{font-size:13px}}
@media (prefers-reduced-motion:reduce){#bz .bzrays,#bz .bzfw,#bz .bzw,#bz .bzch{animation:none!important}}
</style>
</head>
<body>
<div id="bz" role="dialog" aria-label="公告"><div class="bzs"><div class="bzrays"></div><div class="bzfw"><div class="bzf" id="bzf"></div><div class="bzfi" id="bzfi"></div></div><div class="bzw"><span class="bwl"><i class="w">大促</i><i class="w">第三批</i></span><span class="bwl"><i class="w">书目</i><i class="w">工事中</i></span></div><div class="bzhint">点一下任意处关闭</div></div></div>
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

(function(){
  var bz=document.getElementById('bz'); if(!bz) return;
  var f=document.getElementById('bzf'), fi=document.getElementById('bzfi');
  if(f&&fi){
    var N=30,cx=50,cy=50,pts=[];
    for(var i=0;i<N*2;i++){var r=(i%2===0)?50:43,a=-Math.PI/2+(Math.PI*i)/N;
      pts.push((cx+r*Math.cos(a)).toFixed(2)+'% '+(cy+r*Math.sin(a)).toFixed(2)+'%');}
    var sh='polygon('+pts.join(',')+')'; f.style.clipPath=sh; fi.style.clipPath=sh;
  }
  var A=[-4,3,-2.5,4,-3.5,2,-1.6,3.2,-3,2.6], Y=[2,-3,1.4,-2,3,-1.2,2.4,-2.6,1.6,-3.4], base=0;
  [].forEach.call(bz.querySelectorAll('.bzw .w'),function(el){
    var t=(el.textContent||'').trim(); el.textContent='';
    for(var i=0;i<t.length;i++){
      var c=document.createElement('span'); c.className='bzch'; c.textContent=t.charAt(i);
      var k=base+i;
      c.style.setProperty('--r',A[k%A.length]+'deg');
      c.style.setProperty('--y',Y[k%Y.length]+'%');
      c.style.setProperty('--d','-'+(k*0.17).toFixed(2)+'s');
      el.appendChild(c);
    }
    base+=3;
  });
  var KEY='rd_bz_seen_v3';
  function show(){ bz.classList.remove('out'); bz.classList.add('on'); document.body.style.overflow='hidden'; }
  function hide(){
    bz.classList.add('out'); document.body.style.overflow='';
    setTimeout(function(){ bz.classList.remove('on','out'); },320);
    try{ localStorage.setItem(KEY,'1'); }catch(e){}
  }
  bz.addEventListener('click',hide);
  document.addEventListener('keydown',function(e){
    if(e.key==='Escape'&&bz.classList.contains('on')) hide();
  });
  document.addEventListener('click',function(e){
    var t=e.target&&e.target.closest?e.target.closest('#bzb'):null;
    if(t){ e.preventDefault(); e.stopPropagation(); show(); }
  },true);
  var first=false; try{ first=!localStorage.getItem(KEY); }catch(e){ first=true; }
  if(first) show();
})();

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
  if (!d || typeof d !== "object") d = {};
  if (!d.fav || typeof d.fav !== "object") d.fav = {};
  if (!Object.keys(d.fav).length) {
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
    store.fav = state.fav;
    store.groups = store.groups || [];
    store.ui = store.ui || {};
    store.ui.hideZh = state.hideZh;
  store.ui.hideGo = state.hideGo;
  store.ui.expName = state.expName || "";
  store.ui.sort = state.sort;
  store.ui.scope = state.scope;
  store.ui.showLow = state.showLow; store.ui.sv = 2;
    store.pos = { y: Math.round(window.scrollY), k: state.favOnly ? "" : firstVisibleKey(),
                  q: state.q, sel: [...state.sel], cap: state.cap,
                  scale: state.scale, tocClosed: state.tocClosed, hideZh: state.hideZh, v: 5 };
    store.v = 5;
    localStorage.setItem(LS, JSON.stringify(store));
  } catch (e) {}
}
function saveLater() { clearTimeout(saveT); saveT = setTimeout(saveNow, 350); }
addEventListener("scroll", saveLater, { passive: true });
addEventListener("beforeunload", saveNow);
addEventListener("pagehide", saveNow);
document.addEventListener("visibilitychange", () => { if (document.hidden) saveNow(); });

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
    groupsOf().push({ id: id, name: name.trim() });
    state.fg = id; saveNow(); apply();
  };
  if (g("gRen")) g("gRen").onclick = () => {
    const grp = groupsOf().find(x => x.id === state.fg); if (!grp) return;
    const name = prompt("重命名分类：", grp.name);
    if (!name || !name.trim()) return;
    grp.name = name.trim(); saveNow(); apply();
  };
  if (g("gDel")) g("gDel").onclick = () => {
    const grp = groupsOf().find(x => x.id === state.fg); if (!grp) return;
    if (!confirm("删除分类「" + grp.name + "」？里面的书会回到「未分类」。")) return;
    store.groups = groupsOf().filter(x => x.id !== grp.id);
    Object.keys(state.fav).forEach(k => { if (state.fav[k] && state.fav[k].g === grp.id) delete state.fav[k].g; });
    state.fg = ""; saveNow(); apply();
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
  if (state.fav[k]) delete state.fav[k];
  else {
    const it = byKey[k] && byKey[k].it;
    state.fav[k] = it ? { k: k, t: it.t, z: it.z, a: it.a } : { k: k };
  }
  if (state.favOnly) apply();
  else {
    document.querySelectorAll('.fav[data-fk="' + CSS.escape(k) + '"]').forEach(x => {
      const on = !!state.fav[k];
      x.classList.toggle("on", on); x.textContent = on ? "♥" : "♡";
    });
    document.getElementById("favcnt").textContent = Object.keys(state.fav).length;
  }
  saveNow();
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
    state.fav[k] = state.fav[k] || { k: k };
    if (b.dataset.new) {
      const name = prompt("新建收藏分类的名称：", "");
      if (!name || !name.trim()) { closeGMenu(); return; }
      const id = "g" + Date.now().toString(36);
      groupsOf().push({ id: id, name: name.trim() });
      state.fav[k].g = id;
    } else if (b.dataset.g) {
      state.fav[k].g = b.dataset.g;
    } else {
      delete state.fav[k].g;
    }
    closeGMenu(); saveNow(); apply();
    toast("已归类：" + (state.fav[k].g ? (groupsOf().find(g => g.id === state.fav[k].g) || {}).name : "未分类"));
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

out = TPL.replace("__DATA__", DATA).replace("__RENTF__", json.dumps(RENTF, ensure_ascii=False, separators=(",", ":"))).replace("__META__", META).replace("__BUILD_STAMP__", STAMP)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, "w", encoding="utf-8").write(out)
print("saved", OUT, round(os.path.getsize(OUT) / 1048576, 2), "MB")
