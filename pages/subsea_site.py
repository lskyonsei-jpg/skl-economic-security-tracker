"""해저케이블 패널(subseacables.html) 한 쪽. 틀은 publish_site.page().

여섯 그림: 접근 → 중개 → 연도별 중개 → 중국의 순위 → 중국의 육상 연결 → 주요 시점. 계산은 subsea_network_prep.py(1~5)와 subsea_panel_prep.py(6)가 만든 JSON 이고 여기서는 그리기만 한다.
화면 글은 번호와 제목, 그림 안의 이름뿐이다(부제목과 설명을 두지 않는다). 산식과 한계는 코드북 {#subsea}.
2026-12-31: 연구자의 새 노트에 맞춰 접근과 중개(Pike 2022) 기준으로 다시 짰다. 퇴역 케이블이 빠진 이전 그림 1-1~3 은 git 이력(커밋 59d03d0)에 있다.
"""
from __future__ import annotations

import html
import json
import math
from datetime import date
from pathlib import Path

import figure

HERE = Path(__file__).resolve().parents[1]   # 저장소 루트
SEED = HERE / "data" / "seed" / "subsea" / "subsea_panel_20261223.json"
NET = HERE / "data" / "seed" / "subsea" / "subsea_network_20261231.json"
EVENTS = HERE / "data" / "seed" / "subsea" / "subsea_figs_20261221.json"

TITLE = "Subsea Cables"
BLUE, RED, BOTH = "var(--fig-us)", "var(--fig-cn)", "var(--ink)"   # 미국, 중국, 직접 연결(무채색)
INK, DIM = "var(--ink)", "var(--line-strong)"   # 값은 site.css 의 .paper
HALO = ' stroke="var(--bg)" stroke-width="5" paint-order="stroke" stroke-linejoin="round"'

STYLE = """<style>
.fig-body svg { display: block; width: 100%; height: auto; }
.fig-body svg text { font-family: var(--font); font-size: 24px; fill: var(--ink-2); }
.fig-body svg text.k { fill: var(--ink); }
.fig-body svg text.m { fill: var(--muted); }
.fig-body svg text.y { font-size: 28px; fill: var(--ink); font-weight: 500; }
.fig-body svg a:hover text { fill: var(--ink); text-decoration: underline; }
.sx-lg { display: flex; flex-wrap: wrap; gap: 4px 24px; margin: 0 0 10px; color: var(--ink-2); }
.sx-lg i { display: inline-block; width: 11px; height: 11px; border-radius: 50%; margin-right: 8px; }
.sx-lg i.o { background: none !important; border: 1.5px dashed var(--ink-2); }
body:not(.ln) .sx-lg, body:not(.ln) .sx-lg * { font-size: 13pt !important; }
.sx-b { display: inline-flex; gap: 24px; margin: 6px 0 22px; }
.sx-b button { padding: 2px 0 4px; border: 0; border-bottom: 2px solid transparent; background: none; color: var(--muted); font: inherit; cursor: pointer; }
.sx-b button[aria-pressed="true"] { color: var(--title); border-color: var(--title); }
body:not(.ln) .sx-b button { font-size: 15pt !important; }
.sx-lg i.l { width: 30px; height: 0; border-radius: 0; border-top: 3px dotted var(--fig-cn); vertical-align: middle; }
.sx-lg i.x { width: auto; height: auto; color: var(--fig-cn); font-style: normal; font-weight: 700; }
.sx-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 28px; }
.sx-r { display: inline-flex; gap: 20px; margin-left: 14px; }
.sx-r b { font-weight: 600; }
.sx-p { margin: 0 0 14px; color: var(--ink); }
body:not(.ln) .sx-p { font-size: 15pt !important; }
@media (max-width: 760px) { .sx-f { overflow-x: auto; } .sx-f svg { width: 900px; } .sx-f.t svg { width: 760px; } .sx-2 { grid-template-columns: 1fr; } }
</style>"""


def esc(s) -> str:
    return html.escape(str(s))


def text(x, y, s, cls="", anchor="start", extra="") -> str:
    return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}"{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}{extra}>{esc(s)}</text>'


def svg(w: int, h: int, label: str, inner: str) -> str:
    return f'<div class="sx-f"><svg viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">{inner}</svg></div>'


def legend(*items) -> str:
    mark = lambda c: '<i class="o"></i>' if c is None else '<i class="l"></i>' if c == "l" else '<i class="x">×</i>' if c == "x" else f'<i style="background:{c}"></i>'
    return '<div class="sx-lg">' + "".join(f"<span>{mark(c)}{esc(t)}</span>" for c, t in items) + "</div>"


SRC = {"map": "TeleGeography (CC BY-NC-SA 3.0)", "kmcd": "map.kmcd.dev", "itu": "ITU BBMaps", "cn": "operator and government announcements, press and research reports"}


def write_csvs(out: Path, R: dict, N: dict) -> dict:
    """그림마다 내려받을 CSV. 화면에 그린 값만 담는다."""
    put, nm, Y, last = figure.write_csv, N["names"], N["years"], N["years"]["2026"]
    by = lambda d: sorted(d, key=lambda n: (-d[n], nm[n]))
    timing = [["cable", y, name, {"us": "United States", "cn": "China", "both": "Direct U.S.–China link"}[k], "planned" if plan else ""] for name, y, k, plan in R["timing"] if y >= 2017]
    timing += [["cancelled", d, name, "Direct U.S.–China link", ""] for name, d in CANCELLED] + [["policy", d, lab, {"us": "United States", "cn": "China"}[lane], url] for lane, d, lab, url in events()]
    return {"access": put(out, "subseacables_1_access", ["iso2", "country", "subsea_connections"], [[n, nm[n], last["access"][n]] for n in by(last["access"])]),
            "brokerage": put(out, "subseacables_2_brokerage", ["iso2", "country", "betweenness_subsea_and_terrestrial", "betweenness_subsea"], [[n, nm[n], last["brokerage"][n], last["brokerage_subsea"].get(n, "")] for n in by(last["brokerage"])]),
            "years": put(out, "subseacables_3_brokerage_by_year", ["iso2", "country", *Y], [[n, nm[n], *[y["brokerage"].get(n, "") for y in Y.values()]] for n in by(last["brokerage"])]),
            "rank": put(out, "subseacables_4_rank", ["year", "country", "access_subsea", "brokerage_subsea", "brokerage_subsea_and_terrestrial"], [[y, nm[n], *v["rank"][n]] for y, v in Y.items() for n in ("CN", "US")] + [["2026", "China without its terrestrial connections", "", "", N["without_cn_land"]]]),
            "land": put(out, "subseacables_5_terrestrial", ["country", "opened", "cable", "source"], [[nm[n], f"by {y}" if late else y, name, url] for n, y, late, name, url in N["border"]]),
            "timing": put(out, "subseacables_6_timing", ["type", "date", "name", "side", "note"], timing)}


# ---------------- 1~3 국가망 ----------------
def network(N: dict, year: str, val: dict, vmax: float, *, land: bool, w: int, h: int, rmax: float, labels: int, fs: int, always: tuple = (), unit=str, codes: bool = False) -> str:
    """국가망 하나. 나라 자리는 모든 그림에서 같다. 원의 넓이 = val / vmax. land 면 육상 연결을 더하고 중국의 육상 연결을 점선으로 둔다."""
    Y, nm = N["years"][year], N["names"]
    sub, ter = {(a, b) for a, b, _ in Y["subsea"]}, {tuple(p) for p in Y["terrestrial"]} if land else set()
    P = {n: (24 + x * (w - 48), 20 + y * (h - 40)) for n, (x, y) in N["layout"].items() if n in val}
    r = {n: max(1.8, rmax * math.sqrt(val[n] / vmax)) for n in P}
    colour = {"US": BLUE, "CN": RED}
    line = {"": [], "own": [], "land": []}
    for a, b in sorted(sub | ter):
        if a not in P or b not in P:
            continue
        d = "M{:.1f} {:.1f}L{:.1f} {:.1f}".format(*P[a], *P[b])
        c = BLUE if "US" in (a, b) else RED if "CN" in (a, b) else ""
        if "CN" in (a, b) and (a, b) not in sub:
            line["land"].append(f'<path d="{d}" stroke="{RED}" stroke-width="3.4" stroke-dasharray="1 6.5" stroke-linecap="round"/>')
        elif c:
            line["own"].append(f'<path d="{d}" stroke="{c}" stroke-width="1.1" opacity=".4"/>')
        else:
            line[""].append(d)
    dots = "".join(f'<circle cx="{P[n][0]:.1f}" cy="{P[n][1]:.1f}" r="{r[n]:.1f}" fill="{colour.get(n) or f"color-mix(in srgb, var(--ink) {25 + 50 * math.sqrt(val[n] / vmax):.0f}%, var(--bg))"}" stroke="var(--bg)" stroke-width="1"><title>{esc(nm[n])} {esc(unit(val[n]))}</title></circle>'
                   for n in sorted(P, key=lambda n: -r[n]))
    words, put = [], []
    first = ["US", "CN", *[n for n in always if n in P]]
    for n in first + [n for n in sorted(P, key=lambda n: -val[n]) if n not in first][:labels]:   # 겹치지 않는 자리에만 이름을 적는다
        (x, y), k, t = P[n], fs * (1.2 if n in colour else 1), nm[n]
        tw, g = len(t) * k * .54, r[n] + 6
        for dx, dy, a in ((g, k * .35, "start"), (-g, k * .35, "end"), (0, -g, "middle"), (0, g + k * .8, "middle"), (g * .8, -g * .7, "start"), (-g * .8, -g * .7, "end"), (g * .8, g * .7 + k * .7, "start"), (-g * .8, g * .7 + k * .7, "end")):
            cx, cy = x + dx + (tw / 2 if a == "start" else -tw / 2 if a == "end" else 0), y + dy - k * .35
            if cx - tw / 2 < 2 or cx + tw / 2 > w - 2 or cy < k * .6 or cy > h - k * .6 or any(abs(cx - q[0]) < (tw + q[2]) / 2 + 4 and abs(cy - q[1]) < (k + q[3]) / 2 for q in put):
                continue
            if any(m != n and r[m] > 6 and math.hypot(max(abs(cx - P[m][0]) - tw / 2, 0), max(abs(cy - P[m][1]) - k / 2, 0)) < r[m] - 2 for m in P):
                continue
            put.append((cx, cy, tw, k))
            words.append(text(x + dx, y + dy, t, "k", a, f'{HALO} style="font-size:{k:.0f}px{f";fill:{colour[n]};font-weight:600" if n in colour else ""}"'))
            break
        else:
            if codes and r[n] > 15:   # 이름을 적을 자리가 없는 큰 원은 안에 국가 부호를 적는다
                words.append(text(x, y + 7, n, "", "middle", ' style="font-size:19px;fill:var(--bg);font-weight:600"'))
    return f'<path d="{"".join(line[""])}" fill="none" stroke="var(--mark)" stroke-width=".6" opacity=".22"/>' + "".join(line["own"] + line["land"]) + dots + "".join(words)


def ranks(us: int, cn: int) -> str:
    return f'<span class="sx-r"><b style="color:{BLUE}">United States {us}</b><b style="color:{RED}">China {cn}</b></span>'


def fig_access(N: dict) -> str:
    Y = N["years"]["2026"]
    v, nm = Y["access"], N["names"]
    top = sorted(v, key=lambda n: (-v[n], nm[n]))[:10]
    table = "".join(text(1160, 500 + i * 29, f"{1 + sum(k > v[n] for k in v.values())}", "m", "end", ' style="font-size:21px"') + text(1174, 500 + i * 29, f"{nm[n]} ({n})", "k", "start", f' style="font-size:21px{f";fill:{BLUE}" if n == "US" else f";fill:{RED}" if n == "CN" else ""}"')
                    + text(1396, 500 + i * 29, v[n], "k", "end", ' style="font-size:21px"') for i, n in enumerate([*top, "CN"]))
    return (f'<p class="sx-p">Rank {ranks(Y["rank"]["US"][0], Y["rank"]["CN"][0])}</p>'
            + svg(1400, 800, "Country network of subsea cables in service in 2026, circle area by number of subsea connections", network(N, "2026", v, max(v.values()), land=False, w=1400, h=800, rmax=27, labels=26, fs=21, always=("JP", "KR", "TW", "SG"), unit=lambda k: f"{k} connections", codes=True) + table))


def fig_brokerage(N: dict) -> str:
    """단추로 해저만의 망과 육상을 더한 망을 바꾼다. 원의 척도와 나라 자리는 두 망이 같다."""
    Y = N["years"]["2026"]
    top, btn, fig = max(Y["brokerage_subsea"].values()), "", ""
    for i, (k, name, key, land) in enumerate((("all", "Subsea and Terrestrial", "brokerage", True), ("sub", "Subsea Only", "brokerage_subsea", False))):
        btn += f'<button type="button" data-k="{k}" aria-pressed="{"false" if i else "true"}">{name}</button>'
        fig += (f'<div data-k="{k}"{" hidden" if i else ""}><p class="sx-p">Rank {ranks(*(Y["rank"][n][2 if land else 1] for n in ("US", "CN")))}</p>'
                + legend(("l", "China’s terrestrial connections") if land else (RED, "China")) * land
                + svg(1400, 800, f"Country network in 2026, {name.lower()}, circle area by betweenness centrality", network(N, "2026", Y[key], top, land=land, w=1400, h=800, rmax=46, labels=12, fs=23, always=("RU", "KZ", "MN", "KP", "NP") if land else (), unit=lambda v: f"{v:.3f}")) + "</div>")
    return (f'<div id="brokerage"><div class="sx-b" role="group" aria-label="Network">{btn}</div>{fig}</div>'
            '<script>(function(r){var b=r.querySelectorAll("button");b.forEach(function(e){e.addEventListener("click",function(){'
            'b.forEach(function(o){o.setAttribute("aria-pressed",o===e)});r.querySelectorAll("div[data-k]").forEach(function(g){g.hidden=g.dataset.k!==e.dataset.k})})})})(document.getElementById("brokerage"));</script>')


def fig_years(N: dict) -> str:
    top, out = max(max(y["brokerage"].values()) for y in N["years"].values()), ""
    for y, Y in N["years"].items():
        out += (f'<div><p class="sx-p">{y} {ranks(Y["rank"]["US"][2], Y["rank"]["CN"][2])}</p><svg viewBox="0 0 690 440" role="img" aria-label="Country network of subsea and terrestrial cables in {y}, circle area by betweenness centrality">'
                + network(N, y, Y["brokerage"], top, land=True, w=690, h=440, rmax=31, labels=6, fs=21, unit=lambda v: f"{v:.3f}") + "</svg></div>")
    return f'<div class="sx-2">{out}</div>'


# ---------------- 4 중국의 순위 ----------------
def fig_rank(N: dict) -> str:
    L, R, T, B = 70, 940, 30, 600
    X, Y = lambda y: L + 40 + (int(y) - 2001) / 25 * (R - L - 60), lambda v: T + (v - 1) / 45 * (B - T)
    out = [f'<line x1="{L}" x2="{R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="var(--line)"/>' + text(L - 14, Y(v) + 8, v, "m", "end") for v in (1, 10, 20, 30, 40)]
    out += [text(X(y), B + 44, y, "m", "middle") for y in N["years"]]
    for i, c, name in ((1, "var(--mark)", "Brokerage, subsea only"), (0, INK, "Access, subsea"), (2, RED, "Brokerage, subsea and terrestrial")):
        v = [(X(y), Y(d["rank"]["CN"][i]), d["rank"]["CN"][i]) for y, d in N["years"].items()]
        out.append(f'<polyline fill="none" stroke="{c}" stroke-width="3.5" points="{" ".join(f"{x:.1f},{y:.1f}" for x, y, _ in v)}"/>')
        for j, (x, y, k) in enumerate(v):
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="{c}" stroke="var(--bg)" stroke-width="2"/>' + text(x, y + (34 if i == 2 and j == 0 else -15), k, "", "middle", f'{HALO} style="fill:{c};font-weight:600"'))
        out.append(text(R + 14, v[-1][1] + 8, name, "", "start", f' style="fill:{c}"'))
    x, y, k = X("2026"), Y(N["without_cn_land"]), N["without_cn_land"]
    out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="var(--bg)" stroke="{RED}" stroke-width="2.5"/>' + text(x, y - 15, k, "", "middle", f'{HALO} style="fill:{RED};font-weight:600"')
               + text(R + 14, y - 6, "Brokerage without China’s", "", "start", f' style="fill:{RED}"') + text(R + 14, y + 24, "terrestrial connections", "", "start", f' style="fill:{RED}"'))
    return svg(1400, B + 60, "Rank of China in access and brokerage, 2001 to 2026", "".join(out))


# ---------------- 5 중국의 육상 연결 ----------------
ENTITY = ("2019-08-19", "2019.08 Huawei Marine on U.S. Entity List", "https://www.federalregister.gov/documents/2019/08/21/2019-17921/addition-of-certain-entities-to-the-entity-list-and-revision-of-entries-on-the-entity-list")


def fig_land(N: dict) -> str:
    """나라마다 한 줄. 찬 원 = 개통 연도, 빈 원 = 그해 이전에 개통(연도 미상)."""
    L, R, T, row = 210, 1370, 74, 40
    X = lambda y: L + (y - 1996) / 31 * (R - L)
    who = list(dict.fromkeys(b[0] for b in N["border"]))
    H = T + row * len(who)
    out = [f'<line x1="{X(y):.1f}" x2="{X(y):.1f}" y1="{T - 20}" y2="{H - 10}" stroke="var(--line)"/>' + text(X(y), H + 24, y, "m", "middle") for y in range(2000, 2026, 5)]
    x = X(2019 + 230 / 365)
    out.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="42" y2="{H - 10}" stroke="{BLUE}" stroke-dasharray="3 6"/><a href="{ENTITY[2]}" target="_blank" rel="noopener">' + text(x, 28, ENTITY[1], "k", "middle") + "</a>")
    for i, n in enumerate(who):
        y, cs = T + row * i, [b for b in N["border"] if b[0] == n]
        out.append(text(L - 24, y + 8, N["names"][n], "k", "end") + f'<line x1="{X(cs[0][1] + .5):.1f}" x2="{X(2027):.1f}" y1="{y}" y2="{y}" stroke="{RED}" stroke-width="2.5" opacity=".35"/>')
        for _, yr, late, name, url in cs:
            style = f'fill="var(--bg)" stroke="{RED}" stroke-width="2.5"' if late else f'fill="{RED}" stroke="var(--bg)" stroke-width="2"'
            out.append(f'<a href="{esc(url)}" target="_blank" rel="noopener"><circle cx="{X(yr + .5):.1f}" cy="{y}" r="9" {style}><title>{esc(name)} {"by " if late else ""}{yr}</title></circle></a>')
    return svg(1400, H + 40, "Opening years of terrestrial cables between China and its neighbours", "".join(out))


# ---------------- 6 시점 ----------------
PICK = {("us", "2017-01-12"): "Last direct link approved (NCP)", ("us", "2020-06-17"): "Denial recommended for Hong Kong segment", ("us", "2020-08-05"): "Clean Cable", ("us", "2025-08-07"): "Presumptive disqualification rule",
        ("cn", "2017-10-17"): "PEACE memorandum of understanding", ("cn", "2021-12-12"): "14th Five-Year Digital Economy Plan"}
EXTRA = [("cn", "2026-11-17", "Next-gen network plan", "https://www.cac.gov.cn/2026-11/26/c_1797453575920530.htm")]
TARIFF = ("2018-07-06", "https://www.govinfo.gov/content/pkg/FR-2018-06-20/html/2018-13248.htm")


# 미국 신청이 철회된 미중 노선과 철회일(FCC 24-119 13쪽 각주 61, 14쪽)
CANCELLED = [("PLCN Hong Kong segment", "2020-08-27"), ("Bay to Bay Express", "2020-09-10"), ("HK-G", "2020-11-06"), ("HKA", "2021-03-09")]


def events() -> list:
    out = []
    for e in json.loads(EVENTS.read_text(encoding="utf-8"))["events"]:
        lab = PICK.get((e["lane"], e["date"]))
        if lab:
            out.append((e["lane"], e["date"], lab, e["links"][0]["u"]))
    assert len(out) == len(PICK), "사건 시드와 PICK 이 어긋난다"
    return out + EXTRA


def fig_time(cables: list) -> str:
    L, R, y0, y1, ax = 90, 1370, 2017, 2031, 370
    X = lambda t: L + (t - y0) / (y1 - y0) * (R - L)
    tt = lambda s: (lambda d: d.year + (d.timetuple().tm_yday - 1) / 365)(date.fromisoformat(s))
    halo = ' stroke="var(--bg)" stroke-width="7" paint-order="stroke"'
    line, dots, words = [f'<line x1="{L}" x2="{R}" y1="{ax}" y2="{ax}" stroke="{DIM}"/>'], [], []
    bottom = ax + 100 + 36 * 2
    for y in range(2017, 2031):
        words.append(text(X(y + .5), bottom + 56, y, "m", "middle"))
    xt = X(tt(TARIFF[0]))
    line.append(f'<line x1="{xt:.1f}" x2="{xt:.1f}" y1="42" y2="{bottom + 20}" stroke="{INK}" stroke-dasharray="3 6"/>')
    words.append(f'<a href="{TARIFF[1]}" target="_blank" rel="noopener">' + text(xt, 28, "2018.07 U.S.–China tariff war", "k", "middle") + "</a>")
    cnt: dict = {}
    for name, y, kind, plan in cables:
        if y < 2017:
            continue
        c = {"us": BLUE, "cn": RED, "both": BOTH}[kind]
        k = cnt[kind, y] = cnt.get((kind, y), 0) + 1
        yy = ax if kind == "both" else ax + (-1 if kind == "us" else 1) * (25 + (k - 1) * 21)
        style = f'fill="var(--bg)" stroke="{c}" stroke-width="2" stroke-dasharray="3 3"' if plan else f'fill="{c}" stroke="var(--bg)" stroke-width="2"'
        dots.append(f'<circle cx="{X(y + .5):.1f}" cy="{yy}" r="{11 if kind == "both" else 8}" {style}><title>{esc(name)} {y}</title></circle>')
    for i, (name, d) in enumerate(CANCELLED):   # 취소된 미중 직접 연결은 같은 축 위에 X로 놓는다. 2주 차이인 둘째만 한 칸 내린다
        x, yc, a = X(tt(d)), ax + 21 * (i == 1), 7
        dots.append(f'<path d="M{x - a:.1f} {yc - a}L{x + a:.1f} {yc + a}M{x - a:.1f} {yc + a}L{x + a:.1f} {yc - a}" stroke="{RED}" stroke-width="4" stroke-linecap="round"><title>{esc(name)} {d}</title></path>')
    # 이른 사건일수록 축에서 먼 단에 둔다. 글은 오른쪽으로만 뻗어 다른 사건의 세로선과 만나지 않는다.
    for lane, c, dr, base in (("us", BLUE, -1, ax - 204), ("cn", RED, 1, ax + 100)):
        evs = sorted((e for e in events() if e[0] == lane), key=lambda e: e[1], reverse=True)
        for t, (_, d, lab, url) in enumerate(evs):
            x, y = X(tt(d)), base + dr * t * 36
            line.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{y + (4 if dr < 0 else 4)}" y2="{ax}" stroke="{c}" opacity=".6"/>')
            words.append(f'<a href="{esc(url)}" target="_blank" rel="noopener">' + text(x + 8, y + 7, f"{d[:4]}.{d[5:7]} {lab}", "", "start", halo) + "</a>")
    words.append(text(0, ax - 18, "U.S.", "k") + text(0, ax + 32, "China", "k"))
    return svg(1400, bottom + 70, "Dates of cable service and policy events", "".join(line + words + dots))


def build(out: Path) -> list[dict]:
    if not SEED.is_file():
        return []
    R = json.loads(SEED.read_text(encoding="utf-8"))
    N = json.loads(NET.read_text(encoding="utf-8"))
    (out / "subseacables.json").write_text(json.dumps(N | {"timing": R["timing"]}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    c = write_csvs(out, R, N)
    fig = lambda no, title, inner, src, key, asof=N["as_of"]: figure.figure(f"figure{no}", f"Figure {no}", title, inner, source=", ".join(SRC[k] for k in src), asof=asof, code="subseacables", csv=c[key], paper=True)
    body = '<div class="wrap figures">' + (
        fig(1, "Access in the Subsea Cable Network, 2026", fig_access(N), ["kmcd"], "access")
        + fig(2, "Brokerage in the Cable Network, 2026", fig_brokerage(N), ["kmcd", "itu", "cn"], "brokerage")
        + fig(3, "Brokerage by Year, Subsea and Terrestrial", legend(("l", "China’s terrestrial connections")) + fig_years(N), ["kmcd", "itu", "cn"], "years")
        + fig(4, "China’s Rank in Access and Brokerage", fig_rank(N), ["kmcd", "itu", "cn"], "rank")
        + fig(5, "Opening of China’s Terrestrial Connections", legend((RED, "Opening year"), (None, "Opened by that year")) + fig_land(N), ["cn"], "land")
        + fig(6, "Timeline of U.S.–China Subsea Cables", legend((BOTH, "Direct U.S.–China link"), (None, "Planned"), ("x", "Cancelled")) + fig_time(R["timing"]), ["map"], "timing", R["as_of"])) + "</div>"
    print(f"[subsea_site] 해저 {N['counts']['subsea']}건, 육상 {N['counts']['terrestrial']}건")
    return [{"file": "subseacables.html", "panel": "3", "title": f"{TITLE} · SKL", "hero": f'<h1>{TITLE}</h1>',
             "head": "\n" + STYLE, "body": body, "current": "subseacables.html", "asof": N["as_of"]}]
