// 바닷가 발사장: 회수탑, 발사대, 탱크, 배관, 차량. 1 단위 = 약 3m. 비율은 Starbase 의 탑과 발사대 사진을 따랐다
import { Group, Mesh, BufferGeometry, BufferAttribute, CylinderGeometry, SphereGeometry, LatheGeometry, TorusGeometry, CapsuleGeometry, Vector2, Vector3 } from "three";
import { std, fuse, lerp, canvasTex, rnd } from "./kit.js";
import { put, block, bar, rail } from "./ship.js";
import { BASE } from "./rocket.js";

export const G0 = 4.5;       // 땅의 높이
export const mat = (color, rough, metal, look, env) => { const m = std(color, rough, metal); m.userData = { look, env }; return m; };

// 철골: 막대 수백 개를 처음부터 한 덩어리로 만든다. 단면은 모가 난 강관이다
export class Lattice {
  constructor() { this.p = []; this.n = []; this.i = []; }
  add(a, b, r, r2 = r, seg = 6) {
    const d = new Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]).normalize(), u = new Vector3().crossVectors(d, Math.abs(d.y) > .9 ? new Vector3(1, 0, 0) : new Vector3(0, 1, 0)).normalize(), v = new Vector3().crossVectors(d, u), o = this.p.length / 3;
    for (let k = 0; k < seg; k++) { const t = (k + .5) / seg * 6.2832, c = Math.cos(t), s = Math.sin(t), n = [u.x * c + v.x * s, u.y * c + v.y * s, u.z * c + v.z * s]; this.p.push(a[0] + n[0] * r, a[1] + n[1] * r, a[2] + n[2] * r, b[0] + n[0] * r2, b[1] + n[1] * r2, b[2] + n[2] * r2); this.n.push(...n, ...n); }
    for (let k = 0; k < seg; k++) { const p = o + 2 * k, q = o + 2 * ((k + 1) % seg); this.i.push(p, q, p + 1, q, q + 1, p + 1); } return this;
  }
  // 네모 단면의 트러스. 현재 네 줄(corner)을 at(t) 로 받아 n 칸으로 잇는다
  truss(at, n, rc, rb) {
    for (let k = 0; k < n; k++) { const A = at(k / n), B = at((k + 1) / n); for (let j = 0; j < 4; j++) { const e = (j + 1) % 4; this.add(A[j], B[j], rc); this.add(B[j], B[e], rb); (k + j) % 2 ? this.add(A[j], B[e], rb, rb, 5) : this.add(A[e], B[j], rb, rb, 5); if (!k) this.add(A[j], A[e], rb); } } return this;
  }
  mesh(g, m) { const b = new BufferGeometry(); b.setAttribute("position", new BufferAttribute(new Float32Array(this.p), 3)); b.setAttribute("normal", new BufferAttribute(new Float32Array(this.n), 3)); b.setAttribute("uv", new BufferAttribute(new Float32Array(this.p.length / 3 * 2), 2)); b.setIndex(this.i); return put(g, b, m); }
}
const lathe = (g, m, pts, x, y, z, seg = 40) => put(g, new LatheGeometry(pts.map(([r, h]) => new Vector2(r, h)), seg), m, x, y, z);
const cyl = (g, m, r, h, x, y, z, seg = 28, rx = 0, rz = 0) => put(g, new CylinderGeometry(r, r, h, seg), m, x, y, z, rx, 0, rz);

// 세운 저장 탱크: 얕은 접시 지붕, 테, 사다리, 지붕 난간
export function tank(g, M, r, h, x, z, a = .8) {
  const y = G0; cyl(g, M.con, r + .5, .5, x, y + .2, z, 36);
  lathe(g, M.white, [[r + .05, .4], [r, .55], [r, h - .1], [r + .07, h - .06], [r + .07, h + .06], [r * .97, h + .12], [r * .82, h + r * .13], [r * .5, h + r * .24], [.01, h + r * .28]], x, y, z, 48);
  const L = new Lattice(), c = Math.cos(a), s = Math.sin(a), P = (d, t) => [x + c * d - s * t, z + s * d + c * t];
  for (const t of [-.22, .22]) { const [px, pz] = P(r + .28, t); L.add([px, y + .3, pz], [px, y + h + 1, pz], .035, .035, 4); }
  for (let k = 0; k < h / .5; k++) { const [ax, az] = P(r + .28, -.22), [bx, bz] = P(r + .28, .22); L.add([ax, y + .6 + k * .5, az], [bx, y + .6 + k * .5, bz], .02, .02, 4); }
  for (let k = 2; k < h / 1.1; k++) for (let j = 0; j < 5; j++) { const f = (q) => { const t = (q / 5 - .5) * 3.3; return P(r + .34 + Math.cos(t) * .45, Math.sin(t) * .42); }, [ax, az] = f(j), [bx, bz] = f(j + 1); L.add([ax, y + k * 1.1, az], [bx, y + k * 1.1, bz], .02, .02, 4); }
  for (let j = 0; j < 24; j++) { const p = j / 24 * 6.2832, q = (j + 1) / 24 * 6.2832, e = r * .93; for (const v of [.55, 1.0]) L.add([x + Math.cos(p) * e, y + h + v, z + Math.sin(p) * e], [x + Math.cos(q) * e, y + h + v, z + Math.sin(q) * e], .026, .026, 4); L.add([x + Math.cos(p) * e, y + h, z + Math.sin(p) * e], [x + Math.cos(p) * e, y + h + 1, z + Math.sin(p) * e], .026, .026, 4); }
  L.mesh(g, M.steel); cyl(g, M.steel, .16, .9, x + r * .2, y + h + r * .28 + .3, z, 10);
}
// 눕힌 탱크: 받침 두 개 위의 둥근 통
export function bullet(g, M, r, l, x, z, ry = 0) {
  const q = new Group(); q.position.set(x, G0, z); q.rotation.y = ry; g.add(q); put(q, new CapsuleGeometry(r, l, 10, 36), M.white, 0, r + .75, 0, 0, 0, Math.PI / 2);
  for (const s of [-.33, .33]) block(q, M.con, .55, 1.5, r * 1.7, s * l, .7, 0, .06); for (const s of [-.2, .25]) { cyl(q, M.steel, .12, .9, s * l, 2 * r + 1, 0, 10); cyl(q, M.dark, .2, .14, s * l, 2 * r + 1.4, 0, 12); } bar(q, M.steel, .12, [l / 2 + r * .9, r + .3, 0], [l / 2 + r * .9 + .9, .5, 0], undefined, 10);
}
// 액체질소 운반차와 작업 차량. 사람 크기를 가늠하게 한다
export function truck(g, M, x, z, ry, tanker = true) {
  const q = new Group(); q.position.set(x, G0, z); q.rotation.y = ry; g.add(q);
  const wheel = (wx, wz) => put(q, new CylinderGeometry(.17, .17, .12, 14), M.tyre, wx, .17, wz, Math.PI / 2);
  if (tanker) { put(q, new CapsuleGeometry(.41, 3.1, 8, 24), M.white, -1.1, .93, 0, 0, 0, Math.PI / 2); block(q, M.dark, 4, .1, .5, -1.0, .42, 0, .03); for (const wx of [-2.5, -2.1, .25, .65]) for (const wz of [-.36, .36]) wheel(wx, wz); block(q, M.coat, .75, .85, .82, 1.55, .78, 0, .14); block(q, M.glass, .06, .3, .66, 1.92, .95, 0, .02); block(q, M.coat, .5, .42, .74, 2.05, .5, 0, .1); for (const wz of [-.36, .36]) wheel(2.05, wz); }
  else { block(q, M.coat, 1.75, .3, .66, 0, .36, 0, .09); block(q, M.coat, .78, .3, .6, .1, .62, 0, .1); block(q, M.glass, .60, .19, .625, .1, .64, 0, .04); for (const wx of [-.55, .56]) for (const wz of [-.3, .3]) wheel(wx, wz); }
}
// 조명탑
function light(g, M, x, z, h, ry) { const L = new Lattice(), w = (t) => lerp(.42, .2, t); L.truss((t) => [[x - w(t), G0 + h * t, z - w(t)], [x + w(t), G0 + h * t, z - w(t)], [x + w(t), G0 + h * t, z + w(t)], [x - w(t), G0 + h * t, z + w(t)]], 12, .05, .028); L.mesh(g, M.steel); const q = new Group(); q.position.set(x, G0 + h, z); q.rotation.y = ry; g.add(q); block(q, M.dark, 2.0, .08, .3, 0, 0, 0); for (let i = 0; i < 4; i++) for (const y of [.25, .72]) { const l = block(q, M.dark, .36, .32, .2, -.72 + i * .48, y, .06, .04); l.rotation.x = .35; const f = block(q, M.lamp, .30, .26, .03, -.72 + i * .48, y - .04, .18, .01); f.rotation.x = .35; } }

export function materials() {
  return { white: mat(0xe6e0d8, .5, .06, "far"), con: mat(0xb9b2ae, .95, 0, "conc"), steel: mat(0x9197ae, .5, .4, "lat", .5), tower: mat(0x747b98, .52, .4, "lat", .5), dark: mat(0x2a3056, .6, .3, "lat", .35), coral: mat(0xc04a3c, .55, .1, "lat"), pipe: mat(0xcfcad0, .4, .35, "lat", .6), clad: mat(0xd3cfd0, .7, .1, "clad"), coat: mat(0xdedad6, .35, .15, "lat", .8), glass: mat(0x10163c, .12, .3, "lat", 1), tyre: mat(0x14162a, .9, 0, "lat"), lamp: mat(0xfff4e0, .4, 0, "lat") };
}

export function makePad() {
  const g = new Group(), M = materials();
  // ---- 발사대: 두꺼운 고리를 기울어진 다리 여섯이 받친다
  lathe(g, M.steel, [[2.0, -1.5], [3.75, -1.5], [3.95, -1.3], [3.95, -.32], [3.8, -.14], [2.5, -.12], [2.2, .0], [1.9, .0], [1.85, -.4], [2.0, -1.5]], 0, BASE, 0, 36);
  for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3 + .3, c = Math.cos(a), s = Math.sin(a); bar(g, M.con, .92, [c * 4.0, G0 - .2, s * 4.0], [c * 3.1, BASE - 1.45, s * 3.1], .62, 24); cyl(g, M.con, 1.25, .5, c * 4.0, G0 + .15, s * 4.0, 24); }
  for (let i = 0; i < 20; i++) { const a = i / 20 * 6.2832; block(g, M.dark, .5, .42, .3, Math.cos(a) * 2.2, BASE + .1, Math.sin(a) * 2.2, .05, 0, -a); }
  const L = new Lattice(); for (let i = 0; i < 36; i++) { const a = i / 36 * 6.2832, b = (i + 1) / 36 * 6.2832; for (const y of [.25, .6]) L.add([Math.cos(a) * 3.85, BASE + y, Math.sin(a) * 3.85], [Math.cos(b) * 3.85, BASE + y, Math.sin(b) * 3.85], .03, .03, 4); if (i % 2) L.add([Math.cos(a) * 3.85, BASE - .2, Math.sin(a) * 3.85], [Math.cos(a) * 3.85, BASE + .6, Math.sin(a) * 3.85], .03, .03, 4); }
  for (const r of [3.4, 3.7]) for (let i = 0; i < 30; i++) { const a = i / 30 * 6.2832, b = (i + 1) / 30 * 6.2832; L.add([Math.cos(a) * r, BASE - 1.75, Math.sin(a) * r], [Math.cos(b) * r, BASE - 1.75, Math.sin(b) * r], .11, .11, 7); }
  lathe(g, M.dark, [[4.4, 0], [3.2, .18], [1.6, .9], [.01, 1.5]], 0, G0, 0, 28);      // 불꽃을 옆으로 돌리는 철판
  // 발사대로 오르는 계단
  for (const z of [4.7, 5.5]) L.add([3.9, G0, z], [-2.2, BASE - .3, z], .07, .07, 5); for (let i = 0; i < 16; i++) { const t = i / 16; L.add([lerp(3.9, -2.2, t), lerp(G0, BASE - .3, t), 4.7], [lerp(3.9, -2.2, t), lerp(G0, BASE - .3, t), 5.5], .06, .06, 4); } for (const z of [4.7, 5.5]) { L.add([3.9, G0 + .7, z], [-2.2, BASE + .4, z], .028, .028, 4); } L.mesh(g, M.steel); block(g, M.dark, 1.6, .1, 2.4, -2.6, BASE - .3, 4.4, .02);

  // ---- 탱크와 배관
  for (const [r, h, x, z, a] of [[2.3, 13, -27, -13, .9], [2.3, 13, -21.6, -13, .9], [2.3, 13, -16.2, -13, .9], [1.75, 10, -28, -7, .7], [1.75, 10, -23.6, -7, .7], [1.45, 8.2, -19.6, -7.2, .7]]) tank(g, M, r, h, x, z, a);
  bullet(g, M, 1.25, 7.5, -23.5, -.8); bullet(g, M, 1.25, 7.5, -23.5, 3.1);
  const P = new Lattice(), run = (pts, r) => pts.slice(1).forEach((q, i) => { P.add(pts[i], q, r, r, 10); put(g, new SphereGeometry(r * 1.02, 10, 8), M.pipe, ...q); });
  for (let k = 0; k < 4; k++) { const z = 5.6 + k * .55, r = [.2, .14, .2, .12][k]; run([[-17.6, G0 + .9, z], [-6.5, G0 + .9, z], [-6.5, G0 + .9, 2.2 - k * .3], [-4.2 + k * .1, G0 + .9, 1.6 - k * .4], [-3.6, BASE - 1.75, .9 - k * .5]], r); }
  for (let k = 0; k < 6; k++) { block(g, M.con, .4, .5, 2.6, -16.6 + k * 2, G0 + .25, 6.4, .04); block(g, M.steel, .14, .14, 2.5, -16.6 + k * 2, G0 + .66, 6.4, .02); }
  for (const [x, z] of [[-27, -10.4], [-21.6, -10.4], [-16.2, -10.4]]) run([[x, G0 + .7, z], [x, G0 + .7, -9.6], [-14.6, G0 + .7, -9.6]], .13); run([[-14.6, G0 + .7, -9.6], [-14.6, G0 + .7, 5.6], [-17.6, G0 + .9, 5.6]], .2); P.mesh(g, M.pipe);
  // 펌프와 배전함
  for (let i = 0; i < 4; i++) { block(g, M.coat, 1.5, 1.5, .9, -12.4, G0 + .85, -8 + i * 1.9, .06); block(g, M.con, 1.8, .2, 1.3, -12.4, G0 + .1, -8 + i * 1.9, .02); for (let j = 0; j < 4; j++) block(g, M.dark, .02, .06, .6, -11.64, G0 + .6 + j * .2, -8 + i * 1.9, 0); }
  for (let i = 0; i < 3; i++) { cyl(g, M.pipe, .35, 1.3, -11.6 + i * 1.6, G0 + .85, 1.6, 18, 0, Math.PI / 2); block(g, M.dark, 1.5, .3, .7, -11.6 + i * 1.6, G0 + .2, 1.6, .04); }
  // 낮은 옹벽
  for (const [x, z, w, d] of [[-22.5, -16.6, 17, .45], [-31.2, -6, .45, 21.6], [-22.5, 7.9, 17, .45]]) block(g, M.con, w, 1.5, d, x, G0 + .75, z, .05);
  // 정비동: 골강판, 완만한 지붕
  shed(g, M, 25, -13, 14, 6.2, 9);
  truck(g, M, -8, 12.5, .06); truck(g, M, -14.5, 14.4, .02); truck(g, M, 7, 14.2, 2.7, false); truck(g, M, 17.5, 4.5, 1.7, false); truck(g, M, 19.2, 6.4, 1.62, false);
  for (const [x, z, a] of [[-32.6, 11, .7], [6, -20, 0], [31, 12, -.8]]) light(g, M, x, z, 15, a);
  const F = new Lattice(); for (let i = 0; i < 34; i++) { const x = -36 + i * 2.2; F.add([x, G0, 24.5], [x, G0 + .95, 24.5], .03, .03, 4); if (i) for (const y of [.35, .65, .95]) F.add([x - 2.2, G0 + y, 24.5], [x, G0 + y, 24.5], .014, .014, 3); } F.mesh(g, M.steel);

  // ---- 회수탑
  const T = new Group(), X = 10.5, h = 2.7, top = 62, S = new Lattice(), N = 18, dy = (top - G0) / N, Q = [[X - h, -h], [X + h, -h], [X + h, h], [X - h, h]]; g.add(T);
  for (const [x, z] of Q) { S.add([x, G0, z], [x, top, z], .36, .30, 8); cyl(T, M.con, .95, .7, x, G0 + .25, z, 20); }
  for (let i = 0; i < N; i++) for (let k = 0; k < 4; k++) {      // K 자 가새: 아래 두 모서리에서 위 가로보의 가운데로 모인다
    const p = Q[k], q = Q[(k + 1) % 4], y = G0 + i * dy, m = [(p[0] + q[0]) / 2, y + dy, (p[1] + q[1]) / 2]; S.add([p[0], y + dy, p[1]], [q[0], y + dy, q[1]], .15); S.add([p[0], y, p[1]], m, .105); S.add([q[0], y, q[1]], m, .105);
  }
  for (let i = 1; i < N; i++) { const y = G0 + i * dy; if (i % 2) { block(T, M.dark, 5.1, .06, 1.5, X, y + .1, 1.75, 0); for (const v of [.4, .75]) S.add([X - 2.6, y + v, 1.0], [X + 2.6, y + v, 1.0], .025, .025, 4); } const u = i % 2 ? 1 : -1; if (i < N - 1) for (const z of [1.5, 2.2]) S.add([X - 1.9 * u, y + .1, z], [X + 1.9 * u, y + dy + .1, z], .06, .06, 4); }      // 층마다 발판과 계단
  for (const [x, z, r] of [[X + 1.7, -1.9, .20], [X + 1.2, -1.9, .13], [X + .8, -1.9, .13], [X + .3, -1.9, .09]]) S.add([x, G0, z], [x, top - 3, z], r, r, 8);       // 세로 배관
  for (const z of [-1.0, 1.0]) S.add([X - h - .42, G0 + 6, z * 2.1], [X - h - .42, top - 4, z * 2.1], .13, .13, 4);                    // 팔이 오르내리는 레일
  block(T, M.dark, 1.5, 2.4, 1.6, X - .7, 27, -1.2, .08); S.mesh(T, M.tower);
  // 꼭대기: 발판, 난간, 도르래, 안테나
  block(T, M.tower, 6.4, .24, 6.4, X, top + .1, 0, .03); rail(T, M.steel, [[X - 3.1, top + .2, -3.1], [X + 3.1, top + .2, -3.1], [X + 3.1, top + .2, 3.1], [X - 3.1, top + .2, 3.1], [X - 3.1, top + .2, -3.1]], .8, 1.1);
  cyl(T, M.dark, 1.15, 1.9, X, top + 1.1, 0, 28); block(T, M.coat, 1.3, 1.1, 1.1, X + 2.1, top + .8, -1.9, .06); block(T, M.coat, .8, .8, .8, X - 2, top + .6, 2.0, .06);
  const m = new Lattice(); m.truss((t) => { const w = lerp(.34, .10, t), y = top + .2 + 8.5 * t, x = X + 2.3, z = 2.2; return [[x - w, y, z - w], [x + w, y, z - w], [x + w, y, z + w], [x - w, y, z + w]]; }, 10, .045, .025); m.add([X + 2.3, top + 8.7, 2.2], [X + 2.3, top + 10.6, 2.2], .03, .012, 5); m.mesh(T, M.coral);
  // 2단 연결 팔: 가는 트러스와 배관 묶음
  const q = new Lattice(); q.truss((t) => { const x = X - h - 5.1 * t, d = lerp(1.7, 1.0, t); return [[x, 49.4, -.55], [x, 49.4, .55], [x, 49.4 - d, .55], [x, 49.4 - d, -.55]]; }, 5, .085, .05); q.mesh(T, M.tower); for (const z of [-.3, 0, .3]) bar(T, M.pipe, .1, [X - h, 49.75, z], [X - h - 5.2, 49.75, z], .1, 8); block(T, M.dark, .7, 1.2, 1.4, X - h - 5.3, 49.2, 0, .12); rail(T, M.steel, [[X - h, 49.5, .62], [X - h - 4.8, 49.5, .62]], .6, .9);
  T.updateMatrixWorld(true); fuse(T);

  // 회수 팔: 뿌리가 깊고 끝이 얕은 트러스 두 짝. 위쪽 레일에 1단의 핀이 걸린다
  const arms = [];
  for (const s of [1, -1]) {
    const a = new Group(), K = new Lattice(), len = 16; a.position.set(X - h - .5, 36, s * 3.0);
    K.truss((t) => { const x = -len * t, d = lerp(3.5, 1.5, t), w = lerp(1.5, .95, t); return [[x, .05, 0], [x, .05, s * w], [x, .05 - d, s * w], [x, .05 - d, 0]]; }, 9, .135, .07); K.mesh(a, M.tower);
    block(a, M.dark, len - 2.5, .22, .34, -len / 2 - 1, .24, -s * .02, .04); rail(a, M.steel, [[-.4, .15, s * 1.45], [-len + .3, .15, s * 1.0]], .7, 1.2); for (const z of [.55, .8]) bar(a, M.pipe, .075, [-.3, .2, s * z], [-len + 1, .2, s * z * .85], .075, 7);
    block(a, M.coral, .5, .5, .6, -len + .1, -.1, s * .45, .05); cyl(a, M.dark, .34, 4.2, 0, -1.7, s * .1, 18); bar(a, M.pipe, .17, [-3.4, -1.6, s * .2], [.1, -1.6, -s * 1.7], .17, 12); fuse(a); a.userData.s = s; g.add(a); arms.push(a);
  }
  // 팔을 싣고 레일을 타는 틀
  const c = new Group(), C = new Lattice(); c.position.set(X - h - .5, 36, 0); C.truss((t) => { const z = lerp(-3.2, 3.2, t); return [[-.35, .5, z], [.35, .5, z], [.35, -4, z], [-.35, -4, z]]; }, 4, .15, .09); C.mesh(c, M.tower); for (const z of [-3, 3]) for (const y of [.3, -3.7]) block(c, M.dark, .9, .6, .9, 0, y, z, .08); fuse(c); c.userData.s = 0; g.add(c); arms.push(c);

  // 꼭대기 기중기: 새 2단을 들어 온다
  const crane = new Group(), J = new Lattice(); crane.position.set(X, top + 2.6, 0);
  J.truss((t) => { const x = 1.2 - 12.6 * t, d = lerp(1.35, .6, t), w = lerp(.55, .34, t); return [[x, .1, -w], [x, .1, w], [x, .1 + d, w * .6], [x, .1 + d, -w * .6]]; }, 13, .085, .045); J.add([.6, 1.3, 0], [.6, 4.1, 0], .12, .08); J.add([1.6, .4, .45], [.6, 4.1, 0], .07); J.add([1.6, .4, -.45], [.6, 4.1, 0], .07); for (const z of [-.2, .2]) { J.add([.6, 4.1, 0], [-10.6, .8, z], .028, .028, 4); J.add([.6, 4.1, 0], [4.6, .5, z * 2], .035, .035, 4); } J.truss((t) => { const x = 1.2 + 3.4 * t; return [[x, .1, -.5], [x, .1, .5], [x, .75, .5], [x, .75, -.5]]; }, 4, .08, .045); J.mesh(crane, M.coral);
  for (let i = 0; i < 4; i++) block(crane, M.con, .55, 1.3, 1.3, 3.0 + i * .6, -.25, 0, .04); block(crane, M.coat, 1.1, 1.1, .8, -.5, -.35, 1.0, .1); block(crane, M.glass, .5, .5, .82, -.82, -.25, 1.01, .03); block(crane, M.dark, .8, .35, .7, -10.5, -.15, 0, .05);
  fuse(crane); const hook = new Mesh(new CylinderGeometry(.05, .05, 1, 6).translate(0, -.5, 0), M.dark); hook.position.set(-10.5, -.3, 0); crane.add(hook); crane.userData.hook = hook; g.add(crane);
  fuse(g, [T, ...arms, crane]); T.userData.keep = true; Object.assign(g.userData, { arms, crane, top, tower: T }); return g;
}

// 골강판 창고: 완만한 박공 지붕, 말아 올리는 문, 처마, 환기구, 옆문, 홈통. 문은 +z 쪽에 있다
export function shed(g, M, x, z, w, h, d, doors = 2) {
  const y = G0, q = new Group(); q.position.set(x, y, z); g.add(q);
  block(q, M.con, w + .3, .9, d + .3, 0, .3, 0, .03); block(q, M.clad, w, h, d, 0, h / 2 + .1, 0, .04);
  const rise = w * .045; for (const s of [-1, 1]) { const r = block(q, M.clad, w / 2 + .5, .16, d + .8, s * w / 4, h + .2 + rise / 2, 0, .02); r.rotation.z = -s * Math.atan(rise / (w / 2)); }
  block(q, M.steel, w + .7, .22, .16, 0, h + .02, d / 2 + .36, .03); block(q, M.clad, w - .2, rise, .1, 0, h + rise * .3, d / 2 - .02, .01);
  for (let i = 0; i < doors; i++) { const dw = w * .62 / doors, dh = h * .68, dx = (i - (doors - 1) / 2) * w * .80 / doors; block(q, M.steel, dw + .4, dh + .25, .16, dx, dh / 2 + .1, d / 2 + .04, .02); block(q, M.dark, dw, dh, .1, dx, dh / 2 + .02, d / 2 + .10, .01); for (let k = 1; k < 9; k++) block(q, M.tower, dw, .035, .03, dx, k * dh / 9, d / 2 + .16, 0); for (const s of [-1, 1]) cyl(q, M.coral, .09, .9, dx + s * (dw / 2 + .5), .45, d / 2 + .7, 10); }
  for (const s of [-1, 1]) bar(q, M.steel, .07, [s * (w / 2 - .1), h, d / 2 + .1], [s * (w / 2 - .1), .2, d / 2 + .1], .07, 8);
  const n = Math.max(2, Math.round(w / 9)); for (let i = 0; i < n; i++) { const vx = (i / (n - 1) - .5) * w * .6; cyl(q, M.steel, .38, .9, vx, h + rise + .4, -d * .1, 16); cyl(q, M.steel, .56, .16, vx, h + rise + .95, -d * .1, 16); }
  block(q, M.dark, .06, 2.1 * .33 + .4, .7, w / 2 + .03, .55, d * .3, 0); for (const k of [-.2, .12]) { block(q, M.coat, .8, .75, 1.3, w / 2 + .75, .5, d * k, .05); cyl(q, M.dark, .28, .05, w / 2 + .75, .9, d * k, 16); }
  return q;
}
