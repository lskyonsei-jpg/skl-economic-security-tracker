"""패널 3 해저케이블 안보화: 밸류체인 전 주기 디커플링 페이지(subsea.html)를 만든다.

계산·그림: subsea_chain.py(전 주기 지표), subsea_pacific.py(태평양 12개국 망). 틀은 publish_site.page().
"""
from __future__ import annotations

import html
import json
from pathlib import Path

import subsea_chain as ch
import subsea_pacific as pac

TITLE = "해저케이블 안보화: 밸류체인 전 주기 디커플링"

STYLE = """<style>
.sc-fig svg { display: block; width: 100%; height: auto; }
.sc-list { margin: 14px 0 0 18px; padding: 0; line-height: 1.75; }
.sc-list li { margin-bottom: 4px; }
.sc-note { color: var(--muted); }
.sc-tbl td, .sc-tbl th { white-space: normal; vertical-align: top; }
.sc-tbl td.n { white-space: nowrap; }
.sc-src { line-height: 1.7; }
.sc-src p { margin: 0 0 8px; }
</style>"""


def _li(items: list[str]) -> str:
    return '<ul class="sc-list">' + "".join("<li>" + s + "</li>" for s in items) + "</ul>"


def _section(title: str, fig: str, items: list[str], extra: str = "") -> str:
    return ('<section class="section"><div class="wrap"><div class="panel"><div class="panel-head"><span class="panel-title">'
            + html.escape(title) + '</span></div><div class="panel-body">'
            + (('<div class="sc-fig">' + fig + "</div>") if fig else "") + _li(items) + extra + "</div></div></div></section>")


def _pct(x: float) -> str:
    return f"{x:.0%}"


def build(out: Path) -> list[dict]:
    if not (ch.SEED.is_file() and pac.SEED.is_file()):
        return []
    m = ch.metrics()
    pdata = pac.load()
    built = pac.build(pdata)
    (out / "subsea_chain.json").write_text(json.dumps({k: v for k, v in m.items() if k != "rows"} | {"cables": m["rows"]},
                                                      ensure_ascii=False, separators=(",", ":"), default=str), encoding="utf-8")
    (out / "subsea_pacific.json").write_text(json.dumps(pdata, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    o1, o2 = m["own"]["1"], m["own"]["2"]
    t1, t2 = m["typ"]["1"], m["typ"]["2"]
    u1, u2 = m["typ_us"]["1"], m["typ_us"]["2"]
    s1, s2 = m["sup"]["1"], m["sup"]["2"]
    st = m["stock_us"]
    E = m["expo"]
    kr = E["한국"]
    n2 = built["nets"]["2"]["w"]
    sg_us, sg_cn = n2.get(("미국", "싱가포르"), 0.0), n2.get(("싱가포르", "중국"), 0.0)
    plan = ", ".join(f'{c["name"].split(" (")[0]} {c["rfs"]}' for c in m["korea_plan"])

    frame = ('<section class="section"><div class="wrap"><div class="panel"><div class="panel-head"><span class="panel-title">'
             '전 주기 4단계와 미국의 디커플링 방식</span></div><div class="panel-body"><div class="sc-fig">' + ch.fig_frame(m) + "</div>"
             + _li(["새로 까는 케이블(1·2단계)은 심사에서 막고 경로를 돌린다. 이미 깔린 케이블(3단계)은 끊지 않고 장비 추가와 적대국 대상 신규·연장 용량 계약만 막는다. "
                    "수리(4단계)는 수리선이 모자라 해저 구간 수리를 금지 대상에서 빼고 30일 안 신고만 요구한다.",
                    '<span class="sc-note">수치의 근거는 아래 단계별 절에 있다.</span>']) + "</div></div></div></section>")

    sec1 = _section(
        "1단계 기획·투자·심사: 신규 미중 직결은 심사에서 막혔다", ch.fig_owner(m),
        ["2017년 4월~2019년 11월 미국–홍콩 직결 신청 4건(PLCN 홍콩 구간, HKA, BtoBE, HK-G, 계획 용량 합 376.8 Tbps)은 허가 없이 철회됐다. PLCN은 홍콩 구간을 뺀 미국–대만·필리핀 구간으로 2022년 개통했다. "
         "운용 중인 미중 직결 3건(TPE, AAG, NCP)은 모두 2017년 1월 이전에 허가받았다(岩田 2026, pp. 2, 7, 16).",
         "FCC는 2025년 8월 규칙에서 외국 적대국에 새로 육양하는 신청을 추정 거부하기로 했다(FCC 25-49, ¶40~42). 기존 중국·홍콩 착지의 갱신은 추정 거부 대상이 아니다(¶41).",
         f'미국 착지 케이블의 중국계 소유 참여는 설계 용량 기준 {_pct(o1["cn_us"]["pw"])}({o1["cn_us"]["n"]}/{o1["cn_us"]["N"]}건)에서 '
         f'{_pct(o2["cn_us"]["pw"])}({o2["cn_us"]["n"]}/{o2["cn_us"]["N"]}건, JUPITER의 홍콩 PCCW)로 줄었다.',
         f'소유 구조도 바뀌었다. 단독 소유 용량 비중은 {_pct(o1["solo"]["pw"])}에서 {_pct(o2["solo"]["pw"])}로 늘고, 5곳 이상 컨소시엄은 '
         f'{_pct(o1["cons5"]["pw"])}에서 {_pct(o2["cons5"]["pw"])}로 줄었다. 빅테크 참여는 건수로 {_pct(o1["big"]["pn"])}에서 '
         f'{_pct(o2["big"]["pn"])}로 늘었지만 용량 비중은 {_pct(o2["big"]["pw"])}로 같다.'])

    sec2 = _section(
        "2단계 제조·포설·경로: 미국 쪽 신규 케이블은 중국 관할 해역을 피한다",
        pac.svg(pdata, standalone=False, built=built) + '<div style="height:18px"></div>' + ch.fig_typ(m),
        [f'2019~2026년 개통 케이블에는 미중 직결이 없다. 미국은 일본, 대만, 필리핀과(파랑), 중국은 베트남, 태국, 한국과(빨강) 따로 묶인다. '
         f'싱가포르는 국가쌍 배분 용량 기준 미국({sg_us:.0f} Tbps)과 중국({sg_cn:.0f} Tbps)에 비슷하게 이어진다.',
         f'미국 착지 신규 케이블 중 중국 관련 병목(중국·홍콩 착지 또는 남중국해 9단선 근사 범위 통과)을 지나는 것은 설계 용량 기준 {_pct(u1["병목"]["pw"])}'
         f'({u1["병목"]["n"]}/{u1["병목"]["N"]}건)에서 {_pct(u2["병목"]["pw"])}({u2["병목"]["n"]}/{u2["병목"]["N"]}건)가 됐다.',
         f'리던던시와 인디펜던스로 나누면(설계 용량 기준), 병목 없는 직결이 없던 국가쌍을 새로 연 인디펜던스는 {_pct(t1["인디펜던스"]["pw"])}'
         f'({t1["인디펜던스"]["n"]}건)에서 {_pct(t2["인디펜던스"]["pw"])}({t2["인디펜던스"]["n"]}건)로, 이미 병목 없이 이어진 쌍을 보강한 리던던시는 '
         f'{_pct(t1["리던던시"]["pw"])}({t1["리던던시"]["n"]}건)에서 {_pct(t2["리던던시"]["pw"])}({t2["리던던시"]["n"]}건)로 늘었다. 미국 착지 신규 케이블만 보면 시기 2에 인디펜던스 {_pct(u2["인디펜던스"]["pw"])}, 리던던시 {_pct(u2["리던던시"]["pw"])}다.',
         f'제조: 미국 착지 케이블은 두 시기 모두 중국 HMN Tech 시공이 0건이다({s1["hmn_us"]["N"]}건, {s2["hmn_us"]["N"]}건). '
         f'병목 신규 케이블은 {s2["cn_built_west"]["N"]}건 중 {s2["cn_built_west"]["n"]}건(ADC, SJC2)을 일본 NEC가 시공했다. '
         "제조 단계의 분리는 시기 1부터 이미 있었고, 중국 쪽 신규 케이블은 아직 일본·서방 공급에 기댄다.",
         "포설: 한국·중국·일본을 잇는 SJC2는 남중국해·홍콩 수역 중국 허가 보류로 수년 늦어졌다(Murphy 2025, p. 41; Porcellacchia 2026, p. 57)."])

    measures = [
        ("기존 장비 교체 요구 안 함(rip and replace 거부)", "FCC 25-49, ¶131"),
        ("대상 장비(Covered List) 추가 금지 인증, 신규 신청은 사용 금지", "FCC 25-49, ¶123, ¶132"),
        ("적대국 관련 주체에 SLTE 통제권을 주는 IRU·용량 임대: 신규·연장 계약만 금지", "FCC 25-49, ¶44"),
        ("적대국 관련 주체의 신규 SLTE 배제, 기존 SLTE는 유지", "FCC 26-42, ¶40, ¶60"),
        ("적대국 육양 케이블 연례 보고(첫 기한 2027.1.8, 컨소시엄 구성원 각자)", "FCC DA 26-1229, pp. 1, 3"),
    ]
    mt = ('<div class="tablebox" style="margin-top:14px"><table class="sc-tbl"><thead><tr><th>기존망에 걸리는 미국 조치</th><th>근거</th></tr></thead><tbody>'
          + "".join(f'<tr><td>{html.escape(a)}</td><td class="n">{html.escape(b)}</td></tr>' for a, b in measures) + "</tbody></table></div>")
    sec3 = _section(
        "3단계 운영·장비·용량: 기존 직결망은 끊지 않고 묶어 둔다", ch.fig_stock(m),
        [f'2008년 이후 개통해 운용 중인 미국 착지 태평양 케이블 {st["N"]}건 중 중국·홍콩에도 닿는 것은 {st["n"]}건이다. '
         f'건수로 {_pct(st["pn"])}, 설계 용량으로 {_pct(st["pw"])}다. 기존 직결망은 남았지만 신규 용량에 밀려 비중이 작다.',
         "FCC는 기존망을 걷어내지 않고 지금 상태로 묶는다. 장비 교체를 요구하지 않는 대신 장비 추가와 적대국 대상 신규·연장 용량 계약을 막고 매년 보고하게 한다(아래 표). FCC 예비 분류로는 면허 84개 중 8개(AAG, NCP, TPE 포함)가 대상으로 추정된다(FCC NPRM 2025, ¶35).",
         "하드웨어는 깔려 있으나 실질 트래픽이 없는 구간은 케이블별 트래픽 공개 자료가 없어 측정하지 못했다. 그림의 용량은 설계 상한이다."], mt)

    sec4 = _section(
        "4단계 유지보수·수리: 수리는 미국도 끊지 못했다", ch.fig_expo(m),
        ["수리 전담 선박은 전 세계 20~25척(수리 가능 선박 약 70척)이고, 아시아·태평양에 약 40%가 있다(ITU 2026, pp. 32~33).",
         "수리 착수까지 평균 시간은 2012년 20일 미만에서 2024년 50일 초과로 늘었다. 같은 기간 수리 건수와 선박 수는 그대로여서 ITU는 주된 원인을 인허가로 본다(ITU 2026, pp. 12, 20).",
         "중국 1989년 규정은 내해·영해 수리에 승인을 요구하고, 대륙붕 긴급 수리는 보고와 동시에 들어갈 수 있게 한다(제10조). 실제로는 9단선 안 수리에도 베이징 승인을 요구하며, "
         "10일 이내이던 작업 허가가 최대 4개월로 늘었다(The Economist 2026; Lee 2024, 사업자 7곳 진술).",
         "미국은 2025년 적대국 수리선 배제를 제안했다가, 2026년 최종 규칙에서 수리선 부족을 이유로 해저 구간 수리를 금지 예외로 두고 30일 안 신고만 요구했다(FCC 26-42, 91 FR 46849, 46860). "
         "미국 국적 수리선은 Cable Security Fleet 2척(척당 연 500만 달러)이다(MARAD 2021).",
         '<span class="sc-note">그림은 케이블 단위다. 케이블이 중국 관할 해역을 지나도 고장 위치가 그 밖이면 중국 허가가 필요 없으므로 노출의 상한이다.</span>'])

    sec5 = _section(
        "한국: 신규망 전환은 늦고, 기존망 수리는 중국과 묶여 있다", "",
        [f'TeleGeography 현행 운용 기준 한국 국제 케이블 {kr["n"]}건 중 {kr["e"]}건이 중국 관련 병목에 걸린다(4단계 그림).',
         "2019~2026년에 개통한 한국 국제 케이블은 SJC2 1건이고, 이 케이블도 중국·홍콩에 닿는다. 시기 2 망에서 한국이 중국 군집에 들어간 것은 이 1건 때문이다.",
         f"계획 4건({plan})은 모두 중국·홍콩에 닿지 않는다. 한국은 중국 쪽에 편입된 것이 아니라 전환이 몇 년 늦은 상태다.",
         "수리: 한국이 속한 요코하마존은 한·중·일이 공동 운영하고, 운영사 3곳(KCS, LS마린솔루션, SBSS) 중 SBSS는 중국전신이 과반을 소유한다(ITU 2026, p. 58; NTIA 2025, p. 11). "
         "한국 수리선 세계로호는 이 존에 연 약 6개월 투입된다(김영호 2026).",
         '<span class="sc-note">확인하지 못한 것: 한국 관련 케이블의 수리가 중국 허가 때문에 늦어진 구체 사례는 찾지 못했다. 확인된 것은 SJC2 부설 지연이다.</span>'])

    trs = "".join(
        "<tr><td>시기 %s</td><td>%s</td><td>%s</td><td>%s</td><td style='text-align:right'>%s</td><td>%s</td><td>%s</td></tr>"
        % (r["period"], html.escape(r["name"]), r["rfs"], html.escape(", ".join(r["major"])), "" if r["tbps"] is None else r["tbps"],
           html.escape(r["typ"]), html.escape(", ".join(r["suppliers"]))) for r in sorted(m["rows"], key=lambda r: (r["rfs"], r["name"])))
    srcs = [
        "岩田(2026), 「米中直接接続海底ケーブルに対する米国の拒否判断」, 海上自衛隊幹部学校 コラム 288.",
        "U.S. Department of Justice(2020), Team Telecom Recommends that the FCC Deny Pacific Light Cable Network System's Hong Kong Undersea Cable Connection to the United States.",
        "FCC(2025), Report and Order, Review of Submarine Cable Landing License Rules (FCC 25-49), 90 FR 48648. FCC(2025), NPRM, 90 FR 12036.",
        "FCC(2026), Second Report and Order (FCC 26-42), 91 FR 46845. FCC Office of International Affairs(2026), DA 26-1229.",
        "ITU(2026), International Advisory Body on Submarine Cable Resilience, Report of the Working Groups 2026.",
        "国务院(1989), 铺设海底电缆管道管理规定(国务院令 第27号).",
        "Lee(2024), Undersea cables emerge as source of friction in South China Sea, VOA. The Economist(2026), The AI boom and geopolitics are rewiring Asia's oceans.",
        "Murphy(2025), Redundancy, Resiliency, and Repair, CSIS. Porcellacchia(2026), Digital Chokepoints.",
        "U.S. Maritime Administration(2021), Cable Security Fleet, 86 FR 355. NTIA(2025), Comments on Submarine Cable Security, p. 11.",
        "김영호(2026), 「LS마린솔루션, SK브로드밴드와 해저통신망 유지보수 협력 확대」, 전자신문.",
        "Hafner-Burton, Kahler, Montgomery(2009), Network Analysis for International Relations, International Organization 63(3).",
        "자료: TeleGeography Submarine Cable Map(2026.12, CC BY-NC-SA 3.0). 설계 용량: FCC 육양 허가 문서와 운영사·공급사 발표(케이블별 출처는 subsea_pacific.json).",
    ]
    method = (
        '<section class="section"><div class="wrap"><div class="panel"><div class="panel-head"><span class="panel-title">기준, 한계, 출처</span></div><div class="panel-body">'
        '<details><summary>기준</summary><div class="sc-src sc-note" style="margin-top:8px">'
        "<p><b>범위.</b> 착지국이 모두 아시아·태평양이고 미국, 중국, 일본, 한국, 대만, 필리핀, 싱가포르, 인도네시아, 말레이시아, 베트남, 태국, 호주 중 2개국 이상에 착지하는 국제 케이블 45건(용량 미상 3건). "
        "홍콩은 중국, 괌·북마리아나·미국령 사모아는 미국에 넣었다. 4단계와 한국 절은 TeleGeography 현행 운용 국제 케이블 전체를 쓴다.</p>"
        "<p><b>시기.</b> 시기 1 = 2008~2018 개통, 시기 2 = 2019~2026 개통. 2018은 마지막 미중 직결 케이블 NCP(2017년 1월 허가)의 개통 해다(岩田 2026).</p>"
        "<p><b>병목.</b> 중국·홍콩 착지 또는 남중국해 9단선 근사 범위 통과(TeleGeography 경로 좌표 기준, 다각형은 근사). 루손해협 같은 자연 병목은 병목에 넣지 않았다(시기 2의 TPU가 루손해협을 지난다).</p>"
        "<p><b>리던던시와 인디펜던스.</b> 병목을 지나지 않는 신규 케이블 중, 그 시기 시작 전에 병목 없는 케이블로 이미 이어져 있던 국가쌍만 잇는 것은 리던던시, 그런 직결이 없던 국가쌍을 하나라도 새로 여는 것은 인디펜던스. "
        "기존 연결 보강(리던던시)과 공통 병목으로부터의 독립(인디펜던스)을 국가쌍 단위로 옮긴 대리지표다.</p>"
        "<p><b>용량.</b> 설계 용량은 상한이며 실제 트래픽이 아니다. 소유·공급 비중은 설계 용량 기준, 괄호는 건수다. 중국계 소유는 중국 3대 통신사와 홍콩 사업자(PCCW 등) 참여 여부다.</p>"
        "<p><b>망 그림.</b> 국가 × 케이블 관계를 국가 × 국가로 투영했다(Hafner-Burton, Kahler, Montgomery 2009). 선 값 = 케이블 설계 용량 ÷ (착지국 수 − 1)을 국가쌍마다 더한 값(Newman 2001). 원 크기 = 연결강도(원 넓이가 값에 비례하도록 반지름에 제곱근), 선 굵기 = 그 시기 전체 용량 중 그 쌍의 비중(선형), 색 = 가중 Louvain 군집(미국 군집 파랑, 중국 군집 빨강, 같으면 보라, 나머지 초록). "
        "선 굵기는 시기 안의 상대 비중이라 두 그림 사이에서 Tbps를 비교하지 않는다. 군집은 가중 Louvain(해상도 1, 난수 7). 위치와 거리는 힘-기반 배치(Fruchterman-Reingold)의 결과라 강하게 이어진 나라끼리 가깝다는 것 외에는 해석하지 않는다.</p></div></details>"
        '<details style="margin-top:10px"><summary>측정하지 못한 것</summary><div class="sc-src sc-note" style="margin-top:8px">'
        "<p>케이블별 실제 트래픽, 중국의 육로 광케이블과 일대일로 경로, 한국 관련 케이블의 중국 수리 허가 지연 사례, 중국 측 대응 조치의 전체 목록.</p></div></details>"
        '<details style="margin-top:10px"><summary>케이블별 시기, 착지, 용량, 유형, 공급사</summary><div class="tablebox"><table>'
        "<thead><tr><th>시기</th><th>케이블</th><th>개통</th><th>주요국 착지</th><th>Tbps</th><th>유형</th><th>공급사</th></tr></thead>"
        f"<tbody>{trs}</tbody></table></div></details>"
        '<details style="margin-top:10px"><summary>출처</summary><div class="sc-src sc-note" style="margin-top:8px">'
        + "".join("<p>" + html.escape(s) + "</p>" for s in srcs) + "</div></details></div></div></div></section>")

    hero = (f'<span class="eyebrow">Panel 3 · Subsea cables</span><h1>{html.escape(TITLE)}</h1>'
            "<p>미국은 새로 까는 케이블에서는 중국을 막고 돌아가지만, 이미 깔린 케이블은 묶어 두고 해저 수리는 금지 예외로 두었다.</p>"
            '<div class="meta"><div>미국–홍콩 직결 신청(2017~2019)<b>4건 중 허가 0</b></div>'
            f'<div>미국 착지 신규 케이블의 병목 경유 용량<b>{_pct(u1["병목"]["pw"])} → {_pct(u2["병목"]["pw"])}</b></div>'
            f'<div>한국 운용 국제 케이블 중 중국 관할 노출<b>{kr["e"]}/{kr["n"]}건</b></div></div>')
    print(f"[subsea_site] 태평양 {len(m['rows'])}건, 한국 노출 {kr['e']}/{kr['n']}")
    return [{"file": "subsea.html", "title": f"해저케이블 안보화 · SKL", "hero": hero, "head": "\n" + STYLE,
             "body": frame + sec1 + sec2 + sec3 + sec4 + sec5 + method, "current": "subsea.html", "asof": "2026-12-17"}]


if __name__ == "__main__":
    print(__doc__)


