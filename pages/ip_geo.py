"""패널 1 계산: 산업정책의 지정학적 목적, 피영향국, 지정학적 거리 (2026-12-31).

cache/master.parquet(GTA, 매일 갱신)와 BSV ideal point, Fan 관계 점수(data/seed/industrial_policy)를 읽어 그림에 쓸 값을 돌려준다.
그리기는 ip_risk_site.py. 정의와 한계는 코드북 {#purpose}, {#affected}, {#distance}.
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parents[1]
MASTER = HERE / "cache" / "master.parquet"
BSV = HERE / "data" / "reference" / "bsv_ideal_points.tab"
FAN = HERE / "data" / "seed" / "industrial_policy" / "fan_us_cn_2010_2024.json"

# 전 세계 추이(그림 1b, 7)의 핵심어. 표제와 설명문을 소문자로 바꿔 찾는다.
WORLD = {
    "security": r"national security|geopoliti|economic security|dual[- ]use|foreign polic|strategic autonomy|technological sovereignty|military|defen[cs]e (?:industr|sector|capabilit|product|equipment)|russia'?s? (?:war|invasion|aggression)|war (?:in|against) ukraine|foreign adversar|(?:country|countries|entit\w+|nations?) of concern|forced labou?r|hostile",
    "supply": r"supply chain|security of supply|supply security|resilien|energy security|critical (?:mineral|raw material)|(?:reduc\w+|less\w*|decreas\w+) (?:the |its |their |our )?(?:\w+ ){0,3}(?:dependen|relian)|self-(?:sufficien|relian)",
}
# 미국과 중국(그림 2~4)의 핵심어. 두 나라의 제도 이름과 자립 표현을 더했다.
SEC = r"national security|economic security|geopoliti|strategic autonomy|foreign adversar|(?:country|countries|entit\w+|nations?) of concern|chips and science|unreliable entit|dual[- ]use|entity list|military end|military[- ]civil|foreign interference"
RES = r"supply chain|security of supply|supply security|critical (?:mineral|raw material)|rare earth|(?:reduc\w+|less\w*|decreas\w+) (?:the |its |their |our |u\.s\. )?(?:\w+ ){0,3}(?:dependen|relian)|self-(?:sufficien|relian)|import substitution|domestic substitution|chokepoint|bottleneck|key core technolog|core technolog|autonomous and controllable|independent and controllable"
CONTROL = r"Export licens|Export ban|Export quota|Controls on commercial|FDI: Entry|FDI: Treat"   # 수출통제와 외국인투자 제한
SANCTION = r"russia|belarus|iran|venezuel|north korea|dprk|syria|cuba|myanmar|sanction"
SANCTION_TYPE = r"Controls on|Import ban|Export ban|Export licens"

PERIODS = [("2010–14", 2010, 2014), ("2015–17", 2015, 2017), ("2018–20", 2018, 2020), ("2021–22", 2021, 2022), ("2023–24", 2023, 2024), ("2025–26", 2025, 2026)]
WHO = {"United States of America": "US", "China": "CN"}
# 비교하는 40개 경제(미국과 중국 포함). GTA 이름: (ISO3, 화면 이름). 대만과 홍콩은 BSV 와 Fan 자료가 없어 그림 4에서 빠진다.
COUNTRIES = {
    "Republic of Korea": ("KOR", "South Korea"), "Japan": ("JPN", "Japan"), "Chinese Taipei": ("TWN", "Taiwan"), "Germany": ("DEU", "Germany"), "France": ("FRA", "France"),
    "Italy": ("ITA", "Italy"), "Netherlands": ("NLD", "Netherlands"), "United Kingdom": ("GBR", "United Kingdom"), "Canada": ("CAN", "Canada"), "Australia": ("AUS", "Australia"),
    "Mexico": ("MEX", "Mexico"), "India": ("IND", "India"), "Vietnam": ("VNM", "Vietnam"), "Malaysia": ("MYS", "Malaysia"), "Singapore": ("SGP", "Singapore"),
    "Thailand": ("THA", "Thailand"), "Indonesia": ("IDN", "Indonesia"), "Philippines": ("PHL", "Philippines"), "Brazil": ("BRA", "Brazil"), "South Africa": ("ZAF", "South Africa"),
    "Turkiye": ("TUR", "Türkiye"), "Saudi Arabia": ("SAU", "Saudi Arabia"), "United Arab Emirates": ("ARE", "UAE"), "Israel": ("ISR", "Israel"), "Switzerland": ("CHE", "Switzerland"),
    "Russia": ("RUS", "Russia"), "China": ("CHN", "China"), "United States of America": ("USA", "United States"), "Spain": ("ESP", "Spain"), "Poland": ("POL", "Poland"),
    "Sweden": ("SWE", "Sweden"), "Belgium": ("BEL", "Belgium"), "Austria": ("AUT", "Austria"), "Argentina": ("ARG", "Argentina"), "Chile": ("CHL", "Chile"),
    "Kazakhstan": ("KAZ", "Kazakhstan"), "Norway": ("NOR", "Norway"), "New Zealand": ("NZL", "New Zealand"), "Egypt": ("EGY", "Egypt"), "Hong Kong": ("HKG", "Hong Kong"),
}
# 선진 20개국(미국 제외). GTA 이름은 산업정책 시행국을 고를 때 쓴다.
ADVANCED = {"Canada": "CAN", "United Kingdom": "GBR", "Germany": "DEU", "France": "FRA", "Italy": "ITA", "Japan": "JPN", "Australia": "AUS", "Netherlands": "NLD", "Spain": "ESP",
            "Republic of Korea": "KOR", "Sweden": "SWE", "Norway": "NOR", "Denmark": "DNK", "Finland": "FIN", "Belgium": "BEL", "Austria": "AUT", "New Zealand": "NZL",
            "Switzerland": "CHE", "Ireland": "IRL", "Portugal": "PRT"}
SIZE_BINS = [0, 5, 15, 25, 35, 45, 60, 200]   # 피영향국 수 구간


def _measures() -> pd.DataFrame:
    cols = ["intervention_id", "state_act_id", "state_act_title", "intervention_description", "implementing_jurisdictions", "affected_jurisdictions",
            "intervention_type", "gta_evaluation", "date_announced", "D_IP_bert_3"]
    d = pd.read_parquet(MASTER, columns=cols)
    d["year"] = pd.to_datetime(d["date_announced"], errors="coerce").dt.year
    d = d[d["gta_evaluation"].isin(["Red", "Amber"]) & d["year"].between(2010, 2026)].copy()
    d["ip"] = pd.to_numeric(d["D_IP_bert_3"], errors="coerce").eq(1)
    d["text"] = (d["state_act_title"].fillna("") + " " + d["intervention_description"].fillna("")).str.lower()
    d["imp"] = d["implementing_jurisdictions"].fillna("")
    return d.drop(columns=["state_act_title", "intervention_description", "implementing_jurisdictions", "gta_evaluation", "date_announced", "D_IP_bert_3"])


def _us_cn(d: pd.DataFrame) -> pd.DataFrame:
    """미국 또는 중국이 단독으로 시행한 조치. geo = 지정학적 목적 조치."""
    d = d[d["imp"].isin(WHO)].copy()
    d["who"], kind = d["imp"].map(WHO), d["intervention_type"].fillna("")
    sec = d["text"].str.contains(SEC)
    d["purpose"] = sec | d["text"].str.contains(RES)
    control = kind.str.contains(CONTROL)
    sanction = d["text"].str.contains(SANCTION) & kind.str.contains(SANCTION_TYPE)
    d["geo"] = (d["ip"] & d["purpose"]) | ((control | (kind.str.contains("Import tariff|Import ban") & sec)) & ~sanction)
    d["aj"] = d["affected_jurisdictions"].fillna("").str.split("; ")
    return d


def _acts(d: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """발표(state act)마다 40개 경제의 등재 여부와 피영향국 수 구간."""
    sets = d.explode("aj").groupby("state_act_id")["aj"].apply(set)
    m = np.array([[c in s for c in COUNTRIES] for s in sets], dtype=float)
    return m, np.searchsorted(SIZE_BINS, sets.apply(len).to_numpy(), side="left") - 1


def _gap(g, gb, o, ob) -> np.ndarray:
    """지정학적 목적 조치와 일반 산업정책의 등재 비율 차이(%p). 피영향국 수 구간을 지정학적 목적 조치의 구성에 맞춘다."""
    total, share = 0, 0
    for b in np.unique(gb):
        if (ob == b).sum() >= 5:
            w = (gb == b).mean()
            total, share = total + w * (g[gb == b].mean(0) - o[ob == b].mean(0)), share + w
    return total / share * 100


def affected(d: pd.DataFrame, draws: int = 200) -> dict:
    rng, out = np.random.default_rng(0), {}
    for who in ("US", "CN"):
        p = d[(d["who"] == who) & (d["year"] >= 2021)]
        (g, gb), (o, ob) = _acts(p[p["geo"]]), _acts(p[p["ip"] & ~p["geo"]])
        boot = []
        for _ in range(draws):
            i, j = rng.integers(0, len(g), len(g)), rng.integers(0, len(o), len(o))
            boot.append(_gap(g[i], gb[i], o[j], ob[j]))
        lo, hi = np.quantile(boot, [.05, .95], axis=0)
        out[who] = {"acts": [len(g), len(o)], "rows": {iso: [round(float(v), 2) for v in t] for (iso, _), t in zip(COUNTRIES.values(), zip(_gap(g, gb, o, ob), lo, hi))}}
    return out


# ---------------- 거리 ----------------
def _p_value(r: float, n: int) -> float:
    """상관계수의 양측 t검정. t분포 꼬리를 수치 적분으로 구한다(scipy 를 쓰지 않는다)."""
    k = n - 2
    t = abs(r) * math.sqrt(k / (1 - r * r))
    a = np.linspace(0, math.atan(t / math.sqrt(k)), 20001)
    f = np.cos(a) ** (k - 1)
    area = float(((f[1:] + f[:-1]) / 2 * np.diff(a)).sum()) * math.exp(math.lgamma((k + 1) / 2) - math.lgamma(k / 2)) / math.sqrt(math.pi)
    return max(0.0, 1 - 2 * area)


def spearman(x, y) -> tuple[float, float]:
    r = float(np.corrcoef(pd.Series(x).rank(), pd.Series(y).rank())[0, 1])
    return r, _p_value(r, len(x))


def distances() -> tuple[dict, dict, dict]:
    """(표결 거리, 관계 점수, 외교 및 정치, 안보 및 영토 유형만 쓴 관계 점수의 2022~2024년 평균). [상대 극][나라][연도]. 표결 거리는 두 나라 ideal point 차이의 절댓값."""
    ideal: dict = {}
    with BSV.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if 2010 <= int(r["year"]) <= 2024:
                ideal.setdefault({"YUG": "SRB"}.get(r["iso3c"], r["iso3c"]), {})[int(r["year"])] = float(r["IdealPointFP"])
    vote = {p: {c: {y: abs(v - ideal[p][y]) for y, v in s.items()} for c, s in ideal.items() if c != p} for p in ("USA", "CHN")}
    seed = json.loads(FAN.read_text(encoding="utf-8"))
    fan = {p: {c: dict(zip(range(2010, 2025), v)) for c, v in s.items()} for p, s in seed["scores"].items()}
    return vote, fan, seed["non_economic_2022_2024"]


def _mean(s: dict, years) -> float:
    return sum(s[y] for y in years) / len(years)


def compute() -> dict:
    d = _measures()
    ip = d[d["ip"]].copy()
    for k, p in WORLD.items():
        ip[k] = ip["text"].str.contains(p)
    g = ip.groupby("year")
    world = {"n": len(ip), "years": {int(y): [round(float(a) * 100, 2), round(float(b) * 100, 2), int(n)] for y, a, b, n in zip(g.size().index, g["security"].mean(), g["supply"].mean(), g.size())}}
    u = _us_cn(d)
    own = u[u["ip"]]
    share = {w: [[name, int(z["purpose"].sum()), len(z)] for name, a, b in PERIODS for z in [own[(own["who"] == w) & own["year"].between(a, b)]]] for w in ("US", "CN")}
    aff = affected(u)

    vote, fan, political = distances()
    recent = range(2022, 2025)
    link = {}
    for w, pole in (("US", "USA"), ("CN", "CHN")):
        iso = [i for i, _ in COUNTRIES.values() if i not in ("USA", "CHN", "TWN", "HKG")]
        rows = {i: [aff[w]["rows"][i][0], round(_mean(vote[pole][i], recent), 4), round(_mean(fan[pole][i], recent), 4), political[pole][i]] for i in iso}
        v = list(rows.values())
        link[w] = {"rows": rows, "vote": spearman([r[1] for r in v], [r[0] for r in v]), "fan": spearman([r[2] for r in v], [r[0] for r in v]), "political": spearman([r[3] for r in v], [r[0] for r in v])}

    years = range(2010, 2025)
    adv = list(ADVANCED.values())
    group = {k: {p: {y: round(sum(src[p][c][y] for c in adv) / len(adv), 4) for y in years} for p in ("USA", "CHN")} for k, src in (("vote", vote), ("fan", fan))}
    pairs = {k: {"US–China": {y: round(src["USA"]["CHN"][y], 4) for y in years}, "China–Australia": {y: round(src["CHN"]["AUS"][y], 4) for y in years}} for k, src in (("vote", vote), ("fan", fan))}
    a = ip[ip["imp"].str.split("; ").map(lambda s: not ADVANCED.keys().isdisjoint(s)) & ip["year"].between(2012, 2024)]   # 공동 시행도 한 건으로 센다
    motive = {int(y): round(float(v) * 100, 2) for y, v in (a["security"] | a["supply"]).groupby(a["year"]).mean().items()}
    position = {c: [round(_mean(src[p][c], recent), 4) for src in (vote, fan) for p in ("USA", "CHN")] for c in
                ("KOR", "JPN", "DEU", "GBR", "AUS", "CAN", "FRA", "SGP", "VNM", "IDN", "IND", "QAT", "BRA", "MEX", "RUS", "TUR")}
    return {"world": world, "share": share, "affected": aff, "link": link, "pairs": pairs, "advanced": group, "advanced_motive": motive, "position": position}


if __name__ == "__main__":
    print(json.dumps(compute(), ensure_ascii=False, indent=None))
