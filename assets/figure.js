/* 그림 바닥의 PNG, CSV, 인용 복사 (2026-12-29). 틀은 figure.py 가 만든다. */
(() => {
  const FONT = 'https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/packages/pretendard/dist/web/variable/woff2/PretendardVariable.woff2';
  const PROPS = ['fill', 'stroke', 'stroke-width', 'stroke-dasharray', 'stroke-linecap', 'stroke-linejoin', 'opacity', 'fill-opacity', 'stroke-opacity',
    'font-family', 'font-size', 'font-weight', 'letter-spacing', 'text-anchor', 'paint-order'];
  const LEGEND = '.sx-p, .sx-r > b, .sx-lg > span, .rs-lg > span, .comp-legend > span, .legend > span';
  let font;
  const loadFont = () => font ??= fetch(FONT).then(r => r.ok ? r.blob() : Promise.reject()).then(b => new Promise(ok => {
    const f = new FileReader(); f.onload = () => ok(`@font-face{font-family:"Pretendard Variable";font-weight:45 920;src:url(${f.result}) format("woff2")}`); f.readAsDataURL(b);
  })).catch(() => '');
  const save = (blob, name) => { const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 5000); };
  const say = (b, t) => { b.dataset.label ??= b.textContent; b.textContent = t; clearTimeout(b._t); b._t = setTimeout(() => { b.textContent = b.dataset.label; }, 1800); };
  const shown = el => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  const nameOf = fig => `${document.title.split(' · ')[0]}_${fig.querySelector('.fig').textContent}`.replace(/[\\/:*?"<>|\s]+/g, '_');

  function image(svg, css) {
    const c = svg.cloneNode(true), a = [svg, ...svg.querySelectorAll('*')], b = [c, ...c.querySelectorAll('*')], r = svg.getBoundingClientRect();
    a.forEach((el, i) => { const s = getComputedStyle(el); b[i].setAttribute('style', PROPS.map(p => `${p}:${s.getPropertyValue(p)}`).join(';')); });
    c.setAttribute('xmlns', 'http://www.w3.org/2000/svg'); c.setAttribute('width', r.width); c.setAttribute('height', r.height);
    const st = document.createElementNS('http://www.w3.org/2000/svg', 'style'); st.textContent = css; c.prepend(st);
    const url = URL.createObjectURL(new Blob([new XMLSerializer().serializeToString(c)], { type: 'image/svg+xml' }));
    return new Promise((ok, no) => { const im = new Image(); im.onload = () => ok(im); im.onerror = no; im.src = url; }).finally(() => setTimeout(() => URL.revokeObjectURL(url), 5000));
  }

  async function png(fig) {
    const svgs = [...fig.querySelectorAll('.fig-body svg')].filter(shown), marks = [...fig.querySelectorAll(LEGEND)].filter(shown);
    const css = await loadFont(), ims = await Promise.all(svgs.map(s => image(s, css)));
    const rs = [...svgs, ...marks].map(e => e.getBoundingClientRect());
    const x0 = Math.min(...rs.map(r => r.left)), x1 = Math.max(...rs.map(r => r.right)), y0 = Math.min(...rs.map(r => r.top)), y1 = Math.max(...rs.map(r => r.bottom));
    const paper = fig.querySelector('.fig-body.paper');   // 논문용: 제목과 출처는 논문의 캡션에 적으므로 그림과 범례만 담는다
    const P = paper ? 16 : 36, TOP = paper ? P : 92, BOT = paper ? P : 62, W = x1 - x0 + P * 2, H = y1 - y0 + TOP + BOT, k = Math.max(2, (paper ? 4200 : 2400) / W);
    const cv = document.createElement('canvas'); cv.width = Math.round(W * k); cv.height = Math.round(H * k);
    const g = cv.getContext('2d'), root = getComputedStyle(paper || document.documentElement), tok = n => root.getPropertyValue(n).trim(), fam = tok('--font');
    g.scale(k, k); g.fillStyle = tok('--bg'); g.fillRect(0, 0, W, H); g.textBaseline = 'middle';
    const at = r => [r.left - x0 + P, r.top - y0 + TOP];
    if (!paper) {
      const no = fig.querySelector('.fig').textContent, title = fig.querySelector('.panel-title').textContent.slice(no.length);
      g.font = `400 16px ${fam}`; g.fillStyle = tok('--ink-2'); g.fillText(no, P, 30);
      g.font = `400 25px ${tok('--font-title')}`; g.fillStyle = tok('--title'); g.fillText(title, P, 58);
    }
    svgs.forEach((s, i) => { const r = s.getBoundingClientRect(), [x, y] = at(r); g.drawImage(ims[i], x, y, r.width, r.height); });
    marks.forEach(m => {
      const s = getComputedStyle(m), [x, y] = at(m.getBoundingClientRect()), h = m.getBoundingClientRect().height, i = m.querySelector('i'); let tx = x;
      if (i) {
        const q = i.getBoundingClientRect(), c = getComputedStyle(i), [ix, iy] = at(q); tx = ix + q.width + 8;
        if (c.borderTopStyle === 'dotted') { g.beginPath(); g.moveTo(ix + 1.5, iy + q.height / 2); g.lineTo(ix + q.width, iy + q.height / 2); g.strokeStyle = c.borderTopColor; g.lineWidth = 3; g.lineCap = 'round'; g.setLineDash([.1, 5.5]); g.stroke(); g.setLineDash([]); g.lineCap = 'butt'; }
        else if (i.textContent) { g.font = `700 ${c.fontSize} ${fam}`; g.fillStyle = c.color; g.fillText(i.textContent, ix, iy + q.height / 2); }
        else {
          g.beginPath(); parseFloat(c.borderTopLeftRadius) ? g.arc(ix + q.width / 2, iy + q.height / 2, q.width / 2 - .75, 0, 7) : g.rect(ix, iy, q.width, q.height);
          if (parseFloat(c.borderTopWidth)) { g.strokeStyle = c.borderTopColor; g.lineWidth = 1.5; g.setLineDash(c.borderTopStyle === 'dashed' ? [3, 3] : []); g.stroke(); g.setLineDash([]); }
          else { g.fillStyle = c.backgroundColor; g.fill(); }
        }
      }
      g.font = `${s.fontWeight} ${s.fontSize} ${fam}`; g.fillStyle = s.color; g.fillText([...m.childNodes].filter(n => n.nodeType === 3).map(n => n.data).join('').trim(), tx, y + h / 2);
    });
    if (!paper) { g.font = `400 14px ${fam}`; g.fillStyle = tok('--muted'); g.fillText(fig.querySelector('.fig-src').textContent, P, H - 26, W - P * 2); }
    return new Promise(ok => cv.toBlob(ok, 'image/png'));
  }

  // 옛 그림 주소(#fig-1)로 들어오면 새 주소(#figure1)로 옮긴다
  const old = /^#fig-([\d-]+)$/.exec(location.hash); if (old) location.replace('#figure' + old[1].replace('-', '.'));

  // 왼쪽 그림 목차: 화면 위쪽에 걸린 그림을 표시한다
  const toc = new Map([...document.querySelectorAll('.toc a')].map(a => [a.hash.slice(1), a]));
  if (toc.size) {
    const figs = [...toc.keys()].map(id => document.getElementById(id));
    const mark = () => { const now = figs.filter(f => f.getBoundingClientRect().top < innerHeight * .4).pop() || figs[0]; toc.forEach((a, id) => a.classList.toggle('on', id === now.id)); };
    let wait; addEventListener('scroll', () => { wait ??= requestAnimationFrame(() => { wait = null; mark(); }); }, { passive: true }); mark();
  }

  const cell = v => { v = v == null ? '' : String(v); return /[",\n]/.test(v) ? `"${v.replace(/"/g, '""')}"` : v; };
  document.addEventListener('click', async e => {
    const b = e.target.closest('[data-fig]'); if (!b) return;
    const fig = b.closest('.figure');
    try {
      if (b.dataset.fig === 'png') { say(b, 'Saving'); const blob = await png(fig); save(blob, nameOf(fig) + '.png'); say(b, 'Saved'); }
      if (b.dataset.fig === 'csv') { const rows = window.figCSV[fig.id](); save(new Blob(['\ufeff' + rows.map(r => r.map(cell).join(',')).join('\r\n')], { type: 'text/csv' }), nameOf(fig) + '.csv'); say(b, 'Saved'); }
      if (b.dataset.fig === 'cite') {
        const d = new Date(), day = [d.getFullYear(), d.getMonth() + 1, d.getDate()].map(n => String(n).padStart(2, '0')).join('-');
        await navigator.clipboard.writeText(`${b.dataset.cite}, ${location.origin}${location.pathname}#${fig.id} (accessed ${day})`); say(b, 'Copied');
      }
    } catch (err) { console.error(err); say(b, 'Failed'); }
  });
})();
