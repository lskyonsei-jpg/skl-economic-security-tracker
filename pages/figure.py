"""그림과 표의 공통 틀. 모든 패널이 같은 머리(번호, 제목, 코드북)와 바닥(자료, 기준일, 내려받기, 인용)을 쓴다 (2026-12-29).

PNG 저장, 화면 상태를 따르는 CSV, 인용 복사는 assets/figure.js 가 맡는다. 고정 자료의 CSV 는 write_csv() 로 빌드 때 만든다.
"""
from __future__ import annotations

import csv
import html
from datetime import date
from pathlib import Path

CODEBOOK = False   # 코드북 링크. publish_site.build() 가 비공개 사이트에서만 켠다
SITE = "SKL Economic Security Tracker"   # publish_site.build() 가 사이트 이름으로 바꾼다


def _e(s) -> str:
    return html.escape(str(s))


def _no(no: str) -> str:
    """패널 모듈은 "그림 1", "표 1" 로 적고 화면에는 영어로 싣는다(2026-12-30)."""
    return str(no).replace("그림 ", "Figure ").replace("표 ", "Table ")


def head(no: str, title: str, code: str = "") -> str:
    link = f'<a class="cb" href="codebook.html#{code}">Codebook ↗\ufe0e</a>' if code and CODEBOOK else ""
    return f'<div class="panel-head"><h2 class="panel-title"><span class="fig">{_e(_no(no))}</span>{_e(title)}</h2>{link}</div>'


def foot(no: str, title: str, source: str, asof: str, *, png: bool = True, csv: str = "") -> str:
    """csv: 파일 경로(고정 자료) 또는 "js"(화면에 보이는 값. window.figCSV[그림 id] 가 행을 돌려준다)."""
    cite = f"{SITE}({date.today().year}), {_no(no)}. “{title}”. Source: {source}. Last Updated {asof}"
    tools = '<button type="button" data-fig="png">PNG</button>' if png else ""
    if csv == "js":
        tools += '<button type="button" data-fig="csv">CSV</button>'
    elif csv:
        tools += f'<a href="{_e(csv)}" download>CSV</a>'
    tools += f'<button type="button" data-fig="cite" data-cite="{_e(cite)}">Cite</button>'
    return f'<div class="fig-foot"><span class="fig-src">Source: {_e(source)}. Last Updated {_e(asof)}</span><span class="fig-tools">{tools}</span></div>'


def figure(fid: str, no: str, title: str, body: str, *, source: str, asof: str, code: str = "", png: bool = True, csv: str = "", paper: bool = False) -> str:
    """paper: 흰 바탕의 논문용 그림(site.css 의 .paper). PNG 에도 흰 바탕에 그림만 담는다."""
    return (f'<section class="panel figure" id="{fid}">{head(no, title, code)}<div class="fig-body{" paper" if paper else ""}">{body}</div>'
            f'{foot(no, title, source, asof, png=png, csv=csv)}</section>')


def write_csv(out: Path, name: str, header: list, rows) -> str:
    """out/csv/<name>.csv 를 쓰고 페이지에서 쓸 상대 경로를 돌려준다. 엑셀이 한글을 바로 읽도록 BOM 을 붙인다."""
    (out / "csv").mkdir(exist_ok=True)
    with (out / "csv" / f"{name}.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    return f"csv/{name}.csv"
