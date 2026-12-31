// 비공개 사이트 첫 화면의 스크롤 장면(2026-12-30). 해저케이블을 놓는 배가 돌아서 로켓을 쏘고, 우주에 닿으면 2단에서 위성군이 빠져나와 흩어지고, 연결국가를 거쳐 다시 이어지는 미국과 중국의 밤의 지구를 본다. 태평양으로 내려오면 1단이 바닷가의 탑에 돌아와 새 2단을 얹고 다시 오르고, 옆 연구동의 문이 열리며 연구실로 들어간다.
// 고친 뒤 묶는다: npx esbuild assets/voyage/voyage.js --bundle --minify --format=esm --outfile=assets/voyage/voyage.min.js  (three 는 npm i three)
// 장면의 순서와 위치는 아래 KEYS 와 PATH 에서 고친다. p 는 장면의 진행(0~1)이고, 스크롤 길이와의 관계는 SCROLL 에서 정한다.
import {
  WebGLRenderer, Scene, PerspectiveCamera, Vector3, Group, Mesh, BufferGeometry, BufferAttribute, BoxGeometry, CylinderGeometry, SphereGeometry, PlaneGeometry, Vector2,
  MeshStandardMaterial, ShaderMaterial, DirectionalLight, HemisphereLight, Points, Sprite, SpriteMaterial, AdditiveBlending, DoubleSide, BackSide, CatmullRomCurve3, PCFShadowMap, TextureLoader, PointLight, Quaternion, Vector4,
} from "three";

import { rnd, canvasTex, std, box, rod, NOISE, fuse, lerp, clamp, smoothstep, IVORY } from "./kit.js";
import { makePad } from "./pad.js";
import { makeBooster, makeUpper, makeFlame, makeSmoke, makeCloud, BASE, BOOST, SHIP2, CATCH } from "./rocket.js";
import { makeShip, STAND } from "./ship.js";
import { makeLay } from "./lay.js";
import { CUTU, WATER, setInv, setDrop, dress, bakeLand } from "./paint.js";
import { makeGlobe, facing, place } from "./globe.js";
import { makeBoxes } from "./boxes.js";
import { makeFleet } from "./fleet.js";
import { makeGround, makeBase, makeLab, makeRoom, makeGrass, LAB } from "./land.js";

const RAD = Math.PI / 180;

// ---------------------------------------------------------------- 진행표
// 배의 경로(x, z). 카메라는 +z 쪽에서 본다.
const PATH = [[30, -4], [2, 14], [-30, 38], [-55, 72], [-46, 112], [-6, 134], [46, 136], [120, 128], [240, 112]];
const PAD = new Vector3(150, 0, -420);      // 바닷가 발사장
// 장면이 바뀌는 순간. 밤의 지구는 낮의 지평선에서 물러나며 겹쳐 바뀌고, 발사장은 구름으로, 연구실은 열린 문 안에서 화면을 채운 사진으로 이어진다
const CUT = [.572, .706, .934];
// 이름: [[스크롤 진행 p, 값], ...]
const KEYS = {
  dist: [[0, -96], [.05, -74], [.10, -34], [.155, 50], [.182, 100], [.22, 176], [.28, 246], [.33, 272], [.36, 276]],       // 배가 경로를 따라 간 거리
  az: [[0, 2], [.045, 26], [.080, 55], [.108, 40], [.152, 37], [.185, 30], [.23, 14], [.30, 16], [.36, 12], [.46, 6]],             // 배를 보는 방향(도), 올려본 각, 거리
  el: [[0, 29], [.045, 22], [.075, 9.5], [.096, 4.2], [.152, 4.2], [.166, 9], [.186, 24], [.225, 30], [.30, 11], [.345, 5], [.39, -8], [.445, -36], [.55, -39]],
  r: [[0, 132], [.045, 112], [.078, 102], [.108, 121], [.152, 126], [.185, 168], [.225, 170], [.30, 150], [.36, 146], [.42, 112], [.46, 88]],
  aim: [[.03, 0], [.080, 1], [.108, 1], [.152, 1], [.182, 0]],                            // 배의 가운데에서 뱃고물 쪽으로 옮겨 보는 정도
  dive: [[.074, 0], [.104, 1], [.152, 1], [.174, 0]],                                     // 물속을 함께 보려고 시선을 내린 정도
  open: [[.076, 0], [.102, 1], [.151, 1], [.170, 0]],                                     // 물의 단면이 카메라 앞에서 배 옆까지 열린 정도
  plough: [[.040, 0], [.062, .16], [.086, .42], [.114, 1]],                               // 매설기가 해저까지 내려간 정도
  thin: [[.158, 1], [.178, 0]],
  foam: [[0, 1], [.24, 1], [.32, .35], [.36, .12]],
  gear: [[.180, 0], [.228, 1]],                                                           // 케이블 장비가 갑판 아래로 내려간 정도
  lift: [[.205, 0], [.245, 1]],                                                           // 누운 로켓이 올라온 정도
  erect: [[.240, 0], [.262, .10], [.300, .88], [.318, 1]],                                // 로켓이 선 정도
  lean: [[.322, 0], [.345, 1]],                                                           // 세우는 틀이 물러난 정도
  night: [[0, 0], [.385, 0], [.41, .10], [.435, .60], [.46, 1]],
  tau: [[.340, 0], [.358, .62], [.385, 1.7], [.42, 2.9], [.45, 3.8]],                     // 연기의 나이
  high: [[.352, 0], [.370, 6], [.393, 40], [.418, 130], [.445, 330], [.47, 700], [.50, 1200], [.55, 1600]],    // 로켓이 오른 높이
  tilt: [[.395, 0], [.425, -.10], [.452, -.42], [.474, -.86], [.55, -.95]],
  part: [[.452, 0], [.463, 3.2], [.488, 16]],
  bay: [[.476, 0], [.498, 1]],                                                            // 2단 덮개가 벌어진 정도
  eject: [[.488, 0], [.556, 1]],                                                          // 위성이 빠져나온 정도
                                             // 1단과 2단 사이의 거리
  flip: [[.464, 0], [.504, 1.7], [.55, 2.8]],
  fall: [[.464, 0], [.490, 9], [.532, 60], [.572, 110]],
  earth: [[.440, 0], [.465, .8], [.490, 1]],
  cloud: [[.392, 0], [.411, .5], [.433, 0], [.672, 0], [.688, .36], [.702, 1], [.709, 1], [.727, .46], [.748, 0]],
  drop: [[.706, 430], [.722, 300], [.740, 142], [.754, 50], [.766, 14], [.778, 0]],       // 회수 자리까지 남은 높이. 카메라도 1단과 함께 이 높이에서 내려온다
  settle: [[.782, 0], [.796, 1]],                                                         // 팔이 1단을 받침에 내려놓은 정도
  steam: [[.754, 0], [.770, .8], [.786, 2], [.802, 3.4]],
  swing: [[.783, 1], [.813, 0]], hoist: [[.783, 1], [.811, 1], [.831, 0]], away: [[.834, 0], [.849, 1]],       // 새 2단을 돌려 와서 얹고 기중기가 비켜난다
  tau2: [[.844, 0], [.857, .62], [.878, 1.7], [.905, 2.9]],
  high2: [[.851, 0], [.864, 7], [.878, 44], [.892, 140], [.908, 330]],
  link: [[.575, 0], [.612, 1]],                                                           // 미국과 중국을 바로 잇는 선이 그려진 정도
  via: [[.604, 0], [.642, 1]],                                                            // 베트남과 멕시코를 거치는 선이 그려진 정도. 그만큼 바로 잇는 선은 옅어진다
  zoom: [[.53, -.05], [.60, 0], [.636, .03], [.654, .22], [.672, .72], [.690, 1.55], [.706, 2.4]],         // 지구의 크기(로그). 일정한 비율로 커져야 내려가는 속도가 고르다
  toward: [[.622, 0], [.660, 1]],                                                         // 북쪽에서 본 지구에서 태평양 한가운데로
  near: [[.530, 1], [.549, 1], [.575, .42], [.603, 0]],                                 // 낮의 지평선에서 밤의 지구 전체로 물러나는 정도
  enter: [[.852, 0], [.874, .16], [.894, .52], [.914, .81], [.934, 1]],
  door: [[.884, 0], [.915, 1]],                                                           // 연구동 문이 열린 정도
                   // 연구동 안으로 들어간 정도
  room: [[.934, 0], [1, 1]],
  shift: [[0, .17], [.06, .13], [.165, .13], [.225, -.17], [.415, -.17], [.470, .15], [.53, .15], [.60, -.19], [.646, -.19], [.688, -.02], [.712, .05], [.74, .12], [.850, .12], [.885, 0], [1, 0]],     // 박스 반대쪽으로 비켜 두는 정도(화면 너비 기준)
  low: [[0, 1], [.905, 1], [.930, 0], [1, 0]],                                           // 휴대폰에서 장면을 박스 위로 올려 두는 정도
  title: [[0, 1], [.022, .9], [.046, 0]],                                                  // 첫 화면의 이름과 날짜, 휴대폰 링크
};
// 스크롤 길이(화면 높이의 배수)와 장면 진행 p. 마지막 값에 1 을 더한 것이 landing.css 의 .long .voyage 높이다. 박스 하나가 떠 있는 길이가 서로 비슷하게(화면 높이의 1.8~2.4배) 나눈다. 박스가 나오고 떠나는 자리는 boxes.js 의 BOXES 에서 정한다
const SCROLL = [[0, 0], [1.96, .140], [2.55, .178], [3.90, .315], [4.75, .440], [5.35, .500], [6.55, .556], [7.50, .612], [8.10, .646], [9.30, .706], [10.15, .748], [11.60, .880], [13.70, 1]];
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

const warp = monotone(SCROLL.map((e) => e[0] / SCROLL.at(-1)[0]), SCROLL.map((e) => e[1]));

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
    fragmentShader: `precision highp float;varying vec3 w;uniform float uT;uniform vec3 uSun;uniform vec2 uShip,uHead,uDrift;uniform vec4 uFire;${NOISE}${SKY}${WATER}
float hgt(vec2 p){float t=uT;return fbm(p*.055+vec2(t*.05,t*.03))*1.5+fbm(p*.19+vec2(-t*.10,t*.07))*.62+vn(p*.75+vec2(t*.35,-t*.2))*.15+vn(p*1.7-t*.4)*.085+vn(p*3.9+t*.7)*.034;}
void main(){
  if(uOpen>0.&&dot(w,uCut.xyz)<uCut.w)discard;
  vec3 v=cameraPosition-w;float d=length(v);v/=d;vec2 g=w.xz+uDrift,p=vec2(g.x*.9+g.y*.25,g.y*1.25);      // 배가 나아가는 만큼 물결이 뒤로 흐른다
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
    fragmentShader: `precision highp float;varying vec3 k;varying vec3 w;uniform float uT,uWake,uNight,uFoam,uGo;uniform vec2 uCab;${NOISE}${WATER}
void main(){ if(uOpen>0.&&dot(w,uCut.xyz)<uCut.w)discard; // k.x = 뱃머리에서의 거리, k.y = 가로 위치(배의 반폭 단위), k.z = 띠의 반폭
  float a=k.x,x=abs(k.y);vec2 q=vec2(uGo-a,k.y*7.4);float n=fbm(q*.34+vec2(0.,uT*.05)),m=fbm(q*1.25-uT*.12),L=fbm(q*.09);      // 거품은 물에 붙어 있고 배가 앞으로 지나간다
  float st=fbm(vec2(q.x*.16,q.y*1.5+3.));
  float hull=smoothstep(2.,10.,a)*(1.-smoothstep(96.,112.,a));
  float edge=.98+a*.0052;                                             // 옆구리에 붙은 물보라
  float side=exp(-pow((x-edge)*(a<100.?2.6:1.5),2.))*smoothstep(13.,30.,a)*exp(-a*.0085)*1.15;
  float bow=exp(-pow((x-(.10+a*.043))*4.2,2.))*smoothstep(3.,8.,a)*(1.-smoothstep(16.,34.,a))*.95;
  float core=(1.-smoothstep(.45,1.15+a*.0022,x))*smoothstep(94.,104.,a)*exp(-(a-100.)*.0052)*1.25;
  float vee=exp(-pow((x-(1.1+a*.017))*1.5,2.))*smoothstep(30.,80.,a)*exp(-a*.0062)*.34;
  // 뱃머리가 가른 물마루: 양옆으로 벌어지며 뒤로 갈수록 낮아진다
  float c0=x-(.13+a*.050-.00012*a*a),c1=x-(.02+(a-14.)*.044),wob=(st-.5)*.16;
  float crest=exp(-pow((c0+wob)*(6.-min(a,40.)*.075),2.))*smoothstep(1.,6.,a)*exp(-a*.015);
  crest+=exp(-pow((c1+wob)*5.,2.))*smoothstep(15.,24.,a)*exp(-(a-15.)*.022)*.55;
  float slope=(exp(-pow((c0+wob-.20)*4.2,2.))-exp(-pow((c0+wob+.20)*4.2,2.))*.55)*smoothstep(2.,9.,a)*exp(-a*.014);
  float streak=smoothstep(.50,.74,st)*smoothstep(1.75,.95,x)*smoothstep(.62,.95,x+a*.004)*smoothstep(16.,34.,a)*exp(-a*.010)*.62;
  float f=(side+bow+core)*smoothstep(.34,.80,n*.60+m*.55+(side+core)*.10)+vee*smoothstep(.4,.7,n)+crest*smoothstep(.22,.66,n*.5+m*.55+crest*.22)*1.15+streak*(.45+m);
  f+=core*.16*L;
  f*=(1.-smoothstep(uWake*.72,uWake,a))*uFoam;f=clamp(f,0.,.94);
  float wd=fwidth(x)*1.2,lay=(1.-smoothstep(.065,.065+wd,x))*smoothstep(uCab.x,uCab.x+6.,a)*(1.-smoothstep(330.,440.,a))*uCab.y;      // 물 아래로 놓인 케이블
  float glow=exp(-x*3.2)*smoothstep(uCab.x,uCab.x+12.,a)*(1.-smoothstep(300.,430.,a))*uCab.y*.30;
  vec3 c=mix(vec3(.97,.97,1.),vec3(.72,.74,1.),uNight);c=mix(c,vec3(1.,.50,.43),clamp(lay+glow*(1.-f),0.,1.));
  float dk=clamp(-slope,0.,1.)*.55*uFoam,lt=clamp(slope,0.,1.)*.42*uFoam,sh=max(dk,lt);vec3 wv=mix(vec3(.030,.045,.36),vec3(.33,.41,.98),step(dk,lt));      // 물마루의 밝은 면과 뒤쪽 골의 그늘
  float A=max(f*(1.-lay),max(lay*.96,glow));c=mix(wv,c,A/max(A+sh*(1.-A),1e-4));gl_FragColor=vec4(c,(A+sh*(1.-A))*(1.-smoothstep(.78,1.,x*7.4/k.z)));
}`,
  }));
  m.frustumCulled = false; m.renderOrder = 1; return m;
}

// ---------------------------------------------------------------- 하늘, 별, 인공위성, 지구
// 뱃머리에서 튀는 물방울. 배가 나아간 거리로 자리가 정해지므로 물살과 속도가 같다
function makeSpray(U) {
  const N = 520, s = new Float32Array(N * 4); for (let i = 0; i < N; i++) s.set([rnd(), rnd(), rnd(), i % 2 ? 1 : -1], i * 4);
  const g = new BufferGeometry(); g.setAttribute("position", new BufferAttribute(new Float32Array(N * 3), 3)); g.setAttribute("s", new BufferAttribute(s, 4));
  const m = new Points(g, new ShaderMaterial({ uniforms: U, transparent: true, depthWrite: false,
    vertexShader: `attribute vec4 s;uniform float uGo,uPx,uFoam;varying float o;void main(){float f=fract(uGo/17.+s.x),d=f*(9.+s.y*9.),h=(.7+1.9*s.z*s.z)*4.*f*(1.-f);
vec3 p=vec3(46.6-d,.2+h,s.w*(.5+d*(.20+.14*s.y)+s.z*.5));o=smoothstep(0.,.08,f)*(1.-f)*uFoam;vec4 e=modelViewMatrix*vec4(p,1.);gl_PointSize=(.20+.34*s.z+f*.75)*uPx*1300./-e.z;gl_Position=projectionMatrix*e;}`,
    fragmentShader: "varying float o;void main(){float r=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(.96,.97,1.,o*.55*pow(max(0.,1.-r),1.3));}" }));
  m.frustumCulled = false; m.renderOrder = 1.2; return m;
}
function makeSky(U) {
  const m = new Mesh(new SphereGeometry(11000, 32, 24), new ShaderMaterial({ uniforms: U, side: BackSide, depthWrite: false,
    vertexShader: "varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}",
    fragmentShader: `precision highp float;varying vec3 d;uniform float uT,uLand;${NOISE}${SKY}${WATER}
void main(){vec3 n=normalize(d);vec3 c=sky(n.y);
  if(uLand>0.&&n.y>.0){vec2 q=n.xz/(n.y+.14);float a=fbm(q*vec2(.75,1.5)+vec2(uT*.004,2.)),b=fbm(q*vec2(.75,1.5)+vec2(uT*.004-.10,2.22)),k=smoothstep(.50,.78,a)*smoothstep(.0,.07,n.y)*(1.-smoothstep(.34,.62,n.y));      // 발사장 하늘의 옅은 구름
    c=mix(c,mix(vec3(.47,.51,.93),vec3(.90,.89,.98),clamp(.45+(a-b)*3.2,0.,1.)),k*.62*uLand);}
  if(uOpen>0.){float q=dot(n,uCut.xyz),t=(uCut.w-dot(cameraPosition,uCut.xyz))/max(q,1e-3);vec3 p=cameraPosition+n*t;       // 물의 단면. 이 뒤로는 바다 속이다
    if(q>0.&&p.y<0.){float x=dot(p,vec3(-uCut.z,0.,uCut.x)),y=p.y;c=wat(y+n.y*34.);
      float s=x+y*.46,ray=fbm(vec2(s*.050+uT*.03,uT*.05))*.65+vn(vec2(s*.19-uT*.05,3.))*.35;c+=vec3(.16,.23,.42)*smoothstep(.46,.88,ray)*exp(y*.045);     // 수면에서 내려온 빛줄기
      float w=.55+.45*sin(x*.33+uT*.9)*vn(vec2(x*.12,uT*.3))+.25*vn(vec2(x*.9,uT*.8));c+=vec3(.20,.24,.30)*exp(y*1.1/w);c=mix(vec3(.80,.86,1.),c,smoothstep(.0,fwidth(y)*1.2+.10,-y-.03*w));
      gl_FragColor=vec4(c+(h21(gl_FragCoord.xy)-.5)/255.,1.);return;}}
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
export function start({ canvas, stage, root, earth, night, lab, still = null, onReady, onTitle, boxes = [] }) {
  const phone = () => innerWidth / innerHeight < .9, small = Math.min(innerWidth, innerHeight) < 600;
  const renderer = new WebGLRenderer({ canvas, antialias: true, powerPreference: "high-performance", preserveDrawingBuffer: still !== null });
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = PCFShadowMap;
  const scene = new Scene(), cam = new PerspectiveCamera(36, 1, 1, 14000); scene.add(cam);
  const U = { uT: { value: 0 }, uNight: { value: 0 }, uPx: { value: 1 }, uSun: { value: new Vector3(.10, .64, .58).normalize() }, uShip: { value: new Vector2() }, uHead: { value: new Vector2(1, 0) }, uWake: { value: 260 }, uFoam: { value: 1 }, uCab: { value: new Vector2(116, 1) }, uGo: { value: 0 }, uLand: { value: 0 }, uDrift: { value: new Vector2() }, uFire: { value: new Vector4() }, ...CUTU };
  const wet = () => (dirty = true);
  const skyM = makeSky(U), stars = makeStars(U), sea = makeSea(U), wake = makeWake(U), ship = makeShip(), lay = makeLay(U); scene.add(skyM, stars, sea, wake, ship, lay);
  const sun = new DirectionalLight(0xfff4e4, 3.1), amb = new HemisphereLight(0xc9d0ff, 0x3038c0, 1.75), fireL = new PointLight(0xff9a70, 0, 260, 1.6);
  const sm = small ? 1024 : 2048; sun.castShadow = true; sun.shadow.mapSize.set(sm, sm); Object.assign(sun.shadow.camera, { left: -62, right: 62, top: 62, bottom: -62, near: 20, far: 420 }); sun.shadow.bias = -.0006; sun.shadow.normalBias = .05;
  scene.add(sun, sun.target, amb, fireL);
  const fleet = makeFleet(), fb = new Vector3(), fn = new Vector3(0, 1, 0), fq = new Quaternion(); cam.add(fleet); const day = makeEarth(earth, wet), globe = makeGlobe(U, night, wet), room = makeRoom(lab, wet); day.renderOrder = 3.5; cam.add(day, globe); scene.add(room);
  // 발사장, 도시, 로켓. 로켓의 원점은 1단 바닥이다
  const pad = makePad(), base = makeBase(), ground = makeGround(U, SKY), hall = makeLab(room, U, SKY), grass = makeGrass(U); for (const g of [pad, base, hall, grass]) g.position.copy(PAD); base.add(grass); grass.position.set(0, 0, 0);
  const booster = makeBooster(), upper = makeUpper(), fire1 = makeFlame(U), fire2 = makeFlame(U); booster.add(fire1); upper.add(fire2);
  fire1.position.y = -.6; fire2.position.y = -.7; fire2.userData.u.uRad.value = 1.15;
  const at0 = new Vector3(), smoke = makeSmoke(U, at0, new Vector3(-.2, 0, .95)), cloud = makeCloud(U); scene.add(pad, base, ground, hall, booster, upper, smoke, cloud);
  for (const g of [booster, upper]) g.traverse((m) => { if (m.isMesh && !m.userData.u) { m.renderOrder = 1; m.material.transparent = true; } });      // 반투명 순서에 넣어야 지구 사진보다 나중에 그려진다
  ship.userData.bake(renderer); const spray = makeSpray(U); ship.add(spray); bakeLand(renderer, [base, hall, pad], [pad.userData.tower, grass], PAD); dress([pad, base, hall], [booster, upper]);
  const blaze = new Sprite(new SpriteMaterial({ map: canvasTex(128, 128, (x) => { const g = x.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, "rgba(255,244,226,1)"); g.addColorStop(.18, "rgba(255,190,150,.55)"); g.addColorStop(.5, "rgba(255,120,96,.14)"); g.addColorStop(1, "rgba(255,110,100,0)"); x.fillStyle = g; x.fillRect(0, 0, 128, 128); }), transparent: true, depthWrite: false, depthTest: false, blending: AdditiveBlending })); blaze.renderOrder = 4; scene.add(blaze);      // 노즐의 빛 번짐

  const curve = new CatmullRomCurve3(PATH.map(([x, z]) => new Vector3(x, 0, z)), false, "centripetal"); curve.arcLengthDivisions = 1500;
  const LEN = curve.getLength(), t0 = curve.getTangentAt(0), p0 = curve.getPointAt(0);
  // 경로 앞쪽(음수 거리)은 출발 방향의 반대로 곧게 늘인다: 첫 화면에도 항적이 있다
  const at = (s, out) => (s < 0 ? out.copy(t0).multiplyScalar(s).add(p0) : curve.getPointAt(Math.min(s / LEN, 1), out));
  const tan = (s, out) => (s <= 0 ? out.copy(t0) : curve.getTangentAt(Math.min(s / LEN, 1), out));

  lay.position.copy(p0); lay.rotation.y = Math.atan2(-t0.z, t0.x);
  const S1 = K.dist(.114), side = new Vector3();        // 매설기가 해저에 닿을 때 배가 간 거리
  let dpr = 1, W = 0, H = 0, dirty = true, tall = false;
  function size() {
    const r = stage.getBoundingClientRect(); W = r.width; H = r.height; tall = phone();
    renderer.setPixelRatio(dpr); renderer.setSize(W, H, false); U.uPx.value = dpr * (tall ? .9 : 1);
    cam.aspect = W / H;
    // 16:9(휴대폰 9:19.5) 정지 사진을 cover 로 채운 것과 같은 화면이 되게 한다
    const base = tall ? 9 / 19.5 : 16 / 9, f = tall ? 44 : 36;
    cam.fov = cam.aspect > base ? 2 * Math.atan(Math.tan((f * Math.PI) / 360) * (base / cam.aspect)) * (180 / Math.PI) : f;
    cam.updateProjectionMatrix(); cloud.userData.u.uA.value = room.userData.u.uA.value = cam.aspect; cards.measure(W, H, tall); dirty = true;
  }
  dpr = still !== null ? 2 : Math.min(devicePixelRatio || 1, small ? 1.5 : 1.75);

  const a = new Vector3(), b = new Vector3(), n = new Vector3(), far = new Vector3(), up = new Vector3(), eye = new Vector3(), look = new Vector3();
  const pp = new Vector3(), dir = new Vector3(), ax = new Vector3(), nose = new Vector3(), mid = new Vector3(), stand = new Vector3(), dq = new Quaternion(), qa = new Quaternion(), qb = new Quaternion();
  const wp = wake.geometry.attributes.position, wq = wake.geometry.attributes.q;
  function layWake(s) {
    for (let i = 0; i <= WN; i++) {
      const u = i / WN, back = -3 + 460 * u * u * .55 + 460 * u * .45, d = s + 50 - back;     // 뱃머리에서 뒤로
      at(d, a); tan(d, b); const k0 = 1 - smoothstep(back, 92, 210); a.lerp(pp.copy(dir).multiplyScalar(50 - back).add(ship.position), k0); b.lerp(dir, k0).normalize(); const half = 7.4 * (2.1 + Math.max(back, 0) * .034);
      for (let j = 0; j <= WM; j++) { const v = (j / WM) * 2 - 1, k = i * (WM + 1) + j; wp.setXYZ(k, a.x - b.z * v * half, .14, a.z + b.x * v * half); wq.setXYZ(k, back, (v * half) / 7.4, half); }
    }
    wp.needsUpdate = wq.needsUpdate = true;
  }
  const sc = sun.shadow.camera, bounds = (v) => { if (sc.right !== v) { Object.assign(sc, { left: -v, right: v, top: v, bottom: -v }); sc.updateProjectionMatrix(); } };
  let way = 0, last = 0;       // 스크롤하지 않아도 배가 나아간 거리. 물살, 항적, 케이블이 모두 이 값을 따른다
  let castP = -1, lastS = null, warm = false;
  // 박스가 나오는 자리: 장면 안의 사물을 화면 좌표로 옮긴다
  const cards = makeBoxes(boxes), hot = new Vector3(), MEX = place(21, -101), spot = (i, end) => {
    if (i === 0) ship.localToWorld(hot.set(-54, 7, 0)); else if (i === 1) hot.copy(booster.position).addScaledVector(nose.set(0, 1, 0).applyQuaternion(booster.quaternion), 20);
    else if (i === 2 && !end) hot.copy(upper.position).addScaledVector(nose.set(0, 1, 0).applyQuaternion(upper.quaternion), 13); else if (i === 2) globe.getWorldPosition(hot); else if (i === 3) globe.localToWorld(hot.copy(MEX)); else hot.set(PAD.x + LAB.x, LAB.y, PAD.z + LAB.z);
    hot.project(cam); return { x: clamp((hot.x + 1) / 2, -.1, 1.1) * W, y: clamp((1 - hot.y) / 2, -.1, 1.1) * H };
  };
  function draw(p, time) {
    const part = CUT.findIndex((c) => p < c), S = part < 0 ? 3 : part;          // 0 바다와 상승, 1 밤의 지구, 2 발사장과 연구동, 3 연구실
    const sail = S === 0, orbit = S === 1, landed = S === 2;
    const wide = clamp((W / H - .46) / 1.3, 0, 1), nt = sail ? K.night(p) : orbit ? 1 : 0, hi = sail ? K.high(p) : landed ? K.high2(p) : 0, space = sail ? smoothstep(p, .415, .455) : orbit ? 1 : 0;
    U.uT.value = time; U.uNight.value = nt; U.uLand.value = landed ? 1 : 0;
    ship.visible = wake.visible = sail && p < .43; sea.visible = (sail && p < .462) || landed; pad.visible = base.visible = ground.visible = hall.visible = landed;
    skyM.visible = stars.visible = S < 3; lay.visible = sail && p < .178; U.uOpen.value = sail && p > .076 && p < .170 ? 1 : 0; cam.clearViewOffset();

    // 배: 앞뒤 두 점이 경로 위에 놓이게 방향을 정한다
    const s = K.dist(p); at(s, a); at(s + 26, b); at(s - 26, n); const dx = b.x - n.x, dz = b.z - n.z, hl = Math.hypot(dx, dz);
    ship.position.set(a.x, Math.sin(time * .5) * .12, a.z); ship.rotation.set(Math.sin(time * .42) * .004, Math.atan2(-dz, dx), 0, "YXZ");
    ship.rotation.x += clamp((Math.atan2(dz, dx) - Math.atan2(b.z - a.z, b.x - a.x)) * .35, -.045, .045);      // 도는 동안 기울기
    if (sail) U.uShip.value.set(a.x, a.z); else U.uShip.value.set(1e6, 1e6); U.uHead.value.set(dx / hl, dz / hl); dir.set(dx / hl, 0, dz / hl);
    const step = clamp(time - last, 0, .1) * lerp(5.6, 3.2, smoothstep(p, .05, .08)) * (1 - smoothstep(p, .26, .34)); last = time;
    if (ship.visible) {
      way += step; U.uDrift.value.addScaledVector(U.uHead.value, step); U.uGo.value = s + way + 50; spray.visible = p < .076 || p > .17 && p < .33;
      if (s !== lastS) { layWake(s); lastS = s; }
      const q = ship.userData, k = K.gear(p), up1 = K.lift(p), er = K.erect(p), end = K.dist(.178);
      q.gear.position.y = -8.8 * smoothstep(k, .1, 1); q.gear.visible = k < 1; setDrop(8.8 * smoothstep(k, .1, 1));
      U.uFoam.value = K.foam(p); U.uCab.value.set(114 + Math.max(0, s - end), smoothstep(p, .150, .172) * (1 - smoothstep(p, .188, .222)));
      q.table.position.y = -9 * (1 - smoothstep(up1, 0, .8)); q.table.visible = q.frame.visible = up1 > 0; q.frame.position.y = 7.2 - 8.4 * (1 - up1); q.frame.rotation.z = -(1 - er) * Math.PI / 2 - K.lean(p) * .30;
      ship.updateMatrixWorld(); setInv(ship.matrixWorld);
      if (lay.visible) lay.userData.update(ship, K.plough(p), s, S1, K.thin(p), K.open(p), time, way);
      q.tail.rotation.z = lerp(p < .165 ? q.tail.rotation.z : .62, -1.5, smoothstep(k, 0, .7)); q.tail.position.y = 5 - 2.4 * smoothstep(k, .6, 1);
    }

    // 로켓이 서는 자리. 바다에서는 갑판, 육지에서는 받침이다
    if (sail) { stand.copy(STAND); stand.y -= 7.6 * (1 - K.lift(p)); ship.localToWorld(stand); at0.set(stand.x, -3, stand.z); } else { stand.set(PAD.x, BASE, PAD.z); at0.copy(PAD); }
    const D = landed ? K.drop(p) : 0;
    // 카메라
    if (sail) {
      const w = smoothstep(p, .27, .37), dv = K.dive(p); pp.set(lerp(-50 * K.aim(p), -71, dv), lerp(3, -10.5, dv), 0); ship.localToWorld(pp); if (p > .3) pp.y = 3;
      look.copy(pp).lerp(a.set(lerp(stand.x, ship.position.x, .35 * (1 - smoothstep(p, .37, .44))), stand.y + 21 + hi * lerp(.86, 1, smoothstep(hi, 60, 260)), stand.z), w);
      let r = K.r(p); const el = K.el(p) * RAD, az = K.az(p) * RAD;
      if (tall) { r *= lerp(1.72, lerp(1.30, 1.32, w), smoothstep(p, .02, .3)) * lerp(1, 1.16, K.dive(p)); if (w > 0) look.x = lerp(look.x, stand.x + 6, w); }
      eye.set(Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el)).multiplyScalar(r).add(look);
    } else if (landed) {
      const c = smoothstep(p, .731, .777), e = smoothstep(p, .782, .837), up1 = 34 * (1 - Math.exp(-hi / 40)), fall = smoothstep(D, 8, 300);
      eye.set(PAD.x - lerp(lerp(66, 50, c), 60, e), lerp(11, 21, e), PAD.z + lerp(lerp(76, 62, c), 92, e)); look.set(PAD.x + lerp(3, 1, e), lerp(33, 34, e) + D * .84 + up1, PAD.z - 3);
      if (D > 0) { eye.y += D * lerp(.35, 1.10, fall); look.y = lerp(look.y, CATCH + D - 20, fall); eye.x -= 24 * fall; eye.z += 26 * fall; }      // 구름을 벗어나면 1단과 나란히 내려오며 바다와 해안을 내려다본다
      if (tall) eye.sub(look).multiplyScalar(lerp(1.3, 1.12, e)).add(look); eye.y = Math.max(eye.y, 8);
      // 연구동으로 들어간다. 문이 열리고 문턱을 넘으면 안쪽 풍경이 화면을 채운다. 안쪽 풍경은 화면 좌표로 그리므로 연구실 장면과 이어지는 순간 크기가 같다
      const go = K.enter(p), turn = smoothstep(p, .850, .886);
      if (turn > 0) {
        const on = 1 - Math.pow(1 - go, 2.2), z = PAD.z + LAB.z; a.set(PAD.x + LAB.x, LAB.y, z - 60 * go); look.lerp(a, turn);
        eye.set(lerp(eye.x, a.x, on), lerp(eye.y, a.y, on), lerp(eye.z, z - 6.4, go));
      }
    } else if (orbit) {
      const el = K.el(p) * RAD, az = K.az(p) * RAD; eye.set(0, 3000, 0); look.set(-Math.sin(az) * Math.cos(el), -Math.sin(el), -Math.cos(az) * Math.cos(el)).add(eye);
    } else { eye.set(0, 3000, 0); look.set(0, 3000 + 700, -1000); }
    if (sail && p < .445) eye.y = Math.max(eye.y, lerp(5, 3.2, K.dive(p)));          // 물 아래로 내려가지 않는다
    if (U.uOpen.value) {        // 단면은 카메라 바로 앞에서 배의 옆구리까지 물러난다
      side.set(-dir.z, 0, dir.x); if (side.dot(pp.copy(look).sub(eye)) < 0) side.negate(); const c = side.dot(ship.position) - 9.5, e = side.dot(eye);
      U.uCut.value.set(side.x, side.y, side.z, lerp(e + 1, c, K.open(p)));
    }
    cam.up.set(0, 1, 0); cam.position.copy(eye); cam.lookAt(look); cam.updateMatrixWorld(); skyM.position.copy(eye); stars.position.copy(eye);
    const cq = cam.quaternion, sh = K.shift(p), low = tall ? .13 * K.low(p) : .10 * K.title(p);
    if (Math.abs(sh) > .002 || low > .001) cam.setViewOffset(W, H, tall ? 0 : -sh * wide * W, low * H, W, H);         // 휴대폰은 박스가 아래에 놓이므로 장면을 위로 올린다

    if (landed) { const go = K.enter(p), z = PAD.z + LAB.z; if (eye.z > z + 8) a.set(PAD.x + LAB.x, LAB.y, z).project(cam).multiplyScalar(1 - smoothstep(go, .45, .85)); else a.set(0, 0, 0); hall.userData.open(K.door(p), go, a, cam.aspect, .5); }

    // 로켓: 가운데를 기준으로 눕는다
    const lit = sail ? smoothstep(p, .343, .356) : landed ? smoothstep(p, .847, .857) : 0, fly = hi > 0, shake = lit > 0 && hi < 300 ? .02 : 0, T = sail ? K.tilt(p) : 0, back = landed && p < .837;
    booster.visible = sail ? p > .206 && p < .56 : landed; upper.visible = sail ? p > .206 && p < .570 : landed && p > .783; upper.userData.open(sail ? K.bay(p) : 0);
    if (sail) {
      const sep = K.part(p), er = K.erect(p); mid.copy(stand); mid.x += Math.sin(time * 41) * shake; mid.y += 20 + hi; const slide = 15 * smoothstep(p, .462, .492);
      if (p < .352) { booster.quaternion.copy(ship.quaternion).multiply(dq.setFromAxisAngle(ax.set(0, 0, 1), -(1 - er) * Math.PI / 2)); booster.position.copy(stand); nose.set(0, 1, 0).applyQuaternion(booster.quaternion); upper.quaternion.copy(booster.quaternion); upper.position.copy(stand).addScaledVector(nose, BOOST); upper.rotateY(-.5); if (lit > 0) { booster.position.x += Math.sin(time * 41) * shake; } }
      else {
        ax.set(0, 0, 1); if (T < -.02) ax.applyQuaternion(cq); const yaw = ship.rotation.y;
        booster.quaternion.setFromAxisAngle(ax, T); nose.set(0, 1, 0).applyQuaternion(booster.quaternion); upper.quaternion.copy(booster.quaternion); const roll = yaw + smoothstep(p, .39, .47) * 1.5; booster.rotateY(roll); upper.rotateY(roll - .5 + 2.6 * smoothstep(p, .464, .492));
        booster.position.copy(mid).addScaledVector(nose, -20 - sep * .8 - slide); upper.position.copy(mid).addScaledVector(nose, BOOST - 20 + sep * .2 - slide);
        const f = K.fall(p); if (p > .464) { ax.set(0, 0, 1).applyQuaternion(cq); pp.set(-.42, -.62, -.66).applyQuaternion(cq); booster.position.addScaledVector(nose, BOOST / 2); booster.quaternion.premultiply(dq.setFromAxisAngle(ax, K.flip(p))); nose.set(0, 1, 0).applyQuaternion(booster.quaternion); booster.position.addScaledVector(nose, -BOOST / 2).addScaledVector(pp, f); }
      }
    } else if (landed) {
      const lean = smoothstep(D, 2, 90) * .16, off = smoothstep(D, 1, 120) * 17, set = K.settle(p); booster.quaternion.setFromAxisAngle(ax.set(0, 0, 1), lean); booster.rotateY(.35);
      booster.position.set(PAD.x - off + Math.sin(time * 1.1) * .06 * Math.min(D, 1) + Math.sin(time * 41) * shake, lerp(CATCH, BASE, set) + D + hi, PAD.z);
      // 기중기가 새 2단을 돌려 와서 1단 위에 얹는다
      const sw = K.swing(p) * 2.2, up2 = K.hoist(p) * 8.5, aw = K.away(p) * 1.5, R = 10.5, cr = pad.userData.crane; cr.rotation.y = -(sw + aw);
      upper.quaternion.identity(); upper.rotateY(-.15 - sw); upper.position.set(PAD.x + R - R * Math.cos(sw), BASE + BOOST + up2 + hi, PAD.z - R * Math.sin(sw)); if (fly) upper.position.x = booster.position.x;
      const hook = cr.userData.hook, len = pad.userData.top + 2 - (BASE + BOOST + SHIP2 + up2) + K.away(p) * -6; hook.scale.y = Math.max(.5, len); hook.visible = p > .783;
    }
    // 불꽃의 길이와 세기
    const u1 = fire1.userData.u, u2 = fire2.userData.u, thin = smoothstep(hi, 180, 1000), fl = 1 + .05 * Math.sin(time * 37) + .04 * Math.sin(time * 23);
    u1.uP.value = back ? smoothstep(p, .722, .736) * (1 - smoothstep(p, .776, .783)) : sail ? lit * (1 - smoothstep(p, .446, .453)) : lit; u1.uWide.value = back ? 0 : thin; u1.uRad.value = back ? .85 : 1.5;
    u1.uLen.value = Math.min((back ? 34 : 5 + 29 * smoothstep(hi, 0, 20) + 22 * smoothstep(hi, 30, 220) + 14 * thin) * fl, back ? D + 9 : hi + (sail ? 2.6 : 5.5)); fire1.visible = booster.visible && u1.uP.value > .01;
    u2.uP.value = sail ? smoothstep(p, .457, .464) * (1 - smoothstep(p, .474, .484)) : 0; u2.uWide.value = .75; u2.uLen.value = 13 * fl; fire2.visible = u2.uP.value > .01;
    fireL.position.copy(booster.position); fireL.position.y = Math.max(fireL.position.y - 5, 9); fireL.position.z += 4; fireL.intensity = fire1.visible ? u1.uP.value * (back ? 500 : 1500) * fl * (1 - thin) : 0;
    U.uFire.value.set(booster.position.x, Math.max(booster.position.y - 7, 4), booster.position.z, fire1.visible ? u1.uP.value * (back ? .5 * (1 - smoothstep(D, 10, 120)) : 1) * (1 - smoothstep(hi, 60, 420)) : 0);
    blaze.visible = fire1.visible; blaze.position.copy(booster.position).addScaledVector(nose.set(0, 1, 0).applyQuaternion(booster.quaternion), -2.6); blaze.scale.setScalar((back ? 15 : 34) * fl); blaze.material.opacity = u1.uP.value * lerp(.95, .35, thin);
    // 연기
    const us = smoke.userData.u; us.uTau.value = sail ? K.tau(p) : back ? K.steam(p) : K.tau2(p); us.uH.value = hi; us.uAmt.value = sail ? 1 : .30; us.uTrail.value = back ? 0 : 1; smoke.visible = sail ? p > .340 && p < .46 : landed && (back ? p > .754 : p > .844);
    // 회수탑의 팔: 1단을 잡고, 받침에 내려놓고, 벌린다
    if (landed) { const open = (1 - smoothstep(p, .747, .778)) + smoothstep(p, .796, .813); for (const m of pad.userData.arms) { m.rotation.y = m.userData.s * lerp(-.12, .46, open); m.position.y = 36 - (CATCH - BASE) * K.settle(p); } }
    ground.position.set(PAD.x, 4.5, PAD.z); ground.userData.u.uAt.value.set(PAD.x, PAD.z);

    // 빛: 바다와 육지에서는 해, 우주에서는 카메라 왼쪽 위
    const tgt = landed ? pp.set(PAD.x - 16, 22, PAD.z - 26) : pp.copy(ship.position).lerp(a.set(stand.x, 22, stand.z), smoothstep(p, .24, .32)), near = landed ? smoothstep(p, .860, .888) : 0; if (near > 0) tgt.lerp(a.set(PAD.x + LAB.x, 10, PAD.z + LAB.z), near); bounds(landed ? lerp(88, 36, near) : 62);      // 연구동에 다가가면 그림자를 촘촘하게 그린다
    sun.position.copy(tgt).addScaledVector(U.uSun.value, landed ? 190 : 150); sun.target.position.copy(tgt); sun.intensity = lerp(3.1, 3.3, space); amb.intensity = lerp(1.75, 1.7, space);
    if (space > 0) { b.set(-50, 46, 90).applyQuaternion(cq); n.set(0, 0, -20).applyQuaternion(cq); sun.position.lerp(b.add(eye), space); sun.target.position.lerp(n.add(eye), space); }
    const cast = (sail && p < .43) || landed; sun.shadow.autoUpdate = false; if (cast && (p !== castP || dirty)) { sun.shadow.needsUpdate = true; castP = p; } sun.shadow.intensity = cast ? 1 : 0;       // 스크롤이 멈추면 그림자를 다시 그리지 않는다      // 켜고 끄면 셰이더가 두 벌이 되므로 세기만 바꾼다

    // 위성군: 덮개가 벌어진 2단에서 차례로 빠져나와 줄지어 선다. 지구가 물러날 때 멀어져 궤도의 빛점으로 이어진다
    const out = sail || orbit ? K.eject(p) : 0, away = smoothstep(p, .550, .592); fleet.visible = p > .478 && p < .592;
    if (sail && p > .53) { n.copy(upper.position).sub(eye); upper.position.copy(eye).addScaledVector(n, 1 + 16 * smoothstep(p, .535, .572) ** 2); }
    if (fleet.visible) {
      if (sail) { cam.worldToLocal(fb.copy(upper.position)); qb.copy(cq).invert(); fq.copy(qb).multiply(upper.quaternion); fn.set(0, 1, 0).applyQuaternion(fq); }
      fleet.userData.fly({ base: fb, nose: fn, quat: fq, out, far: away, time, half: Math.tan((cam.fov * Math.PI) / 360), aspect: cam.aspect, tall });
    }
    const ek = sail ? K.earth(p) : 0; const dim = 1 - smoothstep(p, .534, .554); day.visible = !!day.userData.ok && ek > .003 && dim > .003;
    if (day.visible) { const Z = 900, h = 2 * Z * Math.tan((cam.fov * Math.PI) / 360), w = Math.max(h * cam.aspect * 1.04, h * .34 * day.userData.aspect), gh = w / day.userData.aspect; day.scale.set(w, gh, 1); day.position.set(tall ? 0 : -sh * wide * h * cam.aspect, -h / 2 + gh / 2 - gh * .8 * (1 - ek) - low * h, -Z);      // 하늘과 달리 지평선은 옆으로 비켜 두지 않는다
      day.material.uniforms.uO.value = Math.min(1, ek * 2.2) * dim; }

    // 밤의 지구와 인공위성
    globe.visible = orbit || sail && p > .53; const Z = 400, half = Z * Math.tan((cam.fov * Math.PI) / 360);
    if (globe.visible) {
      const R = Math.min(half * .84, half * cam.aspect * (tall ? .98 : .60)); const zm = Math.exp(K.zoom(p)); globe.scale.setScalar(R * zm); globe.position.set(0, tall ? half * .10 * (1 - K.toward(p)) : 0, -Z - R * zm); globe.userData.u.uDive.value = smoothstep(p, .648, .704); globe.scale.multiplyScalar((Z + R) / Z);
      const k = smoothstep(p, .54, .648); facing(lerp(48, 57, k), lerp(168, 190, k), qa); facing(13, -170, qb); globe.quaternion.copy(qa).slerp(qb, K.toward(p)); globe.userData.u.uGrow.value = K.link(p); globe.userData.u.uVia.value = K.via(p); globe.userData.u.uSat.value = smoothstep(p, .562, .590) * (1 - .55 * smoothstep(p, .610, .640)); globe.userData.u.uDay.value = smoothstep(p, .628, .664);
      const q = K.near(p); if (q > 0) { const r1 = globe.scale.x, a1 = Math.asin(r1 / -globe.position.z), al = lerp(a1, 58 * RAD, q), be = lerp(a1, Math.atan(-.34 * half / Z), q) - al, d = r1 / Math.sin(al); const t = 2 * q * d * half / Z; globe.position.set(tall ? 0 : -sh * wide * cam.aspect * t, globe.position.y * (1 - q) + d * Math.sin(be) - low * t, -d * Math.cos(be)); }
    }

    const uc = cloud.userData.u; uc.uD.value = K.cloud(p); uc.uY.value = p * 34; uc.uZ.value = sail ? -1 : (p - .60) * 30; cloud.visible = uc.uD.value > .004;
    // 연구실
    const ur = room.userData.u; room.visible = S === 3; ur.uZ.value = lerp(1, 1.07, K.room(p)); ur.uX.value = .5;
    renderer.render(scene, cam); if (!warm) return;      // 뒤 구간을 미리 그리는 동안에는 이름과 박스를 바꾸지 않는다
    onTitle?.(K.title(p));
    nose.set(0, 1, 0).applyQuaternion(upper.quaternion).applyQuaternion(qb.copy(cam.quaternion).invert());
    cards.update(p, spot, { erect: K.erect(p), drop: landed ? K.drop(p) : 430, high: landed ? K.high2(p) : 0, nose: Math.atan2(nose.x, nose.y) / RAD });
  }

  draw.setup = () => { size(); scene.traverse((o) => (o.visible = true)); };
  const loaded = () => day.userData.ok && globe.userData.ok && room.userData.ok;

  if (still !== null) { size(); const go = () => { size(); draw(still, 12); }; go(); const t = setInterval(() => { if (dirty) { dirty = false; go(); } if (loaded()) { go(); clearInterval(t); document.documentElement.dataset.still = "1"; document.documentElement.dataset.calls = renderer.info.render.calls; } }, 60); return; }

  // 스크롤 위치를 부드럽게 따라간다. 멈춰 있을 때는 초당 30장만 그리고, 느린 기기에서는 해상도를 낮춘다.
  const goal = () => clamp(scrollY / Math.max(1, root.offsetHeight - innerHeight), 0, 1);
  let cur = goal(), prev = 0, slow = 0, count = 0, shown = false, run = !document.hidden, odd = 0;
  addEventListener("resize", size); size(); document.fonts?.ready.then(size);
  document.addEventListener("visibilitychange", () => { run = !document.hidden; prev = 0; if (run && warm) requestAnimationFrame(tick); });
  canvas.addEventListener("webglcontextlost", (e) => { e.preventDefault(); run = false; document.body.classList.remove("live"); });
  function tick(ms) {
    if (!run) return;
    requestAnimationFrame(tick);
    const dt = prev ? Math.min((ms - prev) / 1000, .1) : 1 / 60, g = goal(), rest = Math.abs(g - cur) < 1e-5; prev = ms;
    if (rest) { cur = g; if (shown && !dirty && (odd ^= 1)) return; } else cur += (g - cur) * (1 - Math.exp(-dt * 6.5));
    if (!warm) return;
    draw(warp(cur), ms / 1000); dirty = false;
    if (!shown) { shown = true; onReady?.(); }
    if (count++ > 20 && !rest) { slow = slow * .95 + (dt > .024 ? 1 : 0) * .05; if (slow > .6 && dpr > .8) { dpr = Math.max(.75, dpr * .8); slow = 0; count = 0; size(); } }
  }
  // 뒤 장면의 셰이더와 사진을 첫 화면을 바꾸기 전에 준비한다. 스크롤 도중에 준비하면 그 자리에서 끊긴다.
  // 셰이더는 브라우저가 나란히 준비하므로 그동안 화면이 멈추지 않는다
  const rest = (ms) => new Promise((ok) => setTimeout(ok, ms));
  (async () => {
    draw.setup(); await Promise.race([renderer.compileAsync(scene, cam), rest(9000)]);
    for (const q of [.12, .28, .37, .42, .45, .47, .49, .55, .60, .67, .70, .72, .76, .82, .87, .905, .97]) { draw(q, 0); await rest(0); }
    for (let i = 0; i < 40 && !loaded(); i++) await rest(50);
    draw(.87, 0); await rest(0); warm = true; prev = 0; if (run) requestAnimationFrame(tick);
  })();
}
