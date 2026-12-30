// 해저케이블 부설: 매설기가 뱃고물에서 바다로 내려가 해저에 닿고, 배가 나아가는 만큼 케이블이 풀려 고랑에 놓인다
// 좌표: 배가 나아가는 곧은 길을 x 로 삼는다(원점은 항로의 시작점). 1 단위는 배와 같다
import { Group, Mesh, Points, BufferGeometry, BufferAttribute, PlaneGeometry, CylinderGeometry, CapsuleGeometry, TorusGeometry, ExtrudeGeometry, Shape, Vector3, Vector4, ShaderMaterial, AdditiveBlending, DoubleSide } from "three";
import { rnd, std, fuse, lerp, clamp, smoothstep, NOISE } from "./kit.js";
import { paint, CUTU, WATER } from "./paint.js";
import { put, block, bar } from "./ship.js";

export const DEEP = 40;
const h2 = (x, z) => { const s = Math.sin(x * 127.1 + z * 311.7) * 43758.5453; return s - Math.floor(s); };
const n2 = (x, z) => { const i = Math.floor(x), j = Math.floor(z), f = x - i, g = z - j, u = f * f * (3 - 2 * f), v = g * g * (3 - 2 * g); return lerp(lerp(h2(i, j), h2(i + 1, j), u), lerp(h2(i, j + 1), h2(i + 1, j + 1), u), v); };
export const bed = (x, z) => { const far = smoothstep(Math.abs(z), 6, 70); return -DEEP + (n2(x * .021, z * .021 + 5) - .5) * lerp(3.2, 17, far) + (n2(x * .083 + 9, z * .083) - .5) * lerp(.5, 3.4, far) + (z < -60 ? (-z - 60) * .085 : 0); };

function makePlough() {
  const g = new Group(), O = paint(std(0xf0543f, .42, .08)), I = paint(std(0xefe6d6, .5, .05)), D = paint(std(0x232b66, .5, .3)), S = paint(std(0xaab0c6, .35, .6)), L = std(0xfff3dc, .4, 0, { emissive: 0xffe9c4, emissiveIntensity: 1.4 });
  for (const z of [-1.15, 1.15]) { block(g, O, 8.4, .55, .5, 0, 3.4, z, .1); block(g, O, 7.2, .3, .3, -.2, 4.5, z, .06); for (let i = 0; i < 6; i++) bar(g, O, .1, [-3.4 + i * 1.25, 3.5, z], [-2.8 + i * 1.25, 4.5, z]); }
  for (const x of [-3.6, -1.2, 1.4, 3.8]) block(g, O, .4, .4, 2.6, x, 3.4, 0, .06); block(g, I, 2.4, 1.2, 1.7, -.4, 4.2, 0, .18); block(g, D, 1.2, .7, 1.2, 2, 4.1, 0, .12);
  // 다리와 썰매
  for (const [x, dx] of [[3.4, 1.7], [-2.7, -1.0]]) for (const k of [1, -1]) { bar(g, O, .26, [x, 3.4, k * 1.2], [x + dx, .5, k * 2.9], .2, 14); bar(g, S, .13, [x - .9, 3.6, k * 1.3], [x + dx * .7, 1.3, k * 2.4], undefined, 12); const s = block(g, I, 3.2, .16, 1.05, x + dx, .1, k * 2.95, .05); s.rotation.z = .02; const t = block(g, I, 1.1, .16, 1.05, x + dx + 1.95, .4, k * 2.95, .05); t.rotation.z = .62; bar(g, O, .22, [x + dx, .15, k * 2.9], [x + dx, .7, k * 2.9], undefined, 12); }
  // 쟁기날: 고랑을 가르고 그 안에 케이블을 넣는다
  const s = new Shape(); s.moveTo(-.9, 3.3); s.lineTo(1.1, 3.3); s.lineTo(1.5, .6); s.lineTo(2.3, -1.5); s.lineTo(-2.9, -1.2); s.lineTo(-3.6, .9); s.closePath(); put(g, new ExtrudeGeometry(s, { depth: .42, bevelEnabled: true, bevelSize: .06, bevelThickness: .08, bevelSegments: 2 }), O, -1.3, 0, -.21);
  // 케이블을 받는 나팔관, 견인 고리, 등
  put(g, new TorusGeometry(.62, .16, 10, 26), I, 4.5, 4.9, 0, 0, Math.PI / 2 - .2); put(g, new CylinderGeometry(.62, .36, 1.8, 22, 1, true), I, 3.6, 4.75, 0, 0, 0, -1.4); for (const k of [1, -1]) bar(g, S, .12, [4.2, 3.4, k * 1.1], [6.6, 2.7, 0]);
  for (const z of [-1.2, 1.2]) { bar(g, S, .06, [3.7, 4.5, z], [3.9, 5.7, z]); block(g, D, .3, .34, .5, 4, 5.8, z, .06); block(g, L, .06, .24, .38, 4.18, 5.78, z, .02); block(g, L, .06, .2, .3, -4.25, 3.7, z, .02); }
  g.scale.setScalar(1.3); return fuse(g);
}

const NP = 230, NR = 9;       // 케이블의 마디와 둘레
export function makeLay(U) {
  const g = new Group(), X = { uT: U.uT, ...CUTU, uPl: { value: new Vector4() }, uEnd: { value: 0 } };
  // 해저
  const W = 620, H = 330, geo = new PlaneGeometry(W, H, 150, 84).rotateX(-Math.PI / 2), a = geo.attributes.position; geo.translate(-70, 0, -95);
  for (let i = 0; i < a.count; i++) a.setY(i, bed(a.getX(i), a.getZ(i))); geo.computeVertexNormals();
  const floor = new Mesh(geo, new ShaderMaterial({ uniforms: X, vertexShader: "varying vec3 l,w,m;void main(){l=position;m=normal;vec4 q=modelMatrix*vec4(position,1.);w=q.xyz;gl_Position=projectionMatrix*viewMatrix*q;}",
    fragmentShader: `precision highp float;varying vec3 l,w,m;uniform float uT,uEnd;uniform vec4 uPl;${NOISE}${WATER}
float bump(vec2 p){return fbm(p*.42)*1.1+abs(sin(p.x*.62+fbm(p*.16)*7.))*.16*smoothstep(3.,9.,abs(p.y))+vn(p*2.6)*.10;}
void main(){vec2 p=l.xz;float e=.12+length(w-cameraPosition)*.0014,h=bump(p);
  float in1=step(uEnd,p.x)*smoothstep(0.,2.5,uPl.x-p.x)*uPl.w,f=abs(p.y+(vn(vec2(p.x*.4,2.))-.5)*.35);                        // 매설기가 지나간 자리의 고랑과 둑
  float dig=in1*(smoothstep(1.35,.25,f)),ridge=in1*exp(-pow((f-1.85)*1.5,2.));
  vec3 n=normalize(m+vec3(h-bump(p+vec2(e,0)),0.,h-bump(p+vec2(0,e)))/e*.55);float sg=sign(p.y);n=normalize(n+vec3(0.,0.,sg)*(-in1*smoothstep(.2,.8,f)*smoothstep(1.7,1.,f)*.9+ridge*(f-1.85)*1.3));
  float lit=clamp(dot(n,normalize(vec3(.32,.86,.40))),0.,1.);
  vec3 c=mix(vec3(.085,.115,.50),vec3(.40,.45,.90),lit*lit*(.62+.45*h*.6));c*=.80+.42*smoothstep(.3,.7,fbm(p*.045+3.));c*=1.-dig*.52;c+=ridge*vec3(.10,.10,.17);
  float k=1.-abs(sin(fbm(p*.13+uT*.05)*9.+uT*.25)-.0);c+=vec3(.06,.09,.19)*pow(k,4.)*smoothstep(.5,1.,lit);                     // 물결 사이로 든 빛
  vec2 d=p-uPl.xy;float front=exp(-dot(d-vec2(9.,0.),d-vec2(9.,0.))*.012),near=exp(-dot(d,d)*.010);c+=vec3(1.,.80,.60)*(front*.50+near*.26)*(.25+lit)*uPl.z;
  c*=1.-.42*exp(-dot(d*vec2(.8,1.),d*vec2(.8,1.))*.075)*uPl.w;
  gl_FragColor=vec4(sink(c,w,cameraPosition),1.);}` })); g.add(floor);
  // 케이블: 배의 통에서 매설기, 그 뒤 고랑까지 한 줄이다
  const n = (NP + 1) * NR, cg = new BufferGeometry(), cp = new BufferAttribute(new Float32Array(n * 3), 3), cn = new BufferAttribute(new Float32Array(n * 3), 3), cu = new BufferAttribute(new Float32Array(n * 2), 2), ix = [];
  for (let i = 0; i < NP; i++) for (let j = 0; j < NR; j++) { const p = i * NR + j, q = i * NR + (j + 1) % NR; ix.push(p, p + NR, q, q, p + NR, q + NR); }
  cg.setAttribute("position", cp); cg.setAttribute("normal", cn); cg.setAttribute("k", cu); cg.setIndex(ix);
  const cable = new Mesh(cg, new ShaderMaterial({ uniforms: X, side: DoubleSide, vertexShader: "attribute vec2 k;varying vec2 q;varying vec3 w,m;void main(){q=k;m=normalize(mat3(modelMatrix)*normal);vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}",
    fragmentShader: `precision highp float;varying vec2 q;varying vec3 w,m;uniform float uT;${WATER}
void main(){vec3 n=normalize(m);float l=clamp(dot(n,normalize(vec3(.1,.7,.55))),0.,1.);
  float t=fract(q.x/9.),wd=fwidth(q.x)/9.,s=smoothstep(0.,wd+.001,t)*(1.-smoothstep(.17,.17+wd,t));                          // 케이블에 칠한 눈금: 풀려 나가는 속도가 보인다
  vec3 c=mix(vec3(.96,.30,.22),vec3(1.,.93,.82),s)*(.62+.55*l);
  float g=fract(q.x/46.+uT*.55);c+=vec3(1.,.62,.44)*exp(-g*9.)*.55*step(w.y,0.);
  gl_FragColor=vec4(mix(c,sink(c,w,cameraPosition),.55),1.);}` })); cable.frustumCulled = false; g.add(cable);
  const mRep = paint(std(0xf4ecdc, .4, .1)), reps = []; for (let i = 0; i < 9; i++) { const r = put(g, new CapsuleGeometry(.62, 2.3, 6, 18), mRep); r.castShadow = false; reps.push(r); }        // 중계기
  const plough = makePlough(); g.add(plough); const wire = new Mesh(new CylinderGeometry(.07, .07, 1, 6), paint(std(0xe9e4da, .4, .3))); g.add(wire);
  // 앞을 비추는 등불
  const cone = new Mesh(new CylinderGeometry(.35, 4.2, 15, 28, 1, true).rotateZ(Math.PI / 2 - .20).translate(11.4, 4.1, 0), new ShaderMaterial({ transparent: true, depthWrite: false, side: DoubleSide, blending: AdditiveBlending, uniforms: { o: { value: 0 } },
    vertexShader: "varying float x;varying vec3 n,v;void main(){x=(position.x-4.)/15.;vec4 p=modelViewMatrix*vec4(position,1.);n=normalMatrix*normal;v=-p.xyz;gl_Position=projectionMatrix*p;}", fragmentShader: "varying float x;varying vec3 n,v;uniform float o;void main(){float e=pow(abs(dot(normalize(n),normalize(v))),1.6);gl_FragColor=vec4(1.,.86,.66,o*.34*e*pow(clamp(1.-x,0.,1.),1.7));}" })); plough.add(cone);
  // 날이 일으킨 흙먼지, 물속의 부유물
  const cloud = (N, fn, vs, fs) => { const b = new BufferGeometry(), p = new Float32Array(N * 3), q = new Float32Array(N * 3); for (let i = 0; i < N; i++) fn(i, p, q); b.setAttribute("position", new BufferAttribute(p, 3)); b.setAttribute("s", new BufferAttribute(q, 3)); const m = new Points(b, new ShaderMaterial({ uniforms: { ...X, uPx: U.uPx, uO: { value: 0 }, uAt: { value: new Vector3() } }, transparent: true, depthWrite: false, vertexShader: vs, fragmentShader: fs })); m.frustumCulled = false; g.add(m); return m; };
  const silt = cloud(90, (i, p, q) => q.set([rnd(), rnd(), rnd()], i * 3), `attribute vec3 s;uniform float uT,uPx;uniform vec3 uAt;varying float o;void main(){float a=fract(s.x+uT*.11);vec3 p=uAt+vec3(-1.5-a*17.*(.6+s.y),.2+sqrt(a)*3.4*s.z,(s.y-.5)*(2.4+a*8.));o=(1.-a)*smoothstep(0.,.1,a);vec4 q=modelViewMatrix*vec4(p,1.);gl_PointSize=(2.4+a*7.)*uPx*900./-q.z;gl_Position=projectionMatrix*q;}`,
    "varying float o;uniform float uO;void main(){float r=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(.50,.54,.92,uO*o*.20*pow(max(0.,1.-r),1.4));}");
  const snow = cloud(420, (i, p, q) => q.set([rnd(), rnd(), rnd()], i * 3), `attribute vec3 s;uniform float uT,uPx;uniform vec3 uAt;varying float o;void main(){vec3 b=vec3(170.,44.,60.),p=mod(s*b+vec3(uT*.5,-uT*.45,0.)-uAt*vec3(1.,0.,0.),b)-b*vec3(.5,1.,.75)+vec3(uAt.x,0.,0.);o=.25+.75*s.z*s.x;vec4 q=modelViewMatrix*vec4(p,1.);gl_PointSize=min(5.,(.16+s.y*.22)*900./-q.z)*uPx;gl_Position=projectionMatrix*q;}`,
    "varying float o;uniform float uO;void main(){float r=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(.80,.85,1.,uO*o*.5*smoothstep(1.,.2,r));}");

  const pts = Array.from({ length: NP + 1 }, () => new Vector3()), len = new Float32Array(NP + 1), c0 = new Vector3(), c1 = new Vector3(), c2 = new Vector3(), c3 = new Vector3(), T = new Vector3(), N1 = new Vector3(), B = new Vector3(), V = new Vector3(), Y = new Vector3(0, 1, 0), Zx = new Vector3(0, 0, 1);
  const local = (ship, v) => g.worldToLocal(ship.localToWorld(v));
  // k: 매설기가 내려온 정도(0 뱃고물에 매달림, 1 해저), s: 배가 간 거리, s1: 해저에 닿을 때의 거리, thin: 케이블 굵기, open: 물 단면이 열린 정도
  g.userData.update = (ship, k, s, s1, thin, open, time) => {
    g.visible = thin > .01; if (!g.visible) return;
    const u = ship.userData; g.updateMatrixWorld(true);
    const lean = lerp(-.05, .62, smoothstep(k, 0, .16)); u.tail.rotation.z = lean; u.tail.updateMatrixWorld(true);
    const hang = g.worldToLocal(u.tail.localToWorld(V.set(0, 10.8, 0))).clone();
    // 매설기의 자리: 문형 기중기 밑에서 물로, 다시 해저의 정해진 자리로
    const down = smoothstep(k, .12, 1), px = lerp(hang.x, s - 101, Math.pow(smoothstep(k, .22, 1), 1.15)), by = bed(px, 0) + .25, py = lerp(hang.y - 7.6, by, down), on = smoothstep(k, .93, 1);
    plough.position.set(px, py, lerp(hang.z, 0, down)); plough.rotation.set(0, 0, lerp(Math.sin(down * Math.PI) * .10, Math.atan((bed(px + 3, 0) - bed(px - 3, 0)) / 6), on) + Math.sin(time * 1.3) * .012 * (1 - on));
    c0.set(px + 8.4, py + 3.6, plough.position.z); if (k < .3) c0.lerp(V.set(px, py + 6.2, plough.position.z), 1 - smoothstep(k, .14, .3)); T.copy(hang).sub(c0); const L = T.length(); wire.scale.y = L; wire.position.copy(c0).addScaledVector(T, .5); wire.quaternion.setFromUnitVectors(Y, T.normalize());
    // 케이블 점: 갑판 위 → 물속으로 늘어진 곡선 → 매설기 → 고랑
    const dl = u.deckLine, ND = 100, NS = 78, NT = NP - ND - NS; let i = 0;
    for (; i < ND; i++) { const t = (i / (ND - 1)) * (dl.length - 1), j = Math.min(dl.length - 2, Math.floor(t)), f = t - j, q = (a) => dl[clamp(a, 0, dl.length - 1)], cr = (m) => { const [a, b, c, d] = [q(j - 1)[m], q(j)[m], q(j + 1)[m], q(j + 2)[m]]; return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f * f * f); }; local(ship, pts[i].set(cr(0), cr(1), 0)); }
    c0.copy(pts[ND - 1]); c3.set(px + 5.9, py + 6.4, plough.position.z); const drop = c0.y - c3.y; c1.set(c0.x - 1.2 - drop * .16, c0.y - 2 - drop * .42, c0.z); c2.set(c3.x + 2 + drop * .34, c3.y + 1 + drop * .10, c3.z);
    for (let m = 1; m <= NS; m++, i++) { const t = m / NS, q = 1 - t; pts[i].set(0, 0, 0).addScaledVector(c0, q * q * q).addScaledVector(c1, 3 * q * q * t).addScaledVector(c2, 3 * q * t * t).addScaledVector(c3, t * t * t); }
    const end = s1 - 101 - 7, tail = Math.max(0, px - 3.4 - end) * on;
    for (let m = 0; i <= NP; m++, i++) { const t = m / NT, x = px + 4.4 - Math.min(t, .12) / .12 * 9.4 - Math.max(0, t - .12) / .88 * tail; pts[i].set(x, m === 0 ? py + 6 : t < .12 ? lerp(py + 5.6, by - .2, smoothstep(t, .01, .115) * on + (1 - on) * t * .6) : bed(x, 0) + .12, plough.position.z); }
    // 눈금의 기준은 해저에 놓인 자리다
    const flow = (time * 3.2) % 12834; let at0 = 0; for (i = 1; i <= NP; i++) len[i] = len[i - 1] + pts[i].distanceTo(pts[i - 1]); at0 = len[ND + NS - 1] + px;
    for (i = 0; i <= NP; i++) {
      T.copy(pts[Math.min(NP, i + 1)]).sub(pts[Math.max(0, i - 1)]).normalize(); N1.crossVectors(Zx, T).normalize(); B.crossVectors(T, N1);
      const r = .36 * thin; for (let j = 0; j < NR; j++) { const t = j / NR * 6.2832, c = Math.cos(t), d = Math.sin(t), q = i * NR + j; V.set(0, 0, 0).addScaledVector(N1, c).addScaledVector(B, d); cn.setXYZ(q, V.x, V.y, V.z); cp.setXYZ(q, pts[i].x + V.x * r, pts[i].y + V.y * r, pts[i].z + V.z * r); cu.setXY(q, at0 - len[i] + (i < ND + NS ? flow : 0), t); }
    }
    cp.needsUpdate = cn.needsUpdate = cu.needsUpdate = true;
    // 케이블은 멈춰 있을 때도 조금씩 풀린다. 통과 활차는 케이블이 나간 길이만큼 돈다
    const pay = at0 + flow; for (const d of u.drums) d.rotation.y = -pay / 5.05; for (const w of u.wheels) w.rotation.z = pay / 2.05;
    // 중계기: 케이블과 함께 내려간다
    const mid = len[ND + NS]; reps.forEach((r, m) => {
      const laid = m > 5, base = laid ? at0 : pay, from = laid ? mid + 4 : len[ND - 6], v = from + (((base - from) % 31) + 31) % 31 + (laid ? m - 6 : m) * 31;
      r.visible = v < (laid ? len[NP] : mid - 1) && thin > .5; if (!r.visible) return; let j = 1; while (j < NP && len[j] < v) j++;
      const t = (v - len[j - 1]) / Math.max(1e-4, len[j] - len[j - 1]); r.position.lerpVectors(pts[j - 1], pts[j], t); r.quaternion.setFromUnitVectors(Y, T.copy(pts[j]).sub(pts[j - 1]).normalize());
    });
    X.uPl.value.set(px, 0, open, on); X.uEnd.value = end; cone.material.uniforms.o.value = open; cone.visible = floor.visible = silt.visible = snow.visible = open > .01;
    silt.material.uniforms.uAt.value.set(px, by, 0); silt.material.uniforms.uO.value = on * open; snow.material.uniforms.uAt.value.set(px + 30, 0, 0); snow.material.uniforms.uO.value = open;
    plough.traverse((m) => (m.castShadow = k < .4)); g.updateMatrixWorld(true);
  };
  return g;
}
