"""해저케이블 그림 2(틀은 publish_site.page()). 패널 3 Subsea Cables 의 네 번째 쪽 subsea_figs2.html.

- 그림 2-1: 미국-중국 쌍의 용량 대 수요 격차(2000~2030년). 방식 A 잔차(연도 고정효과 회귀), 방식 B 표준화 격차(2010=100).
- 그림 2-2: 국가쌍 신규 케이블 연결을 ln(GDP_i x GDP_j)에 회귀한 계수와 95% 신뢰구간(5년 창), 유의(p<0.05) 대 비유의.
- 그림 2-3: 미국 제외 국가-연도 패널의 이벤트 스터디와 DiD(2013 대 2017). 처치 = 2012년까지의 미국 연결 비중.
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
.f2-bar { display: flex; flex-wrap: wrap; gap: 10px 26px; align-items: center; margin: 4px 0 14px; }
.f2-tg { display: inline-flex; border: 1px solid var(--line-strong); border-radius: 999px; overflow: hidden; }
.f2-tg button { background: transparent; border: 0; color: var(--ink-2); font: inherit; font-size: 13px; padding: 6px 15px; cursor: pointer; white-space: nowrap; }
.f2-tg button + button { border-left: 1px solid var(--line-strong); }
.f2-tg button[aria-pressed=true] { background: #15202f; color: var(--title); }
.f2-tg button:hover { color: var(--title); }
.f2-sum { margin: 0 0 12px; font-size: 16px; line-height: 1.65; color: var(--title); }
.f2-fig svg { display: block; width: 100%; height: auto; }
.f2-fig svg text { font-family: var(--font); }
.f2-did { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; margin-top: 16px; }
.f2-did .cd { border: 1px solid var(--line-strong); border-radius: 12px; padding: 14px 16px; background: var(--surface); }
.f2-did .cd.a { border-color: #2f5f93; }
.f2-did .cd.b { border-color: #8f3a3d; }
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
const MUT = '#7c8798', GRID = '#1b2331', INK2 = '#a9b3c2', TITLE = '#f5f8fc', BLUE = '#5aa9ff', LBLUE = '#9cc8ff', RED = '#ff5a5f', GOLD = '#ffd24d';
function tog(id, opts, init, cb) {
  const host = document.getElementById(id); host.innerHTML = '';
  const bs = opts.map(o => { const b = document.createElement('button'); b.type = 'button'; b.textContent = o[1]; b.onclick = () => { set(o[0]); cb(o[0]); }; host.appendChild(b); return [o[0], b]; });
  function set(v) { bs.forEach(x => x[1].setAttribute('aria-pressed', String(x[0] === v))); }
  set(init);
}
function nice(lo, hi, n) {
  const span = hi - lo, raw = span / n, p = Math.pow(10, Math.floor(Math.log10(raw))), m = raw / p, st = (m < 1.5 ? 1 : m < 3.5 ? 2 : m < 7.5 ? 5 : 10) * p;
  const out = []; for (let v = Math.ceil(lo / st - 1e-9) * st; v <= hi + 1e-9; v += st) out.push(Math.abs(v) < st * 1e-6 ? 0 : v);
  return out;
}
const fmt = (v, d) => (v >= 0 ? '+' : '\u2212') + Math.abs(v).toFixed(d);
const fnum = v => (Math.abs(v) >= 1000 ? Math.round(v).toLocaleString('en-US') : String(+v.toFixed(2)));
const pstr = p => p == null ? '' : p < 0.001 ? 'p<0.001' : 'p=' + p.toFixed(3);
function setNote(id, parts) { document.getElementById(id).innerHTML = parts.join('<br>'); }
function plotBase(s, W, H, L, T, pw, ph, lo, hi, x0, x1, opt) {
  s.innerHTML = '';
  const X = t => L + (t - x0) / (x1 - x0) * pw, Y = v => T + (hi - v) / (hi - lo) * ph;
  for (const v of nice(lo, hi, 6)) {
    mk(s, 'line', { x1: L, x2: L + pw, y1: Y(v), y2: Y(v), stroke: GRID });
    mk(s, 'text', { x: L - 10, y: Y(v) + 4.5, fill: MUT, 'font-size': 13, 'text-anchor': 'end' }, opt.yfmt ? opt.yfmt(v) : fnum(v));
  }
  return { X: X, Y: Y };
}

// ================= 그림 2-1 =================
(function () {
  const st = { m: 'A', s: 'pacific', l: 'lag0' }, svg = document.getElementById('f21');
  const W = 1116, H = 500, L = 82, Rr = 28, T = 40, B = 52, pw = W - L - Rr, ph = H - T - B;
  function draw() {
    const f = R.f1[st.l][st.s], ys = f.years, A = st.m === 'A';
    const vals = ys.map((t, i) => A ? f.A[i].res : f.B[i].gap);
    let lo = Math.min(0, ...vals), hi = Math.max(0, ...vals); const pad = (hi - lo) * 0.08; lo -= pad; hi += pad;
    const x0 = 1999.5, x1 = 2030.5, P = plotBase(svg, W, H, L, T, pw, ph, lo, hi, x0, x1, { yfmt: v => A ? fmt(v, 1).replace('+0.0', '0').replace('\u22120.0', '0') : fnum(v) });
    const X = P.X, Y = P.Y, pf = f.plan_from;
    mk(svg, 'rect', { x: L, y: Y(0), width: pw, height: T + ph - Y(0), fill: 'rgba(255,90,95,.05)' });
    mk(svg, 'rect', { x: X(pf - 0.5), y: T, width: X(x1) - X(pf - 0.5), height: ph, fill: 'rgba(255,255,255,.04)' });
    mk(svg, 'text', { x: X(pf - 0.5) + 8, y: T + 16, fill: MUT, 'font-size': 13 }, '계획 구간');
    mk(svg, 'text', { x: L + 8, y: T + 16, fill: MUT, 'font-size': 13 }, '개통 구간');
    for (let t = 2000; t <= 2030; t += 5) { mk(svg, 'text', { x: X(t), y: T + ph + 24, fill: MUT, 'font-size': 14, 'text-anchor': 'middle' }, t); }
    for (let t = 2000; t <= 2030; t++) mk(svg, 'line', { x1: X(t), x2: X(t), y1: T + ph, y2: T + ph + (t % 5 ? 4 : 8), stroke: '#33425f' });
    mk(svg, 'rect', { x: X(2016.5), y: T, width: X(2018.5) - X(2016.5), height: ph, fill: 'rgba(231,236,243,.09)' });
    mk(svg, 'line', { x1: X(2013), x2: X(2013), y1: T, y2: T + ph, stroke: '#e7ecf3', 'stroke-dasharray': '3 5', opacity: .55 });
    mk(svg, 'text', { x: X(2013) - 6, y: T + ph - 10, fill: INK2, 'font-size': 13, 'text-anchor': 'end' }, '2013 스노든');
    mk(svg, 'text', { x: X(2017.5), y: T + ph - 10, fill: INK2, 'font-size': 13, 'text-anchor': 'middle' }, '2017~18 무역전쟁');
    mk(svg, 'line', { x1: L, x2: L + pw, y1: Y(0), y2: Y(0), stroke: '#e7ecf3', 'stroke-width': 1.4, opacity: .75 });
    mk(svg, 'text', { x: L + pw + 4, y: Y(0) + 4, fill: INK2, 'font-size': 12 }, '0');
    mk(svg, 'text', { x: L, y: T - 14, fill: INK2, 'font-size': 13.5 }, A ? '잔차 = ln(1+실제 용량) \u2212 회귀 예측' : '용량지수 \u2212 수요지수(2010=100)');
    // 선: 개통 구간 실선, 계획 구간 점선
    const pts = ys.map((t, i) => [X(t), Y(vals[i]), t, i]);
    const real = pts.filter(p => p[2] < pf), plan = pts.filter(p => p[2] >= pf - 1);
    if (real.length > 1) mk(svg, 'polyline', { points: real.map(p => p[0] + ',' + p[1]).join(' '), fill: 'none', stroke: '#c9d4e6', 'stroke-width': 2 });
    if (plan.length > 1) mk(svg, 'polyline', { points: plan.map(p => p[0] + ',' + p[1]).join(' '), fill: 'none', stroke: '#c9d4e6', 'stroke-width': 2, 'stroke-dasharray': '5 5' });
    for (const p of pts) {
      const v = vals[p[3]], isPlan = p[2] >= pf, c = v < 0 ? RED : LBLUE;
      const d = mk(svg, 'circle', { cx: p[0], cy: p[1], r: 4.6, fill: isPlan ? '#05070a' : c, stroke: c, 'stroke-width': 1.6 });
      const a = f.A[p[3]], b = f.B[p[3]];
      mk(d, 'title', {}, p[2] + '년' + (isPlan ? '(계획)' : '') + ': ' + (A ? '잔차 ' + fmt(a.res, 2) + ' (실제 ' + a.act.toFixed(2) + ', 예측 ' + a.pred.toFixed(2) + ')' : '격차 ' + (b.gap == null ? '-' : fmt(b.gap, 0)) + ' (용량지수 ' + b.cap + ', 수요지수 ' + b.dem + ')') + ', 누적 용량 ' + fnum(f.cap[p[3]]) + ' ' + f.unit);
    }
    document.getElementById('f21-sum').textContent = R.sum.f1[st.l][st.s][st.m];
    const pac = st.s === 'pacific';
    setNote('f21-note', [
      '표본: ' + (pac ? '태평양 12개국 ' + (f.n_dyads + 1) + '쌍 중 미중 제외 ' + f.n_dyads + '쌍, 설계 용량이 있는 케이블 ' + f.n_cables + '건(용량 = 누적 설계용량 Gbps, 상한)' : '전 세계 ' + (f.n_dyads + 1) + '쌍 중 미중 제외 ' + f.n_dyads + '쌍, 국제 케이블 ' + f.n_cables + '건(건수, 용량 자료 없음)') + '.',
      '수요 대리변수: 두 나라 명목 GDP의 곱(IMF, 최근 연도와 2026년 이후는 추정과 전망). 쌍별 실측 통화량은 2013년 이후, 교역은 저장소에 없어 쓰지 못했다.',
      A ? '방식 A: 연도 고정효과를 둔 ln(1+용량) ~ ln(GDP곱) 회귀를 미중 쌍을 뺀 모든 쌍으로 적합(기울기 ' + f.slope.toFixed(3) + ', R\u00B2 ' + f.r2.toFixed(3) + ', 쌍-연도 ' + f.n.toLocaleString('en-US') + '). 설명력이 낮아 잔차는 "같은 해 평균 쌍 대비 위치"에 가깝다.' : '방식 B: 2010년 값을 100으로 둔 미중 쌍의 용량지수와 GDP곱 지수의 차이. 단위가 다른 두 지수의 차이이므로 방향만 읽는다.',
      '시차: ' + (st.l === 'lag0' ? 'RFS(개통 연도) 그대로. 기획에서 개통까지 약 3년이 걸리므로 결정 시점은 이보다 앞선다.' : 'RFS-3년 보정(요청 지정 가정): 개통 연도에서 3년을 앞당긴 해를 결정 시점으로 본다. 계획 구간은 ' + pf + '년부터.') + ' 2027년 이후 개통은 계획 케이블.'
    ]);
  }
  tog('f21-m', [['A', 'A 잔차'], ['B', 'B 표준화 격차']], 'A', v => { st.m = v; draw(); });
  tog('f21-s', [['pacific', '태평양(용량)'], ['global', '전 세계(건수)']], 'pacific', v => { st.s = v; draw(); });
  tog('f21-l', [['lag0', 'RFS 원본'], ['lag3', 'RFS-3년 보정']], 'lag0', v => { st.l = v; draw(); });
  draw();
})();

// ================= 그림 2-2 =================
(function () {
  const st = { s: 'pacific', dv: 'ind', l: 'lag0' }, svg = document.getElementById('f22');
  const W = 1116, H = 556, L = 82, Rr = 28, T = 46, pw = W - L - Rr, ph = 330, bh = 70, by0 = T + ph + 80;
  function draw() {
    const f = R.f2[st.s][st.l][st.dv], ser = f.series, ind = st.dv === 'ind', k = ind ? 100 : 1;
    let lo = Math.min(0, ...ser.map(o => o.lo * k)), hi = Math.max(0, ...ser.map(o => o.hi * k)); const pad = (hi - lo) * 0.08; lo -= pad; hi += pad;
    const e0 = ser[0].end, e1 = ser[ser.length - 1].end, x0 = e0 - 0.8, x1 = e1 + 0.8;
    const P = plotBase(svg, W, H, L, T, pw, ph, lo, hi, x0, x1, { yfmt: v => ind ? fnum(v) : fnum(v) });
    const X = P.X, Y = P.Y, bw = pw / (x1 - x0) * 0.8;
    for (const o of ser) if (!o.star) mk(svg, 'rect', { x: X(o.end) - bw / 2 - 1, y: T, width: bw + 2, height: ph, fill: 'rgba(255,90,95,.10)' });
    mk(svg, 'line', { x1: L, x2: L + pw, y1: Y(0), y2: Y(0), stroke: '#e7ecf3', 'stroke-width': 1.4, opacity: .75 });
    mk(svg, 'text', { x: L, y: T - 16, fill: INK2, 'font-size': 13.5 }, ind ? 'GDP 계수 \u00D7100 (ln GDP곱이 1 오를 때 신규 직결 확률 변화, %p)' : 'GDP 계수 (ln GDP곱이 1 오를 때 ln(1+신규 용량) 변화)');
    const band = ser.map(o => X(o.end) + ',' + Y(o.hi * k)).concat(ser.slice().reverse().map(o => X(o.end) + ',' + Y(o.lo * k)));
    mk(svg, 'polygon', { points: band.join(' '), fill: 'rgba(156,200,255,.12)', stroke: 'none' });
    mk(svg, 'polyline', { points: ser.map(o => X(o.end) + ',' + Y(o.b * k)).join(' '), fill: 'none', stroke: '#6f7f99', 'stroke-width': 1.3 });
    for (const o of ser) {
      const c = o.star ? GOLD : MUT, x = X(o.end);
      mk(svg, 'line', { x1: x, x2: x, y1: Y(o.hi * k), y2: Y(o.lo * k), stroke: c, 'stroke-width': 1.6, opacity: .8 });
      let d;
      if (o.star) d = mk(svg, 'text', { x: x, y: Y(o.b * k) + 6, fill: GOLD, 'font-size': 17, 'text-anchor': 'middle' }, '\u2605');
      else d = mk(svg, 'circle', { cx: x, cy: Y(o.b * k), r: 4.6, fill: '#05070a', stroke: MUT, 'stroke-width': 1.6 });
      mk(d, 'title', {}, (o.end - 4) + '~' + o.end + ': 계수 ' + (o.b * k).toFixed(ind ? 3 : 3) + ', 95% CI [' + (o.lo * k).toFixed(3) + ', ' + (o.hi * k).toFixed(3) + '], ' + pstr(o.p) + (o.star ? ' \u2605' : '') + ', 신규 직결 ' + o.ev + '건, 쌍-연도 ' + o.n.toLocaleString('en-US'));
    }
    const yb = T + ph;
    for (let t = Math.ceil(e0 / 2) * 2; t <= e1; t += 2) mk(svg, 'text', { x: X(t), y: yb + 22, fill: MUT, 'font-size': 14, 'text-anchor': 'middle' }, t);
    mk(svg, 'text', { x: L + pw, y: yb + 46, fill: MUT, 'font-size': 12.5, 'text-anchor': 'end' }, '창 끝 연도(5년 창)');
    // 아래: 창 안의 신규 직결 건수
    const mx = Math.max(...ser.map(o => o.ev));
    mk(svg, 'text', { x: L, y: by0 - 6, fill: INK2, 'font-size': 13 }, '창 안의 신규 직결 쌍-연도 수');
    for (const o of ser) { const h = o.ev / mx * (bh - 14); mk(svg, 'rect', { x: X(o.end) - bw / 2, y: by0 + bh - h, width: bw, height: h, fill: o.star ? 'rgba(255,210,77,.55)' : 'rgba(124,135,152,.55)' }); if (st.s === 'pacific') mk(svg, 'text', { x: X(o.end), y: by0 + bh - h - 4, fill: MUT, 'font-size': 11, 'text-anchor': 'middle' }, o.ev); }
    mk(svg, 'text', { x: W - Rr, y: T - 16, fill: GOLD, 'font-size': 13.5, 'text-anchor': 'end' }, '\u2605 p<0.05');
    mk(svg, 'text', { x: W - Rr - 96, y: T - 16, fill: MUT, 'font-size': 13.5, 'text-anchor': 'end' }, '\u25CB p\u22650.05(붉은 띠)');
    document.getElementById('f22-sum').textContent = R.sum.f2[st.s][st.l][st.dv];
    const pac = st.s === 'pacific';
    setNote('f22-note', [
      '표본: ' + (pac ? '태평양 12개국' : '전 세계 ' + f.nodes + '개국(GDP 있는 주권국)') + ' ' + f.dyads.toLocaleString('en-US') + '쌍, 케이블 ' + f.cables + '건' + (pac ? '(2000년 이후 개통분만 담긴 시드)' : '(TeleGeography, 운영 중이거나 계획된 케이블만, 퇴역분 없음)') + '.',
      '모형: 쌍-연도 선형확률모형. 종속변수 = ' + (ind ? '그해 새 직결 연결 여부(0/1)' : 'ln(1+그해 새 직결 설계용량 Gbps)') + '. 독립변수 = ln(GDP_i\u00D7GDP_j)(IMF), 통제 = ln 수도 간 거리(세계은행 좌표), 창 안 연도 더미. 표준오차는 쌍 군집, 신뢰구간은 t 분포.',
      (pac ? '' : '전 세계 표본은 용량 자료가 없어 연결 여부만 쓴다. ') + '지정학적 거리(동맹 여부) 상호작용은 동맹 자료가 저장소에 없어 넣지 못했다.',
      '시차: ' + (st.l === 'lag0' ? 'RFS(개통 연도) 그대로.' : 'RFS-3년 보정(요청 지정 가정): 개통 연도에서 3년 앞당긴 해를 결정 시점으로 본다.') + ' 창 끝 연도 기준이며 2026년 개통까지만 쓴다.'
    ]);
  }
  tog('f22-s', [['pacific', '태평양'], ['global', '전 세계']], 'pacific', v => { st.s = v; document.getElementById('f22-dvw').style.display = v === 'pacific' ? '' : 'none'; if (v !== 'pacific') st.dv = 'ind'; else tog('f22-d', dvOpts, st.dv, d => { st.dv = d; draw(); }); draw(); });
  const dvOpts = [['ind', '연결 여부'], ['cap', 'ln(1+신규 Gbps)']];
  tog('f22-d', dvOpts, 'ind', v => { st.dv = v; draw(); });
  tog('f22-l', [['lag0', 'RFS 원본'], ['lag3', 'RFS-3년 보정']], 'lag0', v => { st.l = v; draw(); });
  draw();
})();

// ================= 그림 2-3 =================
(function () {
  const st = { s: 'pacific', w: 'count', l: 'lag0' }, svg = document.getElementById('f23');
  const W = 1116, H = 470, L = 82, Rr = 28, T = 50, B = 46, pw = W - L - Rr, ph = H - T - B;
  function draw() {
    const f = R.f3[st.s][st.l][st.w], es = f.es, K = 100;
    let lo = Math.min(0, ...es.map(e => e.lo * K)), hi = Math.max(0, ...es.map(e => e.hi * K)); const pad = (hi - lo) * 0.08; lo -= pad; hi += pad;
    const x0 = Math.min(...es.map(e => e.y0)) - 0.6, x1 = Math.max(...es.map(e => e.y1)) + 0.6;
    const P = plotBase(svg, W, H, L, T, pw, ph, lo, hi, x0, x1, { yfmt: v => fnum(v) });
    const X = P.X, Y = P.Y;
    mk(svg, 'rect', { x: X(2012.5), y: T, width: X(2016.5) - X(2012.5), height: ph, fill: 'rgba(90,169,255,.09)' });
    mk(svg, 'rect', { x: X(2016.5), y: T, width: Math.max(0, X(x1) - X(2016.5)), height: ph, fill: 'rgba(255,90,95,.09)' });
    for (const [t, lb, c] of [[2012.5, '2013 스노든', LBLUE], [2016.5, '2017 무역전쟁', '#ff8a8e']]) {
      mk(svg, 'line', { x1: X(t), x2: X(t), y1: T, y2: T + ph, stroke: c, 'stroke-dasharray': '4 4', opacity: .8 });
      mk(svg, 'text', { x: X(t) + 6, y: T + 16, fill: c, 'font-size': 13.5 }, lb);
    }
    mk(svg, 'line', { x1: L, x2: L + pw, y1: Y(0), y2: Y(0), stroke: '#e7ecf3', 'stroke-width': 1.4, opacity: .75 });
    mk(svg, 'text', { x: L, y: T - 18, fill: INK2, 'font-size': 13.5 }, '처치 계수 (미국 연결 비중 +10%p당 비미국 노선 비중 변화, %p)');
    const col = e => e.y1 <= 2012 ? MUT : e.y0 >= 2017 ? RED : e.y0 >= 2013 ? LBLUE : MUT;
    const pts = es.map(e => [X(e.y), Y(e.b * K)]);
    mk(svg, 'polyline', { points: pts.map(p => p.join(',')).join(' '), fill: 'none', stroke: '#6f7f99', 'stroke-width': 1.2, opacity: .7 });
    for (const e of es) {
      const x = X(e.y), c = col(e), span = e.y1 > e.y0 ? (X(e.y1 + 0.5) - X(e.y0 - 0.5)) : 0;
      if (e.base) { const d = mk(svg, 'circle', { cx: x, cy: Y(0), r: 5, fill: '#e7ecf3' }); mk(d, 'title', {}, (e.y0 === e.y1 ? e.y0 : e.y0 + '~' + e.y1) + ': 기준(0)'); mk(svg, 'text', { x: x, y: Y(0) - 12, fill: INK2, 'font-size': 12.5, 'text-anchor': 'middle' }, '기준'); continue; }
      if (span) mk(svg, 'line', { x1: x - span / 2 + 3, x2: x + span / 2 - 3, y1: Y(e.b * K), y2: Y(e.b * K), stroke: c, 'stroke-width': 2.4 });
      mk(svg, 'line', { x1: x, x2: x, y1: Y(e.hi * K), y2: Y(e.lo * K), stroke: c, 'stroke-width': 1.7, opacity: .9 });
      const sig = e.p != null && e.p < 0.05;
      const d = mk(svg, 'circle', { cx: x, cy: Y(e.b * K), r: 4.8, fill: sig ? c : '#05070a', stroke: c, 'stroke-width': 1.7 });
      mk(d, 'title', {}, (e.y0 === e.y1 ? e.y0 : e.y0 + '~' + e.y1) + ': ' + fmt(e.b * K, 1) + '%p, 95% CI [' + (e.lo * K).toFixed(1) + ', ' + (e.hi * K).toFixed(1) + '], ' + pstr(e.p) + ', 관측 ' + e.n);
    }
    const lab = e => e.y0 === e.y1 ? String(e.y0) : (String(e.y0).slice(2) + '~' + String(e.y1).slice(2));
    const step = es.length > 14 ? 2 : 1;
    es.forEach((e, i) => { if (i % step === 0) mk(svg, 'text', { x: X(e.y), y: T + ph + 22, fill: MUT, 'font-size': 13, 'text-anchor': 'middle' }, lab(e)); });
    document.getElementById('f23-sum').textContent = R.sum.f3[st.s][st.l][st.w];
    // DiD 카드
    const did = f.did, host = document.getElementById('f23-did'); host.innerHTML = '';
    const items = [['Post \u2265 2013 (스노든 이후)', did.post13[0], 'a'], ['Post \u2265 2017 (무역전쟁 이후)', did.post17[0], 'b'], ['2013~16 (한 모형에서 2017 이후와 분리)', did.joint[0], 'a'], ['2017 이후 (같은 모형)', did.joint[1], 'b']];
    const mxv = Math.max(...items.filter(i => i[1]).map(i => Math.abs(i[1].b * K)), 1e-9);
    items.forEach((it, i) => {
      if (i === 2) { const g = document.createElement('div'); g.className = 'gp'; g.textContent = '구간을 나눠 한 모형에 함께 넣은 결과'; host.appendChild(g); }
      const o = it[1]; if (!o) return;
      const sig = o.p != null && o.p < 0.05, cd = document.createElement('div'); cd.className = 'cd ' + it[2];
      cd.innerHTML = '<div class="lb"></div><div class="v"></div><div class="ci"></div><div class="br"><i></i></div>';
      cd.children[0].textContent = it[0];
      cd.children[1].textContent = fmt(o.b * K, 1) + '%p'; if (sig) { const s = document.createElement('span'); s.className = 'st'; s.textContent = '\u2605'; cd.children[1].appendChild(s); }
      cd.children[2].textContent = '95% CI [' + (o.lo * K).toFixed(1) + ', ' + (o.hi * K).toFixed(1) + '], ' + pstr(o.p);
      const bar = cd.children[3].firstChild; bar.style.width = Math.min(100, Math.abs(o.b * K) / mxv * 100) + '%'; bar.style.background = it[2] === 'a' ? BLUE : RED; bar.style.opacity = sig ? 1 : .35;
      host.appendChild(cd);
    });
    setNote('f23-note', [
      '표본: 미국 제외 ' + (st.s === 'pacific' ? '태평양 ' : '전 세계 ') + f.n_countries + '개국, 국가-연도 ' + f.n_rows + '건(그해 새 케이블이 있는 해만), ' + f.years[0] + '~' + f.years[1] + (st.l === 'lag3' ? '(보정 연도)' : '') + '. 군집(국가) 수가 작아 p값은 거칠다.',
      '처치 강도 T: 2012년까지 개통한 케이블 중 미국에 닿는 비중(' + (st.w === 'cap' ? '설계 용량 기준' : '건수 기준') + ', 케이블 2건 이상 국가만 ' + f.n_T + '개국, 중앙값 ' + (f.T_median * 100).toFixed(0) + '%). 실측 대미 트래픽이 없어 쓴 대리변수. 종속변수 = 그해 신규 케이블 중 미국에 닿지 않는 비중(평균 ' + (f.mean_pre * 100).toFixed(0) + '% 이전, ' + (f.mean_post * 100).toFixed(0) + '% 이후).',
      '국가 고정효과와 연도 고정효과, 국가 군집 표준오차. ' + (f.bw > 1 ? '표본이 작아 2년 구간으로 묶었다(기준 구간 = 0, 점은 구간 중앙). ' : '기준 연도 2012 = 0. ') + '기준 이전 계수가 0이 아니면 사전 추세가 있다는 뜻이라 인과로 읽지 않는다. 비동맹과 경쟁국 가중 버전은 동맹 자료가 저장소에 없어 넣지 못했다.',
      '시차: ' + (st.l === 'lag0' ? 'RFS(개통 연도) 그대로.' : 'RFS-3년 보정(요청 지정 가정): 개통 연도에서 3년 앞당긴 해를 결정 시점으로 본다. 2012년 처치도 같은 기준으로 다시 계산.')
    ]);
  }
  tog('f23-s', [['pacific', '태평양'], ['global', '전 세계']], 'pacific', v => { st.s = v; if (v !== 'pacific') st.w = 'count'; document.getElementById('f23-ww').style.display = v === 'pacific' ? '' : 'none'; tog('f23-w', wOpts, st.w, d => { st.w = d; draw(); }); draw(); });
  const wOpts = [['count', '처치: 건수 비중'], ['cap', '처치: 용량 비중']];
  tog('f23-w', wOpts, 'count', v => { st.w = v; draw(); });
  tog('f23-l', [['lag0', 'RFS 원본'], ['lag3', 'RFS-3년 보정']], 'lag0', v => { st.l = v; draw(); });
  draw();
})();
})();
"""


def _panel(title: str, inner: str) -> str:
    return subsea_figs._panel(title, inner)


def _bar(rows: list) -> str:
    out = '<div class="f2-bar">'
    for rid, hidden in rows:
        out += f'<div class="f2-tg" id="{rid}"' + (' style="display:none"' if hidden else "") + "></div>"
    return out + "</div>"


def build(out: Path) -> list[dict]:
    if not RESULT.is_file():
        return []
    R = json.loads(RESULT.read_text(encoding="utf-8"))
    (out / "subsea_figs2.json").write_text(json.dumps(R, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    script = JS.replace("__R__", json.dumps(R, ensure_ascii=False, separators=(",", ":")))
    f21 = ('<p class="f2-sum" id="f21-sum"></p>'
           '<div class="f2-bar"><div class="f2-tg" id="f21-m"></div><div class="f2-tg" id="f21-s"></div><div class="f2-tg" id="f21-l"></div></div>'
           '<div class="f2-fig"><svg id="f21" viewBox="0 0 1116 500" role="img" aria-label="미국 중국 직결 용량과 수요의 격차"></svg></div>'
           '<p class="sf-note" id="f21-note"></p>')
    f22 = ('<p class="f2-sum" id="f22-sum"></p>'
           '<div class="f2-bar"><div class="f2-tg" id="f22-s"></div><span id="f22-dvw"><div class="f2-tg" id="f22-d"></div></span><div class="f2-tg" id="f22-l"></div></div>'
           '<div class="f2-fig"><svg id="f22" viewBox="0 0 1116 556" role="img" aria-label="GDP 계수와 95% 신뢰구간"></svg></div>'
           '<p class="sf-note" id="f22-note"></p>')
    f23 = ('<p class="f2-sum" id="f23-sum"></p>'
           '<div class="f2-bar"><div class="f2-tg" id="f23-s"></div><span id="f23-ww"><div class="f2-tg" id="f23-w"></div></span><div class="f2-tg" id="f23-l"></div></div>'
           '<div class="f2-fig"><svg id="f23" viewBox="0 0 1116 470" role="img" aria-label="이벤트 스터디"></svg></div>'
           '<div class="f2-did" id="f23-did"></div>'
           '<p class="sf-note" id="f23-note"></p>')
    srcs = ('<div class="sf-src">'
            '<p><span class="sf-n">케이블</span><a href="https://www.submarinecablemap.com/" target="_blank" rel="noopener">TeleGeography Submarine Cable Map, API v3 cable/all(2026-12-21 수집, CC BY-NC-SA 3.0). 착지국은 주권국으로 묶음(괌, 북마리아나, 미령 사모아, 미령 버진아일랜드는 미국, 홍콩은 중국)</a></p>'
            '<p><span class="sf-n">용량</span>패널 3 태평양 망의 케이블별 설계 용량(Tbps, 상한). 2000년 이후 개통분 79건 중 71건에 용량 있음</p>'
            '<p><span class="sf-n">GDP</span><a href="https://www.imf.org/external/datamapper/NGDPD@WEO" target="_blank" rel="noopener">IMF DataMapper, NGDPD(명목 GDP, 십억 달러, WEO), 2026-12-21 수집. 추정과 전망 포함</a></p>'
            '<p><span class="sf-n">거리</span><a href="https://api.worldbank.org/v2/country?format=json&amp;per_page=400" target="_blank" rel="noopener">World Bank API v2, 수도 위도와 경도(대만은 타이베이 좌표 직접 입력)</a></p>'
            '<p><span class="sf-n">계산</span>subsea_figs2_prep.py(표준 라이브러리만 사용)가 위 자료로 회귀와 잔차를 계산해 data/seed/subsea_figs2_result_20261221.json 을 만든다. 화면은 그 JSON 만 그린다</p>'
            '</div>')
    body = (_panel("미국과 중국 직결 해저케이블 용량의 수요 대비 격차(2000~2030년)", f21)
            + _panel("국가쌍 신규 케이블 연결에 대한 GDP 계수와 95% 신뢰구간(5년 창)", f22)
            + _panel("미국 의존도별 비미국 우회 노선 비중, 2013년과 2017년 기점 비교", f23)
            + _panel("출처", srcs)
            + "<script>" + script + "</script>")
    print(f"[subsea_figs2] 그림 2-1 2표본, 그림 2-2 {len(R['f2'])}표본, 그림 2-3 {len(R['f3'])}표본")
    return [{"file": "subsea_figs2.html", "panel": "3", "title": "해저케이블 그림 2 · SKL", "hero": subsea_site.hero("subsea_figs2.html", TITLE, TAGS),
             "head": "\n" + STYLE, "body": body, "current": "subsea_figs2.html", "asof": R["as_of"]}]
