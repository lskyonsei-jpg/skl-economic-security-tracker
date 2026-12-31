/* 그림 바닥의 PNG, CSV, 인용 복사 (2026-12-29). 그림과 페이지 머리 사진의 확대, 이미지 복사 (2026-12-31). 틀은 figure.py 가 만든다. */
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
    const svgs = [...fig.querySelectorAll('.fig-body svg')].filter(s => shown(s) && !s.closest('.img-tools')), marks = [...fig.querySelectorAll(LEGEND)].filter(shown);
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
      g.font = `${s.fontWeight} ${s.fontSize} ${fam}`; g.fillStyle = s.color; g.letterSpacing = s.letterSpacing === 'normal' ? '0px' : s.letterSpacing;
      const t = [...m.childNodes].filter(n => n.nodeType === 3).map(n => n.data).join('').trim(), lh = parseFloat(s.lineHeight) || parseFloat(s.fontSize) * 1.5, max = m.getBoundingClientRect().width - (tx - x) + 2, lines = [];
      if (h < lh * 1.6) lines.push(t);
      else for (const w of t.split(/\s+/)) { const l = lines.length - 1; if (l >= 0 && g.measureText(lines[l] + ' ' + w).width <= max) lines[l] += ' ' + w; else lines.push(w); }   // 좁은 화면에서 줄이 바뀐 글
      lines.forEach((l, k) => g.fillText(l, tx, y + (lines.length > 1 ? lh * (k + .5) : h / 2))); g.letterSpacing = '0px';
    });
    if (!paper) { g.font = `400 14px ${fam}`; g.fillStyle = tok('--muted'); g.fillText(fig.querySelector('.fig-src').textContent, P, H - 26, W - P * 2); }
    return new Promise(ok => cv.toBlob(ok, 'image/png'));
  }

  // 확대와 이미지 복사. 연구 그림은 PNG 저장과 같은 이미지, 페이지 머리 사진은 원본 파일을 쓴다
  const ICON = {
    zoom: '<path d="M9 4H4v5M15 4h5v5M9 20H4v-5M15 20h5v-5"/>', copy: '<path d="M8 8h12v12H8zM16 8V4H4v12h4"/>',
    done: '<path d="M5 12.5l4.5 4.5L19 7.5"/>', fail: '<path d="M12 5v9M12 18v1"/>', wait: '<path d="M6 12h.01M12 12h.01M18 12h.01"/>', close: '<path d="M6 6l12 12M18 6L6 18"/>',
  };
  const icon = n => `<svg viewBox="0 0 24 24" aria-hidden="true">${ICON[n]}</svg>`;
  const button = (act, label) => `<button type="button" data-img="${act}" aria-label="${label}" title="${label}">${icon(act)}</button>`;
  const TOOLS = button('zoom', 'Enlarge') + button('copy', 'Copy image');
  const tell = (b, n, label) => {   // 단추의 그림과 이름을 잠깐 바꿔 결과를 알린다
    const act = b.dataset.img, old = b.dataset.name ??= b.getAttribute('aria-label'); clearTimeout(b._t);
    const set = (i, t) => { b.innerHTML = icon(i); b.title = t; b.setAttribute('aria-label', t); };
    set(n, label); if (n !== 'wait') b._t = setTimeout(() => set(act, old), 1800);
  };
  const photo = async url => {   // 클립보드는 PNG 만 받으므로 사진을 바꿔 담는다
    const im = new Image(); im.src = url; await im.decode();
    const cv = document.createElement('canvas'); cv.width = im.naturalWidth; cv.height = im.naturalHeight; cv.getContext('2d').drawImage(im, 0, 0);
    return new Promise(ok => cv.toBlob(ok, 'image/png'));
  };
  const copy = async (b, blob) => {   // blob 은 Promise. Safari 는 누른 순간에 ClipboardItem 을 만들어야 허용한다
    tell(b, 'wait', 'Copying');
    try { await navigator.clipboard.write([new ClipboardItem({ 'image/png': blob })]); tell(b, 'done', 'Copied'); }
    catch (err) { console.error(err); tell(b, 'fail', 'Copy failed'); }
  };
  let box, now;
  function open(src, alt, blob) {
    if (!box) {
      box = document.createElement('dialog'); box.className = 'zoom';
      box.innerHTML = `<div class="img-tools">${button('copy', 'Copy image')}${button('close', 'Close')}</div><div class="view"><img alt=""></div>`;
      document.body.append(box);
      const v = box.querySelector('.view'), im = v.firstChild;
      box.addEventListener('close', () => { im.removeAttribute('src'); if (now.src.startsWith('blob:')) URL.revokeObjectURL(now.src); document.documentElement.style.overflow = ''; });
      v.addEventListener('click', e => {   // 이미지를 누르면 누른 자리를 가운데 두고 크게, 다시 누르면 화면에 맞춘다. 바깥을 누르면 닫는다
        if (e.target !== im) return box.close();
        const r = im.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height, big = v.classList.toggle('big');
        im.style.width = big ? Math.max(r.width * 2.2, innerWidth * 1.4) + 'px' : '';
        if (big) { v.scrollLeft = x * im.offsetWidth - v.clientWidth / 2; v.scrollTop = y * im.offsetHeight - v.clientHeight / 2; }
      });
    }
    const v = box.querySelector('.view'), im = v.firstChild; now = { src, blob };
    v.classList.remove('big'); im.style.width = ''; im.src = src; im.alt = alt; document.documentElement.style.overflow = 'hidden'; box.showModal();
  }
  for (const f of document.querySelectorAll('.figure')) if (f.querySelector('[data-fig="png"]')) {
    const d = f.querySelector('.fig-body'); d.classList.add('has-tools'); d.insertAdjacentHTML('afterbegin', `<div class="img-tools">${TOOLS}</div>`);
  }
  document.querySelector('.hero[data-photo]')?.insertAdjacentHTML('beforeend', `<div class="img-tools">${TOOLS}</div>`);
  document.addEventListener('click', async e => {
    const b = e.target.closest('[data-img]'); if (!b) return;
    const act = b.dataset.img, fig = b.closest('.figure'), hero = b.closest('.hero');
    if (act === 'close') return box.close();
    if (box?.contains(b)) return copy(b, now.blob());
    if (act === 'copy') return copy(b, fig ? png(fig) : photo(hero.dataset.photo));
    if (hero) return open(hero.dataset.photo, hero.querySelector('h1').textContent, () => photo(hero.dataset.photo));
    tell(b, 'wait', 'Loading');
    try { const blob = await png(fig); open(URL.createObjectURL(blob), fig.querySelector('.panel-title').textContent, () => Promise.resolve(blob)); tell(b, 'zoom', 'Enlarge'); }
    catch (err) { console.error(err); tell(b, 'fail', 'Failed'); }
  });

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
