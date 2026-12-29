(() => {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const nav = document.querySelector('.site-nav');
  const onScroll = () => nav.classList.toggle('scrolled', scrollY > 40);
  addEventListener('scroll', onScroll, { passive: true }); onScroll();

  /* 스크롤 등장 */
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { threshold: .12 });
  document.querySelectorAll('.rv').forEach(el => reduce ? el.classList.add('in') : io.observe(el));

  /* 78 세기 */
  const bigN = document.getElementById('bigN');
  const N = bigN ? +bigN.dataset.n : 0;
  if (bigN && !reduce) {
    const io2 = new IntersectionObserver(es => es.forEach(e => {
      if (!e.isIntersecting) return; io2.disconnect();
      const t0 = performance.now(), dur = 1400;
      const step = t => { const k = Math.min(1, (t - t0) / dur); bigN.textContent = Math.round(N * (1 - Math.pow(1 - k, 3))); if (k < 1) requestAnimationFrame(step); };
      requestAnimationFrame(step);
    }), { threshold: .4 });
    io2.observe(bigN);
  }

  /* 카드: 마우스 위치의 은은한 빛 */
  document.querySelectorAll('.pcard').forEach(c => c.addEventListener('pointermove', e => {
    const r = c.getBoundingClientRect(); c.style.setProperty('--mx', (e.clientX - r.left) + 'px'); c.style.setProperty('--my', (e.clientY - r.top) + 'px');
  }));

  if (reduce) return;

  /* 지구본 parallax */
  const stage = document.getElementById('stage'), par = document.getElementById('globePar');
  stage.addEventListener('pointermove', e => {
    const r = stage.getBoundingClientRect();
    const dx = (e.clientX - r.left) / r.width - .5, dy = (e.clientY - r.top) / r.height - .5;
    par.style.transform = `perspective(1400px) translate3d(${dx * -26}px, ${dy * -18}px, 0) rotateY(${dx * 4}deg) rotateX(${dy * -3}deg)`;
  });
  stage.addEventListener('pointerleave', () => { par.style.transform = ''; });

  /* 빛 실선: 마우스 주변의 점들과 가는 호로 이어진다 */
  const cv = document.getElementById('lightfield'), ctx = cv.getContext('2d');
  let W = 0, H = 0, dpr = 1, nodes = [];
  const mouse = { x: 0, y: 0, tx: 0, ty: 0, a: 0, ta: .85 };
  function size() {
    dpr = Math.min(2, devicePixelRatio || 1); W = stage.clientWidth; H = stage.clientHeight;
    cv.width = W * dpr; cv.height = H * dpr; cv.style.width = W + 'px'; cv.style.height = H + 'px';
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    const n = Math.round(W * H / 11000); nodes = [];
    let s = 7; const rnd = () => (s = (s * 9301 + 49297) % 233280) / 233280;
    for (let i = 0; i < n; i++) nodes.push({ x: rnd() * W, y: rnd() * H, p: rnd() * 6.28, v: .3 + rnd() * .5, b: rnd() * .8 - .4 });
    mouse.tx = mouse.x = W * .56; mouse.ty = mouse.y = H * .46;
  }
  size(); addEventListener('resize', size);
  stage.addEventListener('pointermove', e => { const r = stage.getBoundingClientRect(); mouse.tx = e.clientX - r.left; mouse.ty = e.clientY - r.top; mouse.ta = 1; });
  stage.addEventListener('pointerleave', () => { mouse.ta = .55; });
  const R = 260;
  let raf = 0;
  function frame(t) {
    mouse.x += (mouse.tx - mouse.x) * .08; mouse.y += (mouse.ty - mouse.y) * .08; mouse.a += (mouse.ta - mouse.a) * .05;
    ctx.clearRect(0, 0, W, H);
    const g = ctx.createRadialGradient(mouse.x, mouse.y, 0, mouse.x, mouse.y, R * 1.3);
    g.addColorStop(0, `rgba(150,190,255,${.075 * mouse.a})`); g.addColorStop(1, 'rgba(150,190,255,0)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    ctx.lineCap = 'round';
    for (const n of nodes) {
      const nx = n.x + Math.sin(t * .0003 * n.v + n.p) * 6, ny = n.y + Math.cos(t * .00025 * n.v + n.p) * 6;
      const dx = nx - mouse.x, dy = ny - mouse.y, d = Math.hypot(dx, dy);
      if (d > R) continue;
      const k = (1 - d / R); const a = k * k * mouse.a;
      const mx = (nx + mouse.x) / 2 - dy * n.b, my = (ny + mouse.y) / 2 + dx * n.b;
      ctx.strokeStyle = `rgba(215,232,255,${a * .75})`; ctx.lineWidth = .8;
      ctx.beginPath(); ctx.moveTo(mouse.x, mouse.y); ctx.quadraticCurveTo(mx, my, nx, ny); ctx.stroke();
      ctx.fillStyle = `rgba(235,244,255,${a * .9})`;
      ctx.beginPath(); ctx.arc(nx, ny, 1.1 + k * 1.2, 0, 6.283); ctx.fill();
      if (k > .55) { ctx.fillStyle = `rgba(180,215,255,${a * .18})`; ctx.beginPath(); ctx.arc(nx, ny, 6 * k, 0, 6.283); ctx.fill(); }
    }
    raf = requestAnimationFrame(frame);
  }
  /* 첫 화면이 보일 때만 그린다 */
  new IntersectionObserver(es => {
    cancelAnimationFrame(raf);
    if (es[es.length - 1].isIntersecting) raf = requestAnimationFrame(frame);
  }).observe(stage);
})();
