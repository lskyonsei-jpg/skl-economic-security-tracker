"""패널 3: 1850년 이후 해저케이블망의 중심 이동(영국과 대서양에서 미국과 태평양으로).

자료: data/seed/subsea_history_20261219.json
- cables: Bill Glover, Cable Timeline(atlantic-cable.com, 2026-12-19 수집) 중 국제 또는 대양횡단 구간 1,243건.
  착지 지역(e: [현재 영역, 당시 주권국]), 해역(b), 대양횡단(x), 운영사 국적(op), 제조사 국적(sup).
- dec: 10년 코호트별 영국과 미국 비중(운영, 제조, 착지), 해역 구성(bas), 대양횡단 수(tro).
- cent: 주권국 단위 매개 중심성(정규화), 최근 W년(20, 30, 40) 부설분으로 만든 망, 5년 간격.
- snaps: 최근 30년 부설분 망(영역 단위)의 연결선과 연결 수. cen: 영역 중심 좌표. land: Natural Earth 110m 육지.
- pike_own, pike_sup: Pike(2022) 표 3.2(운영), 표 3.3(제조)의 10년 평균 비중(%). 1920~1959년 공백.
그림은 모두 표준 라이브러리로 SVG를 만든다.
"""
from __future__ import annotations

import html
import json
import math
from pathlib import Path

SEED = Path(__file__).parent / "data" / "seed" / "subsea_history_20261219.json"
FONT = "'Malgun Gothic','Noto Sans KR','Apple SD Gothic Neo',sans-serif"
GB = "#c53030"
US = "#2b6cb0"
BOTH = "#805ad5"
GRAY = "#a0aec0"
INK = "#1a202c"
SUB = "#4a5568"
GRID = "#edf2f7"
BASINS = [("ATL", "대서양", "#2a4365"), ("PAC", "태평양", "#319795"), ("IND", "인도양", "#d69e2e"), ("MED", "지중해, 홍해", "#c05621"),
          ("NSEA", "북해, 해협", "#a3bffa"), ("CAR", "카리브", "#b794f4"), ("OTH", "기타", "#cbd5e0")]


def load(path: Path = SEED) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _svg(W: int, H: int, body: list[str]) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
            f'style="font-family:{FONT};letter-spacing:0;background:#fff;max-width:100%;height:auto;display:block">'
            f'<rect width="{W}" height="{H}" fill="#fff"/>' + "".join(body) + "</svg>")


def _t(x, y, s, size=18, fill=SUB, anchor="start", weight="400") -> str:
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}">'
            + html.escape(str(s)) + "</text>")


def _line(pts, color, width=3.0, dash="", opacity=1.0) -> str:
    if len(pts) < 2:
        return ""
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-opacity="{opacity}" stroke-linejoin="round"{da}/>'


def _legend(x, y, items) -> list[str]:
    out = []
    for kind, color, label in items:
        if kind == "line":
            out.append(f'<line x1="{x}" y1="{y - 6}" x2="{x + 30}" y2="{y - 6}" stroke="{color}" stroke-width="4"/>')
            out.append(_t(x + 38, y, label, 20, INK))
            x += 48 + 21 * len(label)
        elif kind == "ring":
            out.append(f'<circle cx="{x + 10}" cy="{y - 6}" r="7" fill="none" stroke="{color}" stroke-width="2"/>')
            out.append(_t(x + 26, y, label, 20, INK))
            x += 36 + 13 * len(label)
        else:
            out.append(f'<rect x="{x}" y="{y - 17}" width="20" height="20" fill="{color}"/>')
            out.append(_t(x + 28, y, label, 20, INK))
            x += 40 + 21 * len(label)
    return out


def fig_shares(d: dict, a=("GBR", GB, "영국"), b=("USA", US, "미국"), span=(1850, 2030), ticks=(1850, 1900, 1950, 2000),
               step: int = 10, pike: bool = True, land_title: str = "착지(당시 주권국)", rows: list | None = None) -> str:
    """신규 케이블(코호트)의 두 나라 비중: 운영사, 제조사, 착지. 속 빈 원은 Pike(2022)(영-미만).
    a, b = (키 접미사, 색, 이름). rows = 코호트 행(기본 d["dec"]), 행의 "d" = 코호트 시작 연도, step = 코호트 폭(점은 가운데)."""
    W, H = 1400, 470
    rows = d["dec"] if rows is None else rows
    leg = [("line", a[1], a[2]), ("line", b[1], b[2])] + ([("ring", SUB, "Pike(2022) 표 3.2, 3.3")] if pike else [])
    body = _legend(20, 34, leg)
    panels = [("운영사 국적", "op" + a[0], "op" + b[0], d.get("pike_own") if pike else None),
              ("제조사 국적", "sup" + a[0], "sup" + b[0], d.get("pike_sup") if pike else None),
              (land_title, "s" + a[0], "s" + b[0], None)]
    pw = 440
    for i, (title, kg, ku, pk) in enumerate(panels):
        x0, y0, x1, y1 = 20 + i * (pw + 30) + 56, 110, 20 + i * (pw + 30) + pw, H - 46

        def X(yr, x0=x0, x1=x1):
            return x0 + (yr - span[0]) / (span[1] - span[0]) * (x1 - x0)

        def Y(v, y0=y0, y1=y1):
            return y1 - v * (y1 - y0)

        body.append(_t(x0 - 50, 84, title, 22, INK, weight="700"))
        if pike:
            body.append(f'<rect x="{X(1920):.1f}" y="{y0}" width="{X(1950) - X(1920):.1f}" height="{y1 - y0}" fill="#f7fafc"/>')
            body.append(_t((X(1920) + X(1950)) / 2, y0 + 20, "Pike 공백", 16, GRAY, "middle"))
        for v in (0, 0.2, 0.4, 0.6, 0.8, 1.0):
            body.append(f'<line x1="{x0}" y1="{Y(v):.1f}" x2="{x1}" y2="{Y(v):.1f}" stroke="{GRID}"/>')
            body.append(_t(x0 - 8, Y(v) + 6, f"{v * 100:.0f}%", 17, SUB, "end"))
        for yr in ticks:
            body.append(_t(X(yr), y1 + 28, yr, 17, SUB, "middle"))
        for k, c in ((kg, a[1]), (ku, b[1])):
            pts = [(X(r["d"] + step / 2), Y(r[k])) for r in rows if r.get(k) is not None]
            body.append(_line(pts, c, 3.2))
            body += [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.2" fill="{c}"/>' for x, y in pts]
        if pk:
            for code, c in ((a[0], a[1]), (b[0], b[1])):
                for yr, v in zip(pk["d"], pk[code]):
                    if v is not None:
                        body.append(f'<circle cx="{X(yr + 5):.1f}" cy="{Y(v / 100):.1f}" r="6" fill="none" stroke="{c}" stroke-width="1.8" stroke-opacity="0.8"/>')
    return _svg(W, H, body)


def fig_cent(d: dict, a=("g", GB, "영국"), b=("u", US, "미국"), span=(1870, 2025), tick: int = 10, vmax: float = 0.7,
             main_w: int = 30, note: str = "선: 최근 30년 부설분, 띠: 20~40년",
             marks=((1910, "미국 1위 1910~1930"), (1995, "미국 1위 1995~"))) -> str:
    """주권국 간 중개 중심성: 선 = 최근 main_w년 부설분, 띠 = d["cent"]에 있는 다른 창들의 범위.
    a, b = (d["cent"] 행의 키, 색, 이름)."""
    W, H = 1400, 520
    x0, y0, x1, y1 = 70, 70, 1370, H - 50
    body = _legend(20, 34, [("line", a[1], a[2]), ("line", b[1], b[2])])
    body.append(_t(300, 34, note, 20, SUB))

    def X(yr):
        return x0 + (yr - span[0]) / (span[1] - span[0]) * (x1 - x0)

    def Y(v):
        return y1 - v / vmax * (y1 - y0)

    for i in range(0, 8):
        v = vmax * i / 7
        body.append(f'<line x1="{x0}" y1="{Y(v):.1f}" x2="{x1}" y2="{Y(v):.1f}" stroke="{GRID}"/>')
        body.append(_t(x0 - 10, Y(v) + 6, f"{v:.1f}" if vmax >= 0.7 else f"{v:.2f}", 17, SUB, "end"))
    for yr in range(span[0], span[1] + 1, tick):
        body.append(_t(X(yr), y1 + 30, yr, 17, SUB, "middle"))
    years = sorted({c["y"] for c in d["cent"]})
    for k, c in ((a[0], a[1]), (b[0], b[1])):
        lo, hi = [], []
        for yr in years:
            vs = [q[k] for q in d["cent"] if q["y"] == yr]
            lo.append((X(yr), Y(min(vs))))
            hi.append((X(yr), Y(max(vs))))
        poly = " ".join(f"{x:.1f},{y:.1f}" for x, y in hi + lo[::-1])
        body.append(f'<polygon points="{poly}" fill="{c}" fill-opacity="0.13"/>')
        body.append(_line([(X(q["y"]), Y(q[k])) for q in d["cent"] if q["W"] == main_w], c, 3.4))
    for yr, s in marks:
        body.append(f'<line x1="{X(yr):.1f}" y1="{y0 - 10}" x2="{X(yr):.1f}" y2="{y1}" stroke="{US}" stroke-dasharray="5,5" stroke-opacity="0.7"/>')
        body.append(_t(X(yr) + 8, y0 + 8, s, 19, US))
    return _svg(W, H, body)


def fig_basin(d: dict, basins=None, rows=None, top_note: str = "막대 위 숫자: 대양횡단 케이블 수(대서양/태평양)", top_label=None,
              x_label=None) -> str:
    """신규 국제 케이블(코호트)의 해역 구성. 막대 위 = top_label(r)(기본: 대양횡단 수 대서양/태평양)."""
    W, H = 1400, 560
    x0, y0, x1, y1 = 70, 110, 1380, H - 46
    basins = BASINS if basins is None else basins
    body = _legend(20, 34, [("box", c, n) for _, n, c in basins])
    rows = d["dec"] if rows is None else rows
    top_label = top_label or (lambda r: f'{r["tro"].get("ATL", 0)}/{r["tro"].get("PAC", 0)}')
    x_label = x_label or (lambda r: f'{r["d"]}s')
    bw = (x1 - x0) / len(rows)
    for v in (0, 0.2, 0.4, 0.6, 0.8, 1.0):
        body.append(_t(x0 - 10, y1 - v * (y1 - y0) + 6, f"{v * 100:.0f}%", 17, SUB, "end"))
    body.append(_t(x0, 78, top_note, 19, SUB))
    for i, r in enumerate(rows):
        tot = sum(r["bas"].get(k, 0) for k, _, _ in basins) or 1
        acc = 0.0
        bx = x0 + i * bw + bw * 0.12
        for k, _, c in basins:
            v = r["bas"].get(k, 0) / tot
            if v:
                body.append(f'<rect x="{bx:.1f}" y="{y1 - (acc + v) * (y1 - y0):.1f}" width="{bw * 0.76:.1f}" height="{v * (y1 - y0):.1f}" fill="{c}"/>')
            acc += v
        cx = bx + bw * 0.38
        body.append(_t(cx, y0 - 8, top_label(r), 16, INK, "middle"))
        body.append(_t(cx, y1 + 28, x_label(r), 16, SUB, "middle"))
    return _svg(W, H, body)


def _ne(lon: float, lat: float) -> tuple[float, float]:
    """Natural Earth 1 투영(단위 구)."""
    l = math.radians(lat)
    l2 = l * l
    l4 = l2 * l2
    x = math.radians(lon) * (0.8707 - 0.131979 * l2 + l4 * (-0.013791 + l4 * (0.003971 * l2 - 0.001529 * l4)))
    y = l * (1.007226 + l2 * (0.015085 + l4 * (-0.044475 + 0.028874 * l2 - 0.005916 * l4)))
    return x, y


def _gc(a, b, n=40):
    """두 경위도 사이 대권 위 점들."""
    la1, lo1, la2, lo2 = map(math.radians, (a[1], a[0], b[1], b[0]))
    p1 = (math.cos(la1) * math.cos(lo1), math.cos(la1) * math.sin(lo1), math.sin(la1))
    p2 = (math.cos(la2) * math.cos(lo2), math.cos(la2) * math.sin(lo2), math.sin(la2))
    om = math.acos(max(-1.0, min(1.0, sum(i * j for i, j in zip(p1, p2)))))
    if om < 1e-6:
        return [a, b]
    out = []
    for k in range(n + 1):
        t = k / n
        s1, s2 = math.sin((1 - t) * om) / math.sin(om), math.sin(t * om) / math.sin(om)
        x, y, z = (s1 * p1[i] + s2 * p2[i] for i in range(3))
        out.append((math.degrees(math.atan2(y, x)), math.degrees(math.atan2(z, math.hypot(x, y)))))
    return out


def fig_maps(d: dict) -> str:
    """최근 30년 부설 케이블망 6개 시점. 선 색 = 영국 주권 착지, 미국 주권 착지, 영미 직결, 기타. 원 크기 = 연결 수."""
    cols, cw, ch, gap = 3, 452, 300, 22
    W = cols * cw + (cols - 1) * gap + 20
    H = 60 + 2 * (ch + 70)
    body = _legend(10, 34, [("line", GB, "영국 주권 착지"), ("line", US, "미국 주권 착지"), ("line", BOTH, "영미 직결"), ("line", GRAY, "기타")])
    sx, sy = 2.7207, 1.4224   # Natural Earth 1 의 x, y 최대 반폭
    cen = d["cen"]
    mw0, mh0 = cw, cw * sy / sx

    def P0(lon, lat):
        x, y = _ne(lon, lat)
        return (x / sx + 1) / 2 * mw0, (1 - (y / sy + 1) / 2) * mh0

    # 육지와 지구 윤곽은 한 번만 정의하고 지도마다 <use>로 옮겨 쓴다(파일 크기).
    outline0 = [P0(-180, la) for la in range(-90, 91, 5)] + [P0(180, la) for la in range(90, -91, -5)]
    land_d = "".join("M" + " L".join("{:.1f},{:.1f}".format(*P0(lo, la)) for lo, la in ring) + "Z" for ring in d["land"])
    body.append('<defs><path id="shx-globe" d="M' + " L".join(f"{x:.1f},{y:.1f}" for x, y in outline0) + 'Z"/>'
                f'<path id="shx-land" d="{land_d}"/></defs>')
    ecol = {"G": GB, "U": US, "B": BOTH, "O": GRAY}
    for i, sn in enumerate(d["snaps"]):
        ox = 10 + (i % cols) * (cw + gap)
        oy = 60 + (i // cols) * (ch + 70)
        mw, mh = cw, cw * sy / sx
        mt = oy + 36

        def P(lon, lat, ox=ox, mt=mt, mw=mw, mh=mh):
            x, y = _ne(lon, lat)
            return ox + (x / sx + 1) / 2 * mw, mt + (1 - (y / sy + 1) / 2) * mh

        body.append(_t(ox, oy + 24, f'{sn["y"] - 29}~{sn["y"]}', 21, INK, weight="700"))
        # 색은 <use>에 둔다. 사이트 어두운 화면 CSS가 [fill=...] 선택자로 바꿔 칠할 수 있게(<defs> 안은 선택자가 닿지 않음).
        body.append(f'<use href="#shx-globe" fill="#f7fafc" stroke="#e2e8f0" transform="translate({ox},{mt:.1f})"/>'
                    f'<use href="#shx-land" fill="#e2e8f0" transform="translate({ox},{mt:.1f})"/>')
        for e in sorted(sn["edges"], key=lambda e: e["c"] != "O"):
            a, b = cen.get(e["a"]), cen.get(e["b"])
            if not a or not b:
                continue
            seg, segs = [], []
            prev = None
            for lo, la in _gc(a, b, 16):
                if prev is not None and abs(lo - prev) > 180:
                    segs.append(seg)
                    seg = []
                seg.append(P(lo, la))
                prev = lo
            segs.append(seg)
            wdt = min(1.0 + 0.5 * e["n"], 3.6)
            op = 0.45 if e["c"] == "O" else 0.85
            body += [_line(s, ecol[e["c"]], wdt, opacity=op) for s in segs]
        mx = max((n["d"] for n in sn["nodes"]), default=1)
        for n in sn["nodes"]:
            p = cen.get(n["k"])
            if not p:
                continue
            x, y = P(*p)
            c = GB if n["s"] == "GBR" else US if n["s"] == "USA" else "#4a5568"
            body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{1.4 + 6.5 * math.sqrt(n["d"] / mx):.1f}" fill="{c}" fill-opacity="0.85"/>')
        top = sorted(sn["nodes"], key=lambda n: -n["d"])[:3]
        body.append(_t(ox, mt + mh + 28, f'케이블 {sn["nc"]}건, 상위 ' + ", ".join(f'{n["k"]} {n["d"]}' for n in top), 16, SUB))
    return _svg(W, H, body)


def fig_maps_region(d: dict, lon=(95, 250), lat=(-48, 52), cols: int = 3, colors=None, legend=None, node_color=None, title_of=None,
                    foot_of=None, ko=None) -> str:
    """fig_maps 의 지역판(등장방형, 경도 0~360). 미-중 패널의 시기별 태평양 망 지도에 쓴다(2026-12-19).
    d["snaps"] = [{edges:[{a,b,n,c}], nodes:[{k,d}], nc, ...}], d["cen"] = 영역 중심 좌표, d["land"] = 육지 고리."""
    import math as _m
    n = len(d["snaps"])
    cw, gap = 452, 22
    k = _m.cos(_m.radians((lat[0] + lat[1]) / 2))
    ch = cw * (lat[1] - lat[0]) / ((lon[1] - lon[0]) * k)
    rows = (n + cols - 1) // cols
    W = cols * cw + (cols - 1) * gap + 20
    H = int(60 + rows * (ch + 80))
    colors = colors or {"U": US, "C": GB, "B": BOTH, "O": GRAY}
    body = _legend(10, 34, legend or [])

    def L(lo):
        return lo + 360 if lo < 0 else lo

    def P0(lo, la):
        return (L(lo) - lon[0]) / (lon[1] - lon[0]) * cw, (lat[1] - la) / (lat[1] - lat[0]) * ch

    parts = []
    for ring in d["land"]:
        los = [L(lo) for lo, _ in ring]
        if max(los) < lon[0] or min(los) > lon[1]:
            continue
        if max(los) - min(los) > 180:   # 경도 0 또는 180도에 걸친 고리는 건너뛴다(태평양 중심 지도에 필요 없음)
            continue
        parts.append("M" + " L".join("{:.1f},{:.1f}".format(*P0(lo, la)) for lo, la in ring) + "Z")
    body.append(f'<defs><clipPath id="rg-clip"><rect width="{cw}" height="{ch:.1f}"/></clipPath><path id="rg-land" d="{"".join(parts)}"/></defs>')
    cen = d["cen"]
    for i, sn in enumerate(d["snaps"]):
        ox = 10 + (i % cols) * (cw + gap)
        oy = 60 + (i // cols) * (ch + 80)
        mt = oy + 36

        def P(lo, la, ox=ox, mt=mt):
            x, y = P0(lo, la)
            return ox + x, mt + y

        body.append(_t(ox, oy + 24, title_of(sn) if title_of else str(sn.get("y", "")), 21, INK, weight="700"))
        body.append(f'<rect x="{ox}" y="{mt:.1f}" width="{cw}" height="{ch:.1f}" fill="#f7fafc" stroke="#e2e8f0"/>'
                    f'<g clip-path="url(#rg-clip)" transform="translate({ox},{mt:.1f})"><use href="#rg-land" fill="#e2e8f0"/></g>'
                    f'<clipPath id="rg-clip{i}"><rect x="{ox}" y="{mt:.1f}" width="{cw}" height="{ch:.1f}"/></clipPath><g clip-path="url(#rg-clip{i})">')
        mx = max((e["n"] for e in sn["edges"]), default=1)
        for e in sorted(sn["edges"], key=lambda e: e["c"] != "O"):
            a, b = cen.get(e["a"]), cen.get(e["b"])
            if not a or not b:
                continue
            (x1, y1), (x2, y2) = P(*a), P(*b)
            wdt = min(1.0 + 0.6 * e["n"], 4.2)
            op = 0.45 if e["c"] == "O" else 0.85
            body.append(_line([(x1, y1), (x2, y2)], colors[e["c"]], wdt, opacity=op))
        md = max((x["d"] for x in sn["nodes"]), default=1)
        for x in sn["nodes"]:
            p = cen.get(x["k"])
            if not p:
                continue
            px, py = P(*p)
            c = node_color(x["k"]) if node_color else SUB
            body.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{2 + 7 * math.sqrt(x["d"] / md):.1f}" fill="{c}" fill-opacity="0.85"/>')
        body.append("</g>")
        if foot_of:
            body.append(_t(ox, mt + ch + 28, foot_of(sn), 16, SUB))
    return _svg(W, H, body)


# ---- 영-미 시기별 주권국 망(미-중 패널의 태평양 망 그림과 같은 함수, subsea_pacific.svg) 2026-12-19 ----
KO = {"GBR": "영국", "USA": "미국", "FRA": "프랑스", "ITA": "이탈리아", "DNK": "덴마크", "ESP": "스페인", "NLD": "네덜란드",
      "PRT": "포르투갈", "JPN": "일본", "SGP": "싱가포르", "DEU": "독일", "CHN": "중국", "BRA": "브라질", "HAW*": "하와이", "WSM": "사모아"}
# 노드 = 1850~2026년 둘 이상의 주권국에 걸친 케이블 수 상위 12개 주권국(고정). 시기 = 해저케이블 기술 세대(전신, 동축 전화, 광섬유):
# TAT-1(1956)이 첫 대서양 전화 케이블, TAT-8(1988)이 첫 대서양 광케이블이다(atlantic-cable.com).
NET_PERIODS = {"1": [1850, 1955], "2": [1956, 1987], "3": [1988, 2026]}
NET_TITLES = {"1": "시기 1: 1850~1955년 전신 케이블", "2": "시기 2: 1956~1987년 동축 전화 케이블", "3": "시기 3: 1988~2026년 광케이블"}


def net_nodes(d: dict, n: int = 12) -> list[str]:
    cnt: dict[str, int] = {}
    for c in d["cables"]:
        sv = {s for _, s in c["e"]}
        if len(sv) > 1:
            for s in sv:
                cnt[s] = cnt.get(s, 0) + 1
    return [k for k, _ in sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))[:n]]


def pac_data(d: dict, metric: str = "count") -> dict:
    """subsea_pacific.svg 가 읽는 형식으로 바꾼다. metric = count(A, 케이블 수) | length(B, 길이 nm / (주권국 수 - 1))."""
    nodes = net_nodes(d)
    cables = []
    for c in d["cables"]:
        sv = sorted({s for _, s in c["e"]})
        major = [KO[s] for s in sv if s in nodes]
        if len(major) < 2:
            continue
        cables.append({"name": c["route"][:70], "rfs": c["y"], "major": major, "k": len(sv),
                       "tbps": 1.0 if metric == "count" else c.get("nm")})
    out = {"title": "1850년 이후 주요국 해저케이블 망", "nodes": [KO[s] for s in nodes], "periods": NET_PERIODS, "labels": {k: k for k in NET_PERIODS},
           "period_titles": NET_TITLES, "cables": cables, "pair": ["미국", "영국"], "pair_label": "영국–미국", "foot": [], "unit": "nm",
           "miss_label": "길이 미상", "width_label": "선 굵기 = 그 시기 전체 길이 중 비중"}
    if metric == "count":
        out["metric"] = "count"
    return out


def ghost_pairs(g: dict) -> list:
    """사라진 연결 사례 → (쌍, 케이블 수, 설명, 색). 규칙은 미-중 패널과 같다: 취소와 끝내 열리지 않은 착지 거부는 계획 주권국 쌍 전부,
    경로 변경은 빠진 주권국이 낀 쌍. 지연과 나중에 허가된 착지 거부는 그리지 않는다(표에만).
    자치령은 1931년 전까지 영국(기준과 같음), 하와이는 1898년 병합 전이라 별도."""
    RC = {"안보·전략": "#c53030", "혼합": "#dd6b20"}

    def sov(x):
        out = set()
        for s in x.split("/"):
            s = s.strip()
            out.add("GBR" if s in ("CAN", "AUS", "NZL") else s)
        return out

    acc: dict = {}
    for c in g["cases"]:
        plan = set().union(*[sov(p["iso3"]) for p in c["planned_landings"]])
        act = set().union(*[sov(p["iso3"]) for p in c["actual_landings"]]) if c["actual_landings"] else set()
        yr = c["actual_year"] if isinstance(c["actual_year"], int) else None
        if c["outcome"] == "지연" or (c["outcome"] == "착지 거부" and act >= plan - {"BRA"} and yr):
            continue
        if c["outcome"] == "경로 변경":
            drop = plan - act
            prs = {tuple(sorted((a, b))) for a in drop for b in plan if a != b}
        else:
            ps = sorted(plan)
            prs = {(a, b) for i, a in enumerate(ps) for b in ps[i + 1:]} - {tuple(sorted((a, b))) for a in act for b in act}
        for p in prs:
            acc.setdefault(p, []).append((c["id"], c["name"].split("(")[0].strip(), c["reason_class"]))
    res = []
    for (a, b), v in acc.items():
        rs = {r for *_, r in v}
        col = RC["안보·전략"] if "안보·전략" in rs else (RC["혼합"] if "혼합" in rs else "#718096")
        res.append(((KO.get(a, a), KO.get(b, b)), len(v), f"{KO.get(a, a)}–{KO.get(b, b)} 사라진 계획 {len(v)}건: " + ", ".join(f"{i} {n}" for i, n, _ in v), col))
    res.sort(key=lambda t: (t[3] != "#718096", t[1]))
    return res


def fig_ghost(pac, pdata: dict, built: dict, g: dict) -> str:
    """시기 1 망 위에 사라진 연결(점선). 원 위치와 크기는 망 그림 A와 같다. 망 밖 나라(브라질, 하와이, 사모아)는 바깥 고리에 둔다."""
    G = ghost_pairs(g)
    key = "1"
    nets = built["nets"]
    n = nets[key]
    fixed = dict(built["fixed"][key])
    pos = dict(built["pos"][key])
    extra = sorted({v for (a, b), *_ in G for v in (a, b)} - set(n["strength"]))
    cx, cy = fixed["_c"]
    rm = fixed["_rm"]
    ang = fixed["_ang"]
    step = 2 * math.pi / len(ang)
    near = {"하와이": "미국", "사모아": "미국", "브라질": "포르투갈"}
    used = {}
    strength = dict(n["strength"])
    part = dict(n["part"])
    for v in extra:
        base = ang[near.get(v, "미국")]
        k = used.get(near.get(v, "미국"), 0)
        used[near.get(v, "미국")] = k + 1
        t = base + step * (0.5 if k == 0 else -0.5)
        fixed[v] = (cx + rm * math.cos(t), cy + rm * math.sin(t))
        pos[v] = (0.0, 0.0)
        strength[v] = 0.0
    fake = dict(n, w={}, names={}, gray=True, strength=strength, part=part)
    smax = max(max(m["strength"].values()) for m in nets.values())   # A(케이블 수)와 같은 척도
    wmax = max(max(m["w"].values()) for m in nets.values())
    cab = {c["id"]: c["reason_class"] for c in g["cases"]}
    drawn = {i for *_, lab, _ in G for i in [s.split(" ")[0] for s in lab.split(": ", 1)[1].split(", ")]}
    sec = sum(1 for i in drawn if cab.get(i) == "안보·전략")
    W, H = 760, 800
    body = [f'<rect x="10" y="5" width="735" height="735" fill="#fafafa" stroke="#edf2f7" rx="10"/>']
    a, z = pdata["periods"][key]
    body.append(pac._panel(10, 5, 735, 735, f"계획 {a}~{z}년: 계획됐다가 사라진 연결", f"사라진 계획 {len(drawn)}건, 이 중 안보 사유 확인 {sec}건",
                           fake, pos, smax, wmax, {}, G, fixed))
    ly, lx = 772, 20
    for col, t in (("#c53030", "안보 사유 확인"), ("#dd6b20", "안보와 상업 사유가 섞임"), ("#718096", "사유 미상")):
        body.append(f'<line x1="{lx}" y1="{ly - 5}" x2="{lx + 44}" y2="{ly - 5}" stroke="{col}" stroke-width="4" stroke-dasharray="7 6"/>')
        body.append(_t(lx + 52, ly, t, 16, SUB))
        lx += 52 + 16 * len(t) + 30
    return _svg(W, H, body)


# ---- 파생값(dec, cent, snaps) 다시 계산: 주권국과 운영사 수정 뒤 2026-12-19에 썼다. 기존 시드 값을 그대로 재현함을 확인했다 ----
# cent = 주권국 단위 망(구간 착지 순서대로 이웃한 두 주권국을 잇는 선, 고립 노드 제외)의 정규화 매개 중심성(Brandes).
# snaps = 최근 30년 부설분 영역 단위 망(이웃 착지 쌍, 케이블마다 1건).
from collections import Counter, defaultdict, deque  # noqa: E402


def _chain(seq):
    return [(seq[i], seq[i + 1]) for i in range(len(seq) - 1)]


def betweenness(adj):
    V = list(adj)
    C = dict.fromkeys(V, 0.0)
    for s in V:
        S, P, sig, dist = [], defaultdict(list), dict.fromkeys(V, 0), dict.fromkeys(V, -1)
        sig[s], dist[s] = 1, 0
        Q = deque([s])
        while Q:
            v = Q.popleft(); S.append(v)
            for w in adj[v]:
                if dist[w] < 0:
                    dist[w] = dist[v] + 1; Q.append(w)
                if dist[w] == dist[v] + 1:
                    sig[w] += sig[v]; P[w].append(v)
        delta = dict.fromkeys(V, 0.0)
        while S:
            w = S.pop()
            for v in P[w]:
                delta[v] += sig[v] / sig[w] * (1 + delta[w])
            if w != s:
                C[w] += delta[w]
    n = len(V)
    f = 1.0 / ((n - 1) * (n - 2)) if n > 2 else 0.0
    return {v: c * f for v, c in C.items()}


def sov_adj(cables, y, W):
    adj = defaultdict(set)
    for c in cables:
        if y - W < c["y"] <= y:
            for (ta, sa), (tb, sb) in _chain(c["e"]):
                if sa != sb:
                    adj[sa].add(sb); adj[sb].add(sa)
    return adj


def cent_rows(cables, years, windows=(20, 30, 40), a="GBR", b="USA"):
    out = []
    for W in windows:
        for y in years:
            adj = sov_adj(cables, y, W)
            bc = betweenness(adj)
            out.append({"W": W, "y": y, "g": round(bc.get(a, 0.0), 3), "u": round(bc.get(b, 0.0), 3),
                        "dg": len(adj.get(a, ())), "du": len(adj.get(b, ()))})
    return out


def dec_rows(cables, old_dec):
    rows = defaultdict(list)
    for c in cables:
        rows[c["y"] // 10 * 10].append(c)
    out = []
    for r in old_dec:
        cs = rows[r["d"]]
        n = len(cs)
        new = dict(r)
        new["n"] = n
        for k in ("GBR", "USA"):
            new["s" + k] = round(sum(1 for c in cs if k in {x for _, x in c["e"]}) / n, 3)
            for f, key in (("op", "op"), ("sup", "sup")):
                xs = [c for c in cs if c[f]]
                new[key + k] = round(sum(c[f].count(k) / len(c[f]) for c in xs) / len(xs), 3) if xs else None
        out.append(new)
    return out


def snap(cables, y, W=30, variant=1):
    E, col, sov = Counter(), {}, {}
    nc = 0
    for c in cables:
        if y - W < c["y"] <= y:
            nc += 1
            for t, s in c["e"]:
                sov[t] = s
            seen = set()
            for (ta, sa), (tb, sb) in _chain(c["e"]):
                if ta == tb:
                    continue
                k = tuple(sorted((ta, tb)))
                if variant == 0 and k in seen:
                    continue
                seen.add(k)
                E[k] += 1
                ss = {sa, sb}
                cc = "B" if {"GBR", "USA"} <= ss else "G" if "GBR" in ss else "U" if "USA" in ss else "O"
                col[k] = cc
    nb = defaultdict(set)
    for (a, b) in E:
        nb[a].add(b); nb[b].add(a)
    nodes = [{"k": t, "d": len(nb[t]), "s": sov.get(t)} for t in sorted(nb, key=lambda t: -len(nb[t]))]
    edges = [{"a": a, "b": b, "n": n, "c": col[(a, b)]} for (a, b), n in E.items()]
    return {"y": y, "edges": edges, "nodes": nodes, "nc": nc}



if __name__ == "__main__":
    dd = load()
    out = Path("subsea_history_preview.html")
    out.write_text("<meta charset='utf-8'>" + "".join(f(dd) for f in (fig_shares, fig_cent, fig_basin, fig_maps)), encoding="utf-8")
    print(out.resolve())
