"""해저케이블 패널(subsea.html) 한 쪽. 틀은 publish_site.page().

다섯 그림: 전 세계 구조도 → 태평양 구조도 → 통신 수요와 용량 → 주요 시점 → 직접 연결과 간접 연결. 계산은 subsea_panel_prep.py 가 만든 JSON 이고 여기서는 그리기만 한다(1번만 subsea_net.js 가 고른 기간에 맞춰 다시 센다).
화면 글은 번호와 제목, 그림 안의 이름뿐이다(부제목과 설명을 두지 않는다). 산식과 한계는 코드북 {#subsea}.
2026-12-23: 미-중, 영-미, 그림, 그림 2 네 쪽을 이 한 쪽으로 합쳤다.
"""
from __future__ import annotations

import html
import json
import math
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEED = HERE / "data" / "seed" / "subsea_panel_20261223.json"
EVENTS = HERE / "data" / "seed" / "subsea_figs_20261221.json"

TITLE = "해저케이블의 안보화"
BLUE, RED, BOTH = "#4f9bf5", "#e8604c", "#dfe5ee"   # 미국, 중국, 직접 연결(무채색)
INK, INK2, MUTED, LINE, DIM = "#f5f8fc", "#a9b3c2", "#7c8798", "#1b2331", "#3a4659"
KO = {"USA": "미국", "CHN": "중국", "JPN": "일본", "KOR": "한국", "TWN": "대만", "PHL": "필리핀", "SGP": "싱가포르", "IDN": "인도네시아",
      "MYS": "말레이시아", "VNM": "베트남", "THA": "태국", "AUS": "호주", "BRN": "브루나이", "GBR": "영국", "FRA": "프랑스", "DEU": "독일",
      "IND": "인도", "BRA": "브라질", "ITA": "이탈리아", "EGY": "이집트", "COL": "콜롬비아", "CAN": "캐나다", "MEX": "멕시코", "ESP": "스페인",
      "NZL": "뉴질랜드", "ZAF": "남아공", "ARE": "UAE", "PAN": "파나마", "SAU": "사우디"}

STYLE = """<style>
.sx { padding: 72px 0 0; }
.sx:last-of-type { padding-bottom: 40px; }
.sx-h { display: flex; align-items: baseline; gap: 18px; margin: 0 0 30px; padding-top: 20px; border-top: 1px solid var(--line-strong); }
.sx-h b { font-family: var(--mono); font-weight: 400; color: var(--muted); }
.sx svg { display: block; width: 100%; height: auto; }
.sx svg text { font-family: var(--font); font-size: 21px; fill: #a9b3c2; }
.sx svg text.k { fill: #f5f8fc; }
.sx svg text.m { fill: #7c8798; }
.sx svg text.y { font-size: 28px; fill: #f5f8fc; font-weight: 300; }
.sx svg text.n { font-size: 52px; fill: #f5f8fc; font-weight: 200; letter-spacing: -.03em; }
.sx svg a:hover text { fill: #fff; text-decoration: underline; }
.sx-lg { display: flex; flex-wrap: wrap; gap: 4px 24px; margin: 0 0 10px; color: var(--ink-2); }
.sx-lg i { display: inline-block; width: 11px; height: 11px; border-radius: 50%; margin-right: 8px; }
.sx-lg i.o { background: none !important; border: 1.5px dashed #a9b3c2; }
body:not(.ln) .sx-lg, body:not(.ln) .sx-lg *, body:not(.ln) .sx-n, body:not(.ln) .sx-n * { font-size: 13pt !important; }
.sx-lg i.h { border: 1.5px solid #8593aa; }
.sx-lg i.x { width: auto; height: auto; color: #e8604c; font-style: normal; font-weight: 700; }
.sx-n { margin: 16px 0 0; color: var(--muted); }
.sx-n a { color: inherit; }
.sx-n p { margin: 0 0 6px; }
.yr-h { margin: 0 0 14px; font-weight: 300; }
body:not(.ln) .sx .yr-h { font-size: 19pt !important; }
.yr { position: relative; height: 62px; margin: 0 14px 18px; }
.yr-t, .yr-f { position: absolute; top: 13px; height: 4px; border-radius: 2px; }
.yr-t { left: 0; right: 0; background: #3a4659; }
.yr-f { background: #dfe5ee; }
.yr input { position: absolute; left: -14px; top: 0; width: calc(100% + 28px); height: 30px; margin: 0; background: none; pointer-events: none; -webkit-appearance: none; appearance: none; z-index: 2; }
.yr input::-webkit-slider-runnable-track { height: 30px; background: none; }
.yr input::-moz-range-track { background: none; }
.yr input::-webkit-slider-thumb { -webkit-appearance: none; pointer-events: auto; width: 28px; height: 28px; margin-top: 1px; border-radius: 50%; border: 5px solid #05070a; background: #f5f8fc; cursor: grab; touch-action: none; }
.yr input::-moz-range-thumb { pointer-events: auto; box-sizing: border-box; width: 28px; height: 28px; border-radius: 50%; border: 5px solid #05070a; background: #f5f8fc; cursor: grab; }
.yr input:focus, .yr input:focus-visible { outline: none !important; box-shadow: none !important; }
.yr input:focus-visible::-webkit-slider-thumb { box-shadow: 0 0 0 2px #4f9bf5; }
.yr input:focus-visible::-moz-range-thumb { box-shadow: 0 0 0 2px #4f9bf5; }
.yr-l { position: absolute; top: 36px; left: 0; right: 0; }
.yr-l span { position: absolute; transform: translateX(-50%); color: var(--muted); }
@media (max-width: 760px) { .sx-f { overflow-x: auto; } .sx-f svg { width: 900px; } }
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


def section(no: int, title: str, body: str) -> str:
    return f'<section class="sx"><div class="wrap"><h2 class="sx-h"><b>{no}</b>{esc(title)}</h2>{body}</div></section>'


# ---------------- 1 전체 망 ----------------
def fig_world(R: dict) -> str:
    """전 세계 국가망과 군집. 기간 막대에 따라 subsea_net.js 가 브라우저에서 다시 센다. 위 그림의 나라 자리는 기간이 바뀌어도 그대로다."""
    w = R["world"]
    ids = sorted(R["layout"])
    ix = {n: i for i, n in enumerate(ids)}
    data = {"id": ids, "ko": [KO.get(n, "") for n in ids], "en": [w["names"][n] for n in ids], "xy": [R["layout"][n] for n in ids],
            "cables": [[y, [ix[n] for n in c]] for y, c in w["cables"]]}
    y0, y1 = min(y for y, _ in w["cables"]), max(y for y, _ in w["cables"])
    rng = lambda v, lab: f'<input type="range" min="{y0}" max="{y1}" step="1" value="{v}" aria-label="{lab}">'
    ticks = "".join(f'<span style="left:{(y - y0) / (y1 - y0) * 100:.2f}%">{y}</span>' for y in (y0, 2000, 2010, 2020, y1))
    return (f'<div id="world"><p class="yr-h"></p><div class="yr"><div class="yr-t"></div><div class="yr-f"></div>{rng(y0, "시작 연도")}{rng(y1, "끝 연도")}<div class="yr-l">{ticks}</div></div>'
            '<div class="sx-f"><svg viewBox="0 0 1400 760" role="img" aria-label="전 세계 해저케이블 국가망"></svg></div>'
            '<p class="yr-h">군집</p><div class="sx-f"><svg viewBox="0 -14 1400 668" role="img" aria-label="전 세계 해저케이블 군집"></svg></div></div>'
            f'<script>{(HERE / "subsea_net.js").read_text(encoding="utf-8")}\nsubseaDraw(document.getElementById("world"), {json.dumps(data, ensure_ascii=False, separators=(",", ":"))});</script>')


def fig_pacific(clu: dict) -> str:
    return svg(1400, 388, "태평양 12개국의 시기별 군집", text(0, 24, "2000~2018", "y") + camp(clu["p1"], 0, 20) + text(730, 24, "2019~2030", "y") + camp(clu["p3"], 730, 20))


def camp(c: dict, x0: float, y0: float) -> str:
    """군집마다 한 고리에 나라를 놓는다. 왼쪽은 언제나 미국이 속한 군집이다. 고리 안의 자리는 읽지 않는다."""
    order = ["CHN", "JPN", "USA", "AUS", "KOR", "TWN", "PHL", "VNM", "THA", "SGP", "MYS", "IDN"]
    XY, rings = {}, ""
    for i, g in enumerate(c["groups"]):
        us = "USA" in g
        cx, cy, r = x0 + (165 if us else 500), y0 + 178, 108
        rings += f'<circle cx="{cx}" cy="{cy}" r="{r + 50}" fill="{"#0d1828" if us else "#191316" if "CHN" in g else "#10151d"}"/>'
        lead = "USA" if us else "CHN" if "CHN" in g else g[0]
        ring = [lead] + [n for n in order if n in g and n != lead]
        if us and "CHN" in g:   # 두 나라가 한 고리에 있으면 이웃한 자리에 둔다
            ring = [lead, "CHN"] + [n for n in ring if n not in (lead, "CHN")]
        start = math.pi if us else 0.0   # 미국은 왼쪽 끝, 중국은 오른쪽 끝에서 시작
        for j, n in enumerate(ring):
            t = start + 2 * math.pi * j / len(ring)
            XY[n] = (cx + r * math.cos(t), cy + r * math.sin(t))
    where = {n: i for i, g in enumerate(c["groups"]) for n in g}
    lines = []
    for a, b, v in sorted(c["w"], key=lambda e: e[2]):
        both = {a, b} == {"USA", "CHN"}
        same = where[a] == where[b]
        col = "#8593aa" if same else "#4a5870"
        lines.append((both, f'<line x1="{XY[a][0]:.1f}" y1="{XY[a][1]:.1f}" x2="{XY[b][0]:.1f}" y2="{XY[b][1]:.1f}" stroke="{col}" stroke-width="{.6 + v * .75:.1f}" '
                            f'opacity="{.55 if same else .4}"><title>{esc(KO[a])}, {esc(KO[b])} {v:.0f}건</title></line>'))
    out = rings + "".join(q for _, q in sorted(lines, key=lambda q: q[0]))
    for n, (x, y) in XY.items():
        col = BLUE if n == "USA" else RED if n == "CHN" else "#c3cddc"
        out += (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{13 if n in ("USA", "CHN") else 8}" fill="{col}" stroke="#05070a" stroke-width="2"/>'
                + text(x, y - (20 if n in ("USA", "CHN") else 15), KO[n], "k", "middle", ' stroke="#05070a" stroke-width="5" paint-order="stroke"'))
    return out


# ---------------- 2 수요 ----------------
def fig_demand(d: dict) -> str:
    """가로 = 수요 대리변수, 세로 = 미국과 닿는 케이블의 설계 용량 합(Tbps). 둘 다 로그. 선은 첫해에서 끝해로의 이동이다."""
    W, L, T, B = 590, 92, 66, 600
    out = []
    ylo, yhi = math.log10(1.6), math.log10(1600)
    Y = lambda v: B - (math.log10(v) - ylo) / (yhi - ylo) * (B - T)
    halo = ' stroke="#05070a" stroke-width="5" paint-order="stroke"'
    for i, p in enumerate(d["panels"]):
        x0 = i * 740 + L
        lo, hi = (math.log10(v) for v in p["range"])
        X = lambda v: x0 + (math.log10(v) - lo) / (hi - lo) * (W - 30)
        out.append(text(x0 - L, 28, p["title"], "y"))
        for v in (10, 100, 1000):
            out.append(f'<line x1="{x0}" x2="{x0 + W - 20}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="{LINE}"/>' + text(x0 - 14, Y(v) + 7, f"{v:,}", "m", "end"))
        out.append(f'<line x1="{x0}" x2="{x0 + W - 20}" y1="{B}" y2="{B}" stroke="{DIM}"/>')
        for v, lab in p["ticks"]:
            out.append(text(X(v), B + 34, lab, "m", "middle"))
        out.append(text(x0 - L, T - 6, "Tbps", "m") + text(x0 + W - 20, B + 68, p["unit"], "m", "end"))
        lines, dots, words = [], [], []
        for n, (a, b) in sorted(p["pts"].items(), key=lambda e: e[0] == "CHN"):
            cn = n == "CHN"
            c = RED if cn else "#8593aa"
            xb, yb = X(b[0]), Y(b[1])
            dots.append(f'<circle cx="{xb:.1f}" cy="{yb:.1f}" r="{10 if cn else 7}" fill="{c}"><title>{esc(KO[n])} {b[1]:,.0f} Tbps</title></circle>')
            dx, dy = p["lab"].get(n, (0, -16))
            words.append(text(xb + dx, yb + dy, KO[n], "k", "start" if dx > 0 else "end" if dx < 0 else "middle", halo))
            if a[0] is None:   # 첫해 수요가 비공개
                continue
            xa, ya = X(a[0]), Y(a[1])
            lines.append(f'<line x1="{xa:.1f}" y1="{ya:.1f}" x2="{xb:.1f}" y2="{yb:.1f}" stroke="{c}" stroke-width="{4 if cn else 1.8}" opacity="{1 if cn else .55}"/>')
            dots.append(f'<circle cx="{xa:.1f}" cy="{ya:.1f}" r="{7 if cn else 5}" fill="#05070a" stroke="{c}" stroke-width="2"/>')
        out += lines + dots + words
    return svg(1400, B + 80, "미국과 상대국의 통신 수요와 해저케이블 용량", "".join(out))


# ---------------- 3 경로 ----------------
def fig_routes(rt: dict) -> str:
    keys = [("p1", "2000~2018"), ("p2", "2019~2026"), ("p3", "2019~2030")]
    tot = {}
    for k, _ in keys:
        for side in ("us", "cn"):
            for n, v in rt[k][side].items():
                tot.setdefault(n, [0, 0])
    asia = [n for n in ("AUS", "JPN", "TWN", "PHL", "IDN", "SGP", "KOR", "MYS", "BRN", "VNM", "THA") if n in tot]
    asia.sort(key=lambda n: -(rt["p3"]["us"].get(n, 0) - rt["p3"]["cn"].get(n, 0)))
    out, PW, top, step = [], 400, 168, 46
    mid = top + step * (len(asia) - 1) / 2
    for i, (k, name) in enumerate(keys):
        d, x0 = rt[k], i * 500
        xu, xc, xm = x0 + 14, x0 + PW - 14, x0 + PW / 2
        both = [n for n in asia if d["us"].get(n) and d["cn"].get(n)]
        out.append(text(x0, 28, name, "y"))
        nb = len(d["both"])
        out.append(text(xm, 70, f"직결 {nb}", "k" if nb else "m", "middle"))
        for j in range(nb):
            o = (j - (nb - 1) / 2) * 7
            out.append(f'<path d="M{xu} {mid}C{xu} {92 + o - 14:.1f} {xu + 30} {92 + o:.1f} {xm} {92 + o:.1f}S{xc} {92 + o - 14:.1f} {xc} {mid}" fill="none" stroke="{BOTH}" stroke-width="3"><title>{esc(d["both"][j][0])} {d["both"][j][1]}</title></path>')
        if not nb:
            out.append(f'<path d="M{xu} {mid}C{xu} 78 {xu + 30} 92 {xm} 92S{xc} 78 {xc} {mid}" fill="none" stroke="{DIM}" stroke-width="1.5" stroke-dasharray="3 7"/>')
        for r, n in enumerate(asia):
            y = top + r * step
            for side, xe, c, sg in (("us", xu, BLUE, -1), ("cn", xc, RED, 1)):
                v = d[side].get(n, 0)
                for j in range(v):
                    o = (j - (v - 1) / 2) * 4.2
                    x1 = xm + sg * 62
                    out.append(f'<path d="M{xe} {mid + o * .7:.1f}C{xe - sg * 70} {mid + o * .7:.1f} {x1 + sg * 60} {y + o:.1f} {x1} {y + o:.1f}" fill="none" stroke="{c}" stroke-width="2.2" opacity="{.95 if n in both else .5}"/>')
            on = n in both
            out.append(text(xm, y + 7, KO[n], "k" if on else "m", "middle", ' font-weight="600"' if on else ""))
        for x, c, nm in ((xu, BLUE, "미국"), (xc, RED, "중국")):
            out.append(f'<circle cx="{x}" cy="{mid}" r="14" fill="{c}" stroke="#05070a" stroke-width="3"/>' + text(x, mid + 42, nm, "k", "start" if nm == "미국" else "end", ' stroke="#05070a" stroke-width="6" paint-order="stroke"').replace(f'x="{x:.1f}"', f'x="{x - 14 if nm == "미국" else x + 14:.1f}"'))
    return svg(1400, int(top + step * len(asia)), "미중 직결과 경유 연결", "".join(out))


# ---------------- 4 시점 ----------------
PICK = {("us", "2017-01-12"): "마지막 직결 허가 NCP", ("us", "2020-06-17"): "홍콩 구간 불허 권고", ("us", "2020-08-05"): "Clean Cable", ("us", "2025-08-07"): "적대국 사전 결격",
        ("cn", "2017-10-17"): "PEACE 양해각서", ("cn", "2021-12-12"): "14차 디지털경제 규획"}
EXTRA = [("cn", "2026-11-17", "신세대 통신망 방안", "https://www.cac.gov.cn/2026-11/26/c_1797453575920530.htm")]
TARIFF = ("2018-07-06", "https://www.govinfo.gov/content/pkg/FR-2018-06-20/html/2018-13248.htm")


# 미국 신청이 철회된 미중 노선과 철회일(FCC 24-119 13쪽 각주 61, 14쪽)
CANCELLED = [("PLCN 홍콩 구간", "2020-08-27"), ("Bay to Bay Express", "2020-09-10"), ("HK-G", "2020-11-06"), ("HKA", "2021-03-09")]


def events() -> list:
    out = []
    for e in json.loads(EVENTS.read_text(encoding="utf-8"))["events"]:
        lab = PICK.get((e["lane"], e["date"]))
        if lab:
            out.append((e["lane"], e["date"], lab, e["links"][0]["u"]))
    assert len(out) == len(PICK), "사건 시드와 PICK 이 어긋난다"
    return out + EXTRA


def fig_time(cables: list) -> str:
    L, R, y0, y1, ax = 90, 1370, 2017, 2031, 290
    X = lambda t: L + (t - y0) / (y1 - y0) * (R - L)
    tt = lambda s: (lambda d: d.year + (d.timetuple().tm_yday - 1) / 365)(date.fromisoformat(s))
    halo = ' stroke="#05070a" stroke-width="7" paint-order="stroke"'
    line, dots, words = [f'<line x1="{L}" x2="{R}" y1="{ax}" y2="{ax}" stroke="{DIM}"/>'], [], []
    bottom = ax + 100 + 36 * 2
    for y in range(2017, 2031):
        words.append(text(X(y + .5), bottom + 56, y, "m", "middle"))
    xt = X(tt(TARIFF[0]))
    line.append(f'<line x1="{xt:.1f}" x2="{xt:.1f}" y1="42" y2="{bottom + 20}" stroke="{INK}" stroke-dasharray="3 6"/>')
    words.append(f'<a href="{TARIFF[1]}" target="_blank" rel="noopener">' + text(xt, 28, "2018.07 관세전쟁", "k", "middle") + "</a>")
    cnt: dict = {}
    for name, y, kind, plan in cables:
        if y < 2017:
            continue
        c = {"us": BLUE, "cn": RED, "both": BOTH}[kind]
        k = cnt[kind, y] = cnt.get((kind, y), 0) + 1
        yy = ax if kind == "both" else ax + (-1 if kind == "us" else 1) * (25 + (k - 1) * 21)
        style = f'fill="#05070a" stroke="{c}" stroke-width="2" stroke-dasharray="3 3"' if plan else f'fill="{c}" stroke="#05070a" stroke-width="2"'
        dots.append(f'<circle cx="{X(y + .5):.1f}" cy="{yy}" r="{11 if kind == "both" else 8}" {style}><title>{esc(name)} {y}</title></circle>')
    for i, (name, d) in enumerate(CANCELLED):   # 취소된 미중 직접 연결은 같은 축 위에 X로 놓는다. 2주 차이인 둘째만 한 칸 내린다
        x, yc, a = X(tt(d)), ax + 21 * (i == 1), 7
        dots.append(f'<path d="M{x - a:.1f} {yc - a}L{x + a:.1f} {yc + a}M{x - a:.1f} {yc + a}L{x + a:.1f} {yc - a}" stroke="{RED}" stroke-width="4" stroke-linecap="round"><title>{esc(name)} {d}</title></path>')
    # 이른 사건일수록 축에서 먼 단에 둔다. 글은 오른쪽으로만 뻗어 다른 사건의 세로선과 만나지 않는다.
    for lane, c, dr, base in (("us", BLUE, -1, ax - 124), ("cn", RED, 1, ax + 100)):
        evs = sorted((e for e in events() if e[0] == lane), key=lambda e: e[1], reverse=True)
        for t, (_, d, lab, url) in enumerate(evs):
            x, y = X(tt(d)), base + dr * t * 36
            line.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{y + (4 if dr < 0 else 4)}" y2="{ax}" stroke="{c}" opacity=".6"/>')
            words.append(f'<a href="{esc(url)}" target="_blank" rel="noopener">' + text(x + 8, y + 7, f"{d[:4]}.{d[5:7]} {lab}", "", "start", halo) + "</a>")
    words.append(text(0, ax - 18, "미국", "k") + text(0, ax + 32, "중국", "k"))
    return svg(1400, bottom + 70, "케이블 개통과 정책 시점", "".join(line + words + dots))


def sources() -> str:
    return ('<section class="sx"><div class="wrap"><p class="sx-n" style="border-top:1px solid var(--line-strong);padding-top:20px">자료 <a href="https://www.submarinecablemap.com/" target="_blank" rel="noopener">TeleGeography (CC BY-NC-SA 3.0)</a>'
            ' · <a href="codebook.html#subsea">코드북</a></p></div></section>')


def build(out: Path) -> list[dict]:
    if not SEED.is_file():
        return []
    R = json.loads(SEED.read_text(encoding="utf-8"))
    (out / "subsea_panel.json").write_text(json.dumps(R, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    y0, y1 = R["capacity"]["panels"][0]["years"]
    body = (
        section(1, "전 세계 해저케이블 구조도", fig_world(R))
        + section(2, "태평양 해저케이블 구조도", fig_pacific(R["clusters"]))
        + section(3, "미중 통신 수요와 해저케이블 용량", legend(("h", y0), ("#8593aa", y1)) + fig_demand(R["capacity"]))
        + section(4, "미중 해저케이블의 주요 시점", legend((BOTH, "미중 직접 연결"), (None, "계획"), ("x", "취소")) + fig_time(R["timing"]))
        + section(5, "미중 간 직접 연결과 간접 연결", fig_routes(R["routes"]))
        + sources())
    print(f"[subsea_site] 전 세계 {R['net']['nets']['all']['n']}건, 태평양 {len(R['timing'])}건")
    return [{"file": "subsea.html", "panel": "3", "title": "해저케이블의 안보화 · SKL", "hero": f'<span class="eyebrow">Panel 3 · Subsea Cables</span><h1>{TITLE}</h1>',
             "head": "\n" + STYLE, "body": body, "current": "subsea.html", "asof": R["as_of"]}]
