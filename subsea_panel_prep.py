"""해저케이블 패널(subsea.html) 그림 4개의 계산. 표준 라이브러리만 쓴다. `python subsea_panel_prep.py` 로 다시 만든다.

입력(data/seed): subsea_global(전 세계 380건), subsea_macro(GDP, 수도 좌표), subsea_uscn(태평양 79건 착지국), subsea_history(대표 좌표), subsea_pacific(설계 용량), subsea_bea(디지털 서비스 교역).
출력: data/seed/subsea_panel_20261223.json. 화면(subsea_site.py)은 이 JSON 만 그린다. 산식과 한계는 코드북 {#subsea}.
"""
from __future__ import annotations

import json
import math
import random
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

SEED = Path(__file__).resolve().parent / "data" / "seed"
OUT = SEED / "subsea_panel_20261223.json"
US, CN = "USA", "CHN"
RETIRED = "China-U.S. Cable Network (CHUS)"
PERIODS = {"all": (1992, 2030), "p1": (2000, 2018), "p2": (2019, 2026), "p3": (2019, 2030)}
FIT_PERIODS = {"p1": (2000, 2018), "p3": (2019, 2030)}


def read(name: str) -> dict:
    return json.loads((SEED / name).read_text(encoding="utf-8"))


def within(cables: list, span: tuple) -> list:
    return [c for c in cables if span[0] <= c["rfs"] <= span[1]]


# ---------------- 1 전체 망 ----------------
def network(cables: list, cen: dict, coords: dict) -> dict:
    nets = {}
    for key, span in PERIODS.items():
        w, deg, part = defaultdict(float), Counter(), defaultdict(set)
        cs = within(cables, span)
        for c in cs:
            for n in c["c"]:
                deg[n] += 1
            for a, b in combinations(sorted(c["c"]), 2):
                w[a, b] += 1 / (len(c["c"]) - 1)   # Newman(2001)
                part[a].add(b); part[b].add(a)
        nets[key] = {"n": len(cs), "deg": dict(deg), "w": w, "us": sorted(part[US]), "cn": sorted(part[CN]),
                     "n_us": sum(US in c["c"] for c in cs), "n_cn": sum(CN in c["c"] for c in cs),
                     "n_both": sum(US in c["c"] and CN in c["c"] for c in cs)}
    pos = {}
    for n in sorted(nets["all"]["deg"]):   # 대표 좌표(경도, 위도). 없으면 수도 좌표
        pos[n] = [round(v, 2) for v in (cen.get(n) or coords[n][::-1])]
    for net in nets.values():
        net["w"] = [[a, b, round(v, 3)] for (a, b), v in sorted(net["w"].items())]
    return {"pos": pos, "nets": nets}


def layout(w: list, deg: dict, w0: float = 1400, h0: float = 760, steps: int = 600) -> dict:
    """힘 기반 배치(ForceAtlas2, Jacomy 외 2014: 미는 힘이 연결 수에 비례해 중심국끼리 떨어진다). 난수 고정.
    끝난 뒤 미국이 왼쪽, 중국이 오른쪽에 오도록 돌리고 겹친 원만 떼어 놓는다. 본 망에서 떨어진 나라는 왼쪽 위 빈자리에 둔다."""
    adj = defaultdict(set)
    for a, b, _ in w:
        adj[a].add(b); adj[b].add(a)
    seen, todo = {US}, [US]
    while todo:
        for n in adj[todo.pop()] - seen:
            seen.add(n); todo.append(n)
    names = sorted(seen)
    ix = {n: i for i, n in enumerate(names)}
    links = [(ix[a], ix[b], math.sqrt(v)) for a, b, v in w if a in ix]
    m = [1 + len(adj[n]) for n in names]
    rng = random.Random(5)
    P = [[rng.uniform(-300, 300), rng.uniform(-300, 300)] for _ in names]
    n = len(P)

    def turn(P: list) -> list:
        ux, uy = P[ix[US]]
        th = -math.atan2(P[ix[CN]][1] - uy, P[ix[CN]][0] - ux)
        return [[x * math.cos(th) - y * math.sin(th), x * math.sin(th) + y * math.cos(th)] for x, y in P]

    for s in range(steps):
        if s == steps // 2:
            P = turn(P)
        gx, gy = (.6, .6) if s < steps // 2 else (.35, 1.5)   # 뒤 절반은 가로로 긴 화면에 맞춰 세로 중력을 키운다
        D = [[-p[0] * gx * k, -p[1] * gy * k] for p, k in zip(P, m)]
        for i in range(n):
            xi, yi = P[i]
            for j in range(i):
                dx, dy = xi - P[j][0], yi - P[j][1]
                f = 900 * m[i] * m[j] / max(dx * dx + dy * dy, 25)
                D[i][0] += dx * f; D[i][1] += dy * f; D[j][0] -= dx * f; D[j][1] -= dy * f
        for i, j, v in links:
            dx, dy = (P[i][0] - P[j][0]) * v * 9, (P[i][1] - P[j][1]) * v * 9
            D[i][0] -= dx; D[i][1] -= dy; D[j][0] += dx; D[j][1] += dy
        t = 40 * (1 - s / steps) + .5
        for p, d, k in zip(P, D, m):
            r = math.hypot(*d) or 1
            q = min(r / (k * 12), t) / r
            p[0] += d[0] * q; p[1] += d[1] * q
    P = turn(P)
    xs, ys = sorted(p[0] for p in P), sorted(p[1] for p in P)
    P = [[60 + (x - xs[0]) / (xs[-1] - xs[0]) * (w0 - 120), 40 + (y - ys[0]) / (ys[-1] - ys[0]) * (h0 - 80)] for x, y in P]
    R = [2.5 + math.sqrt(deg[k]) * 2.3 for k in names]   # 화면의 원 반지름과 같다
    for _ in range(300):
        for i in range(n):
            for j in range(i):
                dx, dy = P[i][0] - P[j][0], P[i][1] - P[j][1]
                gap, r = R[i] + R[j] + 5, math.hypot(dx, dy) or 1
                if r < gap:
                    q = (gap - r) / r / 2
                    P[i][0] += dx * q; P[i][1] += dy * q; P[j][0] -= dx * q; P[j][1] -= dy * q
    out = {k: [round(x, 1), round(y, 1)] for k, (x, y) in zip(names, P)}
    for i, k in enumerate(sorted(set(deg) - seen)):
        out[k] = [70 + 60 * i, 60]
    return out


CORE = {US, CN, "JPN", "KOR", "TWN", "PHL", "SGP", "IDN", "MYS", "VNM", "THA", "AUS"}


# ---------------- 2 수요 ----------------
def solve(A: list, b: list) -> list:
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(M[r][i]))
        M[i], M[p] = M[p], M[i]
        for r in range(i + 1, n):
            f = M[r][i] / M[i][i]
            if f:
                M[r] = [x - f * y for x, y in zip(M[r], M[i])]
    x = [0.0] * n
    for i in reversed(range(n)):
        x[i] = (M[i][n] - sum(M[i][j] * x[j] for j in range(i + 1, n))) / M[i][i]
    return x


def poisson(X: list, y: list) -> list:
    """포아송 최대우도(뉴턴법). X 는 {열: 값} 목록이다."""
    k = 1 + max(j for r in X for j in r)
    be = [0.0] * k
    for _ in range(300):
        H = [[1e-6 * (i == j) for j in range(k)] for i in range(k)]
        g = [0.0] * k
        for r, v in zip(X, y):
            mu = math.exp(max(-30, min(10, sum(be[j] * x for j, x in r.items()))))
            for i, xi in r.items():
                g[i] += xi * (v - mu)
                for j, xj in r.items():
                    H[i][j] += mu * xi * xj
        st = [max(-1, min(1, s)) for s in solve(H, g)]
        be = [b + s for b, s in zip(be, st)]
        if max(map(abs, st)) < 1e-8:
            return be
    raise RuntimeError("포아송 적합이 수렴하지 않았다")


def km(co: dict, a: str, b: str) -> float:
    la, lo, lb, lp = (math.radians(v) for v in (*co[a], *co[b]))
    h = math.sin((la - lb) / 2) ** 2 + math.cos(la) * math.cos(lb) * math.sin((lo - lp) / 2) ** 2
    return max(12742 * math.asin(math.sqrt(h)), 50)


def demand(cables: list, macro: dict) -> dict:
    """미국 상대국별 신규 직결 건수를 GDP 로 설명한다. 적합에서 중국은 뺀다. 견고성: 거리 추가, 전 세계 쌍의 국가 고정효과."""
    gdp, co, out = macro["gdp"], macro["coords"], {}
    nodes = sorted({n for c in cables for n in c["c"]} & set(gdp) & set(co))
    for key, (y0, y1) in FIT_PERIODS.items():
        cs = within(cables, (y0, y1))
        cnt = Counter(p for c in cs for p in combinations(sorted(c["c"]), 2))
        g = {}
        for n in nodes:
            v = [gdp[n][str(y)] for y in range(y0, y1 + 1) if gdp[n].get(str(y))]
            if v:
                g[n] = sum(v) / len(v)
        ps = [n for n in g if n != US]
        num = {n: cnt[tuple(sorted((n, US)))] for n in ps}
        fit = [n for n in ps if n != CN]
        lg, ld = {n: math.log(g[n]) for n in ps}, {n: math.log(km(co, n, US) / 5000) for n in ps}
        b = poisson([{0: 1, 1: lg[n]} for n in fit], [num[n] for n in fit])
        bd = poisson([{0: 1, 1: lg[n], 2: ld[n]} for n in fit], [num[n] for n in fit])
        act = sorted({n for p in cnt for n in p if n in g})
        ix = {n: i for i, n in enumerate(act)}
        pairs = [p for p in combinations(act, 2) if p != (CN, US)]
        row = lambda p: {ix[p[0]]: 1, ix[p[1]]: 1, len(act): math.log(km(co, *p) / 5000)}
        bf = poisson([row(p) for p in pairs], [cnt[p] for p in pairs])
        e = {"gdp": math.exp(b[0] + b[1] * lg[CN]), "gdp_dist": math.exp(bd[0] + bd[1] * lg[CN] + bd[2] * ld[CN]),
             "fe": math.exp(sum(bf[j] * x for j, x in row((CN, US)).items()))}
        out[key] = {"span": [y0, y1], "n": len(cs), "b": [round(v, 5) for v in b], "exp": {k: round(v, 2) for k, v in e.items()},
                    "p0": {k: round(math.exp(-v), 4) for k, v in e.items()},
                    "pts": [[n, round(g[n], 2), num[n]] for n in ps]}
    return out


def gaps(cables: list, macro: dict, dem: dict) -> dict:
    """상대국마다 미국과의 직결 누적 건수에서 GDP 기대를 뺀 값. 위약 검정(Abadie 외 2010)처럼 모든 상대국을 같은 식으로 계산해 중국의 순위를 본다.
    연도별 기대 = 그 시기 국가 단위 적합 `exp(a + b ln GDP)` 를 시기 길이로 나눈 값."""
    cnt = Counter((n, c["rfs"]) for c in cables if US in c["c"] for n in c["c"] if n != US)
    line = {}
    for key, (y0, y1) in FIT_PERIODS.items():
        b = dem[key]["b"]
        for n, g, _ in dem[key]["pts"]:
            e = math.exp(b[0] + b[1] * math.log(g)) / (y1 - y0 + 1)
            for y in range(y0, y1 + 1):
                line.setdefault(n, {})[y] = cnt[n, y] - e
    out = {}
    for n, d in line.items():
        if len(d) == 31:
            t, s = 0.0, []
            for y in range(2000, 2031):
                t += d[y]
                s.append(round(t, 3))
            out[n] = s
    order = sorted(out, key=lambda n: out[n][-1] - out[n][18])
    # 순차검정(Spiegelhalter 외 2003): 기대의 절반으로 준 상태를 탐지. 해마다 0.5E - ln2 * O 를 더하고 ln((1-0.05)/0.05) 를 넘으면 경보
    sprt, t = {}, 0.0
    for y in range(2000, 2031):
        key = "p1" if y <= 2018 else "p3"
        e = dem[key]["exp"]["gdp"] / (FIT_PERIODS[key][1] - FIT_PERIODS[key][0] + 1)
        t += 0.5 * e - math.log(2) * cnt[CN, y]
        sprt[y] = round(t, 2)
    return {"sprt": sprt, "alarm": round(math.log(19), 2), "years": [2000, 2030], "lines": out, "rank": order.index(CN) + 1, "n": len(out), "lowest": order[:6]}


def capacity(cables: list, tbps: dict, macro: dict, bea: dict) -> dict:
    """미국과 닿는 태평양 케이블의 설계 용량 합(Tbps). 한 케이블의 용량을 닿는 나라마다 전부 센다(상한). 운영 중단된 CUCN 은 뺀다."""
    out = {}
    for n in sorted(CORE - {US}):
        cs = [c for c in cables if {US, n} <= set(c["countries"]) and not c["planned"] and c["name"] != RETIRED]
        out[n] = {y: round(sum(tbps[c["name"]] for c in cs if c["rfs"] <= y), 2) for y in range(2010, 2027)}
    gdp = {n: macro["gdp"][n] for n in out}
    trade = {n: {y: bea["exports"][n][y] + bea["imports"][n][y] for y in bea["exports"][n] if bea["exports"][n][y] is not None and bea["imports"][n][y] is not None} for n in out}

    def panel(title: str, unit: str, dem: dict, rng: list, ticks: list, lab: dict) -> dict:
        y0, y1 = 2018, 2025
        pts = {n: [[dem[n].get(str(y0)), out[n][y0]], [dem[n][str(y1)], out[n][y1]]] for n in out}   # 첫해 수요가 비공개면 None
        rest = [n for n in out if n != CN]
        return {"title": title, "unit": unit, "years": [y0, y1], "range": rng, "ticks": ticks, "lab": lab, "pts": pts,
                "rho": {"all": spearman([pts[n][1] for n in out]), "ex_cn": spearman([pts[n][1] for n in rest])}}
    base = {"CHN": [0, 36], "PHL": [-14, 7], "TWN": [0, -14], "SGP": [0, -28], "IDN": [14, 12], "AUS": [0, -16], "KOR": [16, 7], "JPN": [14, 7], "MYS": [-12, 32], "THA": [16, 7], "VNM": [0, -16]}
    return {"tbps": out, "panels": [
        panel("GDP", "상대국 GDP(달러)", gdp, [200, 30000], [[300, "3천억"], [1000, "1조"], [3000, "3조"], [10000, "10조"]], base),
        panel("양국 간 디지털 서비스 교역", "미국과의 수출입 합계(달러)", trade, [1000, 140000], [[1000, "10억"], [3000, "30억"], [10000, "100억"], [30000, "300억"]],
              base | {"VNM": [0, 34], "THA": [0, -16], "MYS": [14, 7], "PHL": [0, -16], "SGP": [14, 7], "JPN": [0, -16], "KOR": [0, 32], "TWN": [14, 7], "CHN": [0, 36], "IDN": [0, -16]})]}


def distance(cables: list, tbps: dict, macro: dict) -> dict:
    """미국과 중국에서 각 상대국까지의 수도 간 대권거리(천 km)와 두 나라에 함께 닿는 태평양 케이블의 설계 용량 합(Tbps)."""
    out = {}
    for me in (US, CN):
        pts = {}
        for n in sorted(CORE - {me}):
            cs = [c for c in cables if {me, n} <= set(c["countries"]) and not c["planned"] and c["name"] != RETIRED]
            pts[n] = [round(km(macro["coords"], me, n) / 1000, 2), *(round(sum(tbps[c["name"]] for c in cs if c["rfs"] <= y), 2) for y in (2018, 2025))]
        out[me] = {"pts": pts, "rho": {y: spearman([[p[0], p[i]] for p in pts.values()]) for i, y in ((1, 2018), (2, 2025))}}
    return out


def spearman(pts: list) -> float:
    """순위상관. 같은 값은 평균 순위."""
    def rank(v: list) -> list:
        return [sum(b < a for b in v) + (sum(b == a for b in v) + 1) / 2 for a in v]
    x, y = rank([p[0] for p in pts]), rank([p[1] for p in pts])
    mx, my = sum(x) / len(x), sum(y) / len(y)
    return round(sum((a - mx) * (b - my) for a, b in zip(x, y)) / math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y)), 2)


# ---------------- 4 시점 ----------------
def timing(cables: list) -> list:
    out = []
    for c in sorted(cables, key=lambda c: (c["rfs"], c["name"])):
        s = set(c["countries"])
        kind = "both" if {US, CN} <= s else "us" if US in s else "cn" if CN in s else None
        if kind:
            out.append([c["name"], c["rfs"], kind, bool(c["planned"])])
    return out


def main() -> None:
    glob = read("subsea_global_20261221.json")
    cables = [c for c in glob["cables"] if c["rfs"] and len(c["c"]) > 1]
    pac = read("subsea_uscn_20261219.json")["cables"]
    hist, macro = read("subsea_history_20261219.json"), read("subsea_macro_20261221.json")
    res = {"as_of": glob["as_of"], "net": network(cables, hist["cen"], macro["coords"]), "demand": demand(cables, macro), "timing": timing(pac)}
    tbps = {c["name"]: c["tbps"] for c in read("subsea_pacific_20261217.json")["cables"]}
    res["capacity"] = capacity(pac, tbps, macro, read("subsea_bea_20261223.json"))
    name = {v: k for k, v in reversed(list(glob["country_iso"].items()))}
    res["world"] = {"cables": [[c["rfs"], sorted(c["c"])] for c in sorted(cables, key=lambda c: c["rfs"])], "names": {n: name.get(n, n) for c in cables for n in c["c"]}}
    res["distance"] = distance(pac, tbps, macro)
    res["layout"] = layout(res["net"]["nets"]["all"]["w"], res["net"]["nets"]["all"]["deg"])
    res["gaps"] = gaps(cables, macro, res["demand"])
    OUT.write_text(json.dumps(res, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    for k, n in res["net"]["nets"].items():
        print(k, "케이블", n["n"], "| 착지 미", n["n_us"], "중", n["n_cn"], "둘 다", n["n_both"], "| 연결국 미", len(n["us"]), "중", len(n["cn"]))
    for k, d in res["demand"].items():
        print(k, d["n"], d["b"], d["exp"], d["p0"])
    for k, d in res["distance"].items():
        print("거리와 용량", k, d["rho"])
    print("순차검정", res["gaps"]["sprt"][2018], res["gaps"]["sprt"][2026], res["gaps"]["sprt"][2030], "경보", res["gaps"]["alarm"])
    print("격차 순위", res["gaps"]["rank"], "/", res["gaps"]["n"], [(n, res["gaps"]["lines"][n][18], res["gaps"]["lines"][n][-1]) for n in res["gaps"]["lowest"]])
    print(Counter((t[2], t[1] // 100 and ("~18" if t[1] < 2019 else "~26" if t[1] < 2027 else "~30")) for t in res["timing"]))


if __name__ == "__main__":
    main()
