"""해저케이블 그림 2(틀은 publish_site.page()). 패널 3 Subsea Cables 의 네 번째 쪽 subsea_figs2.html.

주제: 시장 논리(GDP)가 여전히 지배하는 세계에서 미중 쌍만 선택적으로 안보화되고, 우회와 분절은 2013~16년 조기 신호를 지나 2017년 이후 본격화되는가.
- 그림 2-1: 미국-중국 쌍의 용량 대 수요 이탈(2000~2030년). 방식 A 잔차(연도 고정효과, ln GDP곱, ln 거리), 방식 B 표준화 격차(2010=100).
- 그림 2-2: 국가쌍 신규 케이블 연결의 GDP 계수(5년 창) 와 GDP x 지정학적 거리(UNGA 이상점 거리), GDP x 경쟁 쌍 상호작용.
- 그림 2-3: 미국 제외 국가-연도 패널의 이벤트 스터디와 DiD. 처치 = 2000~2008년 미국 연결 비중, 기준 구간 2011~12년.
통계는 모두 subsea_figs2_prep.py 가 계산해 data/seed/subsea_figs2_result_20261221.json 에 둔다. 이 파일은 그 JSON 을 그리기만 한다.
산식과 한계는 코드북 {#subsea_figs_b}. 글은 제목, 한 줄 요약, 아래 주석뿐이다.
"""
from __future__ import annotations

import html
import json
from pathlib import Path

import subsea_figs
import subsea_site

HERE = Path(__file__).resolve().parent
RESULT = HERE / "data" / "seed" / "subsea_figs2_result_20261221.json"

TITLE = "해저케이블 그림 2"
TAGS = ["해저케이블 네트워크의 안보화", "미중 클럽 간 분절화", "연결국가의 부상"]

STYLE = subsea_figs.STYLE.replace("</style>", """
.f2-bar { display: flex; flex-wrap: wrap; gap: 10px 22px; align-items: center; margin: 4px 0 14px; }
.f2-tg { display: inline-flex; border: 1px solid var(--line-strong); border-radius: 999px; overflow: hidden; }
.f2-tg button { background: transparent; border: 0; color: var(--ink-2); font: inherit; font-size: 13px; padding: 6px 15px; cursor: pointer; white-space: nowrap; }
.f2-tg button + button { border-left: 1px solid var(--line-strong); }
.f2-tg button[aria-pressed=true] { background: #15202f; color: var(--title); }
.f2-tg button:hover { color: var(--title); }
.f2-sum { margin: 0 0 12px; font-size: 16px; line-height: 1.65; color: var(--title); }
.f2-lead { margin: 0; padding: 0; list-style: none; display: grid; gap: 12px; }
.f2-lead li { padding: 14px 18px; border-radius: 12px; border: 1px solid var(--line-strong); background: var(--surface); font-size: 15.5px; line-height: 1.7; color: var(--title); }
.f2-lead li:nth-child(1) { border-left: 3px solid #9cc8ff; }
.f2-lead li:nth-child(2) { border-left: 3px solid #ff5a5f; }
.f2-lead li:nth-child(3) { border-left: 3px solid #ffd24d; }
.f2-fig svg { display: block; width: 100%; height: auto; }
.f2-fig svg text { font-family: var(--font); }
.f2-did { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; margin-top: 16px; }
.f2-did .cd { border: 1px solid var(--line-strong); border-radius: 12px; padding: 14px 16px; background: var(--surface); }
.f2-did .cd.a { border-color: #2f5f93; }
.f2-did .cd.b { border-color: #8f3a3d; }
.f2-did .cd.s .v { font-size: 22px; }
.f2-did .lb { font-size: 13px; color: var(--ink-2); line-height: 1.5; min-height: 40px; }
.f2-did .v { font-size: 30px; font-weight: 300; color: var(--title); font-variant-numeric: tabular-nums; margin: 6px 0 2px; }
.f2-did .v .st { color: #ffd24d; font-size: 22px; margin-left: 6px; }
.f2-did .ci { font-size: 12.5px; color: var(--muted); font-variant-numeric: tabular-nums; }
.f2-did .br { height: 6px; border-radius: 3px; background: #121a26; margin-top: 10px; overflow: hidden; }
.f2-did .br i { display: block; height: 100%; border-radius: 3px; }
.f2-did .gp { grid-column: 1 / -1; font-size: 12.5px; color: var(--muted); margin: 2px 0 -4px; }
@media (max-width: 640px) { .f2-did { grid-template-columns: 1fr; } }
</style>""")

JS = r"""
(function () {
const R = __R__;
const NS = 'http://www.w3.org/2000/svg';
function mk(p, n, a, txt) { const e = document.createElementNS(NS, n); for (const k in a) if (a[k] != null) e.setAttribute(k, a[k]); p.appendChild(e); if (txt != null) e.textContent = txt; return e; }
const MUT = '#7c8798', GRID = '#1b2331', INK2 = '#a9b3c2', BLUE = '#5aa9ff', LBLUE = '#9cc8ff', RED = '#ff5a5f', LRED = '#ff8a8e', GOLD = '#ffd24d';
function tog(id, opts, init, cb) {
  const host = document.getElementById(id); host.innerHTML = '';
  const bs = opts.map(o => { const b = document.createElement('button'); b.type = 'button'; b.textContent = o[1]; b.onclick = () => { set(o[0]); cb(o[0]); }; host.appendChild(b); return [o[0], b]; });
  function set(v) { bs.forEach(x => x[1].setAttribute('aria-pressed', String(x[0] === v))); }
  set(init);
}
function nice(lo, hi, n) {
  const span = hi - lo, raw = span / n, p = Math.pow(10, Math.floor(Math.log10(raw))), m = raw / p, st = (m < 1.5 ? 1 : m < 3.5 ? 2 : m < 7.5 ? 5 : 10) * p;
  const out = []; for (let v = Math.ceil(lo / st - 1e-9) * st; v <= hi + 1e-9; v += st) out.push(Math.abs(v) < st * 1e-6 ? 0 : +v.toFixed(10));
  return out;
}
const fmt = (v, d) => (v >= 0 ? '+' : '\u2212') + Math.abs(v).toFixed(d);
const fnum = v => (Math.abs(v) >= 1000 ? Math.round(v).toLocaleString('en-US') : String(+v.toFixed(3)));
const pstr = p => p == null ? '' : p < 0.001 ? 'p<0.001' : 'p=' + p.toFixed(3);
function setNote(id, parts) { document.getElementById(id).innerHTML = parts.join('<br>'); }
function plotBase(s, L, T, pw, ph, lo, hi, x0, x1, yfmt) {
  s.innerHTML = '';
  const X = t => L + (t - x0) / (x1 - x0) * pw, Y = v => T + (hi - v) / (hi - lo) * ph;
  for (const v of nice(lo, hi, 6)) {
    mk(s, 'line', { x1: L, x2: L + pw, y1: Y(v), y2: Y(v), stroke: GRID });
    mk(s, 'text', { x: L - 10, y: Y(v) + 4.5, fill: MUT, 'font-size': 13, 'text-anchor': 'end' }, yfmt ? yfmt(v) : fnum(v));
  }
  return { X: X, Y: Y };
}
const shortName = a => (a.length ? a[0].replace(/^.*\(([^)]+)\)[^(]*$/, '$1') : '');

// ---------- 핵심 서사 ----------
(function () {
  const ul = document.getElementById('f2-lead'); R.sum.lead.forEach(t => { const li = document.createElement('li'); li.textContent = t; ul.appendChild(li); });
})();

// ================= 그림 2-1 =================
(function () {
  const st = { m: 'A', s: 'pacific', l: 'lag0', p: 'all' }, svg = document.getElementById('f21');
  const W = 1116, H = 520, L = 82, Rr = 28, T = 58, B = 52, pw = W - L - Rr, ph = H - T - B;
  function draw() {
    const f = R.f1[st.l][st.s][st.p], ys = f.years, A = st.m === 'A', op = f.opens, pf = f.plan_from;
    const vals = ys.map((t, i) => A ? f.A[i].res : f.B[i].gap);
    let lo = Math.min(0, ...vals), hi = Math.max(0, ...vals); const pad = (hi - lo) * 0.08; lo -= pad; hi += pad;
    const x0 = 1999.5, x1 = 2030.5, P = plotBase(svg, L, T, pw, ph, lo, hi, x0, x1, v => A ? (Math.abs(v) < 1e-9 ? '0' : fmt(v, 1)) : fnum(v));
    const X = P.X, Y = P.Y;
    mk(svg, 'rect', { x: L, y: Y(0), width: pw, height: T + ph - Y(0), fill: 'rgba(255,90,95,.05)' });
    // 마지막 직결 개통 이후 신규 0건 구간
    if (op.last != null && op.n_after_last === 0 && pf - 1 > op.last) {
      mk(svg, 'rect', { x: X(op.last + 0.5), y: T, width: X(pf - 0.5) - X(op.last + 0.5), height: ph, fill: 'rgba(156,200,255,.07)' });
      mk(svg, 'text', { x: (X(op.last + 0.5) + X(pf - 0.5)) / 2, y: T + ph - 34, fill: LBLUE, 'font-size': 14, 'text-anchor': 'middle' }, '신규 직결 개통 0건');
    }
    mk(svg, 'rect', { x: X(pf - 0.5), y: T, width: X(x1) - X(pf - 0.5), height: ph, fill: 'rgba(255,255,255,.05)' });
    mk(svg, 'text', { x: X(pf - 0.5) + 8, y: T + 16, fill: MUT, 'font-size': 13 }, '계획 구간');
    mk(svg, 'text', { x: L + 8, y: T + 16, fill: MUT, 'font-size': 13 }, '개통 구간');
    for (let t = 2000; t <= 2030; t += 5) mk(svg, 'text', { x: X(t), y: T + ph + 24, fill: MUT, 'font-size': 14, 'text-anchor': 'middle' }, t);
    for (let t = 2000; t <= 2030; t++) mk(svg, 'line', { x1: X(t), x2: X(t), y1: T + ph, y2: T + ph + (t % 5 ? 4 : 8), stroke: '#33425f' });
    mk(svg, 'rect', { x: X(2016.5), y: T, width: X(2018.5) - X(2016.5), height: ph, fill: 'rgba(231,236,243,.09)' });
    mk(svg, 'line', { x1: X(2013), x2: X(2013), y1: T, y2: T + ph, stroke: '#e7ecf3', 'stroke-dasharray': '3 5', opacity: .55 });
    mk(svg, 'text', { x: X(2013) - 6, y: T + ph - 10, fill: INK2, 'font-size': 13, 'text-anchor': 'end' }, '2013 스노든');
    mk(svg, 'text', { x: X(2017.5), y: T + ph - 10, fill: INK2, 'font-size': 13, 'text-anchor': 'middle' }, '2017~18 무역전쟁');
    mk(svg, 'line', { x1: X(2019.5), x2: X(2019.5), y1: T, y2: T + ph, stroke: '#a9b3c2', 'stroke-dasharray': '1 4', opacity: .6 });
    mk(svg, 'text', { x: X(2019.5) - 6, y: T + 36, fill: INK2, 'font-size': 12.5, 'text-anchor': 'end' }, '2019 Pike(2022) 관측 종료');
    mk(svg, 'line', { x1: L, x2: L + pw, y1: Y(0), y2: Y(0), stroke: '#e7ecf3', 'stroke-width': 1.4, opacity: .75 });
    mk(svg, 'text', { x: L + pw + 4, y: Y(0) + 4, fill: INK2, 'font-size': 12 }, '0');
    mk(svg, 'text', { x: L, y: T - 28, fill: INK2, 'font-size': 13.5 }, A ? '잔차 = ln(1+실제 용량) \u2212 회귀 예측 (0 아래 = 같은 해 평균 쌍보다 용량이 적음)' : '용량지수 \u2212 수요지수(2010=100)');
    const pts = ys.map((t, i) => [X(t), Y(vals[i]), t, i]);
    const real = pts.filter(p => p[2] < pf), plan = pts.filter(p => p[2] >= pf - 1);
    if (real.length > 1) mk(svg, 'polyline', { points: real.map(p => p[0] + ',' + p[1]).join(' '), fill: 'none', stroke: '#c9d4e6', 'stroke-width': 2 });
    if (plan.length > 1) mk(svg, 'polyline', { points: plan.map(p => p[0] + ',' + p[1]).join(' '), fill: 'none', stroke: '#c9d4e6', 'stroke-width': 2, 'stroke-dasharray': '5 5' });
    // 계획 구간에서 0 아래로 내려간 부분을 굵은 붉은 선으로 강조
    const negPlan = plan.filter(p => vals[p[3]] < 0 && p[2] >= pf);
    if (negPlan.length) {
      const seg = plan.filter(p => p[2] >= negPlan[0][2] - 1); mk(svg, 'polyline', { points: seg.map(p => p[0] + ',' + p[1]).join(' '), fill: 'none', stroke: RED, 'stroke-width': 3.6, opacity: .9 });
      const mid = negPlan[Math.floor(negPlan.length / 2)];
      mk(svg, 'text', { x: L + pw - 6, y: Y(Math.min(...negPlan.map(p => vals[p[3]]))) + 26, fill: LRED, 'font-size': 14, 'font-weight': 600, 'text-anchor': 'end' }, '계획 반영 시 ' + negPlan[0][2] + '~' + negPlan[negPlan.length - 1][2] + ' 0 아래');
    }
    for (const p of pts) {
      const v = vals[p[3]], isPlan = p[2] >= pf, c = v < 0 ? RED : LBLUE;
      const d = mk(svg, 'circle', { cx: p[0], cy: p[1], r: 4.6, fill: isPlan ? '#05070a' : c, stroke: c, 'stroke-width': 1.6 });
      const a = f.A[p[3]], b = f.B[p[3]];
      mk(d, 'title', {}, p[2] + '년' + (isPlan ? '(계획)' : '') + ': ' + (A ? '잔차 ' + fmt(a.res, 2) + ' (실제 ' + a.act.toFixed(2) + ', 예측 ' + a.pred.toFixed(2) + ')' : '격차 ' + (b.gap == null ? '-' : fmt(b.gap, 0)) + ' (용량지수 ' + b.cap + ', 수요지수 ' + b.dem + ')') + ', 누적 용량 ' + fnum(f.cap[p[3]]) + ' ' + f.unit);
    }
    // 마지막 직결 개통 주석: 점에서 위로 선을 긋고 그 위에 글을 둔다
    if (op.last != null) {
      const i = ys.indexOf(op.last), px = X(op.last), py = Y(vals[i]), ty = Math.max(T + 70, py - 78);
      mk(svg, 'circle', { cx: px, cy: py, r: 9, fill: 'none', stroke: GOLD, 'stroke-width': 1.8 });
      mk(svg, 'line', { x1: px, x2: px, y1: py - 10, y2: ty + 8, stroke: GOLD, opacity: .7 });
      const lx = Math.min(px - 6, L + pw - 230), nm = shortName(op.last_names);
      mk(svg, 'text', { x: lx, y: ty - 8, fill: GOLD, 'font-size': 13.5, 'font-weight': 600 }, op.last + ' 마지막 직결 개통' + (nm ? ' (' + nm + ')' : ''));
      mk(svg, 'text', { x: lx, y: ty + 12, fill: GOLD, 'font-size': 12.5 }, '기존 계획분');
    }
    const sm = R.sum.f1[st.l][st.s][st.p];
    document.getElementById('f21-sum').textContent = sm[st.m];
    const pac = st.s === 'pacific', ever = st.p === 'ever';
    setNote('f21-note', [
      '표본: ' + (pac ? '태평양 12개국, 설계 용량이 있는 케이블 ' + f.n_cables + '건(용량 = 누적 설계용량 Gbps, 상한)' : '전 세계 145개국, 국제 케이블 ' + f.n_cables + '건(건수, 용량 자료 없음)') + ', 미중 제외 ' + f.n_dyads.toLocaleString('en-US') + '쌍' + (ever ? '(2030년까지 한 번이라도 연결되는 쌍만)' : '(연결 경험 없는 쌍 포함)') + '.',
      '수요 대리변수: 두 나라 명목 GDP의 곱(IMF, 2025년 이후 일부와 2026년 이후는 추정과 전망). 쌍별 실측 통화량은 2013년 이후, 교역은 저장소에 없어 쓰지 못했다.',
      A ? '방식 A: 연도 고정효과를 둔 ln(1+용량) ~ ln(GDP곱) + ln(수도 간 거리) 회귀를 미중 쌍을 뺀 모든 쌍으로 적합(GDP 계수 ' + f.slope.toFixed(2) + ', 거리 계수 ' + f.b_dist.toFixed(2) + ', 쌍-연도 ' + f.n.toLocaleString('en-US') + '). R\u00B2 ' + f.r2.toFixed(3) + '(거리 통제 전 ' + f.r2_nodist.toFixed(3) + '). 미중 거리 ' + op.dist_km.toLocaleString('en-US') + 'km. 쌍 대부분이 0이라 "연결 경험 쌍" 토글로 비연결 쌍의 영향을 확인한다.' : '방식 B: 2010년 값을 100으로 둔 미중 쌍의 용량지수와 GDP곱 지수의 차이. 단위가 다른 두 지수의 차이이므로 방향만 읽는다.',
      '2019 점선: 선행연구 Pike(2022)가 쓴 연도별 네트워크 관측의 마지막 해. 이 선 이후 신규 개통 0건은 이 시드(태평양 12개국, 2000년 이후 개통분)의 결과다.',
      '시차: ' + (st.l === 'lag0' ? 'RFS(개통 연도) 그대로. 기획에서 개통까지 약 3년이 걸리므로 결정 시점은 이보다 앞선다.' : 'RFS-3년 보정(요청 지정 가정): 개통 연도에서 3년을 앞당긴 해를 결정 시점으로 본다. 계획 구간은 ' + pf + '년부터.') + ' 2027년 이후 개통은 계획 케이블(미중 직결 계획 ' + op.n_plan + '건).'
    ]);
  }
  tog('f21-m', [['A', 'A 잔차'], ['B', 'B 표준화 격차']], 'A', v => { st.m = v; draw(); });
  tog('f21-s', [['pacific', '태평양(용량)'], ['global', '전 세계(건수)']], 'pacific', v => { st.s = v; draw(); });
  tog('f21-p', [['all', '전체 쌍'], ['ever', '연결 경험 쌍']], 'all', v => { st.p = v; draw(); });
  tog('f21-l', [['lag0', 'RFS 원본'], ['lag3', 'RFS-3년 보정']], 'lag0', v => { st.l = v; draw(); });
  draw();
})();

// ================= 그림 2-2 =================
(function () {
  const st = { s: 'pacific', dv: 'ind', l: 'lag0', v: 'gdp' }, svg = document.getElementById('f22');
  const W = 1116, H = 572, L = 82, Rr = 28, T = 62, pw = W - L - Rr, ph = 330, bh = 70, by0 = T + ph + 80;
  const LAB = { gdp: 'GDP 곱 계수', int: 'GDP \u00D7 지정학적 거리 계수', riv: 'GDP \u00D7 경쟁 쌍 계수' };
  function draw() {
    const f = R.f2[st.s][st.l][st.dv], ind = st.dv === 'ind', k = ind ? 100 : 1, v = st.v;
    const ser = v === 'gdp' ? f.series : v === 'int' ? f.int.series : f.rival.series, base = f.series;
    let lo = Math.min(0, ...ser.map(o => o.lo * k)), hi = Math.max(0, ...ser.map(o => o.hi * k)); const pad = (hi - lo) * 0.08; lo -= pad; hi += pad;
    const e0 = base[0].end, e1 = base[base.length - 1].end, x0 = e0 - 0.8, x1 = e1 + 0.8;
    const P = plotBase(svg, L, T, pw, ph, lo, hi, x0, x1, fnum);
    const X = P.X, Y = P.Y, bw = pw / (x1 - x0) * 0.8;
    for (const o of ser) { const hot = v === 'gdp' ? !o.star : o.neg; if (hot) mk(svg, 'rect', { x: X(o.end) - bw / 2 - 1, y: T, width: bw + 2, height: ph, fill: 'rgba(255,90,95,.12)' }); }
    mk(svg, 'line', { x1: L, x2: L + pw, y1: Y(0), y2: Y(0), stroke: '#e7ecf3', 'stroke-width': 1.4, opacity: .75 });
    const ytxt = { gdp: ind ? 'GDP 곱 계수 \u00D7100 (ln GDP곱이 1 오를 때 신규 직결 확률 변화, %p)' : 'GDP 곱 계수 (ln GDP곱이 1 오를 때 ln(1+신규 Gbps) 변화)',
      int: (ind ? '상호작용 계수 \u00D7100' : '상호작용 계수') + ' (UNGA 이상점 거리가 1 표준편차 클 때 GDP 계수의 변화)', riv: (ind ? '상호작용 계수 \u00D7100' : '상호작용 계수') + ' (경쟁 쌍일 때 GDP 계수의 차이)' };
    mk(svg, 'text', { x: L, y: T - 36, fill: INK2, 'font-size': 13.5 }, ytxt[v]);
    mk(svg, 'polygon', { points: ser.map(o => X(o.end) + ',' + Y(o.hi * k)).concat(ser.slice().reverse().map(o => X(o.end) + ',' + Y(o.lo * k))).join(' '), fill: 'rgba(156,200,255,.12)', stroke: 'none' });
    mk(svg, 'polyline', { points: ser.map(o => X(o.end) + ',' + Y(o.b * k)).join(' '), fill: 'none', stroke: '#6f7f99', 'stroke-width': 1.3 });
    for (const o of ser) {
      const neg = o.star && o.b < 0, c = !o.star ? MUT : neg ? RED : GOLD, x = X(o.end);
      mk(svg, 'line', { x1: x, x2: x, y1: Y(o.hi * k), y2: Y(o.lo * k), stroke: c, 'stroke-width': 1.6, opacity: .85 });
      let d;
      if (o.star) d = mk(svg, 'text', { x: x, y: Y(o.b * k) + 6, fill: c, 'font-size': 17, 'text-anchor': 'middle' }, '\u2605');
      else d = mk(svg, 'circle', { cx: x, cy: Y(o.b * k), r: 4.6, fill: '#05070a', stroke: MUT, 'stroke-width': 1.6 });
      mk(d, 'title', {}, (o.end - 4) + '~' + o.end + ': 계수 ' + (o.b * k).toFixed(3) + ', 95% CI [' + (o.lo * k).toFixed(3) + ', ' + (o.hi * k).toFixed(3) + '], ' + pstr(o.p) + (o.star ? (neg ? ' \u2605 음(\u2212)' : ' \u2605 양(+)') : '') + ', 쌍-연도 ' + o.n.toLocaleString('en-US'));
    }
    const yb = T + ph;
    for (let t = Math.ceil(e0 / 2) * 2; t <= e1; t += 2) mk(svg, 'text', { x: X(t), y: yb + 22, fill: MUT, 'font-size': 14, 'text-anchor': 'middle' }, t);
    mk(svg, 'text', { x: L + pw, y: yb + 46, fill: MUT, 'font-size': 12.5, 'text-anchor': 'end' }, '창 끝 연도(5년 창)');
    const mx = Math.max(...base.map(o => o.ev));
    mk(svg, 'text', { x: L, y: by0 - 6, fill: INK2, 'font-size': 13 }, '창 안의 신규 직결 쌍-연도 수');
    for (const o of base) { const h = o.ev / mx * (bh - 14); mk(svg, 'rect', { x: X(o.end) - bw / 2, y: by0 + bh - h, width: bw, height: h, fill: 'rgba(124,135,152,.55)' }); if (st.s === 'pacific') mk(svg, 'text', { x: X(o.end), y: by0 + bh - h - 4, fill: MUT, 'font-size': 11, 'text-anchor': 'middle' }, o.ev); }
    const lg = v === 'gdp' ? [['\u2605 p<0.05', GOLD], ['\u25CB p\u22650.05(붉은 띠)', MUT]] : [['\u2605 음(\u2212) p<0.05(붉은 띠)', RED], ['\u2605 양(+) p<0.05', GOLD], ['\u25CB 비유의', MUT]];
    let lx = W - Rr; for (const g of lg) { mk(svg, 'text', { x: lx, y: T - 14, fill: g[1], 'font-size': 13.5, 'text-anchor': 'end' }, g[0]); lx -= g[0].length * 12 + 14; }
    document.getElementById('f22-sum').textContent = R.sum.f2[st.s][st.l][st.dv][v];
    const pac = st.s === 'pacific', ipn = f.int.no_ip.length ? ' UNGA 이상점이 없는 ' + f.int.no_ip.join(', ') + ' 쌍은 상호작용 모형에서 빠진다.' : '';
    setNote('f22-note', [
      '표본: ' + (pac ? '태평양 12개국' : '전 세계 ' + f.nodes + '개국(GDP 있는 주권국)') + ' ' + f.dyads.toLocaleString('en-US') + '쌍, 케이블 ' + f.cables + '건' + (pac ? '(2000년 이후 개통분만 담긴 시드)' : '(TeleGeography, 운영 중이거나 계획된 케이블만, 퇴역분 없음)') + '.',
      '기본 모형(GDP 단독, 기준선): 쌍-연도 선형확률모형. 종속변수 = ' + (ind ? '그해 새 직결 연결 여부(0/1)' : 'ln(1+그해 새 직결 설계용량 Gbps)') + ', 독립변수 = ln(GDP_i\u00D7GDP_j)(IMF), 통제 = ln 수도 간 거리(세계은행 좌표), 창 안 연도 더미. 쌍 군집 표준오차, 신뢰구간은 t 분포.',
      v === 'int' ? '상호작용 모형: 위 식에 지정학적 거리 z와 ln(GDP곱)\u00D7z를 더한다. 지정학적 거리 = 두 나라 UNGA 이상점(Bailey, Strezhnev, Voeten, Harvard Dataverse, CC0)의 차이 절댓값을 창 안 표준편차로 나눈 값(평균 0). 2026년은 2025년 값. 그린 계수 = 상호작용(음이면 이상점이 먼 쌍일수록 GDP가 커도 덜 잇는다).' + ipn
        : v === 'riv' ? '경쟁 쌍 더미: 한쪽이 미국 또는 미국 집단방위조약 당사국(국무부 2017-01 목록, ' + R.ally_n + '개국), 다른 쪽이 중국 또는 러시아인 쌍 ' + f.rival.n_pairs + '개. 그린 계수 = ln(GDP곱)\u00D7경쟁쌍더미(음이면 경쟁 쌍의 GDP 기울기가 더 낮다). 경쟁 쌍이 적어 창별 추정이 불안정하다.'
        : '지정학적 거리와 경쟁 쌍 상호작용은 위 토글에서 본다(대리변수 기준은 각 토글 주석).',
      '시차: ' + (st.l === 'lag0' ? 'RFS(개통 연도) 그대로.' : 'RFS-3년 보정(요청 지정 가정): 개통 연도에서 3년 앞당긴 해를 결정 시점으로 본다.') + ' 창 끝 연도 기준이며 2026년 개통까지만 쓴다.' + (pac ? '' : ' 전 세계 표본은 용량 자료가 없어 연결 여부만 쓴다.')
    ]);
  }
  const dvOpts = [['ind', '연결 여부'], ['cap', 'ln(1+신규 Gbps)']];
  tog('f22-s', [['pacific', '태평양'], ['global', '전 세계']], 'pacific', v => { st.s = v; document.getElementById('f22-dvw').style.display = v === 'pacific' ? '' : 'none'; if (v !== 'pacific') st.dv = 'ind'; else tog('f22-d', dvOpts, st.dv, d => { st.dv = d; draw(); }); draw(); });
  tog('f22-d', dvOpts, 'ind', v => { st.dv = v; draw(); });
  tog('f22-v', [['gdp', 'GDP 단독(기준선)'], ['int', 'GDP \u00D7 지정학적 거리'], ['riv', 'GDP \u00D7 경쟁 쌍']], 'gdp', v => { st.v = v; draw(); });
  tog('f22-l', [['lag0', 'RFS 원본'], ['lag3', 'RFS-3년 보정']], 'lag0', v => { st.l = v; draw(); });
  draw();
})();

// ================= 그림 2-3 =================
(function () {
  const st = { s: 'pacific', w: 'count', l: 'lag3', m: 'all' }, svg = document.getElementById('f23');
  const W = 1116, H = 480, L = 82, Rr = 28, T = 58, B = 46, pw = W - L - Rr, ph = H - T - B;
  const MODE = { all: '동맹 구분 없음', wt: '\u00D7 비동맹 가중(동맹국 처치 0)', noally: '동맹국 제외' };
  function draw() {
    const f = R.f3[st.s][st.l][st.w][st.m], host = document.getElementById('f23-did'); host.innerHTML = '';
    if (f.empty || !f.did || !f.es) {
      svg.innerHTML = ''; mk(svg, 'text', { x: W / 2, y: H / 2, fill: MUT, 'font-size': 16, 'text-anchor': 'middle' }, '추정 가능한 표본이 부족하다(국가 ' + f.n_countries + '개, 관측 ' + f.n_rows + '건)');
      document.getElementById('f23-sum').textContent = '이 설정은 추정 가능한 표본이 부족하다.'; setNote('f23-note', ['표본: 국가 ' + f.n_countries + '개, 관측 ' + f.n_rows + '건.']); return;
    }
    const es = f.es, K = 100;
    let lo = Math.min(0, ...es.map(e => e.lo * K)), hi = Math.max(0, ...es.map(e => e.hi * K)); const pad = (hi - lo) * 0.08; lo -= pad; hi += pad;
    const x0 = Math.min(...es.map(e => e.y0)) - 0.6, x1 = Math.max(...es.map(e => e.y1)) + 0.6;
    const P = plotBase(svg, L, T, pw, ph, lo, hi, x0, x1, fnum), X = P.X, Y = P.Y;
    const tEnd = R.t_window[1] + 0.5;
    if (x0 < tEnd) { mk(svg, 'rect', { x: X(x0), y: T, width: X(tEnd) - X(x0), height: ph, fill: 'rgba(255,255,255,.05)' }); mk(svg, 'text', { x: X(x0) + 8, y: T + ph - 10, fill: MUT, 'font-size': 12.5 }, '처치 산출 구간 ' + R.t_window[0] + '~' + R.t_window[1] + ' (처치와 겹쳐 기계적 상관, 해석 제외)'); }
    mk(svg, 'rect', { x: X(2012.5), y: T, width: X(2016.5) - X(2012.5), height: ph, fill: 'rgba(90,169,255,.10)' });
    mk(svg, 'rect', { x: X(2016.5), y: T, width: Math.max(0, X(x1) - X(2016.5)), height: ph, fill: 'rgba(255,90,95,.10)' });
    mk(svg, 'text', { x: X(2012.5) + 8, y: T - 12, fill: LBLUE, 'font-size': 14, 'font-weight': 600 }, '조기 신호');
    mk(svg, 'text', { x: X(2016.5) + 8, y: T - 12, fill: LRED, 'font-size': 14, 'font-weight': 600 }, '전면 분절');
    for (const t of [2012.5, 2016.5]) mk(svg, 'line', { x1: X(t), x2: X(t), y1: T, y2: T + ph, stroke: t < 2014 ? LBLUE : LRED, 'stroke-dasharray': '4 4', opacity: .8 });
    mk(svg, 'text', { x: X(2012.5) + 8, y: T + 16, fill: INK2, 'font-size': 12.5 }, '2013 스노든');
    mk(svg, 'text', { x: X(2016.5) + 8, y: T + 16, fill: INK2, 'font-size': 12.5 }, '2017 무역전쟁');
    mk(svg, 'line', { x1: L, x2: L + pw, y1: Y(0), y2: Y(0), stroke: '#e7ecf3', 'stroke-width': 1.4, opacity: .75 });
    mk(svg, 'text', { x: L, y: T - 34, fill: INK2, 'font-size': 13.5 }, '처치 계수 (미국 연결 비중 +10%p당 비미국 노선 비중 변화, %p)');
    const col = e => e.ovl || e.y1 <= 2012 ? MUT : e.y0 >= 2017 ? RED : LBLUE;
    mk(svg, 'polyline', { points: es.filter(e => !e.ovl).map(e => X(e.y) + ',' + Y(e.b * K)).join(' '), fill: 'none', stroke: '#6f7f99', 'stroke-width': 1.2, opacity: .7 });
    for (const e of es) {
      const x = X(e.y), c = col(e), span = e.y1 > e.y0 ? (X(e.y1 + 0.5) - X(e.y0 - 0.5)) : 0, lab = e.y0 === e.y1 ? e.y0 : e.y0 + '~' + e.y1;
      if (e.base) { const d = mk(svg, 'circle', { cx: x, cy: Y(0), r: 5, fill: '#e7ecf3' }); mk(d, 'title', {}, lab + ': 기준(0)'); mk(svg, 'text', { x: x, y: Y(0) - 12, fill: INK2, 'font-size': 12.5, 'text-anchor': 'middle' }, '기준'); continue; }
      const op = e.ovl ? 0.35 : 1;
      if (span) mk(svg, 'line', { x1: x - span / 2 + 3, x2: x + span / 2 - 3, y1: Y(e.b * K), y2: Y(e.b * K), stroke: c, 'stroke-width': 2.4, opacity: op });
      mk(svg, 'line', { x1: x, x2: x, y1: Y(e.hi * K), y2: Y(e.lo * K), stroke: c, 'stroke-width': 1.7, opacity: .9 * op });
      const sig = e.p != null && e.p < 0.05;
      const d = mk(svg, 'circle', { cx: x, cy: Y(e.b * K), r: 4.8, fill: sig && !e.ovl ? c : '#05070a', stroke: c, 'stroke-width': 1.7, opacity: op });
      mk(d, 'title', {}, lab + ': ' + fmt(e.b * K, 1) + '%p, 95% CI [' + (e.lo * K).toFixed(1) + ', ' + (e.hi * K).toFixed(1) + '], ' + pstr(e.p) + ', 관측 ' + e.n + (e.ovl ? ' (처치 산출 구간)' : ''));
    }
    es.forEach(e => mk(svg, 'text', { x: X(e.y), y: T + ph + 22, fill: MUT, 'font-size': 13, 'text-anchor': 'middle' }, e.y0 === e.y1 ? e.y0 : String(e.y0).slice(2) + '~' + String(e.y1).slice(2)));
    document.getElementById('f23-sum').textContent = R.sum.f3[st.s][st.l][st.w][st.m];
    const did = f.did, K1 = 100;
    const card = (cls, label, o, extra) => {
      if (!o) return; const sig = o.p != null && o.p < 0.05, cd = document.createElement('div'); cd.className = 'cd ' + cls + (extra || '');
      cd.innerHTML = '<div class="lb"></div><div class="v"></div><div class="ci"></div><div class="br"><i></i></div>';
      cd.children[0].textContent = label; cd.children[1].textContent = fmt(o.b * K1, 1) + '%p';
      if (sig) { const s = document.createElement('span'); s.className = 'st'; s.textContent = '\u2605'; cd.children[1].appendChild(s); }
      cd.children[2].textContent = '95% CI [' + (o.lo * K1).toFixed(1) + ', ' + (o.hi * K1).toFixed(1) + '], ' + pstr(o.p);
      const bar = cd.children[3].firstChild; bar.style.width = Math.min(100, Math.abs(o.b * K1) / 12 * 100) + '%'; bar.style.background = cls === 'a' ? BLUE : RED; bar.style.opacity = sig ? 1 : .35; host.appendChild(cd);
    };
    card('a', '2013~16 조기 신호 (2017+와 한 모형에서 분리)', did.joint[0]); card('b', '2017+ 전면 분절 (같은 모형)', did.joint[1]);
    const g = document.createElement('div'); g.className = 'gp'; g.textContent = '참고: 단일 기점만 넣은 모형(각각 따로 추정)'; host.appendChild(g);
    card('a', 'Post \u2265 2013', did.post13[0], ' s'); card('b', 'Post \u2265 2017', did.post17[0], ' s');
    const pac = st.s === 'pacific';
    setNote('f23-note', [
      '표본: 미국 제외 ' + (pac ? '태평양 ' : '전 세계 ') + f.n_countries + '개국(처치 산출 가능 ' + f.n_T + '개국), 국가-연도 ' + f.n_rows + '건(새 케이블이 있는 해만). DiD는 처치 산출 구간 이후(2009~) ' + f.n_rows_did + '건으로 추정. 군집(국가) 수가 작아 p값은 거칠다. 계수 막대의 길이 상한은 12%p.',
      '처치 강도 T: 개통(결정) 연도 ' + R.t_window[0] + '~' + R.t_window[1] + '년 케이블 가운데 미국에 닿는 비중(' + (st.w === 'cap' ? '설계 용량 기준' : '건수 기준') + ', 그 구간 케이블 ' + R.min_cables_T + '건 이상 국가만, 중앙값 ' + (f.T_median * 100).toFixed(0) + '%). 실측 대미 트래픽이 없어 쓴 대리변수. 기준 구간(2011~12)보다 앞서 고정해 T와 기준값이 같은 해에서 나오는 기계적 내생성을 없앴다.',
      '동맹 구분: ' + MODE[st.m] + (st.m === 'all' ? '' : '. 동맹국 = 미국 집단방위조약 당사국(국무부 2017-01 목록, ' + R.ally_n + '개국; 태평양은 일본, 한국, 필리핀, 태국, 호주). 처치 표본에 든 동맹국 ' + (st.m === 'noally' ? '0개(제외)' : f.ally_in.length + '개(' + f.ally_in.join(', ') + ')')) + '.',
      '종속변수 = 그해 신규 케이블 중 미국에 닿지 않는 비중(평균 ' + (f.mean_pre * 100).toFixed(0) + '% 2013년 이전, ' + (f.mean_post * 100).toFixed(0) + '% 이후). 국가 고정효과와 연도 고정효과, 국가 군집 표준오차, 표본이 작아 2년 구간(기준 구간 2011~12 = 0, 점은 구간 중앙). 이 구간에 신규 케이블이 없으면 가장 가까운 이전 구간이 기준(점 \'기준\' 위치). 흐린 점은 처치 산출 구간.',
      '시차: ' + (st.l === 'lag0' ? 'RFS(개통 연도) 그대로.' : 'RFS-3년 보정(요청 지정 가정, 이 그림의 기본 뷰): 개통 연도에서 3년 앞당긴 해를 결정 시점으로 본다. 처치 산출 구간도 같은 기준.')
    ]);
  }
  const wOpts = [['count', '처치: 건수 비중'], ['cap', '처치: 용량 비중']];
  tog('f23-s', [['pacific', '태평양'], ['global', '전 세계']], 'pacific', v => { st.s = v; if (v !== 'pacific') st.w = 'count'; document.getElementById('f23-ww').style.display = v === 'pacific' ? '' : 'none'; tog('f23-w', wOpts, st.w, d => { st.w = d; draw(); }); draw(); });
  tog('f23-w', wOpts, 'count', v => { st.w = v; draw(); });
  tog('f23-m', [['all', '동맹 구분 없음'], ['wt', '\u00D7 비동맹 가중'], ['noally', '동맹국 제외']], 'all', v => { st.m = v; draw(); });
  tog('f23-l', [['lag3', 'RFS-3년 보정'], ['lag0', 'RFS 원본']], 'lag3', v => { st.l = v; draw(); });
  draw();
})();
})();
"""


def _panel(title: str, inner: str) -> str:
    return subsea_figs._panel(title, inner)


def build(out: Path) -> list[dict]:
    if not RESULT.is_file():
        return []
    R = json.loads(RESULT.read_text(encoding="utf-8"))
    (out / "subsea_figs2.json").write_text(json.dumps(R, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    script = JS.replace("__R__", json.dumps(R, ensure_ascii=False, separators=(",", ":")))
    lead = '<ul class="f2-lead" id="f2-lead"></ul><p class="sf-note">세 줄은 아래 세 그림의 계산 결과에서 만든 문장이다. 설정을 바꾸면 그림별 한 줄 요약이 바뀐다.</p>'
    f21 = ('<p class="f2-sum" id="f21-sum"></p>'
           '<div class="f2-bar"><div class="f2-tg" id="f21-m"></div><div class="f2-tg" id="f21-s"></div><div class="f2-tg" id="f21-p"></div><div class="f2-tg" id="f21-l"></div></div>'
           '<div class="f2-fig"><svg id="f21" viewBox="0 0 1116 520" role="img" aria-label="미국 중국 직결 용량과 수요의 격차"></svg></div>'
           '<p class="sf-note" id="f21-note"></p>')
    f22 = ('<p class="f2-sum" id="f22-sum"></p>'
           '<div class="f2-bar"><div class="f2-tg" id="f22-s"></div><span id="f22-dvw"><div class="f2-tg" id="f22-d"></div></span><div class="f2-tg" id="f22-v"></div><div class="f2-tg" id="f22-l"></div></div>'
           '<div class="f2-fig"><svg id="f22" viewBox="0 0 1116 572" role="img" aria-label="GDP 계수와 95% 신뢰구간"></svg></div>'
           '<p class="sf-note" id="f22-note"></p>')
    f23 = ('<p class="f2-sum" id="f23-sum"></p>'
           '<div class="f2-bar"><div class="f2-tg" id="f23-s"></div><span id="f23-ww"><div class="f2-tg" id="f23-w"></div></span><div class="f2-tg" id="f23-m"></div><div class="f2-tg" id="f23-l"></div></div>'
           '<div class="f2-fig"><svg id="f23" viewBox="0 0 1116 480" role="img" aria-label="이벤트 스터디"></svg></div>'
           '<div class="f2-did" id="f23-did"></div>'
           '<p class="sf-note" id="f23-note"></p>')
    srcs = ('<div class="sf-src">'
            '<p><span class="sf-n">케이블</span><a href="https://www.submarinecablemap.com/" target="_blank" rel="noopener">TeleGeography Submarine Cable Map, API v3 cable/all(2026-12-21 수집, CC BY-NC-SA 3.0). 착지국은 주권국으로 묶음(괌, 북마리아나, 미령 사모아, 미령 버진아일랜드는 미국, 홍콩은 중국)</a></p>'
            '<p><span class="sf-n">용량</span>패널 3 태평양 망의 케이블별 설계 용량(Tbps, 상한). 2000년 이후 개통분 79건 중 71건에 용량 있음</p>'
            '<p><span class="sf-n">GDP</span><a href="https://www.imf.org/external/datamapper/NGDPD@WEO" target="_blank" rel="noopener">IMF DataMapper, NGDPD(명목 GDP, 십억 달러, WEO), 2026-12-21 수집. 추정과 전망 포함</a></p>'
            '<p><span class="sf-n">거리</span><a href="https://api.worldbank.org/v2/country?format=json&amp;per_page=400" target="_blank" rel="noopener">World Bank API v2, 수도 위도와 경도(대만은 타이베이 좌표 직접 입력)</a></p>'
            '<p><span class="sf-n">이상점</span><a href="https://doi.org/10.7910/DVN/LEJUQZ" target="_blank" rel="noopener">Bailey, Strezhnev, Voeten, UN General Assembly Ideal Points, Harvard Dataverse(CC0), IdealPointFP, 2025년까지. 대만은 없음</a></p>'
            '<p><span class="sf-n">동맹</span><a href="http://www.state.gov/s/l/treaty/collectivedefense" target="_blank" rel="noopener">U.S. Department of State, U.S. Collective Defense Arrangements(2017-01-20 판): 북대서양조약, ANZUS, 필리핀, SEATO, 일본, 한국, 리오조약 당사국. 시점은 이 목록으로 고정</a></p>'
            '<p><span class="sf-n">계산</span>subsea_figs2_prep.py(표준 라이브러리만 사용)가 위 자료로 회귀와 잔차를 계산해 data/seed/subsea_figs2_result_20261221.json 을 만든다. 화면은 그 JSON 만 그린다</p>'
            '</div>')
    body = (_panel("시장 논리가 지배하는 세계에서 미중 쌍만의 선택적 안보화와 2단계 분절", lead)
            + _panel("미국과 중국 직결 해저케이블 용량의 수요 대비 이탈(2000~2030년)", f21)
            + _panel("경제 규모와 지정학적 거리에 따른 국가쌍 케이블 연결(5년 창)", f22)
            + _panel("미국 의존도별 비미국 우회 노선 비중: 2013~16년 조기 신호와 2017년 이후 전면 분절", f23)
            + _panel("출처", srcs)
            + "<script>" + script + "</script>")
    print(f"[subsea_figs2] 그림 2-1 2표본x2쌍, 그림 2-2 {len(R['f2'])}표본, 그림 2-3 {len(R['f3'])}표본")
    return [{"file": "subsea_figs2.html", "panel": "3", "title": "해저케이블 그림 2 · SKL", "hero": subsea_site.hero("subsea_figs2.html", TITLE, TAGS),
             "head": "\n" + STYLE, "body": body, "current": "subsea_figs2.html", "asof": R["as_of"]}]
