"""패널 5 Research Security (research_security.html) — 연구안보의 국가 비교(2026-12-29 재구성).

그림 1. 분석틀. 경제안보 위협 인식에서 연구안보, 국가 유형, 한국형 연구안보까지. 상자를 누르면 해당 그림으로 간다.
그림 2. 앞단 이동. 투자 심사, 연구안보, 신흥기술 수출통제의 국가별 시작 시점.
그림 3. 공통점, 차별성과 국가 유형. 국가 10개 x 기준 6개.
그림 4. 위험 노출도. 중국, 미국과의 공저 비중(2003, 2013, 2023).
그림 5. 모방과 동조화. 정책 문서의 타국 제도 참조와 공동 규범, 대미 합의.
표 6. 한국의 위치. 한국형 연구안보의 쟁점별 비교.
자료: data/seed/research_security_20261229.json. 판정 규칙과 한계는 문서/코드북_패널.md.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

SEED = Path(__file__).parent / "data" / "seed" / "research_security_20261229.json"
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
    "태그": ["경제안보 위협의 앞단 이동", "위험 노출도", "모방과 동조화"],
    "1 제목": "연구안보의 분석틀",
    "2 제목": "경제안보 제도의 앞단 이동",
    "3 제목": "위협, 전략, 거버넌스의 공통점과 차별성",
    "4 제목": "중국, 미국과의 공동연구 노출도",
    "5 제목": "연구안보 제도의 모방과 동조화",
    "6 제목": "한국형 연구안보의 비교 기준",
    "기준": [
        "그림 2. 투자 심사는 첨단기술이나 안보 민감기술을 심사 대상에 명시한 첫 조치, 연구안보는 정부가 연구기관이나 연구자에게 적용한 첫 지침이나 제도, 신흥기술 수출통제는 양자, 반도체, AI 품목을 다자 체제 목록과 별도로 통제한 첫 조치다. 시행일로 표시하되 지침은 발표일, 한국의 투자 심사는 공포일이다. 1990년대부터 이어진 다자 전략물자 통제는 뺐다. 속 빈 표시는 기준을 바꾸면 시점이 달라지는 경우다.",
        "그림 3. 경제안보 포함은 연구안보의 정의나 목적에 경제안보나 경제적 이익이 있는 경우다. 특정국 지목은 법률, 연구안보 문서, 국가전략, 정보기관 가운데 하나라도 국가를 지목한 경우다. 제한은 정해진 조건에 걸리면 자금이나 접근을 거부하는 경우다. 정부 판단은 개별 사안을 정부나 연구비 기관이 판단하는 경우, 의무는 법률이나 연구비 조건인 경우다.",
        "그림 3. 유형은 전략의 두 기준으로 나눈다. 판정은 예비이며 두 번째 판정자의 검토 전이다. 속 빈 표시는 기준을 바꾸면 판정이 달라지는 경우다.",
        "그림 4. 분모는 해당국의 국제 공저 논문 전체다(NCSES, Scopus, 전체 계수). 한 논문에 두 나라가 함께 있으면 양쪽에 센다. EU 전체 값은 자료에 없다.",
        "그림 5. 공식 문서가 다른 나라의 제도를 사례로 명시하면 모방, G7과 EU의 규범이나 미국과의 연구안보 협력 합의를 따르면 동조화로 분류했다. 문서상 정황이며 인과의 증거가 아니다. 확인한 문서에 한하므로 빈칸은 참조가 없다는 뜻이 아니다.",
    ],
}

STYLE = """<style>
.rs-fig svg { display: block; width: 100%; height: auto; }
.rs-tags { display: flex; flex-wrap: wrap; gap: 6px 22px; }
.rs-src p { margin: 0 0 8px; line-height: 1.7; }
.rs-wide .wrap { max-width: min(1700px, calc(100vw - 32px)); }
.rs-k tr.kor td { background: rgba(57,135,229,.12); }
.rs-k { width: 100%; border-collapse: collapse; }
.rs-k th, .rs-k td { padding: 14px 18px; text-align: left; vertical-align: top; border-bottom: 1px solid var(--line); }
.rs-k thead th { color: var(--muted); font-weight: 400; }
.rs-k tbody th { white-space: nowrap; }
.rs-k td:nth-child(2) { color: var(--title); font-weight: 600; }
.rs-fig .go:hover rect { stroke: #fff !important; }
section[id^="rs-"] { scroll-margin-top: 90px; }
.rs-lg { display: flex; flex-wrap: wrap; gap: 4px 26px; margin: 0 0 14px; color: var(--ink-2); }
.rs-lg i { display: inline-block; width: 13px; height: 13px; margin-right: 9px; border-radius: 50%; vertical-align: -1px; }
.rs-lg i.sq { border-radius: 2px; }
.rs-lg i.o { background: none; border: 2.5px solid var(--ink-2); }
.rs-fig a:hover circle, .rs-fig a:hover rect.m, .rs-fig a:focus circle { stroke: #fff; }
.rs-w td { vertical-align: top; min-width: 200px; }
.rs-w td:first-child { min-width: 90px; }
.rs-t td, .rs-t th { white-space: nowrap; }
.rs-t td + td, .rs-t th + th { text-align: right; }
body:not(.ln) .rs-k :is(th, td) { font-size: 15pt !important; }
body:not(.ln) :is(.rs-lg, .rs-lg *, .rs-t *) { font-size: 13pt !important; }
@media (max-width: 760px) { .rs-scroll { overflow-x: auto; } .rs-scroll svg { width: 1000px !important; min-width: 1000px; max-width: none !important; } .rs-k { min-width: 760px; } }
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


def _col(d: dict) -> dict:
    return {c["id"]: TYPE_COL[c["type"]] for c in d["countries"]}


def _rowname(cy, name, col=None) -> str:
    return (f'<circle cx="24" cy="{cy}" r="8" fill="{col}"/>' if col else "") + _t(46 if col else 16, cy + 7, name, 23, INK, "start", "600")


def fig_frame() -> str:
    """분석틀. 상자를 누르면 해당 그림으로 이동한다."""
    W, H = 1500, 470
    out = ['<defs><marker id="rs-ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto-start-reverse"><path d="M0 1L9 5L0 9z" fill="var(--muted)"/></marker></defs>']

    def box(x, y, w, h, title, subs=(), href="", hot=False):
        g = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="var(--surface-2)" stroke="{CT if hot else "var(--line-strong)"}" stroke-width="{2.5 if hot else 1.5}"/>'
        n = len(subs)
        y0 = y + h / 2 + 8 - n * 15
        g += _t(x + w / 2, y0, title, 25, INK, "middle", "600")
        for i, t in enumerate(subs):
            g += _t(x + w / 2, y0 + 34 + i * 30, t, 20, SUB, "middle")
        out.append(f'<a class="go" href="#{href}">{g}</a>' if href else f"<g>{g}</g>")

    def arrow(x1, y1, x2, y2):
        out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{MUTE}" stroke-width="2.5" marker-end="url(#rs-ar)"/>')

    box(20, 60, 270, 150, "경제안보 위협 인식", ("미중 경쟁",))
    arrow(296, 135, 462, 135)
    out.append(f'<a class="go" href="#rs-2">' + _t(379, 118, "앞단 이동", 22, INK, "middle", "600") + _t(379, 168, "교역, 투자, 연구", 19, SUB, "middle") + "</a>")
    out.append(f'<a class="go" href="#rs-3"><rect x="470" y="20" width="470" height="230" rx="12" fill="none" stroke="{CT}" stroke-width="2.5"/>'
               + _t(705, 58, "연구안보", 25, INK, "middle", "600") + "</a>")
    for i, t in enumerate(("위협", "전략", "거버넌스")):
        box(490 + i * 146, 84, 138, 142, t, (("상실 대상", "위협 주체"), ("보호 범위", "대응 방식"), ("판단 주체", "구속력"))[i], "rs-3")
    arrow(946, 135, 1022, 135)
    box(1030, 60, 190, 150, "국가 유형", ("공통점", "차별성"), "rs-3")
    arrow(1226, 135, 1282, 135)
    box(1290, 60, 190, 150, "한국형", ("연구안보",), "rs-6", True)
    box(470, 330, 225, 110, "위험 노출도", ("중국, 미국 공저 비중",), "rs-4")
    box(715, 330, 225, 110, "모방, 동조화", ("국가 간 상호작용",), "rs-5")
    arrow(582, 324, 582, 258)
    arrow(828, 324, 828, 258)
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
            if c["id"] == "KOR":
                out.append(f'<rect x="190" y="{y + 2}" width="{W - 190}" height="{RH - 4}" rx="8" fill="var(--surface-2)"/>')
            out.append(_t(215, cy + 7, c["ko"], 23, INK, "start", "600"))
            for j, (ax, p, _, vals) in enumerate(CRIT):
                v, alt = c[ax][p], c["altp"].get(ax) == p
                col = TYPE_COL[k]
                m = (f'<rect x="{xc(j) - 48}" y="{cy - 14}" width="96" height="28" rx="6" fill="{col if v and not alt else "none"}" stroke="{col}" stroke-width="{2.5 if v or alt else 0}"'
                     + (' stroke-dasharray="5 5"' if alt and not v else "") + '/>') if v or alt else f'<line x1="{xc(j) - 9}" y1="{cy}" x2="{xc(j) + 9}" y2="{cy}" stroke="{MUTE}" stroke-width="2"/>'
                tip = html.escape(f'{c["ko"]}, {vals[v]}: {c["why"][ax]}' + (f' ({c["alt"][ax]})' if alt else ""))
                out.append(f'<g><rect x="{xc(j) - CW / 2}" y="{y}" width="{CW}" height="{RH}" fill="transparent"/>{m}<title>{tip}</title></g>')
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


def tab_korea(d: dict) -> str:
    """한국의 현재와 다른 선택을 쟁점별로 비교한다. 숫자와 국가 이름은 자료에서 계산한다."""
    nm, cs = _name(d), d["countries"]
    kr = next(c for c in cs if c["id"] == "KOR")
    rows = []
    for (ax, p, _, vals), part in zip(CRIT, ("컨셉", "컨셉", "추진전략", "추진전략", "거버넌스", "거버넌스")):
        v = kr[ax][p]
        same = [c["ko"] for c in cs if c[ax][p] == v and c["id"] != "KOR"]
        oth = [c["ko"] for c in cs if c[ax][p] != v]
        rows.append((part, vals[v], ", ".join(same), f"{vals[1 - v]}: " + ", ".join(oth)))
    order = {"컨셉": 0, "거버넌스": 1, "추진전략": 2}
    rows.sort(key=lambda r: order[r[0]])
    last = {k: _share(r[2]) for k, r in d["coauth"]["rows"].items()}
    cn = sorted(last, key=lambda k: -last[k][0])
    us = sorted([k for k in last if last[k][1] is not None], key=lambda k: -last[k][1])
    body, seen = "", None
    for part, a, b, o in rows:
        body += f'<tr><th>{part if part != seen else ""}</th><td>{a}</td><td>{b}</td><td>{o}</td></tr>'
        seen = part
    ref = [nm[b] for b in dict.fromkeys(r["b"] for r in d["refs"] if r["a"] == "KOR" and r["kind"] == "r")]
    mou = [nm[r["a"]] for r in d["refs"] if r["b"] == "MOU" and r["a"] != "KOR"]
    body += (f'<tr><th>노출도</th><td>중국 {last["KOR"][0]:.1f}%, {len(cn)}개국 중 {cn.index("KOR") + 1}위</td><td colspan="2">{", ".join(f"{nm[k]} {last[k][0]:.1f}%" for k in cn if k != "KOR")}</td></tr>'
             f'<tr><th></th><td>미국 {last["KOR"][1]:.1f}%, {len(us)}개국 중 {us.index("KOR") + 1}위</td><td colspan="2">{", ".join(f"{nm[k]} {last[k][1]:.1f}%" for k in us if k != "KOR")}</td></tr>'
             f'<tr><th>모방</th><td>{", ".join(ref)} 제도 참조</td><td colspan="2">한국 제도를 참조한 문서는 찾지 못함</td></tr>'
             f'<tr><th>동조화</th><td>G7 규범, 대미 합의</td><td colspan="2">대미 합의: {", ".join(mou)}. EU 규범: 독일, 네덜란드</td></tr>')
    return ('<div class="tablebox"><table class="rs-k"><thead><tr><th>쟁점</th><th>한국</th><th>같은 국가</th><th>다른 국가</th></tr></thead><tbody>' + body + "</tbody></table></div>")


def _share(row: list) -> tuple:
    n, us, cn = row
    return (cn / n * 100, us / n * 100 if us is not None else None)


def fig_coauth(d: dict) -> str:
    """x = 중국 공저 비중, y = 미국 공저 비중. 선 = 2003, 2013, 2023년. 미국은 가로 값만 있어 아래 띠에 둔다."""
    W, H, X0, X1, Y0, Y1 = 1500, 830, 110, 1440, 70, 650
    sx = lambda v: X0 + v / 34 * (X1 - X0)
    sy = lambda v: Y1 - (v - 20) / 40 * (Y1 - Y0)
    nm, col = _name(d), _col(d)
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
    for cid, rows in d["coauth"]["rows"].items():
        p = [_share(r) for r in rows]
        us = cid == "USA"
        xy = [(sx(a), Y1 + 58 if us else sy(b)) for a, b in p]
        pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in xy)
        out.append(f'<path d="M{pts.replace(" ", " L")}" fill="none" stroke="{col[cid]}" stroke-width="{4 if cid == "KOR" else 2.5}" opacity="{.95 if cid == "KOR" else .55}"/>')
        for i, (x, y) in enumerate(xy):
            yr, (a, b) = d["coauth"]["years"][i], p[i]
            tip = f"{nm[cid]} {yr}  중국 {a:.1f}%" + ("" if b is None else f", 미국 {b:.1f}%") + f" (국제 공저 {rows[i][0]:,}편)"
            out.append(f'<g><circle cx="{x:.1f}" cy="{y:.1f}" r="18" fill="transparent"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{10 if i == 2 else 5}" fill="{col[cid]}" stroke="var(--surface)" stroke-width="2"/><title>{html.escape(tip)}</title></g>')
        dx, dy, an = LAB.get(cid, (18, 7, "start"))
        out.append(_t(xy[2][0] + dx, xy[2][1] + dy, nm[cid], 23, INK, an, "600"))
        if cid == "KOR":
            for i in (0, 1):
                out.append(_t(xy[i][0] + 14, xy[i][1] - 14, d["coauth"]["years"][i], 19, MUTE))
            out.append(_t(xy[2][0] + 18, xy[2][1] - 18, 2023, 19, MUTE))
    head = "<tr><th>국가</th>" + "".join(f"<th>{w} {y}</th>" for w in ("중국", "미국") for y in d["coauth"]["years"]) + "<th>국제 공저 2023(편)</th></tr>"
    body = ""
    for cid, rows in d["coauth"]["rows"].items():
        p = [_share(r) for r in rows]
        body += (f"<tr><td>{nm[cid]}</td>" + "".join(f"<td>{a:.1f}%</td>" for a, _ in p) + "".join("<td>해당 없음</td>" if b is None else f"<td>{b:.1f}%</td>" for _, b in p)
                 + f"<td>{rows[2][0]:,}</td></tr>")
    return (f'<div class="rs-fig">{_legend(d)}<div class="rs-scroll">{_svg(W, H, out)}</div></div>'
            f'<details style="margin-top:14px"><summary>표</summary><div class="tablebox"><table class="rs-t">{head}{body}</table></div></details>')


def _legend(d: dict) -> str:
    return '<div class="rs-lg">' + "".join(f'<span><i style="background:{TYPE_COL[k]}"></i>{html.escape(v)}</span>' for k, v in d["types"].items()) + "</div>"


def fig_refs(d: dict) -> str:
    """행 = 참조하는 문서의 국가, 열 = 참조되는 제도. 오른쪽 세 열 = 공동 규범과 양자 합의."""
    nm, col = _name(d), _col(d)
    rows = [c["id"] for c in d["countries"]]
    refs = {}
    for r in d["refs"]:
        refs.setdefault((r["a"], r["b"]), []).append(r)
    deg = {b: len({a for a, x in refs if x == b}) for b in rows}
    colsA = sorted([c for c in rows if c != "EU"], key=lambda b: -deg[b])
    colsB = [("G7", "G7"), ("EUN", "EU"), ("MOU", "대미 합의")]
    W, X0, CW, Y0, RH = 1500, 190, 92, 130, 56
    XB = X0 + CW * len(colsA) + 50
    BW = 136
    H = Y0 + RH * len(rows) + 66
    out = [_t(X0, 34, "모방: 타국 제도 참조", 21, SUB), _t(XB, 34, "동조화: 규범과 합의", 21, SUB)]
    out.append(f'<line x1="{X0}" y1="50" x2="{X0 + CW * len(colsA)}" y2="50" stroke="var(--line-strong)" stroke-width="1.5"/>')
    out.append(f'<line x1="{XB}" y1="50" x2="{XB + BW * 3}" y2="50" stroke="var(--line-strong)" stroke-width="1.5"/>')
    for j, b in enumerate(colsA):
        out.append(_t(X0 + CW * (j + .5), 96, nm[b], 21, INK, "middle"))
    for j, (_, n) in enumerate(colsB):
        out.append(_t(XB + BW * (j + .5), 96, n, 21, INK, "middle"))
    for i, a in enumerate(rows):
        cy = Y0 + RH * (i + .5)
        out.append(f'<line x1="0" y1="{Y0 + RH * i}" x2="{W}" y2="{Y0 + RH * i}" stroke="{GRID}" stroke-width="1"/>')
        out.append(f'<circle cx="24" cy="{cy}" r="8" fill="{col[a]}"/>' + _t(46, cy + 7, nm[a], 23, INK, "start", "600"))
        for j, b in enumerate(colsA + [k for k, _ in colsB]):
            norm = j >= len(colsA)
            cx = XB + BW * (j - len(colsA) + .5) if norm else X0 + CW * (j + .5)
            if a == b:
                out.append(f'<line x1="{cx - 8}" y1="{cy + 8}" x2="{cx + 8}" y2="{cy - 8}" stroke="var(--line-strong)" stroke-width="1.5"/>')
            hit = refs.get((a, b))
            if not hit:
                continue
            tip = html.escape(f"{nm[a]}: " + ", ".join(r["d"] for r in hit))
            mark = (f'<rect class="m" x="{cx - 10}" y="{cy - 10}" width="20" height="20" rx="3" fill="{CS}" stroke="var(--surface)" stroke-width="2"/>' if norm
                    else f'<circle cx="{cx}" cy="{cy}" r="11" fill="{CT}" stroke="var(--surface)" stroke-width="2"/>')
            g = f'<rect x="{cx - 30}" y="{cy - 26}" width="60" height="52" fill="transparent"/>{mark}<title>{tip}</title>'
            u = hit[-1]["u"]
            out.append(f'<a href="{html.escape(u)}" target="_blank" rel="noopener">{g}</a>' if u else f"<g>{g}</g>")
    yb = Y0 + RH * len(rows)
    out.append(f'<line x1="0" y1="{yb}" x2="{W}" y2="{yb}" stroke="var(--line-strong)" stroke-width="1.5"/>')
    out.append(_t(24, yb + 42, "참조한 곳", 21, SUB))
    for j, b in enumerate(colsA):
        out.append(_t(X0 + CW * (j + .5), yb + 42, deg[b], 23, INK, "middle", "600"))
    for j, (k, _) in enumerate(colsB):
        out.append(_t(XB + BW * (j + .5), yb + 42, len({a for a, x in refs if x == k}), 23, INK, "middle", "600"))
    return f'<div class="rs-fig rs-scroll">{_svg(W, H, out)}</div>'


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
    figs = [fig_frame(), fig_stages(d), fig_matrix(d), fig_coauth(d), fig_refs(d), tab_korea(d)]
    body = "".join(_panel(T[f"{i} 제목"], f, "rs-wide", f"rs-{i}") for i, f in enumerate(figs, 1))
    crit = "".join("<p>" + html.escape(x) + "</p>" for x in T["기준"])
    co = [("NCSES(2025), Discovery: R&D Activity and Research Publications, Table SDISC-70", d["coauth"]["src"])]
    st = [(c["ko"], [(f'{r["ym"]}  {STEP[r["k"]][0]}: {r["n"]}' + (f' ({r["alt"]})' if r["alt"] else ""), r["u"]) for r in d["stages"] if r["c"] == c["id"]]) for c in d["countries"]]
    box = lambda name, inner, op="": f'<details{op} style="margin-top:10px"><summary>{name}</summary><div class="rs-src" style="margin-top:8px">{inner}</div></details>'
    body += _panel("기준과 출처", box("기준", crit) + box("출처: 그림 2", _srcs(st)) + box("출처: 그림 3", _srcs(_doc_sources(d))) + box("출처: 그림 4", _srcs([("공저", co)]))
                   + box("출처: 그림 5", _srcs(_ref_sources(d))))
    hero = (f'<span class="eyebrow">Panel 5</span><h1>{html.escape(T["제목"])}</h1><p class="rs-tags">'
            + "".join(f'<span>#{html.escape(t)}</span>' for t in T["태그"]) + "</p>")
    print(f"[research_security_site] 국가 {len(d['countries'])}개, 정책 문서 {len(d['docs'])}건, 참조 {len(d['refs'])}건, 제도 시점 {len(d['stages'])}건")
    return [{"file": "research_security.html", "panel": "5", "title": "Research Security · SKL", "hero": hero, "head": "\n" + STYLE,
             "body": body, "current": "research_security.html", "asof": d["as_of"]}]
