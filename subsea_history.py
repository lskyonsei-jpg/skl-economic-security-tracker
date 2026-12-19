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


def fig_shares(d: dict) -> str:
    """신규 케이블(10년 코호트)의 영국 대 미국 비중: 운영사, 제조사, 착지(당시 주권국). 속 빈 원은 Pike(2022)."""
    W, H = 1400, 470
    body = _legend(20, 34, [("line", GB, "영국"), ("line", US, "미국"), ("ring", SUB, "Pike(2022) 표 3.2, 3.3")])
    panels = [("운영사 국적", "opGBR", "opUSA", d["pike_own"]), ("제조사 국적", "supGBR", "supUSA", d["pike_sup"]),
              ("착지(당시 주권국)", "sGBR", "sUSA", None)]
    pw = 440
    for i, (title, kg, ku, pk) in enumerate(panels):
        x0, y0, x1, y1 = 20 + i * (pw + 30) + 56, 110, 20 + i * (pw + 30) + pw, H - 46

        def X(yr, x0=x0, x1=x1):
            return x0 + (yr - 1850) / (2030 - 1850) * (x1 - x0)

        def Y(v, y0=y0, y1=y1):
            return y1 - v * (y1 - y0)

        body.append(_t(x0 - 50, 84, title, 22, INK, weight="700"))
        body.append(f'<rect x="{X(1920):.1f}" y="{y0}" width="{X(1950) - X(1920):.1f}" height="{y1 - y0}" fill="#f7fafc"/>')
        body.append(_t((X(1920) + X(1950)) / 2, y0 + 20, "Pike 공백", 16, GRAY, "middle"))
        for v in (0, 0.2, 0.4, 0.6, 0.8, 1.0):
            body.append(f'<line x1="{x0}" y1="{Y(v):.1f}" x2="{x1}" y2="{Y(v):.1f}" stroke="{GRID}"/>')
            body.append(_t(x0 - 8, Y(v) + 6, f"{v * 100:.0f}%", 17, SUB, "end"))
        for yr in (1850, 1900, 1950, 2000):
            body.append(_t(X(yr), y1 + 28, yr, 17, SUB, "middle"))
        for k, c in ((kg, GB), (ku, US)):
            pts = [(X(r["d"] + 5), Y(r[k])) for r in d["dec"] if r.get(k) is not None]
            body.append(_line(pts, c, 3.2))
            body += [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.2" fill="{c}"/>' for x, y in pts]
        if pk:
            for code, c in (("GBR", GB), ("USA", US)):
                for yr, v in zip(pk["d"], pk[code]):
                    if v is not None:
                        body.append(f'<circle cx="{X(yr + 5):.1f}" cy="{Y(v / 100):.1f}" r="6" fill="none" stroke="{c}" stroke-width="1.8" stroke-opacity="0.8"/>')
    return _svg(W, H, body)


def fig_cent(d: dict) -> str:
    """주권국 간 중개 중심성: 선 = 최근 30년 부설분, 띠 = 20~40년 범위."""
    W, H = 1400, 520
    x0, y0, x1, y1 = 70, 70, 1370, H - 50
    body = _legend(20, 34, [("line", GB, "영국"), ("line", US, "미국")])
    body.append(_t(300, 34, "선: 최근 30년 부설분, 띠: 20~40년", 20, SUB))

    def X(yr):
        return x0 + (yr - 1870) / (2025 - 1870) * (x1 - x0)

    def Y(v):
        return y1 - v / 0.7 * (y1 - y0)

    for v in (0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7):
        body.append(f'<line x1="{x0}" y1="{Y(v):.1f}" x2="{x1}" y2="{Y(v):.1f}" stroke="{GRID}"/>')
        body.append(_t(x0 - 10, Y(v) + 6, f"{v:.1f}", 17, SUB, "end"))
    for yr in range(1870, 2026, 10):
        body.append(_t(X(yr), y1 + 30, yr, 17, SUB, "middle"))
    years = sorted({c["y"] for c in d["cent"]})
    for k, c in (("g", GB), ("u", US)):
        lo, hi = [], []
        for yr in years:
            vs = [q[k] for q in d["cent"] if q["y"] == yr]
            lo.append((X(yr), Y(min(vs))))
            hi.append((X(yr), Y(max(vs))))
        poly = " ".join(f"{x:.1f},{y:.1f}" for x, y in hi + lo[::-1])
        body.append(f'<polygon points="{poly}" fill="{c}" fill-opacity="0.13"/>')
        body.append(_line([(X(q["y"]), Y(q[k])) for q in d["cent"] if q["W"] == 30], c, 3.4))
    for yr, s in ((1910, "미국 1위 1910~1930"), (1995, "미국 1위 1995~")):
        body.append(f'<line x1="{X(yr):.1f}" y1="{y0 - 10}" x2="{X(yr):.1f}" y2="{y1}" stroke="{US}" stroke-dasharray="5,5" stroke-opacity="0.7"/>')
        body.append(_t(X(yr) + 8, y0 + 8, s, 19, US))
    return _svg(W, H, body)


def fig_basin(d: dict) -> str:
    """신규 국제 케이블(10년 코호트)의 해역 구성. 막대 위 = 대양횡단 수(대서양/태평양)."""
    W, H = 1400, 560
    x0, y0, x1, y1 = 70, 110, 1380, H - 46
    body = _legend(20, 34, [("box", c, n) for _, n, c in BASINS])
    rows = d["dec"]
    bw = (x1 - x0) / len(rows)
    for v in (0, 0.2, 0.4, 0.6, 0.8, 1.0):
        body.append(_t(x0 - 10, y1 - v * (y1 - y0) + 6, f"{v * 100:.0f}%", 17, SUB, "end"))
    body.append(_t(x0, 78, "막대 위 숫자: 대양횡단 케이블 수(대서양/태평양)", 19, SUB))
    for i, r in enumerate(rows):
        tot = sum(r["bas"].get(k, 0) for k, _, _ in BASINS) or 1
        acc = 0.0
        bx = x0 + i * bw + bw * 0.12
        for k, _, c in BASINS:
            v = r["bas"].get(k, 0) / tot
            if v:
                body.append(f'<rect x="{bx:.1f}" y="{y1 - (acc + v) * (y1 - y0):.1f}" width="{bw * 0.76:.1f}" height="{v * (y1 - y0):.1f}" fill="{c}"/>')
            acc += v
        cx = bx + bw * 0.38
        body.append(_t(cx, y0 - 8, f'{r["tro"].get("ATL", 0)}/{r["tro"].get("PAC", 0)}', 16, INK, "middle"))
        body.append(_t(cx, y1 + 28, f'{r["d"]}s', 16, SUB, "middle"))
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
        body.append(_t(ox, mt + mh + 28, f'케이블 {sn["nc"]}건, 연결 상위 ' + ", ".join(f'{n["k"]} {n["d"]}' for n in top), 16, SUB))
    return _svg(W, H, body)


if __name__ == "__main__":
    dd = load()
    out = Path("subsea_history_preview.html")
    out.write_text("<meta charset='utf-8'>" + "".join(f(dd) for f in (fig_shares, fig_cent, fig_basin, fig_maps)), encoding="utf-8")
    print(out.resolve())
