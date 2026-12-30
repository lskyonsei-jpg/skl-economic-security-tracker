// 해상 발사대, 로켓(1단과 2단), 불꽃, 연기, 구름. 1 단위 = 약 3m 로 배와 같은 축척이다.
import { Group, Mesh, InstancedBufferGeometry, InstancedBufferAttribute, BufferGeometry, BufferAttribute, PlaneGeometry, LatheGeometry, CylinderGeometry, SphereGeometry, ExtrudeGeometry, Shape, Vector2, Vector3, Vector4, MeshStandardMaterial, ShaderMaterial, DoubleSide } from "three";
import { rnd, canvasTex, std, box, rod, NOISE, fuse, lerp, IVORY, CORAL } from "./kit.js";

export const BASE = 10.6, BOOST = 23.7, SHIP2 = 17, R0 = 1.5, CATCH = 14.4;   // 발사대 위 높이, 1단과 2단 길이, 반지름, 회수 때 1단 바닥 높이

// 두 점을 잇는 막대
const A = new Vector3(), Y = new Vector3(0, 1, 0);
function bar(g, mat, r, p, q) {
  A.set(q[0] - p[0], q[1] - p[1], q[2] - p[2]); const len = A.length(), m = new Mesh(new CylinderGeometry(r, r, len, 6), mat);
  m.position.set((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2); m.quaternion.setFromUnitVectors(Y, A.normalize()); m.castShadow = m.receiveShadow = true; g.add(m); return m;
}

export function makePad() {
  const g = new Group(), mIv = std(IVORY, .6), mRed = std(CORAL, .55), mDk = std(0x2a3170, .55, .2), mSt = std(0xd9d2cc, .5, .25), mDeck = std(0xcfc8c6, .85);
  // 갑판과 다리
  box(g, mDeck, 58, 1.6, 40, 2, 5.2, 0); box(g, mRed, 58.6, .8, 40.6, 2, 4.2, 0); box(g, mIv, 58.4, .35, 40.4, 2, 6.05, 0);
  for (const x of [-22, 2, 26]) for (const z of [-15, 15]) { const c = new Mesh(new CylinderGeometry(2.3, 2.3, 9, 24), mIv); c.position.set(x, .2, z); c.castShadow = true; g.add(c); const r = new Mesh(new CylinderGeometry(2.36, 2.36, 1.1, 24), mRed); r.position.set(x, 2.2, z); g.add(r); }
  for (const z of [-15, 15]) { bar(g, mRed, .35, [-22, 1, z], [2, 4, z]); bar(g, mRed, .35, [26, 1, z], [2, 4, z]); }
  for (let i = 0; i < 30; i++) for (const z of [-20, 20]) bar(g, mIv, .06, [-26.5 + i * 2, 6, z], [-26.5 + i * 2, 7.3, z]);
  for (const z of [-20, 20]) for (const y of [6.7, 7.3]) bar(g, mIv, .06, [-26.5, y, z], [31, y, z]);
  // 로켓 받침
  const ring = new Mesh(new CylinderGeometry(3.1, 3.3, 1, 32, 1, true), std(0xe9dfcc, .5, .2, { side: DoubleSide })); ring.position.y = BASE - .5; ring.castShadow = true; g.add(ring);
  for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3 + .3; bar(g, mDk, .42, [Math.cos(a) * 4.1, 5.9, Math.sin(a) * 4.1], [Math.cos(a) * 3, BASE - .3, Math.sin(a) * 3]); }
  // 격납동, 탱크
  box(g, mIv, 13, 8, 11, -18, 10, -11); box(g, mRed, 13.3, .7, 11.3, -18, 14.2, -11); box(g, mDk, 5, 5.4, .1, -18, 8.8, -5.45); for (let i = 0; i < 5; i++) box(g, mDk, .1, .8, 1.1, -11.45, 11.6, -15 + i * 2);
  for (let i = 0; i < 4; i++) { const c = new Mesh(new CylinderGeometry(1.7, 1.7, 7, 28), mIv); c.position.set(-24.5 + i * 4.1, 9.5, -1); c.castShadow = c.receiveShadow = true; g.add(c); const d = new Mesh(new SphereGeometry(1.7, 28, 12, 0, 7, 0, 1.571), mIv); d.scale.y = .5; d.position.set(-24.5 + i * 4.1, 13, -1); d.castShadow = true; g.add(d); const s = new Mesh(new CylinderGeometry(1.73, 1.73, .5, 28), mRed); s.position.set(-24.5 + i * 4.1, 11.8, -1); g.add(s); }
  for (const z of [2, 2.6]) bar(g, mSt, .16, [-24, 6.5, z], [-3, 6.5, z]);
  // 회수탑: 네 기둥과 가새
  const X = 10.5, h = 2.7, top = 62, L = [[X - h, -h], [X + h, -h], [X + h, h], [X - h, h]];
  for (const [x, z] of L) box(g, mRed, .8, top - 6, .8, x, 6 + (top - 6) / 2, z);
  const N = 12, dy = (top - 6) / N;
  for (let i = 0; i < N; i++) for (let k = 0; k < 4; k++) { const p = L[k], q = L[(k + 1) % 4], y = 6 + i * dy; bar(g, mRed, .2, [p[0], y + dy, p[1]], [q[0], y + dy, q[1]]); i % 2 ^ k % 2 ? bar(g, mRed, .16, [p[0], y, p[1]], [q[0], y + dy, q[1]]) : bar(g, mRed, .16, [p[0], y + dy, p[1]], [q[0], y, q[1]]); }
  box(g, mDk, 1.3, top - 8, 1.3, X, 6 + (top - 8) / 2, 0);
  box(g, mIv, 7, 1.1, 7, X, top + .4, 0); box(g, mIv, 2.6, 2.4, 3.4, X + 1, top + 2, 0); box(g, mRed, 12, .7, .8, X - 5, top + 2.4, 0); rod(g, mIv, .14, 9, X + 1.4, top + 7, 0);
  box(g, mIv, 1.0, .9, 2.2, X - 5.8, 49, 0); box(g, mRed, 6, .5, 1.1, X - 3.6, 49, 0);          // 2단 연결 팔
  // 회수 팔: 탑의 양옆에 축을 두고 집게처럼 닫힌다
  const arms = [];
  for (const s of [1, -1]) {
    const a = new Group(), len = 16; a.position.set(X - h - .2, 36, s * 3.0);
    for (const y of [0, 2.3]) for (const z of [0, s * 1.1]) box(a, mDk, len, .3, .3, -len / 2, y, z);
    for (let i = 0; i < 8; i++) { const x0 = -i * 2, x1 = x0 - 2; for (const z of [0, s * 1.1]) bar(a, mDk, .11, [x0, i % 2 ? 0 : 2.3, z], [x1, i % 2 ? 2.3 : 0, z]); bar(a, mDk, .09, [x1, 2.3, 0], [x1, 2.3, s * 1.1]); bar(a, mDk, .09, [x1, 0, 0], [x1, 0, s * 1.1]); }
    box(a, mRed, len - 1, .35, .5, -len / 2 - .4, 2.6, -s * .1); fuse(a); a.userData.s = s; g.add(a); arms.push(a);
  }
  box(g, mDk, 2, 4.6, 7.4, X - h, 37, 0);
  // 탑 꼭대기에서 도는 기중기: 새 2단을 들어 온다
  const crane = new Group(); crane.position.set(X, top + 2.6, 0); box(crane, mRed, 14, .9, 1.1, -5, .4, 0); box(crane, mDk, 3, 2, 2, 4, .2, 0); box(crane, mIv, 1.4, 1, 1.6, -10.5, -.3, 0); for (let i = 0; i < 6; i++) bar(crane, mRed, .12, [-i * 2, .8, 0], [-i * 2 - 1, 2.2, 0]), bar(crane, mRed, .12, [-i * 2 - 1, 2.2, 0], [-i * 2 - 2, .8, 0]); box(crane, mRed, 12, .25, .25, -5.5, 2.2, 0);
  fuse(crane); const hook = new Mesh(new CylinderGeometry(.09, .09, 1, 6).translate(0, -.5, 0), mDk); hook.position.set(-10.5, -.6, 0); crane.add(hook); crane.userData.hook = hook; g.add(crane);
  fuse(g, [...arms, crane]); Object.assign(g.userData, { arms, crane, top }); return g;
}

// 몸체 무늬: 세로는 v, 둘레는 u
const skin = (o) => canvasTex(1024, 1024, (x, w, h) => {
  x.fillStyle = "#f8efdf"; x.fillRect(0, 0, w, h);
  for (let i = 0; i < 260; i++) { x.fillStyle = `rgba(${rnd() < .5 ? "255,255,255" : "120,105,120"},${rnd() * .07})`; x.fillRect(rnd() * w, rnd() * h, 4 + rnd() * 60, 20 + rnd() * 120); }
  if (o.tile) { x.fillStyle = "#262d78"; x.fillRect(w * .5, 0, w * .5, h); for (let j = 0; j < 72; j++) for (let i = 0; i < 26; i++) { const k = rnd(); x.fillStyle = k < .5 ? `rgba(120,135,235,${k * .3})` : `rgba(10,12,60,${(k - .5) * .5})`; x.fillRect(w * .5 + i * 19.7 + (j % 2) * 9.8, j * 14.2, 18.2, 12.8); } }
  for (let i = 1; i < o.rings; i++) { const y = (i / o.rings) * h; x.fillStyle = "rgba(70,60,100,.34)"; x.fillRect(0, y, w, 2.5); x.fillStyle = "rgba(255,255,255,.5)"; x.fillRect(0, y + 2.5, w, 2); }
  for (const [a, b, c] of o.bands) { x.fillStyle = c; x.fillRect(0, (1 - b) * h, w, (b - a) * h); }
  if (o.soot) { const s = x.createLinearGradient(0, h, 0, h * .55); s.addColorStop(0, "rgba(60,50,110,.62)"); s.addColorStop(.4, "rgba(70,60,120,.22)"); s.addColorStop(1, "rgba(70,60,120,0)"); x.fillStyle = s; x.fillRect(0, h * .5, w, h * .5); for (let i = 0; i < 70; i++) { x.fillStyle = `rgba(50,40,90,${rnd() * .16})`; const y = h * (.6 + rnd() * .4); x.fillRect(rnd() * w, y, 4 + rnd() * 16, h - y); } }
});
const lathe = (pts, mat) => { const m = new Mesh(new LatheGeometry(pts.map(([r, y]) => new Vector2(r, y)), 56), mat); m.castShadow = m.receiveShadow = true; return m; };
function engines(g, mat, list, y) { for (const [r, n, s] of list) for (let i = 0; i < n; i++) { const a = (i / n) * 6.283 + r, m = new Mesh(new CylinderGeometry(.13 * s, .3 * s, .8 * s, 14, 1, true), mat); m.position.set(Math.cos(a) * r, y - .3 * s, Math.sin(a) * r); g.add(m); } }

export function makeBooster() {
  const g = new Group(), mCh = std(0xe9dfcc, .5, .1), mSkin = new MeshStandardMaterial({ map: skin({ rings: 14, soot: true, bands: [[.60, .665, "#f25f4c"], [.675, .685, "#f25f4c"], [.955, 1, "#2a3170"]] }), roughness: .42, metalness: .12 });
  const mDk = std(0x2a3170, .45, .3), mBell = std(0x8d90b8, .35, .6, { side: DoubleSide });
  const pts = []; for (let i = 0; i <= 40; i++) pts.push([R0, (BOOST * i) / 40]); g.add(lathe(pts, mSkin));
  const cap = new Mesh(new CylinderGeometry(R0 - .02, R0 - .02, .1, 40), mDk); cap.position.y = BOOST - .4; g.add(cap); const low = cap.clone(); low.position.y = .12; g.add(low);
  engines(g, mBell, [[0, 1, 1], [.62, 6, 1], [1.2, 12, .9]], 0);
  for (let i = 0; i < 4; i++) { const a = i * Math.PI / 2 + .78, q = new Group(); q.rotation.y = a;          // 긴 덮개, 격자 날개
    box(q, mCh, .5, 8.6, .8, R0 + .08, 4.4, 0);
    const f = new Group(); f.position.set(R0, BOOST - 2.6, 0); for (let k = 0; k <= 4; k++) { box(f, mDk, .07, .42, 1.9, .25 + k * .42, 0, 0); box(f, mDk, 1.75, .42, .07, 1.1, 0, -.95 + k * .475); } q.add(f); g.add(q); }
  for (const z of [1, -1]) box(g, mDk, .7, .35, .5, 0, BOOST - 1.6, z * (R0 + .2));                          // 회수 팔에 걸리는 핀
  return fuse(g);
}
export function makeUpper() {
  const g = new Group(), mSkin = new MeshStandardMaterial({ map: skin({ rings: 9, tile: true, bands: [[.03, .06, "#f25f4c"]] }), roughness: .42, metalness: .1 });
  const mDk = std(0x2a3170, .5, .2), mBell = std(0x8d90b8, .35, .6, { side: DoubleSide }), pts = [];
  for (let i = 0; i <= 24; i++) pts.push([R0, (11.2 * i) / 24]); for (let i = 1; i <= 26; i++) { const t = i / 26; pts.push([R0 * Math.pow(Math.max(0, 1 - Math.pow(t, 1.9)), .72), 11.2 + (SHIP2 - 11.2) * t]); }
  // 회전체의 v 는 점의 순번이라 높이로 다시 매긴다
  const fixV = (b) => { const uv = b.geometry.attributes.uv, po = b.geometry.attributes.position; for (let i = 0; i < uv.count; i++) uv.setY(i, po.getY(i) / SHIP2); return b; };
  g.add(fixV(lathe(pts.slice(0, 25), mSkin)));
  // 앞부분은 좌우로 갈라지는 덮개다. 우주에서 벌어지면 안에 쌓인 위성이 나온다
  const mNose = mSkin.clone(); mNose.side = DoubleSide; const nose = [1, -1].map((s) => { const q = new Group(), h = fixV(new Mesh(new LatheGeometry(pts.slice(24).map(([r, y]) => new Vector2(r, y)), 28, s > 0 ? 0 : Math.PI, Math.PI), mNose)), uv = h.geometry.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setX(i, uv.getX(i) * .5 + (s > 0 ? 0 : .5)); h.castShadow = h.receiveShadow = true; q.add(h); h.position.set(-s * R0, -11.2, 0); q.position.set(s * R0, 11.2, 0); q.userData.s = s; return q; });
  const lid = new Mesh(new CylinderGeometry(R0 - .02, R0 - .02, .1, 40), std(0x2a3170, .5, .2)); lid.position.y = 11.2; g.add(lid);
  const cap = new Mesh(new CylinderGeometry(R0 - .02, R0 - .02, .1, 40), mDk); cap.position.y = .1; g.add(cap); engines(g, mBell, [[.45, 3, 1.1], [1.0, 3, 1.5]], 0);
  const flap = (w, h, k) => { const s = new Shape(); s.moveTo(0, 0); s.lineTo(w, h * .08); s.lineTo(w, h * .55); s.lineTo(0, h); s.closePath(); const m = new Mesh(new ExtrudeGeometry(s, { depth: .22, bevelEnabled: false }), mDk); m.castShadow = true; return m; };
  for (const s of [1, -1]) { const a = flap(2.0, 5.2); a.scale.x = s; a.position.set(s * (R0 - .1), .3, -.11); g.add(a); const f = flap(1.35, 3.2); f.scale.x = s; f.position.set(s * (R0 - .32) - s * R0, .8, -.11); nose[s > 0 ? 0 : 1].add(f); }
  for (const m of [...g.children, ...nose.flatMap((q) => q.children)]) if (m.scale.x < 0) { m.geometry = m.geometry.clone().scale(-1, 1, 1); m.scale.x = 1; const ix = m.geometry.attributes.position; for (const at of Object.values(m.geometry.attributes)) for (let i = 0; i < at.count; i += 3) for (let k = 0; k < at.itemSize; k++) { const p = i * at.itemSize + k, q = (i + 2) * at.itemSize + k, v = at.array[p]; at.array[p] = at.array[q]; at.array[q] = v; } }
  g.add(...nose); fuse(g, nose); g.userData.open = (o) => { for (const q of nose) q.rotation.z = -q.userData.s * o * 2.05; }; return g;
}

// 불꽃: 안쪽은 아이보리, 바깥과 끝은 코랄. 높이 오를수록 넓게 퍼진다
export function makeFlame(U) {
  const pts = []; for (let i = 0; i <= 40; i++) pts.push(new Vector2(1, i / 40));
  const u = { uT: U.uT, uLen: { value: 10 }, uRad: { value: 1.3 }, uWide: { value: 0 }, uP: { value: 0 } };
  const m = new Mesh(new LatheGeometry(pts, 40), new ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, side: DoubleSide, premultipliedAlpha: true,
    vertexShader: `uniform float uLen,uRad,uWide,uT;varying vec2 k;varying vec3 n,v;
void main(){float t=position.y;k=uv;float r=uRad*(mix(1.,.86+.35*sin(t*3.1),1.-uWide)*(1.+.75*t-1.05*pow(t,4.))+uWide*pow(t,.55)*3.2);
vec3 q=vec3(position.x*r,-t*uLen,position.z*r);n=normalize(normalMatrix*vec3(position.x,.12,position.z));vec4 e=modelViewMatrix*vec4(q,1.);v=normalize(-e.xyz);gl_Position=projectionMatrix*e;}`,
    fragmentShader: `precision highp float;varying vec2 k;varying vec3 n,v;uniform float uT,uLen,uRad,uWide,uP;${NOISE}
void main(){float t=k.y,f=pow(abs(dot(normalize(n),normalize(v))),mix(1.5,2.6,uWide));
float s=fbm(vec2(k.x*14.,t*uLen*.32-uT*9.)),d=pow(.5+.5*cos(t*uLen/uRad*1.7),5.)*exp(-t*4.5)*(1.-uWide);
float a=f*(1.-smoothstep(.25+s*.45,1.,t))*(.72+.5*s)+d*f*.5;a*=mix(1.,.42*exp(-t*1.6)+.10,uWide);
vec3 c=mix(vec3(1.,.985,.94),vec3(1.,.70,.50),smoothstep(.10,.5,t+(1.-f)*.42));c=mix(c,vec3(.98,.42,.34),smoothstep(.45,.95,t+(1.-f)*.35));c=mix(c,vec3(.78,.74,1.),uWide*.65);
a=clamp(a*uP,0.,1.);gl_FragColor=vec4(c*a*1.12,a*.86);}` }));
  m.frustumCulled = false; m.renderOrder = 3; m.userData.u = u; return m;
}

// 연기: 스크롤 위치만으로 자리가 정해지므로 되돌려도 같은 모양이다. 모양은 전부 셰이더에서 계산한다
export function makeSmoke(U, C, view) {
  const NG = 190, NT = 120, list = [];
  for (let i = 0; i < NG; i++) { const j = rnd() < .72, a = j ? (rnd() < .5 ? 0 : Math.PI) + (rnd() - .5) * 1.5 : rnd() * 6.283; list.push([a, rnd(), Math.pow(rnd(), .75), 0]); }
  list.sort((p, q) => (Math.cos(p[0]) * p[2] * view.x + Math.sin(p[0]) * p[2] * view.z) - (Math.cos(q[0]) * q[2] * view.x + Math.sin(q[0]) * q[2] * view.z));
  for (let i = 0; i < NT; i++) list.unshift([rnd() * 6.283, Math.pow((i + rnd()) / NT, 1.25), rnd(), 1]);
  const g = new InstancedBufferGeometry(); g.setAttribute("position", new BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
  g.setAttribute("s", new InstancedBufferAttribute(new Float32Array(list.flat()), 4)); g.instanceCount = list.length;
  const u = { ...U, uTau: { value: 0 }, uH: { value: 0 }, uC: { value: C }, uAmt: { value: 1 }, uTrail: { value: 1 } };
  const m = new Mesh(g, new ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false,
    vertexShader: `attribute vec4 s;uniform float uTau,uH,uT,uAmt,uTrail;uniform vec3 uC;uniform vec4 uFire;varying vec2 k;varying float o,w,z;
float r(float x){return fract(sin(x*91.7+s.x*47.3)*437.5);}
void main(){vec3 c;float q,g=s.z;z=s.x*7.+s.y*31.;
if(s.w<.5){float a=uTau-s.y*1.15,e=1.-exp(-max(a,0.)*1.25);float R=(4.+g*62.*uAmt)*e;
  q=(5.2+r(1.)*10.5)*(.3+e*1.05+max(a,0.)*.16)*(.35+.65*uAmt);
  c=vec3(cos(s.x)*R*1.25,1.5+q*.55+e*r(2.)*(9.+15.*(1.-g))*uAmt+max(a,0.)*2.2*r(3.),sin(s.x)*R*.75);
  o=smoothstep(0.,.14,a)*(1.-smoothstep(mix(.35,1.9,step(.5,uAmt))+r(4.)*.9,mix(1.5,3.5,step(.5,uAmt)),a))*.96;}
else{float h=s.y*330.,a=(uH-h)/(26.+h*.35),e=1.-exp(-max(a,0.)*.9);q=(1.5+3.8*e+h*.018)*(.75+.6*r(1.))+max(a,0.)*1.1;
  c=vec3((r(2.)-.5)*q*.9+sin(h*.03)*e*4.,${BASE.toFixed(1)}+h-6.-e*3.,(r(3.)-.5)*q*.9);o=smoothstep(0.,.10,a)*(1.-smoothstep(1.3,3.1+r(4.),a))*.85*uTrail;}
c+=uC;w=exp(-distance(c,uFire.xyz)/mix(17.,9.,s.w))*uFire.w;k=position.xy;if(o<.004)q=0.;
float t=r(5.)*6.28+uT*.03;vec4 e=viewMatrix*vec4(c,1.);e.xy+=position.xy*q;gl_Position=projectionMatrix*e;}`,
    fragmentShader: `precision highp float;varying vec2 k;varying float o,w,z;uniform float uT,uNight;${NOISE}
void main(){float r=length(k);if(r>1.)discard;vec2 p=k*1.25+vec2(z,z*.37)+vec2(0.,-uT*.05);float n=fbm(p),m=fbm(p+vec2(-.12,.36));
float a=(1.-smoothstep(.52,.93,r+(n-.47)*.62))*(1.-smoothstep(.84,1.,r));float l=clamp(.60+(n-m)*.95+dot(k,vec2(-.22,.50)),0.,1.);
vec3 c=mix(vec3(.60,.60,.93),vec3(1.,.972,.925),smoothstep(.08,.78,l));c=mix(c,vec3(1.,.60,.42)+vec3(.0,.28,.32)*smoothstep(.6,1.5,w),clamp(w*(1.15-l*.35),0.,.96));
c=mix(c,c*vec3(.55,.56,.92),uNight*.7);gl_FragColor=vec4(c,a*o);}` }));
  m.frustumCulled = false; m.renderOrder = 2; m.userData.u = u; return m;
}

// 화면을 스쳐 가는 구름. 밀도 1 이면 화면을 모두 덮어, 우주에서 바다로 내려오는 장면을 잇는다
export function makeCloud(U) {
  const u = { uT: U.uT, uD: { value: 0 }, uY: { value: 0 }, uA: { value: 1 } };
  const m = new Mesh(new PlaneGeometry(2, 2), new ShaderMaterial({ uniforms: u, transparent: true, depthTest: false, depthWrite: false,
    vertexShader: "varying vec2 k;void main(){k=position.xy;gl_Position=vec4(position.xy,0.,1.);}",
    fragmentShader: `precision highp float;varying vec2 k;uniform float uT,uD,uY,uA;${NOISE}
float f6(vec2 p){float a=.5,s=0.;for(int i=0;i<6;i++){s+=a*vn(p);p=mat2(1.6,1.2,-1.2,1.6)*p;a*=.5;}return s;}
void main(){vec2 p=vec2(k.x*uA*.62,k.y)*1.15+vec2(uT*.012,uY);vec2 q=vec2(fbm(p*1.1+3.),fbm(p*1.1+9.));vec2 w=p*1.2+q*1.25;float n=f6(w),m=f6(w+vec2(-.10,.26));
float a=smoothstep(1.0-uD*1.12,1.34-uD*1.12,n+.12);float l=smoothstep(-.17,.15,(n-m)+(n-.5)*.35+k.y*.03);
vec3 c=mix(vec3(.60,.63,.97),vec3(1.,.976,.94),l);c=mix(c,vec3(.93,.93,1.),smoothstep(.75,1.,uD)*.45);gl_FragColor=vec4(c,a);}` }));
  m.frustumCulled = false; m.renderOrder = 9; m.userData.u = u; return m;
}
