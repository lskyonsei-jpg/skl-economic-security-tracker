"""해저케이블 패널 계산 보조: 가중 Louvain 군집(Blondel et al. 2008)과 모듈성. 표준 라이브러리만 쓴다."""
from __future__ import annotations
import json
import math
import random
from collections import Counter, defaultdict
from pathlib import Path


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
