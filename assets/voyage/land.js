// 육지: 1단이 돌아오는 바닷가 발사장, 그 옆의 연구동
import { Group, Mesh, BoxGeometry, PlaneGeometry, CylinderGeometry, ShaderMaterial, MeshStandardMaterial, TextureLoader, Vector2 } from "three";
import { rnd, std, box, fuse, NOISE, IVORY, CORAL } from "./kit.js";

export function makeGround(U, SKY) {
  const u = { ...U, uAt: { value: new Vector2() } };
  const m = new Mesh(new PlaneGeometry(5200, 5200), new ShaderMaterial({ uniforms: u, transparent: true, depthWrite: true,
    vertexShader: "varying vec3 w;void main(){vec4 q=modelMatrix*vec4(position,1.);w=q.xyz;gl_Position=projectionMatrix*viewMatrix*q;}",
    fragmentShader: `precision highp float;varying vec3 w;uniform vec2 uAt;uniform float uT;uniform vec4 uFire;${NOISE}${SKY}
float road(float a,float r){return 1.-smoothstep(r,r+.5+fwidth(a),abs(a));}
void main(){vec2 p=w.xz-uAt;float d=distance(cameraPosition,w);
float n=fbm(p*.012+7.),edge=p.y+150.+(n-.5)*150.+p.x*.10;     // 해안선까지의 거리
if(edge<-9.||abs(p.x+36.)<27.&&abs(p.y+71.)<12.5)discard;     // 연구동 바닥은 비운다. 유리문 안의 사진이 땅에 가리지 않는다
float a=fbm(p*.045),b=fbm(p*.32+3.),c1=vn(p*2.3)*(1.-smoothstep(60.,260.,d));
vec3 c=mix(vec3(.90,.83,.73),vec3(.985,.945,.87),a*.8+b*.35);c*=.93+c1*.08;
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

// 발사장 옆의 연구동. 유리문 안쪽에 연구실 사진이 걸려 있고, 카메라가 다가가면 문이 열린다
export const LAB = { x: -36, y: 10.7, z: -74, H: 22 };       // 사진의 가운데와 높이(발사장 기준). 문은 사진보다 16 앞에 있다
export function makeLab(room, narrow) {
  const g = new Group(), mIv = std(IVORY, .7), mRed = std(CORAL, .6), mDk = std(0x2a3170, .5, .1), w = narrow ? 7.4 : 22.4, F = LAB.z + 16, W = 56, T = 24.5, y0 = 4.9, y1 = 17.4, X = LAB.x, side = (W - w) / 2;
  for (const s of [1, -1]) {
    box(g, mIv, side, T - 4.5, 1.6, X + s * (w + side) / 2, (T + 4.5) / 2, F - .8); box(g, mIv, 1.4, T - 4.5, 26, X + s * (W / 2 - .7), (T + 4.5) / 2, F - 13);
    box(g, mRed, .8, y1 - 4.5 + .8, 2.2, X + s * (w / 2 + .4), (y1 + 4.5 + .8) / 2, F - .5);
    for (let i = 0; i < 4; i++) for (const y of [9.6, 18.6]) box(g, mDk, 2.7, 5.6, .3, X + s * (14.4 + i * 3.6), y, F + .05);
  }
  box(g, mIv, w, T - y1, 1.6, X, (T + y1) / 2, F - .8); box(g, mIv, w + 3, .5, 7, X, 4.4, F + 3.6); box(g, mRed, w + 4, .8, 4.6, X, y1 + .4, F + 1.4); box(g, mIv, W, 1, 26, X, T, F - 13); box(g, mRed, W + .6, 1.3, 26.6, X, T + .9, F - 13); box(g, mIv, W, T - 4.5, 1, X, (T + 4.5) / 2, F - 26);
  for (let i = 0; i < 4; i++) { box(g, mIv, 7, 3, 8, X - 19 + i * 12.6, T + 3, F - 12); box(g, mDk, 5, .3, 6, X - 19 + i * 12.6, T + 4.6, F - 12); }
  const glass = new MeshStandardMaterial({ color: 0xaebcff, roughness: .1, metalness: .1, transparent: true, opacity: .34, depthWrite: false }), doors = [1, -1].map((s) => {
    const d = new Group(), h = y1 - y0; d.position.set(X + s * w / 4, (y0 + y1) / 2, F - 1.9); for (const y of [-1, 1]) box(d, mIv, w / 2, .3, .3, 0, y * (h / 2 - .15), 0); for (const x of [-1, 0, 1]) box(d, mIv, .26, h, .3, x * (w / 4 - .13), 0, 0);
    const p = new Mesh(new PlaneGeometry(w / 2, h), glass); p.renderOrder = .5; d.add(p); d.userData = { s, x: d.position.x }; fuse(d); g.add(d); return d; });
  const photo = new Mesh(new PlaneGeometry(1, 1), new ShaderMaterial({ uniforms: { uMap: room.userData.u.uMap }, vertexShader: "varying vec2 k;void main(){k=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}", fragmentShader: "uniform sampler2D uMap;varying vec2 k;void main(){gl_FragColor=vec4(texture2D(uMap,k).rgb,1.);}" })); photo.position.set(X, LAB.y, LAB.z); g.add(photo);
  fuse(g, [...doors, photo]); g.userData.open = (o) => { photo.scale.set(LAB.H * room.userData.u.uI.value, LAB.H, 1); for (const d of doors) d.position.x = d.userData.x + d.userData.s * o * w * .52; }; return g;
}

// 화면을 채우는 연구실 사진. 유리문 안의 사진과 같은 크기에서 이어받아 천천히 다가간다
export function makeRoom(src, ready) {
  const u = { uMap: { value: null }, uZ: { value: 1 }, uA: { value: 1 }, uI: { value: 1.78 }, uX: { value: .5 } };
  const m = new Mesh(new PlaneGeometry(2, 2), new ShaderMaterial({ uniforms: u, depthTest: false, depthWrite: false,
    vertexShader: "varying vec2 k;void main(){k=position.xy;gl_Position=vec4(position.xy,0.,1.);}",
    fragmentShader: `precision highp float;varying vec2 k;uniform sampler2D uMap;uniform float uZ,uA,uI,uX;
void main(){vec2 s=uA>uI?vec2(1.,uI/uA):vec2(uA/uI,1.);vec2 c=vec2(mix(s.x*.5,1.-s.x*.5,uX),.5);gl_FragColor=vec4(texture2D(uMap,c+k*.5*s/uZ).rgb,1.);}` }));
  m.frustumCulled = false; m.renderOrder = 10; m.userData.u = u;
  new TextureLoader().load(src, (t) => { u.uMap.value = t; u.uI.value = t.image.width / t.image.height; m.userData.ok = true; ready?.(); }); return m;
}
