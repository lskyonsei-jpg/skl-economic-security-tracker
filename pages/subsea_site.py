"""해저케이블 패널(subseacables.html) 한 쪽. 틀은 publish_site.page().

다섯 그림: 전 세계 구조도 → 중국의 연결 변화 → 통신 수요와 용량 → 지리적 거리와 용량 → 주요 시점. 계산은 subsea_panel_prep.py 가 만든 JSON 이고 여기서는 그리기만 한다.
화면 글은 번호와 제목, 그림 안의 이름뿐이다(부제목과 설명을 두지 않는다). 산식과 한계는 코드북 {#subsea}.
2026-12-23: 미-중, 영-미, 그림, 그림 2 네 쪽을 이 한 쪽으로 합쳤다.
"""
from __future__ import annotations

import html
import json
import math
import re
from collections import Counter
from datetime import date
from itertools import combinations
from pathlib import Path

import figure

HERE = Path(__file__).resolve().parents[1]   # 저장소 루트
SEED = HERE / "data" / "seed" / "subsea" / "subsea_panel_20261223.json"
EVENTS = HERE / "data" / "seed" / "subsea" / "subsea_figs_20261221.json"

TITLE = "Subsea Cables"
BLUE, RED, BOTH = "var(--fig-us)", "var(--fig-cn)", "var(--ink)"   # 미국, 중국, 직접 연결(무채색)
INK, INK2, MARK, LINE, DIM = "var(--ink)", "var(--ink-2)", "var(--mark)", "var(--line)", "var(--line-strong)"   # 값은 site.css 의 .paper
EN = {"USA": "United States", "CHN": "China", "JPN": "Japan", "KOR": "South Korea", "TWN": "Taiwan", "PHL": "Philippines", "SGP": "Singapore", "IDN": "Indonesia",
      "MYS": "Malaysia", "VNM": "Vietnam", "THA": "Thailand", "AUS": "Australia", "BRN": "Brunei", "GBR": "UK", "FRA": "France", "DEU": "Germany",
      "IND": "India", "BRA": "Brazil", "ITA": "Italy", "EGY": "Egypt", "COL": "Colombia", "CAN": "Canada", "MEX": "Mexico", "ESP": "Spain",
      "NZL": "New Zealand", "ZAF": "South Africa", "ARE": "UAE", "PAN": "Panama", "SAU": "Saudi Arabia"}

# 산점도에서만 더 적는 나라(1번 구조도의 이름은 EN 만 쓴다)
EN2 = EN | {"RUS": "Russia", "TUR": "Türkiye", "NLD": "Netherlands", "POL": "Poland", "BEL": "Belgium", "ARG": "Argentina", "IRL": "Ireland", "SWE": "Sweden", "ISR": "Israel",
            "NOR": "Norway", "DNK": "Denmark", "CHL": "Chile", "PER": "Peru", "PAK": "Pakistan", "HKG": "Hong Kong"}

EN3 = EN2 | {"GRC": "Greece", "QAT": "Qatar", "OMN": "Oman", "YEM": "Yemen", "DJI": "Djibouti", "KHM": "Cambodia", "MMR": "Myanmar"}   # 1-2번에서 중국의 연결국에 적는 이름

NAMES: dict = {}   # 도구설명용 나라 이름

STYLE = """<style>
.fig-body svg { display: block; width: 100%; height: auto; }
.fig-body svg text { font-family: var(--font); font-size: 24px; fill: var(--ink-2); }
.fig-body svg text.k { fill: var(--ink); }
.fig-body svg text.m { fill: var(--muted); }
.fig-body svg text.y { font-size: 28px; fill: var(--ink); font-weight: 500; }
.fig-body svg a:hover text { fill: var(--ink); text-decoration: underline; }
.sx-lg { display: flex; flex-wrap: wrap; gap: 4px 24px; margin: 0 0 10px; color: var(--ink-2); }
.sx-lg i { display: inline-block; width: 11px; height: 11px; border-radius: 50%; margin-right: 8px; }
.sx-lg i.o { background: none !important; border: 1.5px dashed var(--ink-2); }
body:not(.ln) .sx-lg, body:not(.ln) .sx-lg * { font-size: 13pt !important; }
.sx-b { display: inline-flex; gap: 24px; margin: 6px 0 22px; }
.sx-b button { padding: 2px 0 4px; border: 0; border-bottom: 2px solid transparent; background: none; color: var(--muted); font: inherit; cursor: pointer; }
.sx-b button[aria-pressed="true"] { color: var(--title); border-color: var(--title); }
body:not(.ln) .sx-b button { font-size: 15pt !important; }
.sx-lg i.h { border: 1.5px solid var(--mark); }
.sx-lg i.x { width: auto; height: auto; color: var(--fig-cn); font-style: normal; font-weight: 700; }
.sx-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 28px; }
.sx-p { margin: 0 0 14px; color: var(--ink); }
body:not(.ln) .sx-p { font-size: 15pt !important; }
@media (max-width: 760px) { .sx-f { overflow-x: auto; } .sx-f svg { width: 900px; } .sx-2 { grid-template-columns: 1fr; } }
</style>"""


def esc(s) -> str:
    return html.escape(str(s))


def text(x, y, s, cls="", anchor="start", extra="") -> str:
    return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}"{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}{extra}>{esc(s)}</text>'


def svg(w: int, h: int, label: str, inner: str) -> str:
    return f'<div class="sx-f"><svg viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">{inner}</svg></div>'


def legend(*items) -> str:
    mark = lambda c: '<i class="o"></i>' if c is None else '<i class="h"></i>' if c == "h" else '<i class="x">×</i>' if c == "x" else f'<i style="background:{c}"></i>'
    return '<div class="sx-lg">' + "".join(f"<span>{mark(c)}{esc(t)}</span>" for c, t in items) + "</div>"


SRC = {"map": "TeleGeography (CC BY-NC-SA 3.0)", "cap": "published design capacity of each cable", "gdp": "IMF", "trade": "BaTIS", "wb": "World Bank"}


def write_csvs(out: Path, R: dict) -> dict:
    """그림마다 내려받을 CSV. 화면에 그린 값만 담는다."""
    nm, put, cables = lambda n: NAMES.get(n, n), figure.write_csv, R["world"]["cables"]
    rel = lambda keys: [[me, axis, n, nm(n), *R["rel"][k]["pts"][n]] for me, axis, k in keys for n in sorted(R["rel"][k]["pts"])]
    head = ["country", "x_variable", "partner_iso3", "partner", "x_2018", "tbps_2018", "x_2025", "tbps_2025"]
    timing = [["cable", y, name, {"us": "United States", "cn": "China", "both": "Direct U.S.–China link"}[k], "planned" if plan else ""] for name, y, k, plan in R["timing"] if y >= 2017]
    timing += [["cancelled", d, name, "Direct U.S.–China link", ""] for name, d in CANCELLED] + [["policy", d, lab, {"us": "United States", "cn": "China"}[lane], url] for lane, d, lab, url in events()]
    return {"world": put(out, "subseacables_1.1_world", ["year", "countries"], [[y, "; ".join(map(nm, c))] for y, c in cables if 2001 <= y <= 2030]),
            "china": put(out, "subseacables_1.2_china", ["year", "countries"], [[y, "; ".join(map(nm, c))] for y, c in cables if 2010 <= y <= 2017 and "CHN" in c]),
            "demand": put(out, "subseacables_2_demand", head, rel([("USA", "gdp_bn_usd", "gdp_us"), ("CHN", "gdp_bn_usd", "gdp_cn"), ("USA", "digital_trade_mn_usd", "trade_us"), ("CHN", "digital_trade_mn_usd", "trade_cn")])),
            "distance": put(out, "subseacables_3_distance", head, rel([("USA", "km", "dist_us"), ("CHN", "km", "dist_cn")])),
            "timing": put(out, "subseacables_4_timing", ["type", "date", "name", "side", "note"], timing)}


# ---------------- 1 전체 망 ----------------
def fig_world(R: dict, periods: tuple, focus: str = "") -> str:
    """두 기간에 새로 개통한 케이블의 국가망을 나란히 둔다. 나라 자리와 원, 선의 척도는 두 그림이 같다. focus 를 주면 그 나라의 선만 색으로 두고 그 나라의 연결국부터 이름을 적는다."""
    w, W, H = R["world"], 690, 760
    P = {n: (x / 1400 * W, y) for n, (x, y) in R["layout"].items()}
    halo = ' stroke="var(--bg)" stroke-width="5" paint-order="stroke"'
    colour = {n: c for n, c in (("USA", BLUE), ("CHN", RED)) if focus in ("", n)}
    out = []
    top = max(0, int(min(P[n][1] for y, c in w["cables"] for n in c if any(a <= y <= b for a, b in periods))) - 16)   # 위쪽 빈자리만 잘라 내고 두 그림의 자리는 같게 둔다
    for a, b in periods:
        cs = [c for y, c in w["cables"] if a <= y <= b]
        deg, pair = Counter(n for c in cs for n in c), Counter(p for c in cs for p in combinations(sorted(c), 2))
        edges, dots, words, put, lead = [], [], [], [], []
        for (m, n), k in sorted(pair.items(), key=lambda e: (len(set(colour) & set(e[0])) == 1, e[1], e[0])):
            own = set(colour) & {m, n}
            c = colour[next(iter(own))] if len(own) == 1 else MARK
            (x1, y1), (x2, y2) = P[m], P[n]
            edges.append(f'<path d="M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}" stroke="{c}" stroke-width="{.2 + .5 * min(k, 9) + bool(focus and own):.1f}" opacity="{(.8 if focus else .6) if len(own) == 1 else .3}"/>')
        mate = {n for p in pair if focus in p for n in p} - {focus}
        order = sorted(deg, key=lambda n: (n not in colour, n not in mate, -deg[n], n))
        rad = {n: 2 + math.sqrt(deg[n]) * 1.9 for n in deg}
        for n in reversed(order):
            dots.append(f'<circle cx="{P[n][0]:.1f}" cy="{P[n][1]:.1f}" r="{rad[n]:.1f}" fill="{colour.get(n, MARK)}" stroke="var(--bg)" stroke-width="1.2"><title>{esc(NAMES.get(n, n))} {deg[n]} cables</title></circle>')
        for n in [n for n in order if n in (EN3 if focus else EN) and (not focus or n in mate or n == focus)][:40 if focus else 16]:   # 케이블이 많은 나라부터, 이름끼리 겹치지 않고 점을 가장 적게 가리는 자리에 적는다. 떨어지면 가는 선으로 잇는다
            half, (px, py), best = len(NAMES[n]) * 6.2 + 2, P[n], None
            for gap in (3, 16, 32, 50, 70):
                for k in range(24):
                    ux, uy = math.cos(k * math.pi / 12), math.sin(k * math.pi / 12)
                    x, y = px + ux * (rad[n] + gap + half), py + uy * (rad[n] + gap + 12)
                    if x - half < 2 or x + half > W - 2 or y - 12 < top + 2 or y + 12 > H - 2 or any(abs(q[0] - x) < q[2] + half + 3 and abs(q[1] - y) < 25 for q in put):
                        continue
                    ex, ey = min(max(px, x - half), x + half), min(max(py, y - 11), y + 11)
                    if any(abs(px + (ex - px) * t / 8 - q[0]) < q[2] and abs(py + (ey - py) * t / 8 - q[1]) < 12 for q in put for t in range(1, 9)):
                        continue
                    hide = sum((9 if m == n or m in colour else 5 if rad[m] > 6 else 2) for m in deg if abs(P[m][0] - x) < half + rad[m] and abs(P[m][1] - y) < 11 + rad[m])
                    cost = hide * 12 + gap + (0 if abs(ux) < .3 else 4)
                    if best is None or cost < best[0]:
                        best = (cost, x, y, ex, ey, gap)
            if best:
                _, x, y, ex, ey, gap = best
                put.append((x, y, half))
                words.append(text(x, y + 8, NAMES[n], "k", "middle", halo))
                if gap > 3:
                    lead.append(f'<path d="M{px:.1f} {py:.1f}L{ex:.1f} {ey:.1f}" stroke="{INK}" stroke-width="1"/>')
        out.append(f'<div><p class="sx-p">{a}–{b}, {f"{len(mate)} countries linked to {EN[focus]} by new cables" if focus else f"{len(cs)} new cables"}</p><svg viewBox="0 {top} {W} {H - top}" role="img" aria-label="Country network of subsea cables entering service in {a}–{b}">{"".join(edges + dots + lead + words)}</svg></div>')
    return f'<div class="sx-2">{"".join(out)}</div>'


def hero_net() -> tuple[str, str]:
    """첫 화면의 국가망: 그림 1-1 왼쪽에서 나라 이름만 뺀 것. (svg, 설명)"""
    R = json.loads(SEED.read_text(encoding="utf-8"))
    NAMES.update(R["world"]["names"] | EN3)
    a, b = 2001, 2018
    body = fig_world(R, ((a, b),))
    net = re.sub(r"<text.*?</text>", "", body[body.index("<svg"):body.index("</svg>") + 6], flags=re.S)
    n = sum(a <= y <= b for y, _ in R["world"]["cables"])
    return net.replace("<svg ", '<svg class="net" ', 1), f"Country network of {n} subsea cables entering service in {a}–{b}, TeleGeography"


# ---------------- 2 수요 ----------------
def scatter(rows: list, label: str, size: dict) -> str:
    """세로로 쌓은 산점도. 세로 = 설계 용량(Tbps, 로그, 0은 축 위), 빈 원 2018년, 찬 원 2025년. 이름은 GDP가 큰 나라부터 겹치지 않는 자리에만 적는다."""
    L, R, H = 92, 1360, 560
    ylo, yhi = math.log10(.03), math.log10(3000)
    halo = ' stroke="var(--bg)" stroke-width="5" paint-order="stroke"'
    out = []
    for i, row in enumerate(rows):
        t, pts = i * H + 40, row["pts"]
        lo, hi = row["range"]
        fx = math.log10 if row["log"] else float
        X = lambda v: L + 20 + (fx(v) - fx(lo)) / (fx(hi) - fx(lo)) * (R - L - 40)
        Y = lambda v: t + 400 - (math.log10(v) - ylo) / (yhi - ylo) * 370 if v else t + 432
        Z = Y(0)
        out.append(text(0, t - 12, row["title"], "y") + text(L, t + 16, "Design capacity at ready-for-service (Tbps)", "m"))
        for v, lab in ((.1, "0.1"), (1, "1"), (10, "10"), (100, "100"), (1000, "1,000")):
            out.append(f'<line x1="{L}" x2="{R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="{LINE}"/>' + text(L - 14, Y(v) + 7, lab, "m", "end"))
        out.append(f'<line x1="{L}" x2="{R}" y1="{Z}" y2="{Z}" stroke="{DIM}"/>' + text(L - 14, Z + 7, "0", "m", "end"))
        for v, lab in row["ticks"]:
            out.append(text(X(v), Z + 36, lab, "m", "middle"))
        out.append(text(R, Z + 68, row["unit"], "m", "end"))
        hot = ("USA", "CHN")
        order = sorted(pts, key=lambda n: (n not in hot, -pts[n][3], -pts[n][2]))
        lines, dots, words, boxes = [], [], [], []
        for n in reversed(order):
            x0, a, x1, b = pts[n]
            c, big = {"USA": BLUE, "CHN": RED}.get(n, MARK), n in hot
            if b and x0 and (x0, a) != (x1, b):
                lines.append(f'<line x1="{X(x0):.1f}" y1="{Y(a):.1f}" x2="{X(x1):.1f}" y2="{Y(b):.1f}" stroke="{c}" stroke-width="{3 if big else 1.4}" opacity="{1 if big else .5}"/>')
                dots.append(f'<circle cx="{X(x0):.1f}" cy="{Y(a):.1f}" r="{6 if big else 4}" fill="var(--bg)" stroke="{c}" stroke-width="1.8"/>')
                boxes.append((X(x0) - 5, Y(a) - 5, X(x0) + 5, Y(a) + 5))
            r = 10 if big else 6.5 if b else 4
            dots.append(f'<circle cx="{X(x1):.1f}" cy="{Y(b):.1f}" r="{r}" fill="{c}" opacity="{1 if b or big else .45}"><title>{esc(NAMES.get(n, n))} {b:,.1f} Tbps</title></circle>')
            boxes.append((X(x1) - r, Y(b) - r, X(x1) + r, Y(b) + r))
        near = [(1, 0, 0), (-1, 0, 0), (0, -1, 0), (0, 1, 0)] + [(a, b, g) for g in (22, 40, 58) for a, b in ((0, -1), (1, -1), (-1, -1), (1, 1), (-1, 1), (0, 1))]
        rank = sorted((n for n in pts if n in EN2), key=lambda n: (n not in hot, -size.get(n, 0)))
        for n in [n for n in rank if pts[n][3]] + [n for n in rank if not pts[n][3]][:9]:
            x, y, w, r = X(pts[n][2]), Y(pts[n][3]), len(EN2[n]) * 12.4, 10 if n in hot else 7
            for a, b, g in near:   # 바로 옆 네 자리가 막히면 조금 떨어진 자리에 적고 가는 선으로 잇는다
                bx, by = x + a * (r + 5 + g * .6), y + (7 if not b else -r - 6 - g if b < 0 else r + 23 + g)
                l = bx if a > 0 else bx - w if a < 0 else bx - w / 2
                box = (l - 3, by - 20, l + w + 3, by + 5)
                if l > L and l + w < 1398 and by < Z + 8 and by > t + 24 and not any(box[0] < q[2] and q[0] < box[2] and box[1] < q[3] and q[1] < box[3] for q in boxes):
                    boxes.append(box)
                    if g:
                        lines.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{bx:.1f}" y2="{by + 3 if b < 0 else by - 20:.1f}" stroke="{INK2}" stroke-width="1" opacity=".7"/>')
                    words.append(text(bx, by, EN2[n], "k", "start" if a > 0 else "end" if a < 0 else "middle", halo))
                    break
        out += lines + dots + words
    return svg(1400, len(rows) * H - 10, label, "".join(out))


def fig_demand(d: dict, key: str) -> str:
    """위 미국, 아래 중국. 단추로 가로축(GDP, 디지털 교역)을 두 그림에 함께 바꾼다."""
    axis = {"gdp": ("GDP", "Partner GDP (USD)", (.2, 40000), [(1, "1 bn"), (10, "10 bn"), (100, "100 bn"), (1000, "1 tn"), (10000, "10 tn")]),
            "trade": ("Digital trade", "Digital services trade with partner, exports plus imports (USD)", (1, 300000), [(1, "1 mn"), (10, "10 mn"), (100, "100 mn"), (1000, "1 bn"), (10000, "10 bn"), (100000, "100 bn")])}
    btn, fig = "", ""
    for i, (k, (name, unit, rng, ticks)) in enumerate(axis.items()):
        rows = [{"title": f"{who} and partners", "unit": unit, "pts": d[f"{k}_{me}"]["pts"], "log": True, "range": rng, "ticks": ticks} for who, me in (("United States", "us"), ("China", "cn")) if d[f"{k}_{me}"]["pts"]]
        btn += f'<button type="button" data-k="{k}" aria-pressed="{"false" if i else "true"}">{name}</button>'
        fig += f'<div data-k="{k}"{" hidden" if i else ""}>' + scatter(rows, f"{name} and subsea cable capacity by partner", d["size"]) + "</div>"
    return (f'<div id="demand"><div class="sx-b" role="group" aria-label="Horizontal axis">{btn}</div>{key}{fig}</div>'
            '<script>(function(r){var b=r.querySelectorAll("button");b.forEach(function(e){e.addEventListener("click",function(){'
            'b.forEach(function(o){o.setAttribute("aria-pressed",o===e)});r.querySelectorAll("div[data-k]").forEach(function(g){g.hidden=g.dataset.k!==e.dataset.k})})})})(document.getElementById("demand"));</script>')


# ---------------- 3 거리 ----------------
def fig_distance(d: dict) -> str:
    ticks = [(v, f"{v:,}") for v in range(0, 20001, 4000)]
    return scatter([{"title": f"{who} and partners", "unit": "Distance between capitals (km)", "pts": d[key]["pts"], "log": False, "range": (0, 20000), "ticks": ticks} for who, key in (("United States", "dist_us"), ("China", "dist_cn"))],
                   "Distance from the United States and China to partners and subsea cable capacity", d["size"])


# ---------------- 4 시점 ----------------
PICK = {("us", "2017-01-12"): "Last direct link approved (NCP)", ("us", "2020-06-17"): "Denial recommended for Hong Kong segment", ("us", "2020-08-05"): "Clean Cable", ("us", "2025-08-07"): "Presumptive disqualification rule",
        ("cn", "2017-10-17"): "PEACE memorandum of understanding", ("cn", "2021-12-12"): "14th Five-Year Digital Economy Plan"}
EXTRA = [("cn", "2026-11-17", "Next-gen network plan", "https://www.cac.gov.cn/2026-11/26/c_1797453575920530.htm")]
TARIFF = ("2018-07-06", "https://www.govinfo.gov/content/pkg/FR-2018-06-20/html/2018-13248.htm")


# 미국 신청이 철회된 미중 노선과 철회일(FCC 24-119 13쪽 각주 61, 14쪽)
CANCELLED = [("PLCN Hong Kong segment", "2020-08-27"), ("Bay to Bay Express", "2020-09-10"), ("HK-G", "2020-11-06"), ("HKA", "2021-03-09")]


def events() -> list:
    out = []
    for e in json.loads(EVENTS.read_text(encoding="utf-8"))["events"]:
        lab = PICK.get((e["lane"], e["date"]))
        if lab:
            out.append((e["lane"], e["date"], lab, e["links"][0]["u"]))
    assert len(out) == len(PICK), "사건 시드와 PICK 이 어긋난다"
    return out + EXTRA


def fig_time(cables: list) -> str:
    L, R, y0, y1, ax = 90, 1370, 2017, 2031, 370
    X = lambda t: L + (t - y0) / (y1 - y0) * (R - L)
    tt = lambda s: (lambda d: d.year + (d.timetuple().tm_yday - 1) / 365)(date.fromisoformat(s))
    halo = ' stroke="var(--bg)" stroke-width="7" paint-order="stroke"'
    line, dots, words = [f'<line x1="{L}" x2="{R}" y1="{ax}" y2="{ax}" stroke="{DIM}"/>'], [], []
    bottom = ax + 100 + 36 * 2
    for y in range(2017, 2031):
        words.append(text(X(y + .5), bottom + 56, y, "m", "middle"))
    xt = X(tt(TARIFF[0]))
    line.append(f'<line x1="{xt:.1f}" x2="{xt:.1f}" y1="42" y2="{bottom + 20}" stroke="{INK}" stroke-dasharray="3 6"/>')
    words.append(f'<a href="{TARIFF[1]}" target="_blank" rel="noopener">' + text(xt, 28, "2018.07 U.S.–China tariff war", "k", "middle") + "</a>")
    cnt: dict = {}
    for name, y, kind, plan in cables:
        if y < 2017:
            continue
        c = {"us": BLUE, "cn": RED, "both": BOTH}[kind]
        k = cnt[kind, y] = cnt.get((kind, y), 0) + 1
        yy = ax if kind == "both" else ax + (-1 if kind == "us" else 1) * (25 + (k - 1) * 21)
        style = f'fill="var(--bg)" stroke="{c}" stroke-width="2" stroke-dasharray="3 3"' if plan else f'fill="{c}" stroke="var(--bg)" stroke-width="2"'
        dots.append(f'<circle cx="{X(y + .5):.1f}" cy="{yy}" r="{11 if kind == "both" else 8}" {style}><title>{esc(name)} {y}</title></circle>')
    for i, (name, d) in enumerate(CANCELLED):   # 취소된 미중 직접 연결은 같은 축 위에 X로 놓는다. 2주 차이인 둘째만 한 칸 내린다
        x, yc, a = X(tt(d)), ax + 21 * (i == 1), 7
        dots.append(f'<path d="M{x - a:.1f} {yc - a}L{x + a:.1f} {yc + a}M{x - a:.1f} {yc + a}L{x + a:.1f} {yc - a}" stroke="{RED}" stroke-width="4" stroke-linecap="round"><title>{esc(name)} {d}</title></path>')
    # 이른 사건일수록 축에서 먼 단에 둔다. 글은 오른쪽으로만 뻗어 다른 사건의 세로선과 만나지 않는다.
    for lane, c, dr, base in (("us", BLUE, -1, ax - 204), ("cn", RED, 1, ax + 100)):
        evs = sorted((e for e in events() if e[0] == lane), key=lambda e: e[1], reverse=True)
        for t, (_, d, lab, url) in enumerate(evs):
            x, y = X(tt(d)), base + dr * t * 36
            line.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{y + (4 if dr < 0 else 4)}" y2="{ax}" stroke="{c}" opacity=".6"/>')
            words.append(f'<a href="{esc(url)}" target="_blank" rel="noopener">' + text(x + 8, y + 7, f"{d[:4]}.{d[5:7]} {lab}", "", "start", halo) + "</a>")
    words.append(text(0, ax - 18, "U.S.", "k") + text(0, ax + 32, "China", "k"))
    return svg(1400, bottom + 70, "Dates of cable service and policy events", "".join(line + words + dots))


def build(out: Path) -> list[dict]:
    if not SEED.is_file():
        return []
    R = json.loads(SEED.read_text(encoding="utf-8"))
    (out / "subseacables.json").write_text(json.dumps(R, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    y0, y1 = 2018, 2025
    NAMES.update(R["world"]["names"] | EN3)
    c = write_csvs(out, R)
    fig = lambda no, title, inner, src, key: figure.figure("figure" + no.replace("-", "."), f"Figure {no}", title, inner, source=", ".join(SRC[k] for k in src), asof=R["as_of"], code="subseacables", csv=c[key], paper=True)
    body = '<div class="wrap figures">' + (
        fig("1-1", "Global Subsea Cable Network", fig_world(R, ((2001, 2018), (2019, 2030))), ["map"], "world")
        + fig("1-2", "Changes in China’s Subsea Cable Connections", fig_world(R, ((2010, 2013), (2014, 2017)), "CHN"), ["map"], "china")
        + fig("2", "Communication Demand and Subsea Cable Capacity", fig_demand(R["rel"], legend(("h", y0), (MARK, y1))), ["map", "cap", "gdp", "trade"], "demand")
        + fig("3", "Geographic Distance and Subsea Cable Capacity", legend(("h", y0), (MARK, y1)) + fig_distance(R["rel"]), ["map", "cap", "wb"], "distance")
        + fig("4", "Timeline of U.S.–China Subsea Cables", legend((BOTH, "Direct U.S.–China link"), (None, "Planned"), ("x", "Cancelled")) + fig_time(R["timing"]), ["map"], "timing")) + "</div>"
    print(f"[subsea_site] 전 세계 {R['net']['nets']['all']['n']}건")
    return [{"file": "subseacables.html", "panel": "3", "title": f"{TITLE} · SKL", "hero": f'<h1>{TITLE}</h1>',
             "head": "\n" + STYLE, "body": body, "current": "subseacables.html", "asof": R["as_of"]}]
