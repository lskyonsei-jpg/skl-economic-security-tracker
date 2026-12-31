"""SKL Economic Security Tracker — 변경 내역을 정적 웹사이트로 만든다.

logs/change_report_*.md 를 읽어 site/ 아래에 HTML을 쓴다. 비밀값은 다루지
않는다. 배포는 GitHub Actions(.github/workflows/pipeline.yml)가 site/ 를
GitHub Pages 로 올린다(2026-10-22, Cloudflare Pages 에서 이전).

  site/
    index.html              첫 화면(사진, 이름, 고정 링크). landing.css. 프로젝트 목록은 projects.html
    newindustrialpolicy.html, aicooperation.html, records.html, review.html, data.html
    admin.html, admindesign.html, codebook.html   비공개 사이트의 Admin(SKL 계정만). codebook 은 문서/코드북_패널_en.md + 문서/코드북_en.md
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
import report_en
import research_security_site
import subsea_site

HERE = Path(__file__).resolve().parents[1]   # 저장소 루트
LOGS = HERE / "logs"
SITE = HERE / "site"
DOCS = HERE / "문서"
CODEBOOK_PANELS = DOCS / "코드북_패널_en.md"   # 화면 방법론(패널 1·2) — codebook.html 앞부분
CODEBOOK_GTA = DOCS / "코드북_en.md"           # GTA 자료 코드북 — codebook.html 뒷부분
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
        return self.when.strftime("%Y%m%d%H%M%S")

    @property
    def data_date(self) -> str:
        return self.meta.get("자료 기준일") or self.when.strftime("%Y-%m-%d")


# ---- 모든 페이지의 틀(내비·히어로·Last update·푸터)은 여기 page() 하나만 만든다 (2026-10-23).
# 패널 모듈(ip_risk_site, ai_coop_site)은 히어로 안쪽과 본문만 돌려주고 틀은 쓰지 않는다. 전에는 Industrial Policy
# 페이지가 손으로 쓴 템플릿에 내비·푸터를 따로 들고 있어서, 다른 페이지에서 지운 Review 메뉴가 그 페이지에만 남았다.
NAV = [("subseacables.html", "Subsea Cables"), ("newindustrialpolicy.html", "New Industrial Policy"), ("aicooperation.html", "AI Cooperation"),
       ("researchsecurity.html", "Research Security")]
# 내용이 아직 없는 프로젝트(2026-12-31). 페이지는 만들고 목록과 메뉴에 TBD 로 적는다. 내용이 들어가면 여기서 빼고 패널 모듈을 만든다.
# 파일: 하위 항목. 하위 항목이 정해진 프로젝트는 그 제목을 싣는다
TBD = {"satellites.html": (), "reconnectiondynamics.html": ("Semiconductors", "Rare Earths"), "mic20.html": ()}
# Admin(비공개 사이트, SKL 계정만): 계정, 색과 레퍼런스 사진, 코드북. 접근은 functions/_middleware.js 가 막는다(2026-12-30).
ADMIN_TABS = [("/admin", "Accounts"), ("/admindesign", "Design"), ("/codebook", "Codebook")]
PANEL2_PAGES = ("aicooperation.html", "records.html", "review.html")   # AI Cooperation 아래 Dashboard · Records · Review 탭
HOME_ICON = ('<svg class="mark" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 11.5 12 4l9 7.5v8a1 1 0 0 1-1 1h-5.5v-6h-5v6H4a1 1 0 0 1-1-1z" '
             'fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>')



def asset_v(name: str) -> str:
    """CSS·JS 링크 뒤에 붙이는 내용 해시. 브라우저가 옛 파일을 캐시해 새 HTML 과 어긋나는 일을 막는다."""
    return hashlib.md5((HERE / "assets" / name).read_bytes()).hexdigest()[:8]


# 사이트 범위(2026-12-17): 공개(GitHub Pages) = 패널 2(한미 AI 협력)만, 비공개(Cloudflare Pages + 로그인) = 패널 1·3·5·6.
# 2026-12-19: 해저케이블을 미-중(패널 3, subseacables.html)과 영-미(패널 4, subsea_ukus.html) 두 패널로 나눴다.
# 2026-12-21: 다시 한 패널(3, Subsea Cables)로 묶고 미-중, 영-미, 그림(subsea_figs.html) 세 쪽을 하위 탭으로 둔다. 패널 4 번호는 비운다.
# 2026-12-23: 네 쪽을 subseacables.html 한 쪽으로 합쳤다.
# build(scope=...) 가 이 값을 바꾸고, 내비·랜딩·자료·코드북이 모두 이 값을 보고 그 범위의 패널만 싣는다.
SCOPES = {"public": ("2",), "private": ("1", "3", "5", "6", "7", "8"), "all": ("1", "2", "3", "5", "6", "7", "8")}
PANEL_OF = {"newindustrialpolicy.html": "1", "aicooperation.html": "2", "subseacables.html": "3", "researchsecurity.html": "5",
            "reconnectiondynamics.html": "6", "satellites.html": "7", "mic20.html": "8"}
SCOPE_PANELS: tuple[str, ...] = SCOPES["all"]
SCOPE = "all"

# 두 사이트는 이름과 첫 화면이 다르다(2026-12-17). 공개 = 한미 AI 협력 트래커 하나라서 사이트 이름이 곧 트래커 이름이고 패널 번호가 없다.
# 비공개 = Economic Security Tracker, 패널 번호를 1·2·3으로 다시 매긴다(내부 번호 3 → 화면 2, 4 → 3). 첫 화면은 한 화면으로 고정하고, 비공개 사이트의 프로젝트 목록은 projects.html 에 둔다.
SITE_TITLES = {"public": "SKL Korea–U.S. AI Cooperation Tracker", "private": "SKL Economic Security Tracker", "all": "SKL Economic Security Tracker"}
HERO_WORDS = {"public": ("Korea–U.S.", "AI Cooperation", "Tracker"), "private": ("Economic", "Security", "Tracker"), "all": ("Economic", "Security", "Tracker")}
RELABEL = {   # 화면 글자만 바꾼다(파일·앵커·JSON 은 내부 번호 그대로)
    "public": (("Panel 2 · AI Cooperation", "AI Cooperation"), ("Panel 2: ", ""), ("<td>Panel 2</td>", "<td>AI Cooperation</td>")),
    "private": (("Panels 1, 3 and 5", "Panels 1, 2 and 3"), ("Panel 3", "Panel 2"), ("Panel 5", "Panel 3"), ("Panel 6", "Panel 4")),
    "all": (),
}
LOCK_ICON = ('<svg class="lock" viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="10.5" width="14" height="10" rx="2" fill="none" stroke="currentColor" stroke-width="1.8"/>'
             '<path d="M8.5 10.5V7.5a3.5 3.5 0 0 1 7 0v3" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>')


def relabel(text: str) -> str:
    for a, b in RELABEL[SCOPE]:
        text = text.replace(a, b)
    return text


def in_scope(panel: str) -> bool:
    """panel = "1"~"8" 또는 "Panel 1" 같은 표기. 공통 항목("Common", "")은 늘 싣는다."""
    m = re.search(r"[1-8]", panel or "")
    return (m.group(0) in SCOPE_PANELS) if m else True


# 휴대폰(768px 미만) 메뉴 여닫기: 오른쪽 위 단추로 열고, 바깥을 누르거나 Esc 를 누르면 닫는다.
NAV_JS = """<script>(()=>{const b=document.querySelector('.menu-btn'),m=document.getElementById('menu');
const q=matchMedia('(max-width: 767.98px)');
const set=o=>{b.setAttribute('aria-expanded',o);m.classList.toggle('open',o);m.inert=q.matches&&!o};set(false);q.addEventListener('change',()=>set(false));
b.addEventListener('click',()=>set(b.getAttribute('aria-expanded')!=='true'));
document.addEventListener('click',e=>{if(!e.target.closest('.site-nav'))set(false)});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&m.classList.contains('open')){set(false);b.focus()}});
const h=document.querySelector('.has-sub');if(h){const off=v=>h.classList.toggle('off',v);for(const v of ['mouseenter','mouseleave'])h.addEventListener(v,()=>off(false));h.addEventListener('focusout',e=>{if(!h.contains(e.relatedTarget))off(false)});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&h.matches(':hover,:focus-within')){if(h.contains(document.activeElement))h.firstElementChild.focus();off(true)}})}})()</script>"""


CUR = 'aria-current="page"'
M_ONLY = ' class="m-only"'   # 휴대폰 서랍 메뉴에만 보이는 항목
# 페이지 머리와 첫 화면의 사진(Gemini 생성, 2026-12-30). 자료가 아니라 분위기용이므로 설명 글을 붙이지 않는다.
PHOTO = {"mic20.html": "mic.jpg", "satellites.html": "telecom.jpg", "reconnectiondynamics.html": "reconnection.jpg", "newindustrialpolicy.html": "industrial.jpg", "subseacables.html": "subsea.jpg", "researchsecurity.html": "research.jpg",
         "aicooperation.html": "ai.jpg", "records.html": "ai.jpg", "review.html": "ai.jpg"}
PHOTO_Y = {"industrial.jpg": 84, "subsea.jpg": 88, "research.jpg": 66, "ai.jpg": 14}   # 페이지 머리에서 보일 세로 위치(%)
TOC_RE = re.compile(r'id="(figure[^"]+)"><div class="panel-head"><h2 class="panel-title"><span class="fig">(.*?)</span>(.*?)</h2>')


def nav(current: str) -> str:
    current = "aicooperation.html" if current in PANEL2_PAGES else current
    def link(h: str, t: str, cls: str = "") -> str:
        return f'<a{cls} href="{h}"{chr(32) + CUR if h == current else ""}>{t}</a>'

    if SCOPE == "public":
        items = "".join(link(h, t) for h, t in NAV if in_scope(PANEL_OF[h]))
    else:   # Projects 에 커서나 초점이 오면 프로젝트 이름이 펼쳐진다. 항목은 projects.html 과 같은 목록에서 읽는다(2026-12-30)
        sub = "".join(link(p[1], html.escape(project_name(p)) + ("<i>TBD</i>" if p[1] in TBD else "")) for p in shown_projects())
        items = (f'<div class="has-sub"><a href="projects.html"{chr(32) + CUR if current == "projects.html" or current in PANEL_OF else ""}>Projects</a>'
                 f'<div class="sub"><div>{sub}</div></div></div>')
    items += '<hr class="m-only">' + link("data.html", "Data")
    if SCOPE == "private":   # 계정(비밀번호 변경, 로그아웃)과 Admin. Admin 링크는 다른 계정에게 보내기 전에 _middleware.js 가 뺀다
        items += link("/account", "Account") + link("/admin", "Admin")
    lock = f'<span class="internal">{LOCK_ICON}Internal</span>' if SCOPE == "private" else ""
    return (f'<nav class="site-nav"><div class="bar"><a class="brand" href="index.html">{html.escape(SITE_TITLE)}</a>{lock}'
            '<button type="button" class="menu-btn" aria-expanded="false" aria-controls="menu" aria-label="Menu"><i></i><i></i><i></i></button></div>'
            f'<div class="menu" id="menu">{link("index.html", "Home", M_ONLY)}{items}</div></nav>' + NAV_JS)


def footer() -> str:
    return f'<footer class="site-footer"><div class="wrap"><span>{html.escape(SITE_TITLE)}. For research use.</span></div></footer>'


def build_meta() -> str:
    """만든 시각과 커밋은 화면에 적지 않고 머리말에만 남긴다(배포 확인용, 2026-12-30)."""
    return f'<meta name="build" content="{datetime.now():%Y-%m-%d %H:%M} {os.environ.get("GIT_SHA", "")[:7]}">'


FONTS = """<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" media="print" onload="this.media='all'" href="https://cdn.jsdelivr.net/npm/pretendard@1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.css">
<link rel="stylesheet" media="print" onload="this.media='all'" href="https://fonts.googleapis.com/css2?family=Istok+Web:wght@400;700&family=JetBrains+Mono:wght@400;500&display=swap">"""


def page(title: str, hero: str, body: str, *, current: str = "", asof: str | None = None,
         head: str = "", depth: int = 0) -> str:
    """hero 는 민트 띠 안쪽(eyebrow·h1 등). 비우면 띠와 Last update 를 넣지 않는다(변경 리포트).
    asof 는 히어로 아래의 자료 기준일. 주지 않으면 그 사이트의 기본 자료 기준일. 빈 문자열이면 적지 않는다."""
    asof = default_asof() if asof is None else asof
    up = "../" * depth
    chrome_nav = nav(current)
    foot = footer()
    if depth:
        chrome_nav = chrome_nav.replace('href="', f'href="{up}').replace(f'href="{up}/', 'href="/')
    figs = TOC_RE.findall(body)
    if len(figs) > 1:   # 그림이 둘 이상이면 왼쪽에 그림 목차를 둔다
        short = all(no.startswith("Figure ") for _, no, _ in figs)
        toc = "".join(f'<a href="#{i}"><span>{no[7:] if short else no}</span><span>{t}</span></a>' for i, no, t in figs)
        body = f'<div class="wrap cols"><nav class="toc" aria-label="Figures">{toc}</nav><div>{body}</div></div>'
    if hero:
        when = f'<p class="asof">Last Updated {html.escape(asof)}</p>' if asof else ""
        photo = PHOTO.get(current, "texture.jpg")
        head = f'\n<link rel="preload" as="image" href="{up}img/{photo}">' + head
        shot = f' data-photo="{up}img/{photo}"' if current in PHOTO else ""   # 프로젝트 사진에는 확대와 복사 단추를 둔다(figure.js)
        hero = f'<header class="hero"{shot} style="--ph:url({up}img/{photo});--py:{PHOTO_Y.get(photo, 50)}%"><div class="wrap">{hero}{when}</div></header>\n'
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
{build_meta()}
{FONTS}
<link rel="stylesheet" href="{up}site.css?v={asset_v('site.css')}">{head}
</head>
<body>
{chrome_nav}
{hero}{body}
{foot}{f'<script src="{up}figure.js?v={asset_v("figure.js")}"></script>' if 'data-fig=' in body or 'data-photo=' in hero else ""}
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
    body = report_en.html(to_html(report.text))   # 리포트 원본(logs)은 한국어, 화면은 영어
    head = '<main class="wrap" style="padding-top:32px"><a class="back" href="../index.html">← All reports</a>\n<article>\n'
    return page(f"Change report {report.data_date} · {SITE_TITLE}", "",
                head + body + "\n</article></main>", depth=1, current="index.html")


# 패널 카드: (번호, 파일, 제목, 보조 라벨). 적은 순서가 메뉴, projects.html, 첫 화면 장면의 순서다(2026-12-30 연구자 지정).
# 파일 이름이 곧 주소다. 프로젝트 이름을 소문자로 붙여 쓰고 하이픈과 밑줄을 쓰지 않는다(2026-12-31 연구자 지시). 바꾸면 functions/_middleware.js 의 MOVED 에 옛 주소를 적는다.
PANELS = [
    ("03", "subseacables.html", "Securitization of Subsea Infrastructure", "Subsea Cables"),
    ("01", "newindustrialpolicy.html", "Distortive Industrial Policy Tracker", "GTA × BSV × Fan"),
    ("07", "satellites.html", "Earth Observation & Telecommunication", "Satellites"),
    ("02", "aicooperation.html", "Korea–U.S. AI Cooperation Tracker", "AI Cooperation"),
    ("06", "reconnectiondynamics.html", "Fragmentation and Reconnection", "Reconnection Dynamics"),
    ("08", "mic20.html", "Military Industry Complex 2.0", "MIC 2.0"),
    ("05", "researchsecurity.html", "Cross-National Policy Comparison", "Research Security"),
]


def shown_projects() -> list[tuple]:
    """지금 사이트에 싣는 프로젝트. 메뉴와 projects.html 이 함께 쓴다."""
    return [p for p in PANELS if in_scope(PANEL_OF[p[1]])]


def project_name(p: tuple) -> str:
    return dict(NAV).get(p[1], p[3])


def card_photo(p: tuple) -> str:
    """목록과 첫 화면 박스에 쓰는 작은 대표사진(assets/img/s, 가로 720px). 큰 사진을 바꾸면 함께 다시 만든다."""
    return "img/s/" + PHOTO.get(p[1], "texture.jpg").replace(".jpg", ".webp")


def render_projects(asof: dict[str, str]) -> str:
    """projects.html: 프로젝트 목록. 순서는 PANELS 를 따른다."""
    rows = ""
    for p in shown_projects():
        _, href, name, _ = p
        rows += (f'<a class="proj" href="{href}"><img src="{card_photo(p)}" alt=""><span class="t"><b>{html.escape(project_name(p))}</b>{html.escape(name)}</span>'
                 f'<span class="d">{"TBD" if href in TBD else html.escape(asof.get(href) or "")}</span></a>')
    return page(f"Projects · {SITE_TITLE}", "<h1>Projects</h1>", f'<main class="wrap projs">{rows}</main>', current="projects.html", asof="")


ARROW = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h15M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>'


def render_stops() -> str:
    """첫 화면 장면 위에 뜨는 프로젝트 박스. 순서는 voyage.js 의 STOPS 와 같다. 좌우 배치는 landing.css 가 번갈아 정한다."""
    cards = ""
    for p in shown_projects():
        _, href, name, _ = p
        cards += (f'<a class="stop" href="{href}"><img src="{card_photo(p)}" width="720" height="405" alt=""><span class="n"><b>{html.escape(project_name(p))}</b>'
                  f'{"<i>TBD</i>" if href in TBD else ARROW}</span><span class="s">{html.escape(name)}</span></a>')
    return f'<section class="stops" aria-label="Projects">{cards}</section>'


# 첫 화면 장면(비공개 사이트): 정지 사진을 먼저 보이고 3D 장면(assets/voyage)이 준비되면 같은 구도로 겹쳐 바꾼다.
# 준비되기 전, WebGL 이 없는 기기, 움직임 줄이기 설정에서는 사진 한 화면 아래에 프로젝트 박스를 나란히 둔다.
VOYAGE_JS = """<script type="module">
const root=document.querySelector('.voyage'),cap=document.querySelectorAll('.cap, .go'),stops=document.querySelectorAll('.stop'),m=innerWidth/innerHeight<.9?'_m':'';
if(!matchMedia('(prefers-reduced-motion: reduce)').matches){
  try{
    const {start}=await import('./voyage/voyage.min.js?v=__V__');
    document.body.classList.add('long');   // 여기서부터 박스가 목록에서 장면 위로 옮겨 간다
    start({canvas:root.querySelector('canvas'),stage:root.querySelector('.home'),root,earth:'voyage/earth.webp',night:`voyage/night${m}.webp`,lab:`voyage/lab${m}.webp`,
      onReady:()=>document.body.classList.add('live'),
      onTitle:o=>cap.forEach(e=>{e.style.opacity=o;e.style.visibility=o<.02?'hidden':''}),
      onStop:i=>stops.forEach((e,k)=>e.classList.toggle('on',k===i))});
  }catch(e){document.body.classList.remove('long','live');console.warn(e)}
}
</script>"""


def render_index(asof: str) -> str:
    """첫 화면: 전폭 사진과 이름(2026-12-30). 비공개 사이트는 스크롤 장면의 구간마다 프로젝트 박스가 뜬다(render_stops).
    링크는 상단 메뉴가 없는 휴대폰에서만 보인다."""
    pending = ai_coop_site.pending_proposals() if in_scope("2") else []
    links = [("aicooperation.html", "AI Cooperation")] if SCOPE == "public" else [("projects.html", "Projects")]
    links += [("data.html", "Data")] + ([("review.html", f"Review ({len(pending)})")] if pending else [])
    voyage = SCOPE != "public"
    photo = "img/ai.jpg" if not voyage else "voyage/start.webp"
    if voyage:   # 휴대폰은 세로 구도의 사진을 쓴다
        preload = f'<link rel="preload" as="image" href="{photo}" media="(min-aspect-ratio: 9/10)"><link rel="preload" as="image" href="voyage/start_m.webp" media="(max-aspect-ratio: 8999/10000)">'
        bg = f'<picture><source media="(max-aspect-ratio: 8999/10000)" srcset="voyage/start_m.webp"><img class="bg" src="{photo}" alt=""></picture><canvas class="bg" aria-hidden="true"></canvas>'
    else:
        preload, bg = f'<link rel="preload" as="image" href="{photo}">', f'<img class="bg" src="{photo}" alt="">'
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(SITE_TITLE)}</title>
{build_meta()}
{preload}
{FONTS}
<link rel="stylesheet" href="site.css?v={asset_v('site.css')}">
<link rel="stylesheet" href="landing.css?v={asset_v('landing.css')}">
</head>
<body class="ln">
{nav("index.html").replace(f">{html.escape(SITE_TITLE)}</a>", ">SKL</a>", 1)}
{'<div class="voyage">' if voyage else ""}<main class="home{"" if voyage else " pale"}">
{bg}
<div class="cap"><h1 style="--n:{max(map(len, HERO_WORDS[SCOPE]))}">{"".join(f"<span>{html.escape(w)}</span>" for w in HERO_WORDS[SCOPE])}</h1>
<p class="when">Last Updated {html.escape(asof)}</p></div>
<nav class="go" aria-label="Sections">{"".join(f'<a href="{h}">{t}</a>' for h, t in links)}</nav>
</main>{render_stops() + "</div>" + VOYAGE_JS.replace("__V__", asset_v("voyage/voyage.min.js")) if voyage else ""}
</body>
</html>
"""


# 파이프라인이 실제로 호출하는 외부 API. 코드의 상수와 같이 바뀌어야 한다.
#   (이름, 끝점, 용도, 주기, 키, 코드 위치)
#   (패널, 이름, 끝점, 무엇을 하나, 주기, 키, 코드 위치)
APIS = [
    ("Panel 1", "Global Trade Alert API v2", "api.globaltradealert.org/api/v2/gta/data/", "Retrieves all government trade and industrial policy interventions daily. Source data for Panel 1.", "Daily", "GTA_API_KEY", "collect_gta.py"),
    ("Panel 1", "Hugging Face Hub", "industrialpolicygroup/industrialpolicy-classifier", "Downloads the BERT model (pinned version) that reads GTA intervention descriptions and classifies them as industrial policy or not. Only new interventions are classified.", "Daily", "None", "collect_gta.py"),
    ("Panel 1", "Harvard Dataverse", "dataverse.harvard.edu, doi:10.7910/DVN/LEJUQZ", "Foreign policy positions estimated from UN General Assembly votes (BSV ideal points). Basis for UN voting distance (Figures 4 to 8).", "Monthly, 4th", "None", "collect_reference.py"),
    ("Panel 1", "IMF Data SDMX 2.1", "api.imf.org/external/sdmx/2.1, IMF.STA,IMTS", "Merchandise trade of each country with the United States and China (DOTS). Collected for reference, not used in the current figures.", "Monthly, 4th", "None", "collect_reference.py"),
    ("Panel 1", "World Bank API v2", "api.worldbank.org/v2, NY.GDP.MKTP.CD", "Nominal GDP by country (WDI). Collected for reference, not used in the current figures.", "Monthly, 4th", "None", "collect_reference.py"),
    ("Panel 1", "Dyad Geopolitical Scores, version 1.1 (Fan 2025, MIT License)", "data/seed/industrial_policy/fan_us_cn_2010_2024.json (static seed)", "Relationship scores of the United States and China with 192 countries, 2010 to 2024 (Figures 4 to 8).", "Fixed (manual update)", "None", "ip_geo.py"),
    ("Panel 1", "Evenett et al. (2024)", "ip_risk_site.py (fixed values)", "Shares of stated motives of industrial policy in 2023 (Figure 1).", "Fixed (manual update)", "None", "ip_risk_site.py"),
    ("Panel 2", "Google News RSS, Bing News", "news.google.com/rss/search, bing.com/news/search", "Finds articles from the previous two days on Korea–U.S. AI cooperation. Starting point for new event candidates.", "Daily", "None", "ai_coop_tasks.py"),
    ("Panel 2", "Internet Archive Wayback", "archive.org/wayback/available", "Retrieves archived copies of paywalled articles.", "As needed", "None", "collect_ai_coop.py"),
    ("Panel 2", "Anthropic API", "claude-opus-5-5 (effort medium)", "Reads articles, codes events (form, actors, sector, amount) and proposes follow-ups and re-examination of existing events. Changes apply only after approval by the researcher.", "Daily", "ANTHROPIC_API_KEY", "collect_ai_coop.py, ai_coop_tasks.py"),
    ("Panel 2", "GitHub REST API", "api.github.com/repos/…/issues", "Reads approvals, rejections and deferrals submitted from the review page (Issues), applies them and closes the Issue.", "Daily", "GITHUB_TOKEN (Actions default)", "ai_coop_tasks.py"),
    ("Panel 3", "TeleGeography Submarine Cable Map API v3 (cable/all, cable/{id})", "data/seed/subsea/subsea_global_20261221.json, archive/subsea/subsea_uscn_20261219.json (static seed)", "Ready-for-service years and landing countries of cables worldwide (380 international cables) and 79 Pacific cables. Collected December 2026.", "Fixed (manual update)", "None", "subsea_panel_prep.py"),
    ("Panel 3", "Submarine cable list of map.kmcd.dev (unofficial, based on TeleGeography and other public sources)", "data/seed/subsea/subsea_pairs_20261231.json (static seed, country pairs)", "Years in service, including retired cables, and landing countries of 377 international subsea cables. Collected December 2026.", "Fixed (manual update)", "None", "subsea_network_prep.py"),
    ("Panel 3", "ITU Broadband Maps (BBMaps), operator and government announcements", "data/seed/subsea/subsea_pairs_20261231.json (static seed, country pairs)", "Terrestrial cross-border connections (233). Opening years are known for China’s terrestrial cables only. Collected December 2026.", "Fixed (manual update)", "None", "subsea_network_prep.py"),
    ("Panel 3", "Chinese and U.S. policy documents and press releases", "data/seed/subsea/subsea_figs_20261221.json (static seed)", "Dates and source links of policy events. Collected 2026-12-21.", "Fixed (manual update)", "None", "subsea_site.py"),
    ("Panel 5", "Official documents of governments and international organisations, Wassenaar Arrangement and EU dual-use regulation", "data/seed/research_security/research_security_20261230.json (static seed)", "Threat, strategy and governance coding for 10 cases, 50 policy documents, cross-references between documents and 30 starting dates. Collected 2026-12-29.", "Fixed (manual update)", "None", "research_security_site.py"),
    ("Common", "GitHub Release “state”", "gh release download/upload", "Stores GTA snapshots, the BERT prediction cache, reference data and event files. Starting point and result store of every run.", "Every run", "GITHUB_TOKEN (Actions default)", "pipeline.yml"),
    ("Common", "Gmail SMTP", "smtp.gmail.com:465", "Sends daily run results and failures by email.", "Daily", "MAIL_USER, MAIL_PASS", "pipeline.yml"),
]


def render_tbd() -> list[dict]:
    """내용이 아직 없는 프로젝트의 페이지: 이름, 부제, 정해진 하위 항목만 싣는다."""
    specs = []
    for p in shown_projects():
        _, href, name, _ = p
        if href in TBD:
            rows = "".join(f'<div class="tbd"><h2>{html.escape(t)}</h2><span>TBD</span></div>' for t in TBD[href] or (name,))
            specs.append({"file": href, "title": f"{project_name(p)} · SKL", "current": href, "asof": "",
                          "hero": f"<h1>{html.escape(project_name(p))}</h1>" + (f"<p>{html.escape(name)}</p>" if TBD[href] else ""), "body": f'<main class="wrap tbds">{rows}</main>'})
    return specs


def render_data(reports: list[Report]) -> str:
    repo = REPO_URL
    files = [("newindustrialpolicy.json", "Panel 1: motives, share of interventions with geopolitical purposes, differences by affected country, voting distance and relationship scores"),
             ("aicooperation.json", "Panel 2: events, aggregates and organisations"), ("aicooperation_events.xlsx", "Panel 2: full event records (all variables, Excel)"),
             ("subseacables.json", "Panel 3: country network of subsea and terrestrial cables in 2001, 2012, 2019 and 2026, access and brokerage by country, China’s terrestrial cables, ready-for-service dates"),
             ("researchsecurity.json", "Panel 5: threat, strategy and governance coding for 10 cases, 50 policy documents, cross-references and 30 starting dates (with source links)")]
    rows = "".join(f'<tr><td><a href="{f}" download>{f}</a></td><td>{html.escape(d)}</td></tr>' for f, d in files if in_scope(d.split(":")[0]))
    api_rows = "".join(
        f'<tr><td>{html.escape(panel)}</td><td>{html.escape(n)}<span class="small">{html.escape(ep)}</span><span class="small">{html.escape(where)}</span></td>'
        f'<td>{html.escape(use)}</td><td>{html.escape(when)}</td><td>{html.escape(key)}</td></tr>'
        for panel, n, ep, use, when, key, where in APIS if in_scope(panel))
    body = (f'<section class="section"><div class="wrap grid grid-2"><div class="panel"><div class="panel-head">Site data files</div>'
            f'<div class="panel-body"><table><tbody>{rows}</tbody></table></div></div>'
            f'<div class="panel"><div class="panel-head">Repository</div><div class="panel-body"><p><a href="{repo}">github.com/lskyonsei-jpg/skl-economic-security-tracker</a></p>'
            f'<p><a href="{repo}/releases/tag/state">Release “state”</a>: master.parquet (all GTA interventions with BERT labels), prediction_cache.json, state.json, change reports, reference data and AI cooperation event files</p>'
            f'<p><a href="{repo}/actions">Actions</a>: record of daily updates and deployments at 06:00 KST</p>'
            f'</div></div></div></section>'
            f'<section class="section"><div class="wrap"><span class="eyebrow" style="text-transform:none">APIs</span><div class="panel"><div class="panel-head" style="text-transform:none">Connected APIs</div>'
            f'<div class="tablebox" style="border:0;margin:0"><table class="api-table"><thead><tr><th style="width:11%">Panel</th><th style="width:34%">API and code</th><th>Use</th><th style="width:11%">Frequency</th><th style="width:15%">Key</th></tr></thead><tbody>{api_rows}</tbody></table></div>'
            f'<div class="panel-body"><p class="note">Keys are stored only in GitHub Secrets and are not included in the code.</p></div></div></div></section>')
    items = "".join(f'<li><span class="d">{html.escape(r.data_date)}</span><a href="r/{r.slug}.html">{html.escape(report_en.text(r.meta.get("실행 모드") or "") or "Change report")} →</a></li>' for r in reports)
    if in_scope("1"):   # GTA 변경 리포트는 패널 1 자료
        body += (f'<section class="section"><div class="wrap"><span class="eyebrow">GTA change reports</span><div class="panel"><div class="panel-body">'
                 f'<ul class="changes">{items or "<li>None</li>"}</ul></div></div></div></section>')
    body += '<div class="wrap"><p class="small credit">Photos generated with Gemini.' + (" City lights on the home page: GeoNames." if SCOPE != "public" else "") + '</p></div>'
    return page(f"Data · {SITE_TITLE}", '<h1>Data</h1>', body, current="data.html")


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
    """codebook.html — 패널 방법론(문서/코드북_패널_en.md) + GTA 자료 코드북(문서/코드북_en.md). 한국어 원본(코드북_패널.md, 코드북.md)과 함께 고친다."""
    parts = []
    panels = CODEBOOK_PANELS.read_text(encoding="utf-8") if CODEBOOK_PANELS.is_file() else ""
    gta = CODEBOOK_GTA.read_text(encoding="utf-8") if CODEBOOK_GTA.is_file() else ""
    # GTA 코드북의 h1 은 페이지 제목과 겹친다. h2 로 한 단계 내리고 앵커를 단다.
    panels = re.sub(r"^# .*$", "", panels, count=1, flags=re.M)
    gta = re.sub(r"^# .*$", "", gta, count=1, flags=re.M)
    gta = re.sub(r"^### ", "#### ", gta, flags=re.M)
    gta = re.sub(r"^## ", "### ", gta, flags=re.M)
    gta = "## {#gta} GTA Data Codebook (master.parquet column definitions)\n\n" + gta.strip()
    # Admin 안의 코드북은 두 사이트의 패널을 모두 싣는다. 화면 번호가 없는 AI 협력(내부 번호 2)은 번호를 이름으로 바꾼다.
    panels = panels.replace("} Panel 2: ", "} AI Cooperation: ").replace("Panel 2", "AI Cooperation")
    for text in (panels, gta):
        if text.strip():
            parts.append(collapse_h2(md_to_html_plain(text)))
    body = (f'<section class="section"><div class="wrap"><div class="codebook">{"".join(parts)}</div></div></section>')
    return page(f"Codebook · {SITE_TITLE}", admin_hero("/codebook"), body, current="/admin", asof="")


def admin_hero(current: str) -> str:
    tabs = "".join(f'<a href="{h}"{chr(32) + CUR if h == current else ""}>{t}</a>' for h, t in ADMIN_TABS)
    return f'<div class="hero-row"><h1>Admin</h1><nav class="subnav" aria-label="Admin">{tabs}</nav></div>'


# Design 탭에 싣는 색: (이름, 토큰, 쓰는 곳). 값은 assets/site.css 의 :root 에서 읽으므로 거기만 고치면 된다.
PALETTE = [
    ("Core colours", [("Ultramarine", "--bg", "Background of all pages"), ("Coral", "--accent", "Current position in menus and contents"), ("Ivory", "--title", "Headings")]),
    ("Text, surfaces, lines", [("Body text", "--ink", "Body text"), ("Secondary text", "--ink-2", "Descriptions, axis titles"), ("Muted text", "--muted", "Dates, sources"),
                 ("Light surface", "--surface-2", "Menu drawer, tooltips"), ("Line", "--line", "Tables and dividers"), ("Strong line", "--line-strong", "Button borders")]),
    ("Figures", [("United States", "--fig-us", "Points and lines for the United States"), ("China", "--fig-cn", "Points and lines for China")]),
]


def render_admin() -> dict[str, str]:
    """admin.html, admindesign.html 의 틀. 계정 표(#accounts)와 레퍼런스 사진(#refs)은 요청 때 _middleware.js 가 채운다."""
    css = (HERE / "assets" / "site.css").read_text(encoding="utf-8")
    token = lambda t: re.search(re.escape(t) + r":\s*(#[0-9a-fA-F]{6});", css).group(1).upper()
    rgb = lambda v: ", ".join(str(int(v[i:i + 2], 16)) for i in (1, 3, 5))
    groups = "".join(
        f"<h2>{name}</h2><div class=\"adm-colors{' main' if i == 0 else ''}\">" + "".join(
            f'<div><i style="background:{token(t)}"></i><b>{label}</b><code>{token(t)}</code><code>rgb({rgb(token(t))})</code><span class="muted">{use}</span></div>' for label, t, use in rows) + "</div>"
        for i, (name, rows) in enumerate(PALETTE))
    wrap = lambda inner: f'<main class="wrap adm">{inner}</main>'
    return {"admin.html": page(f"Admin · {SITE_TITLE}", admin_hero("/admin"), wrap('<div id="accounts"></div>'), current="/admin", asof=""),
            "admindesign.html": page(f"Design · {SITE_TITLE}", admin_hero("/admindesign"), wrap(groups + '<h2>Reference photos</h2><div id="refs"></div>'), current="/admin", asof="")}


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
    if scope != "public":   # 첫 화면 장면
        (out / "voyage").mkdir()
        for name in ("voyage.min.js", "earth.webp", "night.webp", "night_m.webp", "lab.webp", "lab_m.webp", "start.webp", "start_m.webp"):
            shutil.copy2(HERE / "assets" / "voyage" / name, out / "voyage" / name)
    figure.SITE = SITE_TITLE
    shutil.copytree(HERE / "assets" / "img", out / "img")               # 머리 사진(Gemini 생성)

    (out / "data.html").write_text(relabel(render_data(reports)), encoding="utf-8")
    figure.CODEBOOK = scope == "private"   # 공개 사이트에는 코드북을 싣지 않는다(2026-12-30)
    if scope == "private":
        for name, text in {"codebook.html": render_codebook(), **render_admin()}.items():
            (out / name).write_text(relabel(text), encoding="utf-8")
    for report in reports:
        (out / "r" / f"{report.slug}.html").write_text(relabel(render_report(report)), encoding="utf-8")

    # 패널 모듈은 자기 JSON 을 쓰고 페이지 사양(file + page() 인자)을 돌려준다. 틀은 여기서 한 번에 씌운다.
    panel1 = ip_risk_site.build(out, STATE.get("data_end_date", "—")) if in_scope("1") else []
    panel2 = ai_coop_site.build(out) if in_scope("2") else []
    panel3 = subsea_site.build(out) if in_scope("3") else []   # 해저케이블 한 쪽(2026-12-23)
    panel3 = [s for s in panel3 if in_scope(s.get("panel", "3"))]
    panel5 = research_security_site.build(out) if in_scope("5") else []   # Research Security(패널 5)
    tbd = render_tbd()
    specs = panel1 + panel2 + panel3 + panel5 + tbd
    if scope != "public":
        (out / "projects.html").write_text(relabel(render_projects({x["file"]: x.get("asof") or "" for x in specs})), encoding="utf-8")
    if scope == "public":   # 옛 주소를 새 주소로 보낸다. 비공개 사이트는 _middleware.js 의 MOVED 가 한다
        (out / "ai_coop.html").write_text('<!doctype html><meta charset="utf-8"><title>AI Cooperation</title><link rel="canonical" href="aicooperation.html">'
                                          '<script>location.replace("aicooperation.html"+location.search+location.hash)</script><meta http-equiv="refresh" content="0;url=aicooperation.html">', encoding="utf-8")
    for spec in specs:
        spec = dict(spec)
        spec.pop("panel", None)
        (out / spec.pop("file")).write_text(relabel(page(**spec)), encoding="utf-8")
    (out / "index.html").write_text(relabel(render_index(max((x.get("asof") or "" for x in specs), default=""))), encoding="utf-8")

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


