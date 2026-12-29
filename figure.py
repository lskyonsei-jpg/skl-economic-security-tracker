"""그림과 표의 공통 틀. 모든 패널이 같은 머리(번호, 제목, 코드북)와 바닥(자료, 기준일, 내려받기, 인용)을 쓴다 (2026-12-29).

PNG 저장, 화면 상태를 따르는 CSV, 인용 복사는 assets/figure.js 가 맡는다. 고정 자료의 CSV 는 write_csv() 로 빌드 때 만든다.
"""
from __future__ import annotations

import csv
import html
from datetime import date
from pathlib import Path

SITE = "SKL Economic Security Tracker"   # publish_site.build() 가 사이트 이름으로 바꾼다


def _e(s) -> str:
    return html.escape(str(s))


def head(no: str, title: str, code: str = "") -> str:
    link = f'<a href="codebook.html#{code}">코드북</a>' if code else ""
    return f'<div class="panel-head"><h2 class="panel-title"><span class="fig">{_e(no)}</span>{_e(title)}</h2>{link}</div>'


def foot(no: str, title: str, source: str, asof: str, *, png: bool = True, csv: str = "") -> str:
    """csv: 파일 경로(고정 자료) 또는 "js"(화면에 보이는 값. window.figCSV[그림 id] 가 행을 돌려준다)."""
    cite = f"{SITE}({date.today().year}), {no} “{title}”, 자료: {source}, 기준일 {asof}"
    tools = '<button type="button" data-fig="png">PNG</button>' if png else ""
    if csv == "js":
        tools += '<button type="button" data-fig="csv">CSV</button>'
    elif csv:
        tools += f'<a href="{_e(csv)}" download>CSV</a>'
    tools += f'<button type="button" data-fig="cite" data-cite="{_e(cite)}">인용 복사</button>'
    return f'<div class="fig-foot"><span class="fig-src">자료 {_e(source)}, 기준일 {_e(asof)}</span><span class="fig-tools">{tools}</span></div>'


def figure(fid: str, no: str, title: str, body: str, *, source: str, asof: str, code: str = "", png: bool = True, csv: str = "") -> str:
    return (f'<section class="panel figure" id="{fid}">{head(no, title, code)}<div class="fig-body">{body}</div>'
            f'{foot(no, title, source, asof, png=png, csv=csv)}</section>')


def write_csv(out: Path, name: str, header: list, rows) -> str:
    """out/csv/<name>.csv 를 쓰고 페이지에서 쓸 상대 경로를 돌려준다. 엑셀이 한글을 바로 읽도록 BOM 을 붙인다."""
    (out / "csv").mkdir(exist_ok=True)
    with (out / "csv" / f"{name}.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    return f"csv/{name}.csv"
