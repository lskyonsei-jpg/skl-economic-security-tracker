// 육지 두 곳: 1단이 돌아오는 바닷가 발사장, 연구동이 있는 도시. 마지막에 연구실 사진으로 들어간다
import { Group, Mesh, InstancedMesh, Object3D, Color, BoxGeometry, PlaneGeometry, CylinderGeometry, ShaderMaterial, MeshStandardMaterial, TextureLoader, Vector2 } from "three";
import { rnd, std, box, fuse, NOISE, IVORY, CORAL } from "./kit.js";

export function makeGround(U, SKY) {
  const u = { ...U, uAt: { value: new Vector2() }, uCity: { value: 0 } };
  const m = new Mesh(new PlaneGeometry(5200, 5200), new ShaderMaterial({ uniforms: u, transparent: true, depthWrite: true,
    vertexShader: "varying vec3 w;void main(){vec4 q=modelMatrix*vec4(position,1.);w=q.xyz;gl_Position=projectionMatrix*viewMatrix*q;}",
    fragmentShader: `precision highp float;varying vec3 w;uniform vec2 uAt;uniform float uCity,uT;uniform vec4 uFire;${NOISE}${SKY}
float road(float a,float r){return 1.-smoothstep(r,r+.5+fwidth(a),abs(a));}
void main(){vec2 p=w.xz-uAt;float d=distance(cameraPosition,w);
float n=fbm(p*.012+7.),edge=mix(p.y+150.+(n-.5)*150.+p.x*.10,p.x*.9+p.y*.35+330.+(n-.5)*260.,uCity);     // 해안선까지의 거리
if(edge<-9.)discard;
float a=fbm(p*.045),b=fbm(p*.32+3.),c1=vn(p*2.3)*(1.-smoothstep(60.,260.,d));
vec3 c=mix(vec3(.90,.83,.73),vec3(.985,.945,.87),a*.8+b*.35);c*=.93+c1*.08;
float green=smoothstep(.50,.64,fbm(p*.021+21.)+b*.10-.02);c=mix(c,vec3(.50,.54,.86)*(.86+b*.3),green*mix(.62,.10,uCity));
float r=mix(max(road(p.y-26.-sin(p.x*.012)*8.,3.2),road(p.x+58.+sin(p.y*.02)*5.,2.6)*step(p.y,26.)),0.,uCity);
if(uCity>.5){vec2 q=abs(fract(p/46.+.5)-.5)*46.;float s=max(1.-smoothstep(3.,3.6,min(q.x,q.y)+0.),0.);r=0.;c=mix(c,vec3(.73,.74,.93),1.-smoothstep(18.4,19.,max(q.x,q.y))<.5?.85:0.);}
c=mix(c,vec3(.76,.76,.92),r*.85);
c=mix(c,vec3(1.,.985,.95),smoothstep(16.,4.,edge)*.7);float foam=smoothstep(3.+sin(uT*.6+p.x*.03)*1.5,-2.,edge);c=mix(c,vec3(.62,.68,1.),foam*.8);
float fd=length(w.xz-uFire.xz);c+=vec3(1.,.42,.26)*uFire.w*exp(-fd/42.)*.35;
c=mix(c,sky(.02),pow(smoothstep(160.,3200.,d),.75)*(1.-uCity*.75));gl_FragColor=vec4(c,smoothstep(-9.,-1.,edge));}` }));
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

// 도시와 연구동. 연구동 지붕의 유리창으로 내려간다
export const ROOF = 24;
export function makeCity() {
  const g = new Group(), mIv = std(IVORY, .7), mRed = std(CORAL, .6), mDk = std(0x2a3170, .5, .1), mGlass = new MeshStandardMaterial({ color: 0xbfd0ff, roughness: .12, metalness: .2, emissive: 0x8fa2ff, emissiveIntensity: .35 });
  const list = [], o = new Object3D(), c = new Color(), pal = [0xf7eedd, 0xefe4d0, 0xe6dac6, 0xfaf3e6, 0xdcd6e6, 0xb6bbee, 0xf2a093];
  for (let i = -9; i <= 9; i++) for (let j = -9; j <= 9; j++) {
    if (Math.abs(i) <= 1 && Math.abs(j) <= 1 || rnd() < .10 || i * 41 + j * 16 < -250) continue; const n = rnd() < .45 ? 1 : 2;
    for (let k = 0; k < n; k++) for (let l = 0; l < n; l++) { const s = n === 1 ? 26 + rnd() * 6 : 11 + rnd() * 5, h = 7 + Math.pow(rnd(), 2.4) * 46 / (1 + Math.hypot(i, j) * .12); list.push([i * 46 + (n > 1 ? (k - .5) * 18 : 0), h, j * 46 + (n > 1 ? (l - .5) * 18 : 0), s, s * (.7 + rnd() * .3), pal[Math.min(6, (Math.pow(rnd(), 1.5) * 7) | 0)]]); }
  }
  const im = new InstancedMesh(new BoxGeometry(1, 1, 1), std(0xffffff, .78), list.length);
  list.forEach(([x, h, z, w, d, k], i) => { o.position.set(x, 4.5 + h / 2, z); o.scale.set(w, h, d); o.updateMatrix(); im.setMatrixAt(i, o.matrix); im.setColorAt(i, c.set(k)); }); im.castShadow = im.receiveShadow = true; im.frustumCulled = false;
  // 연구동: ㄷ자 건물, 가운데 동 지붕에 유리창
  const h = ROOF - 4.5; box(g, mIv, 84, h - .2, 40, 0, 4.5 + h / 2 - .1, 0); for (const s of [1, -1]) { box(g, mIv, 24, h * .7, 46, s * 32, 4.5 + h * .35, 40); for (let i = 0; i < 4; i++) box(g, mDk, 3.2, .5, 34, s * 32 - 7.5 + i * 5, 4.6 + h * .7, 40); }
  for (const z of [-19.7, 19.7]) box(g, mRed, 84.4, 1.4, 1, 0, ROOF + .3, z); for (const x of [-41.7, 41.7]) box(g, mRed, 1, 1.4, 40, x, ROOF + .3, 0);
  for (const s of [1, -1]) for (let i = 0; i < 3; i++) { box(g, mIv, 6, 3, 8, s * 32, ROOF + 1.4, -10 + i * 10.5); box(g, mDk, 4.4, .3, 6.2, s * 32, ROOF + 3, -10 + i * 10.5); }
  const gl = new Mesh(new BoxGeometry(44, .5, 24.75), mGlass); gl.position.y = ROOF + .5; gl.receiveShadow = true; g.add(gl);
  for (let i = 0; i <= 8; i++) box(g, mIv, .5, 1.1, 25.6, -22 + i * 5.5, ROOF + .7, 0); for (let i = 0; i <= 4; i++) box(g, mIv, 45, 1.1, .5, 0, ROOF + .7, -12.4 + i * 6.2);
  for (const z of [-13, 13]) box(g, mRed, 46.6, 1.5, .8, 0, ROOF + .7, z); for (const x of [-22.9, 22.9]) box(g, mRed, .8, 1.5, 26.8, x, ROOF + .7, 0);
  fuse(g); g.add(im); return g;
}

// 화면을 채우는 연구실 사진. 카메라가 내려앉는 것처럼 확대에서 제자리로 온다
export function makeRoom(src, ready) {
  const u = { uMap: { value: null }, uZ: { value: 1 }, uY: { value: 0 }, uO: { value: 0 }, uA: { value: 1 }, uI: { value: 1.78 }, uF: { value: 0 }, uX: { value: .5 } };
  const m = new Mesh(new PlaneGeometry(2, 2), new ShaderMaterial({ uniforms: u, transparent: true, depthTest: false, depthWrite: false,
    vertexShader: "varying vec2 k;void main(){k=position.xy;gl_Position=vec4(position.xy,0.,1.);}",
    fragmentShader: `precision highp float;varying vec2 k;uniform sampler2D uMap;uniform float uZ,uY,uO,uA,uI,uF,uX;
void main(){vec2 s=uA>uI?vec2(1.,uI/uA):vec2(uA/uI,1.);s/=uZ;vec2 c=vec2(mix(s.x*.5,1.-s.x*.5,uX),.5+(1.-s.y)*.5*uY);vec3 t=texture2D(uMap,c+k*.5*s).rgb;gl_FragColor=vec4(mix(t,vec3(.965,.955,.99),uF),uO);}` }));
  m.frustumCulled = false; m.renderOrder = 10; m.userData.u = u;
  new TextureLoader().load(src, (t) => { u.uMap.value = t; u.uI.value = t.image.width / t.image.height; m.userData.ok = true; ready?.(); }); return m;
}
