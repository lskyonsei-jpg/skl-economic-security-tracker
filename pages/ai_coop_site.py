"""패널 2 — 한미 AI 협력 트래커 화면. data/ai_coop_events.json 을 읽어 site/aicooperation.html(Dashboard), site/records.html(사건 목록),
site/review.html(판단 대기), site/aicooperation.json, site/aicooperation_events.xlsx 를 만든다.

사건 파일은 collect_ai_coop.py 가 만든다(seed: 연구자 확정 코딩 CSV, 이후 Task A/B 자동 수집). 파일이 없으면
시드에서 즉석 생성한다. 2026-10-22 Notion 연동은 폐기했다(연구자 결정).

원칙
- 분석 단위는 거래(deal) 하나(스키마 v2, 2026-10-26). count 와 share 를 같이 쓰고 분모는 전체 거래 수다.
- lifecycle(Rumour < Signed < Contracted < Operating < Completed)은 거래가 도달한 단계, canceled 는 0/1. 단계별 날짜 열로 이력을 그린다.
- status(confirmed/auto/rejected) 를 화면에 그대로 보인다. 모델 코딩을 확정 라벨처럼 보이지 않게 한다.
- 금액은 명시된 억 달러만 쓰고 추정치는 합산하지 않는다.
"""
from __future__ import annotations

import html
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "collect"))
import collect_ai_coop as cc   # noqa: E402  기관 표기와 사건 스키마를 수집 코드와 같이 쓴다
import figure
from ai_coop_en import en, usd

HERE = Path(__file__).resolve().parents[1]   # 저장소 루트
EVENTS = HERE / "data" / "ai_coop_events.json"
REPO = "lskyonsei-jpg/skl-economic-security-tracker"
STAGES = cc.LIFECYCLES                     # 낮은 단계부터
STAGE_DATE = cc.STAGE_DATE
# 미국 행정부 경계(타임라인 세로선). 취임일 기준.
ADMINISTRATIONS = [("Obama", "2009-01-20"), ("Trump (1st)", "2017-01-20"), ("Biden", "2021-01-20"), ("Trump (2nd)", "2025-01-20")]


def disp(name: str) -> str:
    """화면 표기. 자료의 표준 표기 '정부(미국)' 은 그대로 두고(모델 프롬프트·중복 판정이 이 표기를 쓴다) 화면에서만 영문으로 보인다."""
    return en(name or "")


def load_orgs() -> dict:
    """기관 표기 목록(data/ai_coop_orgs.csv) → {화면 표기: {country, type}}."""
    import csv
    path = HERE / "data" / "ai_coop_orgs.csv"
    if not path.is_file():
        return {}
    with path.open(encoding="utf-8", newline="") as f:
        return {disp(r["canonical"]): {"country": en(r.get("country", "")), "type": en(r.get("type", ""))} for r in csv.DictReader(f)}


def load_events() -> tuple[list[dict], dict]:
    """data/ai_coop_events.json -> 화면용 사건 목록. 없으면 시드에서 만든다. rejected 는 뺀다."""
    if not EVENTS.is_file():
        import collect_ai_coop
        if any(collect_ai_coop.SEED_DIR.glob("*.csv")):
            collect_ai_coop.cmd_seed()
    if not EVENTS.is_file():
        return [], {"as_of": ""}
    raw, _ = cc.migrate_doc(json.loads(EVENTS.read_text(encoding="utf-8")))   # Release 자산이 v1 이어도 화면은 v2 로
    events = []
    for e in raw.get("events", []):
        if e.get("status") == "rejected" or not e.get("date"):
            continue
        amt = e.get("amount_usd_bn")
        stage_dates = {col: e.get(col) for col in STAGE_DATE.values()}
        first_stage = next((s for s in STAGES if stage_dates[STAGE_DATE[s]] == e["date"]), e.get("lifecycle"))
        events.append({
            "id": e["id"], "date": e["date"][:10],
            "us": [disp(x) for x in e.get("us_parties", [])], "kr": [disp(x) for x in e.get("kr_parties", [])],
            "actor_type": en(e.get("track") or "미분류"),
            "lifecycle": e.get("lifecycle") or "Rumour", "first_stage": first_stage, "canceled": int(e.get("canceled") or 0),
            **stage_dates, "date_canceled": e.get("date_canceled"),
            "sector": en(e.get("sectors") or ["미분류"]),
            "content": en(e.get("title", "")), "summary": en(e.get("summary", "")),
            "amount": (usd(amt) + (" (estimate)" if e.get("amount_is_estimate") else "")) if amt is not None else "",
            "amount_usd_bn": amt, "amount_is_estimate": bool(e.get("amount_is_estimate")),
            "url": (e.get("sources") or [{}])[0].get("url", ""), "sources": [x.get("url", "") for x in (e.get("sources") or []) if x.get("url")],
            "updates": en(e.get("updates", [])), "coded_by": e.get("coded_by", ""),
            "source_grade": (e.get("sources") or [{}])[0].get("grade"),
            "status": e.get("status", "auto"),
            "confidence": e.get("confidence"), "administration": en(e.get("administration", "")),
            "merged_from": e.get("merged_from") or [], "note": en(e.get("note", "")),
        })
    events.sort(key=lambda x: (x["date"], x["content"]))
    return events, {"as_of": raw.get("as_of", "")}


def aggregate(events: list[dict]) -> dict:
    n = len(events)
    stages = list(STAGES)
    sectors = sorted({s for e in events for s in e["sector"]})
    years = sorted({e["date"][:4] for e in events})

    by_year_stage = {y: Counter() for y in years}
    for e in events:
        by_year_stage[e["date"][:4]][e["lifecycle"]] += 1
    matrix = {s: Counter() for s in sectors}
    for e in events:
        for s in e["sector"]:
            matrix[s][e["lifecycle"]] += 1
    pairs = Counter()
    for e in events:
        for u in e["us"] or ["(U.S. party not stated)"]:
            for k in e["kr"] or ["(Korean party not stated)"]:
                pairs[(u, k)] += 1
    actor_type = Counter(e["actor_type"] for e in events)
    # 이행 사다리: 첫 관측 단계 → 현재 단계. 대각선 위가 레코드 안에서 단계가 오른 거래.
    ladder = {a: Counter() for a in stages}
    for e in events:
        ladder[e["first_stage"] or e["lifecycle"]][e["lifecycle"]] += 1
    progressed = sum(1 for e in events if e["first_stage"] and STAGES.index(e["lifecycle"]) > STAGES.index(e["first_stage"]))
    return {
        "n": n, "stages": stages, "sectors": sectors, "years": years,
        "by_year_stage": {y: dict(c) for y, c in by_year_stage.items()},
        "matrix": {s: dict(c) for s, c in matrix.items()},
        "pairs": [{"us": u, "kr": k, "n": c} for (u, k), c in pairs.most_common(30)],
        "actor_type": dict(actor_type),
        "stage_total": dict(Counter(e["lifecycle"] for e in events)),
        "ladder": {a: dict(c) for a, c in ladder.items()}, "progressed": progressed,
        "canceled": sum(e["canceled"] for e in events),
        "status": dict(Counter(e["status"] for e in events)),
        # 구속력 있는 단계(Contracted 이상)의 명시 금액 합계. 추정치 제외
        "amount_contracted_total": round(sum(e["amount_usd_bn"] for e in events
                                             if e["amount_usd_bn"] and not e["amount_is_estimate"] and STAGES.index(e["lifecycle"]) >= STAGES.index("Contracted")), 1),
    }


# ------------------------------------------------------------------ 화면


# 페이지 틀(내비·히어로 띠·Last update·푸터)은 publish_site.page() 가 씌운다. 여기서는 히어로 안쪽과 본문만 만든다.
TITLE = "AI Cooperation"


def subnav(current: str) -> str:
    """AI Cooperation 히어로 아래 탭: Dashboard(aicooperation.html) · Records(records.html) · Review(review.html)."""
    tabs = [("aicooperation.html", "Dashboard"), ("records.html", "Records"), ("review.html", "Review")]
    cur = ' aria-current="page"'
    items = "".join(f'<a href="{h}"{cur if h == current else ""}>{t}</a>' for h, t in tabs)
    return f'<nav class="subnav">{items}</nav>'


def hero(current: str, meta: str = "") -> str:
    return (f'<div class="hero-row"><h1>{html.escape(TITLE)}</h1>'
            f'{subnav(current)}</div>{meta}')


def hero_net() -> tuple[str, str]:
    """첫 화면의 거래망: 왼쪽 미국 주체, 오른쪽 한국 주체, 선 굵기 = 함께한 거래 수. (svg, 설명)"""
    events = load_events()[0]
    pair = Counter((u, k) for e in events for u in e["us"] for k in e["kr"])
    deg = [Counter(p[i] for p in pair.elements()) for i in (0, 1)]
    order = [sorted(d, key=lambda n: (-d[n], n)) for d in deg]
    for _ in range(6):   # 선이 덜 엇갈리도록 상대편 자리의 평균 순서로 다시 줄 세운다
        for i in (0, 1):
            pos = {n: j / max(len(order[1 - i]) - 1, 1) for j, n in enumerate(order[1 - i])}
            mean = {n: sum(pos[p[1 - i]] * c for p, c in pair.items() if p[i] == n) / deg[i][n] for n in order[i]}
            order[i].sort(key=lambda n: (mean[n], n))
    W, H, X = 760, 760, (215, 560)
    Y = [{n: 20 + (j + .5) * (H - 40) / len(o) for j, n in enumerate(o)} for o in order]
    mid = sum(X) / 2
    out = [f'<path d="M{X[0]} {Y[0][u]:.1f}C{mid} {Y[0][u]:.1f} {mid} {Y[1][k]:.1f} {X[1]} {Y[1][k]:.1f}" fill="none" stroke="#7c85e6" stroke-width="{.8 + .9 * c:.1f}" opacity=".5"/>' for (u, k), c in pair.items()]
    for i, colour, side, anchor in ((0, "#8fd0ff", -1, "end"), (1, "#fbf3e4", 1, "start")):
        for n, y in Y[i].items():
            r = 2.5 + 2 * deg[i][n] ** .5
            out.append(f'<circle cx="{X[i]}" cy="{y:.1f}" r="{r:.1f}" fill="{colour}"/><text x="{X[i] + side * (r + 8):.1f}" y="{y + 6:.1f}" text-anchor="{anchor}">{html.escape(n)}</text>')
    label = f"U.S. parties (left) and Korean parties (right) in {len(events)} Korea–U.S. AI cooperation deals"
    return f'<svg class="net deals" viewBox="0 0 {W} {H}" role="img" aria-label="{label}">{"".join(out)}</svg>', label


def render(agg: dict, meta: dict, csvs: dict) -> dict:
    """aicooperation.html 의 페이지 사양(publish_site.page 인자 + file)."""
    n = agg["n"]
    asof = meta.get("fetched_at", "")[:10] or "—"
    spec = {"file": "aicooperation.html", "title": f"{TITLE} · SKL", "hero": hero("aicooperation.html"),
            "current": "aicooperation.html", "asof": asof}
    if n == 0:
        return spec | {"body": '<div class="wrap section"><div class="empty">No event data available.</div></div>'}

    def pct(c: int) -> str:
        return f"{c / n * 100:.1f}%"

    # 매트릭스(분야 x 단계)
    head = "".join(f'<th class="num">{html.escape(f)}</th>' for f in agg["stages"])
    rows = []
    for s in agg["sectors"]:
        cells = "".join(
            f'<td class="cell">{agg["matrix"][s].get(f, 0)}<small>{pct(agg["matrix"][s].get(f, 0))}</small></td>'
            for f in agg["stages"])
        total = sum(agg["matrix"][s].values())
        rows.append(f'<tr><td>{html.escape(s)}</td>{cells}<td class="cell"><b>{total}</b><small>{pct(total)}</small></td></tr>')
    matrix_html = (f'<table class="matrix"><thead><tr><th>Sector</th>{head}<th class="num">Total</th></tr></thead>'
                   f'<tbody>{"".join(rows)}</tbody></table>'
                   f'<p class="note">Count and share of all {n} deals. Deals covering several sectors are counted in each sector.</p>')

    # 단계별 막대
    bars = "".join(
        f'<div class="row"><span>{html.escape(f)}</span><div><div class="bar" style="width:{agg["stage_total"].get(f, 0) / n * 100:.1f}%"></div></div>'
        f'<span class="n">{agg["stage_total"].get(f, 0)}, {pct(agg["stage_total"].get(f, 0))}</span></div>' for f in agg["stages"])
    bars += (f'<p class="note">By current stage, including {agg["canceled"]} canceled. '
             f'Total stated amount at Contracted or above: {usd(agg["amount_contracted_total"])} (estimates excluded).</p>')

    # 이행 사다리: 첫 관측 단계(행) → 현재 단계(열)
    lhead = "".join(f'<th class="num">{html.escape(f)}</th>' for f in agg["stages"])
    lrows = []
    for a in agg["stages"]:
        row_total = sum(agg["ladder"][a].values())
        cells = "".join(f'<td class="cell{" up" if agg["stages"].index(b) > agg["stages"].index(a) and agg["ladder"][a].get(b, 0) else ""}">{agg["ladder"][a].get(b, 0) or ""}</td>' for b in agg["stages"])
        lrows.append(f'<tr><td>{html.escape(a)}</td>{cells}<td class="cell"><b>{row_total}</b></td></tr>')
    ladder_html = (f'<table class="matrix"><thead><tr><th>First observed ↓, current →</th>{lhead}<th class="num">Total</th></tr></thead><tbody>{"".join(lrows)}</tbody></table>'
                   f'<p class="note">Shaded cells: {agg["progressed"]} deals that moved to a higher stage.</p>')

    pairs = "".join(
        f'<li><span>{html.escape(p["us"])}</span><span class="arrow">↔</span><span>{html.escape(p["kr"])}</span><span class="n">{p["n"]}</span></li>'
        for p in agg["pairs"][:15])

    src = "Press reports and company announcements"
    fig = lambda i, no, title, inner, **k: figure.figure(f"figure{i}", no, title, inner, source=src, asof=asof, code="aicooperation", **k)
    figs = (
        fig(1, "Figure 1", "Deal Timeline", '<div id="tl-legend" class="legend"></div><div class="timeline-wrap"><svg id="timeline" viewBox="0 0 1000 440" aria-label="Timeline of Korea–U.S. AI cooperation deals"></svg><div id="tl-tip" class="tooltip"></div></div>', csv=csvs["timeline"])
        + fig(2, "Table 1", f"Deals by Stage (n={n})", f'<div class="bars">{bars}</div>', png=False, csv=csvs["stage"])
        + fig(3, "Table 2", "Pairs of U.S. and Korean Parties (Top 15)", f'<ul class="pairs">{pairs}</ul>', png=False, csv=csvs["pairs"])
        + fig(4, "Table 3", "Stage by Sector", f'<div class="table">{matrix_html}</div>', png=False, csv=csvs["matrix"])
        + fig(5, "Table 4", "Transition from First Observed to Current Stage", f'<div class="table">{ladder_html}</div>', png=False, csv=csvs["ladder"]))
    body = f'''
<div class="wrap figures">{figs}</div>
<script>
const STAGES={json.dumps(agg["stages"], ensure_ascii=False)};
const STAGE_DATE={json.dumps(STAGE_DATE, ensure_ascii=False)};
const ADMIN={json.dumps(ADMINISTRATIONS, ensure_ascii=False)};
const css=v=>getComputedStyle(document.documentElement).getPropertyValue(v).trim();
const STAGE_COLOR={{}};STAGES.forEach((f,i)=>STAGE_COLOR[f]=css('--cat-'+(i+1)));
fetch('aicooperation.json',{{cache:'no-store'}}).then(r=>r.json()).then(D=>{{
  const E=D.events; const tip=document.getElementById('tl-tip');
  document.getElementById('tl-legend').innerHTML=STAGES.map(f=>`<span><i style="background:${{STAGE_COLOR[f]}}"></i>${{f}}</span>`).join('')+`<span><i style="background:transparent;border:2px solid ${{css('--ink')}}"></i>canceled</span>`;
  const svg=document.getElementById('timeline'); const W=1000,H=440,L=150,R=24,T=44,B=50;
  const allDates=E.flatMap(e=>STAGES.map(s=>e[STAGE_DATE[s]]).filter(Boolean)).sort();
  const y0=+allDates[0].slice(0,4), y1=+allDates[allDates.length-1].slice(0,4)+1;
  const x=d=>L+(new Date(d+'T00:00:00Z')-Date.UTC(y0,0,1))/(Date.UTC(y1,0,1)-Date.UTC(y0,0,1))*(W-L-R);
  let s='';
  for(let y=y0;y<=y1;y++){{const xx=x(y+'-01-01');s+=`<line x1="${{xx}}" x2="${{xx}}" y1="${{T}}" y2="${{H-B}}" stroke="${{css('--line')}}"/>`; if((y-y0)%2===0||y1-y0<8) s+=`<text class="tl-axis" x="${{xx+4}}" y="${{H-B+26}}">${{y}}</text>`;}}
  ADMIN.forEach(([name,d])=>{{const yy=d.slice(0,4); if(yy<y0||yy>y1)return; const xx=x(d); s+=`<line x1="${{xx}}" x2="${{xx}}" y1="${{T-14}}" y2="${{H-B}}" stroke="${{css('--ink')}}" stroke-dasharray="3 3"/><text class="tl-admin" x="${{xx+6}}" y="${{T-2}}">${{name}}</text>`;}});
  const lanes=STAGES.length, laneH=(H-T-B-20)/Math.max(lanes,1);
  STAGES.forEach((f,i)=>{{const yy=T+20+laneH*i+laneH/2; s+=`<text class="tl-axis" x="${{L-10}}" y="${{yy+8}}" text-anchor="end">${{f}}</text>`;}});
  // 거래마다 단계 날짜가 있는 칸에 점을 찍고 같은 거래의 점은 선으로 잇는다. 같은 줄에서 가로로 16 단위 안에 있는 점은
  // 위아래 칸(±16)으로 비켜 놓는다 — 점마다 따로 집을 수 있게 (연구자 지시 2026-10-23)
  const placed=STAGES.map(()=>[]); const STEP=16, MINDX=16; const pts=[];
  E.forEach((e,i)=>STAGES.forEach((st,li)=>{{const d=e[STAGE_DATE[st]]; if(d) pts.push({{e,i,st,li,cx:x(d),d}});}}));
  pts.sort((a,b)=>a.cx-b.cx).forEach(p=>{{
    const order=[0,1,-1,2,-2,3,-3]; let k=order.find(k=>!placed[p.li].some(q=>q.k===k&&Math.abs(q.cx-p.cx)<MINDX)); if(k===undefined)k=0;
    placed[p.li].push({{k,cx:p.cx}}); p.cy=T+20+laneH*p.li+laneH/2+k*STEP;}});
  const byDeal={{}}; pts.forEach(p=>(byDeal[p.i]=byDeal[p.i]||[]).push(p));
  Object.values(byDeal).forEach(ps=>{{ps.sort((a,b)=>a.li-b.li); for(let j=1;j<ps.length;j++) s+=`<line x1="${{ps[j-1].cx}}" y1="${{ps[j-1].cy}}" x2="${{ps[j].cx}}" y2="${{ps[j].cy}}" stroke="${{css('--ink-2')}}" stroke-width="1.5" stroke-opacity=".6"/>`;}});
  pts.forEach(p=>{{const cur=p.st===p.e.lifecycle; const fill=STAGE_COLOR[p.st]||css('--muted');
    s+=`<circle data-i="${{p.i}}" data-st="${{p.st}}" data-d="${{p.d}}" cx="${{p.cx}}" cy="${{p.cy}}" r="${{cur?7:5}}" fill="${{p.e.canceled?'transparent':fill}}" stroke="${{p.e.canceled?css('--ink'):fill}}" stroke-width="2" fill-opacity="${{cur?'.95':'.55'}}" style="cursor:pointer"/>`;}});
  svg.innerHTML=s;
  svg.addEventListener('mousemove',ev=>{{const c=ev.target.closest('circle'); if(!c){{tip.style.display='none';return;}} const e=E[+c.dataset.i]; tip.innerHTML=`<b>${{c.dataset.d}}</b> ${{c.dataset.st}}${{e.canceled?', canceled':''}}<br>${{e.content}}<br>${{e.us.join(', ')}} ↔ ${{e.kr.join(', ')}}`; const r=svg.parentElement.getBoundingClientRect(); tip.style.left=(ev.clientX-r.left+12)+'px'; tip.style.top=(ev.clientY-r.top+12)+'px'; tip.style.display='block';}});
  svg.addEventListener('mouseleave',()=>tip.style.display='none');
  svg.addEventListener('click',ev=>{{const c=ev.target.closest('circle'); if(c) location.href='records.html#'+encodeURIComponent(E[+c.dataset.i].id);}});
}});
</script>'''
    return spec | {"body": body}

# ------------------------------------------------------------------ 사건 목록(records.html) · Excel

# Excel 열 순서. 레코드에 이 밖의 키가 생기면 뒤에 이름순으로 붙는다(변수를 빼지 않는다).
XLSX_ORDER = ["id", "date", "title", "lifecycle", "canceled", "date_rumour", "date_signed", "date_contracted", "date_operating", "date_completed", "date_canceled",
              "us_parties", "kr_parties", "track", "track_original", "sectors", "amount_usd_bn", "amount_is_estimate", "amount_krw_bn",
              "summary", "note", "status", "administration", "source_grade", "confidence", "coded_by", "coded_at", "model",
              "merged_from", "sources", "updates", "schema_version"]
XLSX_FILE = "aicooperation_events.xlsx"
_ILLEGAL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")


def _xlsx_cell(v):
    """레코드 값 → 셀 값. 목록은 '; ' 로 잇고, 출처는 url(grade), updates 등 구조는 JSON 문자열로 둔다."""
    if v is None or isinstance(v, (int, float, bool)):
        return v
    if isinstance(v, list):
        if all(isinstance(x, str) for x in v):
            return "; ".join(en(v))
        if all(isinstance(x, dict) and "url" in x for x in v):
            return "; ".join(f'{x.get("url", "")}' + (f' ({x["grade"]})' if x.get("grade") is not None else "") for x in v)
        return json.dumps(en(v), ensure_ascii=False)
    if isinstance(v, dict):
        return json.dumps(en(v), ensure_ascii=False)
    return _ILLEGAL.sub("", str(en(v)))


def write_xlsx(out: Path, as_of: str) -> int:
    """data/ai_coop_events.json 의 사건 레코드를 변수 그대로 site/aicooperation_events.xlsx 에 쓴다(rejected 제외). 반환값은 행 수."""
    from openpyxl import Workbook
    from openpyxl.utils import get_column_letter
    raw, _ = cc.migrate_doc(json.loads(EVENTS.read_text(encoding="utf-8"))) if EVENTS.is_file() else ({}, False)
    rows = [e for e in raw.get("events", []) if e.get("status") != "rejected" and e.get("date")]
    rows.sort(key=lambda e: (e["date"], e.get("title", "")), reverse=True)
    keys = {k for e in rows for k in e}
    cols = [c for c in XLSX_ORDER if c in keys] + sorted(keys - set(XLSX_ORDER))
    wb = Workbook()
    ws = wb.active
    ws.title = "events"
    ws.append(cols)
    for r, e in enumerate(rows, start=2):
        for j, c in enumerate(cols, start=1):
            cell = ws.cell(row=r, column=j, value=_xlsx_cell(e.get(c)))
            if isinstance(cell.value, str):
                cell.data_type = "s"   # '=' 로 시작하는 문자열을 수식으로 읽지 않게
    ws.freeze_panes = "A2"
    for j, c in enumerate(cols, start=1):
        width = max([len(c)] + [min(len(str(ws.cell(row=r, column=j).value or "")), 60) for r in range(2, len(rows) + 2)])
        ws.column_dimensions[get_column_letter(j)].width = max(8, min(width + 2, 62))
    meta = wb.create_sheet("meta")
    for row in (("file", XLSX_FILE), ("source", "data/ai_coop_events.json"), ("as_of", as_of), ("n_events", len(rows)),
                ("excluded", "status == rejected"), ("lists", "List values are joined with '; '. sources: url (grade). updates: JSON string."),
                ("amount_usd_bn", "Unit: USD 100 million"), ("amount_krw_bn", "Unit: KRW 100 million"),
                ):
        meta.append(row)
    meta.column_dimensions["A"].width = 12
    meta.column_dimensions["B"].width = 80
    wb.save(out / XLSX_FILE)
    return len(rows)


# 표 열. (변수명, 셀 class). 변수명은 자료 그대로 보인다(연구자 지시 2026-10-26). 값은 영문 표기로 보인다(2026-12-30).
RECORD_COLS = [("date", "d"), ("title", ""), ("lifecycle", ""), ("canceled", "num"), ("sectors", ""), ("track", ""), ("us_parties", ""), ("kr_parties", ""),
               ("amount_usd_bn", "num"), ("status", "")]


def render_records(agg: dict, meta: dict) -> dict:
    """records.html 의 페이지 사양. 사건 목록 전체 표 + 검색 + 기관 현황 + Excel 다운로드."""
    n = agg["n"]
    asof = meta.get("fetched_at", "")[:10] or "—"
    spec = {"file": "records.html", "title": f"Records · {TITLE} · SKL", "hero": hero("records.html"),
            "current": "records.html", "asof": asof}
    if n == 0:
        return spec | {"body": '<div class="wrap section"><div class="empty">No event data available.</div></div>'}
    head = "".join(f'<th{(" class=" + chr(34) + c + chr(34)) if c else ""}>{html.escape(k)}{"<br><small>USD 100 million</small>" if k == "amount_usd_bn" else ""}</th>' for k, c in RECORD_COLS)
    body = f'''
<div class="wrap">
  <section class="section">
    <span class="eyebrow">Records</span>
    <div class="panel">
      <div class="panel-head records-tools"><span>{n} deals (newest first)</span>
        <span class="tools"><input id="q" type="search" placeholder="Search"><a class="btn small" href="{XLSX_FILE}" download>Excel</a></span></div>
      <div class="tablebox" style="border:0;margin:0"><div id="org-card"></div>
        <table id="records"><thead><tr>{head}</tr></thead><tbody></tbody></table></div>
    </div>
    <p class="note">Select a title for the remaining variables, or an organisation for its deals only.</p>
  </section>
</div>
<script>
const STAGES={json.dumps(agg["stages"], ensure_ascii=False)};
const STAGE_DATE={json.dumps(STAGE_DATE, ensure_ascii=False)};
fetch('aicooperation.json',{{cache:'no-store'}}).then(r=>r.json()).then(D=>{{
  const E=D.events; const tb=document.querySelector('#records tbody'); const esc=t=>String(t??'').replace(/[&<>"]/g,c=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}})[c]);
  const ORGS=D.orgs||{{}}; let orgSel=null;
  const orgLink=n=>`<a href="#" class="org" data-org="${{esc(n)}}">${{esc(n)}}</a>`;
  const amt=e=>e.amount_usd_bn==null?'':esc(e.amount_usd_bn)+(e.amount_is_estimate?' <span class="small">(estimate)</span>':'');
  const detail=e=>{{const ups=(e.updates||[]).map(u=>`<li>${{esc(u.date||'')}} ${{esc(u.field||u.kind||'')}}${{u.old!==undefined?` ${{esc(u.old)}} → ${{esc(u.new)}}`:''}}${{u.evidence?` <span class="small">${{esc(u.evidence)}}</span>`:''}}</li>`).join('');
    const srcs=(e.sources||[]).map((u,i)=>`<a href="${{esc(u)}}" target="_blank" rel="noopener">${{esc(u)}}</a>`).join('<br>');
    const row=(k,v)=>v?`<span>${{k}}</span><span>${{v}}</span>`:'';
    const stages=STAGES.map(st=>e[STAGE_DATE[st]]?`${{st}} ${{esc(e[STAGE_DATE[st]])}}`:null).filter(Boolean).join(' → ');
    return `<div class="ev-detail"><div class="ev-grid">`+row('id',esc(e.id))+row('stages',stages)+row('date_canceled',esc(e.date_canceled))+row('administration',esc(e.administration))
      +row('summary',esc(e.summary))+row('note',esc(e.note).replace(/\\n/g,'<br>'))
      +row('merged_from',(e.merged_from||[]).map(esc).join(', '))
      +row('updates',ups?`<ul class="ev-updates">${{ups}}</ul>`:'')+row('sources',srcs)
      +row('coded_by',esc(e.coded_by))+row('confidence',e.confidence==null?'':esc(e.confidence))+row('source_grade',e.source_grade==null?'':esc(e.source_grade))+`</div></div>`;}};
  const draw=q=>{{const qq=(q||'').toLowerCase(); const rows=[...E].reverse().filter(e=>(!orgSel||e.us.includes(orgSel)||e.kr.includes(orgSel))&&(!qq||JSON.stringify(e).toLowerCase().includes(qq)));
    tb.innerHTML=rows.map((e,i)=>`<tr class="ev-row" data-i="${{i}}" data-id="${{esc(e.id)}}"><td class="d">${{e.date}}</td><td><a href="#" class="ev-title">${{esc(e.content)}}</a></td><td>${{esc(e.lifecycle)}}</td><td class="num">${{e.canceled?1:0}}</td><td>${{esc(e.sector.join(', '))}}</td><td>${{esc(e.actor_type)}}</td><td>${{e.us.map(orgLink).join(', ')}}</td><td>${{e.kr.map(orgLink).join(', ')}}</td><td class="num">${{amt(e)}}</td><td>${{esc(e.status)}}</td></tr><tr class="ev-more" hidden><td colspan="${{{len(RECORD_COLS)}}}">${{detail(e)}}</td></tr>`).join('');
    const card=document.getElementById('org-card');
    if(orgSel){{const o=ORGS[orgSel]||{{}}; const st={{}}; rows.forEach(e=>st[e.lifecycle]=(st[e.lifecycle]||0)+1); const partners={{}}; rows.forEach(e=>(e.us.includes(orgSel)?e.kr:e.us).forEach(p=>partners[p]=(partners[p]||0)+1));
      card.innerHTML=`<div class="org-box"><b>${{esc(orgSel)}}</b> <span class="small">${{o.type?esc(o.type)+', ':''}}${{o.country?esc(o.country)+', ':''}}${{rows.length}} deals: ${{STAGES.filter(f=>st[f]).map(f=>f+' '+st[f]).join(', ')}}</span><br><span class="small">Counterparts: ${{Object.entries(partners).sort((a,b)=>b[1]-a[1]).map(([p,n])=>orgLink(p)+' '+n).join(', ')||'-'}}</span> <button class="btn small" id="org-clear" type="button">Show all</button></div>`;
      document.getElementById('org-clear').onclick=()=>{{orgSel=null;draw(q);}};}} else card.innerHTML='';}};
  tb.addEventListener('click',ev=>{{const t=ev.target.closest('a.ev-title'); if(t){{ev.preventDefault(); const more=t.closest('tr').nextElementSibling; more.hidden=!more.hidden; return;}}
    const o=ev.target.closest('a.org'); if(o){{ev.preventDefault(); orgSel=o.dataset.org; draw(document.getElementById('q').value); document.getElementById('org-card').scrollIntoView({{block:'nearest'}});}}}});
  document.getElementById('org-card').addEventListener('click',ev=>{{const o=ev.target.closest('a.org'); if(o){{ev.preventDefault(); orgSel=o.dataset.org; draw(document.getElementById('q').value);}}}});
  draw(''); const q=document.getElementById('q');
  const goHash=()=>{{const h=decodeURIComponent(location.hash.slice(1)); if(!h)return; const tr=tb.querySelector(`tr[data-id="${{h.replace(/"/g,'')}}"]`); if(!tr)return;
    tr.nextElementSibling.hidden=false; tb.querySelectorAll('tr.hl').forEach(r=>r.classList.remove('hl')); tr.classList.add('hl'); tr.scrollIntoView({{block:'center'}});}};
  goHash(); window.addEventListener('hashchange',goHash); q.addEventListener('input',ev=>draw(ev.target.value));
}});
</script>'''
    return spec | {"body": body}


# ------------------------------------------------------------------ 판단 대기(review.html)

STATE_FILE = HERE / "data" / "ai_coop_state.json"


def pending_proposals() -> list[dict]:
    if not STATE_FILE.is_file():
        return []
    st, _ = cc.migrate_state(json.loads(STATE_FILE.read_text(encoding="utf-8")))   # Release 자산이 v1 이어도 카드는 v2 로
    return [p for p in st.get("proposals", []) if p.get("status") == "proposed"]


def _esc(v) -> str:
    return html.escape("" if v is None else str(v))


def render_review(props: list[dict], events_by_id: dict) -> dict:
    """review.html 의 페이지 사양(publish_site.page 인자 + file)."""
    by_task = {k: [p for p in props if p["task"] == k] for k in ("A", "B", "C")}
    hero_meta = (f'<div class="meta"><div>Pending<b>{len(props)}</b></div><div>A New events<b>{len(by_task["A"])}</b></div>'
            f'<div>B Updates<b>{len(by_task["B"])}</b></div><div>C Re-examination<b>{len(by_task["C"])}</b></div></div>')
    def ev_line(ev: dict) -> str:
        return (f'{_esc(ev.get("date") or "date unknown")}, {_esc(ev.get("lifecycle"))}{", canceled" if ev.get("canceled") in (1, True) else ""}, {_esc(en(ev.get("track")))}, '
                f'{_esc("; ".join(en(ev.get("sectors", []))))}, amount {_esc(usd(ev.get("amount_usd_bn")) or "not stated")}, confidence {_esc(ev.get("confidence"))}')
    FIELD_EN = {"amount_usd_bn": "Amount (USD 100 million)", "amount_krw_bn": "Amount (KRW 100 million)", "lifecycle": "Stage (lifecycle)", "canceled": "Canceled", "track": "track",
                "sectors": "Sector", "date": "Date", "title": "Title", "us_parties": "U.S. parties", "kr_parties": "Korean parties", "summary": "Summary",
                "date_rumour": "date_rumour", "date_signed": "date_signed", "date_contracted": "date_contracted", "date_operating": "date_operating",
                "date_completed": "date_completed", "date_canceled": "date_canceled"}
    def _lab(field) -> str:
        return FIELD_EN.get(field, _esc(field))
    def _old(v) -> str:   # 기존 판단 값. 비어 있으면 None
        return "None" if v in (None, "", [], "null") else _esc("; ".join(en(v)) if isinstance(v, list) else en(v))
    def _new(v, field=None) -> str:   # 모델 판단 값. 그 항목을 비우자는 제안은 Delete value
        return "Delete value" if v in (None, "", [], "null") else _esc("; ".join(en(v)) if isinstance(v, list) else en(v))
    def ev_link(tgt: dict) -> str:   # 기존 사건 → 사건 목록(records.html)의 그 행으로 (a 태그라 Ctrl-클릭·가운데 클릭으로 새 탭)
        if not tgt:
            return "Existing: -"
        return f'Existing: <a class="ev-link" href="records.html#{_esc(tgt.get("id"))}" title="View this event in Records">{ev_line(tgt)}</a>'
    def card(p: dict, title: str, meta: str, body: str) -> str:
        """한 줄 요약(제목·요지) + 결정 라디오를 항상 보이고, 상세는 '열기' 뒤에 둔다."""
        e = p.get("evidence", {})
        link = f'<a href="{_esc(e.get("url"))}" target="_blank" rel="noopener">Source</a>' if e.get("url") else ""
        pid = _esc(p["id"])
        return (f'<div class="panel rcard" data-id="{pid}"><div class="rhead"><span class="small">{pid}{", " + link if link else ""}</span>'
                f'<b class="rtitle">{title}</b><span class="small rmeta">{meta}</span></div>'
                f'<div class="decide" data-id="{pid}">'
                f'<label><input type="radio" name="d-{pid}" value="approve"> Approve</label>'
                f'<label><input type="radio" name="d-{pid}" value="reject"> Reject</label>'
                f'<label><input type="radio" name="d-{pid}" value="hold"> Defer</label>'
                f'<label><input type="radio" name="d-{pid}" value="other"> Other</label>'
                f'<input type="text" class="other-note" data-note="{pid}" placeholder="Comment or correction (e.g. amount 20, lifecycle Operating, add Kia as a party)" hidden>'
                + (f'<span class="small hold-note">Previous comment: {_esc(p.get("hold_note"))}</span>' if p.get("hold_note") else "")
                + (f'<span class="small hold-note">Not applied: {_esc(en(p.get("apply_error")))}</span>' if p.get("apply_error") else "") +
                f'<details class="rmore"><summary><span class="btn small"></span></summary>{body}'
                f'<p class="note">Source excerpt in original language ({_esc(e.get("via", ""))}, {_esc(e.get("chars", ""))} characters): {_esc(str(e.get("excerpt", ""))[:300])}…</p>'
                f'</details></div></div>')
    sections = []
    titles = {"A": "New event candidates", "B": "Updates to existing events", "C": "Re-examination of existing coding"}
    for k in ("A", "B", "C"):
        items = by_task[k]
        cards = []
        for p in items:
            if k == "A":
                ev = p["payload"]
                extra = (f'<p class="small">Possible duplicate of existing event: {_esc(p.get("possible_duplicate_of"))}</p>' if p.get("possible_duplicate_of") else "") + \
                        (f'<p class="small">Names not in the organisation list (data/ai_coop_orgs.csv): {_esc("; ".join(en(p.get("unknown_orgs", []))))}</p>' if p.get("unknown_orgs") else "")
                more = p.get("extra_sources") or []
                if more:
                    extra += '<p class="small">Other articles on the same deal (' + str(len(more)) + ', titles in original language): ' + "; ".join(
                        f'<a href="{_esc(m.get("url"))}" target="_blank" rel="noopener">{_esc((m.get("title") or "")[:30])}</a>' + (f' ({_esc(m.get("lifecycle"))}, {_esc(m.get("confidence"))})' if m.get("lifecycle") else '') for m in more) + '</p>'
                if p.get("lifecycle_variants"):
                    extra += f'<p class="small">Stage coded from other articles: {_esc(", ".join(sorted(set(str(v) for v in p["lifecycle_variants"]))))}</p>'
                title, meta = _esc(en(ev.get("title"))), ev_line(ev)
                body = (f'<p>U.S. parties: {_esc("; ".join(disp(x) for x in ev.get("us_parties", [])))}. Korean parties: {_esc("; ".join(disp(x) for x in ev.get("kr_parties", [])))}</p>'
                        f'<p>{_esc(en(ev.get("summary")))}</p><p class="note">Model note: {_esc(en(ev.get("note")))}</p>{extra}')
            else:  # B 갱신 · C 재검토 — 설명 세 부분(왜 다시 보나 / 기존 ↔ 검색 결과 / 권장 수정안). 2026-10-23
                pl = p["payload"]; tgt = events_by_id.get(p.get("target_id"), {}); ex = p.get("explain") or {}
                if k == "B":
                    title = f'Update: {_esc(en(p.get("target_title")))}'
                    what = ("Add new deal" if pl.get("new_event") else
                            (f'Stage → {_esc(pl.get("lifecycle"))}' + (f' ({_esc(pl.get("stage_date"))})' if pl.get("stage_date") else "") if pl.get("lifecycle") else
                             ("Canceled (canceled=1)" if pl.get("canceled") else "Field update")))
                    meta = f'{what}, confidence {_esc(p.get("confidence"))}'
                else:
                    title = f'Re-examination: {_esc(en(p.get("target_title")))}'
                    meta = ""   # 표와 중복이라 비움 (연구자 지시 2026-10-23)
                rec = []
                if pl.get("new_event"):
                    rec.append(f'<p>Add new deal (separate deal between the same parties): <b>{_esc(en(pl["new_event"].get("title")))}</b>, {ev_line(pl["new_event"])}</p>')
                for u in pl.get("updates", []):
                    rec.append(f'<p><b>{_lab(u.get("field"))}</b> existing coding {_old(u.get("old"))} → model coding {_new(u.get("new"), u.get("field"))}<br><span class="small">{_esc(en(u.get("evidence")))}</span></p>')
                if pl.get("lifecycle"):
                    rec.append(f'<p>Stage: {_esc(tgt.get("lifecycle") or "Rumour")} → <b>{_esc(pl["lifecycle"])}</b>' + (f', reached {_esc(pl.get("stage_date"))}' if pl.get("stage_date") else "") + '</p>')
                if pl.get("canceled"):
                    rec.append(f'<p>Canceled: canceled 0 → <b>1</b>' + (f', reported {_esc(pl.get("stage_date"))}' if pl.get("stage_date") else "") + f' (stage {_esc(tgt.get("lifecycle"))} unchanged)</p>')
                if pl.get("note_v1_lifecycle"):
                    rec.append(f'<p class="small">Proposed value before conversion (v1), status: {_esc(pl["note_v1_lifecycle"])}</p>')
                if pl.get("diffs"):
                    rows = "".join(f'<tr><td>{_lab(d.get("field"))}</td><td>{_old(d.get("old"))}</td><td>{_new(d.get("new"), d.get("field"))}</td><td class="small">{_esc(en(d.get("reason")))}</td></tr>' for d in pl["diffs"])
                    rec.append(f'<table><thead><tr><th>Field</th><th>Existing coding</th><th>Model coding</th><th>Evidence in article</th></tr></thead><tbody>{rows}</tbody></table>')
                if ex:
                    body = (f'<div class="explain"><p><b>1. Reason for review</b><br>{_esc(en(ex.get("reason"))) or "-"}</p>'
                            f'<p><b>2. Existing coding and search result</b><br>{ev_link(tgt)}<br>Search result: {_esc(en(ex.get("found"))) or "-"}</p>'
                            f'<p><b>3. Recommended change</b><br>{_esc(en(ex.get("recommendation"))) or "-"}</p>{"".join(rec)}</div>')
                else:  # 2026-10-23 이전 방식으로 만들어진 제안(설명 세 부분 없음)
                    if pl.get("diffs"):
                        rows = "".join(f'<tr><td>{_lab(d.get("field"))}</td><td>{_old(d.get("old"))}</td><td>{_new(d.get("new"), d.get("field"))}</td></tr>' for d in pl["diffs"])
                        rec = [f'<table><thead><tr><th>Field</th><th>Existing coding</th><th>Model coding</th></tr></thead><tbody>{rows}</tbody></table>']
                    body = f'<p>{ev_link(tgt)}</p>{"".join(rec)}<p class="note">Model note: {_esc(en(p.get("note")))}</p>'
            cards.append(card(p, title, meta, body))
        toggle = '<button class="btn small open-all" type="button">Open all</button>' if cards else ''
        sections.append(f'<section class="section rsec"><div class="wrap"><div class="rsec-head"><span class="eyebrow">{k}. {titles[k]} ({len(items)})</span>{toggle}</div>'
                        + ("".join(cards) if cards else '<div class="empty">None</div>') + '</div></section>')
    howto = ('<div class="wrap howto"><details><summary>How to submit</summary><p class="note">'
             'Select Approve, Reject or Defer on each card and enter any correction in the comment field. “Submit to GitHub” opens a completed GitHub Issue form, which is registered with the submit button there (GitHub login required). '
             'The automatic run at 06:00 KST the next day applies the decisions. Approved items are applied as proposed or with the corrections in the comment. Rejected items are only recorded. Items without a selection are carried over. '
             'Selections are stored temporarily in this browser.</p></details></div>')
    submit_bar = ('<div class="submit-bar"><span id="decided-count">0 selected</span><span class="hint">Selections are cleared on submission</span>'
                  '<span><button class="btn" id="clear-decisions" type="button">Clear</button> '
                  '<button class="btn solid" id="submit-decisions" type="button">Submit to GitHub</button></span></div>')
    script = """
<script>
(function(){
  const KEY='aicoop-decisions-v1'; const REPO=%s;
  const load=()=>{try{return JSON.parse(localStorage.getItem(KEY)||'{}')}catch(e){return {}}};
  const save=d=>{try{localStorage.setItem(KEY,JSON.stringify(d))}catch(e){}};
  let D=load();
  const cards=[...document.querySelectorAll('.decide')];
  const count=()=>{const n=Object.values(D).filter(x=>x.decision).length;document.getElementById('decided-count').textContent=n+' selected';};
  cards.forEach(c=>{const id=c.dataset.id; const d=D[id]||{};
    const ta=c.querySelector('input.other-note'); const showNote=on=>{ta.hidden=!on; if(on)ta.focus();};
    // 의견란: 기타(보류+의견)와 승인(수정 지시가 있으면 고쳐서 반영 — 코드북 0단계)에서 연다
    c.querySelectorAll('input[type=radio]').forEach(r=>{if(d.decision===r.value)r.checked=true; r.addEventListener('change',()=>{D[id]=Object.assign(D[id]||{},{decision:r.value});save(D);count();showNote(r.value==='other'||r.value==='approve'||!!(D[id].note&&D[id].note.trim()));});});
    if(d.note)ta.value=d.note; if(d.decision==='other'||d.decision==='approve'||d.note)ta.hidden=false; ta.addEventListener('input',()=>{D[id]=Object.assign(D[id]||{},{note:ta.value});save(D);});
  });
  count();
  document.querySelectorAll('.open-all').forEach(b=>b.addEventListener('click',()=>{const ds=[...b.closest('.rsec').querySelectorAll('details.rmore')];const open=ds.some(d=>!d.open);ds.forEach(d=>d.open=open);b.textContent=open?'Close all':'Open all';}));
  const word=x=>x==='other'?'hold':(x||'hold');   // 기타 = 보류 + 의견 (자동 반영 없음, 다음 날 카드에 의견이 남는다)
  const lines=()=>Object.entries(D).filter(([id,d])=>d.decision||(d.note&&d.note.trim())).map(([id,d])=>'- '+id+': '+word(d.decision)+(d.note&&d.note.trim()?' | Comment: '+d.note.trim().replace(/\\s*\\n+\\s*/g,' / '):''));
  document.getElementById('submit-decisions').addEventListener('click',()=>{const L=lines(); if(!L.length){alert('No decision selected.');return;}
    const today=new Date().toISOString().slice(0,10); const body='## Decisions '+today+'\\n\\n'+L.join('\\n')+'\\n\\n(Submitted from the Review page. Applied at the next automatic run.)';
    const url='https://github.com/'+REPO+'/issues/new?labels=ai-coop-decision&title='+encodeURIComponent('[Decision] '+today)+'&body='+encodeURIComponent(body);
    window.open(url,'_blank'); D={}; save(D); cards.forEach(c=>{c.querySelectorAll('input[type=radio]').forEach(r=>r.checked=false); const t=c.querySelector('input.other-note'); t.value=''; t.hidden=true;}); count();});
  document.getElementById('clear-decisions').addEventListener('click',()=>{D={};save(D);cards.forEach(c=>{c.querySelectorAll('input[type=radio]').forEach(r=>r.checked=false);const t=c.querySelector('input.other-note'); t.value=''; t.hidden=true;});count();});
})();
</script>""" % json.dumps(REPO)
    body = howto + "".join(sections) + submit_bar + script
    return {"file": "review.html", "title": f"Review · {TITLE} · SKL", "hero": hero("review.html", hero_meta),
            "body": body, "current": "review.html", "asof": ""}


def build(out: Path) -> list[dict]:
    """aicooperation.json·review.json·aicooperation_events.xlsx 를 쓰고 세 페이지(Dashboard·Records·Review)의 사양을 돌려준다(HTML 은 publish_site 가 쓴다)."""
    events, meta = load_events()
    agg = aggregate(events)
    (out / "aicooperation.json").write_text(json.dumps({"as_of": meta["as_of"], "n": agg["n"], "events": events, "agg": agg, "orgs": load_orgs()},
                                                 ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    props = pending_proposals()
    raw_by_id = {e["id"]: e for e in json.loads(EVENTS.read_text(encoding="utf-8")).get("events", [])} if EVENTS.is_file() else {}
    (out / "review.json").write_text(json.dumps({"pending": len(props), "by_task": {k: sum(1 for p in props if p["task"] == k) for k in "ABC"}}, ensure_ascii=False), encoding="utf-8")
    n_xlsx = write_xlsx(out, meta["as_of"])
    print(f"[ai_coop_site] 거래 {agg['n']}건 (확정 {agg['status'].get('confirmed', 0)}, 자동 {agg['status'].get('auto', 0)}) · Excel {n_xlsx}행")
    st = agg["stages"]
    csvs = {
        "timeline": figure.write_csv(out, "aicooperation_timeline", ["id", "title", "us_parties", "kr_parties", "sectors", "lifecycle", "canceled", *STAGE_DATE.values()],
                                     [[e["id"], e["content"], "; ".join(e["us"]), "; ".join(e["kr"]), "; ".join(e["sector"]), e["lifecycle"], e["canceled"], *(e[c] for c in STAGE_DATE.values())] for e in events]),
        "stage": figure.write_csv(out, "aicooperation_stage", ["lifecycle", "count"], [[s, agg["stage_total"].get(s, 0)] for s in st]),
        "pairs": figure.write_csv(out, "aicooperation_pairs", ["us_party", "kr_party", "count"], [[p["us"], p["kr"], p["n"]] for p in agg["pairs"][:15]]),
        "matrix": figure.write_csv(out, "aicooperation_sector_stage", ["sector", *st], [[k, *(agg["matrix"][k].get(s, 0) for s in st)] for k in agg["sectors"]]),
        "ladder": figure.write_csv(out, "aicooperation_ladder", ["first_stage", *st], [[a, *(agg["ladder"][a].get(b, 0) for b in st)] for a in st]),
    }
    return [render(agg, {"fetched_at": meta["as_of"]}, csvs),
            render_records(agg, {"fetched_at": meta["as_of"]}),
            render_review(props, raw_by_id)]   # 원 레코드(track·sectors) 기준


if __name__ == "__main__":
    print(__doc__)
