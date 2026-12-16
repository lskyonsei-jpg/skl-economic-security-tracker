"""패널 3 해저케이블 — 계산부. 표준 라이브러리만 쓴다(CI 의존성 추가 없음).

입력: data/seed/subsea_cables_20261216.json (케이블 1건 = 레코드 1개, 코호트 A = RFS 1990~2016, B = 2017~2026)
방법: Hafner-Burton, Kahler & Montgomery(2009) 2-mode(국가×케이블) → 1-mode(국가×국가) 투영.
      타이 값 = 두 나라가 함께 육양한 케이블 수. 연결강도 = 타이 값의 합(valued degree).
"""
from __future__ import annotations

import json
import math
import random
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEED = HERE / "data" / "seed" / "subsea_cables_20261216.json"

COHORTS = {"A": "1990~2016", "B": "2017~2026"}

BIGTECH = {"Google", "Meta", "Microsoft", "Amazon"}
CN_STATE = {"China Telecom", "China Mobile", "China Unicom", "China Telecom Global", "China Mobile International",
            "China Unicom Global", "China Telecommunications Corporation"}
SUP_GROUP = {"SubCom": "SubCom(미국)", "TE SubCom": "SubCom(미국)", "Tyco": "SubCom(미국)",
             "ASN": "ASN(프랑스)", "Alcatel-Lucent": "ASN(프랑스)",
             "NEC": "NEC(일본)", "Fujitsu": "NEC·후지쓰 외 일본", "KDD-SCS": "NEC·후지쓰 외 일본",
             "HMN Tech": "HMN(중국)", "Huawei Marine": "HMN(중국)"}
CHOKE_ORDER = ["BAM", "MAL", "LUZ", "HOR"]


def load(path: Path = SEED) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


# ---------------------------------------------------------------- 그래프
def project(cables: list[dict]) -> dict[tuple[str, str], list[str]]:
    """국가쌍 → 공유 케이블 이름 목록. 국내(육양국 1개) 케이블은 쌍을 만들지 않는다."""
    pairs: dict[tuple[str, str], list[str]] = defaultdict(list)
    for c in cables:
        cs = c["countries"]
        for i in range(len(cs)):
            for j in range(i + 1, len(cs)):
                pairs[(cs[i], cs[j])].append(c["name"])
    return pairs


def adjacency(pairs) -> dict[str, dict[str, int]]:
    adj: dict[str, dict[str, int]] = defaultdict(dict)
    for (a, b), names in pairs.items():
        adj[a][b] = len(names)
        adj[b][a] = len(names)
    return adj


def betweenness(adj) -> dict[str, float]:
    """Brandes(2001), 가중치 없는 그래프. 정규화: 2/((n-1)(n-2))."""
    nodes = list(adj)
    bc = dict.fromkeys(nodes, 0.0)
    for s in nodes:
        stack, pred = [], defaultdict(list)
        sigma = dict.fromkeys(nodes, 0.0); sigma[s] = 1.0
        dist = dict.fromkeys(nodes, -1); dist[s] = 0
        q = [s]; qi = 0
        while qi < len(q):
            v = q[qi]; qi += 1
            stack.append(v)
            for w in adj[v]:
                if dist[w] < 0:
                    dist[w] = dist[v] + 1; q.append(w)
                if dist[w] == dist[v] + 1:
                    sigma[w] += sigma[v]; pred[w].append(v)
        delta = dict.fromkeys(nodes, 0.0)
        while stack:
            w = stack.pop()
            for v in pred[w]:
                delta[v] += sigma[v] / sigma[w] * (1 + delta[w])
            if w != s:
                bc[w] += delta[w]
    n = len(nodes)
    scale = 1.0 / ((n - 1) * (n - 2)) if n > 2 else 1.0   # 무방향: 합이 쌍을 두 번 센다 → 2/((n-1)(n-2)) 의 절반
    return {k: v * scale for k, v in bc.items()}


def eigenvector(adj, iters: int = 500) -> dict[str, float]:
    """가중 고유벡터 중심성(거듭제곱법), 최댓값 1 로 맞춘다."""
    x = dict.fromkeys(adj, 1.0)
    for _ in range(iters):
        nx = {v: x[v] + sum(w * x[u] for u, w in adj[v].items()) for v in adj}   # (A+I) — 이분 그래프 진동 방지
        m = max(nx.values()) or 1.0
        nx = {k: v / m for k, v in nx.items()}
        if max(abs(nx[k] - x[k]) for k in x) < 1e-10:
            x = nx; break
        x = nx
    return x


def louvain(adj, seed: int = 7) -> dict[str, int]:
    """Blondel et al.(2008) Louvain, 가중. 결과 재현을 위해 난수 고정."""
    rng = random.Random(seed)
    # 레벨 그래프: 노드 → {이웃: 가중}, 자기고리 포함
    g = {v: dict(nb) for v, nb in adj.items()}
    member = {v: v for v in adj}          # 원 노드 → 현재 레벨 노드
    while True:
        m2 = sum(sum(nb.values()) for nb in g.values())   # 2m
        if m2 == 0:
            break
        k = {v: sum(nb.values()) for v, nb in g.items()}
        com = {v: v for v in g}
        tot = dict(k)
        moved_any = False
        improved = True
        order = list(g); rng.shuffle(order)
        while improved:
            improved = False
            for v in order:
                cv = com[v]
                links = defaultdict(float)
                for u, w in g[v].items():
                    if u != v:
                        links[com[u]] += w
                tot[cv] -= k[v]
                best, gain = cv, links.get(cv, 0.0) - tot[cv] * k[v] / m2
                for c, w in links.items():
                    gn = w - tot[c] * k[v] / m2
                    if gn > gain + 1e-12:
                        best, gain = c, gn
                tot[best] += k[v]
                if best != cv:
                    com[v] = best; improved = True; moved_any = True
        if not moved_any:
            break
        # 집약
        ng: dict = defaultdict(lambda: defaultdict(float))
        for v, nb in g.items():
            for u, w in nb.items():
                ng[com[v]][com[u]] += w
        g = {a: dict(b) for a, b in ng.items()}
        member = {o: com[l] for o, l in member.items()}
    labels = {}
    for o, c in member.items():
        labels.setdefault(c, len(labels))
    return {o: labels[c] for o, c in member.items()}


def modularity(adj, part) -> float:
    m2 = sum(sum(nb.values()) for nb in adj.values())
    k = {v: sum(nb.values()) for v, nb in adj.items()}
    q = 0.0
    tot = defaultdict(float); inside = defaultdict(float)
    for v, nb in adj.items():
        tot[part[v]] += k[v]
        for u, w in nb.items():
            if part[u] == part[v]:
                inside[part[v]] += w
    for c in tot:
        q += inside[c] / m2 - (tot[c] / m2) ** 2
    return q


def rank(values: dict[str, float]) -> dict[str, int]:
    """동점은 같은 순위(1, 2, 2, 4)."""
    ordered = sorted(values.values(), reverse=True)
    first = {}
    for i, v in enumerate(ordered):
        first.setdefault(v, i + 1)
    return {k: first[v] for k, v in values.items()}


# ---------------------------------------------------------------- 그룹(공통 병목)
def owner_group(c: dict) -> str:
    o = set(c["owners"])
    us, cn = bool(o & BIGTECH), bool(o & CN_STATE)
    if us and cn:
        return "미중 공동"
    if us:
        return "미국 빅테크 참여"
    if cn:
        return "중국 국유 3사 참여"
    return "그 외"


def supplier_group(c: dict) -> str:
    if not c["suppliers"]:
        return "미상"
    gs = {SUP_GROUP.get(s, "그 외") for s in c["suppliers"]}
    for g in ("HMN(중국)", "SubCom(미국)", "ASN(프랑스)", "NEC(일본)", "NEC·후지쓰 외 일본"):
        if g in gs:
            return "NEC(일본)" if g.startswith("NEC·") else g
    return "그 외"


# ---------------------------------------------------------------- 전체 계산
def compute(data: dict) -> dict:
    cables = data["cables"]
    out: dict = {"as_of": data["as_of"], "cohorts": COHORTS, "sources": data["sources"],
                 "choke_names": {k: v[0] for k, v in data["choke_boxes"].items()}, "by": {}}
    pair_sets = {}
    for ch in COHORTS:
        cs = [c for c in cables if c["cohort"] == ch]
        intl = [c for c in cs if len(c["countries"]) > 1]
        pairs = project(intl)
        adj = adjacency(pairs)
        n = len(adj)
        strength = {v: sum(nb.values()) for v, nb in adj.items()}
        degree = {v: len(nb) for v, nb in adj.items()}
        ncab = Counter(x for c in intl for x in c["countries"])
        btw = betweenness(adj)
        eig = eigenvector(adj)
        part = louvain(adj)
        q = modularity(adj, part)
        r_s, r_d, r_b, r_e = rank(strength), rank(degree), rank(btw), rank(eig)
        nodes = {v: {"s": strength[v], "d": degree[v], "nd": round(degree[v] / (n - 1), 4), "c": ncab[v],
                     "b": round(btw[v], 5), "e": round(eig[v], 4), "rs": r_s[v], "rd": r_d[v], "rb": r_b[v], "re": r_e[v],
                     "com": part[v]} for v in adj}
        pair_sets[ch] = set(pairs)
        groups = {
            "owner": Counter(owner_group(c) for c in intl),
            "supplier": Counter(supplier_group(c) for c in intl),
        }
        geo = [c for c in intl if c["choke"] is not None]
        choke = {k: sum(1 for c in geo if k in c["choke"]) for k in CHOKE_ORDER}
        choke_any = sum(1 for c in geo if c["choke"])
        out["by"][ch] = {
            "n_cables": len(cs), "n_intl": len(intl), "n_retired_added": sum(1 for c in intl if c["src"] == "arc2016"),
            "n_nodes": n, "n_pairs": len(pairs), "ties": sum(len(v) for v in pairs.values()),
            "nodes": nodes, "modularity": round(q, 3),
            "owner": dict(groups["owner"]), "supplier": dict(groups["supplier"]),
            "choke": choke, "choke_any": choke_any, "choke_base": len(geo),
            "pairs": [[a, b, len(v)] for (a, b), v in sorted(pairs.items(), key=lambda kv: -len(kv[1]))],
        }
    # 상위 5개국 합집합(연결강도 기준)
    top = []
    for ch in COHORTS:
        nd = out["by"][ch]["nodes"]
        for v in sorted(nd, key=lambda k: (-nd[k]["s"], k)):
            if nd[v]["rs"] <= 5 and v not in top:
                top.append(v)
    out["top_union"] = top
    # B 코호트 케이블: 기존 쌍 보강(리던던시형) vs 새 쌍 생성(신규 연결형), 요충 통과 여부, 소유·공급 그룹
    base = pair_sets["A"]
    rows = []
    for c in cables:
        if c["cohort"] != "B" or len(c["countries"]) < 2:
            continue
        cs = c["countries"]
        prs = [(cs[i], cs[j]) for i in range(len(cs)) for j in range(i + 1, len(cs))]
        new = sum(1 for p in prs if p not in base)
        rows.append({"name": c["name"], "rfs": c["rfs"], "countries": cs, "n_pairs": len(prs), "new_pairs": new,
                     "type": "신규 연결형" if new else "기존 쌍 보강형",
                     "choke": c["choke"] or [], "owner": owner_group(c), "supplier": supplier_group(c),
                     "owners": c["owners"], "suppliers": c["suppliers"]})
    out["b_cables"] = sorted(rows, key=lambda r: (r["rfs"], r["name"]))
    # A 코호트 케이블 목록(가볍게)
    out["a_cables"] = sorted(({"name": c["name"], "rfs": c["rfs"], "countries": c["countries"], "src": c["src"],
                               "choke": c["choke"], "owner": owner_group(c), "supplier": supplier_group(c)}
                              for c in cables if c["cohort"] == "A" and len(c["countries"]) > 1), key=lambda r: (r["rfs"], r["name"]))
    return out


if __name__ == "__main__":
    import sys
    res = compute(load())
    json.dump(res, sys.stdout, ensure_ascii=False)
