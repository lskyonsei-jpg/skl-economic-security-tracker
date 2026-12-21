"""해저케이블 그림(틀은 publish_site.page()). 패널 3 Subsea Cables 의 세 번째 쪽 subsea_figs.html.

- 그림 1: 미국과 태평양 11개국 쌍의 같은 해 통화량 비중(가로)과 직결 케이블 설계용량 비중(세로). 2005~2013년, 두 축은 모든 연도에서 같다.
  1-A 는 연도 슬라이더(움직임), 1-B 는 아홉 해를 같은 축으로 나란히 놓은 그림.
- 그림 2: 미국과 중국의 정책 선언, 결정, 개통 연표(1996~2030년). 점을 누르면 그 사건의 원자료(공문서, 공식 발표) 링크가 아래에 열린다.
자료: data/seed/subsea_figs_20261221.json(FCC 연도별 통화량, 사건과 원자료 링크), subsea_pacific_20261217.json(케이블), subsea_uscn_20261219.json(TeleGeography id).
산식과 한계는 코드북 {#subsea_figs}. 그림은 브라우저에서 SVG 로 그린다. 글은 제목과 아래 두 줄뿐이다.
"""
from __future__ import annotations

import html
import json
import re
from datetime import date
from pathlib import Path

import subsea_site

HERE = Path(__file__).resolve().parent
SEED = HERE / "data" / "seed" / "subsea_figs_20261221.json"
PACIFIC = HERE / "data" / "seed" / "subsea_pacific_20261217.json"
USCN = HERE / "data" / "seed" / "subsea_uscn_20261219.json"
TG = "https://www.submarinecablemap.com/submarine-cable/"

TITLE = "해저케이블 그림"
TAGS = ["해저케이블 네트워크의 안보화", "미중 클럽 간 분절화", "연결국가의 부상"]

STYLE = """<style>
.sc-tags { display: flex; flex-wrap: wrap; gap: 6px 22px; }
.sf-fig svg { display: block; width: 100%; height: auto; }
.sf-fig svg text { font-family: var(--font); }
.sf-ctl { display: flex; align-items: center; gap: 18px; margin-top: 6px; }
.sf-yr { font-size: 34px; font-weight: 300; font-variant-numeric: tabular-nums; width: 92px; letter-spacing: -.02em; color: var(--title); }
.sf-ctl input[type=range] { flex: 1; accent-color: #ff5a5f; }
.sf-play { width: 40px; height: 40px; border-radius: 50%; border: 1px solid var(--line-strong); background: transparent; color: var(--ink); cursor: pointer; font-size: 14px; line-height: 1; }
.sf-play:hover { border-color: var(--ink-2); }
.sf-note { margin: 14px 0 0; color: var(--muted); font-size: 13px; line-height: 1.6; }
.sf-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px 10px; }
.sf-grid svg { display: block; width: 100%; height: auto; }
.sf-src p { margin: 0 0 8px; line-height: 1.7; }
.sf-src h4 { margin: 14px 0 6px; font-size: 14px; color: var(--ink-2); font-weight: 600; }
.sf-src .sf-n { color: var(--muted); font-size: 12px; margin-right: 8px; font-variant-numeric: tabular-nums; }
.sf-det { margin-top: 18px; padding: 18px 22px; border: 1px solid var(--line-strong); border-radius: 12px; background: var(--surface); min-height: 128px; }
.sf-det .tg { font-family: var(--mono); font-size: 12px; letter-spacing: .5px; color: var(--muted); }
.sf-det h4 { margin: 6px 0 8px; font-size: 17px; font-weight: 600; color: var(--title); line-height: 1.45; }
.sf-det p { margin: 0 0 12px; color: var(--ink-2); line-height: 1.7; font-size: 14.5px; }
.sf-det ul { list-style: none; margin: 0; padding: 0; display: grid; gap: 6px; }
.sf-det li a { display: flex; gap: 10px; align-items: baseline; color: var(--ink); font-size: 14px; line-height: 1.5; }
.sf-det li a:hover { text-decoration: none; color: var(--mint); }
.sf-det li .k { flex: none; font-family: var(--mono); font-size: 11.5px; padding: 1px 8px; border: 1px solid var(--line-strong); border-radius: 999px; color: var(--ink-2); white-space: nowrap; }
.sf-det li .u { flex: none; color: var(--muted); }
#sf2 .hit { cursor: pointer; }
#sf2 .hit:focus-visible { outline: none; }
</style>"""


def _panel(title: str, inner: str) -> str:
    return ('<section class="section"><div class="wrap"><div class="panel"><div class="panel-head"><span class="panel-title">'
            + html.escape(title) + '</span></div><div class="panel-body">' + inner + "</div></div></div></section>")


def _hero() -> str:
    return subsea_site.hero("subsea_figs.html", TITLE, TAGS)


def _t(d: str) -> float:
    """'YYYY-MM-DD' 또는 'YYYY-MM'(15일로 본다) -> 소수 연도."""
    p = [int(x) for x in d.split("-")]
    dd = date(p[0], p[1], p[2] if len(p) > 2 else 15)
    return round(p[0] + (dd.timetuple().tm_yday - 1) / 365, 3)


def fig1_data(cables: list, fcc: dict) -> dict:
    """같은 해의 x, y. x = 그 해 11개국 합 대비 쌍 통화량 비중(%), 미국 청구 분과 외국 청구 분의 합.
    y = 그 해까지 개통한 미국-상대국 직결 케이블 설계용량 합(Tbps)이 11개국 합에서 차지하는 비중(%). 직결 = 두 나라가 모두 major 착지국.
    설계 용량이 없는 케이블은 합에서 뺀다. 이 자료는 2000년 이후 개통분만 담는다(상한, 2000년 이전 개통분 제외)."""
    years = fcc["years"]
    names = list(fcc["pairs"])
    mins = {c: [sum(fcc["pairs"][c][str(y)]) for y in years] for c in names}
    cap = {c: [sum(k["tbps"] for k in cables if "미국" in k["major"] and c in k["major"] and k["rfs"] <= y and k.get("tbps") is not None) for y in years] for c in names}
    out = []
    tot_m = [sum(mins[c][i] for c in names) for i in range(len(years))]
    tot_c = [sum(cap[c][i] for c in names) for i in range(len(years))]
    for c in names:
        out.append({"c": c,
                    "x": [round(mins[c][i] / tot_m[i] * 100, 3) for i in range(len(years))],
                    "y": [round(cap[c][i] / tot_c[i] * 100, 3) if tot_c[i] > 0 else 0 for i in range(len(years))],
                    "m": [round(mins[c][i] / 1e6) for i in range(len(years))],
                    "tb": [round(cap[c][i], 2) for i in range(len(years))]})
    return {"years": years, "pairs": out}


def fig2_data(cables: list, tg: dict, events: list) -> dict:
    def cab(k: dict, lane: str) -> dict:
        other = "중국" if lane == "us" else "미국"
        src = k.get("src") or ""
        return {"n": k["name"], "y": k["rfs"], "w": other in k["major"], "tb": k.get("tbps"), "ma": k["major"],
                "src": src, "tg": (TG + tg[k["name"]]) if k["name"] in tg else ""}
    us = [cab(k, "us") for k in cables if "미국" in k["major"]]
    cn = [cab(k, "cn") for k in cables if "중국" in k["major"]]
    evs = []
    for e in events:
        d = dict(e)
        d["t"] = _t(e["date"])
        if e.get("date2"):
            d["t2"] = _t(e["date2"])
        if e.get("lt"):
            d["lt"] = _t(e["lt"])
        evs.append(d)
    return {"us": us, "cn": cn, "events": evs}


JS = r"""
(function () {
const D1 = __D1__, D2 = __D2__;
const NS = 'http://www.w3.org/2000/svg';
function mk(p, n, a, txt) { const e = document.createElementNS(NS, n); for (const k in a) if (a[k] != null) e.setAttribute(k, a[k]); p.appendChild(e); if (txt != null) e.textContent = txt; return e; }
const MUT = '#7c8798', GRID = '#1b2331', INK2 = '#a9b3c2', BLUE = '#5aa9ff', RED = '#ff5a5f', OTH = '#8fa6cf';
const Y0 = D1.years[0], N = D1.years.length, lg = Math.log10;
const AMIN = 0.5, AMAX = 100;   // 모든 연도, 가로와 세로가 같은 축(로그)

// ---------- 그림 1: 공통 ----------
function scale(PX, PY, S) {
  const f = v => (lg(Math.max(v, AMIN)) - lg(AMIN)) / (lg(AMAX) - lg(AMIN));
  return { x: v => PX + f(v) * S, y: v => v > 0 ? PY + S - f(v) * S : PY + S + 22 };
}
function frame(s, sc, PX, PY, S, fs) {
  const ticks = fs.small ? [1, 10, 100] : [0.5, 1, 2, 5, 10, 20, 50, 100];
  for (const v of ticks) {
    mk(s, 'line', { x1: sc.x(v), x2: sc.x(v), y1: PY, y2: PY + S, stroke: GRID });
    mk(s, 'line', { x1: PX, x2: PX + S, y1: sc.y(v), y2: sc.y(v), stroke: GRID });
    mk(s, 'text', { x: sc.x(v), y: PY + S + fs.dx, fill: MUT, 'font-size': fs.t, 'text-anchor': 'middle' }, v + '%');
    mk(s, 'text', { x: PX - 8, y: sc.y(v) + fs.t * .35, fill: MUT, 'font-size': fs.t, 'text-anchor': 'end' }, v + '%');
  }
  mk(s, 'line', { x1: PX, x2: PX + S, y1: PY + S + 22, y2: PY + S + 22, stroke: '#2a3447', 'stroke-dasharray': '3 4' });
  mk(s, 'text', { x: PX - 8, y: PY + S + 22 + fs.t * .35, fill: MUT, 'font-size': fs.t, 'text-anchor': 'end' }, '0');
  mk(s, 'line', { x1: sc.x(AMIN), y1: sc.y(AMIN), x2: sc.x(AMAX), y2: sc.y(AMAX), stroke: '#5b6c97', 'stroke-width': 1.3, 'stroke-dasharray': '2 5' });
  mk(s, 'rect', { x: PX, y: PY, width: S, height: S, fill: 'none', stroke: '#2a3447' });
}

// ---------- 그림 1-A: 연도 슬라이더 ----------
(function () {
  const s = document.getElementById('sf1'), PX = 120, PY = 20, S = 520, sc = scale(PX, PY, S);
  frame(s, sc, PX, PY, S, { t: 13, dx: 46 });
  mk(s, 'text', { x: PX + S / 2, y: PY + S + 76, fill: INK2, 'font-size': 15, 'text-anchor': 'middle' }, '통화량 비중');
  mk(s, 'text', { x: 34, y: PY + S / 2, fill: INK2, 'font-size': 15, 'text-anchor': 'middle', transform: 'rotate(-90 34 ' + (PY + S / 2) + ')' }, '직결 용량 비중');
  const gD = mk(s, 'g', {}), gR = mk(s, 'g', {});
  const rg = document.getElementById('sf1-rg'), yr = document.getElementById('sf1-yr'), pb = document.getElementById('sf1-pb');
  function at(p, f) {
    const i0 = Math.max(0, Math.min(N - 1, Math.floor(f - Y0))), i1 = Math.min(N - 1, i0 + 1), w = f - Y0 - i0;
    const X = i => sc.x(p.x[i]), Yv = i => sc.y(p.y[i]);
    return [X(i0) + (X(i1) - X(i0)) * w, Yv(i0) + (Yv(i1) - Yv(i0)) * w];
  }
  function rank(arr, i) { return arr.map((v, k) => [v, k]).sort((a, b) => b[0] - a[0]).map(a => a[1]).indexOf(i) + 1; }
  function draw(f) {
    gD.innerHTML = ''; gR.innerHTML = '';
    const cn = D1.pairs.findIndex(p => p.c === '중국'), pos = D1.pairs.map(p => at(p, f));
    // 중국 궤적(지나온 해)
    const lastI = Math.min(N - 1, Math.floor(f - Y0)), pts = [];
    for (let i = 0; i <= lastI; i++) pts.push([sc.x(D1.pairs[cn].x[i]), sc.y(D1.pairs[cn].y[i])]);
    pts.push(pos[cn]);
    mk(gD, 'text', { x: pts[0][0] + 8, y: pts[0][1] + 20, fill: MUT, 'font-size': 12 }, Y0);
    if (pts.length > 1) mk(gD, 'polyline', { points: pts.map(q => q.join(',')).join(' '), fill: 'none', stroke: RED, 'stroke-width': 1.6, opacity: .45 });
    for (let i = 0; i <= lastI; i++) { const q = pts[i]; mk(gD, 'circle', { cx: q[0], cy: q[1], r: 3, fill: RED, opacity: .6 }); }
    // 점과 이름: 오른쪽, 왼쪽, 위, 아래 순으로 겹치지 않는 자리를 고른다
    const order = D1.pairs.map((p, k) => k).sort((a, b) => (a === cn) - (b === cn) || pos[a][1] - pos[b][1] || pos[a][0] - pos[b][0]);
    const placed = [];
    const hitDot = (x0, x1, y0, y1) => pos.some(q => q[0] + 9 > x0 && q[0] - 9 < x1 && q[1] + 9 > y0 && q[1] - 9 < y1);
    for (const k of order) {
      const p = D1.pairs[k], q = pos[k], isC = k === cn, fs = isC ? 17 : 14, w = p.c.length * fs * 0.95 + 4, r = isC ? 10 : 7;
      const dc = mk(gD, 'circle', { cx: q[0], cy: q[1], r: r, fill: isC ? RED : OTH, opacity: isC ? 1 : .92 }); mk(dc, 'title', {}, p.c + ': 통화량 ' + p.x[Math.round(f - Y0)].toFixed(1) + '%, 직결 용량 ' + p.y[Math.round(f - Y0)].toFixed(1) + '%');
      const cand = [[r + 5, fs * .35, 'start'], [-(r + 5), fs * .35, 'end'], [0, -(r + 6), 'middle'], [0, r + fs + 2, 'middle'], [r + 5, -(r + 4), 'start'], [-(r + 5), -(r + 4), 'end'], [r + 5, r + fs, 'start'], [-(r + 5), r + fs, 'end']];
      let best = cand[0];
      for (const c of cand) {
        const x0 = c[2] === 'start' ? q[0] + c[0] : c[2] === 'end' ? q[0] + c[0] - w : q[0] - w / 2, y0 = q[1] + c[1] - fs;
        if (x0 < PX - 4 || x0 + w > 1090 || y0 + fs + 2 > PY + S + 30) continue;
        if (!placed.some(b => x0 < b[2] && x0 + w > b[0] && y0 < b[3] && y0 + fs + 2 > b[1]) && !hitDot(x0, x0 + w, y0, y0 + fs + 2)) { best = c; break; }
      }
      const x0 = best[2] === 'start' ? q[0] + best[0] : best[2] === 'end' ? q[0] + best[0] - w : q[0] - w / 2;
      placed.push([x0, q[1] + best[1] - fs, x0 + w, q[1] + best[1] + 2]);
      mk(gD, 'text', { x: q[0] + best[0], y: q[1] + best[1], fill: isC ? '#ff8a8e' : '#c3d0ea', 'font-size': fs, 'font-weight': isC ? 600 : 400, 'text-anchor': best[2] }, p.c);
    }
    // 중국 읽기값(정수 연도에 맞춘 값)
    const i = Math.max(0, Math.min(N - 1, Math.round(f - Y0))), P = D1.pairs[cn];
    gR.innerHTML = '';
    mk(gR, 'text', { x: 740, y: 70, fill: '#ff8a8e', 'font-size': 26, 'font-weight': 600 }, '중국');
    const rows = [['통화량 비중', P.x[i].toFixed(1) + '%', '11개국 중 ' + rank(D1.pairs.map(q => q.x[i]), cn) + '위'], ['직결 용량 비중', P.y[i].toFixed(1) + '%', '11개국 중 ' + rank(D1.pairs.map(q => q.y[i]), cn) + '위'], ['직결 용량', P.tb[i].toFixed(1) + ' Tbps', '']];
    rows.forEach((r, j) => { const y = 130 + j * 108; mk(gR, 'text', { x: 740, y: y, fill: MUT, 'font-size': 14 }, r[0]); mk(gR, 'text', { x: 740, y: y + 36, fill: '#f5f8fc', 'font-size': 34, 'font-weight': 300 }, r[1]); if (r[2]) mk(gR, 'text', { x: 740, y: y + 62, fill: INK2, 'font-size': 14 }, r[2]); });
    yr.textContent = Math.round(f);
  }
  let cur = +rg.value, tgt = cur, raf = 0, t0 = 0, from = cur, dur = 0;
  function go(y) { from = cur; tgt = y; t0 = performance.now(); dur = 450 + 120 * Math.abs(tgt - from); if (!raf) raf = requestAnimationFrame(step); }
  function step(ts) { const p = Math.min(1, (ts - t0) / dur), e = p < .5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2; cur = from + (tgt - from) * e; draw(cur); if (p < 1) raf = requestAnimationFrame(step); else { raf = 0; cur = tgt; draw(cur); } }
  let timer = 0;
  function stop() { clearInterval(timer); timer = 0; pb.textContent = '\u25B6'; }
  rg.oninput = () => { stop(); go(+rg.value); };
  pb.onclick = () => {
    if (timer) return stop();
    pb.textContent = '\u275A\u275A';
    if (+rg.value >= Y0 + N - 1) { rg.value = Y0; cur = Y0; draw(cur); }
    timer = setInterval(() => { if (+rg.value >= Y0 + N - 1) return stop(); rg.value = +rg.value + 1; go(+rg.value); }, 900);
  };
  draw(cur);
})();

// ---------- 그림 1-B: 아홉 해 나란히(같은 축) ----------
(function () {
  const host = document.getElementById('sf1-grid'), W = 372, H = 352, PX = 62, PY = 34, S = 280, sc = scale(PX, PY, S);
  D1.years.forEach((yv, i) => {
    const s = mk(host, 'svg', { viewBox: '0 0 ' + W + ' ' + H, role: 'img', 'aria-label': yv + '년' });
    frame(s, sc, PX, PY, S, { t: 10.5, dx: 40, small: true });
    mk(s, 'text', { x: PX, y: 22, fill: '#f5f8fc', 'font-size': 20, 'font-weight': 300 }, yv);
    for (const p of D1.pairs) {
      const isC = p.c === '중국', c = mk(s, 'circle', { cx: sc.x(p.x[i]), cy: sc.y(p.y[i]), r: isC ? 7 : 5, fill: isC ? RED : OTH, opacity: isC ? 1 : .85 });
      mk(c, 'title', {}, p.c + ' ' + yv + ': 통화량 ' + p.x[i].toFixed(1) + '%, 직결 용량 ' + p.y[i].toFixed(1) + '% (' + p.tb[i].toFixed(1) + ' Tbps)');
      if (isC) mk(s, 'text', { x: sc.x(p.x[i]) + 10, y: sc.y(p.y[i]) + 4, fill: '#ff8a8e', 'font-size': 13, 'font-weight': 600 }, p.c);
    }
  });
})();

// ---------- 그림 2 ----------
(function () {
  const s = document.getElementById('sf2'), L = 120, R = 36, pw = 1116 - L - R, t0 = 1996, t1 = 2030, X = t => L + (t - t0) / (t1 - t0) * pw, yAx = 395, HH = 800;
  const det = document.getElementById('sf2-d');
  mk(s, 'rect', { x: 0, y: 20, width: 1116, height: yAx - 40 - 20 + 20, fill: 'rgba(90,169,255,.06)' });
  mk(s, 'rect', { x: 0, y: yAx + 20, width: 1116, height: HH - yAx - 40, fill: 'rgba(255,90,95,.06)' });
  for (let t = 2000; t <= 2030; t += 5) { mk(s, 'line', { x1: X(t), x2: X(t), y1: 20, y2: HH - 20, stroke: GRID }); mk(s, 'text', { x: X(t), y: yAx + 5, fill: MUT, 'font-size': 14, 'text-anchor': 'middle' }, t); }
  mk(s, 'line', { x1: L, x2: L + pw, y1: yAx, y2: yAx, stroke: '#33425f', 'stroke-width': 1.2 });
  mk(s, 'line', { x1: X(2017.3), x2: X(2017.3), y1: 20, y2: HH - 20, stroke: '#e7ecf3', 'stroke-dasharray': '3 5', opacity: .45 });
  mk(s, 'text', { x: X(2017.3) + 6, y: 38, fill: INK2, 'font-size': 13 }, '2017');
  const rows = { us: { 선언: 100, 결정: 205, 기간: 262, 개통: 352 }, cn: { 개통: 440, 결정: 575, 선언: 690 } }, colr = { us: BLUE, cn: RED }, laneName = { us: '미국', cn: '중국' };
  mk(s, 'text', { x: 20, y: 52, fill: BLUE, 'font-size': 22, 'font-weight': 600 }, '미국');
  mk(s, 'text', { x: 20, y: HH - 36, fill: RED, 'font-size': 22, 'font-weight': 600 }, '중국');
  for (const lane of ['us', 'cn']) for (const k in rows[lane]) if (k !== '기간') mk(s, 'text', { x: 112, y: rows[lane][k] + 5, fill: MUT, 'font-size': 13, 'text-anchor': 'end' }, k);
  const gL = mk(s, 'g', {}), gS = mk(s, 'g', {}), gH = mk(s, 'g', {}), reg = {};
  let halo = null;
  function host(u) { try { return new URL(u).hostname.replace(/^www\./, ''); } catch (e) { return ''; } }
  function show(key) {
    const r = reg[key]; if (!r) return;
    if (halo) halo.remove();
    halo = r.band ? mk(gS, 'rect', { x: r.x - 3, y: r.y - 13, width: r.w + 6, height: 26, rx: 4, fill: 'none', stroke: '#fff', 'stroke-width': 2 }) : mk(gS, 'circle', { cx: r.x, cy: r.y, r: (r.r || 7) + 6, fill: 'none', stroke: '#fff', 'stroke-width': 2 });
    const i = r.info; det.innerHTML = '';
    const a = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; det.appendChild(e); return e; };
    a('div', 'tg', i.tag); a('h4', '', i.title); if (i.desc) a('p', '', i.desc);
    const ul = a('ul', ''); (i.links || []).forEach(l => { const li = document.createElement('li'), an = document.createElement('a'); an.href = l.u; an.target = '_blank'; an.rel = 'noopener'; const k = document.createElement('span'); k.className = 'k'; k.textContent = l.k; const t = document.createElement('span'); t.textContent = l.t; const u = document.createElement('span'); u.className = 'u'; u.textContent = '\u2197'; an.append(k, t, u); li.appendChild(an); ul.appendChild(li); });
  }
  function hit(key, x, y, r, info, extra) {
    reg[key] = Object.assign({ x: x, y: y, r: r, info: info }, extra || {});
    const h = extra && extra.band ? mk(gH, 'rect', { x: x - 3, y: y - 13, width: extra.w + 6, height: 26, fill: 'transparent', class: 'hit', tabindex: 0 }) : mk(gH, 'circle', { cx: x, cy: y, r: Math.max(r + 5, 12), fill: 'transparent', class: 'hit', tabindex: 0 });
    mk(h, 'title', {}, info.title);
    h.addEventListener('click', () => show(key)); h.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); show(key); } });
  }
  const dot = (t, y, c, o) => { o = o || {}; mk(gS, 'circle', { cx: X(t), cy: y, r: o.r || 6, fill: o.hollow ? 'none' : c, stroke: c, 'stroke-width': o.hollow ? 1.5 : 0, 'stroke-dasharray': o.dash ? '2 2' : null, opacity: o.op || 1 }); };
  const diam = (t, y, c, hollow) => { const x = X(t); mk(gS, 'path', { d: 'M' + x + ' ' + (y - 8) + ' L' + (x + 8) + ' ' + y + ' L' + x + ' ' + (y + 8) + ' L' + (x - 8) + ' ' + y + ' Z', fill: hollow ? 'none' : c, stroke: c, 'stroke-width': 1.6 }); };
  const tri = (t, y, c) => { const x = X(t); mk(gS, 'path', { d: 'M' + x + ' ' + (y - 8) + ' L' + (x + 8) + ' ' + (y + 7) + ' L' + (x - 8) + ' ' + (y + 7) + ' Z', fill: 'none', stroke: c, 'stroke-width': 1.6 }); };
  // 케이블 개통: 해마다 쌓는다(축에서 바깥쪽으로 쌓지 않고 안쪽으로). 누르면 케이블 정보와 출처.
  function cables(arr, lane, y, dir) {
    const cnt = {}, c = colr[lane];
    [...arr].sort((p, q) => p.y - q.y || p.n.localeCompare(q.n)).forEach((a, idx) => {
      cnt[a.y] = (cnt[a.y] || 0) + 1; const yy = y + dir * (cnt[a.y] - 1) * 15, plan = a.y > 2026, x = X(a.y + .5);
      if (a.w) dot(a.y + .5, yy, c, { r: 7 }); else dot(a.y + .5, yy, c, { hollow: true, r: 5.5, dash: plan, op: plan ? .7 : 1 });
      const lk = []; if (a.src) lk.push({ k: '출처', t: host(a.src) + ' 원문', u: a.src }); if (a.tg) lk.push({ k: 'TeleGeography', t: '케이블 지도 항목', u: a.tg });
      hit(lane + 'c' + idx, x, yy, a.w ? 7 : 5.5, { tag: laneName[lane] + ' 개통 ' + a.y + (plan ? ' (계획)' : ''), title: a.n,
        desc: (a.tb != null ? '설계 용량 ' + a.tb + ' Tbps(상한). ' : '설계 용량 미공개. ') + '착지: ' + a.ma.join(', ') + '(태평양 12개국 범위).' + (a.w ? ' 미국과 중국을 직접 잇는다.' : ''), links: lk });
    });
  }
  cables(D2.us, 'us', rows.us.개통, -1); cables(D2.cn, 'cn', rows.cn.개통, 1);
  // 사건: 같은 줄 안에서 이름이 겹치면 바깥쪽으로 단을 올린다(점에서 이름까지 가는 선)
  const tw = str => [...str].reduce((a, ch) => a + (ch.charCodeAt(0) > 255 ? 13.6 : 7.4), 0);
  const groups = {};
  for (const e of D2.events) (groups[e.lane + e.row] ||= []).push(e);
  for (const g in groups) {
    const list = groups[g].sort((a, b) => a.t - b.t), e0 = list[0], lane = e0.lane, out = lane === 'us' ? -1 : 1, c = colr[lane], tiers = [];
    for (const e of list) {
      const y = rows[lane][e.row === '기간' ? '기간' : e.row] + (e.row === '개통' && lane === 'cn' ? 40 : 0), x = X(e.t);
      if (e.shape === 'dot') dot(e.t, y, c); else if (e.shape === 'diamond') diam(e.t, y, c, false); else if (e.shape === 'hdiamond') diam(e.t, y, c, true); else if (e.shape === 'tri') tri(e.t, y, c);
      else if (e.shape === 'band') mk(gS, 'rect', { x: X(e.t), y: y - 9, width: X(e.t2) - X(e.t), height: 18, fill: 'none', stroke: c, 'stroke-width': 1.5, 'stroke-dasharray': '4 3' });
      if (e.label) {
        const w = tw(e.label) + 6, cx = e.shape === 'band' ? (X(e.t) + X(e.t2)) / 2 : x;
        const dirL = e.shape === 'band' ? 1 : out, cs = e.shape === 'band' ? [cx - w / 2] : [cx - w / 2, x - 8, x + 8 - w];
        let x0 = 0, k = 0, ok = false;
        for (k = 0; k < 8 && !ok; k++) for (const c of cs) { x0 = Math.max(4, Math.min(1112 - w, c)); if (!(tiers[k] || []).some(b => x0 < b[1] + 10 && x0 + w > b[0] - 10)) { ok = true; break; } }
        k--;
        (tiers[k] ||= []).push([x0, x0 + w]);
        const ly = y + dirL * (e.shape === 'band' ? 26 : 24) + dirL * k * 19 + (dirL > 0 ? 4 : 0);
        if (e.shape !== 'band') mk(gL, 'line', { x1: x, x2: x, y1: y + dirL * 10, y2: ly + (dirL > 0 ? -14 : 4), stroke: c, opacity: .4, 'stroke-width': 1 });
        mk(gL, 'text', { x: x0, y: ly, fill: c === BLUE ? '#9cc8ff' : '#ff8a8e', 'font-size': 13.5 }, e.label);
      }
      const info = { tag: laneName[lane] + ' ' + e.row + ' ' + e.date + (e.date2 ? ' ~ ' + e.date2 : ''), title: e.title, desc: e.desc, links: e.links };
      if (e.shape === 'band') hit(e.id, X(e.t), y, 9, info, { band: true, w: X(e.t2) - X(e.t) }); else hit(e.id, x, y, 8, info);
    }
  }
  show('ud4');
})();
})();
"""


def build(out: Path) -> list[dict]:
    if not (SEED.is_file() and PACIFIC.is_file()):
        return []
    seed = json.loads(SEED.read_text(encoding="utf-8"))
    pac = json.loads(PACIFIC.read_text(encoding="utf-8"))
    tg = {}
    if USCN.is_file():
        tg = {c["name"]: c["id"] for c in json.loads(USCN.read_text(encoding="utf-8"))["cables"]}
    cables = pac["cables"]
    d1 = fig1_data(cables, seed["fcc"])
    d2 = fig2_data(cables, tg, seed["events"])
    (out / "subsea_figs.json").write_text(json.dumps({"as_of": seed["as_of"], "fig1": d1, "fig2": d2, "fcc": seed["fcc"]}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    script = JS.replace("__D1__", json.dumps(d1, ensure_ascii=False, separators=(",", ":"))).replace("__D2__", json.dumps(d2, ensure_ascii=False, separators=(",", ":")))

    fig1a = ('<div class="sf-fig"><svg id="sf1" viewBox="0 0 1116 660" role="img" aria-label="같은 해 통화량 비중 대 직결 용량 비중"></svg></div>'
             '<div class="sf-ctl"><button class="sf-play" id="sf1-pb" type="button" aria-label="재생">\u25B6</button>'
             '<div class="sf-yr" id="sf1-yr">2013</div>'
             f'<input id="sf1-rg" type="range" min="{d1["years"][0]}" max="{d1["years"][-1]}" step="1" value="{d1["years"][-1]}"></div>'
             '<p class="sf-note">가로와 세로는 같은 해의 값이다. 두 축은 모든 연도에서 같다(로그, 0.5~100%). 점선은 통화량 비례, 맨 아래 점선은 직결 용량 0.<br>'
             '통화량: 미국 청구와 외국 청구 분의 합(음성, FCC). 용량: 2000년 이후 개통한 직결 케이블 설계용량(상한).</p>')
    fig1b = '<div class="sf-grid" id="sf1-grid"></div><p class="sf-note">연도별 같은 그림. 축은 위 그림과 같다. 빨간 점이 중국.</p>'
    fig2 = ('<div class="sf-fig"><svg id="sf2" viewBox="0 0 1116 800" role="img" aria-label="정책 선언, 결정, 개통 연표"></svg></div>'
            '<div class="sf-det" id="sf2-d" aria-live="polite"></div>'
            '<p class="sf-note">점을 누르면 원자료가 아래에 열린다. 채운 원: 미중 직결 케이블. 빈 원: 상대국에 닿지 않는 케이블(태평양 12개국 범위), 점선은 2027년 이후 계획.<br>'
            '마름모: 선언, 원: 결정, 삼각형: 개통(태평양 범위 밖 PEACE), 점선 사각형: 기간. 세로 점선은 2017년.</p>')

    # 출처: 그림 1 = FCC 연도별 보고서 + 케이블 지도, 그림 2 = 사건 링크(중복 제거)
    f = seed["fcc"]
    s1 = "".join(f'<p><span class="sf-n">{y}</span><a href="{html.escape(d["url"])}" target="_blank" rel="noopener">FCC, {y} International Telecommunications Data, Table A1, {html.escape(d["id"])}</a></p>' for y, d in f["docs"].items())
    s1 += '<p><span class="sf-n">케이블</span><a href="https://www.submarinecablemap.com/" target="_blank" rel="noopener">TeleGeography Submarine Cable Map(2026-12 수집, CC BY-NC-SA 3.0)와 패널 3 태평양 망의 케이블별 설계 용량</a></p>'
    seen, s2 = set(), ""
    for e in seed["events"]:
        for l in e["links"]:
            if l["u"] in seen:
                continue
            seen.add(l["u"])
            s2 += f'<p><span class="sf-n">{html.escape(e["date"])}</span><a href="{html.escape(l["u"])}" target="_blank" rel="noopener">{html.escape(l["t"])}</a></p>'
    srcs = '<h4>그림 1 통화량 비중 대 직결 용량 비중</h4>' + s1 + '<h4>그림 2 정책 선언, 결정, 개통 연표(점을 누르면 열리는 원자료)</h4>' + s2
    body = (_panel("미국과 태평양 11개국 쌍의 같은 해 통화량 비중 대 해저케이블 직결 용량 비중(2005~2013년)", fig1a)
            + _panel("연도별 비교(같은 축)", fig1b)
            + _panel("미국과 중국의 해저케이블 정책 선언, 결정, 개통 연표(1996~2030년)", fig2)
            + _panel("출처", f'<div class="sf-src">{srcs}</div>')
            + "<script>" + script + "</script>")
    print(f"[subsea_figs] 그림 1: {len(d1['pairs'])}쌍 x {len(d1['years'])}년, 그림 2: 사건 {len(seed['events'])}건, 케이블 점 {len(d2['us'])}+{len(d2['cn'])}")
    return [{"file": "subsea_figs.html", "panel": "3", "title": "해저케이블 그림 · SKL", "hero": _hero(), "head": "\n" + STYLE,
             "body": body, "current": "subsea_figs.html", "asof": seed["as_of"]}]
