"""패널 5 Research Security (research_security.html) — 연구안보의 국가 비교(2026-12-30 재구성).

그림 1. 앞단 이동. 하류(교역), 중류(투자), 상류(연구)로 올라가는 물길. 국가를 구분하지 않는다. 가닥 하나 = 비교 대상 한 곳.
그림 2-1. 동조화(대미, 유럽 역내, G7). 그림 2-2. 모방(타국 제도 참조).
그림 3. 국가 비교(위협, 전략, 거버넌스). 국가 10개 x 기준 6개.
색은 회색의 밝기만 쓴다(사이트 규칙: 파랑과 주황은 미국과 중국 전용).
자료: data/seed/research_security/research_security_20261229.json. 판정 규칙과 한계는 문서/코드북_패널.md.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

import figure

SEED = Path(__file__).resolve().parents[1] / "data" / "seed" / "research_security" / "research_security_20261229.json"
FONT = "'Pretendard Variable','Malgun Gothic','Noto Sans KR','Apple SD Gothic Neo',sans-serif"
INK, SUB, MUTE, GRID = "var(--title)", "var(--ink-2)", "var(--muted)", "var(--line)"
MARK = "#d0d0d0"
LANE = (("res", "상류", "연구", "지식, 인력", 140, "#ffffff"), ("inv", "중류", "투자", "기업, 기술", 410, "#a8a8a8"), ("trd", "하류", "교역", "물자, 장비", 680, "#6a6a6a"))
# 기준: (축, 자리, 열 이름, 값 이름(0, 1))
CRIT = [("t", 0, "경제안보 포함", ("안보 중심", "경제안보 포함")), ("t", 1, "특정국 지목", ("비지목", "특정국 지목")),
        ("s", 0, "지정 분야 한정", ("연구 전반", "지정 분야")), ("s", 1, "제한", ("위험관리", "제한")),
        ("g", 0, "정부 판단", ("연구기관 판단", "정부 판단")), ("g", 1, "의무", ("권고", "의무"))]
AXIS = {"t": "위협", "s": "전략", "g": "거버넌스"}
STEP = {"trd": "전략물자 수출통제", "inv": "투자 심사", "res": "연구안보", "exp": "신흥기술 수출통제"}

TEXT = {
    "제목": "연구안보의 국가 비교",
    "1": "앞단 이동: 교역에서 투자, 연구로",
    "2-1": "동조화: 대미, 유럽 역내, G7",
    "2-2": "모방: 타국 연구안보 제도의 참조",
    "3": "국가 비교: 위협, 전략, 거버넌스",
    "기준": [
        "그림 1. 가닥 하나는 비교 대상 한 곳(9개국과 EU)이고, 가닥이 윗단에 닿는 곳이 그 단계의 규제가 시작된 시점이다. 하류는 다자 전략물자 수출통제(바세나르 체제, EU는 이중용도 규정), 중류는 첨단기술이나 안보 민감기술을 명시한 첫 외국인투자 심사, 상류는 정부가 연구기관이나 연구자에게 적용한 첫 연구안보 지침이나 제도다. 하류에서 밝아지는 부분은 양자, 반도체, AI 품목을 다자 목록과 별도로 통제한 첫 조치다.",
        "그림 1. 고리는 10곳 중 5곳째가 도달한 시점이다. 2018년 이전은 간격을 줄였다. 세 곳은 연구안보가 투자 심사보다 먼저 나와 하류에서 상류로 바로 이어진다.",
        "그림 3. 경제안보 포함은 연구안보의 정의나 목적에 경제안보나 경제적 이익이 있는 경우다. 특정국 지목은 법률, 연구안보 문서, 국가전략, 정보기관 가운데 하나라도 국가를 지목한 경우다. 제한은 정해진 조건에 걸리면 자금이나 접근을 거부하는 경우다. 정부 판단은 개별 사안을 정부나 연구비 기관이 판단하는 경우, 의무는 법률이나 연구비 조건인 경우다.",
        "그림 3. 유형은 전략의 두 기준으로 나눈다. 판정은 예비이며 두 번째 판정자의 검토 전이다. 속 빈 표시는 기준을 바꾸면 판정이 달라지는 경우다.",
        "그림 2-1. 대미는 미국과의 기술번영합의에 연구안보 협력 조항이 있는 경우, 유럽 역내는 EU 회원국의 EU 규범 언급, G7은 G7 규범 언급이다. 채운 표시는 자국 문서나 합의에서 확인한 경우, 속 빈 표시는 회원이지만 확인한 문서에서 언급을 찾지 못한 경우다. 합의와 언급은 동조화의 정황이며 미국의 압박을 직접 재지 않는다.",
        "그림 2-2. 공식 문서가 다른 나라의 제도를 사례로 명시한 경우다. 모방의 정황이며 인과의 증거가 아니다. 확인한 문서에 한하므로 빈칸은 참조가 없다는 뜻이 아니다.",
    ],
}

STYLE = """<style>
.rs-fig svg { display: block; width: 100%; height: auto; }
.rs-src p { margin: 0 0 8px; line-height: 1.7; }
.rs-notes { padding: 32px 0 60px; }
.rs-r { cursor: pointer; }
.rs-r .hl { opacity: 0; }
.rs-r.on .hl { opacity: 1; }
.rs-flow path { animation: rs-flow 9s linear infinite; }
@keyframes rs-flow { to { stroke-dashoffset: -1200; } }
.rs-river { cursor: crosshair; touch-action: pan-y; }
.rs-cur { pointer-events: none; }
.rs-lg { display: flex; flex-wrap: wrap; gap: 4px 26px; margin: 0 0 14px; color: var(--ink-2); }
.rs-lg i { display: inline-block; width: 13px; height: 13px; margin-right: 9px; border-radius: 50%; vertical-align: -1px; }
.rs-lg i.sq { border-radius: 0; }
.rs-lg i.o { background: none; border: 2.5px solid var(--ink-2); }
.rs-w td { vertical-align: top; min-width: 200px; }
.rs-w td:first-child { min-width: 90px; }
.rs-fig a:hover circle { stroke: #fff; }
body:not(.ln) :is(.rs-lg, .rs-lg *) { font-size: 13pt !important; }
.rs-m { display: none; }
@media (max-width: 760px) {
  .rs-d { display: none; }
  .rs-m { display: block; max-width: 560px; }
  .rs-m .rs-flow path { animation-duration: 26s; }
  .rs-w, .rs-w tbody, .rs-w tr, .rs-w td { display: block; width: 100%; min-width: 0 !important; }
  .rs-w tr:first-child { display: none; }
  .rs-w tr { padding: 14px 0; border-bottom: 1px solid var(--line); }
  .rs-w td { padding: 4px 0 !important; border: 0 !important; white-space: normal; }
  .rs-w td:first-child { color: var(--title); font-weight: 600; }
  .rs-w td:nth-child(2)::before { content: "위협: "; color: var(--muted); }
  .rs-w td:nth-child(3)::before { content: "전략: "; color: var(--muted); }
  .rs-w td:nth-child(4)::before { content: "거버넌스: "; color: var(--muted); }
}
</style>"""

# 물길: 화면에 들어오면 왼쪽에서 오른쪽으로 그리고, 마우스를 올리면 그 시점의 단계별 국가 수를 보인다.
RIVER_JS = """(function(){var D=DATA;VIEWS.forEach(function(V){var s=document.getElementById(V[0]),P=V[1],W=V[2],L=P[0][1],R=P[3][1],w=s.querySelector(".rs-wipe"),c=s.querySelector(".rs-cur"),n=s.querySelectorAll(".rs-n"),
still=matchMedia("(prefers-reduced-motion: reduce)").matches,run=0;
function year(x){for(var i=1;i<P.length;i++)if(x<=P[i][1]||i===P.length-1){var a=P[i-1],b=P[i];return a[0]+(x-a[1])/(b[1]-a[1])*(b[0]-a[0])}}
function put(y){n.forEach(function(t){t.firstChild.data=D[t.dataset.k].filter(function(v){return v<=y}).length})}
function rest(){put(9999);c.setAttribute("opacity",0)}
function at(x){var y=year(x);put(y);c.setAttribute("opacity",1);c.setAttribute("transform","translate("+x+",0)");c.querySelector("text").textContent=Math.floor(y)}
function play(){var t0;run=1;function f(t){t0=t0||t;var k=Math.min((t-t0)/5200,1),x=L+k*(R-L);w.setAttribute("width",x);at(x);if(k<1&&run)requestAnimationFrame(f);else{run=0;w.setAttribute("width",W);rest()}}requestAnimationFrame(f)}
if(!still&&"IntersectionObserver" in window){w.setAttribute("width",L);var o=new IntersectionObserver(function(e){if(e[0].isIntersecting){o.disconnect();play()}},{threshold:.35});o.observe(s)}
function move(e){if(run)return;var r=s.getBoundingClientRect(),x=(e.clientX-r.left)/r.width*W;x<L||x>R?rest():at(x)}
s.addEventListener("pointermove",move);s.addEventListener("pointerdown",move);
s.addEventListener("pointerleave",function(){if(!run)rest()})})})();"""


def load(path: Path = SEED) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _t(x, y, s, size=20, fill=SUB, anchor="start", weight="400") -> str:
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}">'
            + html.escape(str(s)) + "</text>")


def _styled(m: "re.Match") -> str:
    tag, attrs = m.group(1), m.group(2)
    st = []
    for name in ("fill", "stroke", "font-size"):
        mm = re.search(r'\s' + name + r'="([^"]*)"', attrs)
        if mm:
            attrs = attrs.replace(mm.group(0), "")
            st.append(f"{name}:{mm.group(1)}" + ("px" if name == "font-size" else ""))
    return f'<{tag}{attrs}' + (f' style="{";".join(st)}"' if st else "") + ">"


def _svg(W: int, H: int, body: list[str]) -> str:
    """색과 글자 크기를 style 로 옮긴다. 사이트 CSS(svg text 21px, 밝은 판 재도색)가 속성보다 앞서기 때문이다."""
    inner = re.sub(r"<(circle|rect|line|path|text|tspan)((?:\s[^<>]*?)?)(/?)>", lambda m: _styled(m)[:-1] + m.group(3) + ">", "".join(body))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
            f'style="font-family:{FONT};letter-spacing:0;background:var(--surface);max-width:100%;height:auto;display:block;border-radius:12px">' + inner + "</svg>")


def _name(d: dict) -> dict:
    return {c["id"]: c["ko"] for c in d["countries"]}


def _row(cid: str, y: float, h: float, inner: str, W: int = 1500, x0: int = 0) -> str:
    """국가 한 줄. 위쪽 단추에서 고른 국가의 줄만 배경이 밝아진다."""
    return f'<g class="rs-r{" on" if cid == "KOR" else ""}" data-c="{cid}"><rect class="hl" x="{x0}" y="{y}" width="{W - x0}" height="{h}" rx="8" fill="var(--surface-2)"/>{inner}</g>'


def _both(fn, d: dict) -> str:
    """넓은 화면용과 휴대폰용(폭 342) 그림을 함께 넣고 CSS 가 하나만 보인다."""
    return f'<div class="rs-d">{fn(d)}</div><div class="rs-m">{fn(d, True)}</div>'


def _rowname(cy, name, col=None, m=False) -> str:
    if m:
        return _t(6, cy + 5, name, 14, INK, "start", "600")
    return (f'<circle cx="24" cy="{cy}" r="8" fill="{col}"/>' if col else "") + _t(46 if col else 16, cy + 7, name, 23, INK, "start", "600")


AXIS_X = {False: ((1996, 236), (2011, 330), (2018, 440), (2027, 1250)), True: ((1996, 4), (2011, 34), (2018, 74), (2027, 338))}


def _sx(ym: str, m: bool = False) -> float:
    """1996~2010, 2011~2017년은 간격을 줄이고 2018년부터 고르게 편다."""
    y, mo = ym.split(".")
    v = int(y) + (int(mo) - .5) / 12
    pts = AXIS_X[m]
    for (a, xa), (b, xb) in zip(pts, pts[1:]):
        if v <= b:
            return xa + (v - a) / (b - a) * (xb - xa)
    return pts[-1][1]


def _river(d: dict, m: bool = False) -> str:
    """앞단 이동의 물길. 10가닥이 하류에서 출발해 제도가 시작된 시점에 중류와 상류로 갈라져 올라간다."""
    W, H, GAP, END = (342, 560, 7, 338) if m else (1400, 880, 13, 1250)
    X1, z, g = AXIS_X[m][0][1], .55 if m else 1, "m" if m else ""   # z = 선 굵기 배율, g = id 접미사
    sx = lambda ym: _sx(ym, m)
    ids = [c["id"] for c in d["countries"]]
    at = {(r["c"], r["k"]): r["ym"] for r in d["stages"]}
    top = {"res": 84, "inv": 264, "trd": 444} if m else {k: y for k, _, _, _, y, _ in LANE}
    slot = {}
    for k in ("inv", "res"):
        for n, c in enumerate(sorted(ids, key=lambda c: at[c, k])):
            slot[c, k] = top[k] + n * GAP
    for n, c in enumerate(sorted(ids, key=lambda c: min(at[c, "inv"], at[c, "res"]))):
        slot[c, "trd"] = top["trd"] + n * GAP
    out = ['<defs>'
           f'<linearGradient id="rs-g1{g}" gradientUnits="userSpaceOnUse" x1="0" y1="{top["trd"]}" x2="0" y2="{top["inv"] + (40 if m else 90)}"><stop offset="0" stop-color="#6a6a6a"/><stop offset="1" stop-color="#a8a8a8"/></linearGradient>'
           f'<linearGradient id="rs-g2{g}" gradientUnits="userSpaceOnUse" x1="0" y1="{top["trd"]}" x2="0" y2="{top["res"] + (40 if m else 90)}"><stop offset="0" stop-color="#6a6a6a"/><stop offset=".5" stop-color="#a8a8a8"/><stop offset="1" stop-color="#ffffff"/></linearGradient>'
           f'<clipPath id="rs-clip{g}"><rect class="rs-wipe" x="0" y="0" width="{W}" height="{H}"/></clipPath></defs>']
    # 시간축
    for y in (1996, 2018, 2020, 2022, 2024, 2026) if m else (1996, 2011, *range(2018, 2027)):
        x = sx(f"{y}.01")
        out.append(f'<line x1="{x:.1f}" y1="{20 if m else 70}" x2="{x:.1f}" y2="{H - (30 if m else 60)}" stroke="{GRID}" stroke-width="1"/>'
                   + (_t(0 if y == 1996 else x, H - 10, y, 12, SUB, "start" if y == 1996 else "middle") if m else _t(x, H - 26, y, 21, SUB, "middle")))
    soft, core, flow, rings = [], [], [], []

    def strand(path: str, col: str, w: float, cls: str = ""):
        soft.append(f'<path d="{path}" fill="none" stroke="{col}" stroke-width="{w * z + 6 * z if m else w + 6}" opacity=".10"/>')
        core.append(f'<path{cls} d="{path}" fill="none" stroke="{col}" stroke-width="{w * z if m else w}" stroke-linecap="round"/>')

    def climb(c: str, a: str, b: str) -> str:
        x, ya, yb = sx(at[c, b]), slot[c, a], slot[c, b]
        run = (26 if x < 74 else 46 if ya - yb < 250 else 68) if m else 90 if x < 420 else 150 if ya - yb < 400 else 230   # 2018년 이전은 축이 좁아 곡선도 좁힌다
        x0 = max(x - run, sx(at[c, a]) if a == "inv" else X1)   # 중류에 닿은 뒤에만 상류로 갈라진다
        return f"M{x0:.1f} {ya}C{x0 + (x - x0) * .62:.1f} {ya} {x0 + (x - x0) * .38:.1f} {yb} {x:.1f} {yb}L{END} {yb}"

    for c in ids:
        y = slot[c, "trd"]
        strand(f"M{X1} {y}L{END} {y}", "#6a6a6a", 2.6)
        strand(f'M{sx(at[c, "exp"]):.1f} {y}L{END} {y}', "#d8d8d8", 3.4)
        strand(climb(c, "trd", "inv"), f"url(#rs-g1{g})", 3.2)
        up = climb(c, "inv" if at[c, "inv"] < at[c, "res"] else "trd", "res")
        strand(up, f"url(#rs-g2{g})", 4)
        flow += [climb(c, "trd", "inv"), up]
    for k in ("inv", "res"):
        c = sorted(ids, key=lambda c: at[c, k])[4]
        x, y = sx(at[c, k]), slot[c, k]
        rings.append(f'<circle cx="{x:.1f}" cy="{y}" r="{5 if m else 8}" fill="#000" stroke="#fff" stroke-width="{1.8 if m else 2.5}"/>' + f'<text x="{x:.1f}" y="{top[k] - (12 if m else 20)}" font-size="{13 if m else 23}" fill="{INK}" text-anchor="middle" stroke="#000" stroke-width="{5 if m else 7}" paint-order="stroke">10곳 중 5곳 {at[c, k]}</text>')
    out.append(f'<g clip-path="url(#rs-clip{g})">' + "".join(soft + core) + '<g class="rs-flow">'
               + "".join(f'<path d="{q}" fill="none" stroke="#ffffff" stroke-width="{2.8 if m else 4.6}" stroke-linecap="round" stroke-dasharray="1 {(60 if m else 150) + 17 * (n % 7)}"/>' for n, q in enumerate(flow)) + "</g>" + "".join(rings)
               + _t(sx("2024.03"), top["trd"] + (82 if m else 144), "신흥기술 수출통제", 12 if m else 21, SUB, "middle") + "</g>")
    halo = lambda t: t.replace("<text ", '<text stroke="#000" stroke-width="8" stroke-linejoin="round" paint-order="stroke" ')
    for k, a, b, sub, y, _ in LANE:
        if m:
            y = top[k] - 38
            out.append(halo(_t(0, y, b, 20, INK)) + halo(_t(46, y, f"{a}, {sub}", 13, SUB)))
            out.append(halo(f'<text class="rs-n" data-k="{k}" x="{W}" y="{y}" font-size="22" fill="{INK}" text-anchor="end">10<tspan font-size="13" fill="{SUB}">/10</tspan></text>'))
            continue
        out.append(_t(0, y + 8, a, 21, SUB) + _t(0, y + 48, b, 34, INK) + _t(0, y + 82, sub, 21, SUB))
        out.append(f'<text class="rs-n" data-k="{k}" x="{W}" y="{y + 56}" font-size="44" fill="{INK}" text-anchor="end">10<tspan font-size="21" fill="{SUB}">/10</tspan></text>')
    out.append(f'<g class="rs-cur" opacity="0"><line x1="0" y1="{20 if m else 56}" x2="0" y2="{H - (30 if m else 60)}" stroke="#ffffff" stroke-width="1.5"/>' + _t(0, 14 if m else 40, "", 14 if m else 23, INK, "middle") + "</g>")
    return _svg(W, H, out).replace("<svg ", f'<svg id="rs-river{g}" class="rs-river" role="img" aria-label="규제가 교역에서 투자, 연구 단계로 올라가는 흐름" ', 1)


def fig_upstream(d: dict) -> str:
    key = lambda k: sorted(int(r["ym"][:4]) + (int(r["ym"][5:]) - .5) / 12 for r in d["stages"] if r["k"] == k)
    dump = lambda v: json.dumps(v, separators=(",", ":"))
    js = RIVER_JS.replace("DATA", dump({"res": key("res"), "inv": key("inv"), "trd": [1995.5] + [1996.9] * 9}))
    js = js.replace("VIEWS", dump([["rs-river", AXIS_X[False], 1400], ["rs-riverm", AXIS_X[True], 342]]))
    return f'<div class="rs-fig">{_both(_river, d)}</div><script>{js}</script>'


def _matrix(d: dict, m: bool = False) -> str:
    """행 = 국가(유형별), 열 = 기준 6개. 맨 아래 = 해당 국가 수. 휴대폰은 유형 이름을 묶음 위에 둔다."""
    W, X0, CW, Y0, RH, GAP = (342, 62, 45, 74, 38, 14) if m else (1500, 420, 168, 104, 54, 16)
    BW, BH, SW = (15, 9, 1.6) if m else (48, 14, 2.5)
    cs = d["countries"]
    xc = lambda j: X0 + CW * (j + .5) + (j // 2) * (5 if m else 18)
    out = []
    for i, k in enumerate("tsg"):
        a, b = xc(2 * i) - CW / 2 + (3 if m else 8), xc(2 * i + 1) + CW / 2 - (3 if m else 8)
        out.append(_t((a + b) / 2, 14 if m else 28, AXIS[k], 14 if m else 23, INK, "middle", "600") + f'<line x1="{a}" y1="{24 if m else 44}" x2="{b}" y2="{24 if m else 44}" stroke="var(--line-strong)" stroke-width="1.5"/>')
    for j, (_, _, n, _) in enumerate(CRIT):
        if m:
            out += [_t(xc(j), 42 + 15 * i, w, 12, SUB, "middle") for i, w in enumerate(n.rsplit(" ", 1))]
        else:
            out.append(_t(xc(j), 78, n, 21, SUB, "middle"))
    y = Y0
    for k, tn in d["types"].items():
        grp = [c for c in cs if c["type"] == k]
        h = RH * len(grp)
        out.append(f'<line x1="0" y1="{y - GAP / 2}" x2="{W}" y2="{y - GAP / 2}" stroke="{GRID}" stroke-width="1.5"/>')
        if m:
            out.append(_t(0, y + 16, tn, 13, SUB))
            y += 24
        else:
            out.append(f'<rect x="4" y="{y + 6}" width="6" height="{h - 12}" rx="3" fill="var(--line-strong)"/>' + _t(26, y + 34, tn, 22, SUB))
        for c in grp:
            cy = y + RH / 2
            mark = len(out)
            out.append(_rowname(cy, c["ko"], m=True) if m else _t(215, cy + 7, c["ko"], 23, INK, "start", "600"))
            for j, (ax, p, _, vals) in enumerate(CRIT):
                v, alt = c[ax][p], c["altp"].get(ax) == p
                col = MARK
                mk = (f'<rect x="{xc(j) - BW}" y="{cy - BH}" width="{BW * 2}" height="{BH * 2}" rx="{4 if m else 6}" fill="{col if v and not alt else "none"}" stroke="{col}" stroke-width="{SW if v or alt else 0}"'
                     + (' stroke-dasharray="' + ("3 3" if m else "5 5") + '"' if alt and not v else "") + '/>') if v or alt else f'<line x1="{xc(j) - (5 if m else 9)}" y1="{cy}" x2="{xc(j) + (5 if m else 9)}" y2="{cy}" stroke="{MUTE}" stroke-width="2"/>'
                tip = html.escape(f'{c["ko"]}, {vals[v]}: {c["why"][ax]}' + (f' ({c["alt"][ax]})' if alt else ""))
                out.append(f'<g><rect x="{xc(j) - CW / 2}" y="{y}" width="{CW}" height="{RH}" fill="transparent"/>{mk}<title>{tip}</title></g>')
            out[mark:] = [_row(c["id"], y + 2, RH - 4, "".join(out[mark:]), W, 0 if m else 190)]
            y += RH
        y += GAP
    out.append(f'<line x1="0" y1="{y - GAP / 2}" x2="{W}" y2="{y - GAP / 2}" stroke="var(--line-strong)" stroke-width="1.5"/>' + (_t(6, y + 22, "해당 국가", 12, SUB) if m else _t(26, y + 34, "해당 국가", 22, SUB)))
    for j, (ax, p, _, _) in enumerate(CRIT):
        out.append(_t(xc(j), y + (22 if m else 36), f"{sum(c[ax][p] for c in cs)}/{len(cs)}", 13 if m else 25, INK, "middle", "600"))
    return _svg(W, int(y + (34 if m else 60)), out)


def fig_matrix(d: dict) -> str:
    cs = d["countries"]
    lg = ('<div class="rs-lg"><span><i class="sq" style="background:var(--ink-2)"></i>해당</span><span><i class="sq o"></i>해당, 기준에 따라 달라짐</span>'
          '<span><i class="sq o" style="border-style:dashed"></i>비해당, 기준에 따라 달라짐</span></div>')
    rows = "".join("<tr><td>" + c["ko"] + "</td>" + "".join("<td>" + html.escape(c["why"][a]) + (". 다른 기준: " + html.escape(c["alt"][a]) if a in c["alt"] else "") + "</td>" for a in "tsg") + "</tr>" for c in cs)
    return (f'<div class="rs-fig">{lg}{_both(_matrix, d)}</div>'
            f'<details style="margin-top:14px"><summary>판정 근거</summary><div class="tablebox"><table class="rs-w"><tr><th>국가</th><th>위협</th><th>전략</th><th>거버넌스</th></tr>{rows}</table></div></details>')


def _align(d: dict, m: bool = False) -> str:
    """동조화의 세 경로. 채움 = 문서나 합의로 확인, 속 빔 = 회원이지만 문서 언급을 찾지 못함."""
    nm = _name(d)
    has = {(r["a"], r["b"]) for r in d["refs"] if r["kind"] == "n"}
    MEM = {"MOU": (), "EUN": ("FRA", "DEU", "NLD"), "G7": ("USA", "CAN", "FRA", "GBR", "DEU", "JPN", "EU")}
    cols = (("MOU", "대미", "기술번영합의"), ("EUN", "유럽 역내", "EU 규범"), ("G7", "G7", "공동 규범"))
    rows = ["KOR", "JPN", "GBR", "DEU", "NLD", "FRA", "CAN", "EU", "USA", "AUS"]
    W, X0, CW, Y0, RH = (342, 78, 88, 48, 38) if m else (1500, 300, 400, 96, 50)
    H = Y0 + RH * len(rows) + 10
    out = []
    for j, (_, a, b) in enumerate(cols):
        out.append(_t(X0 + CW * (j + .5), 14 if m else 32, a, 14 if m else 23, INK, "middle", "600") + _t(X0 + CW * (j + .5), 34 if m else 66, b, 12 if m else 20, SUB, "middle"))
    for i, c in enumerate(rows):
        y = Y0 + RH * i
        cy = y + RH / 2
        out.append(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="{GRID}" stroke-width="1"/>')
        mark = len(out)
        out.append(_rowname(cy, nm[c], m=m))
        for j, (k, a, _) in enumerate(cols):
            hit, mem = (c, k) in has, c in MEM[k]
            if not (hit or mem):
                continue
            src = ", ".join(r["d"] for r in d["refs"] if r["a"] == c and r["b"] == k) or "회원이나 확인한 문서에 언급 없음"
            if hit and k == "G7" and not mem:
                src = "비회원. " + src
            x = X0 + CW * (j + .5)
            out.append(f'<g><rect x="{x - (40 if m else 60)}" y="{y}" width="{80 if m else 120}" height="{RH}" fill="transparent"/><rect x="{x - (24 if m else 48)}" y="{cy - (9 if m else 13)}" width="{48 if m else 96}" height="{18 if m else 26}" rx="{4 if m else 6}" fill="{MARK if hit else "none"}" stroke="{MARK}" stroke-width="{1.6 if m else 2.5}"/><title>{html.escape(nm[c] + ": " + src)}</title></g>')
        out[mark:] = [_row(c, y + 2, RH - 4, "".join(out[mark:]), W)]
    return _svg(W, H, out)


def fig_align(d: dict) -> str:
    lg = f'<div class="rs-lg"><span><i class="sq" style="background:{MARK}"></i>문서나 합의로 확인</span><span><i class="sq o" style="border-color:{MARK}"></i>회원, 문서 언급 미확인</span></div>'
    return f'<div class="rs-fig">{lg}{_both(_align, d)}</div>'


def _refs(d: dict, m: bool = False) -> str:
    """행 = 참조하는 문서의 국가, 열 = 참조되는 제도. 휴대폰은 열 이름을 두 줄로 엇갈려 놓는다."""
    nm = _name(d)
    ids = [c["id"] for c in d["countries"]]
    refs = {}
    for r in d["refs"]:
        if r["kind"] == "r":
            refs.setdefault((r["a"], r["b"]), []).append(r)
    deg = {b: len({a for a, x in refs if x == b}) for b in ids}
    odeg = {a: len({b for x, b in refs if x == a}) for a in ids}
    rows = sorted(ids, key=lambda a: -odeg[a])
    cols = sorted([c for c in ids if c != "EU"], key=lambda b: -deg[b])
    W, X0, CW, Y0, RH = (342, 66, 30, 72, 38) if m else (1500, 220, 138, 96, 50)
    yb = Y0 + RH * len(rows)
    out = [_t(6, 14, "참조한 국가", 12, SUB), _t(W, 14, "참조된 제도", 12, SUB, "end")] if m else [_t(16, 32, "참조한 국가", 21, SUB), _t(X0 + 10, 32, "참조된 제도", 21, SUB)]
    for j, b in enumerate(cols):
        x = X0 + CW * (j + .5)
        out.append(_t(x, 40 + 20 * (j % 2) if m else 72, nm[b], 12 if m else 21, INK, "middle") + _t(x, yb + (24 if m else 40), deg[b], 14 if m else 23, INK, "middle", "600"))
    for i, a in enumerate(rows):
        cy = Y0 + RH * (i + .5)
        out.append(f'<line x1="0" y1="{Y0 + RH * i}" x2="{W}" y2="{Y0 + RH * i}" stroke="{GRID}" stroke-width="1"/>')
        mark = len(out)
        out.append(_rowname(cy, nm[a], m=m))
        for j, b in enumerate(cols):
            x, e = X0 + CW * (j + .5), 5 if m else 8
            if a == b:
                out.append(f'<line x1="{x - e}" y1="{cy + e}" x2="{x + e}" y2="{cy - e}" stroke="var(--line-strong)" stroke-width="1.5"/>')
            hit = refs.get((a, b))
            if hit:
                tip = html.escape(f"{nm[a]}: " + ", ".join(r["d"] for r in hit))
                g = f'<rect x="{x - (15 if m else 40)}" y="{cy - (19 if m else 24)}" width="{30 if m else 80}" height="{38 if m else 48}" fill="transparent"/><circle cx="{x}" cy="{cy}" r="{6.5 if m else 11}" fill="{MARK}" stroke="var(--surface)" stroke-width="2"/><title>{tip}</title>'
                out.append(f'<a href="{html.escape(hit[-1]["u"])}" target="_blank" rel="noopener">{g}</a>' if hit[-1]["u"] else f"<g>{g}</g>")
        out[mark:] = [_row(a, Y0 + RH * i + 2, RH - 4, "".join(out[mark:]), W)]
    out.append(f'<line x1="0" y1="{yb}" x2="{W}" y2="{yb}" stroke="var(--line-strong)" stroke-width="1.5"/>' + _t(6 if m else 16, yb + (24 if m else 40), "참조한 곳", 12 if m else 21, SUB))
    return _svg(W, yb + (36 if m else 60), out)


def fig_refs(d: dict) -> str:
    return f'<div class="rs-fig">{_both(_refs, d)}</div>'


def _srcs(groups) -> str:
    def one(s, u):
        return "<p>" + (f'<a href="{html.escape(u)}" target="_blank" rel="noopener">{html.escape(s)}</a>' if u else html.escape(s)) + "</p>"
    return "".join(f'<p style="margin-top:14px"><strong>{html.escape(g)}</strong></p>' + "".join(one(s, u) for s, u in rows) for g, rows in groups)


def _doc_sources(d: dict) -> list:
    return [(c["ko"], [(f'{r["ym"]}  {r["n"]}' + (f', {r["org"]}' if r["org"] else "") + (f' ({r["loc"]})' if r["loc"] else ""), r["u"])
                       for r in d["docs"] if r["c"] == c["id"]]) for c in d["countries"]]


def _ref_sources(d: dict) -> list:
    out = []
    for c in d["countries"]:
        seen = {(r["d"], r["u"]): None for r in d["refs"] if r["a"] == c["id"]}
        if seen:
            out.append((c["ko"], list(seen)))
    return out


def build(out: Path) -> list[dict]:
    if not SEED.is_file():
        return []
    d = load()
    (out / "research_security.json").write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    T = TEXT
    put = figure.write_csv
    nm = _name(d)
    csvs = {
        "1": put(out, "research_security_upstream", ["entity", "stage", "start", "measure", "source"], [[nm[r["c"]], STEP[r["k"]], r["ym"], r["n"], r["u"]] for r in d["stages"]]),
        "2-1": put(out, "research_security_alignment", ["entity", "norm", "document", "source"], [[nm[r["a"]], {"MOU": "대미", "EUN": "유럽 역내", "G7": "G7"}[r["b"]], r["d"], r["u"]] for r in d["refs"] if r["kind"] == "n"]),
        "2-2": put(out, "research_security_emulation", ["entity", "referenced", "document", "source"], [[nm[r["a"]], nm[r["b"]], r["d"], r["u"]] for r in d["refs"] if r["kind"] == "r"]),
        "3": put(out, "research_security_compare", ["entity", "type", *[n for _, _, n, _ in CRIT]], [[c["ko"], d["types"][c["type"]], *[c[a][p] for a, p, _, _ in CRIT]] for c in d["countries"]]),
    }
    draw = {"1": (fig_upstream, "각국 법령과 정부 문서"), "2-1": (fig_align, "각국 연구안보 문서, 기술번영합의"), "2-2": (fig_refs, "각국 연구안보 문서"), "3": (fig_matrix, "각국 연구안보 문서")}
    body = '<div class="wrap figures">' + "".join(
        figure.figure(f"fig-{k}", f"그림 {k}", T[k], fn(d), source=src, asof=d["as_of"], code="research_security", csv=csvs[k]) for k, (fn, src) in draw.items())
    crit = "".join("<p>" + html.escape(x) + "</p>" for x in T["기준"])
    st = [(c["ko"], [(f'{r["ym"]}  {STEP[r["k"]]}: {r["n"]}' + (f' ({r["alt"]})' if r["alt"] else ""), r["u"]) for r in d["stages"] if r["c"] == c["id"]]) for c in d["countries"]]
    st.append(("하류", [("Arms Control Association(1997), The Wassenaar Arrangement: 1996년 33개 참가국", "https://www.armscontrol.org/index%2Ephp/act/1997-01/arms-control-today/wassenaar-arrangement"),
                      ("Wassenaar Arrangement, Genesis: 통제 목록 1996.11 시행", "https://www.wassenaar.org/genesis-of-the-wassenaar-arrangement/"),
                      ("Council Regulation (EC) No 837/95: 이중용도 규정 3381/94를 1995.07.01부터 적용", "https://eur-lex.europa.eu/eli/reg/1995/837/oj")]))
    box = lambda name, inner: f'<details style="margin-top:10px"><summary>{name}</summary><div class="rs-src" style="margin-top:8px">{inner}</div></details>'
    body += ('<section class="rs-notes">' + box("기준", crit) + box("출처: 그림 1", _srcs(st)) + box("출처: 그림 2-1, 2-2", _srcs(_ref_sources(d))) + box("출처: 그림 3", _srcs(_doc_sources(d))) + "</section></div>"
             + '<script>document.querySelectorAll(".rs-r").forEach(function(e){e.addEventListener("click",function(v){if(!v.target.closest("a"))document.querySelectorAll(".rs-r").forEach(function(o){o.classList.toggle("on",o.dataset.c===e.dataset.c)})})});</script>')
    hero = f'<h1>{html.escape(T["제목"])}</h1>'
    print(f"[research_security_site] 국가 {len(d['countries'])}개, 정책 문서 {len(d['docs'])}건, 참조 {len(d['refs'])}건, 제도 시점 {len(d['stages'])}건")
    return [{"file": "research_security.html", "panel": "5", "title": "Research Security · SKL", "hero": hero, "head": "\n" + STYLE,
             "body": body, "current": "research_security.html", "asof": d["as_of"]}]
