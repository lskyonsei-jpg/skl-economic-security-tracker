"""SKL Economic Security Tracker — 변경 내역을 정적 웹사이트로 만든다.

logs/change_report_*.md 를 읽어 site/ 아래에 HTML을 쓴다. 비밀값은 다루지
않는다. 배포는 GitHub Actions(.github/workflows/pipeline.yml)가 site/ 를
GitHub Pages 로 올린다(2026-10-22, Cloudflare Pages 에서 이전).

  site/
    index.html              첫 화면(자료로 그린 망 + 판단 대기 + 패널별 한 줄). landing.css
    ip_risk.html, ai_coop.html, records.html, review.html, data.html
    codebook.html           문서/코드북_패널.md + 문서/코드북.md 를 접힌 절로
    r/<stamp>.html          변경 리포트 하나

markdown 변환은 markdown 라이브러리에 맡긴다. 직접 짜지 않는 이유는 리포트
표 칸이 GTA 원문을 그대로 담기 때문이다. collect_gta.py 의 cell() 은 `|` 만
escape 하고 `&`·`<` 는 통과시킨다. 'R&D' 같은 흔한 제목이 그대로 HTML 로
새면 화면이 깨진다.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import re
import shutil
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

import ai_coop_site
import figure
import ip_risk_site
import research_security_site
import subsea_site

HERE = Path(__file__).resolve().parents[1]   # 저장소 루트
LOGS = HERE / "logs"
SITE = HERE / "site"
DOCS = HERE / "문서"
CODEBOOK_PANELS = DOCS / "코드북_패널.md"   # 화면 방법론(패널 1·2) — codebook.html 앞부분
CODEBOOK_GTA = DOCS / "코드북.md"           # GTA 자료 코드북 — codebook.html 뒷부분
REPO_URL = "https://github.com/lskyonsei-jpg/skl-economic-security-tracker"
STATE_PATH = HERE / "cache" / "state.json"
STATE: dict = json.loads(STATE_PATH.read_text(encoding="utf-8")) if STATE_PATH.is_file() else {}

SITE_TITLE = "SKL Economic Security Tracker"
REPORT_GLOB = "change_report_*.md"
REPORT_STAMP = re.compile(r"^change_report_(\d{8})_(\d{6})\.md$")

# 리포트 머리말의 "- 이름: 값" 줄. 값이 없으면 None 으로 둔다.
META_LINE = re.compile(r"^-\s*([^:]+?)\s*:\s*(.+?)\s*$", re.M)


def parse_stamp(name: str) -> datetime | None:
    matched = REPORT_STAMP.match(name)
    if not matched:
        return None
    try:
        return datetime.strptime(matched.group(1) + matched.group(2), "%Y%m%d%H%M%S")
    except ValueError:
        return None


def meta_of(text: str) -> dict[str, str]:
    head = text.split("##", 1)[0]
    return {k.strip(): v.strip() for k, v in META_LINE.findall(head)}


class Report:
    def __init__(self, path: Path, when: datetime):
        self.path = path
        self.when = when
        self.text = path.read_text(encoding="utf-8")
        self.meta = meta_of(self.text)

    @property
    def slug(self) -> str:
        return self.when.strftime("%Y%m%d_%H%M%S")

    @property
    def data_date(self) -> str:
        return self.meta.get("자료 기준일") or self.when.strftime("%Y-%m-%d")


# ---- 모든 페이지의 틀(내비·히어로·Last update·푸터)은 여기 page() 하나만 만든다 (2026-10-23).
# 패널 모듈(ip_risk_site, ai_coop_site)은 히어로 안쪽과 본문만 돌려주고 틀은 쓰지 않는다. 전에는 Industrial Policy
# 페이지가 손으로 쓴 템플릿에 내비·푸터를 따로 들고 있어서, 다른 페이지에서 지운 Review 메뉴가 그 페이지에만 남았다.
NAV = [("ip_risk.html", "Industrial Policy"), ("ai_coop.html", "AI Cooperation"), ("subsea.html", "Subsea Cables"),
       ("research_security.html", "Research Security")]
# 하위 메뉴가 있는 항목(2026-12-24). 단추를 누르면 아래로 펼친다.
RECONNECTION = [("reconnection_semiconductors.html", "Semiconductors", "반도체"),
                ("reconnection_rare_earths.html", "Rare Earths", "희토류")]
ADMIN_PAGES = [("data.html", "Data"), ("codebook.html", "Codebook")]
PANEL2_PAGES = ("ai_coop.html", "records.html", "review.html")   # AI Cooperation 아래 Dashboard · Records · Review 탭
HOME_ICON = ('<svg class="mark" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 11.5 12 4l9 7.5v8a1 1 0 0 1-1 1h-5.5v-6h-5v6H4a1 1 0 0 1-1-1z" '
             'fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>')



def asset_v(name: str) -> str:
    """CSS·JS 링크 뒤에 붙이는 내용 해시. 브라우저가 옛 파일을 캐시해 새 HTML 과 어긋나는 일을 막는다."""
    return hashlib.md5((HERE / "assets" / name).read_bytes()).hexdigest()[:8]


# 사이트 범위(2026-12-17): 공개(GitHub Pages) = 패널 2(한미 AI 협력)만, 비공개(Cloudflare Pages + 로그인) = 패널 1·3·5·6.
# 2026-12-19: 해저케이블을 미-중(패널 3, subsea.html)과 영-미(패널 4, subsea_ukus.html) 두 패널로 나눴다.
# 2026-12-21: 다시 한 패널(3, Subsea Cables)로 묶고 미-중, 영-미, 그림(subsea_figs.html) 세 쪽을 하위 탭으로 둔다. 패널 4 번호는 비운다.
# 2026-12-23: 네 쪽을 subsea.html 한 쪽으로 합쳤다.
# build(scope=...) 가 이 값을 바꾸고, 내비·랜딩·자료·코드북이 모두 이 값을 보고 그 범위의 패널만 싣는다.
READY6 = False   # 패널 6(Reconnection Dynamics)은 내용이 들어갈 때까지 내비와 첫 화면에서 숨긴다(2026-12-29)
SCOPES = {"public": ("2",), "private": ("1", "3", "5", "6"), "all": ("1", "2", "3", "5", "6")}
PANEL_OF = {"ip_risk.html": "1", "ai_coop.html": "2", "subsea.html": "3", "research_security.html": "5",
            "reconnection_semiconductors.html": "6", "reconnection_rare_earths.html": "6"}
SCOPE_PANELS: tuple[str, ...] = SCOPES["all"]
SCOPE = "all"

# 두 사이트는 이름과 첫 화면이 다르다(2026-12-17). 공개 = 한미 AI 협력 트래커 하나라서 사이트 이름이 곧 트래커 이름이고 패널 번호가 없다.
# 비공개 = Economic Security Tracker, 패널 번호를 1·2·3으로 다시 매긴다(내부 번호 3 → 화면 2, 4 → 3). 첫 화면은 공개 = 거래망, 비공개 = 해저케이블 국가망.
SITE_TITLES = {"public": "SKL Korea–U.S. AI Cooperation Tracker", "private": "SKL Economic Security Tracker", "all": "SKL Economic Security Tracker"}
HERO_WORDS = {"public": ("Korea–U.S.", "AI Cooperation", "Tracker"), "private": ("Economic", "Security", "Tracker"), "all": ("Economic", "Security", "Tracker")}
RELABEL = {   # 화면 글자만 바꾼다(파일·앵커·JSON 은 내부 번호 그대로)
    "public": (("Panel 2 · AI Cooperation", "AI Cooperation"), ("패널 2 — ", ""), ("<td>패널 2</td>", "<td>AI 협력</td>"),
               ("패널 1과는 별개의 작업으로 돌아 서로 영향을 주지 않는다. ", "")),
    "private": (("Panel 3", "Panel 2"), ("Panel 5", "Panel 3"), ("Panel 6", "Panel 4"), ("패널 1·3·5", "패널 1·2·3"), ("패널 3", "패널 2"), ("패널 5", "패널 3"), ("패널 6", "패널 4")),
    "all": (),
}
LOCK_ICON = ('<svg class="lock" viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="10.5" width="14" height="10" rx="2" fill="none" stroke="currentColor" stroke-width="1.8"/>'
             '<path d="M8.5 10.5V7.5a3.5 3.5 0 0 1 7 0v3" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>')


def relabel(text: str) -> str:
    for a, b in RELABEL[SCOPE]:
        text = text.replace(a, b)
    return text


def in_scope(panel: str) -> bool:
    """panel = "1"~"6" 또는 "패널 1" 같은 표기. 공통 항목("공통", "")은 늘 싣는다."""
    m = re.search(r"[1-6]", panel or "")
    return (m.group(0) in SCOPE_PANELS) if m else True


# 메뉴 여닫기: 오른쪽 위 단추로 열고, 바깥을 누르거나 Esc 를 누르면 닫는다.
NAV_JS = """<script>(()=>{const b=document.querySelector('.menu-btn'),m=document.getElementById('menu');
const set=o=>{b.setAttribute('aria-expanded',o);m.classList.toggle('open',o);m.inert=!o};set(false);
b.addEventListener('click',()=>set(b.getAttribute('aria-expanded')!=='true'));
document.addEventListener('click',e=>{if(!e.target.closest('.site-nav'))set(false)});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&m.classList.contains('open')){set(false);b.focus()}});})()</script>"""


CUR = 'aria-current="page"'
# 페이지 머리와 첫 화면의 사진(Gemini 생성, 2026-12-29). 자료가 아니라 분위기용이므로 설명 글을 붙이지 않는다.
PHOTO = {"ip_risk.html": "industrial.jpg", "subsea.html": "subsea.jpg", "research_security.html": "research.jpg",
         "ai_coop.html": "ai.jpg", "records.html": "ai.jpg", "review.html": "ai.jpg"}
TOC_RE = re.compile(r'id="(fig-[^"]+)"><div class="panel-head"><h2 class="panel-title"><span class="fig">(.*?)</span>(.*?)</h2>')


def nav(current: str) -> str:
    current = "ai_coop.html" if current in PANEL2_PAGES else current
    def link(h: str, t: str) -> str:
        return f'<a href="{h}"{chr(32) + CUR if h == current else ""}>{t}</a>'

    items = "".join(link(h, t) for h, t in NAV if in_scope(PANEL_OF[h]))
    if in_scope("6") and READY6:
        items += "".join(link(h, t) for h, t, _ in RECONNECTION)
    items += '<hr>' + "".join(link(h, t) for h, t in ADMIN_PAGES)
    if SCOPE == "private":   # 계정(functions/_middleware.js: 비밀번호 변경, 로그아웃, 계정 관리)
        items += link("/account", "Account")
    lock = f'<span class="internal">{LOCK_ICON}Internal</span>' if SCOPE == "private" else "<span></span>"
    return (f'<nav class="site-nav"><div class="bar">{lock}<a class="brand" href="index.html">{html.escape(SITE_TITLE)}</a>'
            '<button type="button" class="menu-btn" aria-expanded="false" aria-controls="menu" aria-label="메뉴"><i></i><i></i><i></i></button></div>'
            f'<div class="menu" id="menu">{link("index.html", "Home")}{items}</div></nav>' + NAV_JS)


def footer(asof: str, built: str) -> str:
    sha = os.environ.get("GIT_SHA", "")[:7]
    data = f"자료 기준일 {html.escape(asof)}, " if asof else ""
    return (f'<footer class="site-footer"><div class="wrap"><span>{html.escape(SITE_TITLE)}, 연구용 자료, 사진은 Gemini 생성</span>'
            f'<span class="build">{data}빌드 {html.escape(built)}{(", " + sha) if sha else ""}</span></div></footer>')


def page(title: str, hero: str, body: str, *, current: str = "", asof: str | None = None,
         head: str = "", depth: int = 0) -> str:
    """hero 는 민트 띠 안쪽(eyebrow·h1 등). 비우면 띠와 Last update 를 넣지 않는다(변경 리포트).
    asof 는 히어로 아래와 푸터의 자료 기준일. 주지 않으면 그 사이트의 기본 자료 기준일. 빈 문자열이면 적지 않는다."""
    now = datetime.now()
    asof = default_asof() if asof is None else asof
    up = "../" * depth
    chrome_nav = nav(current)
    foot = footer(asof, now.strftime("%Y-%m-%d %H:%M"))
    if depth:
        chrome_nav = chrome_nav.replace('href="', f'href="{up}').replace(f'href="{up}/', 'href="/')
        foot = foot.replace('href="', f'href="{up}')
    figs = TOC_RE.findall(body)
    if len(figs) > 1:   # 그림이 둘 이상이면 왼쪽에 그림 목차를 둔다
        short = all(no.startswith("그림 ") for _, no, _ in figs)
        toc = "".join(f'<a href="#{i}"><span>{no[3:] if short else no}</span><span>{t}</span></a>' for i, no, t in figs)
        body = f'<div class="wrap cols"><nav class="toc" aria-label="그림 목차">{toc}</nav><div>{body}</div></div>'
    if hero:   # 사이트를 만든 날은 푸터에만 적는다(2026-12-29)
        when = f'<p class="asof">자료 기준일 {html.escape(asof)}</p>' if asof else ""
        photo = PHOTO.get(current, "texture.jpg")
        hero = f'<header class="hero" style="--ph:url({up}img/{photo})"><div class="wrap">{hero}{when}</div></header>\n'
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<link rel="stylesheet" href="{up}site.css?v={asset_v('site.css')}">{head}
</head>
<body>
{chrome_nav}
{hero}{body}
{foot}{f'<script src="{up}figure.js?v={asset_v("figure.js")}"></script>' if 'data-fig=' in body else ""}
</body>
</html>
"""


def default_asof() -> str:
    """공개 사이트는 AI 협력 사건 자료, 비공개 사이트는 GTA 자료의 기준일."""
    if SCOPE == "public":
        return ai_coop_site.load_events()[1]["as_of"][:10] or "—"
    return STATE.get("data_end_date", "—")


ROW_RE = re.compile(r"<tr>(.*?)</tr>", re.S)
CELL_RE = re.compile(r"<td[^>]*>.*?</td>", re.S)
EMPTY_CELL_RE = re.compile(r"^<td[^>]*>\s*</td>$", re.S)


def merge_blank_cells(html_text: str) -> str:
    """빈 칸으로 이어지는 줄을 위 칸의 rowspan 으로 합친다.

    마크다운 표에는 rowspan 이 없다. 수정사항 목록은 한 조치가 여러 줄을
    차지하면서 공통 여섯 열을 첫 줄에만 적고 나머지는 비워 두는데, 그대로
    두면 줄마다 칸 테두리가 생겨 같은 조치가 여러 건처럼 보인다. 여기서
    이어지는 빈 칸을 없애고 위 칸을 그만큼 늘린다.

    왼쪽부터 연속으로 비어 있는 칸만 합친다. 표 중간의 빈 칸(값이 없어서 빈
    것)은 건드리지 않는다.
    """
    rows = [(m.start(1), m.end(1), CELL_RE.findall(m.group(1)))
            for m in ROW_RE.finditer(html_text)]
    # 각 줄의 칸을 (남길 것, 위 칸에 더할 rowspan) 으로 정리한다.
    keep: list[list[str]] = [list(cells) for _, _, cells in rows]
    span: list[dict[int, int]] = [{} for _ in rows]
    owner: dict[int, int] = {}   # 열 -> 그 열을 열어 둔 줄 번호
    for i, cells in enumerate(keep):
        # "외 N건 생략" 줄도 앞 칸이 비어 있지만 위 조치의 일부가 아니다.
        if any("생략" in c for c in cells):
            owner = {}
            continue
        for col, cell in enumerate(cells):
            if EMPTY_CELL_RE.match(cell.strip()) and col in owner:
                src = owner[col]
                span[src][col] = span[src].get(col, 1) + 1
                keep[i][col] = ""
            elif EMPTY_CELL_RE.match(cell.strip()):
                break            # 왼쪽부터 이어지지 않으면 합치지 않는다
            else:
                owner[col] = i
        # 칸 수가 다른 표(줄)를 만나면 열 소유권을 버린다.
        if not cells:
            owner = {}
    out, last = [], 0
    for (start, end, _), cells, spans in zip(rows, keep, span):
        out.append(html_text[last:start])
        if not cells:
            # 머리줄(<th>)에는 손댈 것이 없다. 원문 그대로 둔다.
            out.append(html_text[start:end])
            last = end
            continue
        row = []
        for col, cell in enumerate(cells):
            if not cell:
                continue
            n = spans.get(col)
            row.append(cell.replace("<td", f'<td rowspan="{n}"', 1) if n else cell)
        out.append("".join(row) if row else "".join(cells))
        last = end
    out.append(html_text[last:])
    return "".join(out)


# 표가 든 절은 제목만 남기고 접어 둔다. 신규 전체 목록처럼 100줄이 넘는 표가
# 페이지를 다 차지해 다음 절로 넘어가기 힘들었다(2026-08-27 지시).
# h2/h3 하나부터 다음 제목 직전까지를 한 절로 본다. 겹쳐 싸지 않는다.
SECTION_RE = re.compile(r"<h([23])>(.*?)</h\1>(.*?)(?=<h[23]>|\Z)", re.DOTALL)


def wrap_tables(html_text: str) -> str:
    """표를 가로 스크롤 상자에 넣는다."""
    return html_text.replace("<table>", '<div class="tablebox"><table>') \
                    .replace("</table>", "</table></div>")


def collapse_sections(html_text: str) -> str:
    """표가 있는 절을 <details> 로 접는다. 제목 줄이 그대로 여닫는 손잡이다."""
    def one(match: re.Match) -> str:
        level, title, body = match.group(1), match.group(2), match.group(3)
        if "<table>" not in body:
            return match.group(0)   # 표 없는 절은 접을 것이 없다
        return (f'<details class="sec lv{level}">'
                f"<summary>{title}</summary>"
                f'<div class="secbody">{body}</div></details>')

    return SECTION_RE.sub(one, html_text)


def to_html(md_text: str) -> str:
    import markdown as md

    out = md.markdown(md_text, extensions=["tables", "sane_lists"])
    out = merge_blank_cells(out)
    # 넓은 표가 화면 밖으로 밀려나지 않게 가로 스크롤 상자로 감싼다.
    return collapse_sections(wrap_tables(out))


def render_report(report: Report) -> str:
    body = to_html(report.text)
    head = '<main class="wrap" style="padding-top:32px"><a class="back" href="../index.html">← 전체 목록</a>\n<article>\n'
    return page(f"{report.data_date} 변경 내역 · {SITE_TITLE}", "",
                head + body + "\n</article></main>", depth=1, current="index.html")


# 패널 카드: (번호, 파일, 제목, 보조 라벨)
PANELS = [
    ("01", "ip_risk.html", "Distortive Industrial Policy Tracker", "GTA × BSV"),
    ("02", "ai_coop.html", "한미 AI 협력 트래커", "AI Cooperation"),
    ("03", "subsea.html", "해저케이블의 안보화", "Subsea Cables"),
    ("05", "research_security.html", "연구안보의 국가 비교", "Research Security"),
    ("06", "reconnection_semiconductors.html", "분절화와 재연결", "Reconnection Dynamics"),
]


BLUE, ORANGE, GREY, WHITE = "#5e9df2", "#e0713f", "#9a9a9a", "#ffffff"   # 미국, 중국, 그 밖, 강조


def _key(*items: tuple[str, str]) -> str:
    return '<div class="key">' + "".join(f'<span><i style="background:{c}"></i>{t}</span>' for c, t in items) + "</div>"


def _bars(years: range, series: list[tuple[str, str, dict]], ticks: tuple) -> str:
    """연도별 (누적) 막대. series = (이름, 색, {연도: 값}). 가장 큰 해에만 값을 적고 나머지는 도구설명으로 둔다."""
    total = {y: sum(v.get(y, 0) for _, _, v in series) for y in years}
    top, w, out = max(total.values()) or 1, 620 / len(years), []
    peak = max(years, key=lambda y: total[y])
    for i, year in enumerate(years):
        y, tip = 190.0, ", ".join([f"{year}년"] + [f"{name} {v.get(year, 0):,}건".strip() for name, _, v in series])
        for j, (_, colour, v) in enumerate(series):
            h = 165 * v.get(year, 0) / top
            if h:
                out.append(f'<rect x="{i * w + 1:.1f}" y="{y - h:.1f}" width="{w - 3:.1f}" height="{max(h - (2 if j else 0), 1):.1f}" fill="{colour}"><title>{tip}</title></rect>')
            y -= h
        mid = f'{i * w + w / 2:.1f}'
        if year in ticks:
            out.append(f'<text x="{mid}" y="222" text-anchor="{"start" if i == 0 else "end" if i == len(years) - 1 else "middle"}">{year}</text>')
        if year == peak:
            out.append(f'<text class="v" x="{mid}" y="17" text-anchor="middle">{top:,}</text>')
    return f'<svg viewBox="0 0 620 230" role="img" aria-label="연도별 건수"><line x1="0" x2="620" y1="190.5" y2="190.5" stroke="#3d3d3d"/>{"".join(out)}</svg>'


def _stages(countries: list) -> str:
    """연구안보: 나라마다 위협, 전략, 거버넌스의 시작 시점."""
    colour = {"T": "#6a6a6a", "S": "#ababab", "G": WHITE}
    at = lambda s: int(s["ym"][:4]) + (int(s["ym"][5:7]) - 1) / 12 if len(s.get("ym") or "") > 6 else s["y"]
    y0, y1 = (f(s["y"] for c in countries for s in c["st"]) for f in (min, max))
    X, out = lambda v: 110 + (v - y0) * 450 / max(y1 - y0, 1), []
    for i, c in enumerate(countries):
        y, xs = 22 + i * 34, [X(at(s)) for s in c["st"]]
        out.append(f'<text class="v" x="0" y="{y + 6}">{html.escape(c["ko"])}</text><line x1="{min(xs):.1f}" x2="{max(xs):.1f}" y1="{y}" y2="{y}" stroke="#3d3d3d" stroke-width="2"/>'
                   + "".join(f'<circle cx="{x:.1f}" cy="{y}" r="7" fill="{colour[s["k"]]}" stroke="#000000" stroke-width="2"><title>{html.escape(str(s.get("ym") or s["y"]))} {html.escape(s.get("t", ""))}</title></circle>' for x, s in zip(xs, c["st"])))
    H = 38 + len(countries) * 34
    out += [f'<text x="{X(y):.1f}" y="{H}" text-anchor="middle">{y}</text>' for y in range(y0, y1 + 1, 2)]
    return _key((colour["T"], "위협"), (colour["S"], "전략"), (colour["G"], "거버넌스")) + f'<svg viewBox="0 0 620 {H + 10}" role="img" aria-label="나라별 시작 시점">{"".join(out)}</svg>'


def row_stat(href: str, out: Path) -> tuple[str, str]:
    """첫 화면 한 줄의 (대표 수치, 그림). 패널이 만든 JSON 만 읽고, 자료가 없거나 모양이 바뀌면 비워 둔다."""
    load = lambda f: json.loads((out / f).read_text(encoding="utf-8"))
    stat = lambda n, unit, label: f'<div class="st"><b>{n:,}<i>{unit}</i></b>{label}</div>'
    try:
        if href == "ip_risk.html":
            ms = [m for m in load("ip_sectors.json")["measures"] if not m["x"]]
            us, cn = (Counter(m["y"] for m in ms if m["m"] == k) for k in (0, 1))
            ys = range(min(us | cn), max(us | cn) + 1)
            return (stat(len(ms), "건", f"미국과 중국의 산업정책 후보 조치, {ys[0]}~{ys[-1]}년"),
                    _key((BLUE, "미국"), (ORANGE, "중국")) + _bars(ys, [("미국", BLUE, us), ("중국", ORANGE, cn)], (ys[0], 2018, ys[-1])))
        if href == "subsea.html":
            c = Counter(y for y, _ in load("subsea_panel.json")["world"]["cables"])
            ys = range(2001, max(c) + 1)
            return (stat(sum(c[y] for y in ys), "건", f"국가 간 신설 해저케이블, {ys[0]}~{ys[-1]}년(계획 포함)"),
                    '<div class="key"></div>' + _bars(ys, [("", GREY, c)], (ys[0], 2010, 2020, ys[-1])))
        if href == "research_security.html":
            cs = load("research_security.json")["countries"]
            return stat(len(cs), "개국", "위협, 전략, 거버넌스의 시작 시점"), _stages(cs)
        if href == "ai_coop.html":
            es = load("ai_coop.json")["events"]
            c = Counter(int(e["date"][:4]) for e in es)
            ys = range(min(c), max(c) + 1)
            return stat(len(es), "건", f"한미 AI 협력 거래, {ys[0]}~{ys[-1]}년"), '<div class="key"></div>' + _bars(ys, [("", GREY, c)], (ys[0], 2021, ys[-1]))
    except (OSError, KeyError, ValueError, TypeError):
        pass
    return "", ""


RAIL_JS = """<script>(()=>{const R=[...document.querySelectorAll('.rail a')],S=[...document.querySelectorAll('.sc')];
const io=new IntersectionObserver(E=>E.forEach(e=>{if(!e.isIntersecting)return;e.target.classList.add('on');const k=S.indexOf(e.target);R.forEach((a,i)=>a.classList.toggle('on',i===k))}),{rootMargin:'-45% 0px -45% 0px'});
S.forEach(s=>io.observe(s))})()</script>"""


def render_index(out: Path) -> str:
    """첫 화면: 한 화면씩 넘기는 사진과 패널마다 대표 수치, 그림. 왼쪽에 번호 목차를 고정한다. page() 틀을 쓰지 않고 nav()와 footer()만 같이 쓴다."""
    pending = ai_coop_site.pending_proposals() if in_scope("2") else []
    shown = [p for p in PANELS if in_scope(PANEL_OF[p[1]]) and (READY6 or PANEL_OF[p[1]] != "6")]
    img = lambda f, lazy=True: f'<img class="ph" src="img/{f}" alt=""{" loading=lazy" if lazy else ""} decoding="async">'
    title = " ".join(HERO_WORDS[SCOPE][:-1]), HERO_WORDS[SCOPE][-1]
    scenes = [("Home", "title", img("ai.jpg" if SCOPE == "public" else "hero.jpg", False)
               + f'<div class="in"><h1><span>{html.escape(title[0])}</span><span>{title[1]}</span></h1><p class="when">자료 기준일 {html.escape(default_asof())}</p></div>'
               '<a class="cue" href="#s2"><i></i>Scroll down</a>')]
    for _, href, name, _ in shown:
        stat, fig = row_stat(href, out)
        net = ""
        if href == "ai_coop.html":   # 공개 사이트: 사진 대신 거래망
            svg, cap = ai_coop_site.hero_net()
            net = f'<figure class="dealnet">{svg}<figcaption>{html.escape(cap)}</figcaption></figure>'
        back = net or img(PHOTO[href])
        scenes.append((dict(NAV).get(href, name), "net-scene" if net else "", f'{back}<div class="in"><h2>{html.escape(name)}</h2>{stat}<div class="fig">{fig}</div><a class="more" href="{href}">자세히 보기</a></div>'))
    if pending:
        by = Counter(p["task"] for p in pending)
        tally = "".join(f"<span>{t}<b>{by[k]}건</b></span>" for k, t in (("A", "새 사건"), ("B", "갱신"), ("C", "재검토")))
        scenes.append(("Review", "", f'{img("texture.jpg")}<div class="in"><h2>판단 대기</h2><div class="st"><b>{len(pending)}<i>건</i></b></div>'
                       f'<div class="tally">{tally}</div><a class="more" href="review.html">판단하기</a></div>'))
    foot = footer(default_asof(), datetime.now().strftime("%Y-%m-%d %H:%M"))
    last = len(scenes)
    body = "".join(f'<section class="sc {cls}" id="s{i}">{inner}{foot if i == last else ""}</section>' for i, (_, cls, inner) in enumerate(scenes, 1))
    rail = "".join(f'<a href="#s{i}"><b>{i:02d}</b><span>{html.escape(label)}</span></a>' for i, (label, _, _) in enumerate(scenes, 1))
    return f"""<!doctype html>
<html lang="ko" class="ln-root">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(SITE_TITLE)}</title>
<link rel="stylesheet" href="site.css?v={asset_v('site.css')}">
<link rel="stylesheet" href="landing.css?v={asset_v('landing.css')}">
<script>document.documentElement.classList.add('js')</script>
</head>
<body class="ln">
{nav("index.html")}
<nav class="rail" aria-label="화면 목차">{rail}</nav>
<main>{body}</main>
{RAIL_JS}
</body>
</html>
"""


# 파이프라인이 실제로 호출하는 외부 API. 코드의 상수와 같이 바뀌어야 한다.
#   (이름, 끝점, 용도, 주기, 키, 코드 위치)
#   (패널, 이름, 끝점, 무엇을 하나, 주기, 키, 코드 위치)
APIS = [
    ("패널 1", "Global Trade Alert API v2", "api.globaltradealert.org/api/v2/gta/data/", "각국 정부의 무역·산업 개입 조치(intervention) 전량을 매일 받아 온다. 패널 1의 원자료.", "매일", "GTA_API_KEY", "collect_gta.py"),
    ("패널 1", "Hugging Face Hub", "industrialpolicygroup/industrialpolicy-classifier", "GTA 조치 설명문을 읽고 산업정책인지 가려내는 BERT 모델을 내려받는다(버전 고정). 새로 들어온 조치만 분류한다.", "매일", "없음", "collect_gta.py"),
    ("패널 1", "Harvard Dataverse", "dataverse.harvard.edu · doi:10.7910/DVN/LEJUQZ", "UN 총회 표결로 추정한 각국의 외교적 위치(BSV ideal point). 지정학적 거리와 블록 분류의 기준.", "매월 4일", "없음", "collect_reference.py"),
    ("패널 1", "IMF Data SDMX 2.1", "api.imf.org/external/sdmx/2.1 · IMF.STA,IMTS", "미국·중국과 각국 사이의 상품무역액(DOTS). 산점도의 원 크기와 표본 절단에 쓴다.", "매월 4일", "없음", "collect_reference.py"),
    ("패널 1", "World Bank API v2", "api.worldbank.org/v2 · NY.GDP.MKTP.CD", "각국 명목 GDP(WDI). 산점도 원 크기의 대안 지표.", "매월 4일", "없음", "collect_reference.py"),
    ("패널 2", "Google News RSS · Bing News", "news.google.com/rss/search · bing.com/news/search", "한미 AI 협력 관련 최근 2일 기사를 찾는다. 새 사건 후보의 출발점.", "매일", "없음", "ai_coop_tasks.py"),
    ("패널 2", "Internet Archive Wayback", "archive.org/wayback/available", "유료벽에 막힌 기사의 보관본을 대신 가져온다.", "필요 시", "없음", "collect_ai_coop.py"),
    ("패널 2", "Anthropic API", "claude-opus-5-5 (effort medium)", "기사를 읽고 사건을 코딩(형태·주체·분야·금액)하고, 기존 사건의 후속·재검토를 제안한다. 반영은 연구자 승인 뒤에만.", "매일", "ANTHROPIC_API_KEY", "collect_ai_coop.py · ai_coop_tasks.py"),
    ("패널 2", "GitHub REST API", "api.github.com/repos/…/issues", "판단 대기 페이지에서 제출한 승인·기각·보류(Issue)를 읽어 반영하고 Issue를 닫는다.", "매일", "GITHUB_TOKEN (Actions 기본)", "ai_coop_tasks.py"),
    ("패널 3", "TeleGeography Submarine Cable Map API v3 (cable/all, cable/{id})", "data/seed/subsea/subsea_global_20261221.json · archive/subsea/subsea_uscn_20261219.json (정적 시드)", "전 세계 케이블(국가 간 380건)과 태평양 79건의 개통 연도와 착지국. 2026-12 수집.", "고정(수동 갱신)", "없음", "subsea_panel_prep.py"),
    ("패널 3", "IMF DataMapper API v1 (NGDPD), World Bank API v2 (수도 좌표)", "data/seed/subsea/subsea_macro_20261221.json (정적 시드)", "146개국의 명목 GDP(추정과 전망 포함)와 수도 좌표. 2026-12-21 수집.", "고정(수동 갱신)", "없음", "subsea_panel_prep.py"),
    ("패널 3", "중국·미국 정책 문서와 보도자료", "data/seed/subsea/subsea_figs_20261221.json (정적 시드)", "정책 사건의 날짜와 원문 링크. 2026-12-21 수집.", "고정(수동 갱신)", "없음", "subsea_site.py"),
    ("패널 5", "각국 정부와 국제기구의 공식 문서, NCSES 국제 공저 통계(SDISC-70)", "data/seed/research_security/research_security_20261229.json (정적 시드)", "10개국의 위협, 전략, 거버넌스 판정과 정책 문서 50건, 문서 간 참조, 중국 및 미국 공저 비중(2003, 2013, 2023), 제도 시점 30건. 2026-12-29 수집.", "고정(수동 갱신)", "없음", "research_security_site.py"),
    ("공통", "GitHub Release “state”", "gh release download/upload", "GTA 스냅숏·BERT 예측 캐시·기준자료·사건 파일을 보관한다. 매 실행의 시작점이자 결과 저장소.", "매 실행", "GITHUB_TOKEN (Actions 기본)", "pipeline.yml"),
    ("공통", "Gmail SMTP", "smtp.gmail.com:465", "매일 실행 결과와 실패를 메일로 보낸다.", "매일", "MAIL_USER · MAIL_PASS", "pipeline.yml"),
]


def render_reconnection() -> list[dict]:
    """Reconnection Dynamics(패널 6) 두 쪽. 연구 결과가 나오기 전의 빈 자리(2026-12-24)."""
    specs = []
    for href, _, title in RECONNECTION:
        tabs = "".join(f'<a href="{h}"{chr(32) + CUR if h == href else ""}>{t}</a>' for h, t, _ in RECONNECTION)
        specs.append({"file": href, "title": f"{title} · Reconnection Dynamics · SKL", "current": href, "asof": "",
                      "hero": f'<div class="hero-row"><h1>{title}</h1><nav class="subnav">{tabs}</nav></div>',
                      "body": '<section class="section"><div class="wrap"><div class="panel"><div class="panel-body"><p class="note">준비 중</p></div></div></div></section>'})
    return specs


def render_data(reports: list[Report]) -> str:
    repo = REPO_URL
    files = [("ip_risk.json", "패널 1 — 국가·연도별 BSV ideal point·블록·무역비중·GDP, 블록 구성"), ("ip_sectors.json", "패널 1 — 조치 단위 원자료(산점도·회귀)"),
             ("ai_coop.json", "패널 2 — 사건 목록·집계·기관 목록"), ("ai_coop_events.xlsx", "패널 2 — 사건 레코드 전체(변수 그대로, Excel)"),
             ("subsea_panel.json", "패널 3 — 해저케이블 그림 4개의 계산 결과: 국가망과 군집, 기대와의 격차, 직결과 경유, 개통 시점"),
             ("research_security.json", "패널 5 — 10개국의 위협, 전략, 거버넌스 판정, 정책 문서 50건, 문서 간 참조, 공저 비중, 제도 시점 30건(근거 문서 링크 포함)")]
    rows = "".join(f'<tr><td><a href="{f}" download>{f}</a></td><td>{html.escape(d)}</td></tr>' for f, d in files if in_scope(d.split("—")[0]))
    api_rows = "".join(
        f'<tr><td>{html.escape(panel)}</td><td>{html.escape(n)}<span class="small">{html.escape(ep)}</span><span class="small">{html.escape(where)}</span></td>'
        f'<td>{html.escape(use)}</td><td>{html.escape(when)}</td><td>{html.escape(key)}</td></tr>'
        for panel, n, ep, use, when, key, where in APIS if in_scope(panel))
    body = (f'<section class="section"><div class="wrap grid grid-2"><div class="panel"><div class="panel-head">사이트 자료 파일</div>'
            f'<div class="panel-body"><table><tbody>{rows}</tbody></table></div></div>'
            f'<div class="panel"><div class="panel-head">저장소</div><div class="panel-body"><p><a href="{repo}">github.com/lskyonsei-jpg/skl-economic-security-tracker</a></p>'
            f'<p><a href="{repo}/releases/tag/state">Release “state”</a> — master.parquet(GTA 전량 + BERT 라벨), prediction_cache.json, state.json, 변경 리포트, 기준자료, AI 협력 사건 파일</p>'
            f'<p><a href="{repo}/actions">Actions</a> — 매일 06:00 KST 갱신·배포 기록</p>'
            f'<p><a href="codebook.html" class="btn">Codebook</a></p></div></div></div></section>'
            f'<section class="section"><div class="wrap"><span class="eyebrow" style="text-transform:none">APIs</span><div class="panel"><div class="panel-head" style="text-transform:none">연결된 APIs</div>'
            f'<div class="tablebox" style="border:0;margin:0"><table class="api-table"><thead><tr><th style="width:11%">패널</th><th style="width:34%">API · 코드</th><th>무엇을 하나</th><th style="width:11%">주기</th><th style="width:15%">키</th></tr></thead><tbody>{api_rows}</tbody></table></div>'
            f'<div class="panel-body"><p class="note">키는 GitHub Secrets에만 있습니다. 코드에 담지 않습니다.</p></div></div></div></section>')
    items = "".join(f'<li><span class="d">{html.escape(r.data_date)}</span><a href="r/{r.slug}.html">{html.escape(r.meta.get("실행 모드") or "변경 내역")} →</a></li>' for r in reports)
    if in_scope("1"):   # GTA 변경 리포트는 패널 1 자료
        body += (f'<section class="section"><div class="wrap"><span class="eyebrow">GTA 변경 리포트</span><div class="panel"><div class="panel-body">'
                 f'<ul class="changes">{items or "<li>없음</li>"}</ul></div></div></div></section>')
    return page(f"자료 · {SITE_TITLE}", '<h1>자료의 출처</h1>', body, current="data.html")


H2_SECTION_RE = re.compile(r"<h2>(.*?)</h2>(.*?)(?=<h2>|\Z)", re.DOTALL)
H2_ID_RE = re.compile(r"^\{#([\w-]+)\}\s*")


def collapse_h2(html_text: str) -> str:
    """h2 절을 전부 <details> 로 접는다(코드북 전용). 제목 앞 `{#id}` 는 앵커 id 가 된다."""
    def one(match: re.Match) -> str:
        title, body = match.group(1), match.group(2)
        anchor = ""
        m = H2_ID_RE.match(title)
        if m:
            anchor, title = f' id="{m.group(1)}"', title[m.end():]
        return (f'<details class="sec lv2"{anchor}><summary>{title}</summary>'
                f'<div class="secbody">{body}</div></details>')
    return H2_SECTION_RE.sub(one, html_text)


def md_to_html_plain(md_text: str) -> str:
    import markdown as md
    return wrap_tables(md.markdown(md_text, extensions=["tables", "sane_lists"]))


def render_codebook() -> str:
    """codebook.html — 패널 방법론(문서/코드북_패널.md) + GTA 자료 코드북(문서/코드북.md)."""
    parts = []
    panels = CODEBOOK_PANELS.read_text(encoding="utf-8") if CODEBOOK_PANELS.is_file() else ""
    gta = CODEBOOK_GTA.read_text(encoding="utf-8") if CODEBOOK_GTA.is_file() else ""
    # GTA 코드북의 h1 은 페이지 제목과 겹친다. h2 로 한 단계 내리고 앵커를 단다.
    panels = re.sub(r"^# .*$", "", panels, count=1, flags=re.M)
    gta = re.sub(r"^# .*$", "", gta, count=1, flags=re.M)
    gta = re.sub(r"^### ", "#### ", gta, flags=re.M)
    gta = re.sub(r"^## ", "### ", gta, flags=re.M)
    gta = "## {#gta} GTA 자료 코드북 (master.parquet 열 정의)\n\n" + gta.strip() if in_scope("1") else ""
    # 패널 방법론은 h2 절("## {#id} 패널 N ...") 단위로 범위 밖 패널을 뺀다.
    panels = "".join(s for s in re.split(r"(?m)^(?=## )", panels) if not s.startswith("## ") or in_scope(s.split("\n", 1)[0]))
    for text in (panels, gta):
        if text.strip():
            parts.append(collapse_h2(md_to_html_plain(text)))
    body = (f'<section class="section"><div class="wrap"><div class="codebook">{"".join(parts)}</div></div></section>')
    return page(f"코드북 · {SITE_TITLE}", '<h1>코드북</h1>', body, current="codebook.html", asof="")


def collect(logs: Path) -> list[Report]:
    found = []
    for path in sorted(logs.glob(REPORT_GLOB)):
        when = parse_stamp(path.name)
        if when is None:
            print(f"    건너뜀 (이름 형식이 다름): {path.name}")
            continue
        try:
            found.append(Report(path, when))
        except OSError as error:
            print(f"    건너뜀 (읽기 실패): {path.name} — {error}")
    found.sort(key=lambda r: r.when, reverse=True)
    return found


def _force_remove(func, path, error):
    """읽기 전용 속성 때문에 지워지지 않으면 속성을 풀고 다시 시도한다.

    Windows 에서 폴더에 ReadOnly 가 걸리면 os.rmdir 이 Access Denied 로 죽는다.
    2026-08-14에 site/r 이 그렇게 잠겨 사이트 재생성이 통째로 멈췄고, 그 사이
    리포트 HTML 만 지워진 채 배포돼 링크가 404가 됐다. 조용히 넘기지 말고
    속성만 풀어 다시 지운다. 그래도 안 되면 원래 예외를 그대로 올린다.
    """
    import stat
    try:
        os.chmod(path, stat.S_IWRITE)
        func(path)
    except OSError:
        raise error


def build(logs: Path = LOGS, out: Path = SITE, quiet: bool = False, scope: str = "public") -> Path:
    """out 을 통째로 다시 만든다. 반환값은 out 경로. scope: public(패널 2) · private(패널 1·3·5·6) · all."""
    global SCOPE_PANELS, SCOPE, SITE_TITLE
    SCOPE_PANELS, SCOPE, SITE_TITLE = SCOPES[scope], scope, SITE_TITLES[scope]
    reports = collect(logs) if in_scope("1") else []
    if out.exists():
        shutil.rmtree(out, onexc=_force_remove)
    (out / "r").mkdir(parents=True)
    (out / ".nojekyll").write_text("", encoding="utf-8")   # GitHub Pages 의 Jekyll 처리 끄기
    shutil.copy2(HERE / "assets" / "site.css", out / "site.css")
    shutil.copy2(HERE / "assets" / "landing.css", out / "landing.css")   # 랜딩 전용(2026-12-17)
    shutil.copy2(HERE / "assets" / "figure.js", out / "figure.js")
    figure.SITE = SITE_TITLE
    shutil.copytree(HERE / "assets" / "img", out / "img")               # 연구안보 머리 사진(Gemini 생성)

    (out / "data.html").write_text(relabel(render_data(reports)), encoding="utf-8")
    (out / "codebook.html").write_text(relabel(render_codebook()), encoding="utf-8")
    for report in reports:
        (out / "r" / f"{report.slug}.html").write_text(relabel(render_report(report)), encoding="utf-8")

    # 패널 모듈은 자기 JSON 을 쓰고 페이지 사양(file + page() 인자)을 돌려준다. 틀은 여기서 한 번에 씌운다.
    panel1 = ip_risk_site.build(out, STATE.get("data_end_date", "—")) if in_scope("1") else []
    panel2 = ai_coop_site.build(out) if in_scope("2") else []
    panel3 = subsea_site.build(out) if in_scope("3") else []   # 해저케이블 한 쪽(2026-12-23)
    panel3 = [s for s in panel3 if in_scope(s.get("panel", "3"))]
    panel5 = research_security_site.build(out) if in_scope("5") else []   # Research Security(패널 5)
    panel6 = render_reconnection() if in_scope("6") else []   # Reconnection Dynamics(패널 6)
    for spec in panel1 + panel2 + panel3 + panel5 + panel6:
        spec = dict(spec)
        spec.pop("panel", None)
        (out / spec.pop("file")).write_text(relabel(page(**spec)), encoding="utf-8")
    (out / "index.html").write_text(relabel(render_index(out)), encoding="utf-8")   # 카드 수치가 패널 JSON 을 읽으므로 마지막에

    if not quiet:
        size = sum(p.stat().st_size for p in out.rglob("*") if p.is_file())
        print(f"    사이트 생성({scope})   리포트 {len(reports)}건, 패널1 {bool(panel1)}, 패널2 {bool(panel2)}, 패널3 {bool(panel3)}, {size / 1024:,.0f}KB")
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=f"{SITE_TITLE} 사이트 생성")
    parser.add_argument("--logs", type=Path, default=LOGS)
    parser.add_argument("--out", type=Path, default=SITE)
    parser.add_argument("--scope", choices=tuple(SCOPES), default="public",
                        help="public = 패널 2(GitHub Pages), private = 패널 1·3·5·6(Cloudflare Pages, 로그인), all = 전부")
    parser.add_argument("--open", action="store_true", help="만든 뒤 브라우저로 열기")
    args = parser.parse_args()

    if not args.logs.is_dir():
        print(f"logs 폴더가 없습니다: {args.logs}")
        return 1

    out = build(args.logs, args.out, scope=args.scope)

    if args.open:
        import webbrowser
        webbrowser.open((out / "index.html").resolve().as_uri())
    return 0


if __name__ == "__main__":
    sys.exit(main())


