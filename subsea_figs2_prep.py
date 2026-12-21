"""Figures 2 전처리: 회귀와 잔차를 계산해 data/seed/subsea_figs2_result_20261221.json 을 만든다(표준 라이브러리만 사용).
사이트 빌드(subsea_figs2.py)는 이 JSON 만 읽는다. 자료나 모형을 바꾸면 이 스크립트를 다시 돌려 JSON 을 새로 만든다:
    python subsea_figs2_prep.py

입력(모두 저장소 안):
  data/seed/subsea_pacific_20261217.json  태평양 12개국 케이블 79건(개통 연도, 착지국, 설계 용량 Tbps)
  data/seed/subsea_global_20261221.json   TeleGeography 전 세계 케이블 716건(개통 연도, 착지국을 주권국으로 묶음, 용량 없음)
  data/seed/subsea_macro_20261221.json    IMF GDP(명목, 십억 달러), 수도 좌표(세계은행)
산식과 한계는 문서/코드북_패널.md 의 {#subsea_figs_b}.
"""
from __future__ import annotations

import json
import math
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEED = HERE / "data" / "seed"
OUT = SEED / "subsea_figs2_result_20261221.json"

KOR2ISO = {"미국": "USA", "중국": "CHN", "일본": "JPN", "한국": "KOR", "대만": "TWN", "필리핀": "PHL", "싱가포르": "SGP",
           "인도네시아": "IDN", "말레이시아": "MYS", "베트남": "VNM", "태국": "THA", "호주": "AUS"}
LAST = 2026            # 이 해까지 개통한 케이블만 '실현된' 결과로 쓴다. 2027년 이후는 계획.
LAGS = (0, 3)          # 0 = RFS 원본, 3 = RFS-3년 보정(기획에서 개통까지 약 3년)
BASE = 2010            # 방식 B 지수 기준 연도
WIN = 5                # 이동 창 길이(년)
MIN_CABLES_T = 2       # 처치 강도(2012년 미국 연결 비중)를 계산할 최소 케이블 수


# ------------------------------------------------------------------ 통계(표준 라이브러리)
def _betacf(a: float, b: float, x: float) -> float:
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > 1e-30 else 1e-30)
    h = d
    for m in range(1, 300):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > 1e-30 else 1e-30)
        c = 1.0 + aa / c
        c = c if abs(c) > 1e-30 else 1e-30
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > 1e-30 else 1e-30)
        c = 1.0 + aa / c
        c = c if abs(c) > 1e-30 else 1e-30
        de = d * c
        h *= de
        if abs(de - 1.0) < 3e-12:
            break
    return h


def _ibeta(a: float, b: float, x: float) -> float:
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    bt = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x))
    if x < (a + 1) / (a + b + 2):
        return bt * _betacf(a, b, x) / a
    return 1 - bt * _betacf(b, a, 1 - x) / b


def p_two_sided(t: float, df: float) -> float:
    return _ibeta(df / 2.0, 0.5, df / (df + t * t))


def t_crit(df: float, alpha: float = 0.05) -> float:
    lo, hi = 0.0, 50.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if p_two_sided(mid, df) > alpha:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def solve(A: list[list[float]], B: list[list[float]]) -> list[list[float]]:
    """A X = B (가우스 소거, 부분 피벗). 특이 행렬이면 ValueError."""
    k, m = len(A), len(B[0])
    M = [A[i][:] + B[i][:] for i in range(k)]
    for c in range(k):
        p = max(range(c, k), key=lambda r: abs(M[r][c]))
        if abs(M[p][c]) < 1e-12:
            raise ValueError("singular")
        M[c], M[p] = M[p], M[c]
        pv = M[c][c]
        M[c] = [v / pv for v in M[c]]
        for r in range(k):
            if r != c and M[r][c] != 0.0:
                f = M[r][c]
                M[r] = [a - f * b for a, b in zip(M[r], M[c])]
    return [row[k:] for row in M]


def ols_cluster(X: list[list[float]], y: list[float], cl: list, small: str = "n-k") -> dict:
    """OLS 와 군집(cluster) 강건 표준오차. small = 'n-k'(G/(G-1)·(n-1)/(n-k)) 또는 'g'(G/(G-1))."""
    n, k = len(X), len(X[0])
    XtX = [[0.0] * k for _ in range(k)]
    Xty = [0.0] * k
    for xi, yi in zip(X, y):
        for a in range(k):
            xa = xi[a]
            if xa == 0.0:
                continue
            Xty[a] += xa * yi
            row = XtX[a]
            for b in range(a, k):
                row[b] += xa * xi[b]
    for a in range(k):
        for b in range(a):
            XtX[a][b] = XtX[b][a]
    inv = solve(XtX, [[1.0 if i == j else 0.0 for j in range(k)] for i in range(k)])
    beta = [sum(inv[a][b] * Xty[b] for b in range(k)) for a in range(k)]
    sc: dict = {}
    for xi, yi, g in zip(X, y, cl):
        e = yi - sum(b * v for b, v in zip(beta, xi))
        s = sc.setdefault(g, [0.0] * k)
        for a in range(k):
            s[a] += xi[a] * e
    G = len(sc)
    meat = [[0.0] * k for _ in range(k)]
    for s in sc.values():
        for a in range(k):
            for b in range(k):
                meat[a][b] += s[a] * s[b]
    mid = [[sum(inv[a][c] * meat[c][b] for c in range(k)) for b in range(k)] for a in range(k)]
    V = [[sum(mid[a][c] * inv[c][b] for c in range(k)) for b in range(k)] for a in range(k)]
    corr = G / (G - 1) if G > 1 else 1.0
    if small == "n-k" and n > k:
        corr *= (n - 1) / (n - k)
    se = [math.sqrt(max(V[a][a] * corr, 0.0)) for a in range(k)]
    return {"beta": beta, "se": se, "n": n, "G": G}


def coef(res: dict, j: int, scale: float = 1.0) -> dict:
    b, se, df = res["beta"][j], res["se"][j], max(res["G"] - 1, 1)
    if se <= 0:
        return {"b": round(b * scale, 5), "se": None, "lo": None, "hi": None, "p": None}
    tc = t_crit(df)
    return {"b": round(b * scale, 5), "se": round(se * scale, 5), "lo": round((b - tc * se) * scale, 5),
            "hi": round((b + tc * se) * scale, 5), "p": round(p_two_sided(b / se, df), 5)}


def haversine(a: tuple, b: tuple) -> float:
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371.0 * math.asin(math.sqrt(h))


# ------------------------------------------------------------------ 자료
def load() -> dict:
    pac = json.loads((SEED / "subsea_pacific_20261217.json").read_text(encoding="utf-8"))
    glo = json.loads((SEED / "subsea_global_20261221.json").read_text(encoding="utf-8"))
    mac = json.loads((SEED / "subsea_macro_20261221.json").read_text(encoding="utf-8"))
    pcab = [{"id": c["name"], "rfs": c["rfs"], "c": sorted({KOR2ISO[m] for m in c["major"] if m in KOR2ISO}), "tb": c.get("tbps")} for c in pac["cables"]]
    gcab = [{"id": c["id"], "rfs": c["rfs"], "c": c["c"], "tb": None} for c in glo["cables"] if c["rfs"] is not None and len(c["c"]) >= 2]
    gdp = {k: {int(y): v for y, v in d.items()} for k, d in mac["gdp"].items()}
    return {"pcab": pcab, "gcab": gcab, "gdp": gdp, "coords": mac["coords"], "n_pac": len(pac["cables"]), "n_glo_all": len(glo["cables"])}


def lngdp(gdp: dict, c: str, t: int) -> float | None:
    v = gdp.get(c, {}).get(t)
    return math.log(v) if v else None


# ------------------------------------------------------------------ 그림 2-1
def fig1(D: dict, s: int, sample: str = "pacific") -> dict:
    """sample='pacific': 용량(Gbps, 설계 용량 누적) / 'global': 케이블 건수 누적(용량 자료 없음).
    미중 쌍을 뺀 모든 쌍으로 연도 고정효과를 둔 ln(1+용량) ~ ln(GDP_i x GDP_j) 를 적합하고 미중 쌍의 잔차를 낸다."""
    if sample == "pacific":
        cabs = [c for c in D["pcab"] if c["tb"] is not None]
        nodes = sorted(KOR2ISO.values())
    else:
        cabs = D["gcab"]
        nodes = sorted({c for cb in cabs for c in cb["c"] if c in D["gdp"]})
    nodes = [n for n in nodes if n in D["gdp"]]
    nset = set(nodes)
    dy = list(combinations(nodes, 2))
    didx = {d: i for i, d in enumerate(dy)}
    years = list(range(2000, 2031))
    plan_from = LAST + 1 - s
    onset: dict = {}
    for c in cabs:
        amt = c["tb"] * 1000 if sample == "pacific" else 1.0
        cs = [x for x in c["c"] if x in nset]
        for a_, b_ in combinations(cs, 2):
            d = (a_, b_) if (a_, b_) in didx else (b_, a_)
            onset.setdefault(didx[d], []).append((c["rfs"] - s, amt))
    uc = didx[("CHN", "USA")]

    def stock(i: int, t: int) -> float:
        return sum(m for y0, m in onset.get(i, ()) if y0 <= t)

    lg = {t: {n: math.log(D["gdp"][n][t]) for n in nodes if t in D["gdp"][n]} for t in years}
    X, Y, YR = [], [], []
    for t in years:
        for i, (a_, b_) in enumerate(dy):
            if i == uc or a_ not in lg[t] or b_ not in lg[t]:
                continue
            X.append(lg[t][a_] + lg[t][b_])
            Y.append(math.log1p(stock(i, t)))
            YR.append(t)
    mx, my, cnt = {}, {}, {}
    for x, y, t in zip(X, Y, YR):
        mx[t] = mx.get(t, 0) + x
        my[t] = my.get(t, 0) + y
        cnt[t] = cnt.get(t, 0) + 1
    for t in cnt:
        mx[t] /= cnt[t]
        my[t] /= cnt[t]
    sxx = sum((x - mx[t]) ** 2 for x, t in zip(X, YR))
    sxy = sum((x - mx[t]) * (y - my[t]) for x, y, t in zip(X, Y, YR))
    slope = sxy / sxx
    res = [y - my[t] - slope * (x - mx[t]) for x, y, t in zip(X, Y, YR)]
    sd = math.sqrt(sum(r * r for r in res) / (len(res) - len(cnt) - 1))
    syy = sum((y - my[t]) ** 2 for y, t in zip(Y, YR))
    r2 = 1 - sum(r * r for r in res) / syy if syy else 0.0
    ib = years.index(BASE)
    out = {"years": years, "plan_from": plan_from, "slope": round(slope, 4), "sd": round(sd, 4), "r2": round(r2, 3), "n": len(X),
           "n_dyads": len(dy) - 1, "n_cables": len(cabs), "unit": "Gbps" if sample == "pacific" else "건",
           "A": [], "B": [], "cap": [], "gdp_prod": []}
    base_cap = stock(uc, BASE)
    base_dem = D["gdp"]["USA"][BASE] * D["gdp"]["CHN"][BASE]
    for t in years:
        x = lg[t]["CHN"] + lg[t]["USA"]
        pred = my[t] + slope * (x - mx[t])
        cap = stock(uc, t)
        act = math.log1p(cap)
        out["A"].append({"act": round(act, 3), "pred": round(pred, 3), "res": round(act - pred, 3)})
        dem_idx = D["gdp"]["USA"][t] * D["gdp"]["CHN"][t] / base_dem * 100
        cap_idx = cap / base_cap * 100 if base_cap else None
        out["B"].append({"cap": None if cap_idx is None else round(cap_idx, 1), "dem": round(dem_idx, 1),
                         "gap": None if cap_idx is None else round(cap_idx - dem_idx, 1)})
        out["cap"].append(round(cap, 1))
        out["gdp_prod"].append(round(D["gdp"]["USA"][t] * D["gdp"]["CHN"][t] / 1000, 1))
    return out


# ------------------------------------------------------------------ 그림 2-2
def fig2(D: dict, sample: str, s: int, dv: str) -> dict:
    cabs = D["pcab"] if sample == "pacific" else D["gcab"]
    if sample == "pacific":
        nodes = sorted(KOR2ISO.values())
    else:
        nodes = sorted({c for cb in cabs for c in cb["c"] if c in D["gdp"] and c in D["coords"]})
    nodes = [n for n in nodes if n in D["gdp"] and n in D["coords"]]
    nset = set(nodes)
    dy = list(combinations(nodes, 2))
    didx = {d: i for i, d in enumerate(dy)}
    dist = [math.log(max(haversine(D["coords"][a], D["coords"][b]), 50.0)) for a, b in dy]
    ev: dict = {}          # (dyad, year) -> 새로 생긴 직결(1) 및 용량(Gbps)
    for c in cabs:
        if c["rfs"] > LAST:
            continue
        t = c["rfs"] - s
        cs = [x for x in c["c"] if x in nset]
        for a, b in combinations(cs, 2):
            d = (a, b) if (a, b) in didx else (b, a)
            if d not in didx:
                continue
            k = (didx[d], t)
            e = ev.setdefault(k, [0, 0.0])
            e[0] = 1
            if c["tb"] is not None:
                e[1] += c["tb"] * 1000
    last = LAST - s
    out = []
    for end in range(2000 + WIN - 1, last + 1):
        yrs = list(range(end - WIN + 1, end + 1))
        X, y, cl = [], [], []
        n_ev = 0
        for ti, t in enumerate(yrs):
            lg = {n: lngdp(D["gdp"], n, t) for n in nodes}
            dum = [1.0 if ti == j else 0.0 for j in range(1, WIN)]
            for i, (a, b) in enumerate(dy):
                if lg[a] is None or lg[b] is None:
                    continue
                e = ev.get((i, t))
                yy = (e[0] if e else 0) if dv == "ind" else (math.log1p(e[1]) if e else 0.0)
                n_ev += (e[0] if e else 0)
                X.append([1.0, lg[a] + lg[b], dist[i]] + dum)
                y.append(float(yy))
                cl.append(i)
        try:
            r = ols_cluster(X, y, cl)
        except ValueError:
            continue
        o = coef(r, 1)
        o.update({"end": end, "n": r["n"], "G": r["G"], "ev": n_ev})
        o["star"] = bool(o["p"] is not None and o["p"] < 0.05)
        out.append(o)
    return {"nodes": len(nodes), "dyads": len(dy), "cables": sum(1 for c in cabs if c["rfs"] <= LAST and len([x for x in c["c"] if x in nset]) >= 2), "series": out}


# ------------------------------------------------------------------ 그림 2-3
def us_share(D: dict, sample: str, s: int, weight: str) -> dict:
    cabs = D["pcab"] if sample == "pacific" else D["gcab"]
    tot: dict = {}
    us: dict = {}
    nc: dict = {}
    for c in cabs:
        if c["rfs"] - s > 2012:
            continue
        w = 1.0
        if weight == "cap":
            if c["tb"] is None:
                continue
            w = c["tb"]
        for x in c["c"]:
            tot[x] = tot.get(x, 0) + w
            nc[x] = nc.get(x, 0) + 1
            if "USA" in c["c"]:
                us[x] = us.get(x, 0) + w
    return {x: us.get(x, 0) / tot[x] for x in tot if x != "USA" and nc[x] >= MIN_CABLES_T and tot[x] > 0}


def panel3(D: dict, sample: str, s: int, weight: str) -> tuple:
    cabs = D["pcab"] if sample == "pacific" else D["gcab"]
    T = us_share(D, sample, s, weight)
    last = LAST - s
    new: dict = {}
    for c in cabs:
        if c["rfs"] > LAST:
            continue
        t = c["rfs"] - s
        if t < 2000 or t > last:
            continue
        for x in c["c"]:
            if x == "USA" or x not in T:
                continue
            e = new.setdefault((x, t), [0, 0])
            e[0] += 1
            e[1] += 0 if "USA" in c["c"] else 1
    rows = [(x, t, e[1] / e[0], e[0]) for (x, t), e in sorted(new.items())]
    return rows, T, last


def demean(vals: list[list[float]], groups: list) -> list[list[float]]:
    sums: dict = {}
    for v, g in zip(vals, groups):
        s_ = sums.setdefault(g, [[0.0] * len(v), 0])
        for j, x in enumerate(v):
            s_[0][j] += x
        s_[1] += 1
    return [[x - sums[g][0][j] / sums[g][1] for j, x in enumerate(v)] for v, g in zip(vals, groups)]


def fe_reg(rows: list, T: dict, cols: list, years: list[int], drop_year: int) -> dict:
    """국가 고정효과(그룹 평균 제거) + 연도 더미 + cols(처치 x 구간 더미) 회귀. cols = [(이름, 함수 t->0/1)]."""
    yd = [t for t in years if t != drop_year]
    Xr, y, g = [], [], []
    for x, t, share, k in rows:
        row = [T[x] * f(t) for _, f in cols] + [1.0 if t == yy else 0.0 for yy in yd]
        Xr.append(row)
        y.append(share)
        g.append(x)
    Xd = demean(Xr, g)
    yd_ = demean([[v] for v in y], g)
    keep = [j for j in range(len(Xd[0])) if sum(r[j] ** 2 for r in Xd) > 1e-9]
    Xk = [[r[j] for j in keep] for r in Xd]
    r = ols_cluster(Xk, [v[0] for v in yd_], g, small="g")
    pos = {j: i for i, j in enumerate(keep)}
    return {"res": r, "pos": pos, "ncols": len(cols)}


def fig3(D: dict, sample: str, s: int, weight: str, bw: int = 1) -> dict:
    rows, T, last = panel3(D, sample, s, weight)
    if len(rows) < 10:
        return {}
    years = sorted({t for _, t, _, _ in rows})
    es = []
    # bw=1 이면 연도별, bw=2 이면 2년 구간(기준 구간 = 2011~2012). 구간 경계가 2013, 2017 에 맞는다.
    def bin_of(t: int) -> int:
        return -((2012 - t) // bw) if bw > 1 else t - 2012
    bins = sorted({bin_of(t) for t in years})
    base_bin = bin_of(2012)
    if base_bin not in {bin_of(r[1]) for r in rows}:      # 기준 구간에 신규 케이블이 없으면 그 이전 가장 가까운 구간을 기준으로 삼는다
        base_bin = max(b for b in bins if b < base_bin)
    cols = [(b, (lambda tt, b=b: 1.0 if bin_of(tt) == b else 0.0)) for b in bins if b != base_bin]
    ydrop = ([t for t in years if bin_of(t) == base_bin] or [years[0]])[0]
    try:
        m = fe_reg(rows, T, cols, years, ydrop)
        for j, (b, _) in enumerate(cols):
            if j in m["pos"]:
                c = coef(m["res"], m["pos"][j], 0.1)
                ts = [t for t in years if bin_of(t) == b]
                c["y0"], c["y1"] = (2012 + (b - 1) * bw + 1, 2012 + b * bw) if bw > 1 else (2012 + b, 2012 + b)
                c["y"] = (c["y0"] + c["y1"]) / 2
                c["n"] = sum(1 for r in rows if bin_of(r[1]) == b)
                es.append(c)
    except ValueError:
        pass
    b0, b1 = (2012 + (base_bin - 1) * bw + 1, 2012 + base_bin * bw) if bw > 1 else (2012 + base_bin, 2012 + base_bin)
    es.append({"y": (b0 + b1) / 2, "y0": b0, "y1": b1, "b": 0.0, "se": 0.0, "lo": 0.0, "hi": 0.0, "p": None, "base": True})
    es.sort(key=lambda e: e["y"])
    did = {}
    for key, defs in (("post13", [("a", lambda t: 1.0 if t >= 2013 else 0.0)]),
                      ("post17", [("a", lambda t: 1.0 if t >= 2017 else 0.0)]),
                      ("joint", [("a", lambda t: 1.0 if 2013 <= t <= 2016 else 0.0), ("b", lambda t: 1.0 if t >= 2017 else 0.0)])):
        try:
            m = fe_reg(rows, T, defs, years, years[0])
            did[key] = [dict(coef(m["res"], m["pos"][j], 0.1), n=m["res"]["n"], G=m["res"]["G"]) for j in range(len(defs)) if j in m["pos"]]
        except ValueError:
            did[key] = []
    pre = [r[2] for r in rows if r[1] < 2013]
    post = [r[2] for r in rows if r[1] >= 2013]
    hi_t = sorted(T.values())
    return {"n_rows": len(rows), "n_countries": len({r[0] for r in rows}), "n_T": len(T), "years": [years[0], years[-1]],
            "mean_pre": round(sum(pre) / max(len(pre), 1), 3), "mean_post": round(sum(post) / max(len(post), 1), 3), "bw": bw,
            "T_median": round(hi_t[len(hi_t) // 2], 3), "es": es, "did": did}


# ------------------------------------------------------------------ 요약 문장(결과 숫자에서 만든다. 화면에 하드코딩하지 않는다)
def rng(ys: list[int]) -> str:
    ys = sorted(ys)
    out, i = [], 0
    while i < len(ys):
        j = i
        while j + 1 < len(ys) and ys[j + 1] == ys[j] + 1:
            j += 1
        out.append(str(ys[i]) if i == j else f"{ys[i]}~{ys[j]}")
        i = j + 1
    return ", ".join(out) if out else "없음"


def sg(v: float, d: int = 1) -> str:
    return f"{v:+.{d}f}"


def pv(p: float | None) -> str:
    if p is None:
        return "p 없음"
    return "p<0.001" if p < 0.001 else f"p={p:.3f}"


def summ1(f: dict) -> dict:
    ys, pf = f["years"], f["plan_from"]
    real = [(t, a["res"]) for t, a in zip(ys, f["A"]) if t < pf]
    plan = [(t, a["res"]) for t, a in zip(ys, f["A"]) if t >= pf]
    pk = max(real, key=lambda x: x[1])
    below = [t for t, r in real if r < 0 and t >= 2005]
    first_neg_plan = next((t for t, r in plan if r < 0), None)
    a = f"미중 쌍 잔차는 {pk[0]}년 {sg(pk[1])}(최대), {real[-1][0]}년 {sg(real[-1][1])}."
    a += f" 개통분만으로는 0 아래인 해가 {rng(below)}." if below else " 개통분 구간에서 0 아래로 내려간 해는 없다(2005년 이후)."
    a += f" 계획분을 넣으면 {first_neg_plan}년부터 0 아래." if first_neg_plan else " 계획분을 넣어도 0 아래로 내려가지 않는다."
    gp = [(t, b["gap"]) for t, b in zip(ys, f["B"]) if b["gap"] is not None]
    real_g = [(t, g) for t, g in gp if t < pf]
    plan_g = [(t, g) for t, g in gp if t >= pf]
    neg_g = [t for t, g in real_g if g < 0 and t >= 2005]
    pkg = max(real_g, key=lambda x: x[1])
    fg = next((t for t, g in plan_g if g < 0), None)
    b = f"수요지수(2010=100)는 {real_g[-1][0]}년 {f['B'][ys.index(real_g[-1][0])]['dem']:.0f}까지 올랐고, 용량지수와의 차이(용량-수요)는 {pkg[0]}년 {sg(pkg[1], 0)}(최대), {real_g[-1][0]}년 {sg(real_g[-1][1], 0)}."
    b += f" 개통분 구간에서 수요가 앞선(차이<0) 해는 {rng(neg_g)}." if neg_g else ""
    b += f" 계획분을 넣으면 {fg}년부터 0 아래." if fg else ""
    return {"A": a, "B": b}


def summ2(f: dict, name: str) -> str:
    ser = f["series"]
    ns = [o["end"] for o in ser if not o["star"]]
    st = sum(1 for o in ser if o["star"])
    t = f"{name}: 5년 창 {len(ser)}개 중 {st}개에서 GDP 계수가 유의(★)."
    t += f" 유의하지 않은 창(끝 연도): {rng(ns)}." if ns else " 유의성이 끊긴 창은 없다."
    return t


def summ3(f: dict) -> str:
    """계수는 처치(미국 연결 비중) +10%p당 비미국 노선 비중의 변화(%p)."""
    if not f or not f.get("did"):
        return "추정 가능한 표본이 부족하다."
    d = f["did"]
    p13, p17 = d["post13"][0], d["post17"][0]
    j = d["joint"]

    def sig(o: dict) -> str:
        return "유의" if (o["p"] is not None and o["p"] < 0.05) else "유의하지 않음"

    t = f"DiD 계수는 Post13 {sg(p13['b'] * 100)}%p({pv(p13['p'])}, {sig(p13)}), Post17 {sg(p17['b'] * 100)}%p({pv(p17['p'])}, {sig(p17)})."
    if len(j) == 2:
        t += f" 구간을 나누면 2013~16은 {sg(j[0]['b'] * 100)}%p({pv(j[0]['p'])}, {sig(j[0])}), 2017 이후는 {sg(j[1]['b'] * 100)}%p({pv(j[1]['p'])}, {sig(j[1])})."
    es = [e for e in f["es"] if not e.get("base") and e.get("p") is not None]
    pre = [e for e in es if e["y1"] <= 2012]
    post = [e for e in es if e["y0"] >= 2013]
    if pre:
        t += f" 기준 이전 계수 {len(pre)}개 중 {sum(1 for e in pre if e['p'] < 0.05)}개가 0과 달라 사전 추세에 주의."
    if post:
        up = sum(1 for e in post if e["p"] < 0.05 and e["b"] > 0)
        dn = sum(1 for e in post if e["p"] < 0.05 and e["b"] < 0)
        t += f" 기준 대비 2013년 이후 계수 {len(post)}개 중 유의한 양(+)은 {up}개, 유의한 음(-)은 {dn}개."
    return t


def main() -> None:
    D = load()
    R = {"as_of": "2026-12-21", "last_open_year": LAST, "base_index_year": BASE, "window": WIN, "min_cables_T": MIN_CABLES_T,
         "n": {"pac_cables": D["n_pac"], "pac_cables_cap": sum(1 for c in D["pcab"] if c["tb"] is not None), "glo_cables_all": D["n_glo_all"],
               "glo_cables_intl": len(D["gcab"])},
         "f1": {}, "f2": {}, "f3": {}}
    for s in LAGS:
        k = f"lag{s}"
        R["f1"][k] = {sm: fig1(D, s, sm) for sm in ("pacific", "global")}
        for sample in ("pacific", "global"):
            R["f2"].setdefault(sample, {})[k] = {"ind": fig2(D, sample, s, "ind")}
            if sample == "pacific":
                R["f2"][sample][k]["cap"] = fig2(D, sample, s, "cap")
            bw = 2 if sample == "pacific" else 1
            R["f3"].setdefault(sample, {})[k] = {"count": fig3(D, sample, s, "count", bw)}
            if sample == "pacific":
                R["f3"][sample][k]["cap"] = fig3(D, sample, s, "cap", bw)
        print("lag", s, "done")
    R["sum"] = {"f1": {k: {sm: summ1(R["f1"][k][sm]) for sm in R["f1"][k]} for k in R["f1"]},
                "f2": {sm: {k: {dv: summ2(v, "태평양" if sm == "pacific" else "전 세계") for dv, v in R["f2"][sm][k].items()} for k in R["f2"][sm]} for sm in R["f2"]},
                "f3": {sm: {k: {w: summ3(v) for w, v in R["f3"][sm][k].items()} for k in R["f3"][sm]} for sm in R["f3"]}}
    OUT.write_text(json.dumps(R, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print("wrote", OUT.name, OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
