"""패널 5 Research Security (research_security.html): 연구안보의 논리와 국가 비교(2026-12-30 재구성).

그림 1. 앞단 이동의 논리. 한 단계의 통제가 남긴 경로를 앞 단계의 통제가 막는다. 자료 값을 그린 그림이 아니다.
그림 2. 동조화와 모방. 같은 국가 배치에서 두 작용의 연결 모양을 견준다.
그림 3. 국가 비교(위협, 전략, 거버넌스). 국가 10개 x 기준 6개.
색은 회색의 밝기와 미국의 파랑만 쓴다. 움직이는 효과는 쓰지 않는다.
자료: data/seed/research_security/research_security_20261229.json. 논거, 판정 규칙, 한계는 문서/코드북_패널.md.
"""
from __future__ import annotations

import html
import json
import math
import re
from pathlib import Path

import figure

SEED = Path(__file__).resolve().parents[1] / "data" / "seed" / "research_security" / "research_security_20261229.json"
FONT = "'Pretendard Variable','Malgun Gothic','Noto Sans KR','Apple SD Gothic Neo',sans-serif"
INK, SUB, MUTE, GRID = "var(--title)", "var(--ink-2)", "var(--muted)", "var(--line)"
MARK = "#ece4dc"
US = "#8fd0ff"
# 기준: (축, 자리, 열 이름, 값 이름(0, 1))
CRIT = [("t", 0, "경제안보 포함", ("안보 중심", "경제안보 포함")), ("t", 1, "특정국 지목", ("비지목", "특정국 지목")),
        ("s", 0, "지정 분야 한정", ("연구 전반", "지정 분야")), ("s", 1, "제한", ("위험관리", "제한")),
        ("g", 0, "정부 판단", ("연구기관 판단", "정부 판단")), ("g", 1, "의무", ("권고", "의무"))]
AXIS = {"t": "위협", "s": "전략", "g": "거버넌스"}
STEP = {"trd": "전략물자 수출통제", "inv": "투자 심사", "res": "연구안보", "exp": "신흥기술 수출통제"}

TEXT = {
    "제목": "Research Security",
    "1": "앞단 이동의 논리",
    "2": "동조화와 모방",
    "3": "위협, 전략, 거버넌스 비교",
    "주장": {
        "1": "통제는 그 단계에서 식별할 수 있는 대상만 막는다. 막히지 않은 이전 경로가 앞 단계에 남고, 통제도 그 경로를 따라 앞으로 옮겨 간다.",
        "2": "연구 단계에는 합의된 식별 기준이 없다. 상대의 요구가 있으면 그 기준에 맞추고, 없으면 먼저 만든 나라의 제도를 참고한다는 가설이다.",
        "3": "무엇이 위험한지 미리 정하기 어려우므로, 누가 판단하고 어디까지 제한하는지에서 나라가 갈린다.",
    },
    "기준": [
        "Figure 1. 논리를 그린 도식이며 선의 수와 굵기는 양을 뜻하지 않는다. 번호는 통제가 옮겨 가는 논리적 순서다.",
        "Figure 1. 실제 시작 시점은 이 순서와 대체로 맞지만 모두 맞지는 않는다. 투자 심사가 연구안보보다 앞선 곳은 10곳 중 7곳이고, 기준을 바꾸면 5곳이다.",
        "Figure 1. 반례: 미국은 1985년 NSDD-189에서 이미 연구의 개방과 기밀 지정을 다뤘다. 앞단 이동은 연구 통제의 첫 등장이 아닌 경제안보 논리의 확장을 가리킨다.",
        "Figure 2. 동조화의 선은 문서나 합의로 확인한 연결이고, 점선은 회원이지만 문서에서 언급을 찾지 못한 경우다. 모방의 선은 공식 문서가 다른 나라의 제도를 사례로 든 경우이며 원의 크기는 참조한 곳의 수다. 둘 다 정황이며 압박이나 인과의 증거가 아니다.",
        "Figure 3. 경제안보 포함은 연구안보의 정의나 목적에 경제안보나 경제적 이익이 있는 경우다. 특정국 지목은 법률, 연구안보 문서, 국가전략, 정보기관 가운데 하나라도 국가를 지목한 경우다. 제한은 정해진 조건에 걸리면 자금이나 접근을 거부하는 경우다. 정부 판단은 개별 사안을 정부나 연구비 기관이 판단하는 경우, 의무는 법률이나 연구비 조건인 경우다.",
        "Figure 3. 유형은 전략의 두 기준으로 나눈다. 판정은 예비이며 두 번째 판정자의 검토 전이다. 속 빈 표시는 기준을 바꾸면 판정이 달라지는 경우다.",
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
.rs-lg { display: flex; flex-wrap: wrap; gap: 4px 26px; margin: 0 0 14px; color: var(--ink-2); }
.rs-lg i { display: inline-block; width: 13px; height: 13px; margin-right: 9px; border-radius: 50%; vertical-align: -1px; }
.rs-lg i.sq { border-radius: 0; }
.rs-lg i.o { background: none; border: 2.5px solid var(--ink-2); }
.rs-w td { vertical-align: top; min-width: 200px; }
.rs-w td:first-child { min-width: 90px; }
.rs-claim { max-width: 900px; margin: 0 0 34px; line-height: 1.75; color: var(--ink); word-break: keep-all; }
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
  .rs-w td:nth-child(2)::before { content: "위협: "; color: var(--muted); }
  .rs-w td:nth-child(3)::before { content: "전략: "; color: var(--muted); }
  .rs-w td:nth-child(4)::before { content: "거버넌스: "; color: var(--muted); }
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


def _logic(d: dict, m: bool = False) -> str:
    """앞단 이동의 논리. 연구에서 교역으로 갈수록 흩어진 가닥이 한 덩어리로 굳고, 그만큼 관문도 촘촘해진다.

    휴대폰용은 흐름을 세로로 세운다. u = 흐름 방향, v = 가로지르는 방향(+ 쪽이 상대국).
    """
    W, H = (342, 700) if m else (1400, 780)
    c0, L, us = (52, 700, (120, 350, 580)) if m else (235, 1400, (210, 690, 1170))   # 흐름의 중심, 길이, 단계의 위치
    gate, end, sp = (118, 268, .36) if m else (258, 440, 1)   # 관문과 상대국까지의 거리, 흐름의 폭 배율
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
        p, q = ease((u / L - .16) / .3), ease((u / L - .55) / .24)
        return mix(mix(a, b, p), c, q) * sp, mix(mix(1.1, 1.5, p), 1.75, q) * (.62 if m else 1)

    gid, tip = ("rs-fm", 'x2="0" y2="1"') if m else ("rs-f", 'x2="1" y2="0"')
    shade = f'<linearGradient id="{gid}" x1="0" y1="0" {tip} gradientUnits="objectBoundingBox"><stop offset="0" stop-color="#fbf3e4"/><stop offset="1" stop-color="#949cec"/></linearGradient>'
    out.append(f"<defs>{shade}</defs>")
    steps = [L * k / 70 for k in range(71)]
    for i in range(N):
        pts = [(u, *side(i, u)) for u in steps]
        out.append("<path d=\"M" + "L".join(P(u, v - w) for u, v, w in pts) + "L" + "L".join(P(u, v + w) for u, v, w in reversed(pts)) + f'Z" fill="url(#{gid})"/>')
    # 상대국으로 빠지는 경로와 관문
    names = [("3", "연구안보", "공개 의무, 위험 평가"), ("2", "투자 심사", "거래별 심사"), ("1", "수출통제", "품목 목록")]
    stage = [("연구", "지식, 인력"), ("기업", "지분, 기술"), ("교역", "물자, 장비")]
    ways = [("흩어진 가닥", 11, 8.5, 1.8), ("묶음", 5, 15, 7), ("덩어리", 1, 0, 46)]
    passes = [lambda j: j % 4 != 1, lambda j: j in (1, 3), lambda j: False]
    inks = ["#fbf3e4", "#e0dae2", "#aab0ee"]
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
        out.append(f'<path d="M{P(u - half, gate)}L{P(u + half, gate)}" stroke="#fbf3e4" stroke-width="{4 if m else 6}"' + (f' stroke-dasharray="{dash}"' if dash else "") + ' fill="none"/>')
        no, g, how = names[n]
        a, b = stage[n]
        if m:
            out.append(_t(186, u - 50, a, 20, INK) + _t(230, u - 50, b, 13, SUB))
            out.append(_t(186, u + 58, f"{no}  {g}", 16, INK) + _t(186, u + 77, how, 13, SUB))
        else:
            out.append(_t(u, 42, a, 34, INK, "middle") + _t(u, 74, b, 21, SUB, "middle"))
            out.append(_t(u + 82, c0 + gate - 2, f"{no}  {g}", 25, INK) + _t(u + 82, c0 + gate + 30, how, 21, SUB))
    # 막힌 뒤 앞 단계에 남는 경로
    for a, b, label in ((2, 1, "소수 지분, 합작, 초기 기업"), (1, 0, "공동연구, 인력, 자금")):
        k = .6 if m else 1
        ua, ub = us[a] - 74 * k, us[b] + 74 * k
        if m:
            va, vb, vm = gate - 6, gate - 6, gate - 30
            out.append(f'<path d="M{P(ua, va)}C{P(ua - 40, vm)} {P(ub + 60, vm)} {P(ub + 4, vb)}" fill="none" stroke="#fbf3e4" stroke-width="1.4" stroke-dasharray="5 4"/>')
            out.append(f'<path d="M{P(ub + 11, vb - 7)}L{P(ub + 3, vb)}L{P(ub + 13, vb + 2)}" fill="none" stroke="#fbf3e4" stroke-width="1.4"/>')
            out.append(_t(186, (ua + ub) / 2 + 12, label.replace(", 초기 기업", ""), 13, INK))
        else:
            va, vm = gate - 22, gate - 122
            out.append(f'<path d="M{P(ua, va)}C{P(ua - 50, vm)} {P(ub + 90, vm)} {P(ub, va - 6)}" fill="none" stroke="#fbf3e4" stroke-width="2" stroke-dasharray="7 6"/>')
            out.append(f'<path d="M{P(ub + 17, va - 16)}L{P(ub - 1, va - 5)}L{P(ub + 4, va - 25)}" fill="none" stroke="#fbf3e4" stroke-width="2"/>')
            out.append(_t((ua + ub) / 2, c0 + gate - 112, label, 21, INK, "middle"))
    if m:
        out.append(f'<path d="M{P(30, end)}L{P(L - 30, end)}" stroke="{SUB}" stroke-width="1.2"/>' + _t(W - 2, 18, "상대국", 14, INK, "end"))
    else:
        out.append(f'<path d="M{P(60, end)}L{P(L - 60, end)}" stroke="{SUB}" stroke-width="1.5"/>' + _t(L / 2, c0 + end + 42, "상대국", 25, INK, "middle"))
    return _svg(W, H, out).replace("<svg ", '<svg role="img" aria-label="수출통제, 투자 심사, 연구안보로 통제가 앞 단계로 옮겨 가는 논리" ', 1)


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
        links = [(r["a"], hub[r["b"]], r["d"], True) for r in d["refs"] if r["kind"] == "n"] + [("FRA", "EU", "회원, 문서 언급 미확인", False), ("FRA", "G7", "회원, 문서 언급 미확인", False), ("USA", "G7", "회원, 문서 언급 미확인", False)]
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
        col, w = (US if us else "#ccc9ec"), (5 if kind == "n" else 2.2)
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
        fill = US if c == "USA" else "#fbf3e4"
        out.append(f'<g data-c="{c}"><circle cx="{x}" cy="{y}" r="{q + 10}" fill="transparent"/><circle cx="{x}" cy="{y}" r="{q}" fill="{fill}" stroke="var(--bg)" stroke-width="3"/>'
                   + f'<text x="{x}" y="{y - q - 10}" font-size="22" fill="{INK}" text-anchor="middle" stroke="var(--bg)" stroke-width="6" paint-order="stroke">{nm.get(c, c)}</text></g>')
    label = {"n": ("동조화", "합의와 규범에 맞춤"), "r": ("모방", "먼저 만든 제도를 참고")}[kind]
    return _svg(W, H, [_t(0, 24, label[0], 27, INK), _t(94 if kind == "n" else 66, 24, label[1], 20, SUB)] + out)


def fig_net(d: dict) -> str:
    js = ('(function(){var n=document.querySelector(".rs-net");function set(c){n.classList.toggle("pick",!!c);n.querySelectorAll("[data-e]").forEach(function(e){e.classList.toggle("on",!!c&&e.dataset.e.split(" ").indexOf(c)>=0)})}'
          'n.addEventListener("pointerover",function(e){var g=e.target.closest("[data-c]");set(g&&g.dataset.c)});n.addEventListener("pointerleave",function(){set()})})();')
    return f'<div class="rs-fig rs-net">{_net(d, "n")}{_net(d, "r")}</div><script>{js}</script>'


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
    kinds = {"MOU": "동조화: 대미 기술번영합의", "EUN": "동조화: EU 규범", "G7": "동조화: G7 규범"}
    csvs = {
        "1": "",
        "2": put(out, "research_security_network", ["entity", "relation", "target", "document", "source"],
                 [[nm[r["a"]], kinds[r["b"]] if r["kind"] == "n" else "모방: 제도 참조", {"MOU": "미국", "EUN": "EU", "G7": "G7"}[r["b"]] if r["kind"] == "n" else nm[r["b"]], r["d"], r["u"]] for r in d["refs"]]),
        "3": put(out, "research_security_compare", ["entity", "type", *[n for _, _, n, _ in CRIT]], [[c["ko"], d["types"][c["type"]], *[c[a][p] for a, p, _, _ in CRIT]] for c in d["countries"]]),
    }
    draw = {"1": (fig_logic, "DIUx(2018), JASON(2019), NSDD-189(1985)를 바탕으로 작성"), "2": (fig_net, "각국 연구안보 문서, 기술번영합의"), "3": (fig_matrix, "각국 연구안보 문서")}
    body = '<div class="wrap figures">' + "".join(
        figure.figure(f"fig-{k}", f"그림 {k}", T[k], f'<p class="rs-claim">{html.escape(T["주장"][k])}</p>{fn(d)}', source=src, asof=d["as_of"], code="research_security", csv=csvs[k]) for k, (fn, src) in draw.items())
    crit = "".join("<p>" + html.escape(x) + "</p>" for x in T["기준"])
    st = [(c["ko"], [(f'{r["ym"]}  {STEP[r["k"]]}: {r["n"]}' + (f' ({r["alt"]})' if r["alt"] else ""), r["u"]) for r in d["stages"] if r["c"] == c["id"]]) for c in d["countries"]]
    lit = [("논거", [("DIUx(2018), China's Technology Transfer Strategy, 23~24쪽: 투자 심사는 지배 지분이 없는 합작과 소수 지분을 다루지 못하고, 수출통제는 품목 중심이라 초기 기술과 투자를 다루도록 만든 제도가 아님", "https://www.k-state.edu/research/faculty/fso/documents/diux-study.pdf"),
                    ("JASON(2019), Fundamental Research Security, 31~36쪽: 기초연구는 분야를 나누어 통제하기 어려우므로 공개와 위험 평가로 대응", "https://mitre.org/sites/default/files/2021-11/JASON-Fundamental-Research-Security-Dec-2019.pdf"),
                    ("NSDD-189(1985): 기초연구는 개방하고 통제가 필요하면 기밀로 지정", "https://irp.fas.org/offdocs/nsdd/nsdd-189.htm"),
                    ("Dobbin, Simmons and Garrett(2007), The Global Diffusion of Public Policies, Annual Review of Sociology 33: 449-472: 정책 확산의 네 경로(사회적 구성, 강압, 경쟁, 학습)", "https://www.annualreviews.org/doi/10.1146/annurev.soc.33.090106.142507")])]
    box = lambda name, inner: f'<details style="margin-top:10px"><summary>{name}</summary><div class="rs-src" style="margin-top:8px">{inner}</div></details>'
    body += ('<section class="rs-notes">' + box("기준", crit) + box("Figure 1 논거", _srcs(lit)) + box("Figure 1 참고: 제도 시작 시점", _srcs(st)) + box("Figure 2 출처", _srcs(_ref_sources(d))) + box("Figure 3 출처", _srcs(_doc_sources(d))) + "</section></div>"
             + '<script>document.querySelectorAll(".rs-r").forEach(function(e){e.addEventListener("click",function(v){if(!v.target.closest("a"))document.querySelectorAll(".rs-r").forEach(function(o){o.classList.toggle("on",o.dataset.c===e.dataset.c)})})});</script>')
    hero = f'<h1>{html.escape(T["제목"])}</h1>'
    print(f"[research_security_site] 국가 {len(d['countries'])}개, 정책 문서 {len(d['docs'])}건, 참조 {len(d['refs'])}건, 제도 시점 {len(d['stages'])}건")
    return [{"file": "research_security.html", "panel": "5", "title": "Research Security · SKL", "hero": hero, "head": "\n" + STYLE,
             "body": body, "current": "research_security.html", "asof": d["as_of"]}]
