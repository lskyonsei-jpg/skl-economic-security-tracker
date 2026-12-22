"""해저케이블 그림 2(틀은 publish_site.py 의 page()). 패널 3 Subsea Cables 의 네 번째 쪽 subsea_figs2.html.

주제: 시장 논리(GDP)가 여전히 지배하는 세계에서 미중 쌍만 선택적으로 안보화되고, 우회와 분절은 2017년 이후 본격화되는가.
화면 규칙(2026-12-22): 차트당 토글 최대 1개(선택지 2개), 차트에 쓴 선, 점, 음영은 모두 범례에 표시, 차트 안 글자는 2~3개,
위쪽 요약과 처음 열린 차트의 숫자가 같고, 방법론과 민감도 표는 접이식 details 안에 둔다. 한 차트에는 핵심 지표 한두 개만 둔다.
- 그림 2-1: 미중 실제 누적 설계용량과 GDP, 거리 기반 기대 용량(태평양, RFS 원본). 실제가 기대 아래로 내려간 지속 적자 구간을 음영.
- 그림 2-2: 5년 창 GDP 곱 계수와 95% 신뢰구간(기본 전 세계).
- 그림 2-3: 2017년 이후 비동맹국과 비교국의 비미국 노선 격차(이벤트 스터디, 기본 태평양, RFS-3년 보정, 비동맹 가중).
통계는 모두 subsea_figs2_prep.py 가 계산해 data/seed/subsea_figs2_result_20261221.json 에 둔다. 이 파일은 그 JSON 을 그리기만 한다.
산식과 한계는 코드북 {#subsea_figs_b}.
"""
from __future__ import annotations

import json
from pathlib import Path

import subsea_figs
import subsea_site

HERE = Path(__file__).resolve().parent
RESULT = HERE / "data" / "seed" / "subsea_figs2_result_20261221.json"

TITLE = "해저케이블 그림 2"
TAGS = ["해저케이블 네트워크의 안보화", "미중 클럽 간 분절화", "연결국가의 부상"]

STYLE = subsea_figs.STYLE.replace("</style>", """
.f2-bar { display: flex; flex-wrap: wrap; gap: 10px 22px; align-items: center; margin: 4px 0 10px; }
.f2-tg { display: inline-flex; border: 1px solid var(--line-strong); border-radius: 999px; overflow: hidden; }
.f2-tg button { background: transparent; border: 0; color: var(--ink-2); font: inherit; font-size: 13px; padding: 6px 15px; cursor: pointer; white-space: nowrap; }
.f2-tg button + button { border-left: 1px solid var(--line-strong); }
.f2-tg button[aria-pressed=true] { background: #15202f; color: var(--title); }
.f2-tg button:hover { color: var(--title); }
.f2-sum { margin: 0 0 10px; font-size: 16px; line-height: 1.65; color: var(--title); }
.f2-lead { margin: 0; padding: 0; list-style: none; display: grid; gap: 10px; }
.f2-lead li { padding: 14px 20px; border-radius: 12px; border: 1px solid var(--line-strong); background: var(--surface); font-size: 17px; line-height: 1.6; color: var(--title); }
.f2-lead li:nth-child(1) { border-left: 3px solid #9cc8ff; }
.f2-lead li:nth-child(2) { border-left: 3px solid #ff5a5f; }
.f2-lead li:nth-child(3) { border-left: 3px solid #ffd24d; }
.f2-lg { display: flex; flex-wrap: wrap; gap: 6px 22px; margin: 0 0 8px; font-size: 13.5px; color: var(--ink-2); }
.f2-lg span { display: inline-flex; align-items: center; gap: 8px; }
.f2-lg svg { flex: none; }
.f2-cap { margin: 0 0 6px; font-size: 13px; color: var(--muted); }
.f2-fig svg { display: block; width: 100%; height: auto; }
.f2-fig svg text { font-family: var(--font); }
.f2-did { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; margin-top: 14px; }
.f2-did .cd { border: 1px solid var(--line-strong); border-radius: 12px; padding: 14px 18px; background: var(--surface); }
.f2-did .cd.a { border-color: #8f3a3d; }
.f2-did .cd.b { border-color: #3a4659; }
.f2-did .lb { font-size: 13.5px; color: var(--ink-2); line-height: 1.5; }
.f2-did .v { font-size: 32px; font-weight: 300; color: var(--title); font-variant-numeric: tabular-nums; margin: 6px 0 2px; }
.f2-did .v .st { color: #ffd24d; font-size: 22px; margin-left: 8px; }
.f2-did .v .ns { color: var(--muted); font-size: 15px; margin-left: 10px; }
.f2-did .ci { font-size: 12.5px; color: var(--muted); font-variant-numeric: tabular-nums; }
.f2-det { margin-top: 14px; border-top: 1px solid var(--line); padding-top: 10px; }
.f2-det summary { cursor: pointer; color: var(--ink-2); font-size: 14px; }
.f2-det summary:hover { color: var(--title); }
.f2-det .bd { margin-top: 10px; color: var(--muted); font-size: 13px; line-height: 1.65; }
.f2-det .bd p { margin: 0 0 6px; }
.f2-det table { border-collapse: collapse; margin: 10px 0 4px; font-size: 12.5px; font-variant-numeric: tabular-nums; width: 100%; }
.f2-det th, .f2-det td { border-bottom: 1px solid var(--line); padding: 5px 10px; text-align: left; color: var(--ink-2); }
.f2-det th { color: var(--muted); font-weight: 500; }
.f2-det tr.df td { color: var(--title); }
@media (max-width: 640px) { .f2-did { grid-template-columns: 1fr; } }
</style>""")

JS = r"""
(function () {
const R = __R__;
const NS = 'http://www.w3.org/2000/svg';
function mk(p, n, a, txt) { const e = document.createElementNS(NS, n); for (const k in a) if (a[k] != null) e.setAttribute(k, a[k]); p.appendChild(e); if (txt != null) e.textContent = txt; return e; }
const MUT = '#7c8798', GRID = '#1b2331', INK2 = '#a9b3c2', LBLUE = '#9cc8ff', RED = '#ff5a5f', LRED = '#ff8a8e', GOLD = '#ffd24d', GRAY = '#a9b3c2';
const fmt = (v, d) => (v >= 0 ? '+' : '\u2212') + Math.abs(v).toFixed(d);
const pstr = p => p == null ? '' : p < 0.001 ? 'p<0.001' : 'p=' + p.toFixed(3);
const sigp = o => o && o.p != null && o.p < 0.05;
const fnum = v => (Math.abs(v) >= 1000 ? Math.round(v).toLocaleString('en-US') : String(+v.toFixed(3)));
const el = (id) => document.getElementById(id);
function tog(id, opts, init, cb) {
  const host = el(id); host.innerHTML = '';
  const bs = opts.map(o => { const b = document.createElement('button'); b.type = 'button'; b.textContent = o[1]; b.onclick = () => { set(o[0]); cb(o[0]); }; host.appendChild(b); return [o[0], b]; });
  function set(v) { bs.forEach(x => x[1].setAttribute('aria-pressed', String(x[0] === v))); }
  set(init);
}
function nice(lo, hi, n) {
  const span = hi - lo, raw = span / n, p = Math.pow(10, Math.floor(Math.log10(raw))), m = raw / p, st = (m < 1.5 ? 1 : m < 3.5 ? 2 : m < 7.5 ? 5 : 10) * p;
  const out = []; for (let v = Math.ceil(lo / st - 1e-9) * st; v <= hi + 1e-9; v += st) out.push(Math.abs(v) < st * 1e-6 ? 0 : +v.toFixed(10));
  return out;
}
// 범례: [종류, 색, 글]. 종류 = line, dash, box, star, ring, dot, ci
function legend(id, items) {
  const sv = (k, c) => {
    const a = '<svg width="26" height="14" viewBox="0 0 26 14" aria-hidden="true">';
    if (k === 'line') return a + '<line x1="1" x2="25" y1="7" y2="7" stroke="' + c + '" stroke-width="3"/></svg>';
    if (k === 'dash') return a + '<line x1="1" x2="25" y1="7" y2="7" stroke="' + c + '" stroke-width="2.2" stroke-dasharray="5 4"/></svg>';
    if (k === 'thin') return a + '<line x1="1" x2="25" y1="7" y2="7" stroke="' + c + '" stroke-width="1.4"/></svg>';
    if (k === 'box') return a + '<rect x="3" y="1" width="20" height="12" fill="' + c + '" fill-opacity=".38" stroke="' + c + '" stroke-opacity=".6"/></svg>';
    if (k === 'star') return a + '<text x="13" y="12" text-anchor="middle" font-size="15" fill="' + c + '">\u2605</text></svg>';
    if (k === 'ring') return a + '<circle cx="13" cy="7" r="4.5" fill="#05070a" stroke="' + c + '" stroke-width="1.8"/></svg>';
    if (k === 'dot') return a + '<circle cx="13" cy="7" r="4.5" fill="' + c + '" stroke="' + c + '" stroke-width="1.8"/></svg>';
    return a + '<line x1="13" x2="13" y1="1" y2="13" stroke="' + c + '" stroke-width="1.8"/></svg>';
  };
  el(id).innerHTML = items.map(i => '<span>' + sv(i[0], i[1]) + i[2] + '</span>').join('');
}
function table(head, rows, hl) {
  return '<table><thead><tr>' + head.map(h => '<th>' + h + '</th>').join('') + '</tr></thead><tbody>' + rows.map((r, i) => '<tr' + (hl === i ? ' class="df"' : '') + '>' + r.map(c => '<td>' + c + '</td>').join('') + '</tr>').join('') + '</tbody></table>';
}
const SN = { pacific: '태평양', global: '전 세계' }, LN = { lag0: 'RFS 원본', lag3: 'RFS-3년 보정' };
const cell = o => o ? fmt(o.b * 100, 1) + '%p (' + pstr(o.p) + (sigp(o) ? ' \u2605' : '') + ')' : '-';

// ---------- 맨 위 세 줄 ----------
R.sum.lead.forEach(t => { const li = document.createElement('li'); li.textContent = t; el('f2-lead').appendChild(li); });

// ================= 그림 2-1: 미중 실제 용량 대 기대 용량 =================
(function () {
  const f = R.f1.lag0.pacific.all, ys = f.years, svg = el('f21');
  const W = 1116, H = 470, L = 78, Rr = 30, T = 24, B = 40, pw = W - L - Rr, ph = H - T - B;
  const act = f.cap.map(v => v / 1000), exp = f.A.map(a => Math.max(a.exp, 0) / 1000);
  const lo = 0, hi = Math.ceil(Math.max(...act, ...exp) / 50) * 50;
  const X = t => L + (t - 1999.5) / 31 * pw, Y = v => T + (hi - v) / (hi - lo) * ph;
  for (const v of nice(lo, hi, 6)) { mk(svg, 'line', { x1: L, x2: L + pw, y1: Y(v), y2: Y(v), stroke: GRID }); mk(svg, 'text', { x: L - 10, y: Y(v) + 4.5, fill: MUT, 'font-size': 13, 'text-anchor': 'end' }, String(v)); }
  for (let t = 2000; t <= 2030; t += 5) mk(svg, 'text', { x: X(t), y: T + ph + 24, fill: MUT, 'font-size': 14, 'text-anchor': 'middle' }, t);
  // 지속 적자 구간 음영: 실제가 기대 아래로 내려간 뒤 끝까지 이어지는 구간
  const d0 = f.deficit_from;
  if (d0 != null) {
    const i0 = ys.indexOf(d0);
    let tc = d0, yc = act[i0];
    if (i0 > 0) { const a = act[i0 - 1] - exp[i0 - 1], b = act[i0] - exp[i0]; if (a > 0 && b < 0) { const w = a / (a - b); tc = d0 - 1 + w; yc = act[i0 - 1] + (act[i0] - act[i0 - 1]) * w; } }
    const top = [[X(tc), Y(yc)]], bot = [];
    for (let i = i0; i < ys.length; i++) { top.push([X(ys[i]), Y(exp[i])]); bot.push([X(ys[i]), Y(act[i])]); }
    mk(svg, 'polygon', { points: top.concat(bot.reverse()).map(p => p.join(',')).join(' '), fill: 'rgba(255,90,95,.32)', stroke: 'none' });
  }
  // 기대 용량(점선), 실제 용량(계단 실선)
  mk(svg, 'polyline', { points: ys.map((t, i) => X(t) + ',' + Y(exp[i])).join(' '), fill: 'none', stroke: GRAY, 'stroke-width': 2.2, 'stroke-dasharray': '6 5' });
  let d = ''; ys.forEach((t, i) => { d += (i ? 'L' + X(t) + ' ' + Y(act[i - 1]) + 'L' + X(t) + ' ' + Y(act[i]) : 'M' + X(t) + ' ' + Y(act[i])); });
  mk(svg, 'path', { d: d, fill: 'none', stroke: LBLUE, 'stroke-width': 3.4, 'stroke-linejoin': 'round' });
  // 차트 안 글자 2개
  if (f.opens.last != null) { const i = ys.indexOf(f.opens.last); mk(svg, 'text', { x: X(f.opens.last) - 10, y: Y(act[i]) - 12, fill: LBLUE, 'font-size': 14.5, 'font-weight': 600, 'text-anchor': 'end' }, f.opens.last + ' 마지막 직결(' + f.opens.last_names.join(', ') + ')'); }
  mk(svg, 'text', { x: X(2027.3), y: Y(Math.max(...act) * 0.4), fill: LRED, 'font-size': 14.5, 'font-weight': 600, 'text-anchor': 'middle' }, '신규\u00B7계획 0건 (적자 확대)');
  el('f21-sum').textContent = R.sum.f1;
  legend('f21-lg', [['line', LBLUE, '미중 실제 용량'], ['dash', GRAY, 'GDP\u00B7거리 기대 용량'], ['box', RED, '수요 대비 적자 구간(' + (d0 || '-') + '~2030)']]);
  el('f21-det').innerHTML =
    '<div class="bd"><p>단위: 누적 설계용량(Tbps, 선형 눈금, 설계용량은 상한). 미중 직결 = 두 나라에 모두 닿는 케이블. 기대 용량 = 미중 쌍을 뺀 태평양 12개국 ' + f.n_dyads.toLocaleString('en-US') + '쌍으로 연도 고정효과를 둔 ln(1+용량) ~ ln(GDP_i\u00D7GDP_j) + ln(수도 간 거리)를 적합한 예측값(GDP 계수 ' + f.slope.toFixed(2) + ', 거리 계수 ' + f.b_dist.toFixed(2) + ', 쌍-연도 ' + f.n.toLocaleString('en-US') + ', R\u00B2 ' + f.r2.toFixed(3) + ', 거리 통제 전 ' + f.r2_nodist.toFixed(3) + '). 설명력이 낮아 기대 용량은 \u201C같은 해 평균 쌍의 수준\u201D에 가깝다.</p>' +
    '<p>수요 대리변수는 두 나라 명목 GDP의 곱(IMF, 최근 연도와 2026년 이후는 추정과 전망)이다. 쌍별 실측 통화량은 2013년까지, 교역은 저장소에 없어 쓰지 못했다. 시드는 태평양 12개국의 2000년 이후 개통분(설계 용량이 있는 ' + f.n_cables + '건)이라 2000년 이전 개통은 빠져 있고, 미중 직결 계획 케이블은 ' + f.opens.n_plan + '건이다. 2027년 이후 실제 용량이 평평한 것은 계획 케이블이 없기 때문이다. 시차: RFS(개통 연도) 그대로, 기획에서 개통까지 약 3년이 걸리므로 결정 시점은 이보다 앞선다. 붉은 음영은 끝까지 이어지는 적자 구간만 칠했고 2001~2007년과 2016~2017년에도 일시적으로 기대 아래였다. 2019년 이후 신규 개통 0건은 이 시드의 결과다(Pike(2022)의 연도별 관측은 2013~2019년).</p>' +
    '<p>민감도(시차, 연결 경험 쌍, 전 세계 건수)에 따른 결과:</p>' +
    table(['표본', '시차', '쌍', 'R\u00B2', '지속 적자 시작', '2030 잔차'],
      ['pacific', 'global'].flatMap(s => ['lag0', 'lag3'].flatMap(l => ['all', 'ever'].map(m => { const g = R.f1[l][s][m]; return [SN[s] + (s === 'pacific' ? '(용량)' : '(건수)'), LN[l], m === 'all' ? '전체 쌍' : '연결 경험 쌍', g.r2.toFixed(3), g.deficit_from || '없음', fmt(g.A[g.A.length - 1].res, 2)]; }))), 0) + '</div>';
})();

// ================= 그림 2-2: GDP 단독 계수 =================
(function () {
  const svg = el('f22'), W = 1116, H = 400, L = 78, Rr = 30, T = 18, B = 40, pw = W - L - Rr, ph = H - T - B;
  function draw(s) {
    svg.innerHTML = '';
    const f = R.f2[s].lag0.ind, ser = f.series, k = 100;
    let lo = Math.min(0, ...ser.map(o => o.lo * k)), hi = Math.max(0, ...ser.map(o => o.hi * k)); const pad = (hi - lo) * 0.08; lo -= pad; hi += pad;
    const e0 = ser[0].end, e1 = ser[ser.length - 1].end, X = t => L + (t - (e0 - 0.8)) / (e1 - e0 + 1.6) * pw, Y = v => T + (hi - v) / (hi - lo) * ph;
    for (const v of nice(lo, hi, 6)) { mk(svg, 'line', { x1: L, x2: L + pw, y1: Y(v), y2: Y(v), stroke: GRID }); mk(svg, 'text', { x: L - 10, y: Y(v) + 4.5, fill: MUT, 'font-size': 13, 'text-anchor': 'end' }, fnum(v)); }
    for (let t = Math.ceil(e0 / 2) * 2; t <= e1; t += 2) mk(svg, 'text', { x: X(t), y: T + ph + 24, fill: MUT, 'font-size': 14, 'text-anchor': 'middle' }, t);
    mk(svg, 'polygon', { points: ser.map(o => X(o.end) + ',' + Y(o.hi * k)).concat(ser.slice().reverse().map(o => X(o.end) + ',' + Y(o.lo * k))).join(' '), fill: 'rgba(156,200,255,.18)', stroke: 'none' });
    mk(svg, 'line', { x1: L, x2: L + pw, y1: Y(0), y2: Y(0), stroke: '#e7ecf3', 'stroke-width': 1.5, opacity: .8 });
    for (const o of ser) {
      const x = X(o.end); let d;
      if (o.star) d = mk(svg, 'text', { x: x, y: Y(o.b * k) + 6, fill: GOLD, 'font-size': 18, 'text-anchor': 'middle' }, '\u2605');
      else d = mk(svg, 'circle', { cx: x, cy: Y(o.b * k), r: 4.8, fill: '#05070a', stroke: GRAY, 'stroke-width': 1.7 });
      mk(d, 'title', {}, (o.end - 4) + '~' + o.end + ': 계수\u00D7100 ' + (o.b * k).toFixed(3) + ', 95% CI [' + (o.lo * k).toFixed(3) + ', ' + (o.hi * k).toFixed(3) + '], ' + pstr(o.p) + ', 신규 직결 ' + o.ev + '건');
    }
    el('f22-sum').textContent = R.sum.f2[s];
    const items = [['star', GOLD, 'GDP 계수 (p<0.05 유의)'], ['box', LBLUE, '95% 신뢰구간'], ['thin', '#e7ecf3', '기준선(0)']];
    if (ser.some(o => !o.star)) items.splice(1, 0, ['ring', GRAY, '비유의(p\u22650.05)']);
    legend('f22-lg', items);
    el('f22-det').innerHTML = '<div class="bd"><p>가로축은 5년 창의 끝 연도(창 안 5개 연도를 합쳐 추정). 세로축은 ln(GDP_i\u00D7GDP_j)가 1 오를 때 그해 새 직결 연결 확률의 변화(%p, 계수\u00D7100).</p>' +
      '<p>표본: ' + (s === 'pacific' ? '태평양 12개국' : '전 세계 ' + f.nodes + '개국(GDP 있는 주권국)') + ' ' + f.dyads.toLocaleString('en-US') + '쌍, 케이블 ' + f.cables + '건' + (s === 'pacific' ? '(2000년 이후 개통분만 담긴 시드, 창 안 신규 직결이 6~63건이라 창별 유의성이 흔들림)' : '(TeleGeography, 운영 중이거나 계획된 케이블만, 퇴역분 없음, 용량 자료 없음)') + '. 모형: 쌍-연도 선형확률모형, 종속변수 = 그해 새 직결 연결 여부(0/1), 통제 = ln 수도 간 거리(세계은행 좌표), 창 안 연도 더미, 쌍 군집 표준오차, 신뢰구간은 t 분포. RFS(개통 연도) 그대로이며 2026년 개통까지 쓴다.</p>' +
      '<p>아래는 GDP 단독 외에 시도한 상호작용(참고)과 시차 민감도다. 지정학적 거리 = 두 나라 UNGA 이상점(Bailey, Strezhnev, Voeten, CC0) 차이의 절댓값을 창 안 표준편차로 나눈 값, 경쟁 쌍 = 한쪽이 미국 또는 조약 동맹국(국무부 2017-01 목록, ' + R.ally_n + '개국), 다른 쪽이 중국 또는 러시아인 쌍(태평양 6쌍, 전 세계 92쌍). 상호작용 계수가 음(\u2212)으로 유의하면 이상점이 멀거나 경쟁 쌍일수록 GDP가 커도 덜 잇는다는 뜻이다.</p>' +
      table(['표본', '시차', 'GDP 유의 창', '지정학적 거리 상호작용 (음\u2605 / 양\u2605)', '경쟁 쌍 상호작용 (음\u2605 / 양\u2605)'],
        ['global', 'pacific'].flatMap(sm => ['lag0', 'lag3'].map(l => { const g = R.f2[sm][l].ind, c = a => a.filter(o => o.neg).length + ' / ' + a.filter(o => o.star && o.b > 0).length; return [SN[sm], LN[l], g.series.filter(o => o.star).length + ' / ' + g.series.length, c(g.int.series) + ' (창 ' + g.int.series.length + ')', c(g.rival.series) + ' (창 ' + g.rival.series.length + ')']; })), s === 'global' ? 0 : 2) + '</div>';
  }
  tog('f22-s', [['global', '전 세계'], ['pacific', '태평양']], 'global', draw);
  draw('global');
})();

// ================= 그림 2-3: 2017년 이후 비동맹 우회 =================
(function () {
  const svg = el('f23'), W = 1116, H = 420, L = 78, Rr = 30, T = 18, B = 40, pw = W - L - Rr, ph = H - T - B;
  const CFG = { pacific: ['cap', '설계용량 비중'], global: ['count', '건수 비중'] };
  function draw(s) {
    svg.innerHTML = '';
    const w = CFG[s][0], f = R.f3[s].lag3[w].wt, es = f.es.filter(e => !e.ovl), K = 100, host = el('f23-did'); host.innerHTML = '';
    let lo = Math.min(0, ...es.map(e => e.lo * K)), hi = Math.max(0, ...es.map(e => e.hi * K)); const pad = (hi - lo) * 0.08; lo -= pad; hi += pad;
    const x0 = Math.min(...es.map(e => e.y0)) - 1, x1 = Math.max(...es.map(e => e.y1)) + 1, X = t => L + (t - x0) / (x1 - x0) * pw, Y = v => T + (hi - v) / (hi - lo) * ph;
    for (const v of nice(lo, hi, 6)) { mk(svg, 'line', { x1: L, x2: L + pw, y1: Y(v), y2: Y(v), stroke: GRID }); mk(svg, 'text', { x: L - 10, y: Y(v) + 4.5, fill: MUT, 'font-size': 13, 'text-anchor': 'end' }, fnum(v)); }
    mk(svg, 'line', { x1: L, x2: L + pw, y1: Y(0), y2: Y(0), stroke: '#e7ecf3', 'stroke-width': 1.5, opacity: .8 });
    const late = e => e.y0 >= 2017, c = e => late(e) ? RED : GRAY;
    for (const e of es) {
      const x = X(e.y), lab = String(e.y0).slice(2) + '~' + String(e.y1).slice(2);
      mk(svg, 'text', { x: x, y: T + ph + 24, fill: MUT, 'font-size': 13.5, 'text-anchor': 'middle' }, lab);
      if (e.base) { const d = mk(svg, 'circle', { cx: x, cy: Y(0), r: 5.2, fill: '#05070a', stroke: GRAY, 'stroke-width': 1.8 }); mk(d, 'title', {}, lab + ': 기준(0)'); mk(svg, 'text', { x: x, y: Y(0) - 14, fill: INK2, 'font-size': 13.5, 'text-anchor': 'middle' }, '기준'); continue; }
      mk(svg, 'line', { x1: x, x2: x, y1: Y(e.hi * K), y2: Y(e.lo * K), stroke: c(e), 'stroke-width': 1.9, opacity: .9 });
      const sig = sigp(e), d = mk(svg, 'circle', { cx: x, cy: Y(e.b * K), r: 5.2, fill: sig ? c(e) : '#05070a', stroke: c(e), 'stroke-width': 1.9 });
      mk(d, 'title', {}, lab + ': ' + fmt(e.b * K, 1) + '%p, 95% CI [' + (e.lo * K).toFixed(1) + ', ' + (e.hi * K).toFixed(1) + '], ' + pstr(e.p) + ', 관측 ' + e.n);
    }
    el('f23-sum').textContent = R.sum.f3[s];
    legend('f23-lg', [['ring', GRAY, '2017 이전(회색, 기준 포함)'], ['ring', RED, '2017 이후(붉은색)'], ['dot', INK2, '속이 찬 점 = p<0.05 유의'], ['ci', INK2, '95% 신뢰구간'], ['thin', '#e7ecf3', '기준(0)']]);
    el('f23-cap').textContent = '세로축: 2000~08년 미국 연결 비중이 10%p 높은 비동맹국의 신규 케이블 중 비미국 노선 비중이 비교국 대비 몇 %p 더 높아졌는가(상대 변화)';
    const j = f.did.joint, mkc = (cls, label, o) => {
      const cd = document.createElement('div'); cd.className = 'cd ' + cls;
      cd.innerHTML = '<div class="lb"></div><div class="v"></div><div class="ci"></div>'; cd.children[0].textContent = label; cd.children[1].textContent = fmt(o.b * K, 1) + '%p';
      const sp = document.createElement('span'); sp.className = sigp(o) ? 'st' : 'ns'; sp.textContent = sigp(o) ? '\u2605 p<0.05' : '비유의'; cd.children[1].appendChild(sp);
      cd.children[2].textContent = '95% CI [' + (o.lo * K).toFixed(1) + ', ' + (o.hi * K).toFixed(1) + '], ' + pstr(o.p); host.appendChild(cd);
    };
    mkc('a', '2017+ 비동맹국의 상대 효과', j[1]); mkc('b', '2013~16 구간 (보조)', j[0]);
    const MODEN = { all: '동맹 구분 없음', wt: '\u00D7 비동맹 가중', noally: '동맹국 제외' };
    const rows = [], keys = [];
    for (const sm of ['pacific', 'global']) for (const l of ['lag3', 'lag0']) for (const ww of Object.keys(R.f3[sm][l])) for (const m of ['all', 'wt', 'noally']) {
      const g = R.f3[sm][l][ww][m], jj = g && g.did && g.did.joint; if (!jj || jj.length < 2) continue;
      keys.push(sm === s && l === 'lag3' && ww === w && m === 'wt');
      rows.push([SN[sm], LN[l], ww === 'cap' ? '용량 비중' : '건수 비중', MODEN[m], cell(jj[0]), cell(jj[1]), cell((g.no_chn || [])[1])]);
    }
    el('f23-det').innerHTML = '<div class="bd"><p>표본: 미국 제외 ' + SN[s] + ' ' + f.n_countries + '개국(처치 산출 가능 ' + f.n_T + '개국), 국가-연도 ' + f.n_rows + '건(새 케이블이 있는 해만). 군집(국가) 수가 작아 p값이 거칠다. 비동맹 고의존국 = 처치값이 0보다 큰 비동맹국(' + f.grp.treated_in.join(', ') + '), 비교국 = 나머지(동맹국과 처치값 0인 나라).</p>' +
      '<p>계수가 양인 것은 비동맹 고의존국이 비미국 노선을 새로 늘렸다는 뜻이 아니라 비교국보다 덜 줄었다는 뜻이다. ' + (f.grp.treated[0][0] >= 0.995 ? '이 나라들은 2009~12년 신규 케이블이 이미 모두 비미국 노선이라 더 늘 여지가 없었다. ' : '') + '집단 평균은 국가-연도 단순 평균이고, 상대 효과는 처치 강도 10%p당 값이다. RFS 원본으로 바꾸면 비동맹 가중 효과는 음이고 유의하지 않다(아래 표).</p>' +
      '<p>처치 강도 T = 개통(결정) 연도 ' + R.t_window[0] + '~' + R.t_window[1] + '년 케이블 가운데 미국에 닿는 비중(' + CFG[s][1] + ', 그 구간 케이블 ' + R.min_cables_T + '건 이상인 국가만, 중앙값 ' + (f.T_median * 100).toFixed(0) + '%). 실측 대미 트래픽이 없어 쓴 대리변수다. 기준 구간(2011~12년)보다 앞선 구간으로 고정해 T와 기준값이 같은 해에서 나오는 기계적 내생성을 없앴다. 비동맹 가중 = 미국 집단방위조약 당사국(국무부 2017-01 목록, ' + R.ally_n + '개국)인 나라의 T를 0으로 둔 것(처치 표본의 동맹국 ' + f.ally_in.length + '개: ' + (f.ally_in.join(', ') || '없음') + ').</p>' +
      '<p>종속변수 = 그해 새로 개통한 케이블 중 미국에 닿지 않는 비중(2013년 이전 평균 ' + (f.mean_pre * 100).toFixed(0) + '%, 이후 ' + (f.mean_post * 100).toFixed(0) + '%). 표본이 작아 2년 구간으로 묶었고 기준 구간이 0이다(이 구간에 신규 케이블이 없으면 가장 가까운 이전 구간). 처치 산출 구간(2000~2008년)의 종속변수는 T를 만든 케이블과 같은 자료라 기계적 상관이 있어 그림과 DiD에서 뺐다. 시차: RFS-3년 보정(요청 지정 가정, 개통 연도에서 3년 앞당긴 해를 결정 시점으로 봄). 카드의 두 계수는 2013~16년과 2017년 이후 더미를 한 모형에 함께 넣은 DiD다.</p>' +
      '<p>민감도: 시차, 처치 기준, 동맹 구분을 바꾼 전체 설정의 DiD 계수(굵게 = 위 그림 설정).</p>' +
      table(['표본', '시차', '처치', '동맹 구분', '2013~16', '2017+', '2017+ (중국 제외)'], rows, keys.indexOf(true)) + '</div>';
  }
  tog('f23-s', [['pacific', '태평양'], ['global', '전 세계']], 'pacific', draw);
  draw('pacific');
})();
})();
"""


def _panel(title: str, inner: str) -> str:
    return subsea_figs._panel(title, inner)


def _det(i: str) -> str:
    return f'<details class="f2-det"><summary>방법론\u00b7표본 상세 보기</summary><div id="{i}"></div></details>'


def build(out: Path) -> list[dict]:
    if not RESULT.is_file():
        return []
    R = json.loads(RESULT.read_text(encoding="utf-8"))
    (out / "subsea_figs2.json").write_text(json.dumps(R, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    script = JS.replace("__R__", json.dumps(R, ensure_ascii=False, separators=(",", ":")))
    lead = '<ul class="f2-lead" id="f2-lead"></ul>'
    f21 = ('<p class="f2-sum" id="f21-sum"></p><div class="f2-lg" id="f21-lg"></div><p class="f2-cap">세로축: 누적 설계용량(Tbps)</p>'
           '<div class="f2-fig"><svg id="f21" viewBox="0 0 1116 470" role="img" aria-label="미중 실제 용량과 기대 용량"></svg></div>' + _det("f21-det"))
    f22 = ('<p class="f2-sum" id="f22-sum"></p><div class="f2-bar"><div class="f2-tg" id="f22-s"></div></div><div class="f2-lg" id="f22-lg"></div>'
           '<p class="f2-cap">세로축: GDP 곱이 클수록 새 직결이 생길 확률(%p, ln GDP곱 1 상승당), 가로축: 5년 창 끝 연도</p>'
           '<div class="f2-fig"><svg id="f22" viewBox="0 0 1116 400" role="img" aria-label="GDP 계수와 95% 신뢰구간"></svg></div>' + _det("f22-det"))
    f23 = ('<p class="f2-sum" id="f23-sum"></p><div class="f2-bar"><div class="f2-tg" id="f23-s"></div></div><div class="f2-lg" id="f23-lg"></div>'
           '<p class="f2-cap" id="f23-cap"></p>'
           '<div class="f2-fig"><svg id="f23" viewBox="0 0 1116 420" role="img" aria-label="이벤트 스터디"></svg></div>'
           '<div class="f2-did" id="f23-did"></div>' + _det("f23-det"))
    srcs = ('<div class="sf-src">'
            '<p><span class="sf-n">케이블</span><a href="https://www.submarinecablemap.com/" target="_blank" rel="noopener">TeleGeography Submarine Cable Map, API v3 cable/all(2026-12-21 수집, CC BY-NC-SA 3.0). 착지국은 주권국으로 묶음(괌, 북마리아나, 미령 사모아, 미령 버진아일랜드는 미국, 홍콩은 중국)</a></p>'
            '<p><span class="sf-n">용량</span>패널 3 태평양 망의 케이블별 설계 용량(Tbps, 상한). 2000년 이후 개통분 79건 중 71건에 용량 있음</p>'
            '<p><span class="sf-n">GDP</span><a href="https://www.imf.org/external/datamapper/NGDPD@WEO" target="_blank" rel="noopener">IMF DataMapper, NGDPD(명목 GDP, 십억 달러, WEO), 2026-12-21 수집. 추정과 전망 포함</a></p>'
            '<p><span class="sf-n">거리</span><a href="https://api.worldbank.org/v2/country?format=json&amp;per_page=400" target="_blank" rel="noopener">World Bank API v2, 수도 위도와 경도(대만은 타이베이 좌표 직접 입력)</a></p>'
            '<p><span class="sf-n">이상점</span><a href="https://doi.org/10.7910/DVN/LEJUQZ" target="_blank" rel="noopener">Bailey, Strezhnev, Voeten, UN General Assembly Ideal Points, Harvard Dataverse(CC0), IdealPointFP, 2025년까지. 대만은 없음(접힌 표의 상호작용에만 사용)</a></p>'
            '<p><span class="sf-n">동맹</span><a href="http://www.state.gov/s/l/treaty/collectivedefense" target="_blank" rel="noopener">U.S. Department of State, U.S. Collective Defense Arrangements(2017-01-20 판): 북대서양조약, ANZUS, 필리핀, SEATO, 일본, 한국, 리오조약 당사국. 시점은 이 목록으로 고정</a></p>'
            '<p><span class="sf-n">계산</span>subsea_figs2_prep.py(표준 라이브러리만 사용)가 위 자료로 회귀와 잔차를 계산해 data/seed/subsea_figs2_result_20261221.json 을 만든다. 화면은 그 JSON 만 그린다</p>'
            '</div>')
    body = (_panel("시장 논리가 지배하는 세계에서 미중 쌍만의 선택적 안보화", lead)
            + _panel("미중 직결 용량: 실제 대비 기대", f21)
            + _panel("전 세계 해저케이블의 GDP 기준선", f22)
            + _panel("2017년 이후 비동맹국과 비교국의 비미국 노선 격차", f23)
            + _panel("출처", srcs)
            + "<script>" + script + "</script>")
    print(f"[subsea_figs2] 그림 3개, 표본 {len(R['f2'])}종")
    return [{"file": "subsea_figs2.html", "panel": "3", "title": "해저케이블 그림 2 · SKL", "hero": subsea_site.hero("subsea_figs2.html", TITLE, TAGS),
             "head": "\n" + STYLE, "body": body, "current": "subsea_figs2.html", "asof": R["as_of"]}]
