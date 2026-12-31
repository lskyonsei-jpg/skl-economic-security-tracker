"""해저케이블 패널(subseacables.html) 그림 1~5의 계산. 표준 라이브러리만 쓴다. `python collect/subsea_network_prep.py` 로 다시 만든다.

입력: data/seed/subsea/subsea_pairs_20261231.json (국가쌍별 케이블 수. 해저 map.kmcd.dev, 육상 ITU BBMaps, 중국 육상의 연도는 개별 출처. 폐지된 케이블은 폐지 전 해까지 넣는다)
출력: data/seed/subsea/subsea_network_20261231.json. 화면(subsea_site.py)은 이 JSON 만 그린다. 정의와 한계는 코드북 {#subseacables}.
접근 = 해저케이블로 이어진 상대국 연결의 합(같은 상대국도 케이블마다 센다). 중개 = 매개 중심성(가중치 없음, 0~1로 표준화).
"""
from __future__ import annotations

import json
from collections import Counter, deque
from pathlib import Path

SEED = Path(__file__).resolve().parents[1] / "data" / "seed" / "subsea"
YEARS = ("2001", "2012", "2019", "2026")


def graph(*pairs: list) -> dict[str, set]:
    g: dict[str, set] = {}
    for ps in pairs:
        for a, b, _ in ps:
            g.setdefault(a, set()).add(b)
            g.setdefault(b, set()).add(a)
    return g


def access(pairs: list) -> dict[str, int]:
    c: Counter = Counter()
    for a, b, k in pairs:
        c[a] += k
        c[b] += k
    return dict(c)


def brokerage(g: dict[str, set]) -> dict[str, float]:
    """매개 중심성(Brandes 2001)."""
    out = dict.fromkeys(g, 0.0)
    for s in g:
        order, prev, paths, dist, q = [], {n: [] for n in g}, Counter({s: 1}), {s: 0}, deque([s])
        while q:
            v = q.popleft()
            order.append(v)
            for w in g[v]:
                if w not in dist:
                    dist[w] = dist[v] + 1
                    q.append(w)
                if dist[w] == dist[v] + 1:
                    paths[w] += paths[v]
                    prev[w].append(v)
        dep = dict.fromkeys(g, 0.0)
        for w in reversed(order):
            for v in prev[w]:
                dep[v] += paths[v] / paths[w] * (1 + dep[w])
            if w != s:
                out[w] += dep[w]
    n = len(g)
    return {k: v / ((n - 1) * (n - 2)) for k, v in out.items()}


def rank(d: dict, n: str) -> int:
    return 1 + sum(v > d[n] + 1e-12 for v in d.values())


def main() -> None:
    P = json.loads((SEED / "subsea_pairs_20261231.json").read_text(encoding="utf-8"))
    res = {"as_of": P["as_of"], "counts": P["counts"], "names": P["names"], "layout": P["layout"], "border": P["border"], "years": {}}
    r6 = lambda d: {k: round(v, 6) for k, v in sorted(d.items())}
    for y in YEARS:
        sub, land = P["subsea"][y], P["terrestrial"][y]
        a, b, c = access(sub), brokerage(graph(sub)), brokerage(graph(sub, land))
        res["years"][y] = {"subsea": sub, "terrestrial": [p[:2] for p in land], "access": dict(sorted(a.items())), "brokerage_subsea": r6(b), "brokerage": r6(c),
                           "rank": {n: [rank(a, n), rank(b, n), rank(c, n)] for n in ("US", "CN")}}
        print(y, res["years"][y]["rank"])
    y = YEARS[-1]   # 중국의 육상 연결만 지운 경우(다른 나라의 육상은 그대로 둔다)
    res["without_cn_land"] = rank(brokerage(graph(P["subsea"][y], [p for p in P["terrestrial"][y] if "CN" not in p])), "CN")
    print("중국 육상 제외", res["without_cn_land"])
    (SEED / "subsea_network_20261231.json").write_text(json.dumps(res, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()
