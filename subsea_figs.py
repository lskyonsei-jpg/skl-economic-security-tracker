"""해저케이블 그림 두 장(틀은 publish_site.page()). 패널 3 안의 별도 페이지 subsea_figs.html.

- 그림 1: 미국과 태평양 11개국 쌍의 통화량 비중(가로, 2013년 FCC 음성) 대 직결 케이블 설계용량 비중(세로, 연도 슬라이더).
- 그림 2: 미국과 중국의 정책 선언, 결정, 개통 연표(1996~2030년).
자료: data/seed/subsea_figs_20261221.json(FCC 통화량, 사건, 출처)과 subsea_pacific_20261217.json(케이블). 산식은 코드북 {#subsea_figs}.
그림은 브라우저에서 SVG 로 그린다(슬라이더). 글은 제목과 아래 두 줄뿐이다.
"""
from __future__ import annotations

import html
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEED = HERE / "data" / "seed" / "subsea_figs_20261221.json"
PACIFIC = HERE / "data" / "seed" / "subsea_pacific_20261217.json"
YEARS = list(range(2000, 2031))

TITLE = "해저케이블 그림"
TAGS = ["해저케이블 네트워크의 안보화", "미중 클럽 간 분절화", "연결국가의 부상"]

STYLE = """<style>
.sc-tags { display: flex; flex-wrap: wrap; gap: 6px 22px; }
.sf-fig svg { display: block; width: 100%; height: auto; }
.sf-ctl { display: flex; align-items: center; gap: 18px; margin-top: 4px; }
.sf-yr { font-size: 34px; font-weight: 300; font-variant-numeric: tabular-nums; width: 92px; letter-spacing: -.02em; color: var(--title); }
.sf-ctl input[type=range] { flex: 1; accent-color: #ff5a5f; }
.sf-pl { color: var(--muted); font-size: 13px; width: 64px; text-align: right; }
.sf-note { margin: 14px 0 0; color: var(--muted); font-size: 13px; line-height: 1.6; }
.sf-src p { margin: 0 0 8px; line-height: 1.7; }
.sf-src h4 { margin: 14px 0 6px; font-size: 14px; color: var(--ink-2); font-weight: 600; }
</style>"""


def _panel(title: str, inner: str) -> str:
    return ('<section class="section"><div class="wrap"><div class="panel"><div class="panel-head"><span class="panel-title">'
            + html.escape(title) + '</span></div><div class="panel-body">' + inner + "</div></div></div></section>")


def _hero() -> str:
    return (f'<span class="eyebrow">Panel 3</span><h1>{html.escape(TITLE)}</h1><p class="sc-tags">'
            + "".join(f"<span>#{html.escape(t)}</span>" for t in TAGS) + "</p>")


def fig1_data(cables: list, fcc: dict) -> dict:
    """x = 미국 쌍별 통화량 비중(%), y = 해당 연도까지 개통한 미국-상대국 직결 케이블의 설계용량 합(Tbps)의 비중(%).
    직결 = 두 나라가 모두 major 착지국인 케이블. 설계 용량이 없는 케이블은 합에서 뺀다(상한이므로 과소)."""
    pairs = fcc["pairs"]
    total_x = sum(sum(v) for v in pairs.values())
    cap = {c: [sum(k["tbps"] for k in cables if "미국" in k["major"] and c in k["major"] and k["rfs"] <= y and k.get("tbps") is not None)
               for y in YEARS] for c in pairs}
    total_y = [sum(cap[c][i] for c in pairs) for i in range(len(YEARS))]
    out = []
    for c, v in pairs.items():
        out.append({"c": c, "x": round(sum(v) / total_x * 100, 3), "min": round(sum(v) / 1e6),
                    "ys": [round(cap[c][i] / total_y[i] * 100, 4) if total_y[i] > 0 else None for i in range(len(YEARS))],
                    "tb": [round(x, 2) for x in cap[c]]})
    return {"years": YEARS, "pairs": out}


def fig2_data(cables: list, events: list) -> dict:
    us = [{"y": k["rfs"], "w": "중국" in k["major"]} for k in cables if "미국" in k["major"]]
    cn = [{"y": k["rfs"], "w": "미국" in k["major"]} for k in cables if "중국" in k["major"]]
    return {"us": us, "cn": cn, "events": events}


JS = r"""
(function () {
const D1 = __D1__, D2 = __D2__;
const NS = 'http://www.w3.org/2000/svg';
function mk(svg, n, a, p, txt) { const e = document.createElementNS(NS, n); for (const k in a) e.setAttribute(k, a[k]); (p || svg).appendChild(e); if (txt != null) e.textContent = txt; return e; }
const MUT = '#7c8798', GRID = '#1b2331', INK2 = '#a9b3c2', BLUE = '#5aa9ff', RED = '#ff5a5f';

// ---------- 그림 1 ----------
(function () {
  const s = document.getElementById('sf1'), W = 1116, H = 600, L = 70, R = 40, T = 14, B = 56, pw = W - L - R, ph = H - T - B;
  const xmin = 1, xmax = 50, ymin = 0.05, ymax = 50, lg = Math.log10;
  const lx = v => L + (lg(v) - lg(xmin)) / (lg(xmax) - lg(xmin)) * pw;
  const ly = v => T + ph - (lg(Math.max(v, ymin)) - lg(ymin)) / (lg(ymax) - lg(ymin)) * ph;
  const gG = mk(s, 'g', {}), gM = mk(s, 'g', {});
  [1, 2, 5, 10, 20, 50].forEach(v => { mk(s, 'line', { x1: lx(v), x2: lx(v), y1: T, y2: T + ph, stroke: GRID }, gG); mk(s, 'text', { x: lx(v), y: T + ph + 24, fill: MUT, 'font-size': 14, 'text-anchor': 'middle' }, gG, v + '%'); });
  [0.05, 0.1, 1, 10, 50].forEach(v => { mk(s, 'line', { x1: L, x2: L + pw, y1: ly(v), y2: ly(v), stroke: GRID }, gG); mk(s, 'text', { x: L - 12, y: ly(v) + 5, fill: MUT, 'font-size': 14, 'text-anchor': 'end' }, gG, v + '%'); });
  mk(s, 'line', { x1: lx(1), y1: ly(1), x2: lx(50), y2: ly(50), stroke: '#4a5a82', 'stroke-width': 1.2, 'stroke-dasharray': '2 5' }, gG);
  mk(s, 'text', { x: lx(50) - 6, y: ly(50) + 20, fill: '#6f7fa6', 'font-size': 13, 'text-anchor': 'end' }, gG, '통화량 비례');
  const col = c => c === '중국' ? RED : '#8fa6cf';
  function draw(yr) {
    gM.innerHTML = ''; const i = yr - 2000;
    const ord = [...D1.pairs].sort((a, b) => (a.c === '중국') - (b.c === '중국'));
    for (const p of ord) {
      const cn = p.c === '중국', x = lx(p.x), y13 = ly(p.ys[13] || 0), yi = ly(p.ys[i] || 0);
      if (i > 13) mk(s, 'line', { x1: x, x2: x, y1: y13, y2: yi, stroke: col(p.c), 'stroke-width': cn ? 2.5 : 1.4, opacity: cn ? 1 : .55 }, gM);
      mk(s, 'circle', { cx: x, cy: y13, r: cn ? 7 : 5, fill: '#0a0e15', stroke: col(p.c), 'stroke-width': 1.6, opacity: cn ? 1 : .7 }, gM);
      const c = mk(s, 'circle', { cx: x, cy: yi, r: cn ? 9 : 6.5, fill: col(p.c), opacity: cn ? 1 : .9 }, gM);
      mk(s, 'title', {}, c, p.c + ': 통화 ' + p.min.toLocaleString() + '백만 분, 직결 용량 ' + p.tb[i].toFixed(1) + ' Tbps');
      mk(s, 'text', { x: x + (cn ? 14 : 11), y: yi + 5, fill: cn ? '#ff8a8e' : '#c3d0ea', 'font-size': cn ? 17 : 14, 'font-weight': cn ? 600 : 400 }, gM, p.c);
    }
    document.getElementById('sf1-yr').textContent = yr; document.getElementById('sf1-pl').textContent = yr > 2026 ? '계획 포함' : '';
  }
  const rg = document.getElementById('sf1-rg'); rg.oninput = () => draw(+rg.value); draw(+rg.value);
})();

// ---------- 그림 2 ----------
(function () {
  const s = document.getElementById('sf2'), L = 120, R = 36, pw = 1116 - L - R, t0 = 1996, t1 = 2030, X = t => L + (t - t0) / (t1 - t0) * pw, yAx = 320;
  mk(s, 'rect', { x: 0, y: 20, width: 1116, height: 270, fill: 'rgba(90,169,255,.06)' });
  mk(s, 'rect', { x: 0, y: 350, width: 1116, height: 270, fill: 'rgba(255,90,95,.06)' });
  for (let t = 2000; t <= 2030; t += 5) { mk(s, 'line', { x1: X(t), x2: X(t), y1: 20, y2: 620, stroke: GRID }); mk(s, 'text', { x: X(t), y: yAx + 5, fill: MUT, 'font-size': 14, 'text-anchor': 'middle' }, null, t); }
  mk(s, 'line', { x1: L, x2: L + pw, y1: yAx, y2: yAx, stroke: '#33425f', 'stroke-width': 1.2 });
  mk(s, 'line', { x1: X(2017.3), x2: X(2017.3), y1: 20, y2: 620, stroke: '#e7ecf3', 'stroke-dasharray': '3 5', opacity: .45 });
  mk(s, 'text', { x: X(2017.3) + 6, y: 612, fill: INK2, 'font-size': 13 }, null, '2017');
  const rows = { us: { 선언: 70, 결정: 145, 개통: 235 }, cn: { 개통: 405, 결정: 495, 선언: 575 } }, colr = { us: BLUE, cn: RED };
  mk(s, 'text', { x: 20, y: 60, fill: BLUE, 'font-size': 22, 'font-weight': 600 }, null, '미국');
  mk(s, 'text', { x: 20, y: 600, fill: RED, 'font-size': 22, 'font-weight': 600 }, null, '중국');
  for (const lane of ['us', 'cn']) for (const k in rows[lane]) mk(s, 'text', { x: 112, y: rows[lane][k] + 5, fill: MUT, 'font-size': 13, 'text-anchor': 'end' }, null, k);
  const dot = (t, y, c, o) => { o = o || {}; mk(s, 'circle', { cx: X(t), cy: y, r: o.r || 6, fill: o.hollow ? 'none' : c, stroke: c, 'stroke-width': o.hollow ? 1.5 : 0, 'stroke-dasharray': o.dash ? '2 2' : null, opacity: o.op || 1 }); };
  const diam = (t, y, c, hollow) => { const x = X(t); mk(s, 'path', { d: 'M' + x + ' ' + (y - 8) + ' L' + (x + 8) + ' ' + y + ' L' + x + ' ' + (y + 8) + ' L' + (x - 8) + ' ' + y + ' Z', fill: hollow ? 'none' : c, stroke: c, 'stroke-width': 1.6 }); };
  const tri = (t, y, c) => { const x = X(t); mk(s, 'path', { d: 'M' + x + ' ' + (y - 8) + ' L' + (x + 8) + ' ' + (y + 7) + ' L' + (x - 8) + ' ' + (y + 7) + ' Z', fill: 'none', stroke: c, 'stroke-width': 1.6 }); };
  const stack = (arr, y, c, dir) => { const cnt = {}; for (const a of [...arr].sort((p, q) => p.y - q.y)) { cnt[a.y] = (cnt[a.y] || 0) + 1; const yy = y + dir * (cnt[a.y] - 1) * 15, plan = a.y > 2026; if (a.w) dot(a.y + .5, yy, c, { r: 7 }); else dot(a.y + .5, yy, c, { hollow: true, r: 5.5, dash: plan, op: plan ? .7 : 1 }); } };
  stack(D2.us, rows.us.개통, BLUE, -1); stack(D2.cn, rows.cn.개통, RED, 1);
  for (const e of D2.events) {
    const y = rows[e.lane][e.row] + (e.row === '개통' && e.lane === 'cn' ? 34 : 0), c = colr[e.lane];
    if (e.shape === 'dot') dot(e.t, y, c); else if (e.shape === 'diamond') diam(e.t, y, c, false); else if (e.shape === 'hdiamond') diam(e.t, y, c, true); else if (e.shape === 'tri') tri(e.t, y, c);
    else if (e.shape === 'band') mk(s, 'rect', { x: X(e.t), y: y - 9, width: X(e.t2) - X(e.t), height: 18, fill: 'none', stroke: c, 'stroke-width': 1.5, 'stroke-dasharray': '4 3' });
    if (e.label) mk(s, 'text', { x: X(e.lt != null ? e.lt : e.t) + (e.dx || 0), y: y + (e.dy || 0), fill: c === BLUE ? '#9cc8ff' : '#ff8a8e', 'font-size': 13.5, 'text-anchor': e.anchor || 'start' }, null, e.label);
  }
})();
})();
"""


def build(out: Path) -> list[dict]:
    if not (SEED.is_file() and PACIFIC.is_file()):
        return []
    seed = json.loads(SEED.read_text(encoding="utf-8"))
    pac = json.loads(PACIFIC.read_text(encoding="utf-8"))
    cables = pac["cables"]
    d1 = fig1_data(cables, seed["fcc"])
    d2 = fig2_data(cables, seed["events"])
    (out / "subsea_figs.json").write_text(json.dumps({"as_of": seed["as_of"], "fig1": d1, "fig2": d2, "fcc": seed["fcc"]}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    script = JS.replace("__D1__", json.dumps(d1, ensure_ascii=False, separators=(",", ":"))).replace("__D2__", json.dumps(d2, ensure_ascii=False, separators=(",", ":")))

    fig1 = ('<div class="sf-fig"><svg id="sf1" viewBox="0 0 1116 600" role="img" aria-label="통화량 비중 대 직결 용량 비중"></svg></div>'
            '<div class="sf-ctl"><div class="sf-yr" id="sf1-yr">2026</div><input id="sf1-rg" type="range" min="2000" max="2030" value="2026"><div class="sf-pl" id="sf1-pl"></div></div>'
            '<p class="sf-note">가로: 2013년 음성 통화량(분, 청구 기준) 비중. 세로: 해당 연도 직결 케이블 설계용량 합(Tbps, 상한) 비중.<br>'
            '2000년 이후 개통분, 2027년 이후는 계획 케이블. 빈 원은 2013년.</p>')
    fig2 = ('<div class="sf-fig"><svg id="sf2" viewBox="0 0 1116 640" role="img" aria-label="정책 선언, 결정, 개통 연표"></svg></div>'
            '<p class="sf-note">채운 원: 미중 직결 케이블. 빈 원: 상대국에 닿지 않는 케이블(태평양 12개국 범위). 점선 원: 2027년 이후 계획.<br>'
            'PEACE는 태평양 12개국 범위 밖(파키스탄, 동아프리카, 유럽).</p>')
    srcs = "".join('<h4>' + html.escape(g["fig"]) + '</h4>' + "".join(
        '<p>' + (f'<a href="{html.escape(i["u"])}" target="_blank" rel="noopener">{html.escape(i["t"])}</a>' if i["u"] else html.escape(i["t"])) + '</p>' for i in g["items"])
        for g in seed["sources"])
    body = (_panel("미국과 태평양 11개국 쌍의 통화량 비중 대 해저케이블 직결 용량 비중", fig1)
            + _panel("미국과 중국의 해저케이블 정책 선언, 결정, 개통 연표(1996~2030년)", fig2)
            + _panel("출처", f'<div class="sf-src">{srcs}</div>')
            + "<script>" + script + "</script>")
    print(f"[subsea_figs] 그림 1: {len(d1['pairs'])}쌍, 그림 2: 사건 {len(seed['events'])}건")
    return [{"file": "subsea_figs.html", "panel": "3", "title": "해저케이블 그림 · SKL", "hero": _hero(), "head": "\n" + STYLE,
             "body": body, "current": "subsea_figs.html", "asof": seed["as_of"]}]
