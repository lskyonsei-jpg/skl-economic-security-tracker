"""패널 3 맨 위 그림: 태평양 주요국 해저케이블 망. 시기 1(미중 직결 있음), 2-1(직결 끊김 후 개통), 2-2(2-1 + TeleGeography 계획 케이블).

노드 = 주요 12개국(홍콩은 중국, 괌·북마리아나·미국령 사모아는 미국에 포함).
링크 = 두 나라가 같은 케이블에 착지. 값 = 그 시기에 개통한 케이블 설계 용량(Tbps)을 (케이블 착지국 수 − 1)로 나눠 더한 것
(Newman 2001의 공저 망 가중 방식: 케이블 하나가 한 나라에 주는 몫의 합이 그 케이블 용량과 같아진다). 누적이 아니라 시기별.
배치 = 가중 힘-기반 배치(Fruchterman & Reingold 1991), 색 = 가중 Louvain 군집(Blondel et al. 2008), 노드 크기 = 연결강도.
"""
from __future__ import annotations
import html, itertools, json, math, random, re
from collections import defaultdict
from pathlib import Path

import subsea_graph as core

SEED = Path(__file__).parent / "data" / "seed" / "subsea_pacific_20261217.json"
FONT = "'Malgun Gothic','Noto Sans KR','Apple SD Gothic Neo',sans-serif"
SMAX = WMAX = 1.0
PALETTE = ["#4e79a7", "#e15759", "#59a14f", "#edc948", "#b07aa1", "#76b7b2", "#f28e2b"]


def load(path: Path = SEED) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def period_all(data: dict, key: str) -> list[dict]:
    """그 시기 케이블 전체(용량 미상 포함). with_planned 에 든 시기만 계획(planned) 케이블을 넣는다."""
    a, b = data["periods"][key]
    plan = key in data.get("with_planned", ())
    return [c for c in data["cables"] if a <= c["rfs"] <= b and (plan or not c.get("planned"))]


def period_cables(data: dict, key: str) -> list[dict]:
    return [c for c in period_all(data, key) if c.get("tbps") is not None]


def count_version(data: dict) -> dict:
    """A 버전: 선 값 = 두 나라가 함께 착지한 케이블 수(용량을 쓰지 않아 용량 미공개 케이블도 모두 넣는다).
    출처는 TeleGeography 한 곳(착지국, 개통 연도)으로 끝난다. B 버전(설계 용량)과 같은 틀로 그린다."""
    out = json.loads(json.dumps(data))
    out["metric"] = "count"
    for c in out["cables"]:
        c["tbps_design"], c["tbps"] = c.get("tbps"), 1.0
    return out


def is_count(data: dict) -> bool:
    return data.get("metric") == "count"


def label(data: dict, key: str) -> str:
    return data.get("labels", {}).get(key, key)


def network(cables: list[dict], nodes: list[str], fractional: bool = True, unit: str = "Tbps") -> dict:
    w: dict[tuple[str, str], float] = defaultdict(float)
    names: dict[tuple[str, str], list[str]] = defaultdict(list)
    for c in cables:
        ms = sorted(m for m in set(c["major"]) if m in nodes)
        share = c["tbps"] / max(1, c["k"] - 1) if fractional else c["tbps"]
        for i, x in enumerate(ms):
            for y in ms[i + 1:]:
                w[(x, y)] += share
                names[(x, y)].append(c["name"])
    adj: dict[str, dict[str, float]] = {n: {} for n in nodes}
    for (x, y), v in w.items():
        adj[x][y] = v; adj[y][x] = v
    strength = {n: sum(adj[n].values()) for n in nodes}
    live = {n: nb for n, nb in adj.items() if nb}
    # Louvain 은 노드 순서에 따라 결과가 달라질 수 있어 난수 50개로 돌려 모듈성이 가장 높은 분할을 쓴다(B 버전은 50번 모두 같은 결과).
    part, best = {}, None
    for sd in range(50) if live else ():
        p = core.louvain(live, seed=sd)
        q = core.modularity(live, p)
        if best is None or q > best + 1e-12:
            part, best = p, q
    return {"w": dict(w), "names": dict(names), "adj": adj, "strength": strength, "part": part, "unit": unit,
            "q": core.modularity(live, part) if live else 0.0}


def layout(adj: dict, init: dict | None = None, seed: int = 7, iters: int = 700) -> dict[str, tuple[float, float]]:
    """가중 Fruchterman-Reingold. 가중치는 log1p로 눌러 큰 케이블 하나가 배치를 독점하지 않게 한다."""
    rng = random.Random(seed)
    nodes = list(adj)
    n = len(nodes)
    wmax = max([max(nb.values()) for nb in adj.values() if nb] or [1.0])
    W = {(a, b): math.log1p(v) / math.log1p(wmax) for a in adj for b, v in adj[a].items()}
    pos = {v: list(init[v]) if init and v in init else [rng.random() - .5, rng.random() - .5] for v in nodes}
    k = 0.8 * math.sqrt(1.0 / n)
    t = 0.12
    for it in range(iters):
        disp = {v: [0.0, 0.0] for v in nodes}
        for i, a in enumerate(nodes):
            for b in nodes[i + 1:]:
                dx, dy = pos[a][0] - pos[b][0], pos[a][1] - pos[b][1]
                d = math.hypot(dx, dy) or 1e-4
                f = k * k / d
                w = W.get((a, b), 0.0)
                f -= w * d * d / k * 1.6
                disp[a][0] += dx / d * f; disp[a][1] += dy / d * f
                disp[b][0] -= dx / d * f; disp[b][1] -= dy / d * f
        for v in nodes:
            disp[v][0] -= pos[v][0] * 0.9 * k; disp[v][1] -= pos[v][1] * 0.9 * k   # 중심 인력(떨어진 노드가 멀리 가지 않게)
            dl = math.hypot(*disp[v]) or 1e-9
            step = min(dl, t)
            pos[v][0] += disp[v][0] / dl * step; pos[v][1] += disp[v][1] / dl * step
        t = max(0.002, t * 0.992)
    return {v: (p[0], p[1]) for v, p in pos.items()}


PAIR = ("미국", "중국")   # 경쟁 쌍. 영-미 패널은 자료에 "pair": ["미국", "영국"] 을 두고 같은 함수를 쓴다(2026-12-19).


def pair_of(data: dict) -> tuple[str, str]:
    return tuple(data.get("pair", PAIR))


def colors(net: dict) -> dict[str, str]:
    """미국이 속한 군집 = 파랑, 경쟁국(기본 중국)이 속한 군집 = 빨강(같으면 보라), 나머지 군집은 모두 초록."""
    part = net["part"]
    groups = defaultdict(list)
    for v, c in part.items():
        groups[c].append(v)
    col = {}
    pa, pb = net.get("pair", PAIR)
    us, cn = part.get(pa), part.get(pb)
    if us is not None and us == cn:
        col[us] = "#8e6bb8"
    else:
        if us is not None: col[us] = PALETTE[0]
        if cn is not None: col[cn] = PALETTE[1]
    for c in groups:            # 미국·중국이 없는 군집은 구분할 필요가 없어 모두 초록 하나로 칠한다
        col.setdefault(c, PALETTE[2])
    return {v: col[c] for v, c in part.items()}


def _place(pos, strength, R, LW, x0, y0, w, h):
    """힘 기반 좌표를 패널 화면 좌표로 옮기고 원과 이름이 겹치지 않게 밀어낸다."""
    core_nodes = [v for v in pos if strength[v] >= 0.12 * max(strength.values())] or list(pos)   # 약한 노드는 가장자리로 밀려도 되게 핵심 노드 기준으로 맞춘다
    xs = [pos[v][0] for v in core_nodes]; ys = [pos[v][1] for v in core_nodes]
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    sc = min((w - 150) / ((max(xs) - min(xs)) or 1), (h - 170) / ((max(ys) - min(ys)) or 1))
    P = {v: [x0 + w / 2 + (p[0] - cx) * sc, y0 + 95 + (h - 150) / 2 + (p[1] - cy) * sc] for v, p in pos.items()}
    for _ in range(300):   # 화면 좌표에서 원과 이름이 겹치지 않게 밀어낸다
        moved = False
        vs = list(P)
        for i, a in enumerate(vs):
            for b in vs[i + 1:]:
                dx, dy = P[b][0] - P[a][0], P[b][1] - P[a][1]
                d = math.hypot(dx, dy) or 0.01
                need = R[a] + R[b] + 46
                if d < need:
                    m = (need - d) / 2
                    P[a][0] -= dx / d * m; P[a][1] -= dy / d * m
                    P[b][0] += dx / d * m; P[b][1] += dy / d * m
                    moved = True
                # 원+이름(원 아래)을 감싸는 상자끼리 겹치지 않게 밀어낸다
                ha, hb = max(R[a], LW[a] / 2), max(R[b], LW[b] / 2)
                ta, ba_ = P[a][1] - R[a], P[a][1] + R[a] + 28
                tb, bb_ = P[b][1] - R[b], P[b][1] + R[b] + 28
                ox = ha + hb + 8 - abs(P[a][0] - P[b][0])
                oy = min(ba_, bb_) - max(ta, tb) + 4
                if ox > 0 and oy > 0:
                    if ox < oy:
                        sgn = 1 if P[b][0] >= P[a][0] else -1
                        P[a][0] -= sgn * ox / 2; P[b][0] += sgn * ox / 2
                    else:
                        sgn = 1 if P[b][1] >= P[a][1] else -1
                        P[a][1] -= sgn * oy / 2; P[b][1] += sgn * oy / 2
                    moved = True
        for v in vs:
            P[v][0] = min(max(P[v][0], x0 + 20 + max(R[v], LW[v] / 2)), x0 + w - 20 - max(R[v], LW[v] / 2))
            P[v][1] = min(max(P[v][1], y0 + 90 + R[v]), y0 + h - 70 - R[v])
        if not moved:
            break

    return P


def _panel(x0, y0, w, h, title, sub, net, pos, smax, wmax, ncab=None, ghost=None, fixed=None) -> str:
    ncab = ncab or {}
    R = {v: (6 + 20 * math.sqrt(net["strength"][v] / smax)) if net["strength"][v] else 5 for v in pos}
    ncab_ = ncab or {}
    LW = {v: (len(v) + (8 if ncab_.get(v) == 1 else 0)) * (16 + 8 * math.sqrt(net["strength"][v] / smax)) * 0.95 for v in pos}
    if fixed:   # 중심성 원형 배치(radial_positions)
        P = {v: [x0 + fixed[v][0], y0 + fixed[v][1]] for v in pos}
        if "_c" in fixed:   # 원끼리 겹치면 중심성이 낮은 쪽을 같은 방향으로 바깥으로만 밀어낸다(방향과 순서는 그대로)
            cx_, cy_ = x0 + fixed["_c"][0], y0 + fixed["_c"][1]
            vs = sorted(P, key=lambda v: -net["strength"][v])
            for _ in range(60):
                moved = False
                for i, a in enumerate(vs):
                    for b in vs[i + 1:]:
                        need = R[a] + R[b] + 16
                        d = math.hypot(P[a][0] - P[b][0], P[a][1] - P[b][1])
                        if d < need:
                            ux, uy = P[b][0] - cx_, P[b][1] - cy_
                            ul = math.hypot(ux, uy) or 1.0
                            P[b][0] += ux / ul * (need - d) * 1.05; P[b][1] += uy / ul * (need - d) * 1.05
                            moved = True
                if not moved:
                    break
    else:
        P = _place(pos, net["strength"], R, LW, x0, y0, w, h)
    col = colors(net) if not net.get("gray") else {v: "#cbd5e0" for v in P}
    s = [f'<text x="{x0 + w / 2:.0f}" y="{y0 + 40}" text-anchor="middle" font-size="22" font-weight="700" fill="#1a202c">{html.escape(title)}</text>',
         f'<text x="{x0 + w / 2:.0f}" y="{y0 + 74}" text-anchor="middle" font-size="{17 if len(sub) <= 34 else 16}" fill="#4a5568">{html.escape(sub)}</text>']
    C = (x0 + fixed["_c"][0], y0 + fixed["_c"][1]) if fixed and "_c" in fixed else None
    if C:   # 중심성 눈금: 그 시기 최댓값 대비 0.75, 0.5, 0.25, 0
        for q in (0.75, 0.5, 0.25, 0.0):
            rr = fixed["_rm"] * math.sqrt(1 - q)
            s.append(f'<circle cx="{C[0]:.1f}" cy="{C[1]:.1f}" r="{rr:.1f}" fill="none" stroke="#e2e8f0" stroke-width="1"/>'
                     f'<text x="{C[0] + rr * 0.7071 + 4:.1f}" y="{C[1] + rr * 0.7071 + 14:.1f}" font-size="12" fill="#a0aec0">{q:g}</text>')
    if C and fixed.get("_ang") and not net.get("gray"):   # 같은 군집 = 같은 부채꼴 배경
        ang = fixed["_ang"]
        step = 2 * math.pi / len(ang)
        R0 = fixed["_rm"] + 40
        groups = defaultdict(list)
        for v, c in net["part"].items():
            if v in ang:
                groups[c].append(v)
        for c, vs in groups.items():
            ts = sorted(ang[v] for v in vs)
            gaps = [(ts[(i + 1) % len(ts)] - ts[i]) % (2 * math.pi) for i in range(len(ts))]
            j = max(range(len(ts)), key=lambda i: gaps[i])          # 가장 큰 빈 틈 다음이 덩어리의 시작
            t0 = ts[(j + 1) % len(ts)] - step * 0.46
            t1 = t0 + (sum(gaps) - gaps[j]) + step * 0.92
            large = 1 if (t1 - t0) > math.pi else 0
            x0_, y0_ = C[0] + R0 * math.cos(t0), C[1] + R0 * math.sin(t0)
            x1_, y1_ = C[0] + R0 * math.cos(t1), C[1] + R0 * math.sin(t1)
            fc = col.get(vs[0], "#cbd5e0")
            s.append(f'<path d="M{C[0]:.1f},{C[1]:.1f} L{x0_:.1f},{y0_:.1f} A{R0:.1f},{R0:.1f} 0 {large} 1 {x1_:.1f},{y1_:.1f} Z" '
                     f'fill="{fc}" fill-opacity="0.10" stroke="none"/>')
    for (a, b), v in sorted(net["w"].items(), key=lambda kv: kv[1]):
        (x1, y1), (x2, y2) = P[a], P[b]
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        dx, dy = x2 - x1, y2 - y1
        qx, qy = mx - dy * 0.12, my + dx * 0.12
        c = col.get(a) if col.get(a) == col.get(b) else "#a0aec0"
        sw = 0.8 + 13 * v / wmax
        tip = (f'{a}–{b} {v:.0f}건: ' if net.get("unit") == "건" else f'{a}–{b} {v:,.1f} {net.get("unit", "Tbps")}: ') + ", ".join(net["names"][(a, b)][:12]) + (" 외" if len(net["names"][(a, b)]) > 12 else "")
        s.append(f'<path d="M{x1:.1f},{y1:.1f} Q{qx:.1f},{qy:.1f} {x2:.1f},{y2:.1f}" fill="none" stroke="{c}" stroke-width="{sw:.1f}" '
                 f'stroke-opacity="0.55" stroke-linecap="round"><title>{html.escape(tip)}</title></path>')

    top_labels = []   # 건수 표기는 원과 이름 위에 그린다
    for gi in ghost or []:   # 계획됐다가 사라진 연결: 점선
        (a, b), v, lab = gi[:3]
        gcol = gi[3] if len(gi) > 3 else "#1a202c"
        (x1, y1), (x2, y2) = P[a], P[b]
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        dx, dy = x2 - x1, y2 - y1
        qx, qy = mx + dy * 0.18, my - dx * 0.18
        sw = 1.2 + 2.4 * v          # v = 사라진 케이블 수
        s.append(f'<path d="M{x1:.1f},{y1:.1f} Q{qx:.1f},{qy:.1f} {x2:.1f},{y2:.1f}" fill="none" stroke="{gcol}" stroke-width="{sw:.1f}" '
                 f'stroke-opacity="0.85" stroke-dasharray="{max(5, sw * 1.2):.0f} {max(5, sw):.0f}"><title>{html.escape(lab)}</title></path>')
        if v >= 2:
            tx, ty = 0.25 * x1 + 0.5 * qx + 0.25 * x2, 0.25 * y1 + 0.5 * qy + 0.25 * y2   # 곡선의 가운데 점
            top_labels.append(f'<text x="{tx + 14:.1f}" y="{ty + 5:.1f}" text-anchor="start" font-size="16" font-weight="700" fill="#1a202c" paint-order="stroke" stroke="#fff" stroke-width="4">{v}건</text>')
    labs = []
    for v in sorted(P, key=lambda v: net["strength"][v]):
        x, y = P[v]
        st = net["strength"][v]
        if st == 0:
            s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="#fff" stroke="#cbd5e0" stroke-dasharray="2 2"/>'
                     f'<text x="{x:.1f}" y="{y - 9:.1f}" text-anchor="middle" font-size="15" fill="#a0aec0">{html.escape(v)}</text>')
            continue
        r = R[v]
        fs = 16 + 8 * math.sqrt(st / smax)
        bold = 700 if v in net.get("pair", PAIR) else 400
        s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{col[v]}" fill-opacity="0.9" stroke="#fff" stroke-width="1.5">'
                 f'<title>{html.escape(v)} 연결강도 {st:,.0f}{"건" if net.get("unit") == "건" else " " + net.get("unit", "Tbps")}</title></circle>')
        tx, ty, anc = x, y + r + fs, "middle"
        if C and math.hypot(x - C[0], y - C[1]) > 1:   # 이름은 중심 바깥쪽으로
            ux, uy = (x - C[0]) / math.hypot(x - C[0], y - C[1]), (y - C[1]) / math.hypot(x - C[0], y - C[1])
            tx, ty = x + ux * (r + 5), y + uy * (r + 5)
            anc = "middle" if abs(ux) < 0.4 else ("start" if ux > 0 else "end")
            ty += fs * 0.85 if uy > 0.4 else (-2 if uy < -0.4 else fs * 0.35)
            lw = LW[v] / 0.95 * 0.9
            if (anc == "end" and tx - lw < x0 + 8) or (anc == "start" and tx + lw > x0 + w - 8):   # 패널 밖으로 나가면 원 아래로
                tx, ty, anc = x, y + r + fs, "middle"
        labs.append((st, v, x, y, r, fs, bold, tx, ty, anc, v + (" (케이블 1건)" if ncab.get(v) == 1 else "")))
    # 이름표 겹침 풀기: 연결이 강한 나라부터 자리를 잡고, 겹치는 이름표는 원 아래, 원 위, 바깥쪽 순으로 옮긴다.
    # 글자 폭은 화면 배율(LABEL_SCALE, 가로 세 칸 그림의 글자 확대)까지 넣어 어림한다.
    def box(tx, ty, anc, fs, text):
        k = fs * LABEL_SCALE
        wd = sum(0.95 if ord(ch) > 0x3000 else 0.55 for ch in text) * k
        x1 = tx - wd / 2 if anc == "middle" else (tx if anc == "start" else tx - wd)
        return (x1, ty - k * 0.85, x1 + wd, ty + k * 0.2)

    def hit(b, c):
        return b[0] < c[2] and c[0] < b[2] and b[1] < c[3] and c[1] < b[3]

    circles = [(x - r, y - r, x + r, y + r) for (_, _, x, y, r, *_) in labs]
    placed = []
    for st, v, x, y, r, fs, bold, tx, ty, anc, text in sorted(labs, key=lambda t: -t[0]):
        k = fs * LABEL_SCALE
        own = (x - r, y - r, x + r, y + r)
        cands = [(tx, ty, anc), (x, y + r + k * 0.95, "middle"), (x, y - r - 5, "middle")]
        if C:
            ux, uy = x - C[0], y - C[1]; ul = math.hypot(ux, uy) or 1.0
            cands += [(tx + ux / ul * d, ty + uy / ul * d, anc) for d in (14, 28, 42)]
        best = None
        for c in cands:
            b = box(c[0], c[1], c[2], fs, text)
            n = sum(hit(b, q) for q in placed) + sum(hit(b, q) for q in circles if q != own)
            if best is None or n < best[0]:
                best = (n, c, b)
            if n == 0:
                break
        (tx, ty, anc), b = best[1], best[2]
        placed.append(b)
        s.append(f'<text x="{tx:.1f}" y="{ty:.1f}" text-anchor="{anc}" font-size="{fs:.1f}" font-weight="{bold}" fill="#1a202c" '
                 f'paint-order="stroke" stroke="#fff" stroke-width="3.5">{html.escape(text)}</text>')
    s += top_labels
    return "".join(s)


def build(data: dict) -> dict:
    cnt = is_count(data)   # A 버전: 케이블 하나 = 그 케이블이 잇는 국가쌍마다 1건(나누지 않음)
    nets = {k: network(period_cables(data, k), data["nodes"], fractional=not cnt, unit="건" if cnt else data.get("unit", "Tbps")) for k in data["periods"]}
    for n in nets.values():
        n["pair"] = pair_of(data)
    # 원 위치는 모든 시기 망을 합쳐 한 번만 정한다. 시기마다 전체 용량이 달라 각 시기 선 값을 그 시기 합으로 나눠 더한다.
    adj = {v: {} for v in data["nodes"]}
    for n in nets.values():
        tot = sum(n["w"].values()) or 1.0
        for (a, b), v in n["w"].items():
            adj[a][b] = adj[a].get(b, 0.0) + v / tot
            adj[b][a] = adj[b].get(a, 0.0) + v / tot
    p = layout(adj)
    built = {"nets": nets, "pos": {k: p for k in nets}}
    built["fixed"] = radial_positions(data, built)
    return built


def radial_positions(data: dict, built: dict, w: float = 735, h: float = 735) -> dict:
    """원 위치 = 중심(0,0)에서의 거리가 √(1 − 연결 중심성)(그 시기 최댓값 = 1). 중심성이 가장 높은 나라가 한가운데.
    제곱근은 상위국이 가운데에 몰리지 않게 펴는 것이고, 순서는 그대로다.

    방향은 모든 시기에 같게 둔다(12개국 30도 간격). 같은 군집은 모든 시기에 이웃한 방향에 모으고,
    그 안에서 원끼리 덜 겹치는 순서를 고른다. 방향은 해석하지 않는다.
    """
    nets = built["nets"]
    nodes = list(data["nodes"])
    smax = max(max(n["strength"].values()) / sum(n["strength"].values()) for n in nets.values())
    cen, rad = {}, {}
    for k, n in nets.items():
        mx, tot = max(n["strength"].values()), sum(n["strength"].values())
        cen[k] = {v: n["strength"][v] / mx for v in nodes}
        rad[k] = {v: (6 + 20 * math.sqrt(n["strength"][v] / tot / smax)) if n["strength"][v] else 5 for v in nodes}
    cx, cy = w / 2, 80 + (h - 80) / 2
    rm = min(w, h - 80) / 2 - 58
    pos = built["pos"]["1"]
    gx = sum(p[0] for p in pos.values()) / len(pos); gy = sum(p[1] for p in pos.values()) / len(pos)
    order = sorted(nodes, key=lambda v: math.atan2(pos[v][1] - gy, pos[v][0] - gx))

    def xy(k, od):
        out = {}
        for i, v in enumerate(od):
            t = 2 * math.pi * i / len(od) - math.pi / 2
            r = rm * math.sqrt(1 - cen[k][v])
            out[v] = (cx + r * math.cos(t), cy + r * math.sin(t))
        return out

    def cost(od):
        c = 0.0
        for k in nets:
            P = xy(k, od)
            for i, a in enumerate(od):
                for b in od[i + 1:]:
                    d = math.hypot(P[a][0] - P[b][0], P[a][1] - P[b][1])
                    c += max(0.0, rad[k][a] + rad[k][b] + 40 - d) ** 2
        return c

    # 같은 군집은 그 시기 안에서 반드시 이웃한 방향(끊기지 않는 한 덩어리)에 둔다(2026-12-17).
    # 1) 세 시기 모두 군집이 끊기지 않는 공통 순서가 있으면 그 순서를 세 시기에 같이 쓴다(B 버전은 여기서 끝난다).
    # 2) 없으면(A 버전) 끊김이 가장 적은 공통 순서를 기준으로 두고, 끊기는 시기만 군집 덩어리를 다시 이어 붙인다.
    #    이때 각 나라가 기준 방향에서 덜 움직이는 배치를 고른다(난수 없음).
    part = {k: {v: n["part"].get(v, "iso-" + v) for v in nodes} for k, n in nets.items()}
    keys = sorted(nets)
    atoms = {}
    for v in order:
        atoms.setdefault(tuple(part[k][v] for k in keys), []).append(v)
    atoms = list(atoms.values())

    def excess(seq, k):
        labs = [part[k][v] for v in seq]
        nc = len(set(labs))
        br = sum(1 for i in range(len(labs)) if labs[i] != labs[i - 1])
        return br - (nc if nc > 1 else 0)

    best, bk = order[:], None
    first, rest = atoms[0], atoms[1:]
    for perm in itertools.permutations(rest):
        seq_atoms = [first] + list(perm)
        flat = [v for at in seq_atoms for v in at]
        ex = sum(excess(flat, k) for k in keys)
        if bk is not None and ex > bk[0]:
            continue
        for inner in itertools.product(*[list(itertools.permutations(at)) for at in seq_atoms]):
            cand = [v for at in inner for v in at]
            key = (ex, cost(cand))
            if bk is None or key < bk:
                best, bk = cand, key

    def regroup(k, base):
        """그 시기 군집을 끊기지 않는 덩어리로 다시 잇는다. 덩어리 안 순서와 덩어리 순서는 기준 방향을 따르고,
        회전은 기준에서 움직인 칸 수의 합이 가장 작은 것을 고른다."""
        n = len(base)
        idx = {v: i for i, v in enumerate(base)}
        groups = {}
        for v in base:
            groups.setdefault(part[k][v], []).append(v)

        def circ_mean(vs):
            sx = sum(math.cos(2 * math.pi * idx[v] / n) for v in vs); sy = sum(math.sin(2 * math.pi * idx[v] / n) for v in vs)
            return math.atan2(sy, sx) % (2 * math.pi)

        blocks = []
        for g in groups.values():
            m = circ_mean(g)
            blocks.append(sorted(g, key=lambda v: ((2 * math.pi * idx[v] / n - m + math.pi) % (2 * math.pi))))
        cands = []
        for perm in itertools.permutations(blocks[1:]):
            seq = [v for bl in [blocks[0]] + list(perm) for v in bl]
            for r in range(n):
                rot = seq[r:] + seq[:r]
                disp = sum(min(abs(i - idx[v]), n - abs(i - idx[v])) for i, v in enumerate(rot))
                cands.append((disp, rot))
        dmin = min(c[0] for c in cands)
        pool = [c[1] for c in cands if c[0] == dmin]
        return min(pool, key=lambda od: sum(max(0.0, rad[k][a] + rad[k][b] + 40 - math.hypot(*(p - q for p, q in zip(xy(k, od)[a], xy(k, od)[b])))) ** 2
                                           for i, a in enumerate(od) for b in od[i + 1:]))

    out = {}
    for k in nets:
        od = best if excess(best, k) == 0 else regroup(k, best)
        out[k] = dict(xy(k, od))
        out[k]["_c"] = (cx, cy); out[k]["_rm"] = rm
        out[k]["_ang"] = {v: 2 * math.pi * i / len(od) - math.pi / 2 for i, v in enumerate(od)}   # 군집 배경 부채꼴용
    return out


def svg(data: dict, standalone: bool = True, built: dict | None = None, ghost: dict | None = None, ghost_sub: dict | None = None) -> str:
    b = built or build(data)
    nets = b["nets"]
    # 시기 2 용량이 시기 1의 몇 배라 Tbps 그대로면 시기 1 구조가 안 보인다. 굵기와 크기는 그 시기 전체 대비 비중으로 맞춰 시기끼리 같은 척도로 비교한다.
    global SMAX, WMAX
    SMAX = max(max(n["strength"].values()) / sum(n["strength"].values()) for n in nets.values())
    WMAX = max(max(n["w"].values()) / sum(n["w"].values()) for n in nets.values())
    if is_count(data):   # A 버전: 굵기와 크기 = 케이블 수 그대로(세 시기 같은 척도)
        SMAX = max(max(n["strength"].values()) for n in nets.values())
        WMAX = max(max(n["w"].values()) for n in nets.values())
    keys = list(data["periods"])
    # 칸 배치: 세 시기를 가로 한 줄로 둔다(2026-12-18 연구자 지시, 세 그림을 한눈에). 범례는 그 아래 한 줄.
    cell = {k: (i, 0) for i, k in enumerate(keys)}
    rows = 1
    W, H = 10 + 745 * len(keys), 745 + 80
    top = 64 if standalone else 0
    H += top + (40 if standalone else 0)
    body = []
    if standalone:
        body.append(f'<text x="30" y="44" font-size="25" font-weight="700" fill="#1a202c">{html.escape(data["title"])}</text>')
    for key in keys:
        a, z = data["periods"][key]
        n = nets[key]
        pa, pb = pair_of(data)
        uc = n["w"].get(tuple(sorted((pa, pb))), 0.0)
        allc = period_all(data, key)
        miss = sum(1 for c in allc if c.get("tbps") is None)
        npl = sum(1 for c in period_cables(data, key) if c.get("planned"))
        cnt = f"케이블 {len(period_cables(data, key))}건" + (f"(계획 {npl}건 포함)" if npl else "") + (f", {data.get('miss_label', '용량 미상')} {miss}건 제외" if miss else "")
        unit = "건" if is_count(data) else " " + data.get("unit", "Tbps")
        pl = data.get("pair_label", f"{pa}–{pb}")
        sub = f"{cnt}, {pl} 직결 {uc:,.0f}{unit}" if uc else f"{cnt}, {pl} 직결 없음"
        x0 = 10 + cell[key][0] * 745
        y0 = top + 5 + cell[key][1] * 745
        body.append(f'<rect x="{x0}" y="{y0}" width="735" height="735" fill="#fafafa" stroke="#edf2f7" rx="10"/>')
        tot_w, tot_s = sum(n["w"].values()), sum(n["strength"].values())
        smax = SMAX * tot_s; wmax = WMAX * tot_w       # 모든 시기 공통 척도: 그 시기 전체 대비 비중
        if is_count(data):
            smax, wmax = SMAX, WMAX
        ncab = {v: sum(1 for c in period_cables(data, key) if v in c["major"]) for v in data["nodes"]}
        if ghost_sub and ghost_sub.get(key):
            sub = ghost_sub[key]
        ttl = data.get("period_titles", {}).get(key) or (f"시기 {label(data, key)}: {a}~{z}년 개통" + (" 및 계획" if key in data.get("with_planned", ()) else ""))
        body.append(_panel(x0, y0, 735, 735, ttl, sub, n, b["pos"][key], smax, wmax, ncab,
                           (ghost or {}).get(key), (b.get("fixed") or {}).get(key)))
    if not ghost:   # 가로 한 줄 배치: 범례도 그림 아래 한 줄
        return _svg_row_legend(data, body, W, H, top, standalone)
    ly = top + 775; lx = 30
    body.append(f'<text x="{lx}" y="{ly}" font-size="16" fill="#4a5568">선 굵기 = 그 시기 전체 용량 중 비중</text>')
    for j, v in enumerate((0.02, 0.05, 0.10)):
        x = lx + 330 + j * 100
        body.append(f'<line x1="{x}" y1="{ly - 5}" x2="{x + 36}" y2="{ly - 5}" stroke="#718096" stroke-width="{0.8 + 13 * v / WMAX:.1f}" stroke-linecap="round"/>'
                    f'<text x="{x + 42}" y="{ly}" font-size="15" fill="#4a5568">{v:.0%}</text>')
    if ghost:
        body.append(f'<line x1="{lx + 640}" y1="{ly - 5}" x2="{lx + 690}" y2="{ly - 5}" stroke="#1a202c" stroke-width="4" stroke-dasharray="7 6"/>'
                    f'<text x="{lx + 698}" y="{ly}" font-size="16" fill="#4a5568">계획됐다가 사라진 연결</text>')
    lx = 690 if not ghost else 900
    for j, (c, t) in enumerate((("#4e79a7", "미국이 속한 군집"), ("#e15759", "중국이 속한 군집"), ("#8e6bb8", "미국과 중국이 같은 군집"), ("#59a14f", "그 밖의 군집"))):
        x = lx + ((0, 190, 380, 600)[j] if not ghost else j * 150)
        body.append(f'<circle cx="{x}" cy="{ly - 5}" r="7" fill="{c}"/><text x="{x + 12}" y="{ly}" font-size="16" fill="#4a5568">{t}</text>')
    if standalone:
        for i, line in enumerate(data["foot"]):
            body.append(f'<text x="30" y="{H - 30 + 17 * i}" font-size="12.5" fill="#718096">{html.escape(line)}</text>')
    return _wrap(body, W, H)


ROW_FS = 1.35   # 가로 세 칸은 화면에서 더 작게 줄어들므로 글자를 키운다(viewBox 기준)
LABEL_SCALE = ROW_FS   # 이름표 폭 어림에 쓰는 글자 배율


def _svg_row_legend(data, body, W, H, top, standalone) -> str:
    cnt = is_count(data)
    ly, lx = top + 5 + 745 + 50, 40
    wlab = "선 굵기 = 케이블 수" if cnt else data.get("width_label", "선 굵기 = 그 시기 전체 용량 중 비중")
    body.append(f'<text x="{lx}" y="{ly}" font-size="20" fill="#4a5568">{wlab}</text>')
    x = lx + 30 + 20 * ROW_FS * 0.82 * len(wlab)
    for v in ((1, 3, 6) if cnt else (0.02, 0.05, 0.10)):
        body.append(f'<line x1="{x}" y1="{ly - 7}" x2="{x + 56}" y2="{ly - 7}" stroke="#718096" stroke-width="{0.8 + 13 * v / WMAX:.1f}" stroke-linecap="round"/>'
                    f'<text x="{x + 68}" y="{ly}" font-size="19" fill="#4a5568">{f"{v}건" if cnt else f"{v:.0%}"}</text>')
        x += 135
    x += 80
    pa, pb = pair_of(data)
    for c, t in (("#4e79a7", f"{pa}이 속한 군집"), ("#e15759", f"{pb}이 속한 군집"), ("#8e6bb8", f"{pa}과 {pb}이 같은 군집"), ("#59a14f", "그 밖의 군집")):
        body.append(f'<circle cx="{x + 10}" cy="{ly - 7}" r="9" fill="{c}"/><text x="{x + 28}" y="{ly}" font-size="20" fill="#4a5568">{t}</text>')
        x += 28 + 20 * ROW_FS * 0.85 * len(t) + 40
    if standalone:
        for i, line in enumerate(data["foot"]):
            body.append(f'<text x="30" y="{H - 30 + 17 * i}" font-size="12.5" fill="#718096">{html.escape(line)}</text>')
    return _wrap(body, W, H, ROW_FS)


def _svg_grid_legend(data, body, W, H, top, standalone, ghost) -> str:
    lx, ly = 70, top + 5 + 745 + 120
    cnt = is_count(data)
    body.append(f'<text x="{lx}" y="{ly}" font-size="20" fill="#4a5568">{"선 굵기 = 케이블 수" if cnt else "선 굵기 = 그 시기 전체 용량 중 비중"}</text>')
    for j, v in enumerate((1, 3, 6) if cnt else (0.02, 0.05, 0.10)):
        y = ly + 50 + j * 42
        body.append(f'<line x1="{lx}" y1="{y - 6}" x2="{lx + 60}" y2="{y - 6}" stroke="#718096" stroke-width="{0.8 + 13 * v / WMAX:.1f}" stroke-linecap="round"/>'
                    f'<text x="{lx + 76}" y="{y}" font-size="19" fill="#4a5568">{f"{v}건" if cnt else f"{v:.0%}"}</text>')
    ly += 50 + 3 * 42 + 40
    for j, (c, t) in enumerate((("#4e79a7", "미국이 속한 군집"), ("#e15759", "중국이 속한 군집"), ("#8e6bb8", "미국과 중국이 같은 군집"), ("#59a14f", "그 밖의 군집"))):
        y = ly + j * 42
        body.append(f'<circle cx="{lx + 10}" cy="{y - 6}" r="9" fill="{c}"/><text x="{lx + 30}" y="{y}" font-size="20" fill="#4a5568">{t}</text>')
    if standalone:
        for i, line in enumerate(data["foot"]):
            body.append(f'<text x="30" y="{H - 30 + 17 * i}" font-size="12.5" fill="#718096">{html.escape(line)}</text>')
    return _wrap(body, W, H)


def _wrap(body: list[str], W: int, H: int, fs: float = 1.0) -> str:
    # 사이트 CSS(svg text 크기 지정)에 덮이지 않게 style 로 옮기고, 필요하면 글자만 fs 배로 키운다
    inner = re.sub(r'font-size="([0-9.]+)"', lambda m: f'style="font-size:{float(m.group(1)) * fs:.1f}px"', "".join(body))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
            f'style="font-family:{FONT};letter-spacing:0;background:#fff;max-width:100%;height:auto;display:block"><rect width="{W}" height="{H}" fill="#fff"/>{inner}</svg>')


def summary(data: dict, built: dict | None = None) -> dict:
    b = built or build(data)
    out = {}
    for key, n in b["nets"].items():
        part = n["part"]
        groups = defaultdict(list)
        for v, c in part.items():
            groups[c].append(v)
        out[key] = {"cables": len(period_cables(data, key)), "us_cn": round(n["w"].get(("미국", "중국"), 0.0), 1),
                    "same_cluster": part.get("미국") is not None and part.get("미국") == part.get("중국"),
                    "q": round(n["q"], 3), "clusters": [sorted(g, key=lambda v: -n["strength"][v]) for g in groups.values()],
                    "strength": {v: round(s, 1) for v, s in sorted(n["strength"].items(), key=lambda kv: -kv[1])}}
    return out


def table(data: dict) -> list[dict]:
    rows = []
    for key in data["periods"]:
        for c in sorted(period_cables(data, key), key=lambda c: (c["rfs"], c["name"])):
            rows.append({"panel": f"시기 {label(data, key)}", **c})
    return rows











