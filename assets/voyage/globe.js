// 밤의 지구: 도시 불빛, 미국과 중국의 도시를 잇는 선, 대기. 바탕 그림 night.webp 는 R 그 밖의 불빛, G 미국, B 중국, 세 값의 공통 바닥이 육지다
import { Group, Mesh, SphereGeometry, TubeGeometry, Curve, Vector3, Quaternion, ShaderMaterial, TextureLoader, BackSide, AdditiveBlending, BufferAttribute, Points, BufferGeometry } from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { NOISE } from "./kit.js";

const RAD = Math.PI / 180;
export const place = (lat, lon, r = 1) => new Vector3(Math.cos(lat * RAD) * Math.cos(lon * RAD) * r, Math.sin(lat * RAD) * r, -Math.cos(lat * RAD) * Math.sin(lon * RAD) * r);
const X = new Vector3(1, 0, 0), Y = new Vector3(0, 1, 0), qx = new Quaternion();
export const facing = (lat, lon, out) => out.setFromAxisAngle(X, lat * RAD).multiply(qx.setFromAxisAngle(Y, -Math.PI / 2 - lon * RAD));      // 그 지점이 화면 가운데로 온다

const CN = { bj: [39.9, 116.4], sh: [31.2, 121.5], sz: [22.6, 114.1], cd: [30.7, 104.1], wh: [30.6, 114.3] };
const US = { sf: [37.6, -122.2], la: [34.0, -118.2], se: [47.6, -122.3], ny: [40.7, -74.0], ch: [41.9, -87.7], ho: [29.8, -95.4], ph: [33.4, -112.0], dc: [38.9, -77.0] };
const LINKS = [["sh", "sf"], ["sz", "la"], ["bj", "se"], ["sh", "ny"], ["bj", "dc"], ["wh", "ch"], ["cd", "ph"], ["sz", "ho"], ["sh", "la"], ["bj", "sf"]];

class Arc extends Curve {
  constructor(a, b) { super(); this.a = a; this.b = b; this.w = a.angleTo(b); this.h = .05 + .17 * this.w; }
  getPoint(t, o = new Vector3()) { const s = Math.sin(this.w); return o.copy(this.a).multiplyScalar(Math.sin((1 - t) * this.w) / s).addScaledVector(this.b, Math.sin(t * this.w) / s).multiplyScalar(1 + this.h * Math.pow(Math.sin(Math.PI * t), .8)); }
}

export function makeGlobe(U, src, ready) {
  const g = new Group(), u = { uT: U.uT, uMap: { value: null }, uGrow: { value: 0 }, uPx: U.uPx };
  const ball = new Mesh(new SphereGeometry(1, 96, 64), new ShaderMaterial({ uniforms: u,
    vertexShader: "varying vec2 k;varying vec3 n,v;void main(){k=uv;n=normalize(normalMatrix*normal);vec4 e=modelViewMatrix*vec4(position,1.);v=normalize(-e.xyz);gl_Position=projectionMatrix*e;}",
    fragmentShader: `precision highp float;varying vec2 k;varying vec3 n,v;uniform sampler2D uMap;uniform float uT;${NOISE}
void main(){vec3 t=texture2D(uMap,k).rgb;float b=min(t.r,min(t.g,t.b)),land=smoothstep(.035,.115,b);vec3 l=max(t-vec3(min(b,.14)),0.)/.86;
vec3 N=normalize(n);float f=1.-max(dot(N,normalize(v)),0.),lit=clamp(dot(N,normalize(vec3(-.55,.55,.62))),0.,1.);
vec3 c=mix(vec3(.060,.085,.50),vec3(.125,.160,.70),land)*(.55+.75*lit);
float cl=smoothstep(.52,.80,fbm(k*vec2(26.,13.)+vec2(uT*.004,0.)));c=mix(c,vec3(.30,.34,.86)*(.5+.6*lit),cl*.30*smoothstep(.02,.22,1.-k.y)*smoothstep(.02,.22,k.y));
float o=pow(l.r,1.15),a=pow(l.g,.95),z=pow(l.b,.95);
c+=(vec3(1.,.93,.80)*o*.62+mix(vec3(.45,.76,1.),vec3(1.),a*.55)*a*1.25+mix(vec3(1.,.47,.40),vec3(1.,.93,.85),z*.55)*z*1.25)*(1.-cl*.35);
c+=vec3(.42,.47,1.)*pow(f,3.2)*(.35+.95*lit)+vec3(1.,.62,.50)*pow(f,9.)*lit*.55;gl_FragColor=vec4(c,1.);}` }));
  const halo = new Mesh(new SphereGeometry(1.16, 64, 48), new ShaderMaterial({ side: BackSide, transparent: true, depthWrite: false, blending: AdditiveBlending,
    vertexShader: "varying vec3 n,v;void main(){n=normalize(normalMatrix*normal);vec4 e=modelViewMatrix*vec4(position,1.);v=normalize(-e.xyz);gl_Position=projectionMatrix*e;}",
    fragmentShader: "varying vec3 n,v;void main(){float d=max(-dot(normalize(n),normalize(v)),0.);float lit=clamp(dot(normalize(n),normalize(vec3(-.55,.55,.2)))*.6+.55,0.,1.);float a=pow(clamp(d/.507,0.,1.),2.6);gl_FragColor=vec4(mix(vec3(.30,.36,1.),vec3(.78,.76,1.),a*lit)*a*lit*.85,1.);}" }));
  // 도시를 잇는 선
  const tubes = [], ends = [];
  LINKS.forEach(([p, q], i) => {
    const a = place(...CN[p]), b = place(...US[q]), t = new TubeGeometry(new Arc(a, b), 72, .0024, 5), n = t.attributes.position.count;
    t.setAttribute("d", new BufferAttribute(new Float32Array(n).fill(i / LINKS.length), 1)); tubes.push(t); ends.push([a, 0, i], [b, 1, i]);
  });
  const lines = new Mesh(mergeGeometries(tubes), new ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false,
    vertexShader: "attribute float d;varying float t,o;void main(){t=uv.x;o=d;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}",
    fragmentShader: `varying float t,o;uniform float uT,uGrow;void main(){float g=clamp(uGrow*1.7-o*.7,0.,1.);if(t>g)discard;
float dir=mod(floor(o*10.+.5),2.)<.5?t:1.-t;float s=fract(dir-uT*.11-o*3.7),h=exp(-s*9.)+exp(-(1.-s)*60.);
vec3 c=mix(vec3(1.,.52,.45),vec3(.56,.82,1.),smoothstep(.15,.85,t));c=mix(c,vec3(1.,.985,.94),clamp(h*.9+exp(-(g-t)*30.)*step(g,.999),0.,1.));gl_FragColor=vec4(c,.62+.38*min(h,1.));}` }));
  const pg = new BufferGeometry(); pg.setAttribute("position", new BufferAttribute(new Float32Array(ends.flatMap(([p]) => [p.x * 1.004, p.y * 1.004, p.z * 1.004])), 3)); pg.setAttribute("q", new BufferAttribute(new Float32Array(ends.flatMap(([, s, i]) => [s, i / LINKS.length])), 2));
  const dots = new Points(pg, new ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false,
    vertexShader: "attribute vec2 q;varying vec3 c;uniform float uPx,uGrow;void main(){float g=clamp(uGrow*1.7-q.y*.7,0.,1.);c=mix(vec3(1.,.55,.47),vec3(.60,.84,1.),q.x);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);gl_PointSize=uPx*9.*smoothstep(q.x*.9,q.x*.9+.1,g+.001);}",
    fragmentShader: "varying vec3 c;void main(){float r=length(gl_PointCoord-.5)*2.;float a=1.-smoothstep(.55,1.,r);gl_FragColor=vec4(mix(vec3(1.,.985,.94),c,smoothstep(.30,.55,r)),a);}" }));
  halo.renderOrder = 1; ball.renderOrder = 1.5; lines.renderOrder = 2; dots.renderOrder = 3; for (const m of [ball, halo, lines, dots]) m.frustumCulled = false;
  g.add(halo, ball, lines, dots); g.userData.u = u;
  new TextureLoader().load(src, (t) => { t.anisotropy = 8; u.uMap.value = t; g.userData.ok = true; ready?.(); });
  return g;
}
