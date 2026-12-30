// 육지: 1단이 돌아오는 바닷가 발사장의 땅과 건물, 그 옆의 연구동
import { Group, Mesh, InstancedMesh, BufferGeometry, BufferAttribute, PlaneGeometry, CylinderGeometry, SphereGeometry, ShaderMaterial, ShadowMaterial, MeshStandardMaterial, TextureLoader, Vector2, Vector3, Matrix4, Quaternion, AdditiveBlending, DoubleSide } from "three";
import { rnd, std, box, fuse, lerp, smoothstep, NOISE } from "./kit.js";
import { put, block, bar, rail } from "./ship.js";
import { LANDU, LANDAO } from "./paint.js";
import { materials, mat, shed, tank, Lattice, G0 } from "./pad.js";

// 땅: 모래와 자갈, 콘크리트 바닥판, 아스팔트 길, 바퀴 자국, 건물 둘레의 그늘
const SHAPE = `
float bxd(vec2 p,vec2 c,vec2 h,float r){vec2 q=abs(p-c)-h+r;return length(max(q,0.))+min(max(q.x,q.y),0.)-r;}
float slab(vec2 p){return min(min(bxd(p,vec2(-3.,-1.),vec2(33.,21.),3.),bxd(p,vec2(-36.,-49.),vec2(13.,8.5),2.)),min(bxd(p,vec2(66.,-66.),vec2(26.,8.),2.),bxd(p,vec2(-92.,-47.),vec2(24.,7.),2.)));}
float way(vec2 p){return min(min(abs(p.y-29.-sin(p.x*.012)*8.)-2.7,max(abs(p.x+36.)-2.7,max(p.y-28.,-42.-p.y))),max(abs(p.y+50.)-2.2,-p.x-92.));}
float shore(vec2 p,float n){return p.y+150.+(n-.5)*150.+p.x*.10;}`;
export function makeGround(U, SKY) {
  const u = { ...U, ...LANDU, uAt: { value: new Vector2() } };
  const m = new Mesh(new PlaneGeometry(5200, 5200), new ShaderMaterial({ uniforms: u, transparent: true, depthWrite: true,
    vertexShader: "varying vec3 w;void main(){vec4 q=modelMatrix*vec4(position,1.);w=q.xyz;gl_Position=projectionMatrix*viewMatrix*q;}",
    fragmentShader: `precision highp float;varying vec3 w;uniform sampler2D uHl;uniform vec2 uAt;uniform float uT;uniform vec4 uFire;${NOISE}${SKY}${LANDAO}${SHAPE}
float gl(float x,float p,float v){float d=abs(mod(x+p*.5,p)-p*.5),f=fwidth(x);return clamp((v+f*.5-d)/max(f,1e-4),0.,1.)*min(1.,v*2./max(f,1e-4));}
void main(){vec2 p=w.xz-uAt;float d=distance(cameraPosition,w),near=1.-smoothstep(40.,220.,d),fine=1.-smoothstep(14.,90.,d);
float n=fbm(p*.012+7.),edge=shore(p,n);     // 해안선까지의 거리
if(edge<-9.||abs(p.x+36.)<27.&&abs(p.y+71.)<12.5)discard;     // 연구동 바닥은 비운다. 문 안의 풍경이 땅에 가리지 않는다
float a=fbm(p*.045),b=fbm(p*.32+3.),g=vn(p*2.3),h=vn(p*vec2(9.,14.)),hb=vn(p*vec2(9.,14.)+vec2(.5,.6));
vec3 c=mix(vec3(.66,.60,.55),vec3(.86,.80,.71),clamp(a*.75+b*.5-.05,0.,1.));      // 다져진 모래와 자갈
c*=1.+(g-.5)*.12*near+(h-hb)*.30*fine;c=mix(c,vec3(.55,.52,.55),smoothstep(.70,.80,vn(p*3.7+9.))*.35*fine);
float green=smoothstep(.46,.66,fbm(p*.021+21.)+b*.22-.08);c=mix(c,vec3(.41,.44,.47)*(.74+b*.55+(h-.5)*.35*fine),green*.72);
float ro=way(p),e=fwidth(ro)+.04,ed=(vn(p*1.3)-.5)*.5;c=mix(c,vec3(.62,.57,.54),smoothstep(3.4,.2,ro+ed)*.6);
vec3 as=vec3(.40,.41,.49)*(.90+.18*b+(h-.5)*.12*fine);as*=1.-.12*exp(-pow((abs(ro+2.7)-1.1)*2.6,2.));c=mix(c,as,1.-smoothstep(-e,e,ro+ed*.12));       // 길과 바퀴 자국
c=mix(c,vec3(.80,.78,.76),(1.-smoothstep(.05,.05+e,abs(ro+.35)))*.55*near);
float sl=slab(p),es=fwidth(sl)+.03;vec3 cc=mix(vec3(.66,.64,.65),vec3(.77,.75,.73),fbm(p*.13+2.)*.8+b*.25);vec2 id=floor((p+vec2(2.6))/5.2);cc*=.95+.08*h21(id);
cc*=1.-.30*max(gl(p.x+2.6,5.2,.035),gl(p.y+2.6,5.2,.035))*near;cc*=1.+(h-.5)*.07*fine;cc*=1.-.20*smoothstep(.62,.80,fbm(p*.42+5.));cc*=1.-.13*smoothstep(.52,.72,vn(vec2(p.x*.24,p.y*1.6)));
float bl=length(p*vec2(1.,1.15));cc=mix(cc,vec3(.30,.29,.36),exp(-bl*bl*.0085)*(.62+.35*fbm(p*.5))+.25*smoothstep(.55,.8,fbm(vec2(atan(p.y,p.x)*4.,bl*.05)))*exp(-bl*.09));       // 불꽃에 그은 자국
c=mix(c,vec3(.55,.51,.50),smoothstep(2.4,.0,sl+ed)*.28);c=mix(c,cc,1.-smoothstep(-es,es,sl));c*=1.-.22*smoothstep(.16,.0,abs(sl-.05))*near;
c=mix(c,vec3(.95,.92,.87),smoothstep(16.,4.,edge)*.7);float foam=smoothstep(3.+sin(uT*.6+p.x*.03)*1.5,-2.,edge);c=mix(c,vec3(.62,.68,1.),foam*.8);
float ao=d<420.?shadeL(vec3(p.x,w.y+.05,p.y),vec3(0.,1.,0.)):1.;c*=mix(vec3(.34,.34,.48),vec3(1.),pow(clamp(ao,0.,1.),1.5));
c=mix(c,c*vec3(.90,.90,1.10)+vec3(.0,.0,.03),.6);
float fd=length(w.xz-uFire.xz);c+=vec3(1.,.42,.26)*uFire.w*exp(-fd/42.)*.35;
c=mix(c,sky(.02),pow(smoothstep(130.,3200.,d),.70));gl_FragColor=vec4(c,smoothstep(-9.,-1.,edge));}` }));
  m.rotation.x = -Math.PI / 2; m.frustumCulled = false; m.renderOrder = -.4; m.userData.u = u;
  // 해가 드리운 그림자만 받는 판
  const s = new Mesh(new PlaneGeometry(300, 200), new ShadowMaterial({ color: 0x141a56, opacity: .56, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 })); s.position.set(-16, 26, .03); s.receiveShadow = true; s.renderOrder = -.3; m.add(s); return m;
}

// 모래언덕의 마른 풀. 포기 하나를 심은 자리마다 되풀이해 그리므로 그리기는 한 번이다
export function makeGrass(U) {
  const N = 4600, B = 9, pos = [], tip = []; for (let i = 0; i < B; i++) { const a = rnd() * 6.283, l = .5 + rnd() * .6, h = .7 + rnd() * .7, w = .045 + rnd() * .03, x = Math.cos(a) * .12 * rnd(), z = Math.sin(a) * .12 * rnd(), c = Math.cos(a + 1.57) * w, s = Math.sin(a + 1.57) * w; pos.push(x - c, 0, z - s, x + c, 0, z + s, x + Math.cos(a) * l * .5, h, z + Math.sin(a) * l * .5); tip.push(0, 0, 1); }
  const g = new BufferGeometry(); g.setAttribute("position", new BufferAttribute(new Float32Array(pos), 3)); g.setAttribute("t", new BufferAttribute(new Float32Array(tip), 1));
  const m = new InstancedMesh(g, new ShaderMaterial({ side: DoubleSide, uniforms: U, vertexShader: "attribute float t;uniform float uT;varying float k,v,f;void main(){k=t;vec4 q=modelMatrix*instanceMatrix*vec4(position,1.);v=fract(sin(q.x*3.1+q.z*7.7)*43.);v=fract(instanceMatrix[3].x*3.7+instanceMatrix[3].z);q.x+=t*sin(uT*1.4+q.x*.15+q.z*.1)*.10;vec4 e=viewMatrix*q;f=smoothstep(60.,420.,-e.z);gl_Position=projectionMatrix*e;}",
    fragmentShader: "varying float k,v,f;void main(){vec3 c=mix(vec3(.30,.31,.40),mix(vec3(.74,.68,.60),vec3(.55,.55,.56),v),.35+.65*k);gl_FragColor=vec4(mix(c,vec3(.62,.62,.78),f*.6),1.);}" }), N);
  const M = new Matrix4(), q = new Quaternion(), Y = new Vector3(0, 1, 0), p = new Vector3(), s = new Vector3(); let n = 0, x = 0, z = 0;
  const slab = (x, z) => Math.abs(x + 3) < 35 && Math.abs(z + 1) < 23 || Math.abs(x + 36) < 30 && z < -39 && z > -87 || Math.abs(z - 29 - Math.sin(x * .012) * 8) < 4.5 || Math.abs(x + 36) < 4.5 && z > -45 && z < 32 || Math.abs(z + 50) < 4 && x > -118 || x > 34 && x < 96 && z < -52 || x < -64 && z < -38;
  while (n < N) { if (n % 11 === 0) { x = -115 + rnd() * 235; z = -38 + rnd() * 112; } const r = Math.sqrt(rnd()) * 6.5, a = rnd() * 6.283, gx = x + Math.cos(a) * r, gz = z + Math.sin(a) * r; if (slab(gx, gz)) { if (n % 11 === 0) continue; n++; m.setMatrixAt(n - 1, M.makeScale(0, 0, 0)); continue; } const k = .22 + rnd() * rnd() * .62; m.setMatrixAt(n++, M.compose(p.set(gx, G0 - .05, gz), q.setFromAxisAngle(Y, rnd() * 6.28), s.set(k, k * (.7 + rnd() * .6), k))); }
  for (let i = 0; i < 420; i++) { const k = .45 + rnd() * .5; m.setMatrixAt(N - 1 - i, M.compose(p.set(-36 + (i % 2 ? 1 : -1) * (12 + rnd() * 12.8), 5.15, -54.4 + (rnd() - .5) * 2.1), q.setFromAxisAngle(Y, rnd() * 6.28), s.set(k, k * 1.1, k))); }      // 화단
  m.frustumCulled = false; m.renderOrder = -.2; return m;
}

// 발사장의 건물: 조립동, 창고, 저장 탱크, 구형 수소 탱크
export function makeBase() {
  const g = new Group(), M = materials();
  shed(g, M, -92, -68, 40, 27, 26, 1); shed(g, M, -140, -46, 34, 13, 24, 3); shed(g, M, 66, -86, 44, 11, 18, 4); shed(g, M, 112, -62, 26, 14, 20, 2);
  // 조립동의 창 띠, 바깥 계단
  for (const y of [12, 20]) for (let i = 0; i < 6; i++) block(g, M.glass, .1, 1.5, 2.2, -71.95, G0 + y, -78 + i * 3.6, .02); const L = new Lattice(); for (let k = 0; k < 6; k++) { const y = G0 + k * 4, u = k % 2 ? 1 : -1; for (const x of [-71.2, -70.2]) L.add([x, y, -60 - 2.5 * u], [x, y + 4, -60 + 2.5 * u], .07, .07, 5); for (let j = 0; j <= 14; j++) { const t = j / 14; block(g, M.steel, 1.0, .05, .34, -70.7, y + 4 * t, -60 + lerp(-2.5, 2.5, t) * u, 0); } block(g, M.steel, 1.2, .08, 1.1, -70.7, y + 4, -60 + 3 * u, 0); for (const x of [-71.2, -70.2]) for (const v of [.4, .8]) L.add([x, y + v, -60 - 2.5 * u], [x, y + 4 + v, -60 + 2.5 * u], .03, .03, 4); } for (const z of [-63, -57]) for (const x of [-71.3, -70.1]) L.add([x, G0, z], [x, G0 + 25, z], .09, .09, 5);
  for (const [r, h, x, z] of [[3.4, 12, 42, -47], [3.4, 12, 50, -47], [2.6, 9, 57.5, -46]]) tank(g, M, r, h, x, z, 1.2);
  // 구형 탱크: 기둥이 허리를 받친다
  const x = 74, z = -44, R = 5.4, y = G0 + 6.6; put(g, new SphereGeometry(R, 48, 32), M.white, x, y, z); for (let i = 0; i < 10; i++) { const a = i / 10 * 6.283, b = (i + 1) / 10 * 6.283, c = Math.cos(a) * (R + .05), s = Math.sin(a) * (R + .05); bar(g, M.white, .32, [x + c, G0, z + s], [x + c, y + .4, z + s], .32, 14); L.add([x + c, G0 + .5, z + s], [x + Math.cos(b) * R, y - 1.6, z + Math.sin(b) * R], .06, .06, 5); L.add([x + c, y - 1.6, z + s], [x + Math.cos(b) * R, G0 + .5, z + Math.sin(b) * R], .06, .06, 5); }
  for (let i = 0; i < 26; i++) { const a = 1.0 + i * .055, p = 1.35 - i * .052, P = (e, r) => [x + Math.cos(a + e) * Math.sin(p) * r, y + Math.cos(p) * r, z + Math.sin(a + e) * Math.sin(p) * r]; L.add(P(0, R + .1), P(0, R + .95), .05, .05, 4); L.add(P(0, R + .95), P(.055, R + 1.0), .03, .03, 4); } L.mesh(g, M.steel);
  return fuse(g);
}

// 유리창: 창 뒤의 방을 셰이더로 그린다. 칸마다 천장 등, 뒷벽, 바닥이 있고 유리에는 하늘과 구름이 비친다
const paneMat = (U, SKY, cols, w, h) => new ShaderMaterial({ uniforms: { ...U, uB: { value: new Vector3(cols, w, h) } },
  vertexShader: "varying vec2 k;varying vec3 e,w;void main(){k=uv;vec4 q=modelMatrix*vec4(position,1.);w=q.xyz;e=(q.xyz-cameraPosition)*mat3(modelMatrix);gl_Position=projectionMatrix*viewMatrix*q;}",
  fragmentShader: `precision highp float;varying vec2 k;varying vec3 e,w;uniform vec3 uB;uniform float uT;${NOISE}${SKY}
void main(){vec3 d=normalize(e);d.z=min(d.z,-.02);float bays=max(1.,floor(uB.x/2.+.5)),bw=uB.y/bays,D=7.;vec2 P=k*uB.yz;float id=floor(P.x/bw),r=h21(vec2(id,uB.z+floor(w.y*.1)));vec3 o=vec3(P.x-id*bw,P.y,0.);
vec3 t=vec3(((d.x>0.?bw:0.)-o.x)/d.x,((d.y>0.?uB.z:0.)-o.y)/d.y,-D/d.z);float m=min(t.x,min(t.y,t.z));vec3 q=o+d*m;float dep=-q.z/D,on=.55+.45*step(.35,r);
vec3 c;if(m==t.y){if(d.y>0.){float s=smoothstep(.16,.10,abs(fract(q.x/bw*2.)-.5))*step(.12,dep)*step(dep,.9);c=mix(vec3(.30,.31,.46),vec3(1.,.95,.84),s*on);}else c=vec3(.17,.18,.34)*(1.1-dep*.4);}
else if(m==t.z){c=mix(vec3(.30,.31,.50),vec3(.42,.40,.52),r)*(.65+.5*q.y/uB.z);c*=1.-.22*step(q.y,uB.z*(.22+.12*r))*smoothstep(.0,.06,fract(q.x*.31+r*3.)-.18);}else c=vec3(.28,.29,.47)*(.75+.35*q.y/uB.z)*(1.-dep*.2);
c*=mix(.42,.82,on);float bh=uB.z*(.10+.42*h21(vec2(id,9.+uB.z))*step(.45,h21(vec2(id,4.)))),y=uB.z-P.y;if(y<bh){float s=.5+.5*sin(P.y*34.);c=mix(vec3(.58,.57,.68),vec3(.72,.70,.77),mix(.5,s,1.-smoothstep(.02,.09,fwidth(P.y))));}
vec3 R=normalize(vec3(d.x,d.y,-d.z));float up=R.y+.02;vec2 z=R.xz/(max(up,0.)+.16)+w.xz*.012;vec3 rf=mix(vec3(.52,.53,.76),sky(max(up,0.))*1.12,smoothstep(-.02,.05,up));rf=mix(rf,vec3(.86,.86,.98),smoothstep(.48,.74,fbm(z*vec2(.9,1.7)+3.))*smoothstep(.02,.12,up)*.7);
float f=.34+.60*pow(1.-abs(d.z),3.);c=mix(c,rf,f);c*=.74+.26*smoothstep(0.,uB.z*.22,y);gl_FragColor=vec4(c,1.);}` });

// 발사장 옆의 연구동. 닫힌 문이 안쪽으로 열리면 빛이 먼저 새어 나오고, 그 안에 연구실이 드러난다
export const LAB = { x: -36, y: 9.7, z: -58 };       // 문의 가운데(발사장 기준). z 는 건물 정면이다
export function makeLab(room, U, SKY) {
  const g = new Group(), M = materials(), mC = mat(0xcbc5c2, .85, 0, "conc", .3), mF = mat(0x3a4066, .42, .5, "lat", .6), mLv = mat(0xa9adc0, .5, .4, "lat", .4), mDoor = std(0x2b3158, .42, .4), F = LAB.z, X = LAB.x, W = 56, T = 24.5, w = 10.4, y0 = 4.7, y1 = 14.7, side = (W - w) / 2, keep = [];
  const glass = (wd, h, x, y, z, cols) => { const m = new Mesh(new PlaneGeometry(wd, h), paneMat(U, SKY, cols, wd, h)); m.position.set(x, y, z); g.add(m); keep.push(m); };
  // 창틀: 유리는 벽면보다 깊이 들어가고 가는 금속 살이 나눈다
  const bay = (cx, wd, y, h, cols) => { glass(wd, h, cx, y, F - 1.35, cols); for (let i = 0; i <= cols; i++) block(g, mF, i % 2 ? .10 : .16, h, .34, cx + (i / cols - .5) * wd, y, F - 1.2, .01); block(g, mF, wd, .14, .30, cx, y + h * .22, F - 1.2, .01); for (const s of [1, -1]) block(g, mF, wd, .16, .4, cx, y + s * (h / 2 - .06), F - 1.2, .01); block(g, mLv, wd + .3, .12, .9, cx, y - h / 2 - .04, F - .3, .02); };
  const wall = (x0, x1, a, b) => block(g, mC, x1 - x0, b - a, 1.6, (x0 + x1) / 2, (a + b) / 2, F - .8, .05), f1 = [6.4, 13.0], f2 = [16.4, 22.0];
  for (const s of [1, -1]) {
    const e0 = X + s * w / 2, e1 = X + s * W / 2, c = (e0 + e1) / 2, wd = side - 3.4, l = Math.min(e0, e1), r = Math.max(e0, e1);
    wall(l, r, 4.3, f1[0]); wall(l, r, f1[1], f2[0]); wall(l, r, f2[1], T); for (const f of [f1, f2]) { wall(l, c - wd / 2, ...f); wall(c + wd / 2, r, ...f); bay(c, wd, (f[0] + f[1]) / 2, f[1] - f[0], 12); }
    for (const f of [f1, f2]) block(g, mF, wd + .8, .14, 1.5, c, f[1] + .22, F + .55, .02);      // 차양
    block(g, mC, 1.2, T - 4.3, 25, X + s * (W / 2 - .6), (T + 4.3) / 2, F - 14, .05); block(g, mC, 1.0, y1 - 4.3, 2.6, X + s * (w / 2 + .5), (y1 + 4.3) / 2, F - .2, .06);
  }
  wall(X - w / 2, X + w / 2, y1, f2[0]); wall(X - w / 2, X + w / 2, f2[1], T); bay(X, w, 19.2, 5.6, 6);
  // 층 사이의 줄눈, 처마 끝의 금속 덮개, 지붕
  block(g, mLv, W + .1, .12, .1, X, 14.9, F + .02, 0); block(g, mF, W + .5, .34, .5, X, T + .12, F - .05, .04); for (const s of [1, -1]) block(g, mF, .5, .34, 26.4, X + s * W / 2, T + .12, F - 13.2, .04); block(g, mC, W - .4, .3, 25.4, X, T - .7, F - 13.4, .02); block(g, mC, W, T - 4.3, 1, X, (T + 4.3) / 2, F - 26, .04);
  // 현관: 얇은 강판 차양, 가는 기둥, 천장 등, 계단
  block(g, mF, w + 7.4, .26, 6.8, X, y1 + .55, F + 2.7, .05); block(g, mLv, w + 6.8, .06, 6.2, X, y1 + .40, F + 2.7, 0); for (const s of [1, -1]) { bar(g, mF, .13, [X + s * (w / 2 + 2.9), 4.6, F + 5.4], [X + s * (w / 2 + 2.9), y1 + .45, F + 5.4], .13, 16); for (const z of [1.6, 4.2]) put(g, new CylinderGeometry(.28, .28, .03, 18), M.lamp, X + s * 2.9, y1 + .36, F + z); }
  block(g, M.con, w + 8, .30, 7.4, X, 4.55, F + 3.4, .04); block(g, M.con, w + 9.6, .16, 9, X, 4.46, F + 4.2, .03); box(g, mF, w, .2, 7.6, X, 4.6, F - 4);
  // 화단과 차량 막이 기둥
  for (const s of [1, -1]) { block(g, M.con, 13.6, .8, 2.6, X + s * 18.4, 4.85, F + 3.6, .06); for (let i = 0; i < 4; i++) put(g, new CylinderGeometry(.13, .13, 1.0, 14), mF, X + s * (3.2 + i * 1.7), 4.95, F + 9.4); block(g, mLv, 3.4, .12, .8, X + s * 10.2, 5.2, F + 6.6, .03); for (const q of [-1.3, 1.3]) block(g, mF, .1, .6, .7, X + s * 10.2 + q, 4.9, F + 6.6, .01); }
  // 옥상 설비: 루버로 가린 기계실, 공조기, 배기통, 난간
  const roof = T + .2; for (let i = 0; i < 44; i++) block(g, mLv, .5, 2.9, .12, X - 12 + i * .62, roof + 1.6, F - 9, .01); for (const s of [0, 1]) for (let i = 0; i < 16; i++) block(g, mLv, .12, 2.9, .5, X - 12.3 + s * 27.2, roof + 1.6, F - 9.4 - i * .62, .01); block(g, mF, 27, .12, .2, X + 1.3, roof + 3.1, F - 9, .01); block(g, mC, 25.6, 2.4, 9, X + 1.3, roof + 1.1, F - 14.4, .05);
  for (const [x, z] of [[-21, -8], [-17.4, -8], [19.6, -9]]) { block(g, M.coat, 2.8, 1.5, 2.2, X + x, roof + .75, F + z, .06); for (const q of [-.65, .65]) put(g, new CylinderGeometry(.48, .48, .1, 18), mF, X + x + q, roof + 1.52, F + z); } for (let i = 0; i < 4; i++) { put(g, new CylinderGeometry(.32, .32, 3.6, 16), mLv, X + 5 + i * 1.5, roof + 3.9, F - 13); put(g, new CylinderGeometry(.42, .42, .14, 16), mF, X + 5 + i * 1.5, roof + 5.7, F - 13); }
  rail(g, mF, [[X - W / 2 + .8, roof, F - .9], [X + W / 2 - .8, roof, F - .9]], .8, 1.8);
  // 문 두 짝. 경첩을 축으로 안쪽으로 돈다
  const doors = [1, -1].map((s) => {
    const d = new Group(), h = y1 - y0, l = w / 2 - .06; d.position.set(X + s * w / 2, (y0 + y1) / 2, F - 1);
    for (const y of [-1, 1]) box(d, mDoor, l, .34, .26, -s * l / 2, y * (h / 2 - .17), 0); for (const x of [.13, l - .13]) box(d, mDoor, .26, h, .26, -s * x, 0, 0); box(d, mDoor, l, .14, .22, -s * l / 2, h * .24, 0); block(d, M.pipe, .1, 3.4, .1, -s * (l - .55), -.5, .42, .03); for (const y of [-1.9, .9]) block(d, M.pipe, .08, .08, .3, -s * (l - .55), y, .28, 0);
    fuse(d); const p = new Mesh(new PlaneGeometry(l - .5, h - .6), paneMat(U, SKY, 2, l - .5, h - .6)); p.position.set(-s * l / 2, 0, .04); const q = new Mesh(p.geometry, new MeshStandardMaterial({ color: 0x4d5aa8, roughness: .2, metalness: .3 })); q.position.set(-s * l / 2, 0, -.04); q.rotation.y = Math.PI; d.add(p, q); d.userData.s = s; g.add(d); return d; });
  // 문 안의 풍경. 화면 좌표로 그리므로 벽에 붙은 사진처럼 보이지 않고, 문에 다가가면 안이 더 넓게 보인다
  const r = room.userData.u, u = { uMap: r.uMap, uI: r.uI, uA: { value: 1 }, uX: { value: .5 }, uZ: { value: 1 }, uL: { value: 1 }, uC: { value: new Vector2() } };
  const inner = new Mesh(new PlaneGeometry(W - 4, T), new ShaderMaterial({ uniforms: u, vertexShader: "varying vec4 q;void main(){q=gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}",
    fragmentShader: `precision highp float;varying vec4 q;uniform sampler2D uMap;uniform float uI,uA,uX,uZ,uL;uniform vec2 uC;
void main(){vec2 k=q.xy/q.w-uC,s=uA>uI?vec2(1.,uI/uA):vec2(uA/uI,1.);vec2 c=vec2(mix(s.x*.5,1.-s.x*.5,uX),.5);vec3 t=texture2D(uMap,c+k*.5*s/uZ,uL*5.).rgb;
gl_FragColor=vec4(mix(t,vec3(1.,.965,.89),smoothstep(0.,1.,uL)*(.92-.25*clamp(length(k),0.,1.))),1.);}` })); inner.position.set(X, 10, F - 7.4); g.add(inner);
  const spill = new Mesh(new PlaneGeometry(1, 1), new ShaderMaterial({ uniforms: { uO: { value: 0 } }, transparent: true, depthWrite: false, blending: AdditiveBlending, vertexShader: "varying vec2 k;void main(){k=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}",
    fragmentShader: "varying vec2 k;uniform float uO;void main(){float e=.27+(1.-k.y)*.20;gl_FragColor=vec4(vec3(1.,.90,.72)*uO*k.y*k.y*(1.-smoothstep(e-.10,e,abs(k.x-.5))),1.);}" })); spill.rotation.x = -Math.PI / 2; spill.scale.set(19, 19, 1); spill.position.set(X, 4.78, F + 8.6); spill.renderOrder = .5; g.add(spill);
  fuse(g, [...doors, ...keep, inner, spill]);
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
