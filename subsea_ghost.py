"""패널 3: 유령 연결(계획됐다가 실현되지 않은 해저케이블 연결)을 여러 방식으로 그린다.

자료: data/seed/subsea_ghost_20261217.json
- events: TeleGeography 지도 저장소(github.com/telegeography/www.submarinecablemap.com 포크, 2011-09~2022-06 커밋 361개)에서
  케이블이 처음 '계획'으로 올라온 시점, 그때의 착지국과 개통 예정 연도를 뽑고, 2026-12 지도와 대조한 결과.
- detour: 케이블 경로 좌표에서 두 착지점 사이 최단 경로 길이 ÷ 대권 거리.
- map: 계획 경로(지도 저장소 2019~2021 좌표)와 실제 경로(2026-12 좌표), Natural Earth 50m 육지.
그림은 모두 표준 라이브러리로 SVG를 만든다.
"""
from __future__ import annotations

import html
import json
import math
import re
from pathlib import Path

SEED = Path(__file__).parent / "data" / "seed" / "subsea_ghost_20261217.json"
FONT = "'Malgun Gothic','Noto Sans KR','Apple SD Gothic Neo',sans-serif"
FATE = [("계획대로", "#a0aec0"), ("2년 이상 지연", "#ecc94b"), ("경로 수정", "#ed8936"), ("미완공", "#cbd5e0"), ("취소", "#c53030")]
FCOL = dict(FATE)
CN = "#c53030"
US = "#2b6cb0"


def load(path: Path = SEED) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _svg(W, H, body):
    inner = re.sub(r'font-size="([0-9.]+)"', r'style="font-size:\1px"', "".join(body))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
            f'style="font-family:{FONT};background:#fff;max-width:100%;height:auto;display:block">'
            f'<rect width="{W}" height="{H}" fill="#fff"/>{inner}</svg>')


def _t(x, y, s, size=16, fill="#2d3748", anchor="start", weight=400):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'font-weight="{weight}">{html.escape(str(s))}</text>')


RCOL = {"안보": "#c53030", "혼합": "#dd6b20"}


def ghost_pairs(d: dict) -> dict:
    """시기별로 사라진 국가쌍, 그 쌍을 계획했던 케이블 수, 사유 색."""
    out = {"1": {}, "2": {}}
    for g in d["ghost_pairs"]:
        k = tuple(sorted((g["a"], g["b"])))
        out[g["period"]].setdefault(k, []).append((g["cable"], g["reason"]))
    res = {}
    for p, m in out.items():
        res[p] = []
        for k, v in m.items():
            rs = {r for _, r in v}
            col = RCOL["안보"] if "안보" in rs else (RCOL["혼합"] if "혼합" in rs else "#718096")
            res[p].append((k, len(v), f"{k[0]}–{k[1]} 사라진 계획 {len(v)}건: " + ", ".join(c for c, _ in v), col))
        res[p].sort(key=lambda t: (t[3] != "#718096", t[1]))
    return res


# 1. 망 위의 유령 연결: 실제 망과 같은 자리에 사라진 연결만 그린다 ---------------------------
def fig_net(pac, pdata: dict, built: dict, d: dict) -> str:
    nets = built["nets"]
    smax = max(max(n["strength"].values()) / sum(n["strength"].values()) for n in nets.values())
    wmax = max(max(n["w"].values()) / sum(n["w"].values()) for n in nets.values())
    G = ghost_pairs(d)
    W, H = 1500, 800
    body = []
    for i, key in enumerate(("1", "2")):
        a, z = pdata["periods"][key]
        n = nets[key]
        fake = dict(n, w={}, names={}, gray=True)
        cab = {c["cable"]: c["reason"] for c in d["ghost_pairs"] if c["period"] == key}
        sec = sum(1 for r in cab.values() if r == "안보")
        sub = f"사라진 계획 {len(cab)}건, 이 중 안보 사유 확인 {sec}건"
        x0 = 10 + i * 745
        body.append(f'<rect x="{x0}" y="5" width="735" height="735" fill="#fafafa" stroke="#edf2f7" rx="10"/>')
        tot_s = sum(n["strength"].values())
        body.append(pac._panel(x0, 5, 735, 735, f"개통 예정 {a}~{z}년: 계획됐다가 사라진 연결", sub, fake, built["pos"][key],
                               smax * tot_s, wmax * sum(n["w"].values()), {}, G[key], (built.get("fixed") or {}).get(key)))
    ly = 775
    lx = 40
    for col, t in ((RCOL["안보"], "안보 사유 확인"), (RCOL["혼합"], "안보와 상업 사유가 섞임"), ("#718096", "상업 사유 또는 사유 미상")):
        body.append(f'<line x1="{lx}" y1="{ly - 5}" x2="{lx + 50}" y2="{ly - 5}" stroke="{col}" stroke-width="4" stroke-dasharray="7 6"/>')
        body.append(_t(lx + 58, ly, t, 16, "#4a5568"))
        lx += 58 + 16 * len(t) + 40
    body.append(_t(1460, ly, "선 굵기 = 그 국가쌍을 계획했던 케이블 수, 원 위치와 크기 = 위 실제 망과 같음", 15, "#718096", "end"))
    return _svg(W, H, body)


# 2. 계획과 실제의 시간표 ----------------------------------------------------------
def fig_timeline(d: dict) -> str:
    ev = [e for e in d["events"] if e["cn"] or e["fate"] != "계획대로"]
    ev.sort(key=lambda e: (e["cohort"], e["first"]))
    x0, x1, y0, rh = 300, 1450, 70, 27
    ya, yb = 2010, 2030
    X = lambda y: x0 + (y - ya) / (yb - ya) * (x1 - x0)
    W, H = 1500, y0 + rh * len(ev) + 90
    b = []
    for y in range(ya, yb + 1, 2):
        b.append(f'<line x1="{X(y):.1f}" y1="{y0 - 18}" x2="{X(y):.1f}" y2="{y0 + rh * len(ev)}" stroke="#edf2f7"/>')
        b.append(_t(X(y), y0 - 26, y, 14, "#718096", "middle"))
    b.append(f'<rect x="{X(2017):.1f}" y="{y0 - 18}" width="{X(2030) - X(2017):.1f}" height="{rh * len(ev) + 18}" fill="#fff5f5"/>')
    b.append(_t(X(2017) + 6, y0 - 44, "2017년 이후 미국 심사 강화", 14, CN, "start", 700))
    for i, e in enumerate(ev):
        y = y0 + rh * i + rh / 2
        fy = int(e["first"][:4]) if e["first"][0] != "≤" else 2011
        lab = e["short"] + (" (중국 포함)" if e["cn"] else "")
        b.append(_t(x0 - 12, y + 5, lab, 15, CN if e["cn"] else "#2d3748", "end", 700 if e["uscn"] else 400))
        col = FCOL[e["fate"]]
        end = e["rfs"] if e["rfs"] else (int(e["last"][:4]) if e["fate"] == "취소" else e["y0"])
        b.append(f'<line x1="{X(fy):.1f}" y1="{y:.1f}" x2="{X(max(end, e["y0"])):.1f}" y2="{y:.1f}" stroke="#e2e8f0" stroke-width="3"/>')
        b.append(f'<circle cx="{X(fy):.1f}" cy="{y:.1f}" r="4" fill="#718096"/>')
        b.append(f'<circle cx="{X(e["y0"]):.1f}" cy="{y:.1f}" r="7" fill="#fff" stroke="#4a5568" stroke-width="2"/>')
        if e["fate"] == "취소":
            cx = X(int(e["last"][:4]) + int(e["last"][5:7]) / 12)
            b.append(f'<path d="M{cx - 7:.1f},{y - 7:.1f} L{cx + 7:.1f},{y + 7:.1f} M{cx - 7:.1f},{y + 7:.1f} L{cx + 7:.1f},{y - 7:.1f}" stroke="{CN}" stroke-width="3"/>')
        elif e["rfs"] and e["status"] == "미완공":
            b.append(f'<circle cx="{X(e["rfs"]):.1f}" cy="{y:.1f}" r="7" fill="#fff" stroke="#a0aec0" stroke-width="2" stroke-dasharray="3 2"/>')
        elif e["rfs"]:
            b.append(f'<circle cx="{X(e["rfs"]):.1f}" cy="{y:.1f}" r="7" fill="{col}"/>')
    ly = y0 + rh * len(ev) + 40
    items = [("circle4", "지도에 처음 오른 해"), ("hollow", "처음 계획한 개통 연도"), ("fill", "실제 개통 연도"), ("plan", "지금 계획한 개통 연도"), ("x", "지도에서 삭제(취소)")]
    lx = 300
    for kind, t in items:
        if kind == "circle4":
            b.append(f'<circle cx="{lx}" cy="{ly - 5}" r="4" fill="#718096"/>')
        elif kind == "hollow":
            b.append(f'<circle cx="{lx}" cy="{ly - 5}" r="7" fill="#fff" stroke="#4a5568" stroke-width="2"/>')
        elif kind == "fill":
            b.append(f'<circle cx="{lx}" cy="{ly - 5}" r="7" fill="#ed8936"/>')
        elif kind == "plan":
            b.append(f'<circle cx="{lx}" cy="{ly - 5}" r="7" fill="#fff" stroke="#a0aec0" stroke-width="2" stroke-dasharray="3 2"/>')
        else:
            b.append(f'<path d="M{lx - 7},{ly - 12} L{lx + 7},{ly + 2} M{lx - 7},{ly + 2} L{lx + 7},{ly - 12}" stroke="{CN}" stroke-width="3"/>')
        b.append(_t(lx + 14, ly, t, 15, "#4a5568"))
        lx += 230
    return _svg(W, H, b)


# 3. 계획의 운명: 전후 비교 --------------------------------------------------------
def fate_table(d: dict) -> list:
    rows = []
    for post, plab in ((False, "2016년까지 발표"), (True, "2017~2022년 발표")):
        for cn, clab in ((True, "중국 포함 계획"), (False, "중국 없는 계획")):
            g = [e for e in d["events"] if e["post"] == post and e["cn"] == cn]
            rows.append({"label": f"{plab}, {clab}", "n": len(g), "fate": {f: sum(1 for e in g if e["fate"] == f) for f, _ in FATE},
                         "names": {f: [e["short"] for e in g if e["fate"] == f] for f, _ in FATE}})
    return rows


def fig_fate(d: dict) -> str:
    rows = fate_table(d)
    W, H = 1500, 120 + 80 * len(rows) + 30
    x0, x1 = 330, 1450
    b = []
    for i, r in enumerate(rows):
        y = 60 + i * 80 + (20 if i >= 2 else 0)
        b.append(_t(x0 - 14, y + 26, r["label"], 17, CN if "중국 포함" in r["label"] else "#2d3748", "end", 700))
        b.append(_t(x0 - 14, y + 48, f'{r["n"]}건', 14, "#718096", "end"))
        x = x0
        for f, c in FATE:
            n = r["fate"][f]
            if not n:
                continue
            w = (x1 - x0) * n / max(r["n"], 1)
            b.append(f'<rect x="{x:.1f}" y="{y}" width="{w - 2:.1f}" height="44" fill="{c}"><title>{html.escape(f + ": " + ", ".join(r["names"][f]))}</title></rect>')
            if w > 60:
                b.append(_t(x + w / 2, y + 28, f"{f} {n}", 15, "#fff" if f in ("취소", "경로 수정") else "#1a202c", "middle", 700))
            x += w
    ly = H - 24
    lx = x0
    for f, c in FATE:
        b.append(f'<rect x="{lx}" y="{ly - 14}" width="18" height="18" fill="{c}"/>')
        b.append(_t(lx + 26, ly, f, 15, "#4a5568"))
        lx += 170
    return _svg(W, H, b)


# 4. 지도: 사라진 경로와 대신 놓인 경로 ----------------------------------------------
def fig_map(d: dict) -> str:
    lo0, lo1, la0, la1 = 96, 245, -12, 50
    W = 1500
    sx = (W - 40) / (lo1 - lo0)
    H = int((la1 - la0) * sx * 1.12) + 60
    P = lambda lo, la: (20 + (lo - lo0) * sx, 20 + (la1 - la) * sx * 1.12)
    def path(pts):
        return "M" + " L".join(f"{P(*p)[0]:.1f},{P(*p)[1]:.1f}" for p in pts)
    m = d["map"]
    b = [f'<rect x="20" y="20" width="{W - 40}" height="{H - 80}" fill="#f7fafc"/>']
    for poly in m["land"]:
        b.append(f'<path d="{path(poly)} Z" fill="#e2e8f0" stroke="#cbd5e0" stroke-width="0.6"/>')
    b.append(f'<path d="{path(m["scs"])} Z" fill="{CN}" fill-opacity="0.07" stroke="{CN}" stroke-opacity="0.4" stroke-dasharray="4 4"/>')
    x, y = P(113.5, 12.5)
    b.append(_t(x, y, "남중국해", 17, CN, "middle", 700))
    style = {"built_scs": ("#a0aec0", "", 2.2), "built_new": (US, "", 3), "ghost": ("#1a202c", "9 7", 3)}
    for name, r in m["routes"].items():
        kind = r["kind"]
        if kind == "built":
            kind = "built_scs" if name in ("SJC2", "AAG", "TPE", "NCP") else "built_new"
        col, dash, sw = style[kind]
        for ln in r["lines"]:
            b.append(f'<path d="{path(ln)}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" '
                     f'{"stroke-dasharray=" + chr(34) + dash + chr(34) if dash else ""} stroke-opacity="0.9"><title>{html.escape(name)}</title></path>')
    for name, (lo, la, anc) in d["map_labels"].items():
        x, y = P(lo, la)
        b.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="15" fill="#1a202c" text-anchor="{anc}" paint-order="stroke" stroke="#fff" stroke-width="3">{html.escape(name)}</text>')
    ly = H - 22
    lx = 40
    for col, dash, sw, t in (("#1a202c", "9 7", 3, "계획됐다가 사라진 경로(PLCN 홍콩 구간, HKA, BtoBE, HK-G, CAP-1)"),
                             (US, "", 3, "2017년 이후 미국이 새로 연 경로(PLCN, Echo, Bifrost, Apricot)"),
                             ("#a0aec0", "", 2.2, "남중국해를 지나는 경로(TPE, AAG, NCP, SJC2)")):
        b.append(f'<line x1="{lx}" y1="{ly - 5}" x2="{lx + 46}" y2="{ly - 5}" stroke="{col}" stroke-width="{sw}" {"stroke-dasharray=" + chr(34) + dash + chr(34) if dash else ""}/>')
        b.append(_t(lx + 54, ly, t, 15, "#4a5568"))
        lx += 54 + 9.2 * len(t) + 40
    return _svg(W, H, b)


# 5. 우회 거리 -------------------------------------------------------------------
def fig_detour(d: dict) -> str:
    rows = d["detour"]
    groups = []
    for r in rows:
        if not groups or groups[-1][0] != r["pair"]:
            groups.append((r["pair"], []))
        groups[-1][1].append(r)
    W = 1500
    H = 70 + sum(36 * len(g) + 50 for _, g in groups) + 30
    x0, x1 = 360, 1300
    rmax = 1.5
    X = lambda v: x0 + (v - 1.0) / (rmax - 1.0) * (x1 - x0)
    b = []
    for v in (1.0, 1.1, 1.2, 1.3, 1.4, 1.5):
        b.append(f'<line x1="{X(v):.1f}" y1="40" x2="{X(v):.1f}" y2="{H - 40}" stroke="#edf2f7"/>')
        b.append(_t(X(v), 32, f"{v:.1f}배", 14, "#718096", "middle"))
    y = 56
    for pair, g in groups:
        b.append(_t(40, y + 22, pair, 18, "#1a202c", "start", 700))
        y += 34
        for r in g:
            col = {"남중국해 경유": "#a0aec0", "남중국해 우회": US, "계획(사라짐)": "#1a202c", "실제": US}[r["route"]]
            b.append(_t(x0 - 14, y + 18, f'{r["label"]}', 15, "#2d3748", "end"))
            b.append(f'<rect x="{x0}" y="{y + 3}" width="{X(r["ratio"]) - x0:.1f}" height="22" fill="{col}" '
                     f'{"fill-opacity=" + chr(34) + "0.35" + chr(34) if r["route"] == "계획(사라짐)" else ""}/>')
            b.append(_t(X(r["ratio"]) + 8, y + 19, f'{r["ratio"]:.2f}배, {r["path"]:,} km', 15, "#2d3748"))
            y += 36
        y += 16
    return _svg(W, H, b)
