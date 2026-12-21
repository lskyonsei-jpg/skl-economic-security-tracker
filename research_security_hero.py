"""Research Security 패널 첫 화면 그림(assets/img/research_security_hero.svg)을 만든다(2026-12-21).

생각: 연구는 열린 흐름이고, 안전 → 보안 → 안보로 갈수록 막(膜)이 촘촘해진다. 세 겹의 유리막을 세우고 구멍 크기를 9, 6, 4로 줄였다.
가는 빛줄기는 막마다 일부만 통과하고, 못 지나간 줄기는 막 앞에서 꺾여 호박색 불꽃으로 끝난다.
난수는 고정 씨앗이라 다시 만들어도 같다. 실행: python research_security_hero.py
"""
from __future__ import annotations

import math
import random
from pathlib import Path

OUT = Path(__file__).parent / "assets" / "img" / "research_security_hero.svg"
W, H = 1600, 900
MEM = [(840, 9.0, 1.00, "#9cc8ff"), (1060, 6.0, 0.62, "#b9dcff"), (1280, 4.0, 0.30, "#e7ecf3")]   # x, 구멍 반지름, 통과율, 색
AMBER = "#f3a77e"
ICE = "#9cc8ff"


SHEAR = 0.11


def mx_at(mx: float, y: float) -> float:
    """막은 위로 갈수록 오른쪽으로 기운 판이다(깊이감)."""
    return mx + (y - H / 2) * SHEAR + 26 * math.sin(y / 170.0)


def holes(r: float) -> list[float]:
    gap = r * 3.1
    n = int((H - 100) / gap)
    return [50 + i * gap for i in range(n + 1)]


def bez(p0, p1, p2, p3, n: int = 30):
    pts = []
    for i in range(n + 1):
        t = i / n
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t ** 2, t ** 3
        pts.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return pts


def path(pts) -> str:
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)


def build() -> str:
    rnd = random.Random(20261221)
    body: list[str] = []
    defs = ('<defs><filter id="g" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3.2"/></filter>'
            '<filter id="G" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="14"/></filter>'
            f'<linearGradient id="pane" x1="0" x2="1"><stop offset="0" stop-color="{ICE}" stop-opacity="0"/><stop offset=".5" stop-color="{ICE}" stop-opacity=".13"/><stop offset="1" stop-color="{ICE}" stop-opacity="0"/></linearGradient>'
            '<linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".22" stop-color="#fff" stop-opacity="1"/></linearGradient>'
            f'<mask id="m"><rect width="{W}" height="{H}" fill="url(#fade)"/></mask></defs>')
    ys = [i * 15 for i in range(H // 15 + 1)]
    for mx, r, _, col in MEM:
        pane = " ".join(f"{mx_at(mx, y) - 22:.1f},{y}" for y in ys) + " " + " ".join(f"{mx_at(mx, y) + 22:.1f},{y}" for y in reversed(ys))
        body.append(f'<polygon points="{pane}" fill="url(#pane)"/>')
        body.append(f'<path d="{path([(mx_at(mx, y), y) for y in ys])}" fill="none" stroke="{col}" stroke-opacity=".3" stroke-width="1"/>')
        for hy in holes(r):
            x = mx_at(mx, hy)
            body.append(f'<ellipse cx="{x:.1f}" cy="{hy:.1f}" rx="{r * 0.72:.1f}" ry="{r}" fill="#05070a" stroke="{col}" stroke-opacity=".6" stroke-width="1.1"/>')
    n = 170
    tx, ty = 1500, 450
    streams = []
    g = []
    for i in range(n):
        y0 = min(max(rnd.gauss(H / 2, 190), 70), H - 70)
        x = rnd.uniform(240, 330)
        y = y0
        out = [(x, y)]
        alive = True
        wob = rnd.uniform(-70, 70)
        for k, (mx, r, rate, col) in enumerate(MEM):
            hy = min(holes(r), key=lambda h: abs(h - y))
            hx = mx_at(mx, hy)
            if rnd.random() <= rate:
                seg = bez((x, y), (x + (hx - x) * .35, y + wob), (x + (hx - x) * .7, hy - wob * .4), (hx, hy))
                out += seg[1:]
                x, y = hx, hy
            else:
                d = rnd.choice((-1, 1))
                bx, by = hx - r * 1.2, hy
                seg = bez((x, y), (x + (bx - x) * .4, y + wob), (bx - 60, by), (bx, by))
                end = bez((bx, by), (bx + 14, by + d * 18), (bx - 10, by + d * 50), (bx - rnd.uniform(20, 60), by + d * rnd.uniform(70, 140)))
                out += seg[1:]
                cut = len(out) - 1
                out += end[1:]
                streams.append((out, False, end[-1], cut))
                alive = False
                break
        if alive:
            seg = bez((x, y), (x + 150, y + (ty - y) * .05), (tx - 200, ty + (y - ty) * .3), (tx, ty + (y - ty) * .1))
            out += seg[1:]
            streams.append((out, True, out[-1], len(out) - 1))
    lines = []
    for pts, ok, end, cut in streams:
        if ok:
            lines.append(f'<path d="{path(pts)}" fill="none" stroke="#e7ecf3" stroke-opacity=".34" stroke-width=".9" stroke-linejoin="round"/>')
        else:
            lines.append(f'<path d="{path(pts[:cut + 1])}" fill="none" stroke="#cfe0f5" stroke-opacity=".28" stroke-width=".9" stroke-linejoin="round"/>')
            lines.append(f'<path d="{path(pts[cut:])}" fill="none" stroke="{AMBER}" stroke-opacity=".6" stroke-width="1" stroke-linejoin="round"/>')
            lines.append(f'<circle cx="{end[0]:.1f}" cy="{end[1]:.1f}" r="2.2" fill="{AMBER}"/>')
            if rnd.random() < .4:
                lines.append(f'<circle cx="{end[0]:.1f}" cy="{end[1]:.1f}" r="10" fill="{AMBER}" fill-opacity=".5" filter="url(#g)"/>')
    body.append('<g mask="url(#m)">' + "".join(lines) + "</g>")
    body.append(f'<circle cx="{tx}" cy="{ty}" r="60" fill="#e7ecf3" fill-opacity=".25" filter="url(#G)"/>')
    body.append(f'<circle cx="{tx}" cy="{ty}" r="5" fill="#fff"/>')
    for _ in range(40):   # 먼지 같은 빛
        body.append(f'<circle cx="{rnd.uniform(300, 1550):.0f}" cy="{rnd.uniform(20, 880):.0f}" r="{rnd.uniform(.8, 2.4):.1f}" fill="#e7ecf3" fill-opacity="{rnd.uniform(.1, .35):.2f}"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">' + defs + "".join(body) + "</svg>")


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(build(), encoding="utf-8")
    print(f"{OUT} {OUT.stat().st_size / 1024:.0f}KB")


if __name__ == "__main__":
    main()
