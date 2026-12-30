// 배 한 척이 두 모습을 갖는다: 해저케이블을 놓는 배, 로켓을 세워 쏘는 배. 길이 100, 뱃머리 +x. 선체와 갑판 장비의 비율은 실제 케이블선(길이 140m 안팎)을 따랐다
import { Group, Mesh, BufferGeometry, BufferAttribute, BoxGeometry, CylinderGeometry, SphereGeometry, CapsuleGeometry, TorusGeometry, LatheGeometry, ExtrudeGeometry, Shape, Vector2, Vector3, PlaneGeometry, MeshStandardMaterial, DoubleSide } from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { canvasTex, std, fuse, lerp, clamp, smoothstep, IVORY, CORAL } from "./kit.js";
import { paint, bake } from "./paint.js";

export const STAND = new Vector3(-29, 8.4, 0);      // 선 로켓의 바닥 위치(배 기준)
const beam = (s) => 7.4 * (s < .035 ? lerp(.74, .93, Math.sqrt(s / .035)) : s < .14 ? lerp(.93, 1, smoothstep(s, .035, .14)) : s < .74 ? 1 : Math.pow(Math.max(0, 1 - Math.pow((s - .74) / .26, 2.3)), .66));     // 갑판의 반폭
const waterline = (s) => 7.2 * (s < .2 ? lerp(.55, 1, smoothstep(s, 0, .2)) : s < .62 ? 1 : Math.pow(Math.max(0, 1 - Math.pow((s - .62) / .355, 1.75)), .98));
const deckY = (s) => 5.2 + 2.5 * smoothstep(s, .80, .87) + 1.7 * Math.pow(clamp((s - .84) / .16, 0, 1), 1.6);
const keel = (s) => -6.4 * smoothstep(s, -.02, .20) * (1 - .25 * smoothstep(s, .9, 1)) - .25;
const slot = (u) => (u < .1 ? .035 * (u / .1) ** 2 : .035 + .965 * (u - .1) / .9);        // 둥근 뱃고물에 칸을 더 준다
function hull() {
  const N = 110, D = 8, M = 20, pos = [], idx = [];
  for (const side of [1, -1]) {
    const base = pos.length / 3;
    for (let i = 0; i <= N; i++) {
      const s = slot(i / N), top = deckY(s), bot = keel(s);
      for (let j = 0; j <= M; j++) {
        const low = j < D, k = low ? 1 - j / D : (j - D) / (M - D), y = low ? bot * k : top * k;
        const z = low ? waterline(s) * Math.pow(Math.max(0, 1 - Math.pow(k, 3.2)), .5) : lerp(waterline(s), beam(s), Math.pow(k, lerp(1.3, 1.9, smoothstep(s, .7, .95))));
        const rake = s > .78 ? lerp(low ? -3.4 - k * 1.2 : -3.4, 2.4, low ? 0 : Math.pow(k, 1.25)) * smoothstep(s, .78, 1) : s < .1 ? (low ? k * 5 : -k * .8) * (1 - s / .1) : 0;
        pos.push(-50 + 100 * s + rake, y, side * z);
      }
    }
    for (let i = 0; i < N; i++) for (let j = 0; j < M; j++) { const a = base + i * (M + 1) + j, b = a + M + 1; side > 0 ? idx.push(a, b, a + 1, b, b + 1, a + 1) : idx.push(a, a + 1, b, b, a + 1, b + 1); }
  }
  const o = (N + 1) * (M + 1); for (let j = 0; j < M; j++) idx.push(j, j + 1, o + j, o + j, j + 1, o + j + 1);      // 뱃고물 판
  const g = new BufferGeometry(); g.setAttribute("position", new BufferAttribute(new Float32Array(pos), 3)); g.setIndex(idx); g.computeVertexNormals(); return g;
}
function strip(f, N = 110) {        // 갑판과 뱃전 덮개: 가로로 두 점씩 이은 띠
  const pos = [], idx = []; for (let i = 0; i <= N; i++) pos.push(...f(slot(i / N)));
  for (let i = 0; i < N; i++) { const a = 2 * i; idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
  const g = new BufferGeometry(); g.setAttribute("position", new BufferAttribute(new Float32Array(pos), 3)); g.setIndex(idx); g.computeVertexNormals(); return g;
}
const edgeX = (s) => -50 + 100 * s + (s > .78 ? 2.4 * smoothstep(s, .78, 1) : s < .1 ? -.8 * (1 - s / .1) : 0);

// ---- 부품
const A = new Vector3(), Y = new Vector3(0, 1, 0);
export const put = (g, geo, mat, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) => { const m = new Mesh(geo, mat); m.position.set(x, y, z); m.rotation.set(rx, ry, rz); m.castShadow = m.receiveShadow = true; g.add(m); return m; };
export const block = (g, mat, w, h, d, x, y, z, r = .12, rz = 0, ry = 0) => put(g, Math.min(w, h, d) < .3 || r < .05 ? new BoxGeometry(w, h, d) : new RoundedBoxGeometry(w, h, d, 1, Math.min(r, w / 2.1, h / 2.1, d / 2.1)), mat, x, y, z, 0, ry, rz);
export function bar(g, mat, r, p, q, r2 = r, seg = 7) {
  A.set(q[0] - p[0], q[1] - p[1], q[2] - p[2]); const len = A.length(), m = put(g, new CylinderGeometry(r2, r, len, seg, 1, seg < 6), mat, (p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2); m.quaternion.setFromUnitVectors(Y, A.normalize()); return m;
}
function beamBox(g, mat, p, q, h0, h1, w) {      // 끝으로 갈수록 가늘어지는 상자형 팔
  A.set(q[0] - p[0], q[1] - p[1], q[2] - p[2]); const len = A.length(), geo = new RoundedBoxGeometry(h0, len, w, 1, .08), a = geo.attributes.position;
  for (let i = 0; i < a.count; i++) a.setX(i, a.getX(i) * lerp(1, h1 / h0, a.getY(i) / len + .5)); geo.computeVertexNormals();
  const m = put(g, geo, mat, (p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2); m.quaternion.setFromUnitVectors(Y, A.normalize()); return m;
}
const drum = (g, mat, r, h, x, y, z, seg = 40, axis = "y") => put(g, new CylinderGeometry(r, r, h, seg), mat, x, y, z, axis === "z" ? Math.PI / 2 : 0, 0, axis === "x" ? Math.PI / 2 : 0);
function slab(g, mat, pts, width, bevel = .22) {      // 옆모습을 그려 폭만큼 밀어낸 덩어리
  const s = new Shape(pts.map(([x, y]) => new Vector2(x, y))), geo = new ExtrudeGeometry(s, { depth: width - 2 * bevel, bevelEnabled: true, bevelSize: bevel, bevelOffset: -bevel, bevelThickness: bevel, bevelSegments: 3 }); return put(g, geo, mat, 0, 0, -width / 2 + bevel);
}
// 난간: 네모 막대 수백 개를 처음부터 한 덩어리로 만든다(막대마다 메시를 만들면 준비가 늦어진다)
export function rail(g, mat, pts, h = 1, step = 1.5) {
  const pos = [], nor = [], uv = [], idx = [];
  const stick = (r, x0, y0, z0, x1, y1, z1) => {
    const dx = x1 - x0, dy = y1 - y0, dz = z1 - z0, l = Math.hypot(dx, dy, dz), up = Math.abs(dy) > l * .7, k = Math.hypot(dx, dz) || 1, a = up ? [1, 0, 0] : [-dz / k, 0, dx / k], c = up ? [0, 0, 1] : [0, 1, 0], o = pos.length / 3;
    for (let i = 0; i < 4; i++) { const u = i & 1 ? 0 : i ? -1 : 1, v = i & 1 ? (i > 1 ? -1 : 1) : 0, n = [a[0] * u + c[0] * v, a[1] * u + c[1] * v, a[2] * u + c[2] * v]; pos.push(x0 + n[0] * r, y0 + n[1] * r, z0 + n[2] * r, x1 + n[0] * r, y1 + n[1] * r, z1 + n[2] * r); nor.push(...n, ...n); uv.push(0, 0, 0, 0); const p = o + 2 * i, q = o + 2 * ((i + 1) % 4); up ? idx.push(p, p + 1, q, q, p + 1, q + 1) : idx.push(p, q, p + 1, q, q + 1, p + 1); }
  };
  for (let i = 0; i + 1 < pts.length; i++) {
    const [p, q] = [pts[i], pts[i + 1]], L = Math.hypot(q[0] - p[0], q[2] - p[2]), n = Math.max(1, Math.round(L / step));
    for (const k of [1, .66, .33]) stick(k === 1 ? .055 : .032, p[0], p[1] + h * k, p[2], q[0], q[1] + h * k, q[2]);
    for (let j = 0; j <= n; j++) { const t = j / n, x = lerp(p[0], q[0], t), y = lerp(p[1], q[1], t), z = lerp(p[2], q[2], t); stick(.045, x, y, z, x, y + h, z); }
  }
  const geo = new BufferGeometry(); geo.setIndex(idx); geo.setAttribute("position", new BufferAttribute(new Float32Array(pos), 3)); geo.setAttribute("normal", new BufferAttribute(new Float32Array(nor), 3)); geo.setAttribute("uv", new BufferAttribute(new Float32Array(uv), 2)); put(g, geo, mat);
}

export function makeShip() {
  const g = new Group(), P = (c, r, m = 0, look, env = .9, ex) => paint(std(c, r, m, ex), look, env);
  const mHull = paint(new MeshStandardMaterial({ roughness: .42, metalness: .08, side: DoubleSide }), "hull", .9), mDeck = P(0x6b739c, .82, 0, "deck", .3), mIv = P(0xefe6d6, .5, .04), mRed = P(0xd9402f, .46, .06), mNavy = P(0x222a63, .5, .15), mSt = P(0xaab0c6, .42, .55), mDk = P(0x171b3a, .55, .3), mGlass = P(0x0b1034, .08, .2, "steel", 2.2), mWire = mIv, mHole = P(0x20264f, .9, 0, "deck", .15), mPad = P(0x3b4377, .8, 0, "deck", .3);
  put(g, hull(), mHull); const top = put(g, strip((s) => { const z = Math.max(0, beam(s) - .14), y = deckY(s) - .7; return [edgeX(s), y, z, edgeX(s), y, -z]; }), mDeck); top.castShadow = false;
  for (const k of [1, -1]) put(g, strip((s) => { const z = Math.max(.02, beam(s)), y = deckY(s) + .02; return k > 0 ? [edgeX(s), y, z + .07, edgeX(s), y, Math.max(0, z - .2)] : [edgeX(s), y, -Math.max(0, z - .2), edgeX(s), y, -z - .07]; }), mIv);
  // 물 아래: 구상선수, 추진기, 키
  const bulb = put(g, new SphereGeometry(1, 28, 20), mHull, 45.6, -3.1, 0); bulb.scale.set(4.6, 1.75, 1.6);
  for (const z of [-3.1, 3.1]) { bar(g, mHull, .55, [-43.5, -1, z], [-43.5, -4, z], .5, 16); const pod = put(g, new CapsuleGeometry(.8, 2.6, 6, 18), mHull, -43.7, -4.4, z, 0, 0, Math.PI / 2); pod.scale.x = 1; put(g, new TorusGeometry(1.75, .22, 10, 36), mSt, -46, -4.4, z, 0, Math.PI / 2); for (let i = 0; i < 4; i++) block(g, mSt, .16, 1.6, .7, -46, -4.4 + Math.cos(i * 1.571) * .85, z + Math.sin(i * 1.571) * .85, .05).rotation.set(i * 1.571, .5, 0); }
  // 뒤 갑판의 긴 개구부. 장비가 이 아래로 내려가고 로켓이 올라온다
  const hole = put(g, new PlaneGeometry(51, 11.6), mHole, -12.5, 4.62, 0, -Math.PI / 2); hole.castShadow = false;
  for (const z of [-5.95, 5.95]) block(g, mIv, 51.7, .62, .26, -12.5, 4.8, z, .06); for (const x of [-38.2, 13.2]) block(g, mIv, .26, .62, 12.1, x, 4.8, 0, .06);
  const side = (k) => { const o = []; for (const s of [.02, .06, .14, .3, .5, .64]) o.push([edgeX(s), deckY(s), k * (beam(s) - .12)]); return o; }; rail(g, mWire, side(1), .75); rail(g, mWire, side(-1), .75);
  const bow = (k) => { const o = []; for (const s of [.87, .91, .95, .98, .998]) o.push([edgeX(s), deckY(s), k * Math.max(0, beam(s) - .12)]); return o; }; rail(g, mWire, bow(1), .7); rail(g, mWire, bow(-1), .7);

  // ---- 선교: 앞면이 기운 갑판실 위에 창이 바깥으로 기운 조타실
  slab(g, mIv, [[16.6, 4.4], [35.4, 4.4], [34.2, 9.7], [16.6, 9.7]], 13.2, .3); slab(g, mIv, [[18.6, 9.6], [32.8, 9.6], [30, 15.2], [18.6, 15.2]], 11.8, .3);
  slab(g, mIv, [[20.6, 15.1], [30.4, 15.1], [30.7, 16.0], [20.6, 16.0]], 12.6, .15); slab(g, mGlass, [[20.9, 15.95], [30.5, 15.95], [31.15, 17.3], [20.7, 17.3]], 12.5, .1); slab(g, mIv, [[20.2, 17.25], [31.7, 17.25], [31.5, 17.75], [20.2, 17.75]], 13.4, .12);
  for (const z of [-7.6, 7.6]) { block(g, mIv, 3.4, .95, 3.2, 27.6, 15.55, z, .15); block(g, mGlass, 3.3, 1.3, 3.1, 27.6, 16.6, z, .08); block(g, mIv, 3.8, .4, 3.5, 27.6, 17.45, z, .12); }
  for (let i = -5; i <= 5; i++) bar(g, mIv, .07, [30.62, 15.95, i * 1.16], [31.25, 17.3, i * 1.16]); for (const z of [-6.28, 6.28]) for (let i = 0; i < 8; i++) bar(g, mIv, .06, [21.2 + i * 1.3, 15.95, z], [21.2 + i * 1.3, 17.3, z]); for (let i = -4; i <= 4; i++) bar(g, mIv, .06, [20.78, 15.95, i * 1.3], [20.66, 17.3, i * 1.3]);
  const win = (x, y, z, ry = 0, rz = 0) => block(g, mGlass, ry ? .1 : .54, .6, ry ? .54 : .1, x, y, z, .05, rz);
  for (const k of [1, -1]) { for (const [y, n, x0, w, z] of [[7.6, 7, 19.4, 2.05, 6.6], [11.4, 6, 20.6, 1.9, 5.9], [13.6, 5, 20.6, 1.9, 5.9]]) for (let i = 0; i < n; i++) if ((i * 7 + n) % 5) win(x0 + i * w, y, k * z); }
  for (const [y, n] of [[11.3, 6], [13.5, 6]]) for (let i = 0; i < n; i++) win(32.8 - (y - 9.6) * .5 + .01, y, (i - (n - 1) / 2) * 1.75, 1, .464);
  // 벽의 문, 환기구, 배관, 층을 나누는 턱
  for (const k of [1, -1]) { for (const [x, y, z] of [[18.2, 5.6, 6.62], [31.6, 6.4, 6.62], [19.6, 10.9, 5.92]]) { block(g, mSt, .78, 1.7, .1, x, y + .3, k * z, .04); block(g, mGlass, .28, .28, .12, x, y + .75, k * z, .04); }
    for (const [x, y, z] of [[29.6, 5.7, 6.62], [21.8, 5.6, 6.62], [28.4, 13.4, 5.92]]) { block(g, mSt, 1.1, .8, .12, x, y, k * z, .04); for (let i = 0; i < 4; i++) block(g, mDk, .95, .07, .15, x, y - .27 + i * .18, k * z, .01); }
    block(g, mIv, 16.6, .13, .24, 25.1, 9.72, k * 6.62, .04); block(g, mIv, 12.2, .11, .22, 25, 12.45, k * 5.95, .04); bar(g, mSt, .07, [20.1, 4.8, k * 6.7], [20.1, 9.6, k * 6.7]); bar(g, mSt, .06, [19.2, 9.8, k * 6], [19.2, 15, k * 6]); for (const x of [21.6, 31]) { bar(g, mDk, .05, [x, 17.7, k * 6.2], [x, 18.6, k * 6.2]); drum(g, mSt, .2, .34, x, 18.7, k * 6.2, 14, "x"); } }
  // 뒤쪽 발코니와 난간
  for (const [x, y, w] of [[17.2, 9.75, 12.8], [17.8, 12.4, 11.4], [19.2, 15.15, 12.4]]) { block(g, mIv, 3.2, .18, w, x, y, 0, .06); rail(g, mWire, [[x + 1.4, y, w / 2], [x - 1.5, y, w / 2], [x - 1.5, y, -w / 2], [x + 1.4, y, -w / 2]], .85, 1.3); bar(g, mIv, .09, [x - 1.4, y - 2.6, w / 2 - .2], [x - 1.4, y, w / 2 - .2]); bar(g, mIv, .09, [x - 1.4, y - 2.6, .2 - w / 2], [x - 1.4, y, .2 - w / 2]); }
  for (let i = 0; i < 9; i++) block(g, mSt, .5, .05, 1.1, 16.1 + i * .3, 9.9 + i * .28, 3.4, .02); for (const z of [2.8, 4]) bar(g, mWire, .05, [15.9, 10.6, z], [18.7, 13.1, z]);
  rail(g, mWire, [[31.2, 17.75, 6.4], [20.5, 17.75, 6.4], [20.5, 17.75, -6.4], [31.2, 17.75, -6.4], [31.2, 17.75, 6.4]], .8, 1.5);
  // 굴뚝 둘: 바깥 덮개와 배기관
  for (const z of [-4.1, 4.1]) { slab(g, mNavy, [[20.9, 17.6], [23.7, 17.6], [23.3, 20.6], [21.1, 21]], 1.9, .22).position.z += z; const b = block(g, mRed, 2.55, .55, 1.95, 22.2, 19.5, z, .06); b.rotation.z = .02; for (const [x, k] of [[21.6, -.4], [22.2, .4], [22.8, -.3]]) { bar(g, mDk, .23, [x, 20.4, z + k], [x - .25, 21.8, z + k], .23, 12); } }
  // 격자 돛대, 레이더, 위성 안테나
  const mx = 25.8, L = [[-.75, -.75], [.75, -.75], [.75, .75], [-.75, .75]], at = (k, i) => [mx + L[i][0] * (1 - k * .55), 17.7 + k * 7.4, L[i][1] * (1 - k * .55)];
  for (let i = 0; i < 4; i++) { bar(g, mNavy, .09, at(0, i), at(1, i)); for (let j = 0; j < 6; j++) { bar(g, mNavy, .045, at(j / 6, i), at((j + 1) / 6, (i + 1) % 4), undefined, 5); bar(g, mNavy, .04, at((j + 1) / 6, i), at((j + 1) / 6, (i + 1) % 4), undefined, 5); } }
  block(g, mNavy, 2.2, .14, 2.2, mx, 22.2, 0, .04); block(g, mNavy, 1.6, .14, 1.6, mx, 25.1, 0, .04); block(g, mIv, .28, .26, 3.4, mx + 1, 22.7, 0, .08); block(g, mIv, .24, .22, 2.4, mx + .4, 25.6, 0, .08); bar(g, mNavy, .05, [mx, 25, 0], [mx, 28.6, 0], .02); for (const z of [-1.4, 1.4]) bar(g, mWire, .03, [mx, 23.6, z], [mx, 26, z]); bar(g, mNavy, .05, [mx, 23.6, -1.7], [mx, 23.6, 1.7]);
  for (const [x, z, r] of [[28.6, -4.4, .95], [28.6, 4.4, .95], [24.2, 2.6, .55]]) { bar(g, mIv, .28, [x, 17.7, z], [x, 18.5, z], .22, 12); put(g, new SphereGeometry(r, 22, 14), mIv, x, 18.4 + r, z); }
  // 구명정과 걸이
  for (const k of [1, -1]) { const z = k * 7.35, b = put(g, new CapsuleGeometry(.92, 2.7, 8, 20), mRed, 24, 11.2, z, 0, 0, Math.PI / 2); b.scale.set(.95, 1, .9); block(g, mRed, 1.5, .7, 1.1, 23.2, 12.05, z, .2); block(g, mGlass, 1.1, .26, 1.14, 23.3, 12.1, z, .05); for (const x of [22.4, 25.6]) { beamBox(g, mIv, [x, 9.7, k * 6.1], [x, 13.2, k * 6.9], .34, .26, .34); beamBox(g, mIv, [x, 13.1, k * 6.8], [x, 13.0, k * 7.8], .3, .2, .3); bar(g, mDk, .035, [x, 13, k * 7.35], [x, 11.9, k * 7.35]); } for (let i = 0; i < 3; i++) put(g, new CapsuleGeometry(.36, .8, 4, 14), mIv, 28.6 + i * 1.5, 10.2, k * 6.15, 0, 0, Math.PI / 2); }

  // ---- 뱃머리: 헬기 갑판, 앞돛대, 양묘기
  const HX = 41.2, HY = 12.4; put(g, new CylinderGeometry(5.3, 5.3, .22, 8), mPad, HX, HY, 0, 0, Math.PI / 8); put(g, new CylinderGeometry(5.9, 5.45, .3, 8, 1, true), P(0xe9e4da, .6, .1, "steel", .4, { side: DoubleSide }), HX, HY + .02, 0, 0, Math.PI / 8);
  for (const [r, w] of [[3.5, .11], [4.75, .05]]) { const t = put(g, new TorusGeometry(r, w, 4, 56), mIv, HX, HY + .12, 0, Math.PI / 2); t.scale.z = .25; t.castShadow = false; } for (const [w, d, x] of [[.32, 2.3, -.75], [.32, 2.3, .75], [1.5, .32, 0]]) block(g, mIv, w, .05, d, HX + x, HY + .13, 0, .01);
  for (const [x, z] of [[37.4, 3.4], [37.4, -3.4], [43.6, 2.6], [43.6, -2.6]]) { bar(g, mIv, .17, [x, 7, z * .8], [x, HY - .2, z]); bar(g, mIv, .09, [x, 8.8, z * .86], [HX, HY - .2, z * .7]); } for (const z of [-2.6, 2.6]) bar(g, mIv, .12, [36.6, HY - .3, z], [45.4, HY - .3, z]);
  bar(g, mIv, .36, [48.2, 8, 0], [48.2, 15.6, 0], .2, 16); block(g, mNavy, 1.3, .12, 1.3, 48.2, 13.6, 0, .04); rail(g, mNavy, [[47.6, 13.6, .6], [48.8, 13.6, .6], [48.8, 13.6, -.6], [47.6, 13.6, -.6], [47.6, 13.6, .6]], .6, .7);
  for (const z of [-1.7, 1.7]) { drum(g, mSt, .62, 1.3, 45.2, 9, z, 24, "z"); block(g, mNavy, 1.3, .7, 1.7, 45.2, 8.5, z, .1); } for (const [x, z, y] of [[36.8, 5.2, 7.5], [36.8, -5.2, 7.5], [-47.6, 5, 4.7], [-47.6, -5, 4.7], [-41, 6.4, 4.7], [-41, -6.4, 4.7]]) for (const d of [-.36, .36]) { drum(g, mDk, .19, .8, x + d, y + .3, z, 14); drum(g, mDk, .27, .12, x + d, y + .7, z, 14); }

  // ---- 관절형 갑판 기중기 둘
  for (const k of [1, -1]) {
    const z = k * 6.05, x = 14.9; bar(g, mIv, .85, [x, 4.6, z], [x, 9.6, z], .66, 24); drum(g, mSt, .86, .25, x, 9.7, z, 28); block(g, mNavy, 1.7, 1.5, 1.35, x, 10.55, z, .18); block(g, mGlass, .75, .7, .7, x + .8, 10.9, z - k * .75, .08);
    const e = [5.4, 13.9, z], f = [-1.4, 12.1, z]; beamBox(g, mIv, [x - .3, 11, z], e, .95, .6, .6); beamBox(g, mIv, e, f, .56, .3, .42); bar(g, mSt, .15, [x - .8, 10.2, z], [10.2, 12, z]); bar(g, mSt, .12, [8.6, 12.4, z], [4, 13.2, z]); drum(g, mSt, .3, .8, e[0], e[1], z, 18, "z"); bar(g, mDk, .035, f, [f[0], 10.4, z]); block(g, mDk, .3, .5, .24, f[0], 10.2, z, .08);
  }

  // ---- 해저케이블 장비: 케이블을 감은 회전 통 셋. 앞 통의 케이블이 아치를 넘어 다음 통으로 이어지고, 뒤 통에서 뱃고물로 나간다
  const gear = new Group(), drums = [], W = [];
  const coil = canvasTex(512, 512, (x, w, h) => { x.fillStyle = "#c9402f"; x.fillRect(0, 0, w, h); for (let i = 0; i < 26; i++) { const y = i * h / 26, q = x.createLinearGradient(0, y, 0, y + h / 26); q.addColorStop(0, "#5c1420"); q.addColorStop(.3, "#ea5a45"); q.addColorStop(.55, "#ff8a72"); q.addColorStop(1, "#6a1822"); x.fillStyle = q; x.fillRect(0, y, w, h / 26); x.fillStyle = "#f3e2cd"; for (const o of [0, .29, .57, .86]) x.fillRect(((o + i * .113) % 1) * w, y + 3, 22, h / 26 - 6); } });
  const spiral = canvasTex(512, 512, (x) => { x.fillStyle = "#8a2028"; x.fillRect(0, 0, 512, 512); x.scale(.5, .5); x.translate(512, 512); for (let r = 120; r < 512; r += 10.6) { x.lineWidth = 7.4; x.strokeStyle = "#e0523f"; x.beginPath(); x.arc(0, 0, r, 0, 6.3); x.stroke(); x.lineWidth = 2.2; x.strokeStyle = "#ff947d"; x.beginPath(); x.arc(-1, -1.2, r, 0, 6.3); x.stroke(); } x.strokeStyle = "#f3e2cd"; x.lineWidth = 7; for (let i = 0, r = 120; r < 512; r += 10.6, i++) for (let j = 0; j < 2; j++) { const a = i * .83 + j * 3.1; x.beginPath(); x.arc(0, 0, r, a, a + 46 / r); x.stroke(); } });
  const mCoil = P(0xffffff, .55, .05, "steel", .4, { map: coil }), mTop = P(0xffffff, .55, .05, "steel", .4, { map: spiral });
  [[-27.6, 2.1], [-13.6, 3.3], [.4, 3.6]].forEach(([x, h]) => {
    const d = new Group(); d.position.set(x, 0, 0); drum(gear, mIv, 5.5, .3, x, 5.0, 0, 56); drum(gear, mDk, 5.2, .22, x, 4.76, 0, 40);
    put(d, new CylinderGeometry(5.05, 5.05, h, 72, 1, true), mCoil, 0, 5.15 + h / 2, 0); put(d, new CylinderGeometry(5.05, 5.05, .02, 72), mTop, 0, 5.15 + h, 0);
    put(gear, new LatheGeometry([[1.5, 5.1], [1.35, 8], [1.15, 9.5], [.9, 9.8], [0, 9.8]].map(([a, b]) => new Vector2(a, b)), 32), mIv, x);
    for (let i = 0; i < 24; i++) { const a = i * Math.PI / 12, c = Math.cos(a), s = Math.sin(a); bar(d, mIv, .075, [c * 5.32, 5.1, s * 5.32], [c * 5.32, 9.4, s * 5.32], .06, 6); if (i % 3 === 0) { bar(d, mIv, .05, [c * 5.32, 9.4, s * 5.32], [c * 1.2, 9.5, s * 1.2], undefined, 5); } }
    for (const y of [6.6, 8, 9.4]) put(d, new TorusGeometry(5.32, y > 9 ? .1 : .055, 5, 48), mIv, 0, y, 0, Math.PI / 2);
    fuse(d); gear.add(d); drums.push(d);
    for (const k of [1, -1]) block(gear, mNavy, 1.3, .8, .8, x + 3.9, 4.95, k * 4.9, .1);
  });
  const arches = [[-6.6, 6.75, 9.5, 2.9, 0, 1], [-20.6, 6.75, 9.5, 2.9, 0, 1], [-32.9, 5.7, 8, 4.6, .10, .84]].map(([cx, rx, cy, ry, a0, da]) => (t, k = 1) => { const a = Math.PI * (a0 + da * t); return [cx + rx * k * Math.cos(a), cy + ry * Math.sin(a) * k + (k - 1) * 1.2]; });
  for (const arch of arches) for (let i = 0; i < 14; i++) { const p = arch(i / 14), q = arch((i + 1) / 14), p2 = arch(i / 14, 1.13), q2 = arch((i + 1) / 14, 1.13); for (const z of [-.55, .55]) { bar(gear, mIv, .09, [...p, z], [...q, z], .09, 5); bar(gear, mIv, .07, [...p2, z], [...q2, z], .07, 5); bar(gear, mIv, .05, [...p, z], i % 2 ? [...p2, z] : [...q2, z], undefined, 4); } bar(gear, mDk, .12, [...p, -.6], [...p, .6]); }
  for (const x of [-6.6, -20.6]) for (const z of [-1.5, 1.5]) bar(gear, mIv, .15, [x, 4.7, z], [x, 12.3, z * .37]);
  for (const z of [-1.9, 1.9]) bar(gear, mIv, .16, [-33.4, 4.7, z], [-33, 12.5, z * .3]);
  W.push([4.6, 8.9], [2.2, 9.15]); arches.forEach((arch, n) => { for (let i = n ? 1 : 0; i <= 10; i++) { const [x, y] = arch(i / 10); W.push([x, y + .36]); } });
  // 통 사이의 갑판 설비: 컨테이너, 유압 장치, 통로, 환기통
  for (const [x, z, w, m] of [[-20.6, 3.6, 2.2, mNavy], [-20.6, -3.4, 2.2, mIv], [-6.6, -3.7, 2.1, mNavy], [-6.6, 3.4, 2.1, mSt], [8.4, 3.2, 2.4, mIv], [8.4, -3.4, 2.4, mNavy]]) { block(gear, m, w, 2.1, 4, x, 5.85, z, .08); for (let i = 0; i < 9; i++) block(gear, m, w + .09, 1.8, .13, x, 5.85, z - 1.7 + i * .42, .03); block(gear, mSt, w * .5, .3, 1.3, x, 7.05, z, .08); }
  for (const k of [1, -1]) { rail(gear, mWire, [[-37.6, 4.7, k * 5.55], [12.6, 4.7, k * 5.55]], .7, 2.4); bar(gear, mSt, .11, [-37, 4.95, k * 5.75], [12.6, 4.95, k * 5.75]); }
  fuse(gear, drums); g.add(gear);

  // ---- 뱃고물: 장력 장치, 케이블이 넘어가는 활차, 매설기를 내리는 문형 기중기
  const tail = new Group();
  block(tail, mNavy, 5, .5, 2.6, -42, 4.85, 0, .1); for (const k of [1, -1]) { block(tail, mIv, 4.6, .8, 1.5, -42, 7.06 + k * .95, 0, .3); for (let i = 0; i < 6; i++) drum(tail, mDk, .3, 1.56, -43.9 + i * .76, 7.06 + k * .62, 0, 18, "z"); } for (const x of [-44, -40]) for (const z of [-.95, .95]) block(tail, mRed, .34, 3.9, .3, x, 6.7, z, .06);
  const cheek = (r) => { const s = new Shape(); s.moveTo(4.4, -1.6); s.lineTo(4.4, .4); s.quadraticCurveTo(2.6, r * .96, 0, r); s.absarc(0, 0, r, Math.PI / 2, Math.PI * 1.12, false); s.lineTo(1.5, -1.6); s.closePath(); return new ExtrudeGeometry(s, { depth: .2, bevelEnabled: true, bevelSize: .07, bevelThickness: .07, bevelSegments: 2, curveSegments: 22 }); };
  const wheels = []; for (const z of [0, -4.1, 4.1]) { for (const k of [-.72, .52]) put(tail, cheek(2.75), mIv, -50.6, 4.6, z + k); const w = new Group(); w.position.set(-50.6, 4.6, z); drum(w, mSt, 2.05, .9, 0, 0, 0, 48, "z"); for (let i = 0; i < 10; i++) { const a = i * .628; drum(w, mDk, .27, .94, Math.cos(a) * 1.4, Math.sin(a) * 1.4, 0, 14, "z"); } if (z) tail.add(w); else { fuse(w); g.add(w); wheels.push(w); } }
  for (const z of [-5.7, 5.7]) { block(tail, mIv, 3.6, 1.9, 1.5, -42.6, 5.6, z * .92, .1); for (let i = 0; i < 6; i++) block(tail, mNavy, .06, 1.4, 1.52, -44 + i * .56, 5.6, z * .92, .02); }
  W.push([-39.6, 7.1], [-42, 7.06], [-46, 7.06], [-49.4, 7.02], [-50.6, 6.96], [-52, 6.5], [-52.9, 5.3]); fuse(tail); g.add(tail);
  const frame2 = new Group(); frame2.position.set(-46.6, 5, 0); for (const z of [-5.3, 5.3]) { beamBox(frame2, mRed, [0, 0, z], [0, 12.4, z * .86], 1.25, .8, .85); block(frame2, mIv, 1.7, .8, 1.3, 0, .1, z, .12); bar(frame2, mSt, .17, [0, 5.4, z * .95], [3.4, .2, z * .95]); bar(frame2, mSt, .25, [1.7, 2.7, z * .95], [3.4, .2, z * .95]); }
  beamBox(frame2, mRed, [0, 12.3, -5.1], [0, 12.3, 5.1], 1.05, 1.05, 1); for (const z of [-1.1, 1.1]) { block(frame2, mIv, .7, .9, .4, 0, 11.4, z, .1); drum(frame2, mDk, .42, .3, 0, 11, z, 20, "z"); } fuse(frame2); g.add(frame2);

  // ---- 발사 장비: 받침과 로켓을 눕혔다 세우는 틀
  const table = new Group(), [px, py] = [STAND.x, STAND.y]; drum(table, mSt, 2.7, .7, px, py - .35, 0, 48); put(table, new TorusGeometry(2.7, .14, 8, 48), mRed, px, py - .1, 0, Math.PI / 2); for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3, c = Math.cos(a), s = Math.sin(a); bar(table, mNavy, .3, [px + c * 3.1, py - 3.9, s * 3.1], [px + c * 2.4, py - .5, s * 2.4], .24, 12); }
  for (const s of [1, -1]) { const b = block(table, mSt, 6, .5, 8.6, px + s * 3.4, 5.8, 0, .1); b.rotation.z = -s * .5; } fuse(table); g.add(table);
  const frame = new Group(); frame.position.set(px + 3, py - 1.2, 0);           // 축은 받침 앞쪽 아래. 눕히면 +x 로 눕는다
  for (const z of [-1.5, 1.5]) for (const x of [0, 2]) block(frame, mRed, .36, 35, .36, x, 17.5, z, .06);
  for (let i = 0; i < 14; i++) { const y = i * 2.5 + .4; for (const z of [-1.5, 1.5]) i % 2 ? bar(frame, mRed, .1, [0, y, z], [2, y + 2.5, z]) : bar(frame, mRed, .1, [2, y, z], [0, y + 2.5, z]); bar(frame, mRed, .11, [0, y, -1.5], [0, y, 1.5]); bar(frame, mRed, .08, [2, y, -1.5], [2, y, 1.5]); }
  for (const y of [8, 19, 31]) { block(frame, mIv, 1.6, .7, 4.2, -.6, y, 0, .12); for (const z of [-2, 2]) block(frame, mIv, 2.6, .7, .4, -2.2, y, z, .1); } fuse(frame); g.add(frame);

  // 선원과 갑판의 작은 설비: 배의 크기를 가늠하게 한다
  const man = (p, x, y, z) => { put(p, new CapsuleGeometry(.2, .5, 4, 8), mRed, x, y + .85, z); put(p, new CapsuleGeometry(.17, .3, 3, 8), mDk, x, y + .32, z); put(p, new SphereGeometry(.17, 10, 8), mIv, x, y + 1.42, z); };
  for (const [x, z] of [[-45.2, 2.6], [-40.4, 3.9], [-39.6, -2.9], [-47.8, -1.7]]) man(g, x, 4.55, z); man(g, 36.4, 7, 3.4); man(g, 47, 8.2, 1.2); man(g, 17, 9.85, 2.2);
  for (const [x, z, y] of [[14.6, 2.2, 4.5], [14.6, -2.2, 4.5], [36.2, 1.4, 7], [36.2, -1.4, 7], [46.6, 2.2, 8.2]]) { bar(g, mIv, .24, [x, y, z], [x, y + 1, z], .24, 14); const h = put(g, new SphereGeometry(.42, 16, 10, 0, 6.3, 0, 1.6), mIv, x, y + .95, z); h.scale.y = .7; }

  const keep = [gear, tail, frame2, table, frame, ...wheels]; fuse(g, keep); Object.assign(g.userData, { gear, tail: frame2, table, frame, drums, wheels, deckLine: W });
  g.userData.bake = (r) => bake(r, g, [gear], [frame2, table, frame]);
  return g;
}
