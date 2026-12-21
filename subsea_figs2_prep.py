"""Figures 2 전처리: 회귀와 잔차를 계산해 data/seed/subsea_figs2_result_20261221.json 을 만든다(표준 라이브러리만 사용).
사이트 빌드(subsea_figs2.py)는 이 JSON 만 읽는다. 자료나 모형을 바꾸면 이 스크립트를 다시 돌려 JSON 을 새로 만든다:
    python subsea_figs2_prep.py

입력(모두 저장소 안):
  data/seed/subsea_pacific_20261217.json  태평양 12개국 케이블 79건(개통 연도, 착지국, 설계 용량 Tbps)
  data/seed/subsea_global_20261221.json   TeleGeography 전 세계 케이블 716건(개통 연도, 착지국을 주권국으로 묶음, 용량 없음)
  data/seed/subsea_macro_20261221.json    IMF GDP(명목, 십억 달러), 수도 좌표(세계은행)
  data/seed/subsea_ideal_20261222.json   UNGA 이상점(Bailey-Strezhnev-Voeten, Harvard Dataverse, CC0)
산식과 한계는 문서/코드북_패널.md 의 {#subsea_figs_b}.
"""
from __future__ import annotations

import json
import math
import re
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
MIN_CABLES_T = 2       # 처치 강도(미국 연결 비중)를 계산할 최소 케이블 수
RIVAL = {"CHN", "RUS"}   # 경쟁 쌍 더미: (미국 또는 미국 조약 동맹국) x (중국 또는 러시아)
T_START, T_END = 2000, 2008   # 처치 강도 산출 구간(결정 연도). 이벤트 스터디 기준 구간(2011~2012)보다 앞선다
IP_LAST = 2025         # UNGA 이상점 자료의 마지막 연도(이후 연도는 이 값을 쓴다)
# 미국 집단방위조약 당사국(국무부 "U.S. Collective Defense Arrangements" 2017-01-20 판, 시점 고정): 북대서양조약, ANZUS, 필리핀, SEATO(태국), 일본, 한국, 리오조약
ALLY = set("ALB BEL BGR CAN HRV CZE DNK EST FRA DEU GRC HUN ISL ITA LVA LTU LUX NLD NOR POL PRT ROU SVK SVN ESP TUR GBR AUS NZL PHL THA JPN KOR "
           "ARG BHS BOL BRA CHL COL CRI CUB DOM ECU SLV GTM HTI HND NIC PAN PRY PER TTO URY VEN".split())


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
    ipd = json.loads((SEED / "subsea_ideal_20261222.json").read_text(encoding="utf-8"))["ip"]
    pcab = [{"id": c["name"], "name": c["name"], "rfs": c["rfs"], "c": sorted({KOR2ISO[m] for m in c["major"] if m in KOR2ISO}), "tb": c.get("tbps")} for c in pac["cables"]]
    gcab = [{"id": c["id"], "name": c["name"], "rfs": c["rfs"], "c": c["c"], "tb": None} for c in glo["cables"] if c["rfs"] is not None and len(c["c"]) >= 2]
    gdp = {k: {int(y): v for y, v in d.items()} for k, d in mac["gdp"].items()}
    return {"pcab": pcab, "gcab": gcab, "gdp": gdp, "coords": mac["coords"], "n_pac": len(pac["cables"]), "n_glo_all": len(glo["cables"]),
            "ip": {k: {int(y): v for y, v in d.items()} for k, d in ipd.items()}}


def lngdp(gdp: dict, c: str, t: int) -> float | None:
    v = gdp.get(c, {}).get(t)
    return math.log(v) if v else None


# ------------------------------------------------------------------ 그림 2-1
def short_name(n: str) -> str:
    m = re.search(r"\(([^)]+)\)", n)
    return m.group(1) if m else n


def ipv(D: dict, c: str, t: int) -> float | None:
    """UNGA 이상점(BSV). 자료가 2025년까지라 2026년 이후는 2025년 값을 쓴다."""
    d = D["ip"].get(c)
    if not d:
        return None
    return d.get(min(t, IP_LAST))


def fit_year_fe(rows: list, k: int) -> dict:
    """rows = (연도, x1..xk, y). 연도 고정효과(그 해 평균 제거) + OLS. 기울기, R2(그 해 평균 제거 후), 연도 평균을 돌려준다."""
    sx: dict = {}
    for r in rows:
        a = sx.setdefault(r[0], [0.0] * (k + 1) + [0])
        for j in range(k + 1):
            a[j] += r[1 + j]
        a[k + 1] += 1
    mean = {t: [v / a[k + 1] for v in a[: k + 1]] for t, a in sx.items()}
    XtX = [[0.0] * k for _ in range(k)]
    Xty = [0.0] * k
    syy = 0.0
    for r in rows:
        m = mean[r[0]]
        dx = [r[1 + j] - m[j] for j in range(k)]
        dy = r[1 + k] - m[k]
        syy += dy * dy
        for a_ in range(k):
            Xty[a_] += dx[a_] * dy
            for b_ in range(k):
                XtX[a_][b_] += dx[a_] * dx[b_]
    beta = [v[0] for v in solve(XtX, [[v] for v in Xty])]
    ssr = 0.0
    for r in rows:
        m = mean[r[0]]
        e = (r[1 + k] - m[k]) - sum(beta[j] * (r[1 + j] - m[j]) for j in range(k))
        ssr += e * e
    return {"beta": beta, "mean": mean, "r2": 1 - ssr / syy if syy else 0.0, "ssr": ssr, "n": len(rows), "n_years": len(mean)}


def fig1(D: dict, s: int, sample: str = "pacific", mode: str = "all") -> dict:
    """sample='pacific': 용량(Gbps, 설계 용량 누적) / 'global': 케이블 건수 누적(용량 자료 없음).
    mode='all': 미중 쌍을 뺀 모든 쌍, 'ever': 2030년까지 한 번이라도 연결(계획 포함)되는 쌍만.
    연도 고정효과를 둔 ln(1+용량) ~ ln(GDP_i x GDP_j) + ln 거리 를 적합하고 미중 쌍의 잔차를 낸다."""
    if sample == "pacific":
        cabs = [c for c in D["pcab"] if c["tb"] is not None]
        nodes = sorted(KOR2ISO.values())
    else:
        cabs = D["gcab"]
        nodes = sorted({c for cb in cabs for c in cb["c"] if c in D["gdp"]})
    nodes = [n for n in nodes if n in D["gdp"] and n in D["coords"]]
    nset = set(nodes)
    dy = list(combinations(nodes, 2))
    didx = {d: i for i, d in enumerate(dy)}
    years = list(range(2000, 2031))
    plan_from = LAST + 1 - s
    onset: dict = {}
    opens = []
    for c in cabs:
        amt = c["tb"] * 1000 if sample == "pacific" else 1.0
        cs = [x for x in c["c"] if x in nset]
        for a_, b_ in combinations(cs, 2):
            d = (a_, b_) if (a_, b_) in didx else (b_, a_)
            onset.setdefault(didx[d], []).append((c["rfs"] - s, amt))
        if "USA" in cs and "CHN" in cs:
            opens.append({"y": c["rfs"] - s, "n": c.get("name") or str(c["id"]), "rfs": c["rfs"]})
    uc = didx[("CHN", "USA")]
    ever = set(onset)

    def stock(i: int, t: int) -> float:
        return sum(m for y0, m in onset.get(i, ()) if y0 <= t)

    dist = {i: math.log(max(haversine(D["coords"][a_], D["coords"][b_]), 50.0)) for i, (a_, b_) in enumerate(dy)}
    lg = {t: {n: math.log(D["gdp"][n][t]) for n in nodes if t in D["gdp"][n]} for t in years}
    rows, rows1 = [], []
    for t in years:
        for i, (a_, b_) in enumerate(dy):
            if i == uc or a_ not in lg[t] or b_ not in lg[t]:
                continue
            if mode == "ever" and i not in ever:
                continue
            x1 = lg[t][a_] + lg[t][b_]
            y = math.log1p(stock(i, t))
            rows.append((t, x1, dist[i], y))
            rows1.append((t, x1, y))
    f2_ = fit_year_fe(rows, 2)
    f1_ = fit_year_fe(rows1, 1)
    b1, b2 = f2_["beta"]
    sd = math.sqrt(f2_["ssr"] / (len(rows) - f2_["n_years"] - 2))
    base_cap = stock(uc, BASE)
    base_dem = D["gdp"]["USA"][BASE] * D["gdp"]["CHN"][BASE]
    out = {"years": years, "plan_from": plan_from, "slope": round(b1, 4), "b_dist": round(b2, 4), "sd": round(sd, 4), "r2": round(f2_["r2"], 3),
           "r2_nodist": round(f1_["r2"], 3), "n": len(rows), "n_dyads": len({i for i in range(len(dy)) if i != uc and (mode == "all" or i in ever)}),
           "n_cables": len(cabs), "unit": "Gbps" if sample == "pacific" else "건", "A": [], "B": [], "cap": [], "gdp_prod": []}
    for t in years:
        m = f2_["mean"][t]
        x1 = lg[t]["CHN"] + lg[t]["USA"]
        pred = m[2] + b1 * (x1 - m[0]) + b2 * (dist[uc] - m[1])
        cap = stock(uc, t)
        act = math.log1p(cap)
        out["A"].append({"act": round(act, 3), "pred": round(pred, 3), "res": round(act - pred, 3)})
        dem_idx = D["gdp"]["USA"][t] * D["gdp"]["CHN"][t] / base_dem * 100
        cap_idx = cap / base_cap * 100 if base_cap else None
        out["B"].append({"cap": None if cap_idx is None else round(cap_idx, 1), "dem": round(dem_idx, 1),
                         "gap": None if cap_idx is None else round(cap_idx - dem_idx, 1)})
        out["cap"].append(round(cap, 1))
        out["gdp_prod"].append(round(D["gdp"]["USA"][t] * D["gdp"]["CHN"][t] / 1000, 1))
    real = [o for o in opens if o["y"] < plan_from]
    plan = [o for o in opens if o["y"] >= plan_from]
    lo = max((o["y"] for o in real), default=None)
    out["opens"] = {"last": lo, "last_names": [short_name(o["n"]) for o in real if o["y"] == lo], "n_real": len(real),
                    "n_after_last": len([o for o in real if lo is not None and o["y"] > lo]), "n_plan": len(plan), "plan_years": sorted(o["y"] for o in plan),
                    "dist_km": round(math.exp(dist[uc]))}
    return out


# ------------------------------------------------------------------ 그림 2-2
def fig2(D: dict, sample: str, s: int, dv: str) -> dict:
    cabs = D["pcab"] if sample == "pacific" else D["gcab"]
    nodes = sorted(KOR2ISO.values()) if sample == "pacific" else sorted({c for cb in cabs for c in cb["c"] if c in D["gdp"] and c in D["coords"]})
    nodes = [n for n in nodes if n in D["gdp"] and n in D["coords"]]
    nset = set(nodes)
    dy = list(combinations(nodes, 2))
    didx = {d: i for i, d in enumerate(dy)}
    dist = [math.log(max(haversine(D["coords"][a], D["coords"][b]), 50.0)) for a, b in dy]
    ev: dict = {}
    for c in cabs:
        if c["rfs"] > LAST:
            continue
        t = c["rfs"] - s
        cs = [x for x in c["c"] if x in nset]
        for a, b in combinations(cs, 2):
            d = (a, b) if (a, b) in didx else (b, a)
            if d not in didx:
                continue
            e = ev.setdefault((didx[d], t), [0, 0.0])
            e[0] = 1
            if c["tb"] is not None:
                e[1] += c["tb"] * 1000
    last = LAST - s
    base_out, int_out, riv_out = [], [], []
    ally_us = ALLY | {"USA"}
    rival = {i for i, (a, b) in enumerate(dy) if (a in ally_us and b in RIVAL) or (b in ally_us and a in RIVAL)}
    no_ip = sorted(n for n in nodes if ipv(D, n, 2012) is None)
    for end in range(2000 + WIN - 1, last + 1):
        yrs = list(range(end - WIN + 1, end + 1))
        X, y, cl = [], [], []
        Xi, yi, cli, gds = [], [], [], []
        XR = []
        n_ev = 0
        for ti, t in enumerate(yrs):
            lg = {n: lngdp(D["gdp"], n, t) for n in nodes}
            ipt = {n: ipv(D, n, t) for n in nodes}
            dum = [1.0 if ti == j else 0.0 for j in range(1, WIN)]
            for i, (a, b) in enumerate(dy):
                if lg[a] is None or lg[b] is None:
                    continue
                e = ev.get((i, t))
                yy = float((e[0] if e else 0) if dv == "ind" else (math.log1p(e[1]) if e else 0.0))
                n_ev += (e[0] if e else 0)
                G = lg[a] + lg[b]
                X.append([1.0, G, dist[i]] + dum)
                y.append(yy)
                cl.append(i)
                rv = 1.0 if i in rival else 0.0
                XR.append([1.0, G, rv, G * rv, dist[i]] + dum)
                if ipt[a] is not None and ipt[b] is not None:
                    gds.append(abs(ipt[a] - ipt[b]))
                    Xi.append((G, dist[i], dum))
                    yi.append(yy)
                    cli.append(i)
        try:
            r = ols_cluster(X, y, cl)
        except ValueError:
            continue
        o = coef(r, 1)
        o.update({"end": end, "n": r["n"], "G": r["G"], "ev": n_ev})
        o["star"] = bool(o["p"] is not None and o["p"] < 0.05)
        base_out.append(o)
        # 상호작용: 지정학적 거리 z(창 안 평균 0, 표준편차 1)로 표준화
        m = sum(gds) / len(gds)
        sdv = math.sqrt(sum((g - m) ** 2 for g in gds) / len(gds)) or 1.0
        XI = []
        for (G, dd, dum), g in zip(Xi, gds):
            z = (g - m) / sdv
            XI.append([1.0, G, z, G * z, dd] + dum)
        try:
            ri = ols_cluster(XI, yi, cli)
        except ValueError:
            continue
        oi = coef(ri, 3)
        og = coef(ri, 1)
        oi.update({"end": end, "n": ri["n"], "G": ri["G"], "bg": og["b"], "pg": og["p"], "gd_mean": round(m, 3), "gd_sd": round(sdv, 3)})
        oi["star"] = bool(oi["p"] is not None and oi["p"] < 0.05)
        oi["neg"] = bool(oi["star"] and oi["b"] < 0)
        int_out.append(oi)
        if any(r[2] for r in XR):
            try:
                rr = ols_cluster(XR, y, cl)
                orr = coef(rr, 3)
                orr.update({"end": end, "n": rr["n"], "G": rr["G"], "n_rival": len({i for i in cl if i in rival})})
                orr["star"] = bool(orr["p"] is not None and orr["p"] < 0.05)
                orr["neg"] = bool(orr["star"] and orr["b"] < 0)
                riv_out.append(orr)
            except ValueError:
                pass
    return {"nodes": len(nodes), "dyads": len(dy), "cables": sum(1 for c in cabs if c["rfs"] <= LAST and len([x for x in c["c"] if x in nset]) >= 2),
            "series": base_out, "int": {"series": int_out, "no_ip": no_ip}, "rival": {"series": riv_out, "n_pairs": len(rival)}}


# ------------------------------------------------------------------ 그림 2-3
def us_share(D: dict, sample: str, s: int, weight: str) -> dict:
    """처치 강도: 결정 연도(개통 연도 - s)가 T_START~T_END 인 케이블 가운데 미국에 닿는 비중."""
    cabs = D["pcab"] if sample == "pacific" else D["gcab"]
    tot: dict = {}
    us: dict = {}
    nc: dict = {}
    for c in cabs:
        if not (T_START <= c["rfs"] - s <= T_END):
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


def panel3(D: dict, sample: str, s: int, weight: str, mode: str) -> tuple:
    cabs = D["pcab"] if sample == "pacific" else D["gcab"]
    T = us_share(D, sample, s, weight)
    if mode == "noally":
        T = {x: v for x, v in T.items() if x not in ALLY}
    elif mode == "wt":
        T = {x: (0.0 if x in ALLY else v) for x, v in T.items()}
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


def demean(vals: list, groups: list) -> list:
    sums: dict = {}
    for v, g in zip(vals, groups):
        s_ = sums.setdefault(g, [[0.0] * len(v), 0])
        for j, x in enumerate(v):
            s_[0][j] += x
        s_[1] += 1
    return [[x - sums[g][0][j] / sums[g][1] for j, x in enumerate(v)] for v, g in zip(vals, groups)]


def fe_reg(rows: list, T: dict, cols: list, years: list, drop_year: int) -> dict:
    """국가 고정효과(그룹 평균 제거) + 연도 더미 + cols(처치 x 구간 더미) 회귀."""
    yd = [t for t in years if t != drop_year]
    Xr, y, g = [], [], []
    for x, t, share, k in rows:
        Xr.append([T[x] * f(t) for _, f in cols] + [1.0 if t == yy else 0.0 for yy in yd])
        y.append(share)
        g.append(x)
    Xd = demean(Xr, g)
    yd_ = demean([[v] for v in y], g)
    # 앞 열(처치 x 구간 더미)부터 우선해 남기고, 앞선 열과 일차종속인 열(주로 연도 더미)은 뺀다
    keep, basis = [], []
    for j in range(len(Xd[0])):
        v = [r[j] for r in Xd]
        n0 = math.sqrt(sum(x * x for x in v))
        if n0 < 1e-9:
            continue
        w = v[:]
        for bvec in basis:
            dot = sum(a * b for a, b in zip(w, bvec))
            w = [a - dot * b for a, b in zip(w, bvec)]
        nw = math.sqrt(sum(x * x for x in w))
        if nw / n0 > 1e-6:
            keep.append(j)
            basis.append([x / nw for x in w])
    Xk = [[r[j] for j in keep] for r in Xd]
    r = ols_cluster(Xk, [v[0] for v in yd_], g, small="g")
    return {"res": r, "pos": {j: i for i, j in enumerate(keep)}, "ncols": len(cols)}


def fig3(D: dict, sample: str, s: int, weight: str, mode: str, bw: int = 1) -> dict:
    rows, T, last = panel3(D, sample, s, weight, mode)
    if len(rows) < 10 or len({r[0] for r in rows}) < 4:
        return {"n_rows": len(rows), "n_countries": len({r[0] for r in rows}), "n_T": len(T), "empty": True}
    years = sorted({t for _, t, _, _ in rows})

    def bin_of(t: int) -> int:
        return -((2012 - t) // bw) if bw > 1 else t - 2012

    bins = sorted({bin_of(t) for t in years})
    base_bin = bin_of(2012)
    if base_bin not in {bin_of(r[1]) for r in rows}:
        base_bin = max(b for b in bins if b < base_bin)
    cols = [(b, (lambda tt, b=b: 1.0 if bin_of(tt) == b else 0.0)) for b in bins if b != base_bin]
    ydrop = ([t for t in years if bin_of(t) == base_bin] or [years[0]])[0]
    es = []
    try:
        m = fe_reg(rows, T, cols, years, ydrop)
        for j, (b, _) in enumerate(cols):
            if j in m["pos"]:
                c = coef(m["res"], m["pos"][j], 0.1)
                c["y0"], c["y1"] = (2012 + (b - 1) * bw + 1, 2012 + b * bw) if bw > 1 else (2012 + b, 2012 + b)
                c["y"] = (c["y0"] + c["y1"]) / 2
                c["n"] = sum(1 for r in rows if bin_of(r[1]) == b)
                c["ovl"] = c["y1"] <= T_END
                es.append(c)
    except ValueError:
        pass
    b0, b1 = (2012 + (base_bin - 1) * bw + 1, 2012 + base_bin * bw) if bw > 1 else (2012 + base_bin, 2012 + base_bin)
    es.append({"y": (b0 + b1) / 2, "y0": b0, "y1": b1, "b": 0.0, "se": 0.0, "lo": 0.0, "hi": 0.0, "p": None, "base": True, "ovl": False})
    es.sort(key=lambda e: e["y"])
    # DiD: 처치 산출 구간(T_START~T_END)과 겹치는 연도는 기계적 상관이 생기므로 뺀다
    rows_d = [r for r in rows if r[1] > T_END]
    yrs_d = sorted({r[1] for r in rows_d})
    did = {}
    for key, defs in (("post13", [("a", lambda t: 1.0 if t >= 2013 else 0.0)]),
                      ("post17", [("a", lambda t: 1.0 if t >= 2017 else 0.0)]),
                      ("joint", [("a", lambda t: 1.0 if 2013 <= t <= 2016 else 0.0), ("b", lambda t: 1.0 if t >= 2017 else 0.0)])):
        try:
            m = fe_reg(rows_d, T, defs, yrs_d, yrs_d[0])
            did[key] = [dict(coef(m["res"], m["pos"][j], 0.1), n=m["res"]["n"], G=m["res"]["G"]) for j in range(len(defs)) if j in m["pos"]]
        except ValueError:
            did[key] = []
    pre = [r[2] for r in rows if r[1] < 2013]
    post = [r[2] for r in rows if r[1] >= 2013]
    ts = sorted(T.values())
    return {"n_rows": len(rows), "n_rows_did": len(rows_d), "n_countries": len({r[0] for r in rows}), "n_T": len(T), "years": [years[0], years[-1]],
            "mean_pre": round(sum(pre) / max(len(pre), 1), 3), "mean_post": round(sum(post) / max(len(post), 1), 3), "bw": bw,
            "T_median": round(ts[len(ts) // 2], 3), "es": es, "did": did, "ally_in": sorted(x for x in T if x in ALLY), "countries": sorted(T)}


# ------------------------------------------------------------------ 요약 문장(결과 숫자에서 만든다. 화면에 하드코딩하지 않는다)
def rng(ys: list) -> str:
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


def is_sig(o: dict | None) -> bool:
    return bool(o and o.get("p") is not None and o["p"] < 0.05)


def summ1(f: dict) -> dict:
    ys, pf, op = f["years"], f["plan_from"], f["opens"]
    real = [(t, a["res"]) for t, a in zip(ys, f["A"]) if t < pf]
    plan = [(t, a["res"]) for t, a in zip(ys, f["A"]) if t >= pf]
    pk = max(real, key=lambda x: x[1])
    neg_plan = [t for t, r in plan if r < 0]
    a = ""
    if op["last"] is not None:
        a += f"미중 직결 마지막 개통은 {op['last']}년({', '.join(op['last_names'])}), 이후 {pf - 1}년까지 신규 {op['n_after_last']}건."
    a += f" 잔차는 {pk[0]}년 {sg(pk[1])}(최대)에서 {real[-1][0]}년 {sg(real[-1][1])}로 내려왔다."
    if plan:
        a += f" 계획 구간 {plan[0][0]}~{plan[-1][0]}년은 " + (f"{sg(min(r for _, r in plan))}까지 내려가 {rng(neg_plan)}년이 0 아래." if neg_plan else "0 아래로 내려가지 않는다.")
        a += f" 계획 직결 개통 {op['n_plan']}건."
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


def summ2(f: dict, name: str) -> dict:
    ser = f["series"]
    st = sum(1 for o in ser if o["star"])
    ns = [o["end"] for o in ser if not o["star"]]
    base = f"{name} 경제 규모(GDP 곱) 논리: 5년 창 {len(ser)}개 중 {st}개에서 유의(★)." + (" 기준선으로 유지된다." if st == len(ser) else f" 유의하지 않은 창(끝 연도): {rng(ns)}.")
    it = f["int"]["series"]
    neg = [o["end"] for o in it if o["neg"]]
    pos = [o["end"] for o in it if o["star"] and o["b"] > 0]
    t = f"{name} GDP × 지정학적 거리: 창 {len(it)}개 중 음(−)의 ★ {len(neg)}개" + (f"({rng(neg)})" if neg else "") + f", 양(+)의 ★ {len(pos)}개" + (f"({rng(pos)})" if pos else "") + "."
    if neg:
        t += f" 지정학적 거리가 먼 쌍일수록 GDP가 커도 덜 잇는 창은 끝 연도 {neg[0]}년부터다."
    elif it:
        t += " 지정학적 거리가 먼 쌍이 GDP에 비해 덜 이어진다는 증거는 이 표본에서 나오지 않는다."
    rv = f["rival"]["series"]
    rneg = [o["end"] for o in rv if o["neg"]]
    rpos = [o["end"] for o in rv if o["star"] and o["b"] > 0]
    r = f"{name} GDP × 경쟁 쌍(미국 또는 조약 동맹국 × 중국 또는 러시아, {f['rival']['n_pairs']}쌍): 창 {len(rv)}개 중 음(−)의 ★ {len(rneg)}개" + (f"({rng(rneg)})" if rneg else "") + f", 양(+)의 ★ {len(rpos)}개" + (f"({rng(rpos)})" if rpos else "") + "."
    return {"gdp": base, "int": t, "rival": r}


def summ3(f: dict) -> str:
    if not f or f.get("empty") or not f.get("did") or not f["did"].get("joint"):
        return "추정 가능한 표본이 부족하다."
    d = f["did"]
    j = d["joint"]
    p13, p17 = d["post13"][0], d["post17"][0]
    def lab(o: dict) -> str:
        return "유의하지 않음" if not is_sig(o) else ("유의, 양(+)" if o["b"] > 0 else "유의, 음(−)")

    t = ""
    if len(j) == 2:
        t = f"조기 신호(2013~16) {sg(j[0]['b'] * 100)}%p({pv(j[0]['p'])}, {lab(j[0])}), 전면 분절(2017+) {sg(j[1]['b'] * 100)}%p({pv(j[1]['p'])}, {lab(j[1])})."
        pos13 = is_sig(j[0]) and j[0]["b"] > 0
        pos17 = is_sig(j[1]) and j[1]["b"] > 0
        if pos17 and not pos13:
            t += " 양(+)의 우회 효과는 2017년 이후에만 나타난다."
        elif pos17 and pos13:
            t += " 2013~16년에 이미 신호가 있고 2017년 이후 " + ("더 커진다." if j[1]["b"] > j[0]["b"] else "더 커지지는 않는다.")
        elif pos13:
            t += " 양(+)의 효과는 2013~16년에만 나타난다."
        else:
            t += " 양(+)의 우회 효과는 어느 구간에서도 확인되지 않는다."
    t += f" 단일 기점 모형은 Post13 {sg(p13['b'] * 100)}%p({pv(p13['p'])}), Post17 {sg(p17['b'] * 100)}%p({pv(p17['p'])})."
    es = [e for e in f["es"] if not e.get("base") and e.get("p") is not None]
    pre = [e for e in es if e["y1"] <= 2012 and not e["ovl"]]
    post = [e for e in es if e["y0"] >= 2013]
    if pre:
        t += f" 사전 추세(2009~2012년 구간 {len(pre)}개) 중 {sum(1 for e in pre if e['p'] < 0.05)}개가 0과 다르다."
    if post:
        up = sum(1 for e in post if e["p"] < 0.05 and e["b"] > 0)
        dn = sum(1 for e in post if e["p"] < 0.05 and e["b"] < 0)
        t += f" 2013년 이후 계수 {len(post)}개 중 유의한 양(+) {up}개, 음(−) {dn}개."
    return t


def lead(R: dict) -> list:
    g2 = R["f2"]["global"]["lag0"]["ind"]
    ser = g2["series"]
    st = sum(1 for o in ser if o["star"])
    it = g2["int"]["series"]
    neg = [o["end"] for o in it if o["neg"]]
    l1 = f"1. 전 세계 신규 직결은 지금도 경제 규모(GDP 곱)가 큰 쌍에 몰린다: 5년 창 {len(ser)}개 중 {st}개에서 유의(★)." if st else "1. 전 세계 표본에서 GDP 곱의 설명력이 유의하게 나오지 않는다."
    l1 += (f" 지정학적 거리 상호작용은 끝 연도 {rng(neg)}의 {len(neg)}개 창에서 음(−)의 ★." if neg else " 지정학적 거리 상호작용은 어느 창에서도 음(−)으로 유의하지 않다.")
    f1 = R["f1"]["lag0"]["pacific"]["all"]
    pf, op = f1["plan_from"], f1["opens"]
    plan = [(t, a["res"]) for t, a in zip(f1["years"], f1["A"]) if t >= pf]
    neg_plan = [t for t, r in plan if r < 0]
    l2 = f"2. 미중 쌍은 이 법칙에서 이탈한다: 마지막 직결 개통은 {op['last']}년({', '.join(op['last_names'])}) 이후 신규 {op['n_after_last']}건이고, 2026년 잔차는 {sg(f1['A'][f1['years'].index(LAST)]['res'], 2)}"
    l2 += (f", 계획 구간 {rng(neg_plan)}년은 0 아래." if neg_plan else ", 계획 구간에서도 0 아래로 내려가지 않는다.")
    l2 += f" (태평양 설계용량 기준, R\u00b2 {f1['r2']:.3f}로 설명력은 낮다.)"
    tot = e17 = e13 = 0
    best = []
    for sm in R["f3"]:
        for w, d in R["f3"][sm]["lag3"].items():
            for md, f in d.items():
                j = f.get("did", {}).get("joint", []) if f and not f.get("empty") else []
                if len(j) != 2:
                    continue
                tot += 1
                e17 += 1 if is_sig(j[1]) and j[1]["b"] > 0 else 0
                e13 += 1 if is_sig(j[0]) and j[0]["b"] > 0 else 0
                if is_sig(j[1]) and j[1]["b"] > 0:
                    best.append((sm, w, md, j[0], j[1]))
    l3 = f"3. 우회와 분절의 시기: RFS-3년 보정 {tot}개 설정 중 2017년 이후(2017+)가 유의한 양(+)인 설정 {e17}개, 2013~16년(조기 신호)이 유의한 양(+)인 설정 {e13}개."
    if best:
        l3 += " 2017+가 유의한 설정은 " + ", ".join(f"{'태평양' if sm == 'pacific' else '전 세계'} {'용량' if w == 'cap' else '건수'} {dict(all='동맹 구분 없음', wt='비동맹 가중', noally='동맹국 제외')[md]}({sg(j17['b'] * 100)}%p)" for sm, w, md, j13, j17 in best) + "."
    return [l1, l2, l3]


def main() -> None:
    D = load()
    R = {"as_of": "2026-12-22", "last_open_year": LAST, "base_index_year": BASE, "window": WIN, "min_cables_T": MIN_CABLES_T, "t_window": [T_START, T_END],
         "ally_n": len(ALLY), "ip_last": IP_LAST,
         "n": {"pac_cables": D["n_pac"], "pac_cables_cap": sum(1 for c in D["pcab"] if c["tb"] is not None), "glo_cables_all": D["n_glo_all"],
               "glo_cables_intl": len(D["gcab"])},
         "f1": {}, "f2": {}, "f3": {}}
    for s in LAGS:
        k = f"lag{s}"
        R["f1"][k] = {sm: {md: fig1(D, s, sm, md) for md in ("all", "ever")} for sm in ("pacific", "global")}
        for sample in ("pacific", "global"):
            R["f2"].setdefault(sample, {})[k] = {"ind": fig2(D, sample, s, "ind")}
            if sample == "pacific":
                R["f2"][sample][k]["cap"] = fig2(D, sample, s, "cap")
            bw = 2
            R["f3"].setdefault(sample, {})[k] = {}
            for w in (("count", "cap") if sample == "pacific" else ("count",)):
                R["f3"][sample][k][w] = {md: fig3(D, sample, s, w, md, bw) for md in ("all", "wt", "noally")}
        print("lag", s, "done")
    R["sum"] = {"f1": {k: {sm: {md: summ1(v) for md, v in R["f1"][k][sm].items()} for sm in R["f1"][k]} for k in R["f1"]},
                "f2": {sm: {k: {dv: summ2(v, "태평양" if sm == "pacific" else "전 세계") for dv, v in R["f2"][sm][k].items()} for k in R["f2"][sm]} for sm in R["f2"]},
                "f3": {sm: {k: {w: {md: summ3(v) for md, v in R["f3"][sm][k][w].items()} for w in R["f3"][sm][k]} for k in R["f3"][sm]} for sm in R["f3"]}}
    R["sum"]["lead"] = lead(R)
    OUT.write_text(json.dumps(R, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print("wrote", OUT.name, OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
