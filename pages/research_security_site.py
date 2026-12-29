"""패널 5 Research Security (research_security.html) — 연구안보의 국가 비교(2026-12-29 재구성).

분석틀 다음에 세 부분을 섞지 않고 둔다. 유형 색은 국가 비교에서만 쓴다.
그림 1. 분석틀.
국가 비교: 그림 2. 위협, 전략, 거버넌스의 공통점과 차별성(국가 10개 x 기준 6개).
앞단 이동: 그림 3. 투자 심사, 연구안보, 신흥기술 수출통제의 시작 시점. 그림 4. 중국, 미국과의 공저 비중.
국가 간 상호작용: 그림 5. 동조화(대미, 유럽 역내, G7). 그림 6. 모방(타국 제도 참조).
자료: data/seed/research_security/research_security_20261229.json. 판정 규칙과 한계는 문서/코드북_패널.md.
"""
from __future__ import annotations

import html
import json
import math
import re
from pathlib import Path

SEED = Path(__file__).resolve().parents[1] / "data" / "seed" / "research_security" / "research_security_20261229.json"
FONT = "'Pretendard Variable','Malgun Gothic','Noto Sans KR','Apple SD Gothic Neo',sans-serif"
INK, SUB, MUTE, GRID = "var(--title)", "var(--ink-2)", "var(--muted)", "var(--line)"
CT, CS = "var(--coral)", "var(--mint)"
TYPE_COL = {"A": "#d94a3a", "B": "#b09a00", "C": "#3987e5", "D": "#12a594"}   # 유형 색. 모든 그림에서 국가 색으로 쓴다
# 기준: (축, 자리, 열 이름, 값 이름(0, 1))
CRIT = [("t", 0, "경제안보 포함", ("안보 중심", "경제안보 포함")), ("t", 1, "특정국 지목", ("비지목", "특정국 지목")),
        ("s", 0, "지정 분야 한정", ("연구 전반", "지정 분야")), ("s", 1, "제한", ("위험관리", "제한")),
        ("g", 0, "정부 판단", ("연구기관 판단", "정부 판단")), ("g", 1, "의무", ("권고", "의무"))]
AXIS = {"t": "위협", "s": "전략", "g": "거버넌스"}
STEP = {"inv": ("투자 심사", CS), "res": ("연구안보", CT), "exp": ("신흥기술 수출통제", "var(--ink-2)")}

TEXT = {
    "제목": "연구안보의 국가 비교",
    "태그": ["위협, 전략, 거버넌스", "앞단 이동", "모방과 동조화"],
    "1 제목": "연구안보의 분석틀",
    "2 제목": "위협, 전략, 거버넌스의 공통점과 차별성",
    "3 제목": "경제안보 제도의 시작 시점",
    "4 제목": "중국, 미국과의 공동연구 비중",
    "5 제목": "연구안보 규범의 동조화",
    "6 제목": "타국 연구안보 제도의 참조",
    "기준": [
        "그림 3. 투자 심사는 첨단기술이나 안보 민감기술을 심사 대상에 명시한 첫 조치, 연구안보는 정부가 연구기관이나 연구자에게 적용한 첫 지침이나 제도, 신흥기술 수출통제는 양자, 반도체, AI 품목을 다자 체제 목록과 별도로 통제한 첫 조치다. 시행일로 표시하되 지침은 발표일, 한국의 투자 심사는 공포일이다. 1990년대부터 이어진 다자 전략물자 통제는 뺐다. 속 빈 표시는 기준을 바꾸면 시점이 달라지는 경우다.",
        "그림 2. 경제안보 포함은 연구안보의 정의나 목적에 경제안보나 경제적 이익이 있는 경우다. 특정국 지목은 법률, 연구안보 문서, 국가전략, 정보기관 가운데 하나라도 국가를 지목한 경우다. 제한은 정해진 조건에 걸리면 자금이나 접근을 거부하는 경우다. 정부 판단은 개별 사안을 정부나 연구비 기관이 판단하는 경우, 의무는 법률이나 연구비 조건인 경우다.",
        "그림 2. 유형은 전략의 두 기준으로 나눈다. 판정은 예비이며 두 번째 판정자의 검토 전이다. 속 빈 표시는 기준을 바꾸면 판정이 달라지는 경우다.",
        "그림 4. 분모는 해당국의 국제 공저 논문 전체다(NCSES, Scopus, 전체 계수). 한 논문에 두 나라가 함께 있으면 양쪽에 센다. EU 전체 값은 자료에 없다.",
        "그림 5. 대미는 미국과의 기술번영합의에 연구안보 협력 조항이 있는 경우, 유럽 역내는 EU 회원국의 EU 규범 언급, G7은 G7 규범 언급이다. 채운 표시는 자국 문서나 합의에서 확인한 경우, 속 빈 표시는 회원이지만 확인한 문서에서 언급을 찾지 못한 경우다. 합의와 언급은 동조화의 정황이며 미국의 압박을 직접 재지 않는다.",
        "그림 6. 공식 문서가 다른 나라의 제도를 사례로 명시한 경우다. 모방의 정황이며 인과의 증거가 아니다. 확인한 문서에 한하므로 빈칸은 참조가 없다는 뜻이 아니다.",
    ],
}

STYLE = """<style>
.rs-fig svg { display: block; width: 100%; height: auto; }
.rs-tags { display: flex; flex-wrap: wrap; gap: 6px 22px; }
.rs-src p { margin: 0 0 8px; line-height: 1.7; }
.rs-wide .wrap { max-width: min(1700px, calc(100vw - 32px)); }
.rs-pick { display: flex; flex-wrap: wrap; justify-content: center; gap: 6px; width: fit-content; max-width: calc(100vw - 32px); margin: 26px auto 0; padding: 8px 12px; border: 1px solid var(--line-strong); border-radius: 999px; }
.rs-pick button { padding: 5px 14px; border: 0; border-radius: 999px; background: none; color: var(--ink-2); font: inherit; cursor: pointer; }
.rs-pick button:hover { color: var(--title); }
.rs-pick button[aria-pressed="true"] { background: #f5f8fc; color: #05070a; }
.rs-pick button:focus-visible { outline: 2px solid var(--mint); }
.rs-r { cursor: pointer; }
.rs-r .hl { opacity: 0; }
.rs-r.on .hl { opacity: 1; }
.rs-tr .ln { stroke: var(--ink-2); stroke-width: 2.5; opacity: .45; }
.rs-tr .hd { fill: var(--ink-2); }
.rs-tr .yr { opacity: 0; }
.rs-tr.on .ln { stroke: var(--coral); stroke-width: 4; opacity: 1; }
.rs-tr.on .hd { fill: var(--coral); }
.rs-tr.on .yr { opacity: 1; }
.rs-part { max-width: min(1700px, calc(100vw - 32px)); margin: 0 auto; padding: 34px 24px 0; }
.rs-part h2 { margin: 0; }
.rs-fig .go:hover rect { stroke: #fff !important; }
section[id^="rs-"] { scroll-margin-top: 150px; }
.rs-lg { display: flex; flex-wrap: wrap; gap: 4px 26px; margin: 0 0 14px; color: var(--ink-2); }
.rs-lg i { display: inline-block; width: 13px; height: 13px; margin-right: 9px; border-radius: 50%; vertical-align: -1px; }
.rs-lg i.sq { border-radius: 2px; }
.rs-lg i.o { background: none; border: 2.5px solid var(--ink-2); }
.rs-fig a:hover circle, .rs-fig a:hover rect.m, .rs-fig a:focus circle { stroke: #fff; }
.rs-w td { vertical-align: top; min-width: 200px; }
.rs-w td:first-child { min-width: 90px; }
.rs-t td, .rs-t th { white-space: nowrap; }
.rs-t td + td, .rs-t th + th { text-align: right; }
body:not(.ln) .rs-pick button { font-size: 13pt !important; }
body:not(.ln) :is(.rs-lg, .rs-lg *, .rs-t *) { font-size: 13pt !important; }
@media (max-width: 760px) { .rs-pick { border-radius: 18px; } .rs-scroll { overflow-x: auto; } .rs-scroll svg { width: 1000px !important; min-width: 1000px; max-width: none !important; } }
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
            f'style="font-family:{FONT};letter-spacing:0;background:var(--surface);max-width:100%;height:auto;display:block;border-radius:12px">' + inner + "</svg>")


def _name(d: dict) -> dict:
    return {c["id"]: c["ko"] for c in d["countries"]}


def _row(cid: str, y: float, h: float, inner: str, W: int = 1500, x0: int = 0) -> str:
    """국가 한 줄. 위쪽 단추에서 고른 국가의 줄만 배경이 밝아진다."""
    return f'<g class="rs-r{" on" if cid == "KOR" else ""}" data-c="{cid}"><rect class="hl" x="{x0}" y="{y}" width="{W - x0}" height="{h}" rx="8" fill="var(--surface-2)"/>{inner}</g>'


def pick(d: dict) -> tuple:
    """국가 선택. 고른 국가가 그림 2~6에서 함께 강조된다."""
    b = "".join(f'<button type="button" data-c="{c["id"]}" aria-pressed="{"true" if c["id"] == "KOR" else "false"}">{c["ko"]}</button>' for c in d["countries"])
    js = ('<script>(function(){function s(c){document.querySelectorAll(".rs-pick button").forEach(function(e){e.setAttribute("aria-pressed",e.dataset.c===c)});'
          'document.querySelectorAll(".rs-r").forEach(function(e){e.classList.toggle("on",e.dataset.c===c)});'
          'var t=document.querySelector(".rs-tr.on");if(t)t.parentNode.appendChild(t)}'
          'document.querySelectorAll(".rs-pick button").forEach(function(e){e.addEventListener("click",function(){s(e.dataset.c)})});'
          'document.querySelectorAll(".rs-r").forEach(function(e){e.addEventListener("click",function(v){if(!v.target.closest("a"))s(e.dataset.c)})})})();</script>')
    return f'<div class="rs-pick" role="group" aria-label="국가 선택">{b}</div>', js


def _rowname(cy, name, col=None) -> str:
    return (f'<circle cx="24" cy="{cy}" r="8" fill="{col}"/>' if col else "") + _t(46 if col else 16, cy + 7, name, 23, INK, "start", "600")


def fig_frame() -> str:
    """분석틀. 왼쪽 = 두 다이내믹스, 가운데 = 비교, 오른쪽 = 목표. 상자를 누르면 해당 그림으로 이동한다."""
    W, H = 1500, 440
    out = ['<defs><marker id="rs-ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto-start-reverse"><path d="M0 1L9 5L0 9z" fill="var(--muted)"/></marker></defs>']

    def box(x, y, w, h, title, subs=(), href="", col="var(--line-strong)"):
        n = len(subs)
        y0 = y + h / 2 + 8 - n * 15
        g = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="var(--surface-2)" stroke="{col}" stroke-width="1.5"/>' + _t(x + w / 2, y0, title, 25, INK, "middle", "600")
        g += "".join(_t(x + w / 2, y0 + 34 + i * 30, t, 20, SUB, "middle") for i, t in enumerate(subs))
        out.append(f'<a class="go" href="#{href}">{g}</a>' if href else f"<g>{g}</g>")

    def arrow(*pts):
        out.append('<path d="M' + "L".join(f"{x} {y}" for x, y in pts) + f'" fill="none" stroke="{MUTE}" stroke-width="2.5" marker-end="url(#rs-ar)"/>')

    for x, t in ((20, "국가 간 차이의 설명"), (600, "국가 비교"), (1230, "목표")):
        out.append(_t(x, 32, t, 21, MUTE))
    box(20, 60, 460, 160, "앞단 이동", ("경제안보 위협의 연구 단계 확장", "위험 노출도"), "rs-3", CT)
    box(20, 260, 460, 160, "국가 간 상호작용", ("동조화: 대미, 유럽 역내, G7", "모방: 타국 제도 참조"), "rs-5", CS)
    for i, (t, sub) in enumerate((("위협", ("상실 대상", "위협 주체")), ("전략", ("보호 범위", "대응 방식")), ("거버넌스", ("판단 주체", "구속력")))):
        box(600 + i * 172, 60, 160, 240, t, sub, "rs-2")
    box(600, 330, 504, 90, "공통점, 차별성, 유형", (), "rs-2")
    arrow((486, 140), (590, 140))
    arrow((486, 340), (540, 340), (540, 220), (590, 220))
    arrow((852, 304), (852, 324))
    box(1230, 60, 250, 360, "한국형 연구안보", ("컨셉", "거버넌스", "추진전략"))
    arrow((1110, 240), (1222, 240))
    return f'<div class="rs-fig rs-scroll">{_svg(W, H, out)}</div>'


def fig_stages(d: dict) -> str:
    """국가별 투자 심사, 연구안보, 신흥기술 수출통제의 시작 시점. 위 묶음 = 투자 심사가 연구안보보다 앞선 국가."""
    nm = _name(d)
    g = {(r["c"], r["k"]): r for r in d["stages"]}
    ids = [c["id"] for c in d["countries"]]
    key = lambda c: g[c, "res"]["ym"]
    A = sorted([c for c in ids if g[c, "inv"]["ym"] < g[c, "res"]["ym"]], key=key)
    B = sorted([c for c in ids if c not in A], key=key)
    W, X0, XB, X1, RH = 1500, 330, 470, 1470, 52

    def sx(ym: str) -> float:
        y, m = ym.split(".")
        v = int(y) + (int(m) - .5) / 12
        return X0 + (v - 2011) / 7 * (XB - X0) if v < 2018 else XB + (v - 2018) / 8.2 * (X1 - XB)

    Y0 = 56
    H = Y0 + RH * len(ids) + 40
    out = []
    for y in [2011] + list(range(2018, 2027)):
        x = sx(f"{y}.01")
        out.append(f'<line x1="{x:.1f}" y1="{Y0 - 8}" x2="{x:.1f}" y2="{H - 10}" stroke="{GRID}" stroke-width="1"/>' + _t(x, 32, y, 21, SUB))
    y = Y0
    for lab, grp in (("투자에서 연구로", A), ("연구가 먼저", B)):
        out.append(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="var(--line-strong)" stroke-width="1.5"/>')
        out.append(_t(16, y + 33, lab, 21, SUB) + _t(16, y + 62, f"{len(grp)}/{len(ids)}", 21, SUB))
        for c in grp:
            cy = y + RH / 2
            mark = len(out)
            out.append(_t(205, cy + 7, nm[c], 23, INK, "start", "600"))
            xs = {k: sx(g[c, k]["ym"]) for k in STEP}
            out.append(f'<line x1="{min(xs.values()):.1f}" y1="{cy}" x2="{max(xs.values()):.1f}" y2="{cy}" stroke="var(--line-strong)" stroke-width="2"/>')
            for k in ("exp", "inv", "res"):
                r, x, col = g[c, k], xs[k], STEP[k][1]
                f = "var(--surface)" if r["alt"] else col
                a = f'fill="{f}" stroke="{col}" stroke-width="3"'
                m = (f'<rect x="{x - 9:.1f}" y="{cy - 9}" width="18" height="18" rx="2" {a}/>' if k == "inv"
                     else f'<circle cx="{x:.1f}" cy="{cy}" r="10" {a}/>' if k == "res"
                     else f'<path d="M{x:.1f} {cy - 11}L{x + 11:.1f} {cy}L{x:.1f} {cy + 11}L{x - 11:.1f} {cy}z" {a}/>')
                tip = html.escape(f'{r["ym"]}  {r["n"]}' + (f' ({r["alt"]})' if r["alt"] else ""))
                out.append(f'<a href="{html.escape(r["u"])}" target="_blank" rel="noopener">{m}<title>{tip}</title></a>')
            out[mark:] = [_row(c, y + 2, RH - 4, "".join(out[mark:]), W, 190)]
            y += RH
        y += 24
    lg = (f'<div class="rs-lg"><span><i class="sq" style="background:{CS}"></i>투자 심사</span><span><i style="background:{CT}"></i>연구안보</span>'
          f'<span><i class="sq" style="background:{STEP["exp"][1]};transform:rotate(45deg)"></i>신흥기술 수출통제</span><span><i class="o"></i>기준에 따라 달라지는 시점</span></div>')
    return f'<div class="rs-fig">{lg}<div class="rs-scroll">{_svg(W, H, out)}</div></div>'


def fig_matrix(d: dict) -> str:
    """행 = 국가(유형별), 열 = 기준 6개. 맨 아래 = 해당 국가 수."""
    W, X0, CW, Y0, RH, GAP = 1500, 420, 168, 104, 54, 16
    cs = d["countries"]
    xc = lambda j: X0 + CW * (j + .5) + (j // 2) * 18
    out = []
    for i, k in enumerate("tsg"):
        a, b = xc(2 * i) - CW / 2 + 8, xc(2 * i + 1) + CW / 2 - 8
        out.append(_t((a + b) / 2, 28, AXIS[k], 23, INK, "middle", "600") + f'<line x1="{a}" y1="44" x2="{b}" y2="44" stroke="var(--line-strong)" stroke-width="1.5"/>')
    for j, (_, _, n, _) in enumerate(CRIT):
        out.append(_t(xc(j), 78, n, 21, SUB, "middle"))
    y = Y0
    for k, tn in d["types"].items():
        grp = [c for c in cs if c["type"] == k]
        h = RH * len(grp)
        out.append(f'<line x1="0" y1="{y - GAP / 2}" x2="{W}" y2="{y - GAP / 2}" stroke="{GRID}" stroke-width="1.5"/>')
        out.append(f'<rect x="4" y="{y + 6}" width="6" height="{h - 12}" rx="3" fill="{TYPE_COL[k]}"/>' + _t(26, y + 34, tn, 22, SUB))
        for c in grp:
            cy = y + RH / 2
            mark = len(out)
            out.append(_t(215, cy + 7, c["ko"], 23, INK, "start", "600"))
            for j, (ax, p, _, vals) in enumerate(CRIT):
                v, alt = c[ax][p], c["altp"].get(ax) == p
                col = TYPE_COL[k]
                m = (f'<rect x="{xc(j) - 48}" y="{cy - 14}" width="96" height="28" rx="6" fill="{col if v and not alt else "none"}" stroke="{col}" stroke-width="{2.5 if v or alt else 0}"'
                     + (' stroke-dasharray="5 5"' if alt and not v else "") + '/>') if v or alt else f'<line x1="{xc(j) - 9}" y1="{cy}" x2="{xc(j) + 9}" y2="{cy}" stroke="{MUTE}" stroke-width="2"/>'
                tip = html.escape(f'{c["ko"]}, {vals[v]}: {c["why"][ax]}' + (f' ({c["alt"][ax]})' if alt else ""))
                out.append(f'<g><rect x="{xc(j) - CW / 2}" y="{y}" width="{CW}" height="{RH}" fill="transparent"/>{m}<title>{tip}</title></g>')
            out[mark:] = [_row(c["id"], y + 2, RH - 4, "".join(out[mark:]), W, 190)]
            y += RH
        y += GAP
    out.append(f'<line x1="0" y1="{y - GAP / 2}" x2="{W}" y2="{y - GAP / 2}" stroke="var(--line-strong)" stroke-width="1.5"/>' + _t(26, y + 34, "해당 국가", 22, SUB))
    for j, (ax, p, _, _) in enumerate(CRIT):
        out.append(_t(xc(j), y + 36, f"{sum(c[ax][p] for c in cs)}/{len(cs)}", 25, INK, "middle", "600"))
    lg = ('<div class="rs-lg"><span><i class="sq" style="background:var(--ink-2)"></i>해당</span><span><i class="sq o"></i>해당, 기준에 따라 달라짐</span>'
          '<span><i class="sq o" style="border-style:dashed"></i>비해당, 기준에 따라 달라짐</span></div>')
    rows = "".join("<tr><td>" + c["ko"] + "</td>" + "".join("<td>" + html.escape(c["why"][a]) + (". 다른 기준: " + html.escape(c["alt"][a]) if a in c["alt"] else "") + "</td>" for a in "tsg") + "</tr>" for c in cs)
    return (f'<div class="rs-fig">{lg}<div class="rs-scroll">{_svg(W, int(y + 60), out)}</div></div>'
            f'<details style="margin-top:14px"><summary>판정 근거</summary><div class="tablebox"><table class="rs-w"><tr><th>국가</th><th>위협</th><th>전략</th><th>거버넌스</th></tr>{rows}</table></div></details>')


def _share(row: list) -> tuple:
    n, us, cn = row
    return (cn / n * 100, us / n * 100 if us is not None else None)


def fig_coauth(d: dict) -> str:
    """x = 중국 공저 비중, y = 미국 공저 비중. 선 = 2003, 2013, 2023년. 미국은 가로 값만 있어 아래 띠에 둔다."""
    W, H, X0, X1, Y0, Y1 = 1500, 830, 110, 1440, 70, 650
    sx = lambda v: X0 + v / 34 * (X1 - X0)
    sy = lambda v: Y1 - (v - 20) / 40 * (Y1 - Y0)
    nm = _name(d)
    out = []
    for v in range(0, 35, 5):
        out.append(f'<line x1="{sx(v):.1f}" y1="{Y0}" x2="{sx(v):.1f}" y2="{Y1 + 90}" stroke="{GRID}" stroke-width="1"/>')
        out.append(_t(sx(v), Y1 + 122, f"{v}%", 21, SUB, "middle"))
    for v in range(20, 61, 10):
        out.append(f'<line x1="{X0}" y1="{sy(v):.1f}" x2="{X1}" y2="{sy(v):.1f}" stroke="{GRID}" stroke-width="1"/>')
        out.append(_t(X0 - 14, sy(v) + 7, f"{v}%", 21, SUB, "end"))
    out.append(_t(X1, Y1 + 160, "국제 공저 논문 중 중국과의 공저", 21, SUB, "end"))
    out.append(_t(20, 34, "국제 공저 논문 중 미국과의 공저", 21, SUB))
    out.append(f'<line x1="20" y1="{Y1 + 22}" x2="{X1}" y2="{Y1 + 22}" stroke="{MUTE}" stroke-width="1" stroke-dasharray="4 6"/>')
    out.append(_t(X0 - 14, Y1 + 65, "해당 없음", 19, MUTE, "end"))
    LAB = {"DEU": (6, 34, "middle"), "FRA": (0, 34, "middle")}
    for cid, rows in sorted(d["coauth"]["rows"].items(), key=lambda kv: kv[0] == "KOR"):
        p = [_share(r) for r in rows]
        us = cid == "USA"
        xy = [(sx(a), Y1 + 58 if us else sy(b)) for a, b in p]
        (x1, y1), (x2, y2) = xy[1], xy[2]
        L = math.hypot(x2 - x1, y2 - y1)
        ux, uy = (x2 - x1) / L, (y2 - y1) / L
        g = f'<path class="ln" d="M{xy[0][0]:.1f} {xy[0][1]:.1f}L{x1:.1f} {y1:.1f}L{x2 - 8 * ux:.1f} {y2 - 8 * uy:.1f}" fill="none"/>'
        g += (f'<path class="hd" d="M{x2:.1f} {y2:.1f}L{x2 - 17 * ux + 8 * uy:.1f} {y2 - 17 * uy - 8 * ux:.1f}L{x2 - 17 * ux - 8 * uy:.1f} {y2 - 17 * uy + 8 * ux:.1f}z"/>')
        for i, (x, y) in enumerate(xy):
            yr, (a, b) = d["coauth"]["years"][i], p[i]
            tip = f"{nm[cid]} {yr}  중국 {a:.1f}%" + ("" if b is None else f", 미국 {b:.1f}%") + f" (국제 공저 {rows[i][0]:,}편)"
            dot = f'<circle class="hd" cx="{x:.1f}" cy="{y:.1f}" r="5"/>' if i < 2 else ""
            g += f'<g><circle cx="{x:.1f}" cy="{y:.1f}" r="18" fill="transparent"/>{dot}<title>{html.escape(tip)}</title></g>'
            if i < 2:
                g += f'<g class="yr">{_t(x, y - 16, yr, 19, SUB, "middle")}</g>'
        dx, dy, an = LAB.get(cid, (14, 7, "start"))
        g += _t(x2 + dx, y2 + dy, nm[cid], 23, INK, an, "600")
        out.append(f'<g class="rs-r rs-tr{" on" if cid == "KOR" else ""}" data-c="{cid}">{g}</g>')
    head = "<tr><th>국가</th>" + "".join(f"<th>{w} {y}</th>" for w in ("중국", "미국") for y in d["coauth"]["years"]) + "<th>국제 공저 2023(편)</th></tr>"
    body = ""
    for cid, rows in d["coauth"]["rows"].items():
        p = [_share(r) for r in rows]
        body += (f"<tr><td>{nm[cid]}</td>" + "".join(f"<td>{a:.1f}%</td>" for a, _ in p) + "".join("<td>해당 없음</td>" if b is None else f"<td>{b:.1f}%</td>" for _, b in p)
                 + f"<td>{rows[2][0]:,}</td></tr>")
    return (f'<div class="rs-fig"><div class="rs-scroll">{_svg(W, H, out)}</div></div>'
            f'<details style="margin-top:14px"><summary>표</summary><div class="tablebox"><table class="rs-t">{head}{body}</table></div></details>')


def fig_align(d: dict) -> str:
    """동조화의 세 경로. 채움 = 문서나 합의로 확인, 속 빔 = 회원이지만 문서 언급을 찾지 못함."""
    nm = _name(d)
    has = {(r["a"], r["b"]) for r in d["refs"] if r["kind"] == "n"}
    MEM = {"MOU": (), "EUN": ("FRA", "DEU", "NLD"), "G7": ("USA", "CAN", "FRA", "GBR", "DEU", "JPN", "EU")}
    cols = (("MOU", "대미", "기술번영합의"), ("EUN", "유럽 역내", "EU 규범"), ("G7", "G7", "공동 규범"))
    rows = ["KOR", "JPN", "GBR", "DEU", "NLD", "FRA", "CAN", "EU", "USA", "AUS"]
    W, X0, CW, Y0, RH = 1500, 300, 400, 96, 50
    H = Y0 + RH * len(rows) + 10
    out = []
    for j, (_, a, b) in enumerate(cols):
        out.append(_t(X0 + CW * (j + .5), 32, a, 23, INK, "middle", "600") + _t(X0 + CW * (j + .5), 66, b, 20, SUB, "middle"))
    for i, c in enumerate(rows):
        y = Y0 + RH * i
        cy = y + RH / 2
        out.append(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="{GRID}" stroke-width="1"/>')
        mark = len(out)
        out.append(_rowname(cy, nm[c]))
        for j, (k, a, _) in enumerate(cols):
            hit, mem = (c, k) in has, c in MEM[k]
            if not (hit or mem):
                continue
            src = ", ".join(r["d"] for r in d["refs"] if r["a"] == c and r["b"] == k) or "회원이나 확인한 문서에 언급 없음"
            if hit and k == "G7" and not mem:
                src = "비회원. " + src
            x = X0 + CW * (j + .5)
            out.append(f'<g><rect x="{x - 60}" y="{y}" width="120" height="{RH}" fill="transparent"/><rect x="{x - 48}" y="{cy - 13}" width="96" height="26" rx="6" fill="{CS if hit else "none"}" stroke="{CS}" stroke-width="2.5"/><title>{html.escape(nm[c] + ": " + src)}</title></g>')
        out[mark:] = [_row(c, y + 2, RH - 4, "".join(out[mark:]), W)]
    lg = f'<div class="rs-lg"><span><i class="sq" style="background:{CS}"></i>문서나 합의로 확인</span><span><i class="sq o" style="border-color:{CS}"></i>회원, 문서 언급 미확인</span></div>'
    return f'<div class="rs-fig">{lg}<div class="rs-scroll">{_svg(W, H, out)}</div></div>'


def fig_refs(d: dict) -> str:
    """행 = 참조하는 문서의 국가, 열 = 참조되는 제도."""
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
    W, X0, CW, Y0, RH = 1500, 220, 138, 96, 50
    yb = Y0 + RH * len(rows)
    out = [_t(16, 32, "참조한 국가", 21, SUB), _t(X0 + 10, 32, "참조된 제도", 21, SUB)]
    for j, b in enumerate(cols):
        x = X0 + CW * (j + .5)
        out.append(_t(x, 72, nm[b], 21, INK, "middle") + _t(x, yb + 40, deg[b], 23, INK, "middle", "600"))
    for i, a in enumerate(rows):
        cy = Y0 + RH * (i + .5)
        out.append(f'<line x1="0" y1="{Y0 + RH * i}" x2="{W}" y2="{Y0 + RH * i}" stroke="{GRID}" stroke-width="1"/>')
        mark = len(out)
        out.append(_rowname(cy, nm[a]))
        for j, b in enumerate(cols):
            x = X0 + CW * (j + .5)
            if a == b:
                out.append(f'<line x1="{x - 8}" y1="{cy + 8}" x2="{x + 8}" y2="{cy - 8}" stroke="var(--line-strong)" stroke-width="1.5"/>')
            hit = refs.get((a, b))
            if hit:
                tip = html.escape(f"{nm[a]}: " + ", ".join(r["d"] for r in hit))
                g = f'<rect x="{x - 40}" y="{cy - 24}" width="80" height="48" fill="transparent"/><circle cx="{x}" cy="{cy}" r="11" fill="{CT}" stroke="var(--surface)" stroke-width="2"/><title>{tip}</title>'
                out.append(f'<a href="{html.escape(hit[-1]["u"])}" target="_blank" rel="noopener">{g}</a>' if hit[-1]["u"] else f"<g>{g}</g>")
        out[mark:] = [_row(a, Y0 + RH * i + 2, RH - 4, "".join(out[mark:]), W)]
    out.append(f'<line x1="0" y1="{yb}" x2="{W}" y2="{yb}" stroke="var(--line-strong)" stroke-width="1.5"/>' + _t(16, yb + 40, "참조한 곳", 21, SUB))
    return f'<div class="rs-fig rs-scroll">{_svg(W, yb + 60, out)}</div>'


def _panel(title: str, inner: str, cls: str = "", sid: str = "") -> str:
    return ('<section class="section' + (' ' + cls if cls else '') + '"' + (f' id="{sid}"' if sid else "") + '><div class="wrap"><div class="panel"><div class="panel-head"><span class="panel-title">'
            + html.escape(title) + '</span></div><div class="panel-body">' + inner + "</div></div></div></section>")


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
    figs = [fig_frame(), fig_matrix(d), fig_stages(d), fig_coauth(d), fig_align(d), fig_refs(d)]
    PART = {2: "국가 비교", 3: "앞단 이동", 5: "국가 간 상호작용"}
    pk, js = pick(d)
    body = "".join((pk if i == 2 else "") + (f'<div class="rs-part"><h2>{PART[i]}</h2></div>' if i in PART else "") + _panel(T[f"{i} 제목"], f, "rs-wide", f"rs-{i}") for i, f in enumerate(figs, 1)) + js
    crit = "".join("<p>" + html.escape(x) + "</p>" for x in T["기준"])
    co = [("NCSES(2025), Discovery: R&D Activity and Research Publications, Table SDISC-70", d["coauth"]["src"])]
    st = [(c["ko"], [(f'{r["ym"]}  {STEP[r["k"]][0]}: {r["n"]}' + (f' ({r["alt"]})' if r["alt"] else ""), r["u"]) for r in d["stages"] if r["c"] == c["id"]]) for c in d["countries"]]
    box = lambda name, inner, op="": f'<details{op} style="margin-top:10px"><summary>{name}</summary><div class="rs-src" style="margin-top:8px">{inner}</div></details>'
    body += _panel("기준과 출처", box("기준", crit) + box("출처: 그림 2", _srcs(_doc_sources(d))) + box("출처: 그림 3", _srcs(st)) + box("출처: 그림 4", _srcs([("공저", co)]))
                   + box("출처: 그림 5, 6", _srcs(_ref_sources(d))))
    hero = (f'<span class="eyebrow">Panel 5</span><h1>{html.escape(T["제목"])}</h1><p class="rs-tags">'
            + "".join(f'<span>#{html.escape(t)}</span>' for t in T["태그"]) + "</p>")
    print(f"[research_security_site] 국가 {len(d['countries'])}개, 정책 문서 {len(d['docs'])}건, 참조 {len(d['refs'])}건, 제도 시점 {len(d['stages'])}건")
    return [{"file": "research_security.html", "panel": "5", "title": "Research Security · SKL", "hero": hero, "head": "\n" + STYLE,
             "body": body, "current": "research_security.html", "asof": d["as_of"]}]
