"""패널 5 Research Security (researchsecurity.html): 연구안보의 논리와 국가 비교(2026-12-30 재구성).

그림 1. Upstream Extension of Economic Security. 한 단계의 통제가 남긴 경로를 앞 단계의 통제가 막는다. 자료 값을 그린 그림이 아니다.
그림 2. Alignment and Emulation. 같은 국가 배치에서 두 작용의 연결 모양을 견준다.
그림 3. Threat, Strategy, and Governance. 국가 10개 x 기준 6개.
색은 회색의 밝기와 미국의 파랑만 쓴다(값은 site.css 의 .paper). 움직이는 효과는 쓰지 않는다.
자료: data/seed/research_security/research_security_20261230.json. 논거, 판정 규칙, 한계는 문서/코드북_패널.md.
"""
from __future__ import annotations

import html
import json
import math
import re
from pathlib import Path

import figure

SEED = Path(__file__).resolve().parents[1] / "data" / "seed" / "research_security" / "research_security_20261230.json"
FONT = "'Pretendard Variable','Malgun Gothic','Noto Sans KR','Apple SD Gothic Neo',sans-serif"
INK, SUB, MUTE, GRID = "var(--title)", "var(--ink-2)", "var(--muted)", "var(--line)"
MARK = "var(--bloc-self)"
US = "var(--fig-us)"
# 기준: (축, 자리, 열 이름, 값 이름(0, 1))
CRIT = [("t", 0, "Economic security", ("Security-centred", "Economic security included")), ("t", 1, "Country-specific", ("Country-agnostic", "Country-specific")),
        ("s", 0, "Designated fields", ("All research", "Designated fields")), ("s", 1, "Restriction", ("Risk management", "Restriction")),
        ("g", 0, "Government decision", ("Institutional decision", "Government decision")), ("g", 1, "Mandatory", ("Non-binding", "Mandatory"))]
AXIS = {"t": "Threat", "s": "Strategy", "g": "Governance"}
SHORT = {"USA": "US", "GBR": "UK", "KOR": "S. Korea", "NLD": "NL"}   # 휴대폰 그림의 좁은 자리에 쓰는 이름
STEP = {"trd": "Strategic goods export controls", "inv": "Investment screening", "res": "Research security", "exp": "Emerging technology export controls"}

TEXT = {
    "제목": "Research Security",
    "1": "Upstream Extension of Economic Security",
    "2": "Alignment and Emulation",
    "3": "Threat, Strategy, and Governance",
    "기준": [
        "Figure 1. The diagram sets out a logic. The number and width of lines do not represent quantities. The numbers give the logical order in which controls extend.",
        "Figure 1. “Upstream extension” is a term coined for this project. The established concept closest to it is the securitisation of science, technology and innovation (OECD STI Outlook 2025).",
        "Figure 1. Actual starting dates broadly follow this order, with exceptions. Investment screening precedes research security in 7 of 10 cases, and in 5 under the alternative criteria.",
        "Figure 1. The United States had already set out the openness of research and the use of classification in NSDD-189 (1985).",
        "Figure 2. Alignment lines are links confirmed in a document or agreement. Dotted lines mark membership without a reference found in the documents. Emulation lines mark official documents that cite another country’s system as an example, and circle size is the number of entities citing it. Both are circumstantial and are not evidence of pressure or causation.",
        "Figure 2, Alignment. United States: the Technology Prosperity Deal contains a provision on research security cooperation. EU: an EU member state refers to EU norms. G7: a document refers to G7 norms. Agreements and references indicate alignment and do not directly measure pressure from the United States.",
        "Figure 2, Emulation. Only the documents examined are covered, so a missing line does not mean that no reference exists.",
        "Figure 3. Economic security: the definition or aim of research security includes economic security or economic interests. Country-specific: at least one of legislation, research security documents, national strategy or the intelligence services names a country. Restriction: funding or access is refused when set conditions are met. Government decision: the government or a funding agency decides individual cases. Mandatory: the measure is a statute or a condition of research funding.",
        "Figure 3. Types are assigned from the two strategy criteria. The coding is preliminary and has not yet been reviewed by a second coder. A hollow mark means that the coding changes under an alternative criterion.",
    ],
}

STYLE = """<style>
.rs-fig svg { display: block; width: 100%; height: auto; }
.rs-src p { margin: 0 0 8px; line-height: 1.7; }
.rs-notes { padding: 32px 0 60px; }
.rs-r { cursor: pointer; }
.rs-r .hl { opacity: 0; }
.rs-r.on .hl { opacity: 1; }
.rs-lg { display: flex; flex-wrap: wrap; gap: 4px 26px; margin: 0 0 14px; color: var(--ink-2); }
.rs-lg i { display: inline-block; width: 13px; height: 13px; margin-right: 9px; border-radius: 50%; vertical-align: -1px; }
.rs-lg i.sq { border-radius: 0; }
.rs-lg i.o { background: none; border: 2.5px solid var(--ink-2); }
.rs-w td { vertical-align: top; min-width: 200px; }
.rs-w td:first-child { min-width: 90px; }
.rs-net { display: grid; grid-template-columns: 1fr 1fr; gap: 20px 56px; }
.rs-net g[data-c] { cursor: pointer; }
.rs-net.pick [data-e] { opacity: .12; }
.rs-net.pick [data-e].on { opacity: 1; }
body:not(.ln) :is(.rs-lg, .rs-lg *) { font-size: 13pt !important; }
.rs-m { display: none; }
@media (max-width: 760px) {
  .rs-net { grid-template-columns: minmax(0, 1fr); }
  .rs-d { display: none; }
  .rs-m { display: block; max-width: 560px; }
  .rs-w, .rs-w tbody, .rs-w tr, .rs-w td { display: block; width: 100%; min-width: 0 !important; }
  .rs-w tr:first-child { display: none; }
  .rs-w tr { padding: 14px 0; border-bottom: 1px solid var(--line); }
  .rs-w td { padding: 4px 0 !important; border: 0 !important; white-space: normal; }
  .rs-w td:first-child { color: var(--title); font-weight: 600; }
  .rs-w td:nth-child(2)::before { content: "Threat: "; color: var(--muted); }
  .rs-w td:nth-child(3)::before { content: "Strategy: "; color: var(--muted); }
  .rs-w td:nth-child(4)::before { content: "Governance: "; color: var(--muted); }
}
</style>"""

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
            f'style="font-family:{FONT};letter-spacing:-.02em;background:var(--surface);max-width:100%;height:auto;display:block;border-radius:12px">' + inner + "</svg>")


def _name(d: dict) -> dict:
    return {c["id"]: c["name"] for c in d["countries"]}


def _row(cid: str, y: float, h: float, inner: str, W: int = 1500, x0: int = 0) -> str:
    """국가 한 줄. 누른 국가의 줄만 옅은 회색으로 표시한다."""
    return f'<g class="rs-r" data-c="{cid}"><rect class="hl" x="{x0}" y="{y}" width="{W - x0}" height="{h}" rx="8" fill="var(--surface-2)"/>{inner}</g>'


def _both(fn, d: dict) -> str:
    """넓은 화면용과 휴대폰용(폭 342) 그림을 함께 넣고 CSS 가 하나만 보인다."""
    return f'<div class="rs-d">{fn(d)}</div><div class="rs-m">{fn(d, True)}</div>'


def _rowname(cy, name, col=None, m=False) -> str:
    if m:
        return _t(6, cy + 5, name, 14, INK, "start", "600")
    return (f'<circle cx="24" cy="{cy}" r="8" fill="{col}"/>' if col else "") + _t(46 if col else 16, cy + 7, name, 23, INK, "start", "600")


def _logic(d: dict, m: bool = False) -> str:
    """앞단 이동의 논리. 연구에서 교역으로 갈수록 흩어진 가닥이 한 덩어리로 굳고, 그만큼 관문도 촘촘해진다.

    휴대폰용은 흐름을 세로로 세운다. u = 흐름 방향, v = 가로지르는 방향(+ 쪽이 상대국).
    """
    W, H = (342, 700) if m else (1400, 780)
    c0, L, us = (52, 700, (120, 350, 580)) if m else (235, 1400, (200, 680, 1110))   # 흐름의 중심, 길이, 단계의 위치
    gate, end, sp = (118, 284, .36) if m else (258, 440, 1)   # 관문과 상대국까지의 거리, 흐름의 폭 배율
    P = (lambda u, v: f"{c0 + v:.1f} {u:.1f}") if m else (lambda u, v: f"{u:.1f} {c0 + v:.1f}")
    N, out = 24, []
    mix = lambda a, b, t: a + (b - a) * t
    ease = lambda t: (lambda q: q * q * (3 - 2 * q))(min(max(t, 0), 1))

    def side(i: int, u: float) -> tuple:
        """가닥 i 의 (중심, 반폭). 상류 = 흩어진 24가닥, 중류 = 5묶음, 하류 = 한 덩어리."""
        t, k = (i + .5) / N * 2 - 1, i * 5 // N
        a = 118 * t + 9 * math.sin(u / L * 17 + i * 2.1)
        b = ((k + .5) / 5 * 2 - 1) * 58 + (i - (k + .5) * N / 5) * 2.6
        c = 30 * t
        p, q = ease((u / L - .14) / .3), ease((u / L - .51) / .24)
        return mix(mix(a, b, p), c, q) * sp, mix(mix(1.1, 1.5, p), 1.75, q) * (.62 if m else 1)

    gid, tip = ("rs-fm", 'x2="0" y2="1"') if m else ("rs-f", 'x2="1" y2="0"')
    shade = f'<linearGradient id="{gid}" x1="0" y1="0" {tip} gradientUnits="objectBoundingBox"><stop offset="0" stop-color="#a9aeb8"/><stop offset="1" stop-color="#4d525d"/></linearGradient>'
    out.append(f"<defs>{shade}</defs>")
    steps = [L * k / 70 for k in range(71)]
    for i in range(N):
        pts = [(u, *side(i, u)) for u in steps]
        out.append("<path d=\"M" + "L".join(P(u, v - w) for u, v, w in pts) + "L" + "L".join(P(u, v + w) for u, v, w in reversed(pts)) + f'Z" fill="url(#{gid})"/>')
    # 상대국으로 빠지는 경로와 관문
    names = [("3", "Research security", "Disclosure, risk assessment"), ("2", "Investment screening", "Case-by-case review"), ("1", "Export controls", "Control lists")]
    stage = [("Research", "Knowledge, talent"), ("Firms", "Equity, technology"), ("Trade", "Goods, equipment")]
    ways = [("strands", 11, 8.5, 1.8), ("bundles", 5, 15, 7), ("mass", 1, 0, 46)]
    passes = [lambda j: j % 4 != 1, lambda j: j in (1, 3), lambda j: False]
    inks = ["#a0a5af", "#808590", "#5f6470"]   # 갈라지는 자리의 띠 색과 같다
    for n, u in enumerate(us):
        _, cnt, gap, w = ways[n]
        k = .6 if m else 1
        v0 = side(N - 1, u)[0] - (2 if m else 4)
        if cnt == 1:   # 한 덩어리: 띠 안에서 시작해 이음매가 보이지 않는다
            out.append(f'<path d="M{P(u - 90 * k, v0 - 20 * k)}C{P(u - 20 * k, v0 - 20 * k)} {P(u, v0 + 6 * k)} {P(u, v0 + 70 * k)}L{P(u, gate)}" fill="none" stroke="{inks[n]}" stroke-width="{w * k:.1f}"/>')
        for j in range(cnt if cnt > 1 else 0):
            du = (j - (cnt - 1) / 2) * gap * k
            out.append(f'<path d="M{P(u + du * .5 - 70 * k, v0 - 6 * k)}C{P(u + du - 8 * k, v0)} {P(u + du, v0 + 20 * k)} {P(u + du, v0 + 62 * k)}L{P(u + du, gate)}" fill="none" stroke="{inks[n]}" stroke-width="{w * k:.1f}"/>')
            if passes[n](j):
                out.append(f'<path d="M{P(u + du, gate)}L{P(u + du, end)}" fill="none" stroke="{inks[n]}" stroke-width="{w * k * .8:.1f}" opacity=".5"/>')
        half = 62 * k
        dash = ("2 7" if m else "3 11", "15 6" if m else "25 9", "")[n]
        out.append(f'<path d="M{P(u - half, gate)}L{P(u + half, gate)}" stroke="{INK}" stroke-width="{4 if m else 6}"' + (f' stroke-dasharray="{dash}"' if dash else "") + ' fill="none"/>')
        no, g, how = names[n]
        a, b = stage[n]
        if m:
            out.append(_t(178, u - 62, a, 19, INK) + _t(178, u - 44, b, 13, SUB))
            out.append(_t(178, u + 58, f"{no}  {g}", 14, INK) + _t(178, u + 76, how, 12, SUB))
        else:
            out.append(_t(u, 42, a, 34, INK, "middle") + _t(u, 76, b, 24, SUB, "middle"))
            out.append(_t(u + 82, c0 + gate - 2, f"{no}  {g}", 25, INK) + _t(u + 82, c0 + gate + 32, how, 24, SUB))
    # 막힌 뒤 앞 단계에 남는 경로
    for a, b, label in ((2, 1, ("Minority stakes, joint", "ventures, early-stage firms")), (1, 0, ("Joint research, talent, funding",))):
        k = .6 if m else 1
        ua, ub = us[a] - 74 * k, us[b] + 74 * k
        if m:
            va, vb, vm = gate - 6, gate - 6, gate - 30
            out.append(f'<path d="M{P(ua, va)}C{P(ua - 40, vm)} {P(ub + 60, vm)} {P(ub + 4, vb)}" fill="none" stroke="{INK}" stroke-width="1.4" stroke-dasharray="5 4"/>')
            out.append(f'<path d="M{P(ub + 11, vb - 7)}L{P(ub + 3, vb)}L{P(ub + 13, vb + 2)}" fill="none" stroke="{INK}" stroke-width="1.4"/>')
            out += [_t(178, (ua + ub) / 2 + 6 + 15 * i, s, 12, INK) for i, s in enumerate(label)]
        else:
            va, vm = gate - 22, gate - 122
            out.append(f'<path d="M{P(ua, va)}C{P(ua - 50, vm)} {P(ub + 90, vm)} {P(ub, va - 6)}" fill="none" stroke="{INK}" stroke-width="2" stroke-dasharray="7 6"/>')
            out.append(f'<path d="M{P(ub + 17, va - 16)}L{P(ub - 1, va - 5)}L{P(ub + 4, va - 25)}" fill="none" stroke="{INK}" stroke-width="2"/>')
            out += [_t((ua + ub) / 2, c0 + gate - 112 - 28 * (len(label) - 1 - i), s, 23, INK, "middle") for i, s in enumerate(label)]
    if m:
        out.append(f'<path d="M{P(30, end)}L{P(L - 30, end)}" stroke="{SUB}" stroke-width="1.2"/>' + _t(W - 2, 18, "Foreign counterpart", 13, INK, "end"))
    else:
        out.append(f'<path d="M{P(60, end)}L{P(L - 60, end)}" stroke="{SUB}" stroke-width="1.5"/>' + _t(L / 2, c0 + end + 42, "Foreign counterpart", 25, INK, "middle"))
    return _svg(W, H, out).replace("<svg ", '<svg role="img" aria-label="Controls extend upstream from export controls to investment screening and research security" ', 1)


def fig_logic(d: dict) -> str:
    return f'<div class="rs-fig">{_both(_logic, d)}</div>'


SPOT = {"USA": (150, 100), "EU": (478, 108), "CAN": (48, 226), "GBR": (318, 176), "JPN": (74, 372), "KOR": (196, 452), "AUS": (350, 470), "DEU": (574, 236), "NLD": (440, 316), "FRA": (560, 388)}


def _net(d: dict, kind: str) -> str:
    """kind n = 동조화(규범과 합의를 매개로 한 연결), r = 모방(타국 제도 참조)."""
    nm, W, H = _name(d), 620, 530
    pos = SPOT | {"G7": (262, 306)}
    ids, out = [c["id"] for c in d["countries"]], []
    if kind == "n":
        hub = {"MOU": "USA", "EUN": "EU", "G7": "G7"}
        links = [(r["a"], hub[r["b"]], r["d"], True) for r in d["refs"] if r["kind"] == "n"] + [("FRA", "EU", "member, no reference found in documents", False), ("FRA", "G7", "member, no reference found in documents", False), ("USA", "G7", "member, no reference found in documents", False)]
        size = {"USA": 24, "EU": 24, "G7": 24}
    else:
        docs: dict = {}
        for r in d["refs"]:
            if r["kind"] == "r":
                docs.setdefault((r["a"], r["b"]), []).append(r["d"])
        links = [(a, b, ", ".join(dict.fromkeys(v)), True) for (a, b), v in docs.items()]
        size = {b: 8 + 4 * sum(1 for _, q, _, _ in links if q == b) for b in ids}
    rad = lambda c: size.get(c, 8)
    for a, b, doc, ok in links:
        (x0, y0), (x1, y1) = pos[a], pos[b]
        L = math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        us = b == "USA"
        col, w = (US if us else "var(--mark)"), (5 if kind == "n" else 2.2)
        bend = 0 if kind == "n" else 34
        mx, my = (x0 + x1) / 2 - uy * bend, (y0 + y1) / 2 + ux * bend
        dx, dy = x1 - mx, y1 - my
        q = math.hypot(dx, dy)
        ex, ey = x1 - dx / q * (rad(b) + 5), y1 - dy / q * (rad(b) + 5)
        g = f'<path d="M{x0} {y0}Q{mx:.1f} {my:.1f} {ex:.1f} {ey:.1f}" fill="none" stroke="{col}" stroke-width="{w}"' + ("" if ok else ' stroke-dasharray="4 7"') + "/>"
        if kind == "r":
            hx, hy = dx / q, dy / q
            g += f'<path d="M{ex + 3 * hx:.1f} {ey + 3 * hy:.1f}L{ex - 9 * hx - 5 * hy:.1f} {ey - 9 * hy + 5 * hx:.1f}L{ex - 9 * hx + 5 * hy:.1f} {ey - 9 * hy - 5 * hx:.1f}Z" fill="{col}"/>'
        out.append(f'<g data-e="{a} {b}">{g}<title>{html.escape(f"{nm.get(a, a)}, {nm.get(b, b)}: {doc}")}</title></g>')
    for c in ids + (["G7"] if kind == "n" else []):
        (x, y), q = pos[c], rad(c)
        ty = y + q + 26 if c in ({"KOR", "JPN", "AUS"} if kind == "n" else {"KOR", "JPN", "AUS", "NLD"}) else y - q - 10   # 화살표가 위로 들어오는 나라는 이름을 아래에 적는다
        fill = US if c == "USA" else "var(--bloc-self)"
        out.append(f'<g data-c="{c}"><circle cx="{x}" cy="{y}" r="{q + 10}" fill="transparent"/><circle cx="{x}" cy="{y}" r="{q}" fill="{fill}" stroke="var(--bg)" stroke-width="3"/>'
                   + f'<text x="{x}" y="{ty}" font-size="22" fill="{INK}" text-anchor="middle" stroke="var(--bg)" stroke-width="6" paint-order="stroke">{nm.get(c, c)}</text></g>')
    label = {"n": ("Alignment", "agreements and references to norms"), "r": ("Emulation", "references to other countries’ systems")}[kind]
    return _svg(W, H, [_t(2, 24, label[0], 27, INK), _t(136, 24, label[1], 21, SUB)] + out)


def fig_net(d: dict) -> str:
    js = ('(function(){var n=document.querySelector(".rs-net");function set(c){n.classList.toggle("pick",!!c);n.querySelectorAll("[data-e]").forEach(function(e){e.classList.toggle("on",!!c&&e.dataset.e.split(" ").indexOf(c)>=0)})}'
          'n.addEventListener("pointerover",function(e){var g=e.target.closest("[data-c]");set(g&&g.dataset.c)});n.addEventListener("pointerleave",function(){set()})})();')
    return f'<div class="rs-fig rs-net">{_net(d, "n")}{_net(d, "r")}</div><script>{js}</script>'


def _matrix(d: dict, m: bool = False) -> str:
    """행 = 국가(유형별), 열 = 기준 6개. 맨 아래 = 해당 국가 수. 휴대폰은 유형 이름을 묶음 위에 둔다."""
    W, X0, CW, Y0, RH, GAP = (342, 74, 43, 142, 38, 14) if m else (1500, 420, 168, 132, 54, 16)
    BW, BH, SW = (15, 9, 1.6) if m else (48, 14, 2.5)
    cs = d["countries"]
    xc = lambda j: X0 + CW * (j + .5) + (j // 2) * (5 if m else 18)
    out = []
    for i, k in enumerate("tsg"):
        a, b = xc(2 * i) - CW / 2 + (3 if m else 8), xc(2 * i + 1) + CW / 2 - (3 if m else 8)
        out.append(_t((a + b) / 2, 14 if m else 28, AXIS[k], 14 if m else 25, INK, "middle", "600") + f'<line x1="{a}" y1="{24 if m else 44}" x2="{b}" y2="{24 if m else 44}" stroke="var(--line-strong)" stroke-width="1.5"/>')
    for j, (_, _, n, _) in enumerate(CRIT):
        if m:
            out.append(f'<g transform="translate({xc(j) + 4:.1f} 133) rotate(-90)">' + _t(0, 0, n, 11.5, SUB) + "</g>")
        else:
            w = n.split(" ")
            out += [_t(xc(j), (92 if len(w) == 1 else 78) + 27 * i, x, 22, SUB, "middle") for i, x in enumerate(w)]
    y = Y0
    for k, tn in d["types"].items():
        grp = [c for c in cs if c["type"] == k]
        h = RH * len(grp)
        out.append(f'<line x1="0" y1="{y - GAP / 2}" x2="{W}" y2="{y - GAP / 2}" stroke="{GRID}" stroke-width="1.5"/>')
        if m:
            out.append(_t(0, y + 16, tn, 13, SUB))
            y += 24
        else:
            out.append(f'<rect x="4" y="{y + 6}" width="6" height="{h - 12}" rx="3" fill="var(--line-strong)"/>' + "".join(_t(24, y + 24 + 25 * i, x, 21, SUB) for i, x in enumerate(tn.split(" ", 1))))
        for c in grp:
            cy = y + RH / 2
            mark = len(out)
            out.append(_rowname(cy, SHORT.get(c["id"], c["name"]), m=True) if m else _t(215, cy + 7, c["name"], 23, INK, "start", "600"))
            for j, (ax, p, _, vals) in enumerate(CRIT):
                v, alt = c[ax][p], c["altp"].get(ax) == p
                col = MARK
                mk = (f'<rect x="{xc(j) - BW}" y="{cy - BH}" width="{BW * 2}" height="{BH * 2}" rx="{4 if m else 6}" fill="{col if v and not alt else "none"}" stroke="{col}" stroke-width="{SW if v or alt else 0}"'
                     + (' stroke-dasharray="' + ("3 3" if m else "5 5") + '"' if alt and not v else "") + '/>') if v or alt else f'<line x1="{xc(j) - (5 if m else 9)}" y1="{cy}" x2="{xc(j) + (5 if m else 9)}" y2="{cy}" stroke="{MUTE}" stroke-width="2"/>'
                tip = html.escape(f'{c["name"]}, {vals[v]}: {c["why"][ax]}' + (f' ({c["alt"][ax]})' if alt else ""))
                out.append(f'<g><rect x="{xc(j) - CW / 2}" y="{y}" width="{CW}" height="{RH}" fill="transparent"/>{mk}<title>{tip}</title></g>')
            out[mark:] = [_row(c["id"], y + 2, RH - 4, "".join(out[mark:]), W, 0 if m else 190)]
            y += RH
        y += GAP
    out.append(f'<line x1="0" y1="{y - GAP / 2}" x2="{W}" y2="{y - GAP / 2}" stroke="var(--line-strong)" stroke-width="1.5"/>' + (_t(6, y + 22, "Total", 12, SUB) if m else _t(24, y + 35, "Number of cases", 21, SUB)))
    for j, (ax, p, _, _) in enumerate(CRIT):
        out.append(_t(xc(j), y + (22 if m else 36), f"{sum(c[ax][p] for c in cs)}/{len(cs)}", 13 if m else 25, INK, "middle", "600"))
    return _svg(W, int(y + (34 if m else 60)), out)


def fig_matrix(d: dict) -> str:
    cs = d["countries"]
    lg = ('<div class="rs-lg"><span><i class="sq" style="background:var(--ink-2)"></i>Yes</span><span><i class="sq o"></i>Yes, depends on criterion</span>'
          '<span><i class="sq o" style="border-style:dashed"></i>No, depends on criterion</span></div>')
    rows = "".join("<tr><td>" + c["name"] + "</td>" + "".join("<td>" + html.escape(c["why"][a]) + (". Alternative criterion: " + html.escape(c["alt"][a]) if a in c["alt"] else "") + "</td>" for a in "tsg") + "</tr>" for c in cs)
    return (f'<div class="rs-fig">{lg}{_both(_matrix, d)}</div>'
            f'<details style="margin-top:14px"><summary>Basis for coding</summary><div class="tablebox"><table class="rs-w"><tr><th>Case</th><th>Threat</th><th>Strategy</th><th>Governance</th></tr>{rows}</table></div></details>')


def _srcs(groups) -> str:
    def one(s, u):
        return "<p>" + (f'<a href="{html.escape(u)}" target="_blank" rel="noopener">{html.escape(s)}</a>' if u else html.escape(s)) + "</p>"
    return "".join(f'<p style="margin-top:14px"><strong>{html.escape(g)}</strong></p>' + "".join(one(s, u) for s, u in rows) for g, rows in groups)


def _doc_sources(d: dict) -> list:
    return [(c["name"], [(f'{r["ym"]}  {r["n"]}' + (f', {r["org"]}' if r["org"] else "") + (f' ({r["loc"]})' if r["loc"] else ""), r["u"])
                       for r in d["docs"] if r["c"] == c["id"]]) for c in d["countries"]]


def _ref_sources(d: dict) -> list:
    out = []
    for c in d["countries"]:
        seen = {(r["d"], r["u"]): None for r in d["refs"] if r["a"] == c["id"]}
        if seen:
            out.append((c["name"], list(seen)))
    return out


def build(out: Path) -> list[dict]:
    if not SEED.is_file():
        return []
    d = load()
    (out / "researchsecurity.json").write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    T = TEXT
    put = figure.write_csv
    nm = _name(d)
    kinds = {"MOU": "Alignment: Technology Prosperity Deal with the United States", "EUN": "Alignment: EU norms", "G7": "Alignment: G7 norms"}
    csvs = {
        "1": "",
        "2": put(out, "researchsecurity_network", ["entity", "relation", "target", "document", "source"],
                 [[nm[r["a"]], kinds[r["b"]] if r["kind"] == "n" else "Emulation: reference to another system", {"MOU": "United States", "EUN": "EU", "G7": "G7"}[r["b"]] if r["kind"] == "n" else nm[r["b"]], r["d"], r["u"]] for r in d["refs"]]),
        "3": put(out, "researchsecurity_compare", ["entity", "type", *[n for _, _, n, _ in CRIT]], [[c["name"], d["types"][c["type"]], *[c[a][p] for a, p, _, _ in CRIT]] for c in d["countries"]]),
    }
    draw = {"1": (fig_logic, "Author’s diagram based on DIUx (2018), JASON (2019) and NSDD-189 (1985)"), "2": (fig_net, "National and EU research security documents, Technology Prosperity Deals"), "3": (fig_matrix, "National and EU research security documents")}
    body = '<div class="wrap figures">' + "".join(
        figure.figure(f"figure{k}", f"Figure {k}", T[k], fn(d), source=src, asof=d["as_of"], code="researchsecurity", csv=csvs[k], paper=True) for k, (fn, src) in draw.items())
    crit = "".join("<p>" + html.escape(x) + "</p>" for x in T["기준"])
    st = [(c["name"], [(f'{r["ym"]}  {STEP[r["k"]]}: {r["n"]}' + (f' ({r["alt"]})' if r["alt"] else ""), r["u"]) for r in d["stages"] if r["c"] == c["id"]]) for c in d["countries"]]
    lit = [("Literature", [("DIUx (2018), China's Technology Transfer Strategy, pp. 23–24: investment screening does not cover joint ventures and minority stakes without control, and export controls focus on items and were not designed for early-stage technology or investment", "https://web.archive.org/web/20191121130407/https://www.k-state.edu/research/faculty/fso/documents/diux-study.pdf"),
                    ("JASON (2019), Fundamental Research Security, pp. 31–36: fundamental research is difficult to control by field, so the response is disclosure and risk assessment", "https://mitre.org/sites/default/files/2021-11/JASON-Fundamental-Research-Security-Dec-2019.pdf"),
                    ("NSDD-189 (1985): fundamental research remains open, and classification applies where control is necessary", "https://irp.fas.org/offdocs/nsdd/nsdd-189.htm"),
                    ("Dobbin, Simmons and Garrett (2007), The Global Diffusion of Public Policies, Annual Review of Sociology 33: 449–472: four mechanisms of policy diffusion (social construction, coercion, competition, learning)", "https://www.annualreviews.org/doi/10.1146/annurev.soc.33.090106.142507")])]
    box = lambda name, inner: f'<details style="margin-top:10px"><summary>{name}</summary><div class="rs-src" style="margin-top:8px">{inner}</div></details>'
    body += ('<section class="rs-notes">' + box("Coding criteria", crit) + box("Figure 1 literature", _srcs(lit)) + box("Figure 1 reference: starting dates", _srcs(st)) + box("Figure 2 sources", _srcs(_ref_sources(d))) + box("Figure 3 sources", _srcs(_doc_sources(d))) + "</section></div>"
             + '<script>document.querySelectorAll(".rs-r").forEach(function(e){e.addEventListener("click",function(v){if(!v.target.closest("a"))document.querySelectorAll(".rs-r").forEach(function(o){o.classList.toggle("on",o.dataset.c===e.dataset.c)})})});</script>')
    hero = f'<h1>{html.escape(T["제목"])}</h1>'
    print(f"[research_security_site] 국가 {len(d['countries'])}개, 정책 문서 {len(d['docs'])}건, 참조 {len(d['refs'])}건, 제도 시점 {len(d['stages'])}건")
    return [{"file": "researchsecurity.html", "panel": "5", "title": "Research Security · SKL", "hero": hero, "head": "\n" + STYLE,
             "body": body, "current": "researchsecurity.html", "asof": d["as_of"]}]
