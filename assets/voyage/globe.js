// 밤의 지구: 도시 불빛, 미국과 중국의 도시를 바로 잇는 선과 연결국가(베트남, 멕시코)를 거치는 선, 대기. 바탕 그림 night.webp 는 R 그 밖의 불빛, G 미국, B 중국, 세 값의 공통 바닥이 육지다
import { Group, Mesh, SphereGeometry, TubeGeometry, Curve, Vector3, Quaternion, ShaderMaterial, TextureLoader, BackSide, AdditiveBlending, BufferAttribute, Points, BufferGeometry } from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { NOISE } from "./kit.js";

const RAD = Math.PI / 180;
export const place = (lat, lon, r = 1) => new Vector3(Math.cos(lat * RAD) * Math.cos(lon * RAD) * r, Math.sin(lat * RAD) * r, -Math.cos(lat * RAD) * Math.sin(lon * RAD) * r);
const X = new Vector3(1, 0, 0), Y = new Vector3(0, 1, 0), qx = new Quaternion();
export const facing = (lat, lon, out) => out.setFromAxisAngle(X, lat * RAD).multiply(qx.setFromAxisAngle(Y, -Math.PI / 2 - lon * RAD));      // 그 지점이 화면 가운데로 온다

const CN = { bj: [39.9, 116.4], sh: [31.2, 121.5], sz: [22.6, 114.1], cd: [30.7, 104.1], wh: [30.6, 114.3] };
const US = { sf: [37.6, -122.2], la: [34.0, -118.2], se: [47.6, -122.3], ny: [40.7, -74.0], ch: [41.9, -87.7], ho: [29.8, -95.4], ph: [33.4, -112.0], dc: [38.9, -77.0] };
const MID = { hn: [21.0, 105.8], hc: [10.8, 106.7], mt: [25.7, -100.3], mx: [19.4, -99.1] };
const LINKS = [["sh", "sf"], ["sz", "la"], ["bj", "se"], ["sh", "ny"], ["bj", "dc"], ["wh", "ch"], ["cd", "ph"], ["sz", "ho"], ["sh", "la"], ["bj", "sf"]];
const VIA = [["sz", "hn"], ["sh", "hc"], ["hn", "sf"], ["hc", "la"], ["sh", "mt"], ["sz", "mx"], ["mt", "ho"], ["mx", "ny"]];      // 앞의 끝에서 뒤의 끝으로

class Arc extends Curve {
  constructor(a, b) { super(); this.a = a; this.b = b; this.w = a.angleTo(b); this.h = .05 + .17 * this.w; }
  getPoint(t, o = new Vector3()) { const s = Math.sin(this.w); return o.copy(this.a).multiplyScalar(Math.sin((1 - t) * this.w) / s).addScaledVector(this.b, Math.sin(t * this.w) / s).multiplyScalar(1 + this.h * Math.pow(Math.sin(Math.PI * t), .8)); }
}

export function makeGlobe(U, src, ready) {
  const g = new Group(), u = { uT: U.uT, uMap: { value: null }, uGrow: { value: 0 }, uVia: { value: 0 }, uSat: { value: 0 }, uDay: { value: 0 }, uDive: { value: 0 }, uPx: U.uPx };
  const ball = new Mesh(new SphereGeometry(1, 96, 64), new ShaderMaterial({ uniforms: u,
    vertexShader: "varying vec2 k;varying vec3 n,v;void main(){k=uv;n=normalize(normalMatrix*normal);vec4 e=modelViewMatrix*vec4(position,1.);v=normalize(-e.xyz);gl_Position=projectionMatrix*e;}",
    fragmentShader: `precision highp float;varying vec2 k;varying vec3 n,v;uniform sampler2D uMap;uniform float uT,uDay,uDive;${NOISE}
void main(){vec3 t=texture2D(uMap,k).rgb;float b=min(t.r,min(t.g,t.b)),land=smoothstep(.035,.115,b);vec3 l=max(t-vec3(min(b,.14)),0.)/.86;
vec3 N=normalize(n);float f=1.-max(dot(N,normalize(v)),0.),lit=clamp(dot(N,normalize(vec3(-.55,.55,.62))),0.,1.);
vec3 c=mix(vec3(.060,.085,.50),vec3(.125,.160,.70),land)*(.55+.75*lit);
float cl=smoothstep(.52,.80,fbm(k*vec2(26.,13.)+vec2(uT*.004,0.)));c=mix(c,vec3(.30,.34,.86)*(.5+.6*lit),cl*.30*smoothstep(.02,.22,1.-k.y)*smoothstep(.02,.22,k.y));
// 낮의 태평양: 바다는 밝은 울트라마린, 육지는 아이보리, 해안은 얕은 물빛으로 밝혀 대륙의 윤곽이 드러난다
float sh=smoothstep(.55,1.,lit);vec3 dy=mix(mix(vec3(.075,.12,.66),vec3(.19,.27,.95),sh),mix(vec3(.80,.72,.66),vec3(1.,.95,.86),sh)*(.86+.22*fbm(k*vec2(120.,60.))),land);vec2 kc=k*vec2(34.,19.)+fbm(k*vec2(60.,30.))*1.4+vec2(uT*.004,3.);float cv=fbm(kc);
if(uDive>0.){vec2 z=k*vec2(420.,210.);float w=fbm(z),h=fbm(z*2.3+w*1.6+9.);cv+=uDive*((w-.5)*.30+(h-.5)*.22+.05);}      // 다가갈수록 구름의 결이 드러난다
dy=mix(dy,vec3(.97,.97,1.),smoothstep(.56,mix(.84,.76,uDive),cv)*mix(.62,.86,uDive));
c=mix(c,dy*(.80+.34*lit),uDay);cl=max(cl,uDay);float o=pow(l.r,1.15),a=pow(l.g,.95),z=pow(l.b,.95);
c+=(vec3(1.,.93,.80)*o*.62+mix(vec3(.45,.76,1.),vec3(1.),a*.55)*a*1.25+mix(vec3(1.,.47,.40),vec3(1.,.93,.85),z*.55)*z*1.25)*(1.-cl*.35)*(1.-uDay*.9);
c+=vec3(.42,.47,1.)*pow(f,3.2)*(.35+.95*lit)+vec3(1.,.62,.50)*pow(f,9.)*lit*.55;gl_FragColor=vec4(c,1.);}` }));
  const halo = new Mesh(new SphereGeometry(1.16, 64, 48), new ShaderMaterial({ side: BackSide, transparent: true, depthWrite: false, blending: AdditiveBlending,
    vertexShader: "varying vec3 n,v;void main(){n=normalize(normalMatrix*normal);vec4 e=modelViewMatrix*vec4(position,1.);v=normalize(-e.xyz);gl_Position=projectionMatrix*e;}",
    fragmentShader: "varying vec3 n,v;void main(){float d=max(-dot(normalize(n),normalize(v)),0.);float lit=clamp(dot(normalize(n),normalize(vec3(-.55,.55,.2)))*.6+.55,0.,1.);float a=pow(clamp(d/.507,0.,1.),2.6);gl_FragColor=vec4(mix(vec3(.30,.36,1.),vec3(.78,.76,1.),a*lit)*a*lit*.85,1.);}" }));
  // 도시를 잇는 선. k 는 (차례, 거치는 선인가, 앞 끝의 색, 뒤 끝의 색)이고 색은 0 중국, 1 미국, 2 연결국가다
  const tubes = [], ends = [], find = (n) => (CN[n] ? [CN[n], 0] : US[n] ? [US[n], 1] : [MID[n], 2]);
  [LINKS, VIA].forEach((list, via) => list.forEach(([p, q], i) => {
    const [a0, ca] = find(p), [b0, cb] = find(q), a = place(...a0), b = place(...b0), o = via ? (ca === 0 ? i % 3 * .1 : .45 + i % 3 * .15) : i / list.length;
    const t = new TubeGeometry(new Arc(a, b), 72, via ? .0034 : .0024, 5), n = t.attributes.position.count, k = new Float32Array(n * 4); for (let j = 0; j < n; j++) k.set([o, via, ca, cb], j * 4);
    t.setAttribute("k", new BufferAttribute(k, 4)); tubes.push(t); ends.push([a, 0, o, via, ca], [b, 1, o, via, cb]);
  }));
  const tone = "vec3 tone(float c){return c<.5?vec3(1.,.52,.45):c<1.5?vec3(.56,.82,1.):vec3(1.,.93,.80);}";
  const lines = new Mesh(mergeGeometries(tubes), new ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false,
    vertexShader: `attribute vec4 k;varying float t;varying vec2 o;varying vec3 a,b;${tone}void main(){t=uv.x;o=k.xy;a=tone(k.z);b=tone(k.w);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader: `varying float t;varying vec2 o;varying vec3 a,b;uniform float uT,uGrow,uVia;void main(){float g=clamp((o.y>.5?uVia:uGrow)*1.7-o.x*.7,0.,1.);if(t>g)discard;
float dir=o.y>.5||mod(floor(o.x*10.+.5),2.)<.5?t:1.-t;float s=fract(dir-uT*.11-o.x*3.7),h=exp(-s*9.)+exp(-(1.-s)*60.);
vec3 c=mix(a,b,smoothstep(.15,.85,t));c=mix(c,vec3(1.,.985,.94),clamp(h*.9+exp(-(g-t)*30.)*step(g,.999),0.,1.));gl_FragColor=vec4(c,(.62+.38*min(h,1.))*(o.y>.5?1.:mix(1.,.26,uVia)));}` }));
  const pg = new BufferGeometry(); pg.setAttribute("position", new BufferAttribute(new Float32Array(ends.flatMap(([p]) => [p.x * 1.004, p.y * 1.004, p.z * 1.004])), 3)); pg.setAttribute("q", new BufferAttribute(new Float32Array(ends.flatMap((e) => e.slice(1))), 4));
  const dots = new Points(pg, new ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false,
    vertexShader: `attribute vec4 q;varying vec3 c;uniform float uPx,uGrow,uVia;${tone}void main(){float g=clamp((q.z>.5?uVia:uGrow)*1.7-q.y*.7,0.,1.);c=tone(q.w);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);gl_PointSize=uPx*(q.w>1.5?15.:9.)*smoothstep(q.x*.9,q.x*.9+.1,g+.001);}`,
    fragmentShader: "varying vec3 c;void main(){float r=length(gl_PointCoord-.5)*2.;float a=1.-smoothstep(.55,1.,r);gl_FragColor=vec4(mix(vec3(1.,.985,.94),c,smoothstep(.30,.55,r)),a);}" }));
  // 지구를 도는 위성군: 세 궤도에 고르게 놓인 빛점. 로켓에서 흩어진 위성이 이어진 것이다
  const NS = 54, sg = new BufferGeometry(); sg.setAttribute("position", new BufferAttribute(new Float32Array(NS * 3), 3)); sg.setAttribute("w", new BufferAttribute(new Float32Array(Array.from({ length: NS }, (_, i) => [i % 3, Math.floor(i / 3) / (NS / 3)]).flat()), 2));
  const swarm = new Points(sg, new ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false,
    vertexShader: "attribute vec2 w;uniform float uT,uPx,uSat;varying float o;void main(){float a=6.2832*w.y+uT*.035+w.x*.4,i=.92+w.x*.16,m=w.x*2.094;vec3 p=vec3(cos(a),sin(a)*sin(i),sin(a)*cos(i));p.xz=mat2(cos(m),sin(m),-sin(m),cos(m))*p.xz;gl_Position=projectionMatrix*modelViewMatrix*vec4(p*1.09,1.);gl_PointSize=uPx*11.;o=uSat;}",
    fragmentShader: "varying float o;void main(){float r=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(1.,.96,.88,o*(smoothstep(.45,.25,r)+.35*smoothstep(1.,.2,r)));}" }));
  halo.renderOrder = 1; ball.renderOrder = 1.5; lines.renderOrder = 2; dots.renderOrder = 3; swarm.renderOrder = 2.5; for (const m of [ball, halo, lines, dots, swarm]) m.frustumCulled = false;
  g.add(halo, ball, lines, dots, swarm); g.userData.u = u;
  new TextureLoader().load(src, (t) => { t.anisotropy = 8; u.uMap.value = t; g.userData.ok = true; ready?.(); });
  return g;
}
