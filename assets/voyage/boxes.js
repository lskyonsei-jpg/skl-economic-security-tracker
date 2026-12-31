// 프로젝트 박스: 구간마다 핵심 장면이 일어나는 순간, 그 사물이 있는 자리에서 나와 제자리로 간다. 떠 있는 동안에도 스크롤을 따라 움직이고, 다음 장면의 움직임에 실려 나간다
// in: [나오기 시작, 제자리], out: [떠나기 시작, 사라짐] 은 장면 진행 p. 다음 박스가 나오는 동안 앞 박스가 떠나므로 박스가 없는 구간이 없다
import { clamp, lerp, smoothstep } from "./kit.js";

export const BOXES = [
  { in: [.036, .080], out: [.206, .250] },       // Subsea Cables: 배의 뱃고물에서 케이블과 함께 나온다. 케이블 장비가 갑판 아래로 내려갈 때 물속으로 내려간다
  { in: [.206, .300], out: [.460, .502] },       // New Industrial Policy: 갑판에 누운 로켓과 함께 올라와 같은 각도로 선다. 1단이 떨어져 나갈 때 함께 떨어진다
  { in: [.488, .528], out: [.568, .618] },       // 6G Competition: 2단의 덮개 안에서 첫 위성과 같은 순간에 나온다. 위성군이 멀어질 때 궤도 쪽으로 멀어진다
  { in: [.602, .640], out: [.700, .738] },       // Reconnection Dynamics: 우회하는 선이 그려지는 순간 멕시코에서 나온다. 구름과 함께 화면 밖으로 지나간다
  { in: [.720, .778], out: [.856, .892] },       // MIC 2.0: 1단과 함께 내려와 탑의 팔이 1단을 잡는 순간 멈춘다. 다음 발사 때 로켓과 함께 올라간다
  { in: [.888, .922], out: [2, 3] },             // Research Security: 연구동의 문이 열리면 안에서 나온다
];
const ease = (t) => 1 - Math.pow(1 - t, 2.4), ramp = (p, [a, b]) => clamp((p - a) / (b - a), 0, 1);

export function makeBoxes(els) {
  const box = [...els].slice(0, BOXES.length).map((el) => ({ el, css: "", on: null, x: 0, y: 0, w: 1, h: 1 }));
  let W = 1, H = 1, tall = false;
  // 제자리는 CSS 가 정한다. 여기서는 그 자리를 재기만 한다
  function measure(w, h, t) { W = w; H = h; tall = t; for (const b of box) { b.el.style.transform = "none"; const r = b.el.getBoundingClientRect(); b.x = r.left + r.width / 2; b.y = tall ? r.top + r.height / 2 : H / 2; b.top = r.top + r.height / 2; b.w = r.width; b.h = r.height; b.css = ""; } }
  // at(i) 는 박스가 나오거나 돌아갈 화면 위의 자리(px), v 는 장면의 값
  function update(p, at, v) {
    box.forEach((b, i) => {
      const { in: I, out: O } = BOXES[i], t = ramp(p, I), l = ramp(p, O), on = t > 0 && l < 1;
      if (!on) { if (b.on !== false) { b.on = false; b.el.style.visibility = "hidden"; b.el.style.opacity = 0; } return; }
      const q = clamp((p - I[0]) / (Math.min(O[1], 1) - I[0]), 0, 1), amp = tall ? 0 : Math.max(0, Math.min(.10 * H, (H - b.h) / 2 - 76));
      let x = b.x, y = b.y + amp * (1 - 2 * q) - (tall ? .03 * H * q : 0), s = 1, rx = 0, ry = 0, rz = 0, o = 1, e = ease(t); const sx = x < W / 2 ? -1 : 1, x0 = x, y0 = y;
      const fly = (s0, bend, cx = 0) => { const a = at(i), u = 1 - e; x = u * u * a.x + 2 * u * e * (cx ? a.x + cx * H : lerp(a.x, x0, .45)) + e * e * x0; y = u * u * a.y + 2 * u * e * ((cx ? a.y : lerp(a.y, y0, .45)) + bend * H) + e * e * y0; s = lerp(s0, 1, e); o = smoothstep(t, 0, .10); };
      if (i === 0) { fly(.05, .26); rz = 12 * (1 - e); ry = -38 * (1 - e) * sx; }
      if (i === 1) { e = smoothstep(t, 0, .8); fly(.10, -.06); rx = 0; rz = -80 * (1 - v.erect) * (1 - .25 * e); }
      if (i === 2) { e = lerp(t, t * t * (3 - 2 * t), .6); const n = v.nose * Math.PI / 180, k = tall ? .12 : .34; fly(.06, -Math.cos(n) * k, Math.sin(n) * k); rz = v.nose * (1 - smoothstep(t, .25, .9)); ry = 60 * (1 - e); }      // 덮개가 향한 쪽으로 먼저 나온 뒤 제자리로 돈다
      if (i === 3) { fly(.03, -.12); ry = 80 * (1 - e); }
      if (i === 4) { const k = clamp(v.drop / 300, 0, 1.2); y -= k * H * (tall ? .5 : .82); rz = 5 * Math.min(1, k * 2); y += Math.sin(clamp((p - .776) / .020, 0, 1) * Math.PI) * 10; o = smoothstep(t, 0, tall ? .5 : .08); }
      if (i === 5) { fly(.06, 0); }
      if (l > 0) {
        const g = l * l * (3 - 2 * l), f = l * l;
        if (i === 0) { y += f * H * .75; rz = -5 * g * sx; o = 1 - smoothstep(l, .55, 1); }
        if (i === 1) { y += f * H * .85; x += f * W * .06 * sx; rz = 46 * f * sx; s = lerp(1, .72, g); o = 1 - smoothstep(l, .6, 1); }
        if (i === 2) { const a = at(i, 1); x = lerp(x, a.x, g); y = lerp(y, a.y, g); s = lerp(1, .03, 1 - (1 - l) ** 2); o = 1 - smoothstep(l, .72, 1); }
        if (i === 3) { x += f * W * .30 * sx; y += f * H * .10; s = lerp(1, 1.9, f); o = 1 - smoothstep(l, .35, 1); }
        if (i === 4) { y -= clamp(v.high / 120, 0, 1.4) * H * .9; o = 1 - smoothstep(l, .7, 1); }
      }
      const r = (n, d = 2) => +n.toFixed(d), css = `translate3d(${r(x - b.x, 1)}px,${r(y - b.top, 1)}px,0)` + (rx || ry ? ` perspective(1100px) rotateX(${r(rx)}deg) rotateY(${r(ry)}deg)` : "") + (rz ? ` rotate(${r(rz)}deg)` : "") + (s !== 1 ? ` scale(${r(s, 4)})` : "");
      if (b.on !== true) { b.on = true; b.el.style.visibility = "visible"; }
      if (css + o !== b.css) { b.css = css + o; b.el.style.transform = css; b.el.style.opacity = r(o, 3); b.el.style.pointerEvents = s > .7 && o > .5 ? "" : "none"; }
    });
  }
  return { measure, update };
}
