"""패널 3 해저케이블: 태평양 망 비교와 사라진 연결(subsea.html). 틀은 publish_site.page().

그림: subsea_pacific.py(망 비교), subsea_ghost.py(사라진 연결 다섯 가지 표현).
본문은 Gemini 글 작성 스킬로 다듬은 문장(2026-12-17)이다.
"""
from __future__ import annotations

import html
import json
from pathlib import Path

import subsea_ghost as gh
import subsea_history as hi
import subsea_pacific as pac

TEXT = {'제목': '태평양 해저케이블 네트워크',
 '태그': ['해저케이블 네트워크의 안보화', '미중 클럽 간 분절화', '연결국가의 부상'],
 '1 제목': '2000년 이후 태평양 해저케이블 망',
 '1 설명': '2019년 이후 개통된 케이블에서는 미국과 중국의 직접 연결 노선이 사라지면서 양국의 군집 분리가 나타났으며, 2030년까지 개통 예정인 계획 케이블을 추가하더라도 이 분리 구조는 유지된다. 2000년부터 2018년 사이에 개통된 케이블에서는 미국과 중국이 같은 군집에 속했으나, 2019년부터 2026년 사이에 개통된 케이블에는 양국을 직접 연결하는 노선이 없다. 2030년까지의 계획 케이블을 더한 결과에서도 미국과 중국을 직접 연결하는 노선은 없으며, 한국과 호주는 미국 군집에, 말레이시아와 베트남, 태국은 중국 군집에 속하고 싱가포르와 인도네시아는 별도의 군집을 이룬다.',
 '1B 설명': '연결 강도를 케이블 수 기준으로 측정하더라도 2019년 이후 미국과 중국 간 직접 연결이 사라지면서 양국은 기존과 달리 서로 다른 군집으로 분리된다. 2000년부터 2018년까지는 미국과 중국을 직접 잇는 케이블이 4건이었고 양국은 같은 군집에 속했다. 그러나 2019년 이후에는 두 나라를 직접 잇는 케이블이 없으며, 2030년까지의 계획 케이블을 포함하면 미국, 일본, 대만, 한국, 호주가 하나의 군집을 이루고 중국은 필리핀, 싱가포르, 인도네시아, 말레이시아, 베트남, 태국과 함께 별도의 군집에 속한다.',
 '2 제목': '사라진 연결',
 '2-1 제목': '해저케이블 망에 나타난 사라진 연결',
 '2-1 설명': '2019년 이후 개통 예정이던 계획 중 무산된 연결은 미국과 중국 구간에 집중되어 있으며, 양국을 연결하려던 계획 3건은 모두 안보 사유로 무산되었다.',
 '2-4 제목': '사라진 경로와 대체 경로',
 '2-4 설명': '무산된 경로가 홍콩에 집중된 반면, 미국이 새로 구축한 대체 경로는 남중국해 외곽을 우회하는 구조로 재편되었다. 사라진 경로 5개 중 4개는 홍콩을 목적지로 삼았으며, 대체 경로는 대만, 필리핀, 괌을 경유하여 남중국해 바깥으로 우회한다.',
 '2-5 제목': '남중국해 우회에 따른 거리 변화',
 '2-5 설명': '남중국해 우회에 따른 거리 증가 비용은 일본과 싱가포르 구간에서 크게 나타나지만, 미국과 싱가포르 구간에서는 우회 경로가 오히려 더 짧다. 실제로 Apricot은 남중국해를 통과하는 케이블보다 1,600~1,900 km 길다.',
 '3 제목': '1850년 이후 해저케이블망의 중심 이동',
 '3 설명': '해저케이블망의 중심은 영국에서 미국으로 한 번에 넘어가지 않고 운영, 중개, 제조 순으로 세 차례에 걸쳐 이동했다. 1900~1920년대에는 미국이 하와이, 괌, 필리핀을 확보한 뒤 주권국 간 중개 1위에 올랐으나 1930년대 이후 영국이 1위를 되찾았다. 1950~1960년대에는 미국 운영사의 비중이 영국을 넘어섰고, 1990~2000년대에는 제조와 중개, 착지 비중에서도 미국이 앞서며 이동이 굳어졌다.',
 '3-1 제목': '신규 케이블의 영국 대 미국 비중',
 '3-1 설명': '운영사 비중은 1950년대에, 제조사 비중은 1990년대에 미국이 영국을 넘어섰다. 1870년대 영국은 신규 케이블 운영의 81%, 제조의 100%를 차지했으며, 미국 운영사 비중은 1950년대 29%로 영국과 같아진 뒤 1960년대 31%로 영국(21%)을 앞섰다.',
 '3-2 제목': '주권국 간 중개 중심성',
 '3-2 설명': '미국은 1910~1930년 처음 중개 1위에 올랐다가 영국에 다시 내줬고, 1995년 이후에는 1위를 유지하고 있다. 영국의 중개 중심성은 1990년 0.48에서 2025년 0.09로 낮아졌으며, 같은 기간 미국은 0.29에서 0.49로 높아졌다.',
 '3-3 제목': '신규 국제 케이블의 해역 구성',
 '3-3 설명': '태평양의 신규 국제 케이블은 2000년대부터 대서양보다 계속 많았으며, 대양횡단 케이블에서 태평양이 앞선 것은 2020년대다. 신규 국제 케이블은 2000년대 태평양 36건, 대서양 21건이었고, 대양횡단 케이블은 2020년대 태평양 17건, 대서양 11건이다.',
 '3-4 제목': '최근 30년 부설 케이블망',
 '3-4 설명': '연결 국가와 지역 수 1위는 1966~1995년 부설분부터 영국에서 미국으로 바뀌었다. 1881~1910년 부설분에서는 영국이 13곳, 미국이 8곳과 연결되었으며, 1966~1995년 부설분에서는 미국 17곳, 영국 14곳, 1996~2025년 부설분에서는 미국 38곳, 영국 17곳이다.',
 '기준 1': '분석 대상은 모든 착지국이 아시아와 태평양에 위치하고, 미국, 중국, 일본, 한국, 대만, 필리핀, 싱가포르, 인도네시아, 말레이시아, 베트남, 태국, 호주 중 2개국 이상에 착지하는 국제 해저케이블이다. 분류 시 홍콩은 중국에, 괌은 미국에 포함했다.',
 '기준 2': 'TeleGeography 지도 저장소에 기록된 2011년 9월부터 2022년 6월까지의 361회 이력에서 각 케이블의 최초 계획 등재 시점, 당시 착지국, 개통 예정 연도를 추출했다. 2011년 9월 시점에 이미 계획으로 등재되어 있던 6건은 2016년까지 발표된 계획으로 분류했다.',
 '기준 3': '각 계획의 최종 결과는 2026년 12월 지도와 대조하여 판정했다. 지도에서 삭제되고 개통 기록이 없으면 취소, 최초 계획에 포함된 국가가 제외되면 경로 수정, 최초 예정보다 2년 이상 늦게 개통하면 지연으로 분류했다.',
 '기준 4': '취소 및 변경 사유는 공개 문서를 통해 확인했다. HK-G는 미국 심사가 완료되기 전에 철회되어 사유를 직접 명시한 문서가 없으며, MYTHIC은 지도에서 삭제되었으나 2018년 개통 기록이 확인되어 취소 건수에서 제외했다.',
 '기준 5': '우회 거리는 케이블 경로 좌표상 두 착지점 사이의 최단 경로를 두 지점 간의 직선 거리로 나눈 값으로 산출했다. 경로 좌표는 지도 표시용 개략도이므로 실제 길이와 차이가 있을 수 있으며, Echo의 아시아 구간은 아직 운용되지 않는다.',
 '기준 6': '네트워크 그림에서 원의 크기는 연결 강도를, 선의 굵기는 해당 시기 전체 용량 중 비중을 나타낸다. 선의 값은 케이블 설계 용량을 착지국 수에서 1을 뺀 값으로 나누어 합산한 수치이며, 원이 한가운데에 가까울수록 그 시기 연결 중심성이 높다(중심에서의 거리 = √(1 − 연결 중심성), 그 시기 최댓값 = 1). 원의 방향은 세 시기에 같게 두고 같은 군집끼리 모았으며, 방향 자체는 해석하지 않는다.',
 '기준 7': '지도에 최초 등재된 날짜는 실제 공식 발표일과 다를 수 있으며, 2022년 7월부터 2024년 3월까지는 지도 기록이 존재하지 않는다. 계획 용량이 확인되는 사례는 미국과 홍콩을 연결하는 4건뿐이므로 사라진 연결의 규모는 케이블 수로 집계했다.',
 '기준 8': '시기 2-2는 2019년부터 2026년까지 개통된 케이블에 TeleGeography 2026년 12월 지도에 계획으로 등재된 케이블 21건(개통 예정 2026~2030년)을 더해 구성한 연결망이다. 분석에서는 설계 용량이 공개되지 않은 5건을 제외했고, 운영사가 최소 설계 용량만 밝힌 경우에는 해당 값을 적용했다.',
 '기준 9': 'A 버전은 두 국가에 함께 착지한 케이블 수를 선의 값으로 설정해 용량 미공개 케이블까지 빠짐없이 포함하고 세 시기를 같은 척도로 비교하도록 구성했다. 설계 용량을 쓰지 않으므로 용량이 공개되지 않은 케이블 8건이 분석에 포함되며, 선의 굵기와 원의 크기가 케이블 수를 그대로 나타내므로 세 시기의 연결 구조를 같은 기준으로 비교할 수 있다. 군집은 가중 Louvain 방법을 난수 50개로 반복 실행해 모듈성이 가장 높은 분할을 선택했다.',
 '기준 10': '중심 이동 분석은 Bill Glover의 Cable Timeline(atlantic-cable.com, 2026년 12월 수집)에서 수리 기록을 뺀 2,095건 중 둘 이상의 국가와 지역에 착지하거나 대양을 횡단하는 구간 1,243건을 대상으로 했다. 실패하거나 국내 수역에 놓인 구간은 제외했고, 여러 구간으로 된 시스템은 연표에 적힌 구간별로 셌다.',
 '기준 11': '착지 지역, 부설 당시 주권국, 운영사 국적, 해역은 AI로 코딩한 뒤 주요 케이블을 표본 점검했고, 제조사 국적은 제조사명 규칙으로 분류했다. 식민지와 자치령은 독립 전까지 종주국에 포함했으며, 운영사와 제조사가 여러 나라면 케이블 1건을 국가 수로 나눠 배분했다.',
 '기준 12': '연표에 해체 연도가 없어 중개 중심성과 지도는 최근 30년 부설분으로 망을 구성했고, 20년과 40년 기준을 함께 계산했다. 중개 중심성은 주권국 단위 매개 중심성을 정규화한 값이다. Pike(2022)의 표 3.2와 3.3은 길이와 건수를 함께 쓴 비중이므로 수준은 다르고 방향만 비교했다. 1930~1950년대는 10년당 21~32건으로 표본이 적다.'}

SOURCES = [
    ("TeleGeography Submarine Cable Map 저장소 기록(2011.9~2022.6, 361회)", "https://github.com/cee-mnitin/www.submarinecablemap.com"),
    ("TeleGeography Submarine Cable Map(2026.12 수집, CC BY-NC-SA 3.0)", "https://www.submarinecablemap.com/"),
    ("Internet Archive, submarinecablemap.com 케이블 목록 사본(2021.8~2026.7)", "https://web.archive.org/web/2026*/www.submarinecablemap.com/api/v3/cable/all.json"),
    ("U.S. DOJ(2020), Team Telecom Recommends that the FCC Deny Pacific Light Cable Network System's Hong Kong Undersea Cable Connection", "https://www.justice.gov/opa/pr/team-telecom-recommends-fcc-deny-pacific-light-cable-network-system-s-hong-kong-undersea"),
    ("FCC(2024), FCC 24-119, 각주 60~61", "https://docs.fcc.gov/public/attachments/FCC-24-119A1.pdf"),
    ("FCC, SCL-00300NS(HKA) 공고", "https://docs.fcc.gov/public/attachments/DOC-369910A1.pdf"),
    ("岩田(2026), 米中直接接続海底ケーブルに対する米国の拒否判断, 海上自衛隊幹部学校 コラム 288", ""),
    ("Reuters(2023), Inside the subsea cable firm secretly tasked with helping Uncle Sam", "https://www.reuters.com/investigates/special-report/us-china-tech-cables"),
    ("Washington Post(2024.10.3), South China Sea underwater cables", "https://www.washingtonpost.com/world/2024/10/03/south-china-sea-underwater-cables"),
    ("Terabit Consulting(2013), Submarine Telecoms Industry Report, p.55(ASSC-1)", "https://mpaforum.org.za/wp-content/uploads/2016/08/2013-submarine-cable-market-industry-report.pdf"),
    ("interest.co.nz(2012), Pacific Fibre", "http://www.interest.co.nz/business/60485/kiwi-pacific-fibre-cable-project-sunk-us-fears-about-chinese-investment"),
    ("UNESCAP(2020), MYTHIC 개통 기록 p.31", "https://www.unescap.org/sites/default/files/AP-IS_NIA_CLMV_IXP_ids.pdf"),
    ("설계 용량: submarinenetworks.com 케이블별 페이지, FCC 허가 문서, 운영사 발표(케이블별 링크는 subsea_pacific.json)", ""),
    ("Glover, B., Cable Timeline 1845~present, atlantic-cable.com(2026.12 수집)", "https://atlantic-cable.com/Cables/CableTimeLine/index.htm"),
    ("Pike, R.(2022), Great Power Communications: Undersea Cables and the Politics of Global Networking, 박사학위논문, 표 3.2, 3.3", ""),
    ("Natural Earth 1:50m, 1:110m land(공공 저작물)", "https://www.naturalearthdata.com/"),
    ("Hafner-Burton, Kahler, Montgomery(2009), Network Analysis for International Relations, International Organization 63(3)", ""),
]

STYLE = """<style>
.sc-fig svg { display: block; width: 100%; height: auto; }
.sc-p { margin: 14px 0 0; line-height: 1.8; }
.sc-tags { display: flex; flex-wrap: wrap; gap: 6px 22px; }
.sc-sub { margin: 34px 0 8px; }
.sc-src p { margin: 0 0 8px; line-height: 1.7; }
#sc-tab td { white-space: nowrap; }
.sc-ab > input { position: absolute; opacity: 0; pointer-events: none; }
.sc-ab > label { display: inline-block; margin: 0 8px 16px 0; padding: 6px 18px; border: 1px solid var(--line-strong); border-radius: 999px; color: var(--ink-2); cursor: pointer; }
.sc-ab > input:checked + label { background: var(--title); border-color: var(--title); color: #05070a; }
.sc-ab > input:focus-visible + label { outline: 2px solid var(--ink-2); outline-offset: 2px; }
/* 망 그림(가로 세 시기) 패널만 본문 폭보다 넓게 화면 폭에 맞춘다 */
.sc-wide .wrap { max-width: min(2100px, calc(100vw - 32px)); }
.sc-ab .sc-va { display: none; }
#pac-a:checked ~ .sc-vb { display: none; }
#pac-a:checked ~ .sc-va { display: block; }
</style>"""


def _panel(title: str, inner: str, cls: str = "") -> str:
    return ('<section class="section' + (' ' + cls if cls else '') + '"><div class="wrap"><div class="panel"><div class="panel-head"><span class="panel-title">'
            + html.escape(title) + '</span></div><div class="panel-body">' + inner + "</div></div></div></section>")


def _p(s: str) -> str:
    return '<p class="sc-p">' + html.escape(s) + "</p>"


def build(out: Path) -> list[dict]:
    if not (pac.SEED.is_file() and gh.SEED.is_file()):
        return []
    pdata = pac.load()
    built = pac.build(pdata)
    d = gh.load()
    (out / "subsea_pacific.json").write_text(json.dumps(pdata, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (out / "subsea_ghost.json").write_text(json.dumps({k: v for k, v in d.items() if k != "map"}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    T = TEXT
    # 망 그림: 화면 이름 A = 케이블 수(기본, TeleGeography 단일 출처, 79건 전부), B = 설계 용량(보조). 2026-12-18 이름 교체.
    # 코드의 fig_a/pac-a 는 설계 용량, fig_b/pac-b 는 케이블 수 그대로다.
    pdata_b = pac.count_version(pdata)
    fig_a = '<div class="sc-fig">' + pac.svg(pdata, standalone=False, built=built) + "</div>" + _p(T["1 설명"])
    fig_b = '<div class="sc-fig">' + pac.svg(pdata_b, standalone=False, built=pac.build(pdata_b)) + "</div>" + _p(T["1B 설명"])
    sec1 = _panel(T["1 제목"], '<div class="sc-ab">'
                  '<input type="radio" name="pac" id="pac-b" checked><label for="pac-b">A 케이블 수</label>'
                  '<input type="radio" name="pac" id="pac-a"><label for="pac-a">B 설계 용량(보조)</label>'
                  f'<div class="sc-va">{fig_a}</div><div class="sc-vb">{fig_b}</div></div>', "sc-wide")
    figs = [("2-1", gh.fig_net(pac, pdata, built, d)), ("2-4", gh.fig_map(d)), ("2-5", gh.fig_detour(d))]
    inner = ""
    for k, svg in figs:
        inner += f'<h3 class="sc-sub">{html.escape(T[k + " 제목"])}</h3><div class="sc-fig">{svg}</div>' + _p(T[k + " 설명"])
    sec2 = _panel(T["2 제목"], inner)
    sec_h = ""
    if hi.SEED.is_file():
        hd = hi.load()
        (out / "subsea_history.json").write_text(json.dumps({k: hd[k] for k in ("as_of", "source", "n", "dec", "cables")}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        inner_h = _p(T["3 설명"])
        for k, f in (("3-1", hi.fig_shares), ("3-2", hi.fig_cent), ("3-3", hi.fig_basin), ("3-4", hi.fig_maps)):
            inner_h += f'<h3 class="sc-sub">{html.escape(T[k + " 제목"])}</h3><div class="sc-fig">{f(hd)}</div>' + _p(T[k + " 설명"])
        sec_h = _panel(T["3 제목"], inner_h)
    rows = ""
    for e in sorted(d["events"], key=lambda e: (e["cohort"], e["first"])):
        now = "" if e["rfs"] is None else str(e["rfs"]) + (" 예정" if e["status"] == "미완공" else "")
        src = f'<a href="{html.escape(e["reason_src"])}" target="_blank" rel="noopener">출처</a>' if e.get("reason_src", "").startswith("http") else ""
        rows += (f'<tr><td>{html.escape(e["short"])}</td><td>{html.escape(e["first"])}</td><td>{e["y0"]}</td><td>{now}</td>'
                 f'<td>{html.escape(e["fate"])}</td><td>{"중국 포함" if e["cn"] else ""}</td><td>{html.escape(e.get("reason", ""))} {src}</td></tr>')
    table = ('<div class="tablebox"><table id="sc-tab"><thead><tr><th>케이블</th><th>지도 첫 등재</th><th>처음 예정</th><th>실제 개통</th>'
             '<th>결과</th><th>계획</th><th>사유</th></tr></thead><tbody>' + rows + "</tbody></table></div>")
    crit = "".join("<p>" + html.escape(T[f"기준 {i}"]) + "</p>" for i in range(1, 13))
    srcs = "".join("<p>" + (f'<a href="{html.escape(u)}" target="_blank" rel="noopener">{html.escape(s)}</a>' if u else html.escape(s)) + "</p>" for s, u in SOURCES)
    sec3 = _panel("기준과 출처", f'<details><summary>기준</summary><div class="sc-src" style="margin-top:8px">{crit}</div></details>'
                  f'<details style="margin-top:10px"><summary>케이블 {len(d["events"])}건</summary>{table}</details>'
                  f'<details style="margin-top:10px"><summary>출처</summary><div class="sc-src" style="margin-top:8px">{srcs}</div></details>')
    hero = (f'<span class="eyebrow">Panel 3</span><h1>{html.escape(T["제목"])}</h1><p class="sc-tags">' + "".join(f'<span>#{html.escape(t)}</span>' for t in T["태그"]) + '</p>')
    print(f"[subsea_site] 계획 {len(d['events'])}건, 망 케이블 {len(pdata['cables'])}건")
    return [{"file": "subsea.html", "title": "해저케이블 · SKL", "hero": hero, "head": "\n" + STYLE,
             "body": sec1 + sec2 + sec_h + sec3, "current": "subsea.html", "asof": d["as_of"]}]
