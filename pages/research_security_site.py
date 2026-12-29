"""패널 5 Research Security (research_security.html) — 연구안보 연구 확장(2026-12-21).

그림 1. 주요국 연구안보의 전개: x = 연도, y = 국가. 원 색 = 위협 인식 → 전략 → 거버넌스, 세 시점.
그림 2. 국제 프레임워크의 이동(가설): 안전 → 보안 → 안보 세 줄에 국제 문서를 놓고 줄별 첫 문서 간격을 잰다.
자료: data/seed/research_security/research_security_20261221.json. 시점은 연도 단위이고 월과 근거 문서는 원에 마우스를 올리면 나온다.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

SEED = Path(__file__).resolve().parents[1] / "data" / "seed" / "research_security" / "research_security_20261221.json"
FONT = "'Pretendard Variable','Malgun Gothic','Noto Sans KR','Apple SD Gothic Neo',sans-serif"
INK, SUB, MUTE, GRID = "var(--title)", "var(--ink-2)", "var(--muted)", "var(--line)"
CT, CS, CG = "var(--coral)", "var(--mint)", "var(--title)"   # 위협, 전략, 거버넌스
STAGE = {"T": ("위협", CT), "S": ("전략", CS), "G": ("거버넌스", CG)}
GROUPS = {"A": "포괄·고강도 방어형", "B": "표적·수단연계형", "C": "신중·자율관리형", "D": "시사점"}
BAND = {"A": "var(--surface-2)", "B": "var(--surface)", "C": "var(--surface-2)", "D": "var(--surface)"}
LANES = [("safety", "안전", "Safety", "사고·부정", "rgba(156,200,255,.035)"), ("security", "보안", "Security", "오용·절취", "rgba(156,200,255,.07)"), ("nsec", "안보", "National security", "외국 국가", "rgba(156,200,255,.115)")]

TEXT = {
    "제목": "연구안보의 전개와 국제 프레임워크",
    "태그": ["위협에서 전략, 거버넌스로", "안전에서 보안, 안보로"],
    "1 제목": "주요국 연구안보의 전개",
    "2 제목": "국제 프레임워크의 이동(가설)",
    "기준 1": "대상은 주요국 연구안보 비교(2026.12.09)의 6개국과 한국이다. 묶음은 그 발표의 안보화 경계 유형을 따랐고 한국은 시사점으로 따로 둔다.",
    "기준 2": "위협은 정부가 연구 부문을 겨냥한 외국의 절취, 간섭, 영향 공작을 공식 문서나 성명으로 처음 적시한 시점이다. 전략은 그 위협에 대응하는 국가 단위 정책 문서나 지침, 거버넌스는 의무, 기관, 법령, 연구비 요건으로 제도화한 시점이다. 나라마다 가장 이른 문서 하나를 골랐고 그 밖의 문서는 코드로 매기지 않았다.",
    "기준 3": "시점은 연도로 읽고, 같은 해 두 원은 서로 비켜 그렸다. 월과 근거 문서는 원에 마우스를 올리면 나온다. 오른쪽 숫자는 위협에서 거버넌스까지 걸린 햇수다.",
    "기준 4": "일본의 위협은 2021.04 대응 방침이 근거로 든 통합이노베이션전략 2020(2020.07)으로 잡았다. 방침 본문은 새로운 리스크를 지적하고 이 전략과 과학기술·이노베이션 기본계획을 근거로 들지만, 2020.07 전략의 원문은 읽지 않았다. 네덜란드 거버넌스는 2022년 한 해로만 확인했다.",
    "기준 5": "국제 프레임워크는 국제기구, G7, EU 문서와 학계 보고서 중 연구 활동의 위험을 다룬 것을 연구자가 골랐다. 전수 코딩이 아니므로 표본이다. 줄은 위험의 원천으로 나눈다. 안전은 사고와 부정행위, 보안은 오용과 절취, 안보는 외국 국가와 국가·경제안보다.",
    "기준 6": "속 빈 원은 안보 줄의 기존 수출통제 체제로, 연구 활동 자체를 대상으로 삼지 않아 첫 문서에서 뺐다. 줄별 첫 문서 간격은 이 표본에서만 성립하며, 가설 검증에는 전수 코딩이 필요하다.",
}

SOURCES_FIG1 = [
    ("미국", [("CRS(2025), Federal Research Security Policies: Background and Issues for Congress, R48541", "https://www.congress.gov/crs-product/R48541"),
              ("H.R.4346, CHIPS and Science Act, Subtitle D", "https://www.congress.gov/bill/117th-congress/house-bill/4346")]),
    ("영국", [("NPSA, Trusted Research Guidance for Academics", "https://www.npsa.gov.uk/system/files/NPSA%20TR%20Guidance%20for%20Academics_2025.pdf"),
              ("Universities UK(2020), Managing risks in internationalisation: security related issues", "https://www.universitiesuk.ac.uk/sites/default/files/uploads/Reports/managing-risks-in-internationalisation.pdf"),
              ("UK Government(2023), Government Response to the ISC report 'China'", "https://www.gov.uk/government/publications/government-response-to-the-isc-china-report/government-response-to-the-intelligence-and-security-committee-of-parliament-report-china-html")]),
    ("네덜란드", [("AIVD(2019), Jaarverslag 2018", "https://www.aivd.nl/site/binaries/site-content/collections/documents/2019/04/02/jaarverslag-aivd-2018/AIVD+jaarverslag+2018.pdf"),
                ("Clingendael(2024), Dutch collaboration with PhD students sponsored by the China Scholarship Council", "https://www.clingendael.org/sites/default/files/2024-03/Report_Dutch_Collaboration_with_CSC_PhD_students_final.pdf"),
                ("RVO, National Contact Point for Knowledge Security", "https://english.rvo.nl/topics/national-contact-point-knowledge-security")]),
    ("캐나다", [("Public Safety Canada(2021), Research Security Information Update, May 2021", "https://www.publicsafety.gc.ca/cnt/rsrcs/pblctns/2021-rsi-psr-ma/index-en.aspx"),
              ("House of Commons Committee(2024), The Security of Research Partnerships Between Canadian Universities, Research Institutions and Foreign Entities", "https://publications.gc.ca/collections/collection_2024/parl/xc79-1/XC79-1-1-441-10-eng.pdf"),
              ("Public Safety Canada(2024), Parliamentary Committee Notes: Research Security in Canada", "https://www.publicsafety.gc.ca/cnt/trnsprnc/brfng-mtrls/prlmntry-bndrs/20240813/03-en.aspx")]),
    ("일본", [("統合イノベーション戦略推進会議(2021.4.27), 研究インテグリティの確保に係る対応方針について", "https://www.mext.go.jp/content/20211201-mxt_kagkoku-000019002_1.pdf"),
              ("内閣府(2025), 研究セキュリティの確保に関する取組のための手順書", "https://www8.cao.go.jp/cstp/kokusaiteki/integrity/yushikisha/guidelines_v1.pdf")]),
    ("EU", [("European Commission(2021), Europe's global approach to cooperation in R&I", "https://ec.europa.eu/commission/presscorner/detail/en/ip_21_2465"),
            ("European Commission(2023), An EU approach to enhance economic security", "https://ec.europa.eu/commission/presscorner/api/files/document/print/en/ip_23_3358/IP_23_3358_EN.pdf"),
            ("Council of the EU(2024), Council Recommendation of 23 May 2024 on enhancing research security", "https://eur-lex.europa.eu/eli/C/2024/3510/oj/eng")]),
    ("한국", [("과학기술정보통신부(2023.8.24), 보도자료: 대학 연구보안 간담회", "https://www.msit.go.kr/ssm/file/fileDown.do?atchFileNo=42667&fileOrd=3"),
              ("과학기술정보통신부(2024.2.23), 보도자료: 현장과 함께 국가연구자산보호 방안 모색", "https://www.msit.go.kr/ssm/file/fileDown.do?atchFileNo=44519&fileOrd=3"),
              ("국가연구개발혁신법 21조", "https://www.law.go.kr/LSW//lsLinkCommonInfo.do?chrClsCd=010202&lsJoLnkSeq=1027220825")]),
]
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


def fig_countries(d: dict) -> str:
    W, X0, X1, Y0 = 1500, 330, 1330, 120
    lo, hi = 2017.5, 2026.9
    sx = lambda y: X0 + (y - lo) / (hi - lo) * (X1 - X0)
    rows = d["countries"]
    RH, GAP = 84, 18
    ys, y, prev = [], Y0, None
    for r in rows:
        if prev and r["grp"] != prev:
            y += GAP
        ys.append(y)
        y += RH
        prev = r["grp"]
    H = int(y + 30)
    out: list[str] = []
    # 묶음 배경
    for g in GROUPS:
        idx = [i for i, r in enumerate(rows) if r["grp"] == g]
        if not idx:
            continue
        top, bot = ys[idx[0]], ys[idx[-1]] + RH
        out.append(f'<rect x="0" y="{top}" width="{W}" height="{bot - top}" fill="{BAND[g]}"/>')
        out.append(_t(28, top + 30, GROUPS[g], 18, MUTE))
    # 연도 눈금
    for yr in range(2018, 2027):
        x = sx(yr + 0.5)
        out.append(f'<line x1="{x:.1f}" y1="{Y0 - 14}" x2="{x:.1f}" y2="{y - 6}" stroke="{GRID}" stroke-width="1"/>')
        out.append(_t(x, Y0 - 24, yr, 20, SUB, "middle"))
    # 범례
    lx = 28
    for k in "TSG":
        name, col = STAGE[k]
        out.append(f'<circle cx="{lx + 12}" cy="48" r="12" fill="{col}"/>')
        out.append(_t(lx + 32, 55, name, 22, INK, weight="600"))
        lx += 32 + 24 * len(name) + 18
        if k != "G":
            out.append(_t(lx - 8, 55, "→", 22, MUTE, "middle"))
            lx += 22
    out.append(_t(1472, Y0 - 24, "위협→거버넌스", 18, MUTE, "end"))
    for r, ry in zip(rows, ys):
        cy = ry + RH / 2 + 8
        out.append(_t(210, cy + 8, r["ko"], 26, INK, "start", "600"))
        pts = {s["k"]: s for s in r["st"]}
        xs = {k: sx(pts[k]["y"] + 0.5) for k in "TSG"}
        # 같은 해 두 원은 서로 비켜 놓는다
        for a, b in (("T", "S"), ("S", "G")):
            if pts[a]["y"] == pts[b]["y"]:
                xs[a] -= 13
                xs[b] += 13
        out.append(f'<line x1="{xs["T"]:.1f}" y1="{cy:.1f}" x2="{xs["G"]:.1f}" y2="{cy:.1f}" stroke="{MUTE}" stroke-width="2.5"/>')
        for k in "TSG":
            s, (name, col) = pts[k], STAGE[k]
            out.append(f'<g><circle cx="{xs[k]:.1f}" cy="{cy:.1f}" r="16" fill="{col}" stroke="var(--surface)" stroke-width="2.5"/>{_tip(s, "  [" + name + "]")}</g>')
        lag = pts["G"]["y"] - pts["T"]["y"]
        out.append(_t(1472, cy + 8, f"{lag}년", 24, INK, "end", "600"))
    return _svg(W, H, out)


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


def build(out: Path) -> list[dict]:
    if not SEED.is_file():
        return []
    d = load()
    (out / "research_security.json").write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    T = TEXT
    sec1 = _panel(T["1 제목"], f'<div class="rs-fig">{fig_countries(d)}</div>', "rs-wide")
    sec2 = _panel(T["2 제목"], f'<div class="rs-fig">{fig_frameworks(d)}</div>', "rs-wide")
    crit = "".join("<p>" + html.escape(T[f"기준 {i}"]) + "</p>" for i in range(1, 7))
    sec3 = _panel("기준과 출처", f'<details><summary>기준</summary><div class="rs-src" style="margin-top:8px">{crit}</div></details>'
                  f'<details open style="margin-top:10px"><summary>출처: 그림 1</summary><div class="rs-src" style="margin-top:8px">{_srcs(SOURCES_FIG1)}</div></details>'
                  f'<details open style="margin-top:10px"><summary>출처: 그림 2</summary><div class="rs-src" style="margin-top:8px">{_srcs(SOURCES_FIG2)}</div></details>')
    hero = (f'<span class="eyebrow">Panel 5</span><h1>{html.escape(T["제목"])}</h1><p class="rs-tags">'
            + "".join(f'<span>#{html.escape(t)}</span>' for t in T["태그"]) + "</p>")
    print(f"[research_security_site] 국가 {len(d['countries'])}개, 국제 문서 {len(d['frameworks'])}건")
    return [{"file": "research_security.html", "panel": "5", "title": "Research Security · SKL", "hero": hero, "head": "\n" + STYLE,
             "body": sec1 + sec2 + sec3, "current": "research_security.html", "asof": d["as_of"]}]
