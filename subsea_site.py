"""패널 3 해저케이블: 태평양 망 비교와 사라진 연결(subsea.html). 틀은 publish_site.page().

그림: subsea_pacific.py(망 비교), subsea_ghost.py(사라진 연결 다섯 가지 표현).
본문은 Gemini 글 작성 스킬로 다듬은 문장(2026-12-17)이다.
"""
from __future__ import annotations

import html
import json
from pathlib import Path

import subsea_ghost as gh
import subsea_pacific as pac

TEXT = {'제목': '해저케이블 안보화와 사라진 연결',
 '첫 문장': '2017년 이후 발표된 중국 포함 해저케이블 계획 7건 중 원안대로 개통된 사례는 없다. 이 가운데 4건이 취소되었으며, 그중 3건은 미국 심사 과정에서 철회되었다.',
 '1 제목': '2000년 이후 태평양 해저케이블 망',
 '1 설명': '2019년 이후 개통된 케이블에서는 미국과 중국의 직접 연결 노선이 사라지면서 양국의 군집 분리가 나타났으며, 2030년까지 개통 예정인 계획 케이블을 추가하더라도 이 분리 구조는 유지된다. 2000년부터 2018년 사이에 개통된 케이블에서는 미국과 중국이 같은 군집에 속했으나, 2019년부터 2026년 사이에 개통된 케이블에는 양국을 직접 연결하는 노선이 없다. 2030년까지의 계획 케이블을 더한 결과에서도 미국과 중국을 직접 연결하는 노선은 없으며, 한국과 호주는 미국 군집에, 말레이시아와 베트남, 태국은 중국 군집에 속하고 싱가포르와 인도네시아는 별도의 군집을 이룬다.',
 '1B 설명': '연결 강도를 케이블 수 기준으로 측정하더라도 2019년 이후 미국과 중국 간 직접 연결이 사라지면서 양국은 기존과 달리 서로 다른 군집으로 분리된다. 2000년부터 2018년까지는 미국과 중국을 직접 잇는 케이블이 4건이었고 양국은 같은 군집에 속했다. 그러나 2019년 이후에는 두 나라를 직접 잇는 케이블이 없으며, 2030년까지의 계획 케이블을 포함하면 미국, 일본, 대만, 한국, 호주가 하나의 군집을 이루고 중국은 필리핀, 싱가포르, 인도네시아, 말레이시아, 베트남, 태국과 함께 별도의 군집에 속한다.',
 '2 제목': '사라진 연결: 계획되었으나 개통되지 않은 케이블',
 '2 설명': '완공된 케이블만 분석하면 무산된 계획의 규모를 파악할 수 없으므로, TeleGeography 지도에 계획으로 등재되었던 케이블 40건을 2026년 지도와 대조하여 최종 결과를 분류했다.',
 '2-1 제목': '해저케이블 망에 나타난 사라진 연결',
 '2-1 설명': '2019년 이후 개통 예정이던 계획 중 무산된 연결은 미국과 중국 구간에 집중되어 있으며, 양국을 연결하려던 계획 3건은 모두 안보 사유로 무산되었다.',
 '2-2 제목': '계획의 추진 결과',
 '2-2 설명': '중국이 포함된 해저케이블 계획의 성사 여부는 2017년을 기점으로 뚜렷하게 달라진다. 2016년까지 발표된 7건 중 취소된 사례는 없었으나, 2017년부터 2022년 사이에 발표된 7건은 4건이 취소되고 원안대로 개통된 사례가 없다. 반면 중국이 포함되지 않은 계획의 취소 건수는 같은 기간 비교에서 3건에서 1건으로 감소했다.',
 '2-3 제목': '계획과 실제 개통의 시간표',
 '2-3 설명': '전체 취소 8건 중 5건이 2020년부터 2022년 사이에 집중되었으며, 개통에 이른 노선에서도 허가 문제로 인한 장기 지연이 나타났다. 대표적으로 SJC2는 중국의 허가 보류로 최초 계획보다 5년 늦게 개통되었다.',
 '2-4 제목': '사라진 경로와 대체 경로',
 '2-4 설명': '무산된 경로가 홍콩에 집중된 반면, 미국이 새로 구축한 대체 경로는 남중국해 외곽을 우회하는 구조로 재편되었다. 사라진 경로 5개 중 4개는 홍콩을 목적지로 삼았으며, 대체 경로는 대만, 필리핀, 괌을 경유하여 남중국해 바깥으로 우회한다.',
 '2-5 제목': '남중국해 우회에 따른 거리 변화',
 '2-5 설명': '남중국해 우회에 따른 거리 증가 비용은 일본과 싱가포르 구간에서 크게 나타나지만, 미국과 싱가포르 구간에서는 우회 경로가 오히려 더 짧다. 실제로 Apricot은 남중국해를 통과하는 케이블보다 1,600~1,900 km 길다.',
 '기준 1': '분석 대상은 모든 착지국이 아시아와 태평양에 위치하고, 미국, 중국, 일본, 한국, 대만, 필리핀, 싱가포르, 인도네시아, 말레이시아, 베트남, 태국, 호주 중 2개국 이상에 착지하는 국제 해저케이블이다. 분류 시 홍콩은 중국에, 괌은 미국에 포함했다.',
 '기준 2': 'TeleGeography 지도 저장소에 기록된 2011년 9월부터 2022년 6월까지의 361회 이력에서 각 케이블의 최초 계획 등재 시점, 당시 착지국, 개통 예정 연도를 추출했다. 2011년 9월 시점에 이미 계획으로 등재되어 있던 6건은 2016년까지 발표된 계획으로 분류했다.',
 '기준 3': '각 계획의 최종 결과는 2026년 12월 지도와 대조하여 판정했다. 지도에서 삭제되고 개통 기록이 없으면 취소, 최초 계획에 포함된 국가가 제외되면 경로 수정, 최초 예정보다 2년 이상 늦게 개통하면 지연으로 분류했다.',
 '기준 4': '취소 및 변경 사유는 공개 문서를 통해 확인했다. HK-G는 미국 심사가 완료되기 전에 철회되어 사유를 직접 명시한 문서가 없으며, MYTHIC은 지도에서 삭제되었으나 2018년 개통 기록이 확인되어 취소 건수에서 제외했다.',
 '기준 5': '우회 거리는 케이블 경로 좌표상 두 착지점 사이의 최단 경로를 두 지점 간의 직선 거리로 나눈 값으로 산출했다. 경로 좌표는 지도 표시용 개략도이므로 실제 길이와 차이가 있을 수 있으며, Echo의 아시아 구간은 아직 운용되지 않는다.',
 '기준 6': '네트워크 그림에서 원의 크기는 연결 강도를, 선의 굵기는 해당 시기 전체 용량 중 비중을 나타낸다. 선의 값은 케이블 설계 용량을 착지국 수에서 1을 뺀 값으로 나누어 합산한 수치이며, 원이 한가운데에 가까울수록 그 시기 연결 중심성이 높다(중심에서의 거리 = √(1 − 연결 중심성), 그 시기 최댓값 = 1). 원의 방향은 세 시기에 같게 두고 같은 군집끼리 모았으며, 방향 자체는 해석하지 않는다.',
 '기준 7': '지도에 최초 등재된 날짜는 실제 공식 발표일과 다를 수 있으며, 2022년 7월부터 2024년 3월까지는 지도 기록이 존재하지 않는다. 계획 용량이 확인되는 사례는 미국과 홍콩을 연결하는 4건뿐이므로 사라진 연결의 규모는 케이블 수로 집계했다.',
 '기준 8': '시기 2-2는 2019년부터 2026년까지 개통된 케이블에 TeleGeography 2026년 12월 지도에 계획으로 등재된 케이블 21건(개통 예정 2026~2030년)을 더해 구성한 연결망이다. 분석에서는 설계 용량이 공개되지 않은 5건을 제외했고, 운영사가 최소 설계 용량만 밝힌 경우에는 해당 값을 적용했다.',
 '기준 9': 'B 버전은 두 국가에 함께 착지한 케이블 수를 선의 값으로 설정해 용량 미공개 케이블까지 빠짐없이 포함하고 세 시기를 같은 척도로 비교하도록 구성했다. 설계 용량을 쓰지 않으므로 용량이 공개되지 않은 케이블 8건이 분석에 포함되며, 선의 굵기와 원의 크기가 케이블 수를 그대로 나타내므로 세 시기의 연결 구조를 같은 기준으로 비교할 수 있다. 군집은 가중 Louvain 방법을 난수 50개로 반복 실행해 모듈성이 가장 높은 분할을 선택했다.'}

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
    ("Natural Earth 1:50m land(공공 저작물)", "https://www.naturalearthdata.com/"),
    ("Hafner-Burton, Kahler, Montgomery(2009), Network Analysis for International Relations, International Organization 63(3)", ""),
]

STYLE = """<style>
.sc-fig svg { display: block; width: 100%; height: auto; }
.sc-p { margin: 14px 0 0; line-height: 1.8; }
.sc-sub { margin: 34px 0 8px; }
.sc-src p { margin: 0 0 8px; line-height: 1.7; }
#sc-tab td { white-space: nowrap; }
.sc-ab > input { position: absolute; opacity: 0; pointer-events: none; }
.sc-ab > label { display: inline-block; margin: 0 8px 16px 0; padding: 6px 18px; border: 1px solid var(--line-strong); border-radius: 999px; color: var(--ink-2); cursor: pointer; }
.sc-ab > input:checked + label { background: var(--title); border-color: var(--title); color: #05070a; }
.sc-ab > input:focus-visible + label { outline: 2px solid var(--ink-2); outline-offset: 2px; }
.sc-ab .sc-va { display: none; }
#pac-a:checked ~ .sc-vb { display: none; }
#pac-a:checked ~ .sc-va { display: block; }
</style>"""


def _panel(title: str, inner: str) -> str:
    return ('<section class="section"><div class="wrap"><div class="panel"><div class="panel-head"><span class="panel-title">'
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
    # 망 그림 A(선 = 설계 용량)와 B(선 = 케이블 수, TeleGeography 단일 출처, 79건 전부)를 같은 자리에서 바꿔 본다(2026-12-17).
    pdata_b = pac.count_version(pdata)
    fig_a = '<div class="sc-fig">' + pac.svg(pdata, standalone=False, built=built) + "</div>" + _p(T["1 설명"])
    fig_b = '<div class="sc-fig">' + pac.svg(pdata_b, standalone=False, built=pac.build(pdata_b)) + "</div>" + _p(T["1B 설명"])
    sec1 = _panel(T["1 제목"], '<div class="sc-ab">'
                  '<input type="radio" name="pac" id="pac-b" checked><label for="pac-b">B 케이블 수</label>'
                  '<input type="radio" name="pac" id="pac-a"><label for="pac-a">A 설계 용량(보조)</label>'
                  f'<div class="sc-va">{fig_a}</div><div class="sc-vb">{fig_b}</div></div>')
    figs = [("2-1", gh.fig_net(pac, pdata, built, d)), ("2-2", gh.fig_fate(d)), ("2-3", gh.fig_timeline(d)), ("2-4", gh.fig_map(d)), ("2-5", gh.fig_detour(d))]
    inner = _p(T["2 설명"])
    for k, svg in figs:
        inner += f'<h3 class="sc-sub">{html.escape(T[k + " 제목"])}</h3><div class="sc-fig">{svg}</div>' + _p(T[k + " 설명"])
    sec2 = _panel(T["2 제목"], inner)
    rows = ""
    for e in sorted(d["events"], key=lambda e: (e["cohort"], e["first"])):
        now = "" if e["rfs"] is None else str(e["rfs"]) + (" 예정" if e["status"] == "미완공" else "")
        src = f'<a href="{html.escape(e["reason_src"])}" target="_blank" rel="noopener">출처</a>' if e.get("reason_src", "").startswith("http") else ""
        rows += (f'<tr><td>{html.escape(e["short"])}</td><td>{html.escape(e["first"])}</td><td>{e["y0"]}</td><td>{now}</td>'
                 f'<td>{html.escape(e["fate"])}</td><td>{"중국 포함" if e["cn"] else ""}</td><td>{html.escape(e.get("reason", ""))} {src}</td></tr>')
    table = ('<div class="tablebox"><table id="sc-tab"><thead><tr><th>케이블</th><th>지도 첫 등재</th><th>처음 예정</th><th>실제 개통</th>'
             '<th>결과</th><th>계획</th><th>사유</th></tr></thead><tbody>' + rows + "</tbody></table></div>")
    crit = "".join("<p>" + html.escape(T[f"기준 {i}"]) + "</p>" for i in range(1, 10))
    srcs = "".join("<p>" + (f'<a href="{html.escape(u)}" target="_blank" rel="noopener">{html.escape(s)}</a>' if u else html.escape(s)) + "</p>" for s, u in SOURCES)
    sec3 = _panel("기준과 출처", f'<details><summary>기준</summary><div class="sc-src" style="margin-top:8px">{crit}</div></details>'
                  f'<details style="margin-top:10px"><summary>케이블 {len(d["events"])}건</summary>{table}</details>'
                  f'<details style="margin-top:10px"><summary>출처</summary><div class="sc-src" style="margin-top:8px">{srcs}</div></details>')
    hero = (f'<span class="eyebrow">Panel 3</span><h1>{html.escape(T["제목"])}</h1><p>{html.escape(T["첫 문장"])}</p>')
    print(f"[subsea_site] 계획 {len(d['events'])}건, 망 케이블 {len(pdata['cables'])}건")
    return [{"file": "subsea.html", "title": "해저케이블 · SKL", "hero": hero, "head": "\n" + STYLE,
             "body": sec1 + sec2 + sec3, "current": "subsea.html", "asof": d["as_of"]}]
