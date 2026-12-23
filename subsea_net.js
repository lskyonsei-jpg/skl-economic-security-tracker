/* 해저케이블 1번 그림: 고른 기간에 신설된 케이블의 국가망. 선 굵기 = 두 나라에 함께 닿는 케이블 수. */
function subseaAdj(D, y0, y1) {
  const n = D.id.length, deg = new Array(n).fill(0), adj = D.id.map(() => new Map());
  for (const [y, c] of D.cables) {
    if (y < y0 || y > y1) continue;
    for (const i of c) deg[i]++;
    for (const i of c) for (const j of c) if (i !== j) adj[i].set(j, (adj[i].get(j) || 0) + 1);
  }
  return { deg, adj };
}

function subseaDraw(root, D) {
  const BLUE = "#4f9bf5", RED = "#e8604c", W = 1400, US = D.id.indexOf("USA"), CN = D.id.indexOf("CHN");
  const [lo, hi] = root.querySelectorAll("input"), fill = root.querySelector(".yr-f");
  const gNet = root.querySelector("svg"), hNet = root.querySelector(".yr-h");
  const f = v => v.toFixed(1);
  const esc = s => s.replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const rad = d => 2.5 + Math.sqrt(d) * 2.3;
  const colour = i => i === US ? BLUE : i === CN ? RED : "#9aa7ba";
  const label = (x, y, i) => `<text class="k" x="${f(x)}" y="${f(y)}" text-anchor="middle" stroke="#05070a" stroke-width="5" paint-order="stroke">${esc(D.ko[i])}</text>`;
  const dot = (p, r, i, d) => `<circle cx="${f(p[0])}" cy="${f(p[1])}" r="${f(r)}" fill="${colour(i)}" stroke="#05070a" stroke-width="1.5"><title>${esc(D.ko[i] || D.en[i])} ${d}건</title></circle>`;

  function edges(net, P) {   // 같은 색과 굵기끼리 한 path 로 묶는다
    const B = new Map();
    net.adj.forEach((nb, i) => nb.forEach((w, j) => {
      if (j <= i) return;
      const us = i === US || j === US, cn = i === CN || j === CN;
      const c = us && cn ? 0 : us ? 1 : cn ? 2 : 0;
      const key = [c, Math.min(w, 9)].join();
      B.set(key, (B.get(key) || "") + `M${f(P[i][0])} ${f(P[i][1])}L${f(P[j][0])} ${f(P[j][1])}`);
    }));
    return [...B].sort().map(([k, d]) => {
      const [c, w] = k.split(",").map(Number);
      const o = c ? .6 : .2;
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

  let queued = false;
  function update() {
    const a = Math.min(+lo.value, +hi.value), b = Math.max(+lo.value, +hi.value);   // 두 점은 서로 지나갈 수 있다
    const span = lo.max - lo.min;
    fill.style.left = (a - lo.min) / span * 100 + "%";
    fill.style.right = (lo.max - b) / span * 100 + "%";
    hNet.textContent = `${a === b ? a : a + "~" + b}년 신설 ${D.cables.filter(c => c[0] >= a && c[0] <= b).length}건`;
    if (!queued) { queued = true; requestAnimationFrame(() => { queued = false; drawNet(subseaAdj(D, Math.min(+lo.value, +hi.value), Math.max(+lo.value, +hi.value))); }); }
  }
  lo.addEventListener("input", update);
  hi.addEventListener("input", update);
  update();
}
