// 육지: 1단이 돌아오는 바닷가 발사장, 그 옆의 연구동
import { Group, Mesh, BoxGeometry, PlaneGeometry, CylinderGeometry, ShaderMaterial, MeshStandardMaterial, TextureLoader, Vector2, AdditiveBlending } from "three";
import { rnd, std, box, fuse, canvasTex, lerp, smoothstep, NOISE, IVORY, CORAL } from "./kit.js";

export function makeGround(U, SKY) {
  const u = { ...U, uAt: { value: new Vector2() } };
  const m = new Mesh(new PlaneGeometry(5200, 5200), new ShaderMaterial({ uniforms: u, transparent: true, depthWrite: true,
    vertexShader: "varying vec3 w;void main(){vec4 q=modelMatrix*vec4(position,1.);w=q.xyz;gl_Position=projectionMatrix*viewMatrix*q;}",
    fragmentShader: `precision highp float;varying vec3 w;uniform vec2 uAt;uniform float uT;uniform vec4 uFire;${NOISE}${SKY}
float road(float a,float r){return 1.-smoothstep(r,r+.5+fwidth(a),abs(a));}
void main(){vec2 p=w.xz-uAt;float d=distance(cameraPosition,w);
float n=fbm(p*.012+7.),edge=p.y+150.+(n-.5)*150.+p.x*.10;     // 해안선까지의 거리
if(edge<-9.||abs(p.x+36.)<27.&&abs(p.y+71.)<12.5)discard;     // 연구동 바닥은 비운다. 문 안의 풍경이 땅에 가리지 않는다
float a=fbm(p*.045),b=fbm(p*.32+3.),c1=vn(p*2.3)*(1.-smoothstep(60.,260.,d));
vec3 c=mix(vec3(.90,.83,.73),vec3(.985,.945,.87),a*.8+b*.35);c*=.93+c1*.08;c*=.96+.09*vn(p*vec2(9.,14.))*(1.-smoothstep(20.,90.,d));
float green=smoothstep(.50,.64,fbm(p*.021+21.)+b*.10-.02);c=mix(c,vec3(.50,.54,.86)*(.86+b*.3),green*.62);
float r=max(road(p.y-26.-sin(p.x*.012)*8.,3.2),road(p.x+36.,3.4)*step(p.y,26.)*step(-58.,p.y));
c=mix(c,vec3(.76,.76,.92),r*.85);
c=mix(c,vec3(1.,.985,.95),smoothstep(16.,4.,edge)*.7);float foam=smoothstep(3.+sin(uT*.6+p.x*.03)*1.5,-2.,edge);c=mix(c,vec3(.62,.68,1.),foam*.8);
float fd=length(w.xz-uFire.xz);c+=vec3(1.,.42,.26)*uFire.w*exp(-fd/42.)*.35;
c=mix(c,sky(.02),pow(smoothstep(160.,3200.,d),.75));gl_FragColor=vec4(c,smoothstep(-9.,-1.,edge));}` }));
  m.rotation.x = -Math.PI / 2; m.frustumCulled = false; m.renderOrder = -.4; m.userData.u = u; return m;
}

// 발사장의 건물: 조립동, 창고, 저장 탱크
export function makeBase() {
  const g = new Group(), mIv = std(IVORY, .7), mRed = std(CORAL, .6), mDk = std(0x2a3170, .5, .1), mB = std(0x8f97e4, .7);
  const hall = (x, z, w, h, d) => { box(g, mIv, w, h, d, x, 4.5 + h / 2, z); box(g, mRed, w + .5, h * .07, d + .5, x, 4.5 + h * .93, z); for (let i = 0; i < 3; i++) box(g, mDk, w * .2, h * .72, .3, x + (i - 1) * w * .29, 4.5 + h * .36, z + d / 2 + .1); };
  hall(-92, -66, 40, 30, 26); hall(-140, -44, 34, 15, 24); hall(66, -84, 44, 13, 20); hall(112, -60, 26, 18, 22);
  for (let i = 0; i < 5; i++) { const c = new Mesh(new CylinderGeometry(4.2, 4.2, 9, 28), i % 2 ? mIv : mB); c.position.set(48 + i * 11, 9, -46); c.castShadow = c.receiveShadow = true; g.add(c); }
  return fuse(g);
}

// 발사장 옆의 연구동. 닫힌 문이 안쪽으로 열리면 빛이 먼저 새어 나오고, 그 안에 연구실이 드러난다
export const LAB = { x: -36, y: 9.7, z: -58 };       // 문의 가운데(발사장 기준). z 는 건물 정면이다
export function makeLab(room) {
  const g = new Group(), mIv = std(IVORY, .75), mRed = std(CORAL, .6), mSh = std(0xcfcbe6, .8), mFr = std(0x27307f, .45, .25), F = LAB.z, X = LAB.x, W = 56, T = 24.5, w = 10.4, y0 = 4.7, y1 = 14.7, side = (W - w) / 2;
  // 창은 하늘이 비친 유리다. 칸마다 밝기가 조금씩 다르다
  const pane = (cols, rows) => canvasTex(1024, 256, (x, a, b) => { const s = x.createLinearGradient(0, 0, 0, b); s.addColorStop(0, "#5f70ee"); s.addColorStop(.55, "#3543b8"); s.addColorStop(1, "#262f86"); x.fillStyle = s; x.fillRect(0, 0, a, b);
    for (let i = 0; i < cols; i++) for (let j = 0; j < rows; j++) { x.fillStyle = rnd() < .22 ? `rgba(255,236,206,${.10 + rnd() * .30})` : `rgba(${rnd() < .5 ? "20,26,110" : "150,164,255"},${rnd() * .22})`; x.fillRect(i * a / cols, j * b / rows, a / cols, b / rows); }
    x.globalAlpha = .16; x.fillStyle = "#e6e8ff"; for (const k of [.12, .47, .80]) { x.beginPath(); x.moveTo(a * k, b); x.lineTo(a * (k + .10), 0); x.lineTo(a * (k + .17), 0); x.lineTo(a * (k + .07), b); x.fill(); } });
  const glass = (q, wd, h, x, y, z, cols, rows = 1) => { const m = new Mesh(new PlaneGeometry(wd, h), new MeshStandardMaterial({ map: pane(cols, rows), roughness: .22, metalness: .15, emissive: 0x1a2270, emissiveIntensity: .35 })); m.position.set(x, y, z); m.receiveShadow = true; q.add(m); return m; };
  for (const s of [1, -1]) {
    const cx = X + s * (w + side) / 2; box(g, mIv, side, T - 4.5, 1.4, cx, (T + 4.5) / 2, F - 1.2); box(g, mIv, 1.2, T - 4.5, 26, X + s * (W / 2 - .6), (T + 4.5) / 2, F - 13.4);
    for (const [y, h] of [[9.7, 6.6], [19.2, 5.6]]) { glass(g, side - 3, h, cx, y, F - .46, 10); for (let i = 0; i <= 10; i++) box(g, mIv, .22, h + .5, 1.0, cx + (i / 10 - .5) * (side - 3), y, F - .1); box(g, mSh, side - 2.4, .26, 1.3, cx, y - h / 2 - .2, F); box(g, mIv, side - 2.4, .3, 1.5, cx, y + h / 2 + .2, F + .1); }
    box(g, mIv, 1.1, y1 - 4.5, 2.4, X + s * (w / 2 + .5), (y1 + 4.5) / 2, F - .5);
  }
  box(g, mIv, w, T - y1, 1.4, X, (T + y1) / 2, F - 1.2); glass(g, w, 5.6, X, 19.2, F - .46, 5); for (let i = 0; i <= 5; i++) box(g, mIv, .22, 6.1, 1, X + (i / 5 - .5) * w, 19.2, F - .1);
  for (const [wd, h, d, y, z] of [[w + 8, .45, 6.5, y1 + .7, F + 2.2], [W + 1.4, .55, 28.4, T + .2, F - 12.6]]) box(g, mIv, wd, h, d, X, y, z); box(g, mRed, w + 8, .22, .12, X, y1 + .7, F + 5.5); box(g, mRed, W + 1.4, .22, .12, X, T + .2, F + 1.65);
  box(g, mIv, W, T - 4.5, 1, X, (T + 4.5) / 2, F - 26); box(g, mIv, 34, 3.4, 13, X + 4, T + 2, F - 14); for (let i = 0; i < 17; i++) box(g, mSh, 1.1, 2.4, .3, X - 12 + i * 2, T + 2, F - 7.4);
  box(g, mIv, w + 7, .22, 7, X, 4.6, F + 3.2); box(g, mSh, w + 10, .22, 9.4, X, 4.42, F + 4.2); box(g, mFr, w, .2, 7.6, X, 4.6, F - 4);
  // 문 두 짝. 경첩을 축으로 안쪽으로 돈다
  const doors = [1, -1].map((s) => {
    const d = new Group(), h = y1 - y0, l = w / 2 - .06; d.position.set(X + s * w / 2, (y0 + y1) / 2, F - 1);
    for (const y of [-1, 1]) box(d, mFr, l, .42, .3, -s * l / 2, y * (h / 2 - .21), 0); for (const x of [.18, l - .18]) box(d, mFr, .36, h, .3, -s * x, 0, 0); box(d, mFr, l, .22, .26, -s * l / 2, -h * .22, 0); box(d, mIv, .16, 3.2, .16, -s * (l - .62), -.3, .42);
    fuse(d); for (const [z, r] of [[.04, 0], [-.04, Math.PI]]) glass(d, l - .7, h - .8, -s * l / 2, 0, z, 1, 3).rotation.y = r; d.userData.s = s; g.add(d); return d; });
  // 문 안의 풍경. 화면 좌표로 그리므로 벽에 붙은 사진처럼 보이지 않고, 문에 다가가면 안이 더 넓게 보인다
  const r = room.userData.u, u = { uMap: r.uMap, uI: r.uI, uA: { value: 1 }, uX: { value: .5 }, uZ: { value: 1 }, uL: { value: 1 }, uC: { value: new Vector2() } };
  const inner = new Mesh(new PlaneGeometry(W - 4, T), new ShaderMaterial({ uniforms: u, vertexShader: "varying vec4 q;void main(){q=gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}",
    fragmentShader: `precision highp float;varying vec4 q;uniform sampler2D uMap;uniform float uI,uA,uX,uZ,uL;uniform vec2 uC;
void main(){vec2 k=q.xy/q.w-uC,s=uA>uI?vec2(1.,uI/uA):vec2(uA/uI,1.);vec2 c=vec2(mix(s.x*.5,1.-s.x*.5,uX),.5);vec3 t=texture2D(uMap,c+k*.5*s/uZ,uL*5.).rgb;
gl_FragColor=vec4(mix(t,vec3(1.,.965,.89),smoothstep(0.,1.,uL)*(.92-.25*clamp(length(k),0.,1.))),1.);}` })); inner.position.set(X, 10, F - 7.4); g.add(inner);
  const spill = new Mesh(new PlaneGeometry(1, 1), new ShaderMaterial({ uniforms: { uO: { value: 0 } }, transparent: true, depthWrite: false, blending: AdditiveBlending, vertexShader: "varying vec2 k;void main(){k=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}",
    fragmentShader: "varying vec2 k;uniform float uO;void main(){float e=.27+(1.-k.y)*.20;gl_FragColor=vec4(vec3(1.,.90,.72)*uO*k.y*k.y*(1.-smoothstep(e-.10,e,abs(k.x-.5))),1.);}" })); spill.rotation.x = -Math.PI / 2; spill.scale.set(19, 19, 1); spill.position.set(X, 4.78, F + 8.6); spill.renderOrder = .5; g.add(spill);
  fuse(g, [...doors, inner, spill]);
  g.userData.open = (o, go, at, aspect, x) => { const a = o * o * (3 - 2 * o); for (const d of doors) d.rotation.y = -d.userData.s * a * 1.62; inner.visible = o > 0; spill.visible = o > .01; spill.material.uniforms.uO.value = .26 * smoothstep(o, 0, .5); u.uA.value = aspect; u.uX.value = x; u.uC.value.set(at.x, at.y); u.uZ.value = lerp(.62, 1, smoothstep(go, .3, .9)); u.uL.value = 1 - smoothstep(o, .18, .92); };
  return g;
}

// 화면을 채우는 연구실 사진. 열린 문 안의 풍경과 같은 크기에서 이어받아 천천히 다가간다
export function makeRoom(src, ready) {
  const u = { uMap: { value: null }, uZ: { value: 1 }, uA: { value: 1 }, uI: { value: 1.78 }, uX: { value: .5 } };
  const m = new Mesh(new PlaneGeometry(2, 2), new ShaderMaterial({ uniforms: u, depthTest: false, depthWrite: false,
    vertexShader: "varying vec2 k;void main(){k=position.xy;gl_Position=vec4(position.xy,0.,1.);}",
    fragmentShader: `precision highp float;varying vec2 k;uniform sampler2D uMap;uniform float uZ,uA,uI,uX;
void main(){vec2 s=uA>uI?vec2(1.,uI/uA):vec2(uA/uI,1.);vec2 c=vec2(mix(s.x*.5,1.-s.x*.5,uX),.5);gl_FragColor=vec4(texture2D(uMap,c+k*.5*s/uZ).rgb,1.);}` }));
  m.frustumCulled = false; m.renderOrder = 10; m.userData.u = u;
  new TextureLoader().load(src, (t) => { u.uMap.value = t; u.uI.value = t.image.width / t.image.height; m.userData.ok = true; ready?.(); }); return m;
}
