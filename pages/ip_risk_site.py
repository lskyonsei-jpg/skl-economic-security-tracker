"""패널 1 New Industrial Policy(newindustrialpolicy.html) 한 쪽. 틀은 publish_site.page().

여덟 그림: 동기 → 미국과 중국의 지정학적 목적 비중 → 피영향국 → 피영향국과 지정학적 거리 → 두 거리 지표 → 선진국의 대미, 대중 관계 → 대중 관계와 동기 → 국가 위치.
계산은 ip_geo.py. GTA 를 쓰는 그림(1b, 2, 3, 4, 7)은 매일 새 자료로 다시 계산된다.
화면 글은 번호와 제목, 그림 안의 이름뿐이다(설명 문장을 두지 않는다). 정의와 한계는 코드북.
2026-12-31: 산점도(건수 × ideal point)와 진영 구성 그림을 이 구성으로 바꿨다. 이전 코드는 git 이력(커밋 5794b50)에 있다.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import figure
import ip_geo
from subsea_site import BLUE, HALO, INK, RED, STYLE, esc, legend, text

GREY, LINE, AXIS = "var(--mark)", "var(--line)", "var(--line-strong)"
W, H, L, R, T, B = 690, 470, 70, 670, 46, 400   # 좌우 칸 하나의 크기와 그림 영역
MOTIVE_2023 = [("Competitiveness", 37.0, GREY), ("Climate", 28.1, GREY), ("Geopolitics and security", 19.7, BLUE), ("Supply chain resilience", 15.2, RED)]   # Evenett et al. (2024)
MAIN = ["CHN", "USA", "PHL", "MYS", "IDN", "TWN", "KOR", "SGP", "IND", "JPN", "DEU", "MEX", "CHL", "SAU", "ARG"]
NAME = dict(ip_geo.COUNTRIES.values()) | {"QAT": "Qatar"}
CSS = """<style>
.fig-body .ip-2 svg text { font-size: 21px; }
.ip-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 28px; }
.ip-2 > div { min-width: 0; }
@media (max-width: 760px) { .ip-2 { grid-template-columns: 1fr; } }
</style>"""


def num(v: float, d: int = 1) -> str:
    return f"{v:.{d}f}".replace("-", "−") if abs(v) > 1e-9 else "0"


def scale(lo, hi, a, b):
    return lambda v: a + (v - lo) / (hi - lo) * (b - a)


def panel(title: str, label: str, inner: str, h: int = H, note: str = "") -> str:
    side = f'<span class="sx-r"><b style="font-weight:400;color:var(--muted)">{note}</b></span>' if note else ""
    return f'<div><p class="sx-p">{esc(title)}{side}</p><svg viewBox="0 0 {W} {h}" role="img" aria-label="{esc(label)}">{inner}</svg></div>'


def pair(*panels: str) -> str:
    return f'<div class="ip-2">{"".join(panels)}</div>'


def hgrid(y, ticks, d=0, zero=0) -> str:
    return "".join(f'<line x1="{L}" x2="{R}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="{AXIS if v == zero else LINE}"/>' + text(L - 10, y(v) + 7, num(v, d), "m", "end") for v in ticks)


def dot(x, y, c, tip, r=6) -> str:
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c}" stroke="var(--bg)" stroke-width="1.5"><title>{esc(tip)}</title></circle>'


def poly(pts, c, w=3) -> str:
    return f'<polyline fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}"/>'


def names(pts: list, fs: int = 19, far: bool = False) -> str:
    """점 이름을 다른 점이나 이름과 겹치지 않는 자리에 적는다. far 면 먼 자리까지 찾아 가는 선으로 잇고, 아니면 자리가 없는 이름을 뺀다."""
    put, out = [], ""
    for x, y, t in pts:
        w = len(t) * fs * .56
        for d in (11, 24, 40, 58, 78, 100, 124, 150) if far else (11,):
            for k in range(16):
                ux, uy = math.cos(k * math.pi / 8), math.sin(k * math.pi / 8)
                cx, cy = x + ux * (d + w / 2), y + uy * (d + fs / 2)
                if cx - w / 2 < L + 2 or cx + w / 2 > W - 2 or cy - fs / 2 < T - 10 or cy + fs / 2 > B - 2:
                    continue
                if any(abs(cx - a) < (w + c) / 2 + 3 and abs(cy - b) < fs for a, b, c in put) or any(abs(cx - a) < w / 2 + 7 and abs(cy - b) < fs / 2 + 6 for a, b, _ in pts):
                    continue
                put.append((cx, cy, w))
                if d > 24:
                    ex, ey = max(cx - w / 2, min(x, cx + w / 2)), max(cy - fs / 2, min(y, cy + fs / 2))
                    out += f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{AXIS}"/>'
                out += text(cx, cy + fs * .35, t, "k", "middle", f'{HALO} style="font-size:{fs}px"')
                break
            else:
                continue
            break
    return out


# ---------------- 1, 2 비중 ----------------
def fig_motive(D: dict) -> str:
    x = scale(0, 40, 250, 640)
    a = f'<line x1="250" x2="250" y1="{T}" y2="{B}" stroke="{AXIS}"/>'
    for i, (n, v, c) in enumerate(MOTIVE_2023):
        y = T + 45 + i * 88
        a += text(238, y + 7, n, "k", "end") + f'<rect x="250" y="{y - 24}" width="{x(v) - 250:.1f}" height="48" fill="{c}"/>' + text(x(v) + 10, y + 7, num(v), "k")
    Y, last = D["world"]["years"], max(D["world"]["years"])
    top = 5 * math.ceil(max(max(v[:2]) for v in Y.values()) / 5 + .01)
    x, y = scale(2010, last, L + 12, R - 110), scale(0, top, B, T)
    b = hgrid(y, range(0, top + 1, 5)) + "".join(text(x(v), B + 30, v, "m", "middle") for v in range(2010, last + 1, 4))
    for i, n, c in ((1, "Supply chain", RED), (0, "Security", BLUE)):
        b += poly([(x(k), y(v[i])) for k, v in Y.items()], c) + "".join(dot(x(k), y(v[i]), c, f"{k} {num(v[i])}%", 5) for k, v in Y.items()) + text(x(last) + 12, y(Y[last][i]) + 7, n, "", "start", f' style="fill:{c}"')
    return pair(panel("Stated Motives, 2023 (%)", "Industrial policy by stated motive in 2023", a), panel("Mentions in Descriptions, World (%)", "Share of industrial policy interventions that mention security or supply chains, 2010 to 2026", b))


def fig_share(D: dict) -> str:
    S = D["share"]
    top = 10 * math.ceil(max(k / n * 100 for v in S.values() for _, k, n in v) / 10 + .01)
    y, out = scale(0, top, B, T), []
    for w, n, c in (("US", "United States", BLUE), ("CN", "China", RED)):
        g = hgrid(y, range(0, top + 1, 10))
        for i, (p, k, m) in enumerate(S[w]):
            x, v = L + 52 + i * 99, k / m * 100
            g += f'<rect x="{x - 31}" y="{y(v):.1f}" width="62" height="{B - y(v):.1f}" fill="{c}"/>' + text(x, y(v) - 10, num(v, 0 if v >= 1 else 1), "k", "middle") + text(x, B + 28, p, "m", "middle") + text(x, B + 56, f"{k}/{m}", "m", "middle", ' style="font-size:18px"')
        out.append(panel(f"{n} (%)", f"Share of industrial policy interventions with a geopolitical purpose, {n}", g))
    return pair(*out)


# ---------------- 3 피영향국 ----------------
def fig_affected(D: dict) -> str:
    A, order = D["affected"], sorted((i for i in NAME if i != "QAT"), key=lambda i: -D["affected"]["US"]["rows"][i][0])
    ends = [e for a in A.values() for i, v in a["rows"].items() for e in v[1:]]
    lo, hi = 5 * math.floor(min(ends) / 5), 5 * math.ceil(max(ends) / 5)
    btn = fig = ""
    for j, (key, label, show) in enumerate((("main", "15 Countries", MAIN), ("all", "All Countries", [i for i in order]))):
        btn += f'<button type="button" data-k="{key}" aria-pressed="{"false" if j else "true"}">{label}</button>'
        step, x, out = (28 if j else 32), scale(lo, hi, 180, 670), []
        end = 30 + step * len(show)
        for w, name, own, c in (("US", "United States", "USA", BLUE), ("CN", "China", "CHN", RED)):
            g = "".join(f'<line x1="{x(v):.1f}" x2="{x(v):.1f}" y1="8" y2="{end - 10}" stroke="{AXIS if v == 0 else LINE}"/>' + text(x(v), end + 18, ("+" if v > 0 else "") + num(v, 0), "m", "middle") for v in range(math.ceil(lo / 10) * 10, hi + 1, 10))
            for i, k in enumerate(show):
                y = 26 + i * step
                g += text(168, y + 7, NAME[k], "k", "end", ' style="font-size:19px"')
                if k == own:
                    g += text(x(0) + 10, y + 7, "Implementer", "m", "start", ' style="font-size:19px"')
                    continue
                v, a, b = A[w]["rows"][k]
                col = c if a > 0 else GREY
                g += f'<line x1="{x(a):.1f}" x2="{x(b):.1f}" y1="{y}" y2="{y}" stroke="{col}" stroke-width="2.5"/>' + dot(x(v), y, col, f"{NAME[k]} {num(v)} ({num(a)} to {num(b)})", 7)
            out.append(panel(f"Implemented by {'the ' * (w == 'US')}{name}", f"Difference in the share of interventions that affect each country, implemented by {name}", g, end + 30, "Percentage points"))
        fig += f'<div data-k="{key}"{" hidden" if j else ""}>{pair(*out)}</div>'
    return (f'<div id="affected"><div class="sx-b" role="group" aria-label="Countries">{btn}</div>'
            + '<div class="sx-lg"><span>' + f'<i style="background:{BLUE}"></i><i style="background:{RED};margin-left:-4px"></i>90% interval above zero</span><span><i style="background:{GREY}"></i>Other</span></div>' + fig + '</div>'
            '<script>(function(r){var b=r.querySelectorAll("button[data-k]");b.forEach(function(e){e.addEventListener("click",function(){'
            'b.forEach(function(o){o.setAttribute("aria-pressed",o===e)});r.querySelectorAll("div[data-k]").forEach(function(g){g.hidden=g.dataset.k!==e.dataset.k})})})})(document.getElementById("affected"));</script>')


# ---------------- 4 피영향국과 거리 ----------------
def fig_link(D: dict) -> str:
    out = []
    for w, name, c in (("US", "United States", BLUE), ("CN", "China", RED)):
        rows = D["link"][w]["rows"]
        v = [r[0] for r in rows.values()]
        lo, hi = 5 * math.floor(min(v) / 5), 5 * math.ceil(max(v) / 5)
        y = scale(lo, hi, B, T)
        for i, key, title in ((1, "vote", "UN Voting Distance (BSV)"), (3, "political", "Diplomatic and Security Score")):
            q = [r[i] for r in rows.values()]
            if i == 1:
                a, b, st = .5 * math.ceil(max(q) * 2), 0, .5   # 오른쪽이 가까움
                ticks = [k * st for k in range(int(a / st) + 1)]
            else:
                a, b = .2 * math.floor(min(q) * 5), .2 * math.ceil(max(q) * 5)
                ticks = [round(a + k * .2, 1) for k in range(round((b - a) / .2) + 1)]
            x = scale(a, b, L + 14, R - 14)
            sign = -1 if key == "vote" else 1   # 표결 거리는 부호를 뒤집어 두 지표 모두 양수가 "가까울수록 큼"이 되게 한다
            r, p = D["link"][w][key]
            r *= sign
            g = hgrid(y, range(lo, hi + 1, 5)) + "".join(text(x(t), B + 28, num(t), "m", "middle") for t in ticks) + text((L + R) / 2, B + 58, f"Closer to {'the United States' if w == 'US' else 'China'} →", "m", "middle")
            pts = sorted(((x(r_[i]), y(r_[0]), k) for k, r_ in rows.items()), key=lambda t: -abs(t[1] - y(0)))
            g += "".join(dot(px, py, c, f"{NAME[k]} {num(rows[k][0])}, {num(rows[k][i], 2)}") for px, py, k in pts) + names(pts, 16)
            stat = lambda r, p: f"ρ = {num(r, 2)} ({'p < 0.001' if p < .001 else f'p = {p:.3f}'})"
            g += text(L, T - 16, stat(r, p) + (f", all events {stat(*D['link'][w]['fan'])}" + (", Preliminary" if w == "US" else "") if i == 3 else ""), "k", "start", ' style="font-size:19px"')
            out.append(panel(f"{name}, {title}", f"Difference in the share of interventions of {name} that affect each country, by {title}", g))
    return '<div class="sx-lg"><span>Vertical axis: difference in Figure 3, percentage points</span><span>Diplomatic and Security Score: authors’ calculation based on Fan (2025)</span></div>' + pair(*out)


# ---------------- 5, 6 두 지표의 추이 ----------------
def fig_lines(P: dict, series: list, label: str, vote: tuple, fan: tuple, marks: tuple = ()) -> str:
    out = []
    for key, title, (lo, hi, st), near in (("vote", "UN Voting Distance (BSV)", vote, True), ("fan", "Relationship Score (Fan)", fan, False)):
        x, y = scale(2010, 2024, L + 12, R - 130), scale(*((hi, lo) if near else (lo, hi)), B, T + 14)
        g = "".join(f'<line x1="{x(t):.1f}" x2="{x(t):.1f}" y1="{T + 6}" y2="{B}" stroke="{AXIS}" stroke-dasharray="3 6"/>' + text(x(t), T - 4 - 24 * i, s, "m", "end" if i == 0 else "middle", ' style="font-size:18px"') for i, (t, s) in enumerate(marks))
        ticks = [round(lo + k * st, 2) for k in range(round((hi - lo) / st) + 1)]
        g += hgrid(y, ticks, 1, zero=None if near else 0) + "".join(text(x(v), B + 30, v, "m", "middle") for v in range(2010, 2025, 2))
        for k, n, c in series:
            s = P[key][k]
            g += poly([(x(a), y(b)) for a, b in s.items()], c) + "".join(dot(x(a), y(b), c, f"{n} {a}: {num(b, 2)}", 5) for a, b in s.items())
            for i, part in enumerate(n.split("\n")):
                g += text(x(2024) + 12, y(s[2024]) + 7 + 22 * (i - n.count("\n") / 2), part, "", "start", f' style="fill:{c}"')
        out.append(panel(title, f"{label}, {title}", g, note="Up = closer"))
    return pair(*out)


# ---------------- 7 선진국의 대중 관계와 동기 ----------------
def fig_path(D: dict) -> str:
    M, out = D["advanced_motive"], []
    top = 5 * math.ceil(max(M.values()) / 5 + .01)
    y = scale(0, top, B, T)
    for key, title, a, b, ticks in (("vote", "UN Voting Distance (BSV)", 1.1, 2.3, (1.2, 1.4, 1.6, 1.8, 2.0, 2.2)), ("fan", "Relationship Score (Fan)", .42, -.12, (.4, .3, .2, .1, 0, -.1))):
        x, s = scale(a, b, L + 10, R - 10), D["advanced"][key]["CHN"]
        pts = [(x(s[t]), y(v), str(t)) for t, v in M.items()]
        g = hgrid(y, range(0, top + 1, 5)) + "".join(text(x(t), B + 28, num(t), "m", "middle") for t in ticks) + text((L + R) / 2, B + 58, "Farther from China →", "m", "middle")
        g += poly([p[:2] for p in pts], GREY, 2) + "".join(dot(px, py, RED if int(t) >= 2019 else BLUE, f"{t}: {num(M[int(t)])}%, {num(s[int(t)], 2)}", 7) for px, py, t in pts)
        out.append(panel(title, f"Relations of advanced economies with China and share of industrial policy that mentions security or supply chains, {title}", g + names(pts[::-1], 19), note="% of interventions"))
    return pair(*out)


# ---------------- 8 국가 위치 ----------------
def fig_position(D: dict) -> str:
    P, out = D["position"], []
    both = {c for c, v in P.items() if v[2] > 0 and v[3] > 0}
    for i, title, a, b, ticks in ((0, "UN Voting Distance (BSV)", 3.1, 0, (3, 2, 1, 0)), (2, "Relationship Score (Fan)", -.6, .8, (-.4, 0, .4, .8))):
        x, y = scale(a, b, L + 10, R - 10), scale(a, b, B, T)
        g = "".join(f'<line x1="{x(t):.1f}" x2="{x(t):.1f}" y1="{T}" y2="{B}" stroke="{AXIS if i and t == 0 else LINE}"/>' + text(x(t), B + 28, num(t, 1 if i else 0), "m", "middle") for t in ticks) + hgrid(y, ticks, 1 if i else 0, zero=0 if i else None)
        g += text((L + R) / 2, B + 58, "Closer to the United States →", "m", "middle") + text(L, T - 18, "↑ Closer to China", "m")
        pts = sorted((x(v[i]), y(v[i + 1]), NAME[c]) for c, v in P.items())
        g += "".join(dot(x(v[i]), y(v[i + 1]), RED if c in both else BLUE, f"{NAME[c]} {num(v[i], 2)}, {num(v[i + 1], 2)}", 7) for c, v in P.items())
        out.append(panel(title, f"Position of countries between the United States and China, {title}", g + names(pts, 18, far=True)))
    return pair(*out)


def write_csvs(out: Path, D: dict) -> dict:
    put, A, K = figure.write_csv, D["affected"], D["link"]
    lines = lambda P: [[s, y, P["vote"][s][y], P["fan"][s][y]] for s in P["vote"] for y in P["vote"][s]]
    return {"motive": put(out, "newindustrialpolicy_1_motives", ["series", "year", "security_pct", "supply_chain_pct", "interventions"], [["world_mentions", y, *v] for y, v in D["world"]["years"].items()] + [[f"stated_motive: {n}", 2023, v, "", ""] for n, v, _ in MOTIVE_2023]),
            "share": put(out, "newindustrialpolicy_2_share", ["implementer", "period", "geopolitical_purpose", "industrial_policy", "share_pct"], [[w, p, k, n, round(k / n * 100, 2)] for w, v in D["share"].items() for p, k, n in v]),
            "affected": put(out, "newindustrialpolicy_3_affected", ["implementer", "iso3", "country", "difference_pp", "ci90_low", "ci90_high"], [[w, i, NAME[i], *v] for w in A for i, v in A[w]["rows"].items() if i != {"US": "USA", "CN": "CHN"}[w]]),
            "link": put(out, "newindustrialpolicy_4_distance", ["implementer", "iso3", "country", "difference_pp", "voting_distance", "relationship_score_all", "diplomatic_security_score"], [[w, i, NAME[i], *v] for w in K for i, v in K[w]["rows"].items()]),
            "pairs": put(out, "newindustrialpolicy_5_measures", ["pair", "year", "voting_distance", "relationship_score"], lines(D["pairs"])),
            "advanced": put(out, "newindustrialpolicy_6_advanced", ["partner", "year", "voting_distance", "relationship_score"], lines(D["advanced"])),
            "path": put(out, "newindustrialpolicy_7_china_motive", ["year", "voting_distance_china", "relationship_score_china", "security_or_supply_chain_pct"], [[y, D["advanced"]["vote"]["CHN"][y], D["advanced"]["fan"]["CHN"][y], v] for y, v in D["advanced_motive"].items()]),
            "position": put(out, "newindustrialpolicy_8_position", ["iso3", "country", "voting_distance_us", "voting_distance_china", "relationship_score_us", "relationship_score_china"], [[c, NAME[c], *v] for c, v in D["position"].items()])}


def build(out: Path, asof: str) -> list[dict]:
    """newindustrialpolicy.json, CSV 를 쓰고 페이지 사양을 돌려준다. 입력이 없으면 []. asof = GTA 자료 기준일."""
    if not all(p.is_file() for p in (ip_geo.MASTER, ip_geo.BSV, ip_geo.FAN)):
        return []
    D = ip_geo.compute()
    (out / "newindustrialpolicy.json").write_text(json.dumps({"gta_asof": asof} | D, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    c = write_csvs(out, D)
    manifest = ip_geo.BSV.with_name("reference_manifest.json")
    ref = json.loads(manifest.read_text(encoding="utf-8"))["run_at_utc"][:10] if manifest.is_file() else asof
    gta, dist = "Global Trade Alert", "Bailey, Strezhnev and Voeten (2017), Fan (2025)"
    fig = lambda no, title, inner, src, key, code, day=asof: figure.figure(f"figure{no}", f"Figure {no}", title, inner, source=src, asof=day, code=code, csv=c[key], paper=True)
    body = '<div class="wrap figures">' + (
        fig(1, "Motives of Industrial Policy", fig_motive(D), f"Evenett et al. (2024), {gta}", "motive", "purpose")
        + fig(2, "Industrial Policy with Geopolitical Purposes", fig_share(D), gta, "share", "purpose")
        + fig(3, "Countries Affected by Interventions with Geopolitical Purposes, 2021–2026", fig_affected(D), gta, "affected", "affected")
        + fig(4, "Affected Countries and Geopolitical Distance", fig_link(D), f"{gta}, {dist}", "link", "distance")
        + fig(5, "Two Measures of Geopolitical Distance", fig_lines(D["pairs"], [("US–China", "U.S.–China", BLUE), ("China–Australia", "China–\nAustralia", RED)], "U.S.–China and China–Australia", (1, 3.5, .5), (-.6, .6, .2), ((2018, "U.S.–China tariffs"), (2020, "Tariffs on Australian barley"))), dist, "pairs", "distance", ref)
        + fig(6, "Relations of Advanced Economies with the United States and China", fig_lines(D["advanced"], [("USA", "With U.S.", BLUE), ("CHN", "With China", RED)], "Mean of 20 advanced economies", (1, 2.2, .2), (-.2, .6, .2)), dist, "advanced", "distance", ref)
        + fig(7, "Relations with China and Security or Supply Chain Motives, Advanced Economies", legend((BLUE, "2012–2018"), (RED, "2019–2024")) + fig_path(D), f"{gta}, {dist}", "path", "distance")
        + fig(8, "Position of Countries between the United States and China, 2022–2024", legend((RED, "Positive relationship score with both"), (BLUE, "Other")) + fig_position(D), dist, "position", "distance", ref)) + "</div>"
    print(f"[ip_risk_site] 산업정책 {D['world']['n']:,}건, 지정학적 목적 발표 미국 {D['affected']['US']['acts'][0]}건, 중국 {D['affected']['CN']['acts'][0]}건")
    return [{"file": "newindustrialpolicy.html", "title": "New Industrial Policy · SKL", "hero": "<h1>New Industrial Policy</h1>",
             "head": "\n" + STYLE + CSS, "body": body, "current": "newindustrialpolicy.html", "asof": asof}]
