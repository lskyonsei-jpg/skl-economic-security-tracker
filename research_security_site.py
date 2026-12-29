"""패널 5 Research Security (research_security.html) — 연구안보의 국가 비교(2026-12-29 개편).

그림 1. 위협, 전략, 거버넌스의 네 칸 세 개와 네 유형. 국가를 고르면 세 칸의 위치와 판정 근거가 함께 바뀐다.
그림 2. 중국, 미국과의 공저 비중(2003, 2013, 2023). 위험 노출도의 대리 지표.
그림 3. 정책 문서의 상호 참조. 다른 나라 제도의 참조와 공동 규범, 양자 합의.
그림 4. 정책 문서의 전개(문서 단위, 세 요소).
그림 5. 국제 프레임워크의 이동(가설).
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
CT, CS, CG = "var(--coral)", "var(--mint)", "var(--title)"   # 위협, 전략, 거버넌스
STAGE = {"T": ("위협", CT), "S": ("전략", CS), "G": ("거버넌스", CG)}
TYPE_COL = {"A": "#d94a3a", "B": "#b09a00", "C": "#3987e5", "D": "#12a594"}   # 유형 색. 모든 그림에서 국가 색으로 쓴다
LANES = [("safety", "안전", "Safety", "사고, 부정", "rgba(156,200,255,.035)"), ("security", "보안", "Security", "오용, 절취", "rgba(156,200,255,.07)"), ("nsec", "안보", "National security", "외국 국가", "rgba(156,200,255,.115)")]
# 축: (키, 이름, 가로 기준, (왼쪽, 오른쪽), 세로 기준, (아래, 위))
AXES = [("t", "위협", "상실 대상", ("안보 중심", "경제안보 포함"), "위협 주체", ("비지목", "특정국 지목")),
        ("s", "전략", "보호 범위", ("연구 전반", "지정 분야"), "대응 방식", ("위험관리", "제한")),
        ("g", "거버넌스", "판단 주체", ("연구기관", "정부"), "구속력", ("권고", "의무"))]

TEXT = {
    "제목": "연구안보의 국가 비교",
    "태그": ["위협, 전략, 거버넌스", "모방과 동조화"],
    "1 제목": "위협, 전략, 거버넌스의 국가 유형",
    "2 제목": "중국, 미국과의 공동연구 비중",
    "3 제목": "정책 문서의 상호 참조",
    "4 제목": "주요국 정책 문서의 전개",
    "5 제목": "국제 프레임워크의 이동(가설)",
    "기준": [
        "그림 1. 상실 대상은 연구안보의 정의나 목적에 경제안보나 경제적 이익이 있으면 경제안보 포함, 피해의 결과로만 언급하면 안보 중심이다. 위협 주체는 법률, 연구안보 문서, 국가전략, 정보기관 가운데 하나라도 국가를 지목하면 특정국 지목이다.",
        "그림 1. 대응 방식은 정해진 조건에 걸리면 자금이나 접근을 거부하는 경우 제한, 위험을 줄이는 조치를 갖추면 진행하는 경우 위험관리다. 판단 주체는 개별 사안을 판단하는 쪽이고, 구속력은 법률이나 연구비 조건이면 의무다.",
        "그림 1. 유형은 전략의 네 칸이다. 판정은 예비이며 두 번째 판정자의 검토 전이다. 속 빈 표시는 기준을 바꾸면 칸이 달라지는 국가다. 칸 안의 위치에는 뜻이 없다.",
        "그림 2. 분모는 해당국의 국제 공저 논문 전체다(NCSES, Scopus, 전체 계수). 한 논문에 두 나라가 함께 있으면 양쪽에 센다. EU 전체 값은 자료에 없다.",
        "그림 3. 공식 문서가 다른 나라의 제도를 사례로 명시한 경우를 제도 참조로, G7과 EU의 규범이나 미국과의 연구안보 협력 합의를 언급한 경우를 규범과 합의로 표시했다. 참조는 모방의 정황이며 모방의 증거로 확정하지 않는다. 확인한 문서에 한하므로 빈칸은 참조가 없다는 뜻이 아니다.",
        "그림 4. 판결과 유출 사건은 뺐다. 속 빈 표시는 원문 확인 전이거나 2차 자료로 확인한 문서다. 2017년 이전은 간격을 줄였다.",
        "그림 5. 문서는 연구자가 고른 표본이다. 속 빈 원은 연구 활동을 대상으로 삼지 않아 첫 문서에서 뺐다. 가설 검증에는 전수 코딩이 필요하다.",
    ],
}

SOURCES_FIG2 = [
    ("국제 프레임워크", [("WHO(2020), Laboratory biosafety manual, 4th ed., Foreword(1983 초판)", "https://iris.who.int/server/api/core/bitstreams/41034b03-94b4-4fd6-9c6b-7662117127ac/content"),
                    ("CBD, Cartagena Protocol on Biosafety", "https://www.cbd.int/doc/legal/cartagena-protocol-en.pdf"),
                    ("WCRIF, Singapore Statement on Research Integrity", "https://www.wcrif.org/guidance/singapore-statement"),
                    ("National Academies(2017), Dual Use Research of Concern in the Life Sciences, Ch.1(핑크 보고서)", "https://www.ncbi.nlm.nih.gov/books/n/nap24761/ch1"),
                    ("WHO(2013), Report of the WHO Informal Consultation on Dual Use Research of Concern", "https://cdn.who.int/media/docs/default-source/research-for-health/durc_feb2013_full_mtg_report.pdf"),
                    ("G7(2021), G7 2021 Research Compact", "https://www.gov.uk/government/publications/g7-2021-research-compact/g7-2021-research-compact"),
                    ("WHO(2022), Global guidance framework for the responsible use of the life sciences", "https://iris.who.int/server/api/core/bitstreams/4f495bfb-769a-458a-92e3-ea6d3e37d749/content"),
                    ("OECD(2022), Integrity and security in the global research ecosystem", "https://www.oecd.org/en/publications/integrity-and-security-in-the-global-research-ecosystem_1c416f43-en.html"),
                    ("G7 SIGRE(2022), Common Values and Principles on Research Security and Research Integrity", "https://science.gc.ca/site/science/en/safeguarding-your-research/general-information-research-security/international-research-security-resources/g7-common-values-and-principles-research-security-and-research-integrity"),
                    ("G7 SIGRE(2024), Best Practices for Secure and Open Research", "https://www.science.gc.ca/site/science/en/safeguarding-your-research/general-information-research-security/international-research-security-resources/g7-best-practices-secure-and-open-research")]),
]

STYLE = """<style>
.rs-fig svg { display: block; width: 100%; height: auto; }
.rs-tags { display: flex; flex-wrap: wrap; gap: 6px 22px; }
.rs-src p { margin: 0 0 8px; line-height: 1.7; }
.rs-wide .wrap { max-width: min(1700px, calc(100vw - 32px)); }
.rs-pick { display: grid; grid-template-columns: repeat(4, auto); justify-content: start; gap: 14px 44px; margin: 0 0 26px; }
.rs-pick b { display: flex; align-items: center; gap: 10px; margin: 0 0 8px; font-weight: 600; }
.rs-pick i { width: 13px; height: 13px; border-radius: 50%; }
.rs-pick div div { display: flex; flex-wrap: wrap; gap: 6px; }
.rs-pick button { padding: 6px 15px; border: 1px solid var(--line-strong); border-radius: 999px; background: none; color: var(--ink-2); font: inherit; cursor: pointer; }
.rs-pick button:hover { color: var(--title); border-color: var(--muted); }
.rs-pick button[aria-pressed="true"] { background: #f5f8fc; color: #05070a; border-color: #f5f8fc; }
.rs-pick button:focus-visible { outline: 2px solid var(--mint); outline-offset: 2px; }
.rs-3 { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 34px; }
.rs-3 h3 { margin: 0 0 12px; }
.rs-3 .why { margin: 16px 0 0; min-height: 5.2em; }
.rs-3 .why p { margin: 0 0 4px; }
.rs-3 .why .alt { color: var(--muted); }
.rs-c { cursor: pointer; }
.rs-c.off { opacity: .5; }
.rs-c .ring { opacity: 0; }
.rs-c.on .ring { opacity: 1; }
.rs-lg { display: flex; flex-wrap: wrap; gap: 4px 26px; margin: 0 0 14px; color: var(--ink-2); }
.rs-lg i { display: inline-block; width: 13px; height: 13px; margin-right: 9px; border-radius: 50%; vertical-align: -1px; }
.rs-lg i.sq { border-radius: 2px; }
.rs-lg i.o { background: none; border: 2.5px solid var(--ink-2); }
.rs-fig a:hover circle, .rs-fig a:hover rect.m, .rs-fig a:focus circle { stroke: #fff; }
.rs-t td, .rs-t th { white-space: nowrap; }
.rs-t td + td, .rs-t th + th { text-align: right; }
body:not(.ln) :is(.rs-pick, .rs-pick *, .rs-3 .why, .rs-3 .why *) { font-size: 15pt !important; }
body:not(.ln) :is(.rs-lg, .rs-lg *, .rs-3 .why .alt, .rs-t *) { font-size: 13pt !important; }
@media (max-width: 1100px) { .rs-3 { grid-template-columns: 1fr; } .rs-3 > div { max-width: 560px; } .rs-3 .why { min-height: 0; } .rs-pick { grid-template-columns: 1fr 1fr; } }
@media (max-width: 760px) { .rs-pick { grid-template-columns: 1fr; } .rs-scroll { overflow-x: auto; } .rs-scroll svg { width: 1000px !important; min-width: 1000px; max-width: none !important; } }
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


def _tip(d: dict, extra: str = "") -> str:
    return "<title>" + html.escape(f'{d["ym"]}  {d["t"]}{extra}') + "</title>"


def _name(d: dict) -> dict:
    return {c["id"]: c["ko"] for c in d["countries"]}


def _col(d: dict) -> dict:
    return {c["id"]: TYPE_COL[c["type"]] for c in d["countries"]}


def fig_types(d: dict) -> str:
    """네 칸 세 개. 단추나 점을 누르면 같은 국가가 세 칸에서 함께 밝아지고 아래 근거가 바뀐다."""
    first = "KOR"
    pick = ""
    for k, name in d["types"].items():
        btn = "".join(f'<button type="button" data-c="{c["id"]}" aria-pressed="{"true" if c["id"] == first else "false"}">{c["ko"]}</button>'
                      for c in d["countries"] if c["type"] == k)
        pick += f'<div><b><i style="background:{TYPE_COL[k]}"></i>{html.escape(name)}</b><div>{btn}</div></div>'
    W, L, TOP, CW, CH = 520, 44, 6, 236, 190
    H = TOP + 2 * CH + 72
    cols = ""
    for key, name, xn, xs, yn, ys in AXES:
        out = []
        for cx in (0, 1):
            for cy in (0, 1):   # cy 1 = 위
                x, y = L + cx * CW, TOP + (1 - cy) * CH
                here = [c for c in d["countries"] if c[key] == [cx, cy]]
                out.append(f'<rect x="{x}" y="{y}" width="{CW}" height="{CH}" fill="{"var(--surface-2)" if here else "var(--surface)"}" stroke="{GRID}" stroke-width="1.5"/>')
                out.append(_t(x + CW - 14, y + CH - 14, len(here), 21, MUTE, "end"))
                for i, c in enumerate(here):
                    px, py = x + 22 + (i % 2) * 112, y + 36 + (i // 2) * 48
                    col = TYPE_COL[c["type"]]
                    alt = key in c["alt"]
                    fill = "var(--surface-2)" if alt else col
                    st = "" if c["id"] == first else " off"
                    out.append(f'<g class="rs-c{" on" if c["id"] == first else st}" data-c="{c["id"]}"><rect x="{px - 18}" y="{py - 24}" width="106" height="46" fill="transparent"/>'
                               f'<circle class="ring" cx="{px}" cy="{py}" r="14" fill="none" stroke="#f5f8fc" stroke-width="2"/>'
                               f'<circle cx="{px}" cy="{py}" r="8" fill="{fill}" stroke="{col}" stroke-width="3"/>' + _t(px + 17, py + 7, c["ko"], 20, INK) + "</g>")
        for i in (0, 1):
            out.append(_t(L + CW * (i + .5), TOP + 2 * CH + 30, xs[i], 21, SUB, "middle"))
            yy = TOP + CH * (1.5 - i)
            out.append(f'<text x="26" y="{yy}" font-size="21" fill="{SUB}" text-anchor="middle" transform="rotate(-90 26 {yy})">{ys[i]}</text>')
        out.append(_t(L + CW, TOP + 2 * CH + 62, f"{xn}(가로), {yn}(세로)", 19, MUTE, "middle"))
        why = "".join(f'<div data-c="{c["id"]}"{"" if c["id"] == first else " hidden"}><p>{html.escape(c["why"][key])}</p>'
                      + (f'<p class="alt">{html.escape(c["alt"][key])}</p>' if key in c["alt"] else "") + "</div>" for c in d["countries"])
        cols += f'<div><h3>{name}</h3>{_svg(W, H, out)}<div class="why" aria-live="polite">{why}</div></div>'
    js = ('<script>(function(r){var b=r.querySelectorAll("button"),g=r.querySelectorAll(".rs-c"),w=r.querySelectorAll(".why>div");'
          'function s(c){b.forEach(function(e){e.setAttribute("aria-pressed",e.dataset.c===c)});g.forEach(function(e){var o=e.dataset.c===c;e.classList.toggle("on",o);e.classList.toggle("off",!o)});'
          'w.forEach(function(e){e.hidden=e.dataset.c!==c})}b.forEach(function(e){e.addEventListener("click",function(){s(e.dataset.c)})});'
          'g.forEach(function(e){e.addEventListener("click",function(){s(e.dataset.c)})})})(document.getElementById("rs-types"));</script>')
    return f'<div id="rs-types" class="rs-fig"><div class="rs-pick">{pick}</div><div class="rs-lg"><span><i class="o"></i>기준에 따라 달라지는 판정</span></div><div class="rs-3">{cols}</div></div>{js}'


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
    out = [_t(X0, 34, "제도 참조", 21, SUB), _t(XB, 34, "규범과 합의", 21, SUB)]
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


def fig_docs(d: dict) -> str:
    """국가마다 위협, 전략, 거버넌스 세 줄. 문서 하나가 여러 요소를 담으면 세로로 잇는다."""
    W, X0, XB, X1, Y0, RH = 1500, 180, 380, 1470, 70, 96
    rows = [c["id"] for c in d["countries"]]
    nm, col = _name(d), _col(d)

    def sx(ym: str) -> float:
        y, _, m = ym.partition(".")
        v = int(y) + ((int(m) - .5) / 12 if m else .5)
        return X0 + (v - 2007) / 11 * (XB - X0) if v < 2018 else XB + (v - 2018) / 9 * (X1 - XB)

    H = Y0 + RH * len(rows) + 10
    out = []
    for y in [2007, 2011] + list(range(2018, 2027)):
        x = sx(f"{y}.01")
        out.append(f'<line x1="{x:.1f}" y1="{Y0 - 10}" x2="{x:.1f}" y2="{H - 10}" stroke="{GRID}" stroke-width="1"/>')
        out.append(_t(x, Y0 - 24, y, 21, SUB, "start"))
    for i, c in enumerate(rows):
        top = Y0 + RH * i
        out.append(f'<line x1="0" y1="{top}" x2="{W}" y2="{top}" stroke="var(--line-strong)" stroke-width="1"/>')
        out.append(f'<circle cx="24" cy="{top + RH / 2}" r="8" fill="{col[c]}"/>' + _t(46, top + RH / 2 + 7, nm[c], 23, INK, "start", "600"))
        ly = {k: top + 22 + 26 * n for n, k in enumerate("TSG")}
        last = {}
        for r in [r for r in d["docs"] if r["c"] == c]:
            x = sx(r["ym"])
            while any(abs(x - last.get(k, -99)) < 19 for k in r["k"]):
                x += 4
            for k in r["k"]:
                last[k] = x
            g = ""
            if len(r["k"]) > 1:
                g += f'<line x1="{x:.1f}" y1="{ly[r["k"][0]]}" x2="{x:.1f}" y2="{ly[r["k"][-1]]}" stroke="{MUTE}" stroke-width="2"/>'
            for k in r["k"]:
                sc = STAGE[k][1]
                g += f'<circle cx="{x:.1f}" cy="{ly[k]}" r="8" fill="{"var(--surface)" if r["sec"] else sc}" stroke="{sc}" stroke-width="2.5"/>'
            tip = html.escape(f'{r["ym"]}  {r["n"]}' + (f' ({r["org"]})' if r["org"] else "") + f'  {r["note"]}')
            g += f'<rect x="{x - 10:.1f}" y="{top + 8}" width="20" height="{RH - 16}" fill="transparent"/><title>{tip}</title>'
            out.append(f'<a href="{html.escape(r["u"])}" target="_blank" rel="noopener">{g}</a>')
    lg = ('<div class="rs-lg">' + "".join(f'<span><i style="background:{STAGE[k][1]}"></i>{STAGE[k][0]}</span>' for k in "TSG")
          + '<span><i class="o"></i>원문 확인 전 또는 2차 자료</span></div>')
    return f'<div class="rs-fig">{lg}<div class="rs-scroll">{_svg(W, H, out)}</div></div>'


def fig_frameworks(d: dict) -> str:
    W = 1500
    X0, X1 = 250, 1440
    lo, hi = 1970, 2027
    sx = lambda y: X0 + (y - lo) / (hi - lo) * (X1 - X0)
    H_LANE = {"safety": 150, "security": 190, "nsec": 250}
    TOP = 130
    top, LY = {}, {}
    y = TOP
    for key, *_ in LANES:
        top[key], LY[key] = y, y + 46
        y += H_LANE[key] + 10
    H = y + 50
    out: list[str] = []
    for key, ko, en, src, col in LANES:
        out.append(f'<rect x="0" y="{top[key]}" width="{W}" height="{H_LANE[key]}" fill="{col}"/>')
        out.append(_t(28, top[key] + 52, ko, 34, INK, weight="700"))
        out.append(_t(28, top[key] + 80, en, 19, SUB))
        out.append(_t(28, top[key] + 106, src, 19, MUTE))
    for yr in range(1970, 2030, 10):
        x = sx(yr)
        out.append(f'<line x1="{x:.1f}" y1="{TOP - 6}" x2="{x:.1f}" y2="{y - 10}" stroke="var(--line)" stroke-width="2"/>')
        out.append(_t(x, TOP - 14, yr, 20, SUB, "middle"))
    items = d["frameworks"]
    first = {}
    for it in items:
        if it.get("hollow"):
            continue
        if it["lane"] not in first or it["y"] < first[it["lane"]]["y"]:
            first[it["lane"]] = it
    order = [first[k] for k in ("safety", "security", "nsec")]
    # 줄별 첫 문서 간격(위쪽 띠)
    RY = 62
    for a_, b_ in zip(order, order[1:]):
        xa, xb = sx(a_["y"]), sx(b_["y"]) + (-8 if b_["lane"] == "nsec" else 0)
        out.append(f'<line x1="{xa:.1f}" y1="{RY}" x2="{xb:.1f}" y2="{RY}" stroke="{CT}" stroke-width="3"/>')
        out.append(f'<circle cx="{xa:.1f}" cy="{RY}" r="6" fill="{CT}"/><circle cx="{xb:.1f}" cy="{RY}" r="6" fill="{CT}"/>')
        mx = (xa + xb) / 2
        out.append(f'<rect x="{mx - 40:.1f}" y="{RY - 18}" width="80" height="36" rx="18" fill="var(--surface)" stroke="{CT}" stroke-width="2.5"/>')
        out.append(_t(mx, RY + 7, f'{b_["y"] - a_["y"]}년', 22, CT, "middle", "700"))
    # 라벨: 이름 -> (행, 정렬, 가로 비킴). 행은 점 아래 첫 줄이 0, 30px씩 내려간다.
    place = {
        "아실로마 회의": (0, "middle", 0), "WHO 생물안전 지침": (1, "middle", 0), "카르타헤나 의정서": (0, "middle", 0), "싱가포르 선언": (0, "middle", 0),
        "핑크 보고서": (0, "end", 0), "WHO 이중용도 협의": (0, "middle", 0), "G7 연구 컴팩트": (1, "end", 0), "WHO 생명과학 지침": (2, "end", 10),
        "바세나르 체제": (0, "middle", 0), "OECD 보고서": (0, "end", -8), "G7 공통 가치와 원칙": (1, "end", 8), "EU 경제안보 전략": (2, "end", 0),
        "G7 모범 사례": (3, "end", -8), "EU 이사회 권고": (4, "end", 8),
    }
    for it in items:
        cy = LY[it["lane"]]
        row, anc, nx = place[it["n"]]
        x = sx(it["y"]) + nx
        ty = cy + 46 + row * 30
        hollow = it.get("hollow")
        fill, stroke = ("var(--surface)", INK) if hollow else (INK, "var(--surface)")
        out.append(f'<line x1="{x:.1f}" y1="{cy}" x2="{x:.1f}" y2="{ty - 23}" stroke="{MUTE}" stroke-width="1.5"/>')
        if it is first.get(it["lane"]):
            out.append(f'<circle cx="{x:.1f}" cy="{cy}" r="22" fill="none" stroke="{CT}" stroke-width="3"/>')
        out.append(f'<g><circle cx="{x:.1f}" cy="{cy}" r="14" fill="{fill}" stroke="{stroke}" stroke-width="{3 if hollow else 2.5}"/>{_tip(it)}</g>')
        tx = x + (-8 if anc == "end" else 0)
        out.append(f'<text x="{tx:.1f}" y="{ty:.1f}" font-size="20" fill="{INK}" text-anchor="{anc}">{html.escape(it["n"])}'
                   f'<tspan fill="{MUTE}" font-size="17" dx="8">{it["y"]}</tspan></text>')
    out.append(f'<circle cx="34" cy="{H - 26}" r="11" fill="var(--surface)" stroke="{INK}" stroke-width="3"/>')
    out.append(_t(54, H - 19, "연구를 대상으로 하지 않은 체제", 19, SUB))
    out.append(f'<circle cx="420" cy="{H - 26}" r="13" fill="none" stroke="{CT}" stroke-width="3"/>')
    out.append(_t(444, H - 19, "줄별 첫 문서", 19, SUB))
    return _svg(W, int(H), out)


def _panel(title: str, inner: str, cls: str = "") -> str:
    return ('<section class="section' + (' ' + cls if cls else '') + '"><div class="wrap"><div class="panel"><div class="panel-head"><span class="panel-title">'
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
    body = (_panel(T["1 제목"], fig_types(d), "rs-wide") + _panel(T["2 제목"], fig_coauth(d), "rs-wide") + _panel(T["3 제목"], fig_refs(d), "rs-wide")
            + _panel(T["4 제목"], fig_docs(d), "rs-wide") + _panel(T["5 제목"], f'<div class="rs-fig rs-scroll">{fig_frameworks(d)}</div>', "rs-wide"))
    crit = "".join("<p>" + html.escape(x) + "</p>" for x in T["기준"])
    co = [("NCSES(2025), Discovery: R&D Activity and Research Publications, Table SDISC-70", d["coauth"]["src"])]
    box = lambda name, inner, op="": f'<details{op} style="margin-top:10px"><summary>{name}</summary><div class="rs-src" style="margin-top:8px">{inner}</div></details>'
    body += _panel("기준과 출처", box("기준", crit) + box("출처: 그림 1, 4", _srcs(_doc_sources(d))) + box("출처: 그림 2", _srcs([("공저", co)]))
                   + box("출처: 그림 3", _srcs(_ref_sources(d))) + box("출처: 그림 5", _srcs(SOURCES_FIG2)))
    hero = (f'<span class="eyebrow">Panel 5</span><h1>{html.escape(T["제목"])}</h1><p class="rs-tags">'
            + "".join(f'<span>#{html.escape(t)}</span>' for t in T["태그"]) + "</p>")
    print(f"[research_security_site] 국가 {len(d['countries'])}개, 정책 문서 {len(d['docs'])}건, 참조 {len(d['refs'])}건, 국제 문서 {len(d['frameworks'])}건")
    return [{"file": "research_security.html", "panel": "5", "title": "Research Security · SKL", "hero": hero, "head": "\n" + STYLE,
             "body": body, "current": "research_security.html", "asof": d["as_of"]}]
