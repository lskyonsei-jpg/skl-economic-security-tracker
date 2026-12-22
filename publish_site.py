"""SKL Economic Security Tracker — 변경 내역을 정적 웹사이트로 만든다.

logs/change_report_*.md 를 읽어 site/ 아래에 HTML을 쓴다. 비밀값은 다루지
않는다. 배포는 GitHub Actions(.github/workflows/pipeline.yml)가 site/ 를
GitHub Pages 로 올린다(2026-10-22, Cloudflare Pages 에서 이전).

  site/
    index.html              랜딩(지구본 히어로 + 판단 대기 + 패널 3개 + 최근 변경). landing.css·landing.js·img/
    ip_risk.html, ai_coop.html, records.html, review.html, data.html
    codebook.html           문서/코드북_패널.md + 문서/코드북.md 를 접힌 절로
    r/<stamp>.html          변경 리포트 하나

markdown 변환은 markdown 라이브러리에 맡긴다. 직접 짜지 않는 이유는 리포트
표 칸이 GTA 원문을 그대로 담기 때문이다. auto_update.py 의 cell() 은 `|` 만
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
from datetime import datetime
from pathlib import Path

import ai_coop_site
import ip_risk_site
import subsea_figs
import subsea_figs2
import research_security_site
import subsea_site

HERE = Path(__file__).resolve().parent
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
       ("research_security.html", "Research Security"),
       ("data.html", "Data"), ("codebook.html", "Codebook")]
PANEL2_PAGES = ("ai_coop.html", "records.html", "review.html")   # AI Cooperation 아래 Dashboard · Records · Review 탭
SUBSEA_PAGES = ("subsea.html", "subsea_ukus.html", "subsea_figs.html", "subsea_figs2.html")   # Subsea Cables 아래 US–China · UK–US · Figures · Figures 2 탭(2026-12-21)
HOME_ICON = ('<svg class="mark" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 11.5 12 4l9 7.5v8a1 1 0 0 1-1 1h-5.5v-6h-5v6H4a1 1 0 0 1-1-1z" '
             'fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>')



def asset_v(name: str) -> str:
    """CSS·JS 링크 뒤에 붙이는 내용 해시. 브라우저가 옛 파일을 캐시해 새 HTML 과 어긋나는 일을 막는다."""
    return hashlib.md5((HERE / "assets" / name).read_bytes()).hexdigest()[:8]


# 사이트 범위(2026-12-17): 공개(GitHub Pages) = 패널 2(한미 AI 협력)만, 비공개(Cloudflare Pages + Access 로그인) = 패널 1·3·4·5.
# 2026-12-19: 해저케이블을 미-중(패널 3, subsea.html)과 영-미(패널 4, subsea_ukus.html) 두 패널로 나눴다.
# 2026-12-21: 다시 한 패널(3, Subsea Cables)로 묶고 미-중, 영-미, 그림(subsea_figs.html) 세 쪽을 하위 탭으로 둔다. 패널 4 번호는 비운다.
# build(scope=...) 가 이 값을 바꾸고, 내비·랜딩·자료·코드북이 모두 이 값을 보고 그 범위의 패널만 싣는다.
SCOPES = {"public": ("2",), "private": ("1", "3", "5"), "all": ("1", "2", "3", "5")}
PANEL_OF = {"ip_risk.html": "1", "ai_coop.html": "2", "subsea.html": "3", "subsea_ukus.html": "3", "subsea_figs.html": "3", "subsea_figs2.html": "3", "research_security.html": "5"}
SCOPE_PANELS: tuple[str, ...] = SCOPES["all"]
SCOPE = "all"

# 두 사이트는 이름과 첫 화면이 다르다(2026-12-17). 공개 = 한미 AI 협력 트래커 하나라서 사이트 이름이 곧 트래커 이름이고 패널 번호가 없다.
# 비공개 = Economic Security Tracker, 패널 번호를 1·2·3으로 다시 매긴다(내부 번호 3 → 화면 2, 4 → 3). 첫 화면은 공개 = 유리 지구본, 비공개 = 밤바다 수평선.
SITE_TITLES = {"public": "SKL Korea–U.S. AI Cooperation Tracker", "private": "SKL Economic Security Tracker", "all": "SKL Economic Security Tracker"}
HERO_WORDS = {"public": ("Korea–U.S.", "AI Cooperation", "Tracker"), "private": ("Economic Security", "Tracker"), "all": ("Economic Security", "Tracker")}
CODA_WORDS = {"public": ("AI", "COOPERATION"), "private": ("ECONOMIC", "SECURITY"), "all": ("ECONOMIC", "SECURITY")}
RELABEL = {   # 화면 글자만 바꾼다(파일·앵커·JSON 은 내부 번호 그대로)
    "public": (("Panel 2 · AI Cooperation", "AI Cooperation"), ("패널 2 — ", ""), ("<td>패널 2</td>", "<td>AI 협력</td>"),
               ("패널 1과는 별개의 작업으로 돌아 서로 영향을 주지 않는다. ", "")),
    "private": (("Panel 3", "Panel 2"), ("Panel 5", "Panel 3"), ("패널 1·3·5", "패널 1·2·3"), ("패널 3", "패널 2"), ("패널 5", "패널 3")),
    "all": (),
}
LOCK_ICON = ('<svg class="lock" viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="10.5" width="14" height="10" rx="2" fill="none" stroke="currentColor" stroke-width="1.8"/>'
             '<path d="M8.5 10.5V7.5a3.5 3.5 0 0 1 7 0v3" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>')


def relabel(text: str) -> str:
    for a, b in RELABEL[SCOPE]:
        text = text.replace(a, b)
    return text


def in_scope(panel: str) -> bool:
    """panel = "1"~"4" 또는 "패널 1" 같은 표기. 공통 항목("공통", "")은 늘 싣는다."""
    m = re.search(r"[12345]", panel or "")
    return (m.group(0) in SCOPE_PANELS) if m else True


def nav(current: str) -> str:
    current = "ai_coop.html" if current in PANEL2_PAGES else "subsea.html" if current in SUBSEA_PAGES else current
    cur = ' aria-current="page"'
    items = "".join(f'<a href="{h}"{cur if h == current else ""}>{t}</a>' for h, t in NAV if in_scope(PANEL_OF.get(h, "")))
    lock = f'<span class="internal">{LOCK_ICON}Internal</span>' if SCOPE == "private" else ""
    if SCOPE == "private":   # 로그인 계정 화면(functions/_middleware.js): 비밀번호 변경, 로그아웃, 계정 관리
        items += '<a href="/account">Account</a>'
    return (f'<nav class="site-nav"><div class="wrap"><a class="brand" href="index.html">{HOME_ICON}{html.escape(SITE_TITLE)}{lock}</a>'
            f'<div class="links">{items}</div></div></nav>')


def footer(asof: str, built: str) -> str:
    sha = os.environ.get("GIT_SHA", "")[:7]
    data = f"자료 {html.escape(asof)} · " if asof else ""
    return (f'<footer class="site-footer"><div class="wrap"><span>{html.escape(SITE_TITLE)} · 연구용 자료</span>'
            f'<span class="build">{data}빌드 {html.escape(built)}{(" · " + sha) if sha else ""}</span></div></footer>')


def page(title: str, hero: str, body: str, *, current: str = "", asof: str | None = None,
         head: str = "", depth: int = 0) -> str:
    """hero 는 민트 띠 안쪽(eyebrow·h1 등). 비우면 띠와 Last update 를 넣지 않는다(변경 리포트).
    asof 는 푸터의 자료 기준일. 주지 않으면 GTA 자료 기준일(state.json)."""
    now = datetime.now()
    up = "../" * depth
    chrome_nav = nav(current)
    foot = footer(STATE.get("data_end_date", "—") if asof is None else asof, now.strftime("%Y-%m-%d %H:%M"))
    if depth:
        chrome_nav = chrome_nav.replace('href="', f'href="{up}').replace(f'href="{up}/', 'href="/')
        foot = foot.replace('href="', f'href="{up}')
    if hero:   # Last update = 사이트를 마지막으로 만든 날 (자료 기준일은 푸터)
        hero = (f'<header class="hero"><div class="wrap">{hero}</div></header>\n'
                f'<div class="wrap last-update">Last update {now:%Y-%m-%d}</div>\n')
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
{foot}
</body>
</html>
"""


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


# 랜딩 "Recent changes" 이정표. 연구자가 정한 세 줄만 쓴다(2026-10-22). 변경 리포트 목록은 넣지 않는다.
MILESTONES = [   # (날짜, 내용, 패널). 패널이 ""이면 공통
    ("2026-08-18", "최초 구축", ""),
    ("2026-10-22", "사이트 이전 (GitHub Pages)", ""),
    ("2026-10-22", "[패널 추가] 한미 AI 협력 트래커", "2"),
    ("2026-12-16", "[패널 추가] 해저케이블 망 변화", "3"),
    ("2026-12-17", "[패널 개편] 해저케이블 안보화(2000년 이후)", "3"),
    ("2026-12-19", "[패널 분리] 해저케이블 미-중과 영-미 두 패널로 나누고 서로의 분석 방법 이식", "3"),
    ("2026-12-22", "[그림 수정] 해저케이블 그림 2 단순화: 미중 실제 용량과 기대 용량 직접 비교, 차트당 토글 1개 이하, 범례 통일, 민감도와 방법론은 접이식 표로 이동", "3"),
    ("2026-12-22", "[그림 수정] 해저케이블 그림 2: 미중 잔차에 거리 통제와 R², GDP 상호작용(UNGA 거리, 경쟁 쌍), 이벤트 스터디 처치 시점 분리와 동맹 구분, 조기 신호 대 전면 분절", "3"),
    ("2026-12-21", "[그림 추가] 해저케이블 그림 2: 미중 용량 대 수요 격차, GDP 계수의 유의성 추이, 2013 대 2017 이벤트 스터디(전처리 스크립트로 계산)", "3"),
    ("2026-12-21", "[그림 추가] 해저케이블 같은 해 통화량 대 직결 용량(연도 슬라이더), 정책 선언·결정·개통 연표(원자료 링크)", "3"),
    ("2026-12-21", "[패널 정리] 해저케이블 미-중, 영-미, 그림을 Subsea Cables 한 패널의 세 쪽으로 묶음", "3"),
    ("2026-12-21", "[패널 추가] 연구안보의 전개와 국제 프레임워크", "5"),
]


# 패널 카드: (번호, 파일, 제목, 보조 라벨)
PANELS = [
    ("01", "ip_risk.html", "Distortive Industrial Policy Tracker", "GTA × BSV"),
    ("02", "ai_coop.html", "한미 AI 협력 트래커", "AI Cooperation"),
    ("03", "subsea.html", "해저케이블 안보화: 네트워크, 중심 이동, 그림", "Subsea Cables"),
    ("05", "research_security.html", "연구안보의 전개와 국제 프레임워크", "Research Security"),
]


def render_index() -> str:
    """랜딩은 page() 틀을 쓰지 않는다. 전폭 히어로(유리 지구본)와 섹션 구성이 달라서다.
    내비·푸터는 nav()·footer() 를 그대로 쓰고, CSS 는 site.css + landing.css, 움직임은 landing.js."""
    now = datetime.now()
    pending = ai_coop_site.pending_proposals() if in_scope("2") else []
    by = {k: sum(1 for p in pending if p["task"] == k) for k in "ABC"}
    n = len(pending)

    chrome_nav = nav("index.html")
    if n:   # 판단 대기는 패널 2(AI Cooperation) 하위라서 그 메뉴 바로 아래에 단다
        chrome_nav = chrome_nav.replace(
            '<a href="ai_coop.html">AI Cooperation</a>',
            '<span class="nv-ai"><a href="ai_coop.html">AI Cooperation</a>'
            f'<a class="signal-pill" href="review.html"><i class="pulse" aria-hidden="true"></i>'
            f'<span>판단 대기 <b>{n}건</b> ↗</span></a></span>')

    *w1, w2 = HERO_WORDS[SCOPE]
    sea = SCOPE == "private"
    visual = ('<div class="sea" aria-hidden="true"><img src="img/ocean.jpg" alt=""></div>' if sea else
              '<div class="globe-par" id="globePar"><div class="globe-float"><img class="globe-img" src="img/globe.jpg" alt="" aria-hidden="true"></div></div>')
    hero = (f'<header class="stage" id="stage">'
            '<div class="copy"><h1>' + "".join(f'<span class="l1">{html.escape(w)}</span>' for w in w1)
            + f'<span class="l2">{html.escape(w2)}</span></h1></div>'
            f'{visual}'
            '<canvas id="lightfield" aria-hidden="true"></canvas>'
            '<div class="foot"><span></span><a class="scroll-cue" href="#panels" aria-label="패널로 이동"><i>↓</i></a><span></span></div>'
            '</header>')

    waiting = ""
    if n:
        rows = "".join(f'<div class="row"><span class="k"><i>{k}</i>{label}</span><b>{by[k]}</b></div>'
                       for k, label in (("A", "새 사건"), ("B", "갱신"), ("C", "재검토")))
        waiting = ('<section class="sec waiting" id="waiting"><div class="wrap">'
                   '<div><span class="pill rv">판단 대기</span>'
                   f'<div class="big rv" style="--d:.12s"><span class="n" id="bigN" data-n="{n}">{n}</span><span class="u">건</span></div></div>'
                   f'<a class="gcard rv" style="--d:.24s" href="review.html"><div class="rows">{rows}'
                   '<span class="bt pri">검토 ↗</span></div></a>'
                   '</div></section>')

    shown = [p for p in PANELS if in_scope(PANEL_OF[p[1]])]
    cards = "".join(
        f'<a class="gcard pcard rv" style="--d:.{i + 1}s" href="{href}"><i class="spot"></i>'
        + (f'<div class="top"><span class="no">{i + 1:02d}</span></div>' if len(shown) > 1 else '')
        + f'<h3>{html.escape(title)}</h3><span class="tag">{html.escape(tag)}</span>'
        '<div class="go"><span>열기</span><span class="arr">↗</span></div></a>'
        for i, (no, href, title, tag) in enumerate(shown))   # 번호는 그 사이트 안에서 1부터 다시 센다
    horizon = "" if sea else '<img class="horizon" src="img/globe.jpg" alt="" aria-hidden="true">'
    panels = ('<section class="sec panels" id="panels">'
              f'{horizon}<div class="shade"></div>'
              f'<div class="wrap"><span class="pill rv">패널</span><div class="cards" style="--n:{len(shown)}">{cards}</div></div></section>')

    evs = "".join(
        f'<div class="ev rv" style="--d:.{i * 7 + 5:02d}s"><div class="d">{html.escape(d)}</div>'
        f'<div class="t">{html.escape(t)}</div></div>'
        for i, (d, t) in enumerate((d, t) for d, t, pn in MILESTONES if in_scope(pn)))
    changes = ('<section class="sec changes-sec" id="changes"><div class="wrap">'
               f'<span class="pill rv">최근 변경</span><div class="tl">{evs}</div></div></section>')
    c1, c2 = CODA_WORDS[SCOPE]
    coda = f'<section class="coda"><div class="wrap"><div class="mark-word rv">{c1}<span>{c2}</span></div></div></section>'
    foot = footer(STATE.get("data_end_date", "—"), now.strftime("%Y-%m-%d %H:%M"))
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(SITE_TITLE)}</title>
<link rel="stylesheet" href="site.css?v={asset_v('site.css')}">
<link rel="stylesheet" href="landing.css?v={asset_v('landing.css')}">
</head>
<body class="ln th-{SCOPE}">
{chrome_nav}
{hero}
{waiting}{panels}{changes}{coda}
{foot}
<script src="landing.js?v={asset_v('landing.js')}"></script>
</body>
</html>
"""


# 파이프라인이 실제로 호출하는 외부 API. 코드의 상수와 같이 바뀌어야 한다.
#   (이름, 끝점, 용도, 주기, 키, 코드 위치)
#   (패널, 이름, 끝점, 무엇을 하나, 주기, 키, 코드 위치)
APIS = [
    ("패널 1", "Global Trade Alert API v2", "api.globaltradealert.org/api/v2/gta/data/", "각국 정부의 무역·산업 개입 조치(intervention) 전량을 매일 받아 온다. 패널 1의 원자료.", "매일", "GTA_API_KEY", "auto_update.py"),
    ("패널 1", "Hugging Face Hub", "industrialpolicygroup/industrialpolicy-classifier", "GTA 조치 설명문을 읽고 산업정책인지 가려내는 BERT 모델을 내려받는다(버전 고정). 새로 들어온 조치만 분류한다.", "매일", "없음", "auto_update.py"),
    ("패널 1", "Harvard Dataverse", "dataverse.harvard.edu · doi:10.7910/DVN/LEJUQZ", "UN 총회 표결로 추정한 각국의 외교적 위치(BSV ideal point). 지정학적 거리와 블록 분류의 기준.", "매월 4일", "없음", "collect_reference.py"),
    ("패널 1", "IMF Data SDMX 2.1", "api.imf.org/external/sdmx/2.1 · IMF.STA,IMTS", "미국·중국과 각국 사이의 상품무역액(DOTS). 산점도의 원 크기와 표본 절단에 쓴다.", "매월 4일", "없음", "collect_reference.py"),
    ("패널 1", "World Bank API v2", "api.worldbank.org/v2 · NY.GDP.MKTP.CD", "각국 명목 GDP(WDI). 산점도 원 크기의 대안 지표.", "매월 4일", "없음", "collect_reference.py"),
    ("패널 2", "Google News RSS · Bing News", "news.google.com/rss/search · bing.com/news/search", "한미 AI 협력 관련 최근 2일 기사를 찾는다. 새 사건 후보의 출발점.", "매일", "없음", "ai_coop_tasks.py"),
    ("패널 2", "Internet Archive Wayback", "archive.org/wayback/available", "유료벽에 막힌 기사의 보관본을 대신 가져온다.", "필요 시", "없음", "collect_ai_coop.py"),
    ("패널 2", "Anthropic API", "claude-opus-5-5 (effort medium)", "기사를 읽고 사건을 코딩(형태·주체·분야·금액)하고, 기존 사건의 후속·재검토를 제안한다. 반영은 연구자 승인 뒤에만.", "매일", "ANTHROPIC_API_KEY", "collect_ai_coop.py · ai_coop_tasks.py"),
    ("패널 2", "GitHub REST API", "api.github.com/repos/…/issues", "판단 대기 페이지에서 제출한 승인·기각·보류(Issue)를 읽어 반영하고 Issue를 닫는다.", "매일", "GITHUB_TOKEN (Actions 기본)", "ai_coop_tasks.py"),
    ("패널 3", "FCC 육양 허가 문서, 운영사와 공급사 발표", "data/seed/subsea_pacific_20261217.json (정적 시드)", "2000년 이후 개통한 태평양 케이블 58건의 설계 용량(Tbps)과 출처. 2026-12-17 수집.", "고정(수동 갱신)", "없음", "subsea_pacific.py"),
    ("패널 3", "Bill Glover, Cable Timeline(atlantic-cable.com), Pike(2022) 표 3.2, 3.3", "data/seed/subsea_history_20261219.json (정적 시드)", "1850~2026년 국제 또는 대양횡단 케이블 구간 1,243건의 착지 지역, 당시 주권국, 운영사와 제조사 국적, 길이, 해역. 2026-12-19 수집.", "고정(수동 갱신)", "없음", "subsea_history.py"),
    ("패널 3", "FCC 2013 International Telecommunications Data(Table A1), 중국·미국 정책 문서와 보도자료", "data/seed/subsea_figs_20261221.json (정적 시드)", "미국 쌍별 음성 통화량(분, 청구 기준) 11개국, 정책 선언·결정 사건 14건과 출처. 2026-12-21 수집.", "고정(수동 갱신)", "없음", "subsea_figs.py"),
    ("패널 3", "TeleGeography Submarine Cable Map API v3 (cable/all, cable/{id})", "data/seed/subsea_global_20261221.json (정적 시드)", "전 세계 케이블 716건의 개통 연도와 착지국(주권국으로 묶음). 용량 없음, 퇴역 케이블 없음. 2026-12-21 수집.", "고정(수동 갱신)", "없음", "subsea_figs2_prep.py"),
    ("패널 3", "IMF DataMapper API v1 (NGDPD), World Bank API v2 (수도 좌표)", "data/seed/subsea_macro_20261221.json (정적 시드)", "146개국의 명목 GDP(십억 달러, 1995~2031년, 추정과 전망 포함)와 수도 위도와 경도. 2026-12-21 수집.", "고정(수동 갱신)", "없음", "subsea_figs2_prep.py"),
    ("패널 3", "Harvard Dataverse, Bailey·Strezhnev·Voeten UN General Assembly Ideal Points (doi:10.7910/DVN/LEJUQZ)", "data/seed/subsea_ideal_20261222.json (정적 시드)", "국가별 UN 총회 이상점(IdealPointFP) 1995~2025년. 그림 2-2의 지정학적 거리. CC0. 2026-12-22 수집.", "고정(수동 갱신)", "없음", "subsea_figs2_prep.py"),
    ("패널 3", "위 시드와 태평양 시드로 계산", "data/seed/subsea_figs2_result_20261221.json (전처리 결과)", "그림 2-1~2-3의 잔차, 5년 창 회귀계수와 상호작용, 이벤트 스터디와 DiD 계수. subsea_figs2_prep.py 로 재생성.", "시드 바뀔 때", "없음", "subsea_figs2_prep.py"),
    ("패널 3", "TeleGeography API v3, GLEIF LEI, 회사 공식 자료와 공시, IHO Sea Areas v3(Marine Regions)", "data/seed/subsea_uscn_20261219.json (정적 시드)", "망 그림과 같은 79건의 소유사와 공급사 국적, 해역별 경로 km, 미국과 중국의 비중과 중개 중심성. 2026-12-19 수집.", "고정(수동 갱신)", "없음", "subsea_uscn.py"),
    ("패널 5", "각국 정부와 국제기구의 공식 문서(정책 문서, 법령, 성명, 보고서)", "data/seed/research_security_20261221.json (정적 시드)", "7개국의 위협 인식, 전략, 거버넌스 시점과 국제 프레임워크 14건의 날짜와 근거 문서. 2026-12-21 수집.", "고정(수동 갱신)", "없음", "research_security_site.py"),
    ("공통", "GitHub Release “state”", "gh release download/upload", "GTA 스냅숏·BERT 예측 캐시·기준자료·사건 파일을 보관한다. 매 실행의 시작점이자 결과 저장소.", "매 실행", "GITHUB_TOKEN (Actions 기본)", "pipeline.yml"),
    ("공통", "Gmail SMTP", "smtp.gmail.com:465", "매일 실행 결과와 실패를 메일로 보낸다.", "매일", "MAIL_USER · MAIL_PASS", "pipeline.yml"),
]


def render_data(reports: list[Report]) -> str:
    repo = REPO_URL
    files = [("ip_risk.json", "패널 1 — 국가·연도별 BSV ideal point·블록·무역비중·GDP, 블록 구성"), ("ip_sectors.json", "패널 1 — 조치 단위 원자료(산점도·회귀)"),
             ("ai_coop.json", "패널 2 — 사건 목록·집계·기관 목록"), ("ai_coop_events.xlsx", "패널 2 — 사건 레코드 전체(변수 그대로, Excel)"),
             ("subsea_pacific.json", "패널 3 — 태평양 주요국 망: 케이블별 설계 용량(Tbps)과 출처"),
             ("subsea_history.json", "패널 3 — 1850년 이후 국제 케이블 구간 1,243건: 착지 지역, 당시 주권국, 운영사와 제조사 국적, 해역"),
             ("subsea_uscn.json", "패널 3 — 태평양 79건: 소유사와 공급사 국적(근거), 해역, 미국과 중국의 비중과 중개 중심성"),
             ("subsea_figs.json", "패널 3 — 그림 두 장 자료: 미국 쌍별 통화량(FCC 2013)과 연도별 직결 용량, 정책 연표 사건"),
             ("subsea_figs2.json", "패널 3 — 그림 2 계산 결과: 용량 대 수요 잔차와 격차, 5년 창 GDP 계수, 이벤트 스터디와 DiD(2013 대 2017)"),
             ("research_security.json", "패널 5 — 7개국의 위협, 전략, 거버넌스 시점과 국제 프레임워크 14건(근거 문서 링크 포함)")]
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
    return page(f"자료 · {SITE_TITLE}", '<span class="eyebrow">Data</span><h1>자료의 출처</h1>', body, current="data.html")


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
    return page(f"코드북 · {SITE_TITLE}", '<span class="eyebrow">Codebook</span><h1>코드북</h1>', body, current="codebook.html")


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
    """out 을 통째로 다시 만든다. 반환값은 out 경로. scope: public(패널 2) · private(패널 1·3·4·5) · all."""
    global SCOPE_PANELS, SCOPE, SITE_TITLE
    SCOPE_PANELS, SCOPE, SITE_TITLE = SCOPES[scope], scope, SITE_TITLES[scope]
    reports = collect(logs) if in_scope("1") else []
    if out.exists():
        shutil.rmtree(out, onexc=_force_remove)
    (out / "r").mkdir(parents=True)
    (out / ".nojekyll").write_text("", encoding="utf-8")   # GitHub Pages 의 Jekyll 처리 끄기
    shutil.copy2(HERE / "assets" / "site.css", out / "site.css")
    shutil.copy2(HERE / "assets" / "landing.css", out / "landing.css")   # 랜딩 전용(2026-12-17)
    shutil.copy2(HERE / "assets" / "landing.js", out / "landing.js")
    shutil.copytree(HERE / "assets" / "img", out / "img")               # 히어로 실사 이미지(Gemini 생성)

    (out / "index.html").write_text(relabel(render_index()), encoding="utf-8")
    (out / "data.html").write_text(relabel(render_data(reports)), encoding="utf-8")
    (out / "codebook.html").write_text(relabel(render_codebook()), encoding="utf-8")
    for report in reports:
        (out / "r" / f"{report.slug}.html").write_text(relabel(render_report(report)), encoding="utf-8")

    # 패널 모듈은 자기 JSON 을 쓰고 페이지 사양(file + page() 인자)을 돌려준다. 틀은 여기서 한 번에 씌운다.
    panel1 = ip_risk_site.build(out, STATE.get("data_end_date", "—")) if in_scope("1") else []
    panel2 = ai_coop_site.build(out) if in_scope("2") else []
    panel3 = subsea_site.build(out) if in_scope("3") else []   # 미-중과 영-미 두 페이지(둘 다 패널 3)
    panel3 += subsea_figs.build(out) if in_scope("3") else []   # 그림(2026-12-21, 패널 3 소속)
    panel3 += subsea_figs2.build(out) if in_scope("3") else []   # 그림 2(2026-12-21, 패널 3 소속)
    panel3 = [s for s in panel3 if in_scope(s.get("panel", "3"))]
    panel5 = research_security_site.build(out) if in_scope("5") else []   # Research Security(패널 5)
    for spec in panel1 + panel2 + panel3 + panel5:
        spec = dict(spec)
        spec.pop("panel", None)
        (out / spec.pop("file")).write_text(relabel(page(**spec)), encoding="utf-8")

    if not quiet:
        size = sum(p.stat().st_size for p in out.rglob("*") if p.is_file())
        print(f"    사이트 생성({scope})   리포트 {len(reports)}건, 패널1 {bool(panel1)}, 패널2 {bool(panel2)}, 패널3 {bool(panel3)}, {size / 1024:,.0f}KB")
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=f"{SITE_TITLE} 사이트 생성")
    parser.add_argument("--logs", type=Path, default=LOGS)
    parser.add_argument("--out", type=Path, default=SITE)
    parser.add_argument("--scope", choices=tuple(SCOPES), default="public",
                        help="public = 패널 2(GitHub Pages), private = 패널 1·3·4·5(Cloudflare Pages, 로그인), all = 전부")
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


