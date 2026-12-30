// 로켓(1단과 2단), 불꽃, 연기, 구름. 발사대는 pad.js 에 있다. 1 단위 = 약 3m 로 배와 같은 축척이다.
import { Group, Mesh, CapsuleGeometry, InstancedBufferGeometry, InstancedBufferAttribute, BufferGeometry, BufferAttribute, PlaneGeometry, LatheGeometry, CylinderGeometry, ExtrudeGeometry, Shape, Vector2, Vector3, Vector4, MeshStandardMaterial, ShaderMaterial, DoubleSide } from "three";
import { rnd, canvasTex, std, box, NOISE, fuse } from "./kit.js";

export const BASE = 10.6, BOOST = 23.7, SHIP2 = 17, R0 = 1.5, CATCH = 14.4;   // 발사대 위 높이, 1단과 2단 길이, 반지름, 회수 때 1단 바닥 높이

// 몸체 무늬: 세로는 v, 둘레는 u
const skin = (o) => canvasTex(1024, 2048, (x, w, h) => {
  x.fillStyle = "#e9e4de"; x.fillRect(0, 0, w, h);
  for (let i = 0; i < 420; i++) { x.fillStyle = `rgba(${rnd() < .5 ? "255,255,255" : "96,92,122"},${rnd() * .05})`; x.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 34, 60 + rnd() * 420); }      // 세로로 흐른 얼룩
  if (o.tile) { x.fillStyle = "#20254f"; x.fillRect(w * .5, 0, w * .5, h); const R = 9; for (let j = 0; j * R * 1.5 < h; j++) for (let i = 0; i * R * 1.76 < w * .5; i++) { const k = rnd(); x.fillStyle = k < .5 ? `rgba(120,130,190,${k * .22})` : `rgba(6,8,30,${(k - .5) * .5})`; x.fillRect(w * .5 + i * R * 1.76 + (j % 2) * R * .88, j * R * 1.5, R * 1.62, R * 1.36); } x.fillStyle = "rgba(20,22,52,.7)"; for (let i = 0; i < 90; i++) x.fillRect(w * .5 - 7 - rnd() * 8, i * h / 90, 14, h / 90 - 2), x.fillRect(w - 7 - rnd() * 8, i * h / 90, 14, h / 90 - 2); }
  for (let i = 1; i < o.rings; i++) { const y = (i / o.rings) * h; x.fillStyle = "rgba(60,58,92,.40)"; x.fillRect(0, y, w, 2); x.fillStyle = "rgba(255,255,255,.30)"; x.fillRect(0, y + 2, w, 2); x.fillStyle = "rgba(60,58,92,.18)"; x.fillRect(((i * 397) % 1000) / 1000 * w, y, 2, h / o.rings); }
  for (const [a, b, c] of o.bands) { x.fillStyle = c; x.fillRect(0, (1 - b) * h, w, (b - a) * h); }
  for (const [u, a, b] of o.marks ?? []) { x.fillStyle = "rgba(44,46,84,.85)"; x.fillRect(u * w, (1 - b) * h, 14, (b - a) * h); }
  if (o.vent) for (let i = 0; i < 30; i++) { x.fillStyle = "#15193c"; x.fillRect((i + .14) * w / 30, h * .012, w / 30 * .72, h * .040); }      // 단 사이의 배기 창
  if (o.soot) { const s = x.createLinearGradient(0, h, 0, h * .42); s.addColorStop(0, "rgba(34,32,58,.80)"); s.addColorStop(.25, "rgba(48,44,76,.42)"); s.addColorStop(1, "rgba(60,54,90,0)"); x.fillStyle = s; x.fillRect(0, h * .4, w, h * .6);
    for (let i = 0; i < 260; i++) { const y = h * (.35 + rnd() * .6), W = 2 + rnd() * 12, q = x.createLinearGradient(0, y, 0, h); q.addColorStop(0, "rgba(38,34,62,0)"); q.addColorStop(1, `rgba(38,34,62,${rnd() * .30})`); x.fillStyle = q; x.fillRect(rnd() * w, y, W, h - y); } }
});
const lathe = (pts, mat, seg = 64) => { const m = new Mesh(new LatheGeometry(pts.map(([r, y]) => new Vector2(r, y)), seg), mat); m.castShadow = m.receiveShadow = true; return m; };
const BELL = [[.13, .02], [.12, -.06], [.17, -.18], [.24, -.36], [.285, -.56], [.30, -.78]];
function engines(g, mat, list, y) { for (const [r, n, s] of list) for (let i = 0; i < n; i++) { const a = (i / n) * 6.283 + r, m = lathe(BELL.map(([q, h]) => [q * s, h * s]), mat, 16); m.position.set(Math.cos(a) * r, y, Math.sin(a) * r); g.add(m); } }

export function makeBooster() {
  const g = new Group(), mSkin = new MeshStandardMaterial({ map: skin({ rings: 18, soot: true, vent: true, bands: [[.655, .69, "#c9483b"]], marks: [[.31, .05, .93], [.82, .36, .93]] }), roughness: .36, metalness: .30 });
  const mCh = std(0xc9c5c8, .45, .3), mDk = std(0x282d52, .5, .35), mBell = std(0x77799a, .32, .7, { side: DoubleSide });
  const pts = []; for (let i = 0; i <= 40; i++) pts.push([R0, (BOOST * i) / 40]); g.add(lathe(pts, mSkin));
  g.add(lathe([[R0 - .3, BOOST - .02], [R0 + .02, BOOST - .02], [R0 + .05, BOOST - .12], [R0 + .02, BOOST - .22], [R0, BOOST - .24]], mCh)); g.add(lathe([[R0 + .01, 1.0], [R0 + .07, .92], [R0 + .09, .1], [R0 + .02, -.12], [R0 - .2, -.12], [R0 - .22, .1]], mDk));
  const cap = new Mesh(new CylinderGeometry(R0 - .02, R0 - .02, .1, 40), mDk); cap.position.y = BOOST - .5; g.add(cap); const low = cap.clone(); low.position.y = .12; g.add(low);
  engines(g, mBell, [[0, 1, 1], [.62, 6, 1], [1.2, 12, .9]], .02);
  for (let i = 0; i < 4; i++) { const a = i * Math.PI / 2 + .78, q = new Group(); q.rotation.y = a;          // 배관 덮개, 격자 날개
    const c = new Mesh(new CapsuleGeometry(.40, 7.4, 6, 14), mCh); c.scale.set(.62, 1, 1); c.position.set(R0 + .02, 4.9, 0); c.castShadow = c.receiveShadow = true; q.add(c);
    const f = new Group(); f.position.set(R0 + .02, BOOST - 2.5, 0); const W = 1.9, D = 1.75, n = 6;
    box(f, mDk, .5, .34, .5, .1, 0, 0); for (const z of [-1, 1]) box(f, mDk, D, .40, .06, .35 + D / 2, 0, z * W / 2); for (const x of [0, D]) box(f, mDk, .06, .40, W, .35 + x, 0, 0);
    for (let k = 1; k < n; k++) { box(f, mDk, .022, .34, W, .35 + k * D / n, 0, 0); box(f, mDk, D, .34, .022, .35 + D / 2, 0, -W / 2 + k * W / n); } q.add(f); g.add(q); }
  for (const z of [1, -1]) { const p = new Mesh(new CylinderGeometry(.16, .16, .62, 14), mDk); p.rotation.x = Math.PI / 2; p.position.set(0, BOOST - 1.6, z * (R0 + .24)); p.castShadow = true; g.add(p); box(g, mCh, .7, .7, .12, 0, BOOST - 1.6, z * (R0 + .02)); }       // 회수 팔에 걸리는 핀
  return fuse(g);
}
export function makeUpper() {
  const g = new Group(), mSkin = new MeshStandardMaterial({ map: skin({ rings: 13, tile: true, bands: [[.03, .042, "#c9483b"]] }), roughness: .38, metalness: .26 });
  const mDk = std(0x282d52, .5, .3), mBell = std(0x77799a, .32, .7, { side: DoubleSide }), pts = [];
  for (let i = 0; i <= 24; i++) pts.push([R0, (11.2 * i) / 24]); for (let i = 1; i <= 26; i++) { const t = i / 26; pts.push([R0 * Math.pow(Math.max(0, 1 - Math.pow(t, 1.9)), .72), 11.2 + (SHIP2 - 11.2) * t]); }
  // 회전체의 v 는 점의 순번이라 높이로 다시 매긴다
  const fixV = (b) => { const uv = b.geometry.attributes.uv, po = b.geometry.attributes.position; for (let i = 0; i < uv.count; i++) uv.setY(i, po.getY(i) / SHIP2); return b; };
  g.add(fixV(lathe(pts.slice(0, 25), mSkin)));
  // 앞부분은 좌우로 갈라지는 덮개다. 우주에서 벌어지면 안에 쌓인 위성이 나온다
  const mNose = mSkin.clone(); mNose.side = DoubleSide; const nose = [1, -1].map((s) => { const q = new Group(), h = fixV(new Mesh(new LatheGeometry(pts.slice(24).map(([r, y]) => new Vector2(r, y)), 28, s > 0 ? 0 : Math.PI, Math.PI), mNose)), uv = h.geometry.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setX(i, uv.getX(i) * .5 + (s > 0 ? 0 : .5)); h.castShadow = h.receiveShadow = true; q.add(h); h.position.set(-s * R0, -11.2, 0); q.position.set(s * R0, 11.2, 0); q.userData.s = s; return q; });
  const lid = new Mesh(new CylinderGeometry(R0 - .02, R0 - .02, .1, 40), mDk); lid.position.y = 11.2; g.add(lid);
  const cap = new Mesh(new CylinderGeometry(R0 - .02, R0 - .02, .1, 40), mDk); cap.position.y = .1; g.add(cap); engines(g, mBell, [[.45, 3, 1.1], [1.0, 3, 1.5]], 0);
  const flap = (w, h, k) => { const s = new Shape(); s.moveTo(0, 0); s.lineTo(w * .9, h * .05); s.quadraticCurveTo(w, h * .06, w, h * .13); s.lineTo(w, h * .46); s.quadraticCurveTo(w, h * .55, w * .88, h * .62); s.lineTo(0, h); s.closePath(); const m = new Mesh(new ExtrudeGeometry(s, { depth: .12, bevelEnabled: true, bevelSize: .07, bevelThickness: .07, bevelOffset: -.07, bevelSegments: 2 }), mDk); m.castShadow = true; return m; };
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

// 화면을 스쳐 가는 구름. uZ 가 음수면 위로 흐르고(상승), 아니면 가운데에서 바깥으로 다가와 지나간다(하강). 밀도 1 이면 화면을 모두 덮는다
export function makeCloud(U) {
  const u = { uT: U.uT, uD: { value: 0 }, uY: { value: 0 }, uA: { value: 1 }, uZ: { value: -1 } };
  const m = new Mesh(new PlaneGeometry(2, 2), new ShaderMaterial({ uniforms: u, transparent: true, depthTest: false, depthWrite: false,
    vertexShader: "varying vec2 k;void main(){k=position.xy;gl_Position=vec4(position.xy,0.,1.);}",
    fragmentShader: `precision highp float;varying vec2 k;uniform float uT,uD,uY,uA,uZ;${NOISE}
float f6(vec2 p){float a=.5,s=0.;for(int i=0;i<6;i++){s+=a*vn(p);p=mat2(1.6,1.2,-1.2,1.6)*p;a*=.5;}return s;}
void main(){float a,l;vec3 c;
if(uZ<0.){vec2 p=vec2(k.x*uA*.62,k.y)*1.15+vec2(uT*.012,uY);vec2 q=vec2(fbm(p*1.1+3.),fbm(p*1.1+9.));vec2 w=p*1.2+q*1.25;float n=f6(w),m=f6(w+vec2(-.10,.26));
a=smoothstep(1.0-uD*1.12,1.34-uD*1.12,n+.12);l=smoothstep(-.17,.15,(n-m)+(n-.5)*.35+k.y*.03);c=mix(vec3(.52,.56,.95),vec3(.97,.95,.96),l);}
else{vec2 p=vec2(k.x*uA*.62,k.y+.12);a=0.;c=vec3(.60,.64,.96);      // 세 겹이 차례로 커지며 지나간다. 가까운 겹이 앞을 덮는다
for(int i=0;i<3;i++){float t=fract(uZ/3.+float(i)/3.),id=floor(uZ/3.+float(i)/3.)*7.3+float(i)*3.1,s=exp2(2.1-t*3.6),fade=smoothstep(0.,.28,t)*(1.-smoothstep(.72,1.,t));
vec2 w=p*s+id+vec2(uT*.010,0.);w+=(fbm(w*.8+3.)-.5)*.9;float n=f6(w),m=vn((w+vec2(-.16,.30))*1.)*.5+vn((w+vec2(-.16,.30))*2.1+5.)*.25+.125;
float d=smoothstep(.98-uD*.80,1.24-uD*.74,n+.16)*fade;l=clamp(.50+(n-m)*1.7+k.y*.10,0.,1.);c=mix(c,mix(vec3(.47,.52,.93),vec3(.95,.94,.98),l),d);a=a+d*(1.-a);}
a=max(a,smoothstep(.72,1.,uD));}
c=mix(c,vec3(.15,.19,.70),smoothstep(-.10,.88,k.y)*.80);      // 위쪽은 짙은 하늘빛으로 눌러 상단 메뉴가 읽히게 한다
gl_FragColor=vec4(c,a);}` }));
  m.frustumCulled = false; m.renderOrder = 9; m.userData.u = u; return m;
}
