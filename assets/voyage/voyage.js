// 비공개 사이트 첫 화면의 스크롤 장면(2026-12-30). 배가 돌아 나가고, 해상 발사대에서 로켓이 오르고, 2단이 별과 인공위성이 되고, 1단이 내려와 탑의 팔에 회수된다.
// 고친 뒤 묶는다: npx esbuild assets/voyage/voyage.js --bundle --minify --format=esm --outfile=assets/voyage/voyage.min.js  (three 는 npm i three)
// 장면의 순서와 위치는 아래 KEYS 와 PATH 에서 고친다. p 는 스크롤 진행(0~1).
import {
  WebGLRenderer, Scene, PerspectiveCamera, Vector3, Color, Group, Mesh, InstancedMesh, Object3D, BufferGeometry, BufferAttribute, BoxGeometry,
  CylinderGeometry, SphereGeometry, PlaneGeometry, LatheGeometry, Vector2, MeshStandardMaterial, MeshBasicMaterial, ShaderMaterial, DirectionalLight, HemisphereLight,
  CanvasTexture, RepeatWrapping, Points, Sprite, SpriteMaterial, AdditiveBlending, DoubleSide, BackSide, CatmullRomCurve3, SRGBColorSpace, PCFShadowMap, TextureLoader, PointLight, Quaternion, Vector4,
} from "three";

import { rnd, canvasTex, std, box, rod, NOISE, fuse, lerp, clamp, smoothstep, IVORY, CORAL } from "./kit.js";
import { makePad, makeBooster, makeUpper, makeFlame, makeSmoke, makeCloud, BASE, BOOST, CATCH } from "./rocket.js";

// ---------------------------------------------------------------- 진행표
// 배의 경로(x, z). 카메라는 +z 쪽에서 본다.
const PATH = [[30, -4], [2, 14], [-30, 38], [-55, 72], [-46, 112], [-6, 134], [46, 120], [104, 76], [190, -20], [380, -300], [800, -1100], [1500, -2700], [2300, -4700]];
const PAD = new Vector3(150, 0, -420);          // 해상 발사대
const CUT = .874;                               // 구름이 화면을 덮은 순간. 여기서 우주에서 바다로 바꾼다
// 이름: [[스크롤 진행 p, 값], ...]
const KEYS = {
  dist: [[0, 0], [.06, 24], [.13, 66], [.20, 150], [.27, 262], [.33, 620], [.39, 1500], [.50, 2600]],          // 배가 경로를 따라 간 거리
  cx: [[0, 0], [.06, -2], [.13, -10], [.20, -14], [.27, 0], [.33, 34], [.40, 90], [.46, 100], [.50, 104], [.56, 116], [.62, 122]],   // 카메라 위치
  cy: [[0, 66], [.06, 68], [.13, 86], [.20, 112], [.27, 106], [.33, 60], [.40, 11], [.46, 6.5], [.50, 6], [.56, -26], [.62, -34]],
  cz: [[0, 122], [.06, 126], [.13, 172], [.20, 246], [.27, 262], [.33, 110], [.40, -296], [.46, -318], [.50, -326], [.56, -338], [.62, -346]],
  tx: [[0, -4], [.06, -6], [.13, -16], [.20, -14], [.27, 22], [.33, 118], [.40, 158], [.46, 156], [.50, 154], [.56, 151], [.62, 150]],   // 카메라가 보는 곳
  ty: [[0, -2], [.06, -2], [.13, 0], [.20, 4], [.27, 3], [.33, 14], [.40, 31], [.46, 32], [.50, 33], [.56, 32], [.62, 31]],
  tz: [[0, 4], [.06, 6], [.13, 34], [.20, 66], [.27, 46], [.33, -210], [.40, -420], [.62, -420]],
  night: [[0, 0], [.45, 0], [.50, .05], [.55, .34], [.60, .88], [.635, 1]],
  tau: [[.425, 0], [.45, .62], [.50, 1.7], [.56, 2.9], [.60, 3.8]],                       // 발사대 연기의 나이
  high: [[.448, 0], [.47, 6], [.50, 36], [.53, 112], [.56, 270], [.60, 700], [.66, 1500], [.76, 1900]],        // 로켓이 오른 높이
  tilt: [[.50, 0], [.56, -.10], [.61, -.42], [.655, -.86], [.76, -.95]],                  // 로켓이 눕는 각
  part: [[.648, 0], [.665, 3.2], [.70, 16]],                                              // 1단과 2단 사이의 거리
  flip: [[.665, 0], [.72, 1.7], [.76, 2.5]],
  fall: [[.665, 0], [.70, 20], [.745, 190]],
  star: [[.69, 0], [.735, .85], [.765, 1], [.79, .9], [.815, 0]],                         // 별의 밝기
  rise: [[.675, 0], [.705, .10], [.75, 1]],                                               // 2단이 별자리로 간 정도
  sat: [[.768, 0], [.78, .02], [.815, .66], [.842, 1]],                                   // 인공위성의 크기
  earth: [[.60, 0], [.645, .8], [.69, 1]],
  dive: [[.838, 0], [CUT, 1]],
  cloud: [[.525, 0], [.552, .50], [.583, 0], [.842, 0], [.868, 1], [.880, 1], [.908, 0]], // 구름의 밀도
  drop: [[CUT, 210], [.900, 122], [.925, 44], [.945, 13], [.966, 0]],                     // 회수 자리까지 남은 높이
  steam: [[.915, 0], [.945, .7], [.97, 1.4], [1, 2.6]],
  title: [[0, 1], [.055, .9], [.12, 0]],                                                  // 첫 화면의 이름과 날짜, 휴대폰 링크
};
// 단조 3차 보간(Fritsch-Carlson): 값이 구간 사이에서 튀지 않고 속도가 이어진다
function monotone(xs, ys) {
  const n = xs.length, d = [], m = [];
  for (let i = 0; i < n - 1; i++) d.push((ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]));
  m[0] = d[0]; m[n - 1] = d[n - 2];
  for (let i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : (2 * d[i - 1] * d[i]) / (d[i - 1] + d[i]);
  return (x) => {
    let i = 0; while (i < n - 2 && x > xs[i + 1]) i++;
    const h = xs[i + 1] - xs[i], t = clamp((x - xs[i]) / h, 0, 1), a = t * t, b = a * t;
    return (2 * b - 3 * a + 1) * ys[i] + (b - 2 * a + t) * h * m[i] + (3 * a - 2 * b) * ys[i + 1] + (b - a) * h * m[i + 1];
  };
}
const K = Object.fromEntries(Object.entries(KEYS).map(([k, v]) => [k, monotone(v.map((e) => e[0]), v.map((e) => e[1]))]));

// ---------------------------------------------------------------- 재료
// ---------------------------------------------------------------- 배 (길이 100, 뱃머리 +x)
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
function makeShip() {
  const g = new Group();
  const mHull = new MeshStandardMaterial({ vertexColors: true, roughness: .48, metalness: .05, side: DoubleSide });
  const mDeck = std(0xb0463a, .85), mRed = std(CORAL, .6), mWhite = std(IVORY, .55), mDark = std(0x20264f, .3, .3), mSteel = std(0xe9dfcc, .5, .2);
  const h = new Mesh(hull(), mHull); h.castShadow = h.receiveShadow = true; g.add(h);
  const d = new Mesh(deck(.12, .55), mDeck); d.receiveShadow = true; g.add(d);
  const st = new Mesh(new PlaneGeometry(12.2, 7.6), mRed); st.position.set(-50, 1.5, 0); st.rotation.y = -Math.PI / 2; g.add(st);
  // 컨테이너: 40피트 = 길이 4.06, 폭 .81, 높이 .87
  const side = canvasTex(256, 64, (x, w, hh) => {
    x.fillStyle = "#fff"; x.fillRect(0, 0, w, hh);
    for (let i = 4; i < w - 4; i += 6) { x.fillStyle = "rgba(70,60,50,.20)"; x.fillRect(i, 4, 2, hh - 8); x.fillStyle = "rgba(255,255,255,.9)"; x.fillRect(i + 2, 4, 2, hh - 8); }
    x.strokeStyle = "rgba(70,55,45,.62)"; x.lineWidth = 4; x.strokeRect(0, 0, w, hh);
    x.fillStyle = "rgba(150,95,60,.12)"; for (let i = 0; i < 9; i++) x.fillRect(rnd() * w, 0, 3 + rnd() * 5, hh * (.3 + rnd() * .7));
  });
  const end = canvasTex(64, 64, (x, w, hh) => {
    x.fillStyle = "#fbf8f2"; x.fillRect(0, 0, w, hh); x.strokeStyle = "rgba(70,55,45,.7)"; x.lineWidth = 5; x.strokeRect(0, 0, w, hh);
    x.lineWidth = 2; x.strokeStyle = "rgba(70,60,50,.55)"; for (const i of [18, 32, 46]) { x.beginPath(); x.moveTo(i, 4); x.lineTo(i, 60); x.stroke(); }
  });
  const ms = new MeshStandardMaterial({ map: side, roughness: .75 }), me = new MeshStandardMaterial({ map: end, roughness: .75 });
  const L = 4.0, B = .8, H = .86, spots = [], tint = [];
  const pal = [0xf7eedd, 0xefe4d0, 0xe9dcc6, 0xfaf3e6, 0xe2d6c2, 0xf3e6d0];
  const bays = []; for (let x = -45.6; x < 34; x += 4.42) bays.push(x);
  bays.forEach((x, i) => {
    if (x > -31.5 && x < -21.5) return;                                    // 선교 자리
    const s = (x + 50) / 100, half = Math.min(beam(s), beam((x + 2 + 50) / 100)) - .35, n = Math.floor((half * 2) / .84);
    const top = x > 28 ? 4 : x > 20 ? 5 : x < -40 ? 5 : 6;
    for (let j = 0; j < n; j++) {
      const low = (j === 0 || j === n - 1) && rnd() < .3 ? 1 : 0, tier = top - low - (rnd() < .16 ? 1 : 0);
      for (let k = 0; k < tier; k++) { spots.push([x, 5.55 + H * (k + .5), (j - (n - 1) / 2) * .84]); tint.push(rnd() < .035 ? 0xf0907f : pal[(rnd() * pal.length) | 0]); }
    }
    for (const z of [-half - .1, half + .1]) box(g, mRed, .16, 4.2, .2, x + 2.2, 7.1, z);
    box(g, mRed, .2, .3, half * 2, x + 2.2, 8.6, 0); box(g, mRed, .2, .3, half * 2, x + 2.2, 6.9, 0);
  });
  const inst = new InstancedMesh(new BoxGeometry(L, H * .985, B * .985), [me, me, ms, ms, ms, ms], spots.length), o = new Object3D(), c = new Color();
  spots.forEach((p, i) => { o.position.set(...p); o.updateMatrix(); inst.setMatrixAt(i, o.matrix); inst.setColorAt(i, c.set(tint[i])); });
  inst.castShadow = inst.receiveShadow = true; g.add(inst);
  // 선교
  const X = -26.6;
  box(g, mWhite, 7.6, 7.6, 12.4, X, 8.8, 0);
  for (let i = 0; i < 6; i++) { box(g, mSteel, 7.9, .12, 12.7, X, 6.3 + i * 1.25, 0); for (const f of [3.86, -3.86]) for (let j = 0; j < 9; j++) box(g, mDark, .06, .42, .5, X + f, 6.95 + i * 1.25, -4.8 + j * 1.2); for (const f of [6.24, -6.24]) for (let j = 0; j < 4; j++) box(g, mDark, .5, .42, .06, X - 2.4 + j * 1.6, 6.95 + i * 1.25, f); }
  box(g, mWhite, 5.4, 2.0, 11.2, X + .6, 13.6, 0); box(g, mWhite, 2.6, .5, 17.2, X + 1.8, 13.0, 0);
  for (const z of [-8, 8]) box(g, mWhite, 2.4, 1.4, 1.6, X + 1.8, 13.8, z);
  box(g, mDark, .08, .8, 10.6, X + 3.34, 13.9, 0); for (const z of [-5.64, 5.64]) box(g, mDark, 4.4, .8, .08, X + .8, 13.9, z);
  box(g, mSteel, 5.8, .16, 11.6, X + .6, 14.7, 0); box(g, mWhite, 2.2, 1.1, 3.4, X + .2, 15.3, 0);
  rod(g, mWhite, .16, 5.4, X + .2, 18, 0); box(g, mWhite, .16, .16, 3.4, X + .2, 18.6, 0); box(g, mWhite, .3, .22, 2.2, X + .6, 17.2, 0);
  for (const z of [-3.6, 3.6]) { const r = new Mesh(new SphereGeometry(.62, 16, 12), mWhite); r.position.set(X - .6, 15.9, z); r.castShadow = true; g.add(r); }
  box(g, mRed, 3.0, 4.6, 3.6, X - 2.7, 15.0, 0); box(g, mDark, 3.06, .8, 3.66, X - 2.7, 17.0, 0); for (const z of [-.8, .8]) rod(g, mDark, .32, 1.6, X - 2.9, 17.9, z);
  for (const z of [-6.9, 6.9]) { const b = new Mesh(new SphereGeometry(1, 16, 12), mRed); b.scale.set(1.7, .62, .62); b.position.set(X - 1.6, 8.3, z); b.castShadow = true; g.add(b); }
  // 뱃머리
  rod(g, mWhite, .22, 7.2, 40.6, 11.2, 0); box(g, mWhite, .2, .2, 2.4, 40.6, 13.2, 0); box(g, mRed, .5, 1.5, 9.4, 36.2, 8.6, 0);
  for (const z of [-1.7, 1.7]) { const w = new Mesh(new CylinderGeometry(.55, .55, 1.2, 14), mRed); w.rotation.x = Math.PI / 2; w.position.set(43.4, 8.9, z); w.castShadow = true; g.add(w); box(g, mSteel, .9, .5, .5, 45.2, 8.5, z * .8); }
  const bulb = new Mesh(new SphereGeometry(1, 18, 14), std(0x9d2c25, .6)); bulb.scale.set(3.0, 1.0, 1.1); bulb.position.set(45.4, -1.0, 0); g.add(bulb);
  return fuse(g);
}

// ---------------------------------------------------------------- 바다
const SKY = `
uniform float uNight;
vec3 sky(float y){
  vec3 day=mix(vec3(.30,.35,.86),vec3(.135,.175,.74),smoothstep(0.,.35,y));
  vec3 nit=mix(vec3(.25,.27,.82),vec3(.070,.095,.52),smoothstep(-.02,.42,y));
  return mix(day,nit,uNight);
}`;
const makeSea = (U) => {
  const m = new Mesh(new PlaneGeometry(24000, 24000, 1, 1), new ShaderMaterial({
    uniforms: U,
    vertexShader: "varying vec3 w;void main(){vec4 q=modelMatrix*vec4(position,1.);w=q.xyz;gl_Position=projectionMatrix*viewMatrix*q;}",
    fragmentShader: `precision highp float;varying vec3 w;uniform float uT;uniform vec3 uSun;uniform vec2 uShip,uHead;uniform vec4 uFire;${NOISE}${SKY}
float hgt(vec2 p){float t=uT;return fbm(p*.055+vec2(t*.05,t*.03))*1.5+fbm(p*.19+vec2(-t*.10,t*.07))*.62+vn(p*.75+vec2(t*.35,-t*.2))*.15+vn(p*1.7-t*.4)*.085+vn(p*3.9+t*.7)*.034;}
void main(){
  vec3 v=cameraPosition-w;float d=length(v);v/=d;vec2 p=vec2(w.x*.9+w.z*.25,w.z*1.25);
  float e=.16+d*.0022;float h=hgt(p);
  vec3 n=normalize(vec3(-(hgt(p+vec2(e,0))-h)/e,1.,-(hgt(p+vec2(0,e))-h)/e)*vec3(1.,1.,1.)*vec3(mix(.95,.10,smoothstep(80.,1600.,d)),1.,mix(.95,.10,smoothstep(80.,1600.,d))));
  float f=pow(1.-max(dot(n,v),0.),5.);
  vec3 deep=mix(vec3(.040,.066,.50),vec3(.036,.048,.40),uNight),lit=mix(vec3(.15,.205,.84),vec3(.12,.15,.66),uNight);
  vec3 c=mix(deep,lit,clamp(.36+(n.x*-.55+n.z*-.75)*1.05+(h-1.1)*.16,0.,1.));
  c=mix(c,sky(.12),f*.62);
  vec3 r=reflect(-v,n);float s=max(dot(r,uSun),0.);
  c+=vec3(1.,.95,.88)*(pow(s,260.)*.55+pow(s,30.)*.045)*(1.-uNight);
  // 배 그림자와 반사
  vec2 q=w.xz-uShip;float a=dot(q,uHead),b=dot(q,vec2(-uHead.y,uHead.x));
  float hullD=max(abs(a)-46.,0.)+max(abs(b)-6.4,0.);
  c*=1.-.34*exp(-hullD*.24);
  float fd=length(w.xz-uFire.xz);c+=vec3(1.,.52,.34)*uFire.w*(exp(-fd/34.)*.55+exp(-fd/110.)*.20)*clamp(.45+n.z*1.6+n.x*.5+f,0.,1.6); // 불꽃이 비친 물
  float fog=pow(smoothstep(300.,9000.,d),.7);c=mix(c,sky(0.),fog);
  gl_FragColor=vec4(c,1.);
  #include <colorspace_fragment>
}`.replace("gl_FragColor=vec4(c,1.);\n  #include <colorspace_fragment>", "gl_FragColor=vec4(c,1.);"),
  }));
  m.rotation.x = -Math.PI / 2; return m;
};
// 항적: 지나온 길을 따라 놓는 띠. 가운데는 흩어지는 거품, 양쪽은 벌어지는 물결.
const WN = 160, WM = 8;
function makeWake(U) {
  const g = new BufferGeometry(), n = (WN + 1) * (WM + 1);
  g.setAttribute("position", new BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute("q", new BufferAttribute(new Float32Array(n * 3), 3));
  const idx = []; for (let i = 0; i < WN; i++) for (let j = 0; j < WM; j++) { const a = i * (WM + 1) + j, b = a + WM + 1; idx.push(a, b, a + 1, b, b + 1, a + 1); }
  g.setIndex(idx);
  const m = new Mesh(g, new ShaderMaterial({
    uniforms: U, transparent: true, depthWrite: false, side: DoubleSide, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4,
    vertexShader: "attribute vec3 q;varying vec3 k;varying vec3 w;void main(){k=q;w=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}",
    fragmentShader: `precision highp float;varying vec3 k;varying vec3 w;uniform float uT,uWake,uNight;${NOISE}
void main(){ // k.x = 뱃머리에서의 거리, k.y = 가로 위치(배의 반폭 단위), k.z = 띠의 반폭
  float a=k.x,x=abs(k.y);float n=fbm(w.xz*.34+vec2(0.,uT*.05)),m=fbm(w.xz*1.25-uT*.12),L=fbm(w.xz*.09);
  float hull=smoothstep(2.,10.,a)*(1.-smoothstep(96.,112.,a));
  float edge=.98+a*.0052;                                             // 옆구리에 붙은 물보라
  float side=exp(-pow((x-edge)*(a<100.?2.6:1.5),2.))*smoothstep(13.,30.,a)*exp(-a*.0085)*1.15;
  float bow=exp(-pow((x-(.10+a*.043))*4.2,2.))*smoothstep(3.,8.,a)*(1.-smoothstep(16.,34.,a))*.95;
  float core=(1.-smoothstep(.45,1.15+a*.0022,x))*smoothstep(94.,104.,a)*exp(-(a-100.)*.0052)*1.25;
  float vee=exp(-pow((x-(1.1+a*.017))*1.5,2.))*smoothstep(30.,80.,a)*exp(-a*.0062)*.34;
  float f=(side+bow+core)*smoothstep(.34,.80,n*.60+m*.55+(side+core)*.10)+vee*smoothstep(.4,.7,n);
  f+=core*.16*L;
  f*=1.-smoothstep(uWake*.72,uWake,a);
  gl_FragColor=vec4(mix(vec3(.97,.97,1.),vec3(.72,.74,1.),uNight),clamp(f,0.,.94));
}`,
  }));
  m.frustumCulled = false; m.renderOrder = 1; return m;
}

// ---------------------------------------------------------------- 하늘, 별, 인공위성, 지구
function makeSky(U) {
  const m = new Mesh(new SphereGeometry(11000, 32, 24), new ShaderMaterial({ uniforms: U, side: BackSide, depthWrite: false,
    vertexShader: "varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}",
    fragmentShader: `precision highp float;varying vec3 d;${NOISE}${SKY}
void main(){vec3 n=normalize(d);vec3 c=sky(n.y);
  float g=n.x*.62-n.y*.55+n.z*.18+.10,b=fbm(vec2(n.x*7.+n.y*5.,n.y*8.-n.x*4.)+4.);c+=vec3(.13,.12,.26)*exp(-g*g*16.)*(.35+b*1.1)*uNight*smoothstep(.0,.3,n.y); // 은하의 밝은 띠
  gl_FragColor=vec4(c+(h21(gl_FragCoord.xy)-.5)/255.,1.);}` }));
  m.renderOrder = -2; m.frustumCulled = false; return m;
}
function makeStars(U) {
  const N = 5200, p = new Float32Array(N * 3), a = new Float32Array(N * 2);
  for (let i = 0; i < N; i++) {
    const th = rnd() * Math.PI * 2, y = Math.pow(rnd(), .8) * .98 + .015, r = Math.sqrt(1 - y * y);
    p.set([Math.cos(th) * r * 9000, y * 9000, Math.sin(th) * r * 9000], i * 3); a.set([Math.pow(rnd(), 9) * 3.6 + 1.15, rnd() * 6.28], i * 2);
  }
  const g = new BufferGeometry(); g.setAttribute("position", new BufferAttribute(p, 3)); g.setAttribute("a", new BufferAttribute(a, 2));
  const m = new Points(g, new ShaderMaterial({ uniforms: U, transparent: true, depthWrite: false, blending: AdditiveBlending,
    vertexShader: "attribute vec2 a;uniform float uT,uPx,uNight;varying float o;void main(){gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);gl_PointSize=a.x*uPx*1.25;float h=normalize(position).y;o=uNight*smoothstep(.02,.16,h)*(.62+.38*sin(uT*1.1+a.y))*min(1.,.42+a.x*.32);}",
    fragmentShader: "varying float o;void main(){float r=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(vec3(1.,.97,.92),o*smoothstep(1.,.1,r));}" }));
  m.frustumCulled = false; m.renderOrder = -1; return m;
}
const glowTex = () => canvasTex(256, 256, (x) => {
  const g = x.createRadialGradient(128, 128, 0, 128, 128, 128);
  g.addColorStop(0, "rgba(255,255,255,1)"); g.addColorStop(.06, "rgba(255,250,240,.95)"); g.addColorStop(.16, "rgba(255,232,214,.34)"); g.addColorStop(.42, "rgba(190,190,255,.09)"); g.addColorStop(1, "rgba(120,130,255,0)");
  x.fillStyle = g; x.fillRect(0, 0, 256, 256);
  for (const [w, h] of [[250, 2.4], [2.4, 250]]) { const l = w > h ? x.createLinearGradient(3, 0, 253, 0) : x.createLinearGradient(0, 3, 0, 253); l.addColorStop(0, "rgba(255,255,255,0)"); l.addColorStop(.5, "rgba(255,255,255,.85)"); l.addColorStop(1, "rgba(255,255,255,0)"); x.fillStyle = l; x.fillRect(128 - w / 2, 128 - h / 2, w, h); }
});
function makeSatellite() {
  const g = new Group(), body = new Group(); g.add(body);
  const foil = canvasTex(256, 256, (x) => { x.fillStyle = "#ff8d7c"; x.fillRect(0, 0, 256, 256); for (let i = 0; i < 260; i++) { x.fillStyle = rnd() < .5 ? `rgba(255,225,205,${rnd() * .38})` : `rgba(150,30,30,${rnd() * .26})`; x.beginPath(); const a = rnd() * 256, b = rnd() * 256; x.moveTo(a, b); for (let j = 0; j < 3; j++) x.lineTo(a + (rnd() - .5) * 70, b + (rnd() - .5) * 70); x.fill(); } });
  const cell = canvasTex(512, 256, (x, w, h) => {
    x.fillStyle = "#7f88dc"; x.fillRect(0, 0, w, h);
    for (let i = 0; i < 12; i++) for (let j = 0; j < 6; j++) { const g2 = x.createLinearGradient(i * 42.6, j * 42.6, i * 42.6 + 42, j * 42.6 + 42); const k = rnd() * 22; g2.addColorStop(0, `rgb(${38 + k},${54 + k},${190 + k})`); g2.addColorStop(1, `rgb(${20 + k / 2},${28 + k / 2},${132 + k})`); x.fillStyle = g2; x.fillRect(i * 42.66 + 1.6, j * 42.66 + 1.6, 39.6, 39.6); x.fillStyle = "rgba(200,206,255,.20)"; x.fillRect(i * 42.66 + 14, j * 42.66 + 1.6, 1.2, 39.6); x.fillRect(i * 42.66 + 28, j * 42.66 + 1.6, 1.2, 39.6); }
  });
  const mIv = std(IVORY, .5, .08), mFoil = new MeshStandardMaterial({ map: foil, bumpMap: foil, bumpScale: 1.2, roughness: .34, metalness: .4 }), mDark = std(0x232a66, .35, .4), mGold = std(0xe8c890, .35, .6);
  const mCell = new MeshStandardMaterial({ map: cell, roughness: .26, metalness: .35, emissive: 0x10186c, emissiveIntensity: .35 }), mBack = std(0xe9e1d3, .7);
  box(body, mFoil, 2.5, 3.5, 2.5, 0, 0, 0);
  for (const s of [1, -1]) { box(body, mIv, 2.62, .16, 2.62, 0, 1.72 * s, 0); box(body, mIv, .05, 2.3, 1.7, 1.28 * s, 0, 0); }
  box(body, mIv, 1.75, 1.3, .06, 0, .75, 1.28); for (let i = 0; i < 4; i++) box(body, mDark, .26, .5, .05, -.6 + i * .4, .75, 1.33);
  // 접시 안테나
  const prof = []; for (let i = 0; i <= 24; i++) { const r = 1.5 * i / 24; prof.push(new Vector2(r, .3 * r * r)); }
  const dishM = new MeshStandardMaterial({ color: IVORY, roughness: .45, side: DoubleSide });
  const dish = (R, x, y, z, rx, rz) => { const q = new Group(); const d = new Mesh(new LatheGeometry(prof, 48), dishM); d.castShadow = d.receiveShadow = true; q.add(d); rod(q, mGold, .03, 1.5, .28, .72, 0, 0, .36); rod(q, mGold, .03, 1.5, -.28, .72, 0, 0, -.36); const f = new Mesh(new CylinderGeometry(.13, .2, .3, 16), mGold); f.position.y = 1.42; q.add(f); q.scale.setScalar(R); q.position.set(x, y, z); q.rotation.set(rx, 0, rz); body.add(q); };
  dish(1.05, 0, -.55, 1.4, Math.PI / 2 + .12, 0); dish(.62, .75, 2.05, .3, .25, -.5); dish(.5, -.8, 2.0, -.2, -.1, .45);
  rod(body, mGold, .035, 2.2, -.2, 2.8, -.7); const tip = new Mesh(new SphereGeometry(.1, 12, 10), mIv); tip.position.set(-.2, 3.9, -.7); body.add(tip);
  const noz = new Mesh(new CylinderGeometry(.22, .5, .7, 20, 1, true), std(0x7f86c8, .4, .5, { side: DoubleSide })); noz.position.y = -2.1; body.add(noz);
  // 태양전지판
  for (const s of [1, -1]) {
    const wing = new Group(); rod(wing, mIv, .09, 1.5, s * 1.9, 0, 0, 0, Math.PI / 2);
    for (let i = 0; i < 4; i++) {
      const x = s * (4.05 + i * 2.98), p = new Mesh(new BoxGeometry(2.86, 2.9, .07), [mIv, mIv, mIv, mIv, mCell, mBack]); p.position.x = x; p.castShadow = p.receiveShadow = true; wing.add(p);
      if (i) box(wing, mGold, .12, .3, .12, x - s * 1.49, .8, 0), box(wing, mGold, .12, .3, .12, x - s * 1.49, -.8, 0);
    }
    wing.rotation.x = -.22; body.add(wing);
  }
  fuse(body); g.userData.body = body; return g;
}
function makeEarth(src, ready) {
  const U = { uMap: { value: null }, uO: { value: 0 } };
  const m = new Mesh(new PlaneGeometry(1, 1), new ShaderMaterial({ uniforms: U, transparent: true, depthWrite: false, depthTest: false,
    vertexShader: "varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}",
    // 사진 속 지평선은 원호다(폭 1360 기준 반지름 2362, 꼭대기가 위에서 105). 그 위의 하늘은 투명하게 푼다
    fragmentShader: "uniform sampler2D uMap;uniform float uO;varying vec2 u;void main(){vec3 c=texture2D(uMap,u).rgb;vec2 p=vec2(u.x*1360.-684.,(1.-u.y)*340.-105.-2362.);float up=length(p)-2362.;float a=1.-smoothstep(-2.,62.,up);gl_FragColor=vec4(c,uO*a*mix(1.,a,step(0.,up)));}" }));
  m.renderOrder = -0.5; m.frustumCulled = false; m.visible = false;
  new TextureLoader().load(src, (t) => { U.uMap.value = t; m.userData.aspect = t.image.width / t.image.height; m.userData.ok = true; ready?.(); });
  return m;
}

// ---------------------------------------------------------------- 실행
export function start({ canvas, stage, root, earth, still = null, onReady, onTitle }) {
  const phone = () => innerWidth / innerHeight < .9, small = Math.min(innerWidth, innerHeight) < 600;
  const renderer = new WebGLRenderer({ canvas, antialias: true, powerPreference: "high-performance", preserveDrawingBuffer: still !== null });
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = PCFShadowMap;
  const scene = new Scene(), cam = new PerspectiveCamera(36, 1, 1, 14000); scene.add(cam);
  const U = { uT: { value: 0 }, uNight: { value: 0 }, uPx: { value: 1 }, uSun: { value: new Vector3(.10, .64, .58).normalize() }, uShip: { value: new Vector2() }, uHead: { value: new Vector2(1, 0) }, uWake: { value: 260 }, uFire: { value: new Vector4() } };
  const skyM = makeSky(U), stars = makeStars(U), sea = makeSea(U), wake = makeWake(U), ship = makeShip(); scene.add(skyM, stars, sea, wake, ship);
  const sun = new DirectionalLight(0xfff4e4, 3.1), amb = new HemisphereLight(0xc9d0ff, 0x3038c0, 1.75), fireL = new PointLight(0xff9a70, 0, 260, 1.6);
  const sm = small ? 1024 : 2048; sun.castShadow = true; sun.shadow.mapSize.set(sm, sm); Object.assign(sun.shadow.camera, { left: -62, right: 62, top: 62, bottom: -62, near: 20, far: 320 }); sun.shadow.bias = -.0006; sun.shadow.normalBias = .05;
  scene.add(sun, sun.target, amb, fireL);
  const star = new Sprite(new SpriteMaterial({ map: glowTex(), transparent: true, depthTest: false, depthWrite: false, blending: AdditiveBlending })); star.renderOrder = 5; scene.add(star);
  const sat = makeSatellite(); cam.add(sat); const globe = makeEarth(earth, () => (dirty = true)); cam.add(globe);
  // 발사대와 로켓. 로켓의 원점은 1단 바닥이다
  const pad = makePad(); pad.position.copy(PAD); const booster = makeBooster(), upper = makeUpper(), fire1 = makeFlame(U), fire2 = makeFlame(U); booster.add(fire1); upper.add(fire2);
  fire1.position.y = -.6; fire2.position.y = -.7; fire2.userData.u.uRad.value = 1.15;
  const smoke = makeSmoke(U, PAD, new Vector3(-.4, 0, .9)), cloud = makeCloud(U); scene.add(pad, booster, upper, smoke, cloud);
  for (const g of [booster, upper]) g.traverse((m) => { if (m.isMesh && !m.userData.u) { m.renderOrder = 1; m.material.transparent = true; } });      // 반투명 순서에 넣어야 지구 사진보다 나중에 그려진다
  const blaze = new Sprite(new SpriteMaterial({ map: canvasTex(128, 128, (x) => { const g = x.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, "rgba(255,244,226,1)"); g.addColorStop(.18, "rgba(255,190,150,.55)"); g.addColorStop(.5, "rgba(255,120,96,.14)"); g.addColorStop(1, "rgba(255,110,100,0)"); x.fillStyle = g; x.fillRect(0, 0, 128, 128); }), transparent: true, depthWrite: false, depthTest: false, blending: AdditiveBlending })); blaze.renderOrder = 4; scene.add(blaze);      // 노즐의 빛 번짐

  const curve = new CatmullRomCurve3(PATH.map(([x, z]) => new Vector3(x, 0, z)), false, "centripetal"); curve.arcLengthDivisions = 1500;
  const LEN = curve.getLength(), t0 = curve.getTangentAt(0), p0 = curve.getPointAt(0);
  // 경로 앞쪽(음수 거리)은 출발 방향의 반대로 곧게 늘인다: 첫 화면에도 항적이 있다
  const at = (s, out) => (s < 0 ? out.copy(t0).multiplyScalar(s).add(p0) : curve.getPointAt(Math.min(s / LEN, 1), out));
  const tan = (s, out) => (s <= 0 ? out.copy(t0) : curve.getTangentAt(Math.min(s / LEN, 1), out));

  let dpr = 1, W = 0, H = 0, dirty = true, tall = false;
  function size() {
    const r = stage.getBoundingClientRect(); W = r.width; H = r.height; tall = phone();
    renderer.setPixelRatio(dpr); renderer.setSize(W, H, false); U.uPx.value = dpr * (tall ? .9 : 1);
    cam.aspect = W / H;
    // 16:9(휴대폰 9:19.5) 정지 사진을 cover 로 채운 것과 같은 화면이 되게 한다
    const base = tall ? 9 / 19.5 : 16 / 9, f = tall ? 44 : 36;
    cam.fov = cam.aspect > base ? 2 * Math.atan(Math.tan((f * Math.PI) / 360) * (base / cam.aspect)) * (180 / Math.PI) : f;
    cam.updateProjectionMatrix(); cloud.userData.u.uA.value = cam.aspect; dirty = true;
  }
  dpr = still !== null ? 2 : Math.min(devicePixelRatio || 1, small ? 1.5 : 1.75);

  const a = new Vector3(), b = new Vector3(), n = new Vector3(), far = new Vector3(), up = new Vector3(), eye = new Vector3(), look = new Vector3();
  const pp = new Vector3(), dir = new Vector3(), ax = new Vector3(), nose = new Vector3(), mid = new Vector3(), dq = new Quaternion();
  const wp = wake.geometry.attributes.position, wq = wake.geometry.attributes.q;
  function layWake(s) {
    for (let i = 0; i <= WN; i++) {
      const u = i / WN, back = -3 + 460 * u * u * .55 + 460 * u * .45, d = s + 50 - back;     // 뱃머리에서 뒤로
      at(d, a); tan(d, b); const k0 = 1 - smoothstep(back, 92, 210); a.lerp(pp.copy(dir).multiplyScalar(50 - back).add(ship.position), k0); b.lerp(dir, k0).normalize(); const half = 7.4 * (1.9 + Math.max(back, 0) * .021);
      for (let j = 0; j <= WM; j++) { const v = (j / WM) * 2 - 1, k = i * (WM + 1) + j; wp.setXYZ(k, a.x - b.z * v * half, .14, a.z + b.x * v * half); wq.setXYZ(k, back, (v * half) / 7.4, half); }
    }
    wp.needsUpdate = wq.needsUpdate = true;
  }
  let lastS = null;
  function draw(p, time) {
    const back = p >= CUT, wide = clamp((W / H - .46) / 1.3, 0, 1), s = back ? lerp(880, 1130, (p - CUT) / (1 - CUT)) : K.dist(p), nt = back ? 0 : K.night(p);
    const onSea = back || p < .64, space = back ? 0 : smoothstep(p, .55, .63);
    U.uT.value = time; U.uNight.value = nt;
    // 배: 앞뒤 두 점이 경로 위에 놓이게 방향을 정한다
    at(s, a); at(s + 26, b); at(s - 26, n); const dx = b.x - n.x, dz = b.z - n.z;
    ship.position.set(a.x, Math.sin(time * .5) * .12, a.z); ship.rotation.set(Math.sin(time * .42) * .004, Math.atan2(-dz, dx), 0, "YXZ");
    const turn = clamp((Math.atan2(dz, dx) - Math.atan2(b.z - a.z, b.x - a.x)) * .35, -.045, .045); ship.rotation.x += turn;      // 도는 동안 기울기
    const hl = Math.hypot(dx, dz); U.uShip.value.set(a.x, a.z); U.uHead.value.set(dx / hl, dz / hl); dir.set(dx / hl, 0, dz / hl);
    ship.visible = wake.visible = back || p < .52; sea.visible = onSea; pad.visible = back || (p > .2 && p < .62);
    if (ship.visible && s !== lastS) { layWake(s); lastS = s; }

    // 카메라
    const hi = back ? 0 : K.high(p), D = back ? K.drop(p) : 0;
    if (!back) {
      eye.set(K.cx(p), K.cy(p) + hi * smoothstep(hi, 10, 230), K.cz(p)); look.set(K.tx(p), K.ty(p) + hi * lerp(.86, 1, smoothstep(hi, 60, 260)), K.tz(p));
      if (tall) {
        const k = 1 - smoothstep(p, .24, .34), k2 = smoothstep(p, .34, .42) * (1 - smoothstep(p, .52, .60)); eye.sub(look).multiplyScalar(1 + .62 * k + .28 * k2).add(look); const m = look.x; look.x = lerp(look.x, a.x + 4, k * .8); eye.x += (look.x - m) * .8; look.y -= 10 * k;
      }
    } else {
const e = smoothstep(p, .952, 1), c = smoothstep(p, .90, .95); eye.set(PAD.x - lerp(lerp(66, 47, c), 74, e), lerp(9, 13, e), PAD.z + lerp(lerp(70, 50, c), 77, e)); look.set(PAD.x + (tall ? 1 : lerp(5, 13, e)), lerp(31, 33, e) + D * .84, PAD.z - (tall ? 0 : lerp(2, 8, e)));
      if (tall) eye.sub(look).multiplyScalar(1.22).add(look);
    }
    if (onSea) eye.y = Math.max(eye.y, 5);          // 물 아래로 내려가지 않는다
    cam.position.copy(eye); cam.lookAt(look); cam.updateMatrixWorld(); skyM.position.copy(eye); stars.position.copy(eye);
    const cq = cam.quaternion;

    // 로켓: 가운데를 기준으로 눕는다
    const shake = !back && p > .43 && p < .6 ? .05 : 0; mid.set(PAD.x + Math.sin(time * 41) * shake * .4, BASE + 20 + hi, PAD.z);
    const push = back ? 0 : smoothstep(p, .436, .452), sep = back ? 9 : K.part(p), T = back ? 0 : K.tilt(p);
    booster.visible = back || (p > .2 && p < .752); upper.visible = !back && p > .2 && p < .775;
    if (!back) {
      ax.set(0, 0, 1).applyQuaternion(cq); if (T > -.02) ax.set(0, 0, 1);
      booster.quaternion.setFromAxisAngle(ax, T); nose.set(0, 1, 0).applyQuaternion(booster.quaternion); upper.quaternion.copy(booster.quaternion);
      const roll = smoothstep(p, .50, .66) * 1.5; booster.rotateY(roll); upper.rotateY(roll - .5);
      booster.position.copy(mid).addScaledVector(nose, -20 - sep * .35); upper.position.copy(mid).addScaledVector(nose, BOOST - 20 + sep * .65);
      const f = K.fall(p); if (p > .665) { ax.set(0, 0, 1).applyQuaternion(cq); pp.set(-.42, -.62, -.66).applyQuaternion(cq); booster.position.addScaledVector(nose, BOOST / 2); booster.quaternion.premultiply(dq.setFromAxisAngle(ax, K.flip(p))); nose.set(0, 1, 0).applyQuaternion(booster.quaternion); booster.position.addScaledVector(nose, -BOOST / 2).addScaledVector(pp, f); }
    } else {
      const lean = smoothstep(D, 2, 90) * .16, off = smoothstep(D, 1, 120) * 17; booster.quaternion.setFromAxisAngle(ax.set(0, 0, 1), lean); booster.rotateY(.35); booster.position.set(PAD.x - off + Math.sin(time * 1.1) * .06 * Math.min(D, 1), CATCH + D, PAD.z);
    }
    // 불꽃의 길이와 세기
    const u1 = fire1.userData.u, u2 = fire2.userData.u, thin = smoothstep(hi, 180, 1000), fl = 1 + .05 * Math.sin(time * 37) + .04 * Math.sin(time * 23);
    u1.uP.value = back ? smoothstep(p, .886, .90) * (1 - smoothstep(p, .964, .972)) : push * (1 - smoothstep(p, .640, .650)); u1.uWide.value = back ? 0 : thin; u1.uRad.value = back ? .85 : 1.5;
    u1.uLen.value = Math.min((back ? 34 : lerp(5, 34, smoothstep(p, .436, .48)) + 22 * smoothstep(hi, 30, 220) + 14 * thin) * fl, (back ? D + 9 : hi + 5.5)); fire1.visible = u1.uP.value > .01;
    u2.uP.value = back ? 0 : smoothstep(p, .656, .668); u2.uWide.value = .75; u2.uLen.value = 13 * fl; fire2.visible = u2.uP.value > .01;
    fireL.position.copy(booster.position); fireL.position.y = Math.max(fireL.position.y - 5, 9); fireL.position.z += 4; fireL.intensity = u1.uP.value * (back ? 500 : 1500) * fl * (1 - thin);
    U.uFire.value.set(booster.position.x, Math.max(booster.position.y - 7, 4), booster.position.z, u1.uP.value * (back ? .5 * (1 - smoothstep(D, 10, 120)) : 1) * (1 - smoothstep(hi, 60, 420)));
    blaze.visible = u1.uP.value > .01; blaze.position.copy(booster.position).addScaledVector(nose.set(0, 1, 0).applyQuaternion(booster.quaternion), -2.6); blaze.scale.setScalar((back ? 15 : 34) * fl); blaze.material.opacity = u1.uP.value * lerp(.95, .35, thin);
    // 연기
    const us = smoke.userData.u; us.uTau.value = back ? K.steam(p) : K.tau(p); us.uH.value = hi; us.uAmt.value = back ? .30 : 1; us.uTrail.value = back ? 0 : 1; smoke.visible = back ? p > .915 : p > .425 && p < .63;
    // 회수탑의 팔
    const open = back ? 1 - smoothstep(p, .914, .966) : 1; for (const m of pad.userData.arms) m.rotation.y = m.userData.s * lerp(-.085, .46, open);

    // 빛: 바다에서는 해, 우주에서는 카메라 왼쪽 위
    const tgt = !back && p < .36 ? ship.position : pp.set(PAD.x, 24, PAD.z); sun.position.copy(tgt).addScaledVector(U.uSun.value, 150); sun.target.position.copy(tgt); sun.intensity = lerp(3.1, 3.3, space); amb.intensity = lerp(1.75, 1.7, space);
    if (space > 0) { b.set(-50, 46, 90).applyQuaternion(cq); n.set(0, 0, -20).applyQuaternion(cq); sun.position.lerp(b.add(eye), space); sun.target.position.lerp(n.add(eye), space); }
    sun.shadow.autoUpdate = back || p < .58; sun.shadow.intensity = sun.shadow.autoUpdate ? 1 : 0;      // 켜고 끄면 셰이더가 두 벌이 되므로 세기만 바꾼다

    // 별: 멀어지는 2단이 화면의 정해진 자리에서 별이 된다
    const satK = back ? 0 : K.sat(p), sb = back ? 0 : K.star(p), r = back ? 0 : K.rise(p), grow = smoothstep(p, .77, .815), dive = back ? 0 : K.dive(p);
    n.set(tall ? .0 : .16, tall ? .16 : .1, -1).applyQuaternion(cq).normalize(); up.copy(eye).addScaledVector(n, 5200);
    far.copy(upper.position); if (r > 0) far.lerp(up, r * r * r); if (!back) upper.position.copy(far);
    star.position.copy(far); const sd = far.distanceTo(eye), tw = 1 + .06 * Math.sin(time * 2.3);
    star.visible = sb > .004; star.material.opacity = Math.min(1, sb * 1.3); star.scale.setScalar(sd * (.028 + .05 * sb + .10 * grow) * tw * (tall ? 1.15 : 1));
    // 인공위성: 별과 같은 자리에서 커진다
    sat.visible = satK > .002;
    if (sat.visible) {
      const e = smoothstep(p, .775, .85), Z = 40; b.copy(far); cam.worldToLocal(b).normalize();
      const x1 = tall ? 0 : .13 * wide, y1 = tall ? .13 : .085; b.multiplyScalar(-Z / b.z); sat.position.set(lerp(b.x, x1 * Z, e), lerp(b.y, y1 * Z, e) + dive * dive * 26, -Z);
      sat.scale.setScalar(satK * (tall ? .5 : 1.02)); const q = sat.userData.body; q.rotation.set(.34 - .1 * e + Math.sin(time * .21) * .02, -1.5 + 2.0 * smoothstep(p, .77, .89) + Math.sin(time * .16) * .035, .2 - .06 * e);
    }
    const ek = back ? 0 : K.earth(p); globe.visible = !!globe.userData.ok && ek > .003;
    if (globe.visible) { const Z = 900, h = 2 * Z * Math.tan((cam.fov * Math.PI) / 360), w = Math.max(h * cam.aspect * 1.04, h * .34 * globe.userData.aspect) * (1 + dive * .9); const gh = w / globe.userData.aspect; globe.scale.set(w, gh, 1); globe.position.set(0, -h / 2 + gh / 2 - gh * .8 * (1 - ek), -Z); globe.material.uniforms.uO.value = Math.min(1, ek * 2.2); }
    const uc = cloud.userData.u; uc.uD.value = K.cloud(p); uc.uY.value = p * (p < .7 ? 34 : -46); cloud.visible = uc.uD.value > .004;
    renderer.render(scene, cam); onTitle?.(K.title(p));
  }

  draw.setup = () => { size(); scene.traverse((o) => (o.visible = true)); };

  if (still !== null) { size(); const go = () => { size(); draw(still, 12); }; go(); const t = setInterval(() => { if (dirty) { dirty = false; go(); } if (globe.userData.ok) { go(); clearInterval(t); document.documentElement.dataset.still = "1"; document.documentElement.dataset.calls = renderer.info.render.calls; } }, 60); return; }

  // 스크롤 위치를 부드럽게 따라간다. 멈춰 있을 때는 초당 30장만 그리고, 느린 기기에서는 해상도를 낮춘다.
  const goal = () => clamp(scrollY / Math.max(1, root.offsetHeight - innerHeight), 0, 1);
  let cur = goal(), prev = 0, slow = 0, count = 0, shown = false, run = !document.hidden, warm = false, odd = 0;
  addEventListener("resize", size); size();
  document.addEventListener("visibilitychange", () => { run = !document.hidden; prev = 0; if (run && warm) requestAnimationFrame(tick); });
  canvas.addEventListener("webglcontextlost", (e) => { e.preventDefault(); run = false; document.body.classList.remove("live"); });
  function tick(ms) {
    if (!run) return;
    requestAnimationFrame(tick);
    const dt = prev ? Math.min((ms - prev) / 1000, .1) : 1 / 60, g = goal(), rest = Math.abs(g - cur) < 1e-5; prev = ms;
    if (rest) { cur = g; if (shown && !dirty && (odd ^= 1)) return; } else cur += (g - cur) * (1 - Math.exp(-dt * 6.5));
    if (!warm) return;
    dirty = false; draw(cur, ms / 1000);
    if (!shown) { shown = true; onReady?.(); }
    if (count++ > 20 && !rest) { slow = slow * .95 + (dt > .024 ? 1 : 0) * .05; if (slow > .6 && dpr > .8) { dpr = Math.max(.75, dpr * .8); slow = 0; count = 0; size(); } }
  }
  // 뒤 장면의 셰이더와 사진을 첫 화면을 바꾸기 전에 준비한다. 스크롤 도중에 준비하면 그 자리에서 끊긴다.
  // 셰이더는 브라우저가 나란히 준비하므로 그동안 화면이 멈추지 않는다
  const rest = (ms) => new Promise((ok) => setTimeout(ok, ms));
  (async () => {
    draw.setup(); await Promise.race([renderer.compileAsync(scene, cam), rest(9000)]);
    for (const q of [.44, .50, .555, .66, .72, .80, .86, .95]) { draw(q, 0); await rest(0); }
    for (let i = 0; i < 40 && !globe.userData.ok; i++) await rest(50);
    draw(.70, 0); await rest(0); warm = true; prev = 0; if (run) requestAnimationFrame(tick);
  })();
}
