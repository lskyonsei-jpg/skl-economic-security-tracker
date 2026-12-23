/* 해저케이블 1번 그림: 고른 기간에 신설된 케이블의 국가망과 군집.
   군집은 subsea_graph.py 와 같은 가중 Louvain(Blondel 외 2008)이다: 선 값 = 함께 닿는 케이블 수, 난수 200개 중 모듈성이 가장 높은 분할. */
function subseaAdj(D, y0, y1) {
  const n = D.id.length, deg = new Array(n).fill(0), adj = D.id.map(() => new Map());
  let count = 0;
  for (const [y, c] of D.cables) {
    if (y < y0 || y > y1) continue;
    count++;
    for (const i of c) deg[i]++;
    for (const i of c) for (const j of c) if (i !== j) adj[i].set(j, (adj[i].get(j) || 0) + 1);
  }
  return { count, deg, adj };
}

function subseaLouvain(adj0, nodes, seed) {
  let s = seed + 1;
  const rnd = () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  let g = new Map(nodes.map(v => [v, adj0[v]]));
  const member = new Map(nodes.map(v => [v, v]));
  for (;;) {
    let m2 = 0;
    const k = new Map(), com = new Map(), tot = new Map();
    for (const [v, nb] of g) { let t = 0; for (const w of nb.values()) t += w; k.set(v, t); com.set(v, v); tot.set(v, t); m2 += t; }
    if (!m2) break;
    const order = [...g.keys()];
    for (let i = order.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [order[i], order[j]] = [order[j], order[i]]; }
    let moved = false, better = true;
    while (better) {
      better = false;
      for (const v of order) {
        const cv = com.get(v), kv = k.get(v), links = new Map();
        for (const [u, w] of g.get(v)) if (u !== v) { const c = com.get(u); links.set(c, (links.get(c) || 0) + w); }
        tot.set(cv, tot.get(cv) - kv);
        let best = cv, gain = (links.get(cv) || 0) - tot.get(cv) * kv / m2;
        for (const [c, w] of links) { const q = w - tot.get(c) * kv / m2; if (q > gain + 1e-12) { best = c; gain = q; } }
        tot.set(best, tot.get(best) + kv);
        if (best !== cv) { com.set(v, best); better = moved = true; }
      }
    }
    if (!moved) break;
    const h = new Map();
    for (const [v, nb] of g) {
      const a = com.get(v);
      if (!h.has(a)) h.set(a, new Map());
      const row = h.get(a);
      for (const [u, w] of nb) { const b = com.get(u); row.set(b, (row.get(b) || 0) + w); }
    }
    g = h;
    for (const [o, l] of member) member.set(o, com.get(l));
  }
  return member;
}

function subseaModularity(adj, nodes, part) {
  let m2 = 0;
  const tot = new Map(), inside = new Map();
  for (const v of nodes) for (const [u, w] of adj[v]) {
    const c = part.get(v);
    m2 += w; tot.set(c, (tot.get(c) || 0) + w);
    if (part.get(u) === c) inside.set(c, (inside.get(c) || 0) + w);
  }
  let q = 0;
  for (const [c, t] of tot) q += (inside.get(c) || 0) / m2 - (t / m2) ** 2;
  return q;
}

function subseaClusters(net, tries = 200) {
  const nodes = net.deg.map((d, i) => d ? i : -1).filter(i => i >= 0);
  let best = null, bq = -Infinity;
  for (let i = 0; i < tries; i++) {
    const p = subseaLouvain(net.adj, nodes, i), q = Math.round(subseaModularity(net.adj, nodes, p) * 1e9) / 1e9;
    if (q > bq) { bq = q; best = p; }
  }
  const groups = new Map();
  for (const v of nodes) { const c = best.get(v); if (!groups.has(c)) groups.set(c, []); groups.get(c).push(v); }
  return { q: bq, groups: [...groups.values()] };
}

function subseaDraw(root, D) {
  const BLUE = "#4f9bf5", RED = "#e8604c", W = 1400, US = D.id.indexOf("USA"), CN = D.id.indexOf("CHN");
  const [lo, hi] = root.querySelectorAll("input"), fill = root.querySelector(".yr-f");
  const [gNet, gClu] = root.querySelectorAll("svg"), [hNet] = root.querySelectorAll(".yr-h");
  const f = v => v.toFixed(1);
  const esc = s => s.replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const rad = d => 2.5 + Math.sqrt(d) * 2.3;
  const colour = i => i === US ? BLUE : i === CN ? RED : "#9aa7ba";
  const label = (x, y, i) => `<text class="k" x="${f(x)}" y="${f(y)}" text-anchor="middle" stroke="#05070a" stroke-width="5" paint-order="stroke">${esc(D.ko[i])}</text>`;
  const dot = (p, r, i, d) => `<circle cx="${f(p[0])}" cy="${f(p[1])}" r="${f(r)}" fill="${colour(i)}" stroke="#05070a" stroke-width="1.5"><title>${esc(D.ko[i] || D.en[i])} ${d}건</title></circle>`;

  function edges(net, P, where) {   // 같은 색과 굵기끼리 한 path 로 묶는다
    const B = new Map();
    net.adj.forEach((nb, i) => nb.forEach((w, j) => {
      if (j <= i) return;
      const us = i === US || j === US, cn = i === CN || j === CN;
      const c = us && cn ? 0 : us ? 1 : cn ? 2 : 0, far = where && where[i] !== where[j] ? 1 : 0;
      const key = [c, Math.min(w, 9), far].join();
      B.set(key, (B.get(key) || "") + `M${f(P[i][0])} ${f(P[i][1])}L${f(P[j][0])} ${f(P[j][1])}`);
    }));
    return [...B].sort().map(([k, d]) => {
      const [c, w, far] = k.split(",").map(Number);
      const o = c ? (far ? .38 : .6) : where ? (far ? .07 : .28) : .2;
      return `<path d="${d}" fill="none" stroke="${["#66738a", BLUE, RED][c]}" stroke-width="${(.2 + .6 * w).toFixed(1)}" opacity="${o}"/>`;
    }).join("");
  }
  function names(list, P, R) {   // 케이블이 많은 나라부터, 이미 놓인 이름과 겹치지 않을 때만 적는다
    const put = [], out = [];
    for (const i of list) {
      if (!D.ko[i]) continue;
      const w = D.ko[i].length * 19 / 2;
      for (const y of [P[i][1] - R[i] - 6, P[i][1] + R[i] + 21]) {
        if (put.every(b => Math.abs(b[0] - P[i][0]) > b[2] + w + 4 || Math.abs(b[1] - y) > 21)) { put.push([P[i][0], y, w]); out.push(label(P[i][0], y, i)); break; }
      }
    }
    return out.join("");
  }
  const ranked = net => net.deg.map((d, i) => i).filter(i => net.deg[i]).sort((a, b) => (b === US) - (a === US) || (b === CN) - (a === CN) || net.deg[b] - net.deg[a] || a - b);

  function drawNet(net) {
    const ix = ranked(net), R = net.deg.map(rad);
    gNet.innerHTML = edges(net, D.xy) + ix.map(i => dot(D.xy[i], R[i], i, net.deg[i])).join("") + names(ix.slice(0, 18), D.xy, R);
  }

  function drawClusters(net) {
    const { groups } = subseaClusters(net), H = 640, ix = ranked(net), rank = new Map(ix.map((v, i) => [v, i]));
    groups.forEach(g => g.sort((a, b) => rank.get(a) - rank.get(b)));
    const first = g => g.includes(US) ? 0 : g.includes(CN) ? 1 : 2;
    groups.sort((a, b) => first(a) - first(b) || b.length - a.length || a[0] - b[0]);
    let C, k = 30;   // 원의 크기 = 나라 수의 제곱근. 미국 군집은 왼쪽, 중국 군집은 오른쪽, 나머지는 겹치지 않게 가운데부터
    for (; k > 6; k -= .5) {
      C = [];
      const size = g => k * Math.sqrt(g.length) + k * .9;
      for (const g of groups) {
        const r = size(g), t = first(g);
        const home = t === 0 ? [r, H / 2] : t === 1 ? [W - r, H / 2] : [W / 2, H / 2];
        let at = null, dist = Infinity;
        for (let x = r; x <= W - r + .1; x += 10) for (let y = r; y <= H - r + .1; y += 10) {
          const d = Math.hypot(x - home[0], y - home[1]);
          if (d < dist && C.every(c => Math.hypot(c.x - x, c.y - y) >= c.r + r + 8)) { dist = d; at = [x, y]; }
        }
        if (!at) { C = null; break; }
        C.push({ x: at[0], y: at[1], r, g });
      }
      if (C) break;
    }
    const P = D.id.map(() => [0, 0]), where = [], R = net.deg.map(d => Math.min(rad(d), k * .8));
    let rings = "";
    C.forEach((c, n) => {
      const us = c.g.includes(US), cn = c.g.includes(CN);
      rings += `<circle cx="${f(c.x)}" cy="${f(c.y)}" r="${f(c.r)}" fill="${us ? "#0d1828" : cn ? "#211417" : "#10151d"}"/>`;
      const m = c.g.length, turn = (us ? Math.PI : 0) - (m - 1) * 2.39996;   // 미국은 왼쪽 끝, 중국은 오른쪽 끝에서 시작
      c.g.forEach((v, j) => {   // 케이블이 많은 나라가 바깥쪽이라 이름이 흩어진다
        const a = (m - 1 - j) * 2.39996 + turn, q = k * Math.sqrt(m - 1 - j + .3);
        P[v] = [c.x + q * Math.cos(a), c.y + q * Math.sin(a)]; where[v] = n;
      });
      if (c.g.length === 2) P[c.g[0]] = [c.x - k * .6, c.y], P[c.g[1]] = [c.x + k * .6, c.y];
    });
    const lead = [...new Set([US, CN, ...C.map(c => c.g[0]), ...ix.slice(0, 26)])].filter(i => net.deg[i]).sort((a, b) => rank.get(a) - rank.get(b));
    gClu.setAttribute("viewBox", `0 -14 ${W} ${H + 28}`);
    gClu.innerHTML = rings + edges(net, P, where) + ix.map(i => dot(P[i], R[i], i, net.deg[i])).join("") + names(lead, P, R);
  }

  let timer = 0, queued = false;
  function update(ev) {
    const a = Math.min(+lo.value, +hi.value), b = Math.max(+lo.value, +hi.value);   // 두 점은 서로 지나갈 수 있다
    const span = lo.max - lo.min;
    fill.style.left = (a - lo.min) / span * 100 + "%";
    fill.style.right = (lo.max - b) / span * 100 + "%";
    const net = subseaAdj(D, a, b);
    hNet.textContent = `${a === b ? a : a + "~" + b}년 신설 ${net.count}건`;
    if (!queued) { queued = true; requestAnimationFrame(() => { queued = false; drawNet(subseaAdj(D, Math.min(+lo.value, +hi.value), Math.max(+lo.value, +hi.value))); }); }
    clearTimeout(timer);
    timer = setTimeout(() => drawClusters(net), ev ? 160 : 0);
  }
  lo.addEventListener("input", update);
  hi.addEventListener("input", update);
  update();
}
if (typeof module !== "undefined") module.exports = { subseaAdj, subseaLouvain, subseaModularity, subseaClusters };
