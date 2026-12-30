// 배 한 척이 두 모습을 갖는다: 해저케이블을 놓는 배, 로켓을 세워 쏘는 배. 길이 100, 뱃머리 +x, 1 단위 = 약 3m
import { Group, Mesh, Color, BufferGeometry, BufferAttribute, BoxGeometry, CylinderGeometry, SphereGeometry, PlaneGeometry, TorusGeometry, TubeGeometry, CatmullRomCurve3, Vector3, MeshStandardMaterial, DoubleSide } from "three";
import { canvasTex, std, box, rod, fuse, lerp, clamp, smoothstep, IVORY, CORAL } from "./kit.js";

export const STAND = new Vector3(-29, 8.4, 0);      // 선 로켓의 바닥 위치(배 기준)
const beam = (s) => 7.4 * (s < .12 ? lerp(.84, 1, smoothstep(s, 0, .12)) : s < .74 ? 1 : Math.pow(Math.max(0, 1 - Math.pow((s - .74) / .26, 2.1)), .72));     // 갑판의 반폭
const waterline = (s) => 7.2 * (s < .16 ? lerp(.5, 1, smoothstep(s, 0, .16)) : s < .66 ? 1 : Math.pow(Math.max(0, 1 - Math.pow((s - .66) / .31, 1.7)), .95));
const deckY = (s) => 5.2 + 3.1 * smoothstep(s, .85, .93) + 1.0 * Math.max(0, s - .93) / .07;
function hull() {
  const N = 96, M = 12, pos = [], col = [], idx = [];
  const red = new Color(CORAL), boot = new Color(0xb43a30), c = new Color();
  for (const side of [1, -1]) {
    const base = pos.length / 3;
    for (let i = 0; i <= N; i++) {
      const s = i / N, D = deckY(s);
      for (let j = 0; j <= M; j++) {
        const v = j / M, y = lerp(-2.4, D, v), k = clamp(y / D, 0, 1), f = Math.pow(k, 1.6);
        const z = lerp(waterline(s) * (y < 0 ? 1 + y * .08 : 1), beam(s), f);
        const rake = s > .8 ? lerp(-3.6, 1.6, k) * smoothstep(s, .8, 1) : 0;
        pos.push(-50 + 100 * s + rake, y, side * z);
        c.copy(y < .9 ? boot : red).multiplyScalar(.97 + .05 * Math.sin(i * 1.7)); col.push(c.r, c.g, c.b);
      }
    }
    for (let i = 0; i < N; i++) for (let j = 0; j < M; j++) {
      const a = base + i * (M + 1) + j, b = a + M + 1;
      side > 0 ? idx.push(a, b, a + 1, b, b + 1, a + 1) : idx.push(a, a + 1, b, b, a + 1, b + 1);
    }
  }
  const g = new BufferGeometry();
  g.setAttribute("position", new BufferAttribute(new Float32Array(pos), 3)); g.setAttribute("color", new BufferAttribute(new Float32Array(col), 3)); g.setIndex(idx); g.computeVertexNormals();
  return g;
}
function deck(inset, drop) {
  const N = 96, pos = [], idx = [];
  for (let i = 0; i <= N; i++) { const s = i / N, x = -50 + 100 * s + (s > .8 ? 1.6 * smoothstep(s, .8, 1) : 0), z = Math.max(0, beam(s) - inset), y = deckY(s) - drop; pos.push(x, y, z, x, y, -z); }
  for (let i = 0; i < N; i++) { const a = 2 * i; idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
  const g = new BufferGeometry(); g.setAttribute("position", new BufferAttribute(new Float32Array(pos), 3)); g.setIndex(idx); g.computeVertexNormals(); return g;
}

const cyl = (g, mat, r, h, x, y, z, seg = 40, axis = "y") => { const m = new Mesh(new CylinderGeometry(r, r, h, seg), mat); m.position.set(x, y, z); if (axis === "z") m.rotation.x = Math.PI / 2; if (axis === "x") m.rotation.z = Math.PI / 2; m.castShadow = m.receiveShadow = true; g.add(m); return m; };
export function makeShip() {
  const g = new Group(), mHull = new MeshStandardMaterial({ vertexColors: true, roughness: .48, metalness: .05, side: DoubleSide });
  const mDeck = std(0xd9cbb6, .85), mRed = std(CORAL, .6), mWhite = std(IVORY, .55), mDark = std(0x20264f, .3, .3), mSteel = std(0xe9dfcc, .5, .2), mHole = std(0x1b2168, .9);
  const h = new Mesh(hull(), mHull); h.castShadow = h.receiveShadow = true; g.add(h);
  const d = new Mesh(deck(.12, .55), mDeck); d.receiveShadow = true; g.add(d);
  const sg = new PlaneGeometry(12.3, 7.6), sp = sg.attributes.position; for (let i = 0; i < 4; i++) if (sp.getY(i) < 0) sp.setX(i, sp.getX(i) * .56); const st = new Mesh(sg, mRed); st.position.set(-50, 1.5, 0); st.rotation.y = -Math.PI / 2; g.add(st);
  // 뒤 갑판의 긴 개구부. 장비가 이 아래로 내려가고 로켓이 올라온다
  const hole = new Mesh(new PlaneGeometry(51, 11.6), mHole); hole.rotation.x = -Math.PI / 2; hole.position.set(-12.5, 4.74, 0); hole.receiveShadow = true; g.add(hole);
  for (const z of [-5.9, 5.9]) box(g, mRed, 51.6, .5, .3, -12.5, 4.95, z); for (const x of [-38.2, 13.2]) box(g, mRed, .3, .5, 12, x, 4.95, 0);
  for (const z of [-7.1, 7.1]) { for (let x = -48; x < 14; x += 3) box(g, mWhite, .1, 1.1, .1, x, 5.4, z); for (const y of [5.5, 5.95]) box(g, mWhite, 62, .07, .07, -17, y, z); }
  // 앞쪽 선교
  const X = 24;
  box(g, mWhite, 10, 5.2, 12.8, X, 7.4, 0); box(g, mWhite, 8.4, 5, 12, X + .4, 12.2, 0);
  for (let i = 0; i < 5; i++) { const y = 6.2 + i * 1.9; box(g, mSteel, i < 3 ? 10.3 : 8.7, .12, i < 3 ? 13.1 : 12.3, X + (i < 3 ? 0 : .4), y + .95, 0); for (const f of [6.42, -6.42]) for (let j = 0; j < 6; j++) box(g, mDark, .7, .5, .06, X - 3.4 + j * 1.35, y, f * (i < 3 ? 1 : .94)); for (let j = 0; j < 8; j++) box(g, mDark, .06, .5, .7, X - (i < 3 ? 5.02 : 3.82), y, -4.6 + j * 1.3); }
  box(g, mWhite, 6, 2.2, 11, X + 1.4, 15.8, 0); box(g, mWhite, 2.8, .5, 16.6, X + 2.4, 14.8, 0);
  box(g, mDark, .08, .9, 10.4, X + 4.42, 16.1, 0); box(g, mDark, .08, .9, 10.4, X - 1.62, 16.1, 0); for (const z of [-5.52, 5.52]) box(g, mDark, 5, .9, .08, X + 1.4, 16.1, z);
  box(g, mSteel, 6.4, .16, 11.4, X + 1.4, 17, 0); box(g, mWhite, 2.4, 1.2, 3.4, X + 1.4, 17.6, 0); rod(g, mWhite, .16, 5.6, X + 1.4, 20.6, 0); box(g, mWhite, .16, .16, 3.4, X + 1.4, 21.4, 0); box(g, mWhite, .3, .22, 2.2, X + 1.8, 19.8, 0);
  for (const z of [-3.8, 3.8]) { const r = new Mesh(new SphereGeometry(.85, 18, 14), mWhite); r.position.set(X + 1, 18, z); r.castShadow = true; g.add(r); }
  for (const z of [-4, 4]) { box(g, mRed, 2, 3.6, 1.6, X - 2.4, 16.2, z); box(g, mDark, 2.05, .6, 1.65, X - 2.4, 17.6, z); }
  for (const z of [-7, 7]) { const b = new Mesh(new SphereGeometry(1, 16, 12), mRed); b.scale.set(1.9, .7, .62); b.position.set(X - 1, 9.4, z); b.castShadow = true; g.add(b); }
  // 뱃머리의 헬기 갑판
  cyl(g, mWhite, 5.6, .35, 39.6, 11.4, 0, 8).rotation.y = Math.PI / 8; for (const [r, w] of [[3.6, .16]]) { const t = new Mesh(new TorusGeometry(r, w, 6, 48), mRed); t.rotation.x = Math.PI / 2; t.position.set(39.6, 11.6, 0); t.scale.z = .3; g.add(t); }
  box(g, mRed, .5, .08, 2.6, 38.9, 11.6, 0); box(g, mRed, .5, .08, 2.6, 40.3, 11.6, 0); box(g, mRed, 1.4, .08, .5, 39.6, 11.6, 0);
  for (const [x, z] of [[36, 3], [36, -3], [42.6, 2], [42.6, -2]]) rod(g, mWhite, .2, 4.4, x, 9.2, z);
  const bulb = new Mesh(new SphereGeometry(1, 18, 14), std(0x9d2c25, .6)); bulb.scale.set(3.0, 1.0, 1.1); bulb.position.set(45.4, -1.0, 0); g.add(bulb);
  // 갑판 기중기
  for (const s of [1, -1]) { cyl(g, mWhite, .8, 6, 15.6, 8, s * 5.6, 20); box(g, mRed, 1.9, 1.7, 1.7, 15.6, 11.5, s * 5.6); const b = box(g, mRed, 15, .7, .6, 8.6, 12.6, s * 5.9); b.rotation.z = -.06; }
  // 해저케이블 장비: 케이블을 감아 둔 회전 통 셋, 장력 장치
  const gear = new Group(), coil = canvasTex(64, 256, (x, w, hh) => { x.fillStyle = "#f4715f"; x.fillRect(0, 0, w, hh); for (let y = 0; y < hh; y += 16) { x.fillStyle = "rgba(120,24,30,.55)"; x.fillRect(0, y, w, 3); x.fillStyle = "rgba(255,226,210,.5)"; x.fillRect(0, y + 7, w, 3); } });
  const spiral = canvasTex(512, 512, (x) => { x.fillStyle = "#f4715f"; x.fillRect(0, 0, 512, 512); x.translate(256, 256); for (let r = 60; r < 256; r += 13) { x.strokeStyle = "rgba(120,24,30,.6)"; x.lineWidth = 3; x.beginPath(); x.arc(0, 0, r, 0, 6.3); x.stroke(); x.strokeStyle = "rgba(255,226,210,.55)"; x.beginPath(); x.arc(0, 0, r + 6, 0, 6.3); x.stroke(); } });
  const mCoil = std(0xffffff, .7, 0, { map: coil }), mTop = std(0xffffff, .7, 0, { map: spiral });
  for (const x of [-27.6, -13.6, .4]) {
    cyl(gear, mWhite, 5.7, .5, x, 5.1, 0, 56);
    const c = new Mesh(new CylinderGeometry(4.9, 4.9, 3.2, 56), [mCoil, mTop, mTop]); c.position.set(x, 6.9, 0); c.castShadow = c.receiveShadow = true; gear.add(c);
    cyl(gear, mWhite, 1.25, 4.3, x, 7.4, 0, 24); for (let i = 0; i < 16; i++) { const a = i * Math.PI / 8; rod(gear, mWhite, .15, 4, x + Math.cos(a) * 5.35, 7.2, Math.sin(a) * 5.35); }
    const t = new Mesh(new TorusGeometry(5.35, .16, 6, 56), mWhite); t.rotation.x = Math.PI / 2; t.position.set(x, 9.2, 0); t.castShadow = true; gear.add(t);
  }
  fuse(gear); g.add(gear);
  const tail = new Group(); tail.position.set(-46, 5, 0);                       // 뱃고물의 문형 기중기와 케이블
  for (const z of [-5.4, 5.4]) { box(tail, mRed, 1, 11, .9, 0, 5.5, z); } box(tail, mRed, 1.2, 1.1, 11.8, 0, 11, 0); for (const z of [-2, 2]) box(tail, mWhite, .6, 1.6, .6, 0, 9.8, z);
  box(tail, mWhite, 4.6, 1.6, 2.4, 3.6, 1.1, 0); box(tail, mRed, 4.2, .6, 2.5, 3.6, 2.4, 0); fuse(tail); g.add(tail);
  for (const z of [-3.4, 0, 3.4]) { cyl(g, mWhite, 2.1, .9, -50.4, 5.3, z, 32, "z"); cyl(g, mRed, 1.5, 1.0, -50.4, 5.3, z, 32, "z"); }
  const line = new Group(), mLine = std(0xff7a6b, .5, 0, { emissive: 0xff5a48, emissiveIntensity: .25 });
  const lay = new Mesh(new TubeGeometry(new CatmullRomCurve3([[-22, 8.8, 0], [-34, 8.2, 0], [-42, 7.9, 0], [-50.4, 7.5, 0], [-53, 6.4, 0], [-56, 3.6, 0], [-61, .9, 0], [-68, -.3, 0]].map((p) => new Vector3(...p))), 60, .42, 8), mLine); lay.castShadow = true; line.add(lay); g.add(line);
  // 발사 장비: 받침과 로켓을 눕혔다 세우는 틀
  const table = new Group(); const [px, py] = [STAND.x, STAND.y]; cyl(table, mSteel, 2.7, .7, px, py - .35, 0, 32); for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3; box(table, mDark, .6, 3.4, .6, px + Math.cos(a) * 2.6, py - 2.2, Math.sin(a) * 2.6); }
  for (const s of [1, -1]) { const b = box(table, mSteel, 6, .5, 8.6, px + s * 3.4, 5.8, 0); b.rotation.z = -s * .5; } fuse(table); g.add(table);
  const frame = new Group(); frame.position.set(px + 3, py - 1.2, 0);           // 축은 받침 앞쪽 아래. 눕히면 +x 로 눕는다
  for (const z of [-1.5, 1.5]) for (const x of [0, 2]) box(frame, mRed, .4, 35, .4, x, 17.5, z);
  for (let i = 0; i < 14; i++) { const y = i * 2.5 + .4; for (const z of [-1.5, 1.5]) { const b = box(frame, mRed, .22, 3.1, .22, 1, y + 1.2, z); b.rotation.z = i % 2 ? .67 : -.67; } box(frame, mRed, .3, .3, 3, 0, y, 0); }
  for (const y of [8, 19, 31]) { box(frame, mWhite, 1.6, .7, 4.2, -.6, y, 0); for (const z of [-2, 2]) box(frame, mWhite, 2.6, .7, .4, -2.2, y, z); } fuse(frame); g.add(frame);
  fuse(g, [gear, tail, line, table, frame]); Object.assign(g.userData, { gear, tail, line, table, frame }); return g;
}
