"""패널 3 보조: 태평양 주요국 해저케이블 망 (Hafner-Burton, Kahler, Montgomery 2009 Figure 1 형식).

노드 = 주요국(홍콩은 중국, 괌·북마리아나는 미국에 포함), 선 = 두 나라가 같은 케이블에 착지.
선 굵기 = 해당 시기에 개통한 케이블들의 설계 용량 합(Tbps). 누적이 아니라 시기별로 따로 계산.
시기 1 = 2008~2018 개통(미중 직결 케이블이 마지막으로 개통된 해까지), 시기 2 = 2019~2026 개통.
시기 2는 미국 착지 케이블과 중국 착지 케이블을 각각 따로 그린다.
"""
from __future__ import annotations
import html, json, math
from pathlib import Path

SEED = Path(__file__).parent / "data" / "seed" / "subsea_pacific_20261217.json"
FONT = "'Malgun Gothic','Noto Sans KR','Apple SD Gothic Neo',sans-serif"


def load(path: Path = SEED) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def edges(cables: list[dict], nodes: list[str]) -> dict[tuple[str, str], float]:
    e: dict[tuple[str, str], float] = {}
    for c in cables:
        if c.get("tbps") is None:
            continue
        ms = sorted(m for m in set(c["major"]) if m in nodes)
        for i, a in enumerate(ms):
            for b in ms[i + 1:]:
                e[(a, b)] = e.get((a, b), 0.0) + c["tbps"]
    return e


def subsets(data: dict) -> dict[str, list[dict]]:
    p1, p2 = data["periods"]["1"], data["periods"]["2"]
    rel = [c for c in data["cables"] if c["us"] or c["cn"]]
    return {
        "p1": [c for c in rel if p1[0] <= c["rfs"] <= p1[1]],
        "p2us": [c for c in rel if p2[0] <= c["rfs"] <= p2[1] and c["us"]],
        "p2cn": [c for c in rel if p2[0] <= c["rfs"] <= p2[1] and c["cn"]],
    }


def width(v: float, wmax: float) -> float:
    return 1.0 + 15.0 * v / wmax


def _panel(x0: float, y0: float, w: float, h: float, title: str, sub: str, e: dict, data: dict, wmax: float) -> str:
    pos, nodes = data["pos"], data["nodes"]
    P = {n: (x0 + 70 + pos[n][0] * (w - 140), y0 + 90 + pos[n][1] * (h - 150)) for n in nodes}
    used = {n for k in e for n in k}
    s = [f'<text x="{x0 + w / 2:.0f}" y="{y0 + 30}" text-anchor="middle" font-size="19" font-weight="700" fill="#1a202c">{html.escape(title)}</text>',
         f'<text x="{x0 + w / 2:.0f}" y="{y0 + 54}" text-anchor="middle" font-size="13" fill="#4a5568">{html.escape(sub)}</text>']
    for (a, b), v in sorted(e.items(), key=lambda kv: kv[1]):
        (x1, y1), (x2, y2) = P[a], P[b]
        sw = width(v, wmax)
        col = "#7b3fb5" if {a, b} == {"미국", "중국"} else "#111"
        s.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="{sw:.1f}" stroke-linecap="round" opacity="0.9"/>')
    placed = [(x, y) for x, y in P.values()]
    for (a, b), v in sorted(e.items(), key=lambda kv: -kv[1]):
        (x1, y1), (x2, y2) = P[a], P[b]
        best = None
        for t in (0.5, 0.38, 0.62, 0.28, 0.72, 0.45, 0.55):
            mx, my = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
            d = min((abs(mx - px) / 60) ** 2 + (abs(my - py) / 24) ** 2 for px, py in placed)
            if best is None or d > best[0]:
                best = (d, mx, my)
            if d > 1.0:
                break
        _, mx, my = best
        placed.append((mx, my))
        lab = f"{v:.0f}" if v >= 10 else f"{v:.1f}"
        col = "#5b2a8c" if {a, b} == {"미국", "중국"} else "#1a202c"
        s.append(f'<text x="{mx:.1f}" y="{my + 4:.1f}" text-anchor="middle" font-size="12.5" font-weight="700" fill="{col}" paint-order="stroke" stroke="#fff" stroke-width="4">{lab}</text>')
    for n in nodes:
        x, y = P[n]
        fill = {"미국": "#dbe7f5", "중국": "#f8dcd8"}.get(n, "#fff")
        on = n in used
        dash = '' if on else 'stroke-dasharray="3 3"'
        s.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="46" ry="21" fill="{fill if on else "#fff"}" stroke="{"#111" if on else "#cbd5e0"}" stroke-width="{1.8 if on else 1.2}" {dash}/>')
        s.append(f'<text x="{x:.1f}" y="{y + 5:.1f}" text-anchor="middle" font-size="15" fill="{"#111" if on else "#a0aec0"}" font-weight="{700 if n in ("미국", "중국") else 400}">{html.escape(n)}</text>')
    return "".join(s)


def svg(data: dict, standalone: bool = True) -> str:
    sub = subsets(data)
    E = {k: edges(v, data["nodes"]) for k, v in sub.items()}
    wmax = max(max(e.values()) for e in E.values() if e)
    p1, p2 = data["periods"]["1"], data["periods"]["2"]
    W, H = 1500, 640
    top = 70 if standalone else 0
    H += top
    body = []
    if standalone:
        body.append(f'<text x="30" y="44" font-size="25" font-weight="700" fill="#1a202c">{html.escape(data["title"])}</text>')
    body.append(f'<rect x="10" y="{top + 5}" width="560" height="{H - top - 60}" fill="#f7f7f8" rx="8"/>')
    body.append(f'<rect x="590" y="{top + 5}" width="900" height="{H - top - 60}" fill="#f7f7f8" rx="8"/>')
    n1, n2u, n2c = len(sub["p1"]), len(sub["p2us"]), len(sub["p2cn"])
    body.append(_panel(10, top + 5, 560, H - top - 60, f"시기 1: {p1[0]}~{p1[1]} 개통", f"미국 또는 중국에 착지하는 케이블 {n1}건", E["p1"], data, wmax))
    body.append(_panel(590, top + 5, 450, H - top - 60, f"시기 2: {p2[0]}~{p2[1]} 개통, 미국 착지", f"케이블 {n2u}건", E["p2us"], data, wmax))
    body.append(_panel(1040, top + 5, 450, H - top - 60, f"시기 2: {p2[0]}~{p2[1]} 개통, 중국 착지", f"케이블 {n2c}건", E["p2cn"], data, wmax))
    body.append(f'<line x1="1040" y1="{top + 75}" x2="1040" y2="{H - 70}" stroke="#a0aec0" stroke-dasharray="6 5"/>')
    lx = W - 390 if standalone else 30
    body.append(f'<text x="{lx}" y="{H - 40}" font-size="12.5" fill="#4a5568">선 굵기(Tbps)</text>')
    for j, v in enumerate((50, 200, 500)):
        x = lx + 125 + j * 85
        body.append(f'<line x1="{x}" y1="{H - 44}" x2="{x + 40}" y2="{H - 44}" stroke="#111" stroke-width="{width(v, wmax):.1f}"/>'
                    f'<text x="{x + 20}" y="{H - 22}" text-anchor="middle" font-size="12" fill="#4a5568">{v}</text>')
    for i, line in enumerate(data["foot"] if standalone else []):
        body.append(f'<text x="30" y="{H - 34 + 18 * i}" font-size="12.5" fill="#718096">{html.escape(line)}</text>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
            f'style="font-family:{FONT};background:#fff;max-width:100%;height:auto;display:block"><rect width="{W}" height="{H}" fill="#fff"/>{"".join(body)}</svg>')


def table(data: dict) -> list[dict]:
    sub = subsets(data)
    rows = []
    for k, lab in (("p1", "시기 1"), ("p2us", "시기 2 미국 착지"), ("p2cn", "시기 2 중국 착지")):
        for c in sorted(sub[k], key=lambda c: (c["rfs"], c["name"])):
            rows.append({"panel": lab, **c})
    return rows





