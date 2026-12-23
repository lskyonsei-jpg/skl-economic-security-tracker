"""해저케이블 패널(subsea.html) 한 쪽. 틀은 publish_site.page().

네 질문을 순서대로 답한다: 군집 이동 → 수요와의 괴리 → 직결과 경유 → 시점. 계산은 subsea_panel_prep.py 가 만든 JSON 이고 여기서는 그리기만 한다.
화면 글은 번호, 제목, 결과 한 줄, 읽는 법 한 줄뿐이다. 산식과 한계는 코드북 {#subsea}.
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
BLUE, RED, BOTH = "#4f9bf5", "#e8604c", "#f4e3b0"   # 미국, 중국, 둘 다
INK, INK2, MUTED, LINE, DIM = "#f5f8fc", "#a9b3c2", "#7c8798", "#1b2331", "#3a4659"
KO = {"USA": "미국", "CHN": "중국", "JPN": "일본", "KOR": "한국", "TWN": "대만", "PHL": "필리핀", "SGP": "싱가포르", "IDN": "인도네시아",
      "MYS": "말레이시아", "VNM": "베트남", "THA": "태국", "AUS": "호주", "BRN": "브루나이", "GBR": "영국", "FRA": "프랑스", "DEU": "독일",
      "IND": "인도", "BRA": "브라질", "ITA": "이탈리아", "EGY": "이집트", "COL": "콜롬비아", "CAN": "캐나다", "MEX": "멕시코", "ESP": "스페인",
      "NZL": "뉴질랜드", "ZAF": "남아공", "ARE": "UAE", "PAN": "파나마", "SAU": "사우디"}

STYLE = """<style>
.sx { padding: 72px 0 0; }
.sx:last-of-type { padding-bottom: 40px; }
.sx-h { display: flex; align-items: baseline; gap: 18px; margin: 0; padding-top: 20px; border-top: 1px solid var(--line-strong); }
.sx-h b { font-family: var(--mono); font-weight: 400; color: var(--muted); }
.sx-r { margin: 8px 0 26px; color: var(--ink-2); }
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
.sx-n { margin: 16px 0 0; color: var(--muted); }
.sx-n a { color: inherit; }
.sx-n p { margin: 0 0 6px; }
@media (max-width: 760px) { .sx-f { overflow-x: auto; } .sx-f svg { width: 900px; } }
</style>"""


def esc(s) -> str:
    return html.escape(str(s))


def text(x, y, s, cls="", anchor="start", extra="") -> str:
    return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}"{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}{extra}>{esc(s)}</text>'


def svg(w: int, h: int, label: str, inner: str) -> str:
    return f'<div class="sx-f"><svg viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">{inner}</svg></div>'


def legend(*items) -> str:
    return '<div class="sx-lg">' + "".join(f'<span><i{" class=o" if c is None else f" style=background:{c}"}></i>{esc(t)}</span>' for c, t in items) + "</div>"


def section(no: int, title: str, result: str, body: str, note: str = "") -> str:
    return (f'<section class="sx"><div class="wrap"><h2 class="sx-h"><b>{no}</b>{esc(title)}</h2><p class="sx-r">{esc(result)}</p>{body}'
            + (f'<p class="sx-n">{note}</p>' if note else "") + "</div></section>")


# ---------------- 1 전체 망 ----------------
WEST, NORTH, SOUTH = -28, 74, -50   # 지도 왼쪽 끝 경도(대서양 한가운데)와 위도 범위
GREY = "#66738a"


def land_path(land: list, k: float) -> str:
    """육지 윤곽을 태평양이 가운데 오도록 옮긴다. 대서양에서 잘리는 윤곽은 한 바퀴 옮겨 두 번 그리고 화면 밖은 잘라 낸다."""
    out = []
    for ring in land:
        if max(p[1] for p in ring) < SOUTH:
            continue
        xs = [ring[0][0]]
        for (a, _), (b, _) in zip(ring, ring[1:]):   # 날짜변경선을 넘는 윤곽을 이어 붙인다
            xs.append(xs[-1] + (b - a + 180) % 360 - 180)
        for off in (-360, 0, 360):
            if max(xs) + off < WEST or min(xs) + off > WEST + 360:
                continue
            out.append("M" + "L".join(f"{(x + off - WEST) * k:.1f} {(NORTH - p[1]) * k:.1f}" for x, p in zip(xs, ring)) + "Z")
    return "".join(out)


def fig_net(net: dict, land: list, clu: dict) -> str:
    pos = net["pos"]

    def panel(key: str, x0: float, y0: float, w: float, labels, scale: float) -> str:
        d, k = net["nets"][key], w / 360
        h = (NORTH - SOUTH) * k
        us, cn = set(d["us"]), set(d["cn"])
        XY = {n: ((p[0] - WEST) % 360 * k, (NORTH - p[1]) * k) for n, p in pos.items()}
        hue = lambda n: BLUE if n == "USA" else RED if n == "CHN" else BOTH if n in us and n in cn else BLUE if n in us else RED if n in cn else GREY
        cold, hot = [], []
        for a, b, v in d["w"]:
            ends = {a, b}
            c = BOTH if ends == {"USA", "CHN"} else BLUE if "USA" in ends else RED if "CHN" in ends else GREY
            (xa, ya), (xb, yb) = XY[a], XY[b]
            segs = [(xa, xb)]
            if abs(xa - xb) > w / 2:   # 짧은 쪽으로 돈다: 한쪽 끝으로 나가 반대쪽에서 들어온다
                s = w if xb < xa else -w
                segs = [(xa, xb + s), (xa - s, xb)]
            for p, q in segs:
                bow = min(abs(p - q) * .16, h * .22)
                path = (f'<path d="M{p:.1f} {ya:.1f}Q{(p + q) / 2:.1f} {(ya + yb) / 2 - bow:.1f} {q:.1f} {yb:.1f}" stroke="{c}" '
                        f'stroke-width="{(.6 + min(v, 6) * .6) * scale:.2f}" opacity="{.14 if c == GREY else .95 if c == BOTH else .6}"/>')
                (cold if c == GREY else hot).append((c == BOTH, path))
        lines = "".join(q for _, q in cold) + "".join(q for _, q in sorted(hot, key=lambda q: q[0]))
        rad = lambda n: (1.8 + math.sqrt(d["deg"].get(n, 0)) * 1.75) * scale
        dots = "".join(f'<circle cx="{XY[n][0]:.1f}" cy="{XY[n][1]:.1f}" r="{rad(n):.1f}" fill="{hue(n)}" stroke="#05070a" stroke-width="1.2"><title>{esc(KO.get(n, n))} {d["deg"][n]}건</title></circle>'
                       for n in sorted(pos, key=lambda n: -d["deg"].get(n, 0)) if d["deg"].get(n))
        names = "".join(text(XY[n][0] + (rad(n) + 6) * dx, XY[n][1] + (7 if dx else (rad(n) + 18) * dy), KO[n], "k", {1: "start", -1: "end", 0: "middle"}[dx],
                             ' stroke="#05070a" stroke-width="5" paint-order="stroke"') for n, (dx, dy) in labels.items() if d["deg"].get(n))
        cid = f"sx-c-{key}"
        return (f'<svg x="{x0}" y="{y0}" width="{w}" height="{h:.0f}" viewBox="0 0 {w} {h:.0f}"><path d="{land_path(land, k)}" fill="#0f1622"/>'
                f'<g fill="none" stroke-linecap="round" id="{cid}">{lines}</g>{dots}{names}</svg>')

    def head(key: str, x: float, y: float, name: str) -> str:
        d = net["nets"][key]
        return text(x, y, name, "y") + text(x, y + 30, f'{d["n"]}건 중 미국 {d["n_us"]}, 중국 {d["n_cn"]}, 직결 {d["n_both"]}', "m")

    big = {"USA": (1, 0), "CHN": (-1, 0), "JPN": (1, 0), "SGP": (-1, 0), "GBR": (0, -.6), "FRA": (-1, 0), "EGY": (0, 1), "PHL": (1, 0), "AUS": (0, 1), "BRA": (0, 1), "IND": (0, 1)}
    h1 = 1400 * 124 / 360
    y2 = 60 + h1 + 60
    inner = (head("all", 0, 28, "1992~2030") + panel("all", 0, 70, 1400, big, 1.25)
             + text(0, y2, "태평양 2000~2018", "y") + camp(clu["p1"], 0, y2 + 20)
             + text(730, y2, "태평양 2019~2030", "y") + camp(clu["p3"], 730, y2 + 20))
    return svg(1400, int(y2 + 368), "전 세계 해저케이블 국가망과 태평양 군집", inner)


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
        col = BOTH if both else "#8593aa" if same else "#4a5870"
        lines.append((both, f'<line x1="{XY[a][0]:.1f}" y1="{XY[a][1]:.1f}" x2="{XY[b][0]:.1f}" y2="{XY[b][1]:.1f}" stroke="{col}" stroke-width="{.6 + v * .75:.1f}" '
                            f'opacity="{1 if both else .55 if same else .4}"><title>{esc(KO[a])}, {esc(KO[b])} {v:.0f}건</title></line>'))
    out = rings + "".join(q for _, q in sorted(lines, key=lambda q: q[0]))
    for n, (x, y) in XY.items():
        col = BLUE if n == "USA" else RED if n == "CHN" else "#c3cddc"
        out += (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{13 if n in ("USA", "CHN") else 8}" fill="{col}" stroke="#05070a" stroke-width="2"/>'
                + text(x, y - (20 if n in ("USA", "CHN") else 15), KO[n], "k", "middle", ' stroke="#05070a" stroke-width="5" paint-order="stroke"'))
    return out


# ---------------- 2 수요 ----------------
def fig_gap(g: dict) -> str:
    """위약 검정 그림(Abadie 외 2010 그림 4의 형식): 회색은 다른 상대국, 붉은 선은 중국."""
    L, R, T, B, lo, hi = 70, 1270, 20, 540, -9, 12
    X = lambda y: L + (y - 2000) / 30 * (R - L)
    Y = lambda v: T + (hi - v) / (hi - lo) * (B - T)
    cut = lambda v: max(lo, min(hi, v))
    out = [f'<rect x="{X(2026):.1f}" y="{T}" width="{X(2030) - X(2026):.1f}" height="{B - T}" fill="#0f1622"/>' + text((X(2026) + X(2030)) / 2, B - 12, "계획", "m", "middle")]
    for v in range(-9, 13, 3):
        out.append(f'<line x1="{L}" x2="{R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="{DIM if v == 0 else LINE}"/>' + text(L - 14, Y(v) + 7, f"{v:+d}".replace("-", "\u2212") if v else "0", "m", "end"))
    for y in range(2000, 2031, 5):
        out.append(text(X(y), B + 36, y, "m", "middle"))
    out.append(f'<line x1="{X(2018):.1f}" x2="{X(2018):.1f}" y1="{T}" y2="{B}" stroke="{INK2}" stroke-dasharray="3 6"/>' + text(X(2018) - 10, T + 20, "2018 마지막 직결 개통", "", "end"))
    path = lambda s: " ".join(f"{X(2000 + i):.1f},{Y(cut(v)):.1f}" for i, v in enumerate(s))
    for n, s in g["lines"].items():
        if n != "CHN":
            out.append(f'<polyline points="{path(s)}" fill="none" stroke="#8593aa" stroke-width="1.3" opacity=".3"><title>{esc(KO.get(n, n))}</title></polyline>')
    for n in ("GBR", "JPN", "FRA", "DEU", "IND"):
        if n in g["lines"]:
            out.append(text(R + 12, Y(cut(g["lines"][n][-1])) + 7, KO[n], "m"))
    s = g["lines"]["CHN"]
    now = " ".join(path(s).split()[:27])   # 2026년까지는 실선, 계획은 점선
    plan = " ".join(path(s).split()[26:])
    out.append(f'<polyline points="{now}" fill="none" stroke="{RED}" stroke-width="4" stroke-linejoin="round"/><polyline points="{plan}" fill="none" stroke="{RED}" stroke-width="4" stroke-dasharray="4 8"/><circle cx="{R}" cy="{Y(s[-1]):.1f}" r="8" fill="{RED}"/>'
               + text(R + 16, Y(s[-1]) + 7, f"중국 {s[-1]:.1f}".replace("-", "\u2212"), "k"))
    return svg(1400, 590, "미국 직결 케이블의 실제와 기대의 누적 격차", "".join(out))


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
        yb = top + step * len(asia) + 34
        out.append(text(xm, yb, f"양쪽 연결 {len(both)}개국", "k", "middle"))
    return svg(1400, int(top + step * len(asia) + 50), "미중 직결과 경유 연결", "".join(out))


# ---------------- 4 시점 ----------------
PICK = {("us", "2017-01-12"): "마지막 직결 허가 NCP", ("us", "2020-06-17"): "홍콩 구간 불허 권고", ("us", "2020-08-05"): "Clean Cable", ("us", "2025-08-07"): "적대국 사전 결격",
        ("cn", "2015-03-28"): "일대일로 비전과 행동", ("cn", "2016-07-27"): "국가정보화전략", ("cn", "2017-10-17"): "PEACE 양해각서", ("cn", "2021-12-12"): "14차 디지털경제 규획"}
EXTRA = [("cn", "2026-11-17", "신세대 통신망 방안", "https://www.cac.gov.cn/2026-11/26/c_1797453575920530.htm")]
TARIFF = ("2018-07-06", "https://www.govinfo.gov/content/pkg/FR-2018-06-20/html/2018-13248.htm")


def events() -> list:
    out = []
    for e in json.loads(EVENTS.read_text(encoding="utf-8"))["events"]:
        lab = PICK.get((e["lane"], e["date"]))
        if lab:
            out.append((e["lane"], e["date"], lab, e["links"][0]["u"]))
    assert len(out) == len(PICK), "사건 시드와 PICK 이 어긋난다"
    return out + EXTRA


def fig_time(cables: list) -> str:
    L, R, y0, y1, ax = 70, 1262, 1999.5, 2030.2, 330
    X = lambda t: L + (t - y0) / (y1 - y0) * (R - L)
    tt = lambda s: (lambda d: d.year + (d.timetuple().tm_yday - 1) / 365)(date.fromisoformat(s))
    halo = ' stroke="#05070a" stroke-width="7" paint-order="stroke"'
    line, dots, words = [f'<line x1="{L}" x2="{R}" y1="{ax}" y2="{ax}" stroke="{DIM}"/>'], [], []
    bottom = ax + 100 + 36 * 4
    for y in range(2000, 2031, 5):
        words.append(text(X(y + .5), bottom + 56, y, "m", "middle"))
    xt = X(tt(TARIFF[0]))
    line.append(f'<line x1="{xt:.1f}" x2="{xt:.1f}" y1="42" y2="{bottom + 20}" stroke="{INK}" stroke-dasharray="3 6"/>')
    words.append(f'<a href="{TARIFF[1]}" target="_blank" rel="noopener">' + text(xt, 28, "2018.07 관세전쟁", "k", "middle") + "</a>")
    cnt: dict = {}
    for name, y, kind, plan in cables:
        c = {"us": BLUE, "cn": RED, "both": BOTH}[kind]
        k = cnt[kind, y] = cnt.get((kind, y), 0) + 1
        yy = ax if kind == "both" else ax + (-1 if kind == "us" else 1) * (25 + (k - 1) * 21)
        style = f'fill="#05070a" stroke="{c}" stroke-width="2" stroke-dasharray="3 3"' if plan else f'fill="{c}" stroke="#05070a" stroke-width="2"'
        dots.append(f'<circle cx="{X(y + .5):.1f}" cy="{yy}" r="{11 if kind == "both" else 8}" {style}><title>{esc(name)} {y}</title></circle>')
    # 이른 사건일수록 축에서 먼 단에 둔다. 글은 오른쪽으로만 뻗어 다른 사건의 세로선과 만나지 않는다.
    for lane, c, dr, base in (("us", BLUE, -1, ax - 124), ("cn", RED, 1, ax + 100)):
        evs = sorted((e for e in events() if e[0] == lane), key=lambda e: e[1], reverse=True)
        for t, (_, d, lab, url) in enumerate(evs):
            x, y = X(tt(d)), base + dr * t * 36
            line.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{y + (4 if dr < 0 else 4)}" y2="{ax}" stroke="{c}" opacity=".6"/>')
            words.append(f'<a href="{esc(url)}" target="_blank" rel="noopener">' + text(x + 8, y + 7, f"{d[:4]}.{d[5:7]} {lab}", "", "start", halo) + "</a>")
    words.append(text(0, ax - 18, "미국", "k") + text(0, ax + 32, "중국", "k"))
    return svg(1400, bottom + 70, "케이블 개통과 정책 시점", "".join(line + words + dots))


# ---------------- 자료와 선례 ----------------
SOURCES = [
    ("자료", [("TeleGeography Submarine Cable Map (2026.12, CC BY-NC-SA 3.0)", "https://www.submarinecablemap.com/"),
            ("IMF World Economic Outlook, 명목 GDP", "https://www.imf.org/external/datamapper/NGDPD@WEO")]),
    ("방법", [("Andris et al. (2015), PLoS ONE 10(4)", "https://doi.org/10.1371/journal.pone.0123507"),
            ("Waugh et al. (2011), Party Polarization in Congress", "https://arxiv.org/abs/0907.3509"),
            ("Spiegelhalter et al. (2003), IJQHC 15(1)", "https://www.e-dendrite.com/wp-content/uploads/2024/12/Risk-adjusted-sequential-probability-ratio-tests.pdf"),
            ("Chupilkin, Javorcik and Plekhanov (2024), Lost in Transit", "https://www.aeaweb.org/conference/2025/program/paper/AEbft4Bk"),
            ("Abadie, Diamond and Hainmueller (2010), JASA 105(490)", "https://doi.org/10.1198/jasa.2009.ap08746")]),
    ("선행연구", [("Pike (2022), Great Power Communications, UCLA 박사학위논문", "https://escholarship.org/uc/item/2wc2x25c"),
              ("Porcellacchia, Trebesch and Wache (2026), Digital Chokepoints", "https://conference.nber.org/conf_papers/f245079/f245079.pdf"),
              ("Gopinath, Gourinchas, Presbitero and Topalova (2024), Changing Global Linkages, IMF WP 24/76", "https://www.imf.org/en/publications/wp/issues/2024/04/05/changing-global-linkages-a-new-cold-war-547357")]),
]


def sources() -> str:
    rows = "".join(f'<p>{esc(g)}. ' + " · ".join(f'<a href="{esc(u)}" target="_blank" rel="noopener">{esc(t)}</a>' for t, u in items) + "</p>" for g, items in SOURCES)
    return f'<section class="sx"><div class="wrap"><div class="sx-n" style="border-top:1px solid var(--line-strong);padding-top:20px">{rows}<p><a href="codebook.html#subsea">산식과 한계</a></p></div></div></section>'


def build(out: Path) -> list[dict]:
    if not SEED.is_file():
        return []
    R = json.loads(SEED.read_text(encoding="utf-8"))
    (out / "subsea_panel.json").write_text(json.dumps(R, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    e3 = R["demand"]["p3"]
    gp, hb = R["gaps"], R["hub_sgp"]
    assert gp["sprt"]["2026"] < gp["alarm"], "순차검정 문구를 고쳐야 한다"
    nt = R["null"]["count"]
    assert all(nt[k]["p"] < .05 and nt[k]["no_direct_together"] == (k == "p1") for k in nt), "군집 문구를 고쳐야 한다"
    assert gp["rank"] == 1, "중국이 최하위가 아니면 문구를 고쳐야 한다"
    r1, r3 = R["routes"]["p1"], R["routes"]["p3"]
    via = lambda r: len(set(r["us"]) & set(r["cn"]))
    body = (
        section(1, "중국의 군집 이동", "2018년까지 미국, 일본과 한 군집이던 중국은 2019년 이후 동남아 군집에 속한다.",
                legend((BLUE, "미국과 연결"), (RED, "중국과 연결"), (BOTH, "양쪽"), (GREY, "그 외")) + fig_net(R["net"], R["land"], R["clusters"]),
                "위는 전 세계, 아래는 태평양 12개국. 선은 같은 케이블에 닿는 두 나라. 군집은 무작위망보다 뚜렷하고 미중 직결을 빼도 그대로다. 다만 가중 방식을 바꾸면 2018년 이전에도 갈라진다.")
        + section(2, "수요와의 괴리", f'미중 신규 직결은 2018년까지 GDP 기대에 가까웠으나, 이후 {gp["n"]}개 상대국 가운데 가장 크게 못 미친다.',
                  fig_gap(gp), f'미국과 직결된 케이블의 누적 건수에서 GDP 기대를 뺀 값. 회색은 다른 상대국. 2026년까지의 부족은 순차검정 5% 기준에 아직 못 미친다. 국가별 부설 규모까지 통제하면 기대가 {e3["exp"]["fe"]:.1f}건에 그쳐, 미중만의 이탈로 단정하기 어렵다.')
        + section(3, "직결에서 경유로", f'신규 직결은 {len(r1["both"])}건에서 {len(r3["both"])}건으로 준 반면, 미중 양쪽과 이어진 나라는 {via(r1)}개국에서 {via(r3)}개국으로 늘었다.',
                  legend((BOTH, "미중 직결"), (BLUE, "미국행"), (RED, "중국행")) + fig_routes(R["routes"]), f'선 하나가 태평양 신규 케이블 1건. 직결은 한 케이블이 두 나라에 모두 닿는 경우다. 싱가포르는 미중과 무관한 노선도 연 {hb["p1"]["per_year"]:.1f}건에서 {hb["p3"]["per_year"]:.1f}건으로 늘어, 대체와 허브 성장이 섞여 있다.')
        + section(4, "안보화의 시점", "중국의 해저케이블 구상(2015)은 관세전쟁(2018)보다 앞서고, 미국의 직결 불허 권고(2020)는 그 뒤다.",
                  legend((BOTH, "미중 직결"), (BLUE, "미국 착지"), (RED, "중국 착지"), (None, "계획")) + fig_time(R["timing"]), "점 하나가 태평양 케이블 1건(개통 연도). 사건을 누르면 원문. 중국 문서는 건설 구상이며, 미국을 우회하려는 의도까지 보여 주지는 않는다.")
        + sources())
    print(f"[subsea_site] 전 세계 {R['net']['nets']['all']['n']}건, 태평양 {len(R['timing'])}건")
    return [{"file": "subsea.html", "panel": "3", "title": "해저케이블의 안보화 · SKL", "hero": f'<span class="eyebrow">Panel 3 · Subsea Cables</span><h1>{TITLE}</h1>',
             "head": "\n" + STYLE, "body": body, "current": "subsea.html", "asof": R["as_of"]}]
