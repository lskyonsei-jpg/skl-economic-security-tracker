// 강철의 도장: 철판 이음매, 녹물, 물때, 맞닿는 곳의 그늘, 하늘 반사. 사진 파일 없이 셰이더로 그린다
import { Scene, ShaderMaterial, OrthographicCamera, WebGLRenderTarget, HalfFloatType, CustomBlending, MaxEquation, OneFactor, Matrix4, Vector3, Vector4, Color, LinearFilter } from "three";
import { NOISE } from "./kit.js";

// 물의 단면: xyz 는 카메라에서 배 쪽을 보는 수평 방향, w 는 그 방향으로 잰 단면의 위치. uOpen 이 0 이면 단면이 없다
export const CUTU = { uCut: { value: new Vector4(0, 0, -1, -1e6) }, uOpen: { value: 0 } };
export const WATER = `
uniform vec4 uCut;uniform float uOpen;
vec3 wat(float y){return mix(vec3(.105,.165,.74),vec3(.030,.044,.30),smoothstep(2.,-46.,y));}
float wet(vec3 w,vec3 e){vec3 v=normalize(w-e);float t=(dot(w,uCut.xyz)-uCut.w)/max(dot(v,uCut.xyz),.05);return uOpen*step(w.y,0.)*max(t,0.);}   // 물속을 지나온 길이
vec3 sink(vec3 c,vec3 w,vec3 e){if(uOpen<.5||w.y>0.)return c;return mix(wat(w.y),c*mix(vec3(1.),vec3(.74,.80,1.06),smoothstep(0.,-30.,w.y)),exp(-wet(w,e)*.0095));}`;

const shared = { uInv: { value: new Matrix4() }, uHt: { value: null }, uDrop: { value: 0 }, uHl: { value: null }, uAtL: { value: new Vector3() } };
export const setInv = (m) => shared.uInv.value.copy(m).invert();
export const setDrop = (v) => (shared.uDrop.value = v);
const X0 = -58, X1 = 56, Z0 = 11;       // 높이 지도가 덮는 범위(배 기준)
const L = { x: -128, z: -104, w: 272, d: 160 };      // 발사장의 높이 지도가 덮는 범위(발사장 기준)
export const LANDU = { uHl: shared.uHl, uAtL: shared.uAtL };
// 발사장의 접촉부 그늘: 둘레의 높이로 하늘이 얼마나 가려졌는지 잰다. 지면과 구조물이 함께 쓴다
export const LANDAO = `
float shadeL(vec3 p,vec3 g){float o=0.;for(int i=0;i<10;i++){float a=float(i)*2.399,r=i<3?.9:i<6?2.6:6.5;vec2 q=p.xz+g.xz*r*.9+vec2(cos(a),sin(a))*r,k=(q-vec2(${L.x}.,${L.z}.))/vec2(${L.w}.,${L.d}.);
  if(k.x<0.||k.y<0.||k.x>1.||k.y>1.)continue;o+=clamp((textureLod(uHl,vec2(k.x,1.-k.y),0.).r-p.y-g.y*.15)/r,0.,1.)*(i<3?1.1:i<6?1.:.8);}return 1.-o/9.6;}`;

const LOOK = {
  // 일반 철물: 옅은 얼룩, 이음매, 아래로 흐른 녹물
  steel: `float seam=ln(vQ.y,2.8,.035)*.5*wall+ln(vQ.x+vQ.z,3.4,.03)*.35*wall;
    float run=smoothstep(.60,.92,vn(vec2((vQ.x+vQ.z)*2.1,vQ.y*.16)))*wall;
    c*=1.-seam*.26;c*=.86+.22*fbm(vec2(vQ.x+vQ.z,vQ.y*.6+vQ.z*.4)*.55);c=mix(c,c*vec3(.74,.54,.40),run*.46);ro+=run*.2;`,
  deck: `float st=fbm(vQ.xz*.55)*.7+vn(vQ.xz*3.1)*.3;c*=.80+.34*st;c*=1.-.16*max(ln(vQ.x,6.2,.05),ln(vQ.z+1.7,3.4,.05));
    c=mix(c,vec3(.36,.22,.17),smoothstep(.62,.86,fbm(vQ.xz*vec2(.35,1.1)+9.))*.32);`,
  hull: `float b=3.35+2.5*smoothstep(30.,50.,vQ.x),y=vQ.y;vec3 iv=vec3(.900,.830,.700),rd=vec3(.590,.060,.050),bt=vec3(.250,.022,.030);
    float s=vQ.x-(y-1.)*1.05;float band=(bx(s,9.4,2.0)+bx(s,13.3,.55))*step(1.05,y);
    c=mix(rd,iv,clamp(aa(y-b)+band,0.,1.));c=mix(c,iv,aa(.13-abs(y-.98)));c=mix(bt,c,aa(y-.86));
    float scum=smoothstep(1.9,.1,y-vn(vec2(vQ.x*.8,1.))*1.1);c=mix(c,c*vec3(.60,.60,.66),scum*.5);
    c*=1.-.17*max(ln(y+.2,1.62,.035),ln(vQ.x+floor((y+.2)/1.62)*2.9,7.4,.04));
    float run=smoothstep(.66,.95,vn(vec2(vQ.x*1.5,y*.13+3.)))*smoothstep(.2,3.,y);run=max(run,smoothstep(.75,.98,vn(vec2(vQ.x*.5,7.)))*.5*exp(-abs(y-b)*.9)*step(y,b));
    c=mix(c,vec3(.33,.105,.040),run*.55);c*=.84+.28*fbm(vec2(vQ.x*.16,y*.5));ro+=run*.25+scum*.15;
    float port=1.;{vec2 q=vec2(mod(vQ.x,2.35)-1.17,y-4.42);port=aa(length(q)-.24);port=mix(1.,port,step(1.,vQ.x)*step(vQ.x,29.));}
    vec2 r=abs(vQ.xy-vec2(-20.,2.45))-vec2(2.5,.42);float rec=aa(length(max(r,0.))-.32);
    vec2 r2=abs(vec2(vQ.x-41.4+(3.9-y)*.35,y-4.2))-vec2(.42,.9);float anc=aa(length(max(r2,0.))-.22);
    float hole=port*rec*anc;c=mix(vec3(.018,.022,.075),c,hole);ro=mix(.3,ro,hole);`,
};
// 발사장의 콘크리트와 외장 철판: 골, 이음매, 물때, 땅에 가까운 곳의 흙먼지
const GRIME = `float dust=smoothstep(3.2,.0,vS.y-4.5);c=mix(c,vec3(.60,.53,.45)*.9,dust*.34*(.5+.7*vn(vS.xz*.9+vS.y)));c*=.90+.18*fbm(vec2(vS.x+vS.z,vS.y*.35)*.22);`;
LOOK.far = `float seam=ln(vQ.y,3.1,.03)*.5*wall+ln(vQ.x+vQ.z,4.2,.025)*.35*wall;float run=smoothstep(.62,.95,vn(vec2((vQ.x+vQ.z)*1.7,vQ.y*.12)))*wall;c*=1.-seam*.24;c*=1.-run*.13;ro+=run*.1;${GRIME}`;
LOOK.clad = `float u=abs(vG.x)>abs(vG.z)?vQ.z:vQ.x,e=1.-smoothstep(.15,.6,fwidth(u)*2.);float rib=sin(u*9.)*wall*e;c*=1.+rib*.055;c*=1.-.20*ln(vQ.y,5.4,.03)*wall;float run=smoothstep(.55,.95,vn(vec2(u*1.1,vQ.y*.07)))*wall;c*=1.-run*.15;${GRIME}`;
LOOK.conc = `float u=abs(vG.x)>abs(vG.z)?vQ.z:vQ.x;float jt=max(ln(vQ.y+.4,2.45,.022),ln(u,3.6,.022))*wall;c*=1.-jt*.30;vec2 h=vec2(mod(u,1.8)-.9,mod(vQ.y+.4,1.225)-.61);c*=1.-.16*(1.-smoothstep(.05,.09,length(h)))*wall*(1.-smoothstep(.02,.10,fwidth(u)));
  float st=fbm(vec2(u*.5,vQ.y*.16));c*=.86+.26*st;c*=1.-.18*smoothstep(.60,.95,vn(vec2(u*1.6,vQ.y*.10)))*wall;ro+=.1;${GRIME}`;
LOOK.lat = `c*=.84+.24*vn(vec2(vS.x+vS.z,vS.y)*.6);c=mix(c,c*vec3(.80,.62,.52),smoothstep(.60,.90,fbm(vS.xy*.33+vS.z*.2))*.35);`;
// 로켓: 겉면 무늬(사진)에 하늘이 비치게 하고, 용접한 고리마다 반사를 조금씩 다르게 한다
LOOK.skin = `float id=floor(vQ.y/1.28);c*=.96+.07*h21(vec2(id,3.));ro+=(h21(vec2(id,7.))-.5)*.12;`;
const LAND = ["far", "clad", "conc", "lat"];
export function paint(mat, look = "steel", env = .9) {
  mat.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, shared, CUTU, { uEnv: { value: env } });
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nuniform mat4 uInv;uniform vec3 uAtL;varying vec3 vQ,vS,vW,vG;")
      .replace("#include <project_vertex>", `#include <project_vertex>
vQ=position;{vec4 q=modelMatrix*vec4(position,1.);vW=q.xyz;${LAND.includes(look) ? "vS=vW-uAtL;vG=normalize(mat3(modelMatrix)*normal);" : "vS=(uInv*q).xyz;vG=normalize(mat3(uInv)*mat3(modelMatrix)*normal);"}}`);
    s.fragmentShader = s.fragmentShader.replace("#include <common>", `#include <common>
uniform sampler2D uHt,uHl;uniform vec3 uAtL;uniform float uDrop,uEnv;varying vec3 vQ,vS,vW,vG;${NOISE}${WATER}${LANDAO}
float aa(float d){return clamp(d/max(fwidth(d),1e-4)+.5,0.,1.);}
float bx(float x,float m,float h){return aa(h-abs(x-m));}
float ln(float x,float p,float w){float d=abs(mod(x+p*.5,p)-p*.5),f=fwidth(x);return clamp((w+f*.5-d)/max(f,1e-4),0.,1.)*min(1.,w*2./max(f,1e-4));}
float shade(vec3 g){ // 위에서 본 높이 지도로 둘레가 얼마나 막혔는지 잰다
  if(vS.y<-1.)return 1.;float o=0.;for(int i=0;i<9;i++){float a=float(i)*2.399,r=i<3?.7:i<6?1.9:4.2;vec2 q=vS.xz+g.xz*r*.85+vec2(cos(a),sin(a))*r;
    vec2 h=textureLod(uHt,vec2((q.x-(${X0}.))/${X1 - X0}.,(q.y+${Z0}.)/${2 * Z0}.),0.).rg;float t=max(h.r,h.g-uDrop)-vS.y-g.y*.12;o+=clamp(t/r,0.,1.)*(i<6?1.:.8);}
  return 1.-o/8.4;}`)
      .replace("#include <color_fragment>", `#include <color_fragment>
{vec3 c=diffuseColor.rgb;float ro=0.;float wall=1.-abs(vG.y);${LOOK[look]}
 float ao=${look === "skin" || look === "lat" ? "1." : LAND.includes(look) ? "shadeL(vS,vG)" : "shade(vG)"};c*=mix(vec3(.20,.20,.34),vec3(1.),pow(clamp(ao,0.,1.),1.35));diffuseColor.rgb=c;dirtR=ro;}`)
      .replace("#include <map_pars_fragment>", "#include <map_pars_fragment>\nfloat dirtR=0.;")
      .replace("#include <roughnessmap_fragment>", "#include <roughnessmap_fragment>\nroughnessFactor=clamp(roughnessFactor+dirtR,.05,1.);")
      .replace("#include <normal_fragment_maps>", look === "lat" ? "" : `#include <normal_fragment_maps>\n{vec2 q=vec2(vQ.x+vQ.z,vQ.y)*.62;normal=normalize(normal+(vec3(vn(q),vn(q+17.),vn(q+41.))-.5)*.10);}      // 용접한 철판의 옅은 굴곡`)
      .replace("#include <lights_fragment_end>", `#include <lights_fragment_end>
{vec3 v=normalize(vViewPosition),r=(vec4(reflect(-v,normal),0.)*viewMatrix).xyz;float ro=roughnessFactor,w=.03+ro*.5;                   // 하늘과 바다가 비친 빛
 vec3 k=mix(vec3(.62,.70,1.35),vec3(.16,.22,.85),smoothstep(0.,.6,r.y));k=mix(vec3(.03,.04,.36),k,smoothstep(-w,w,r.y));k+=vec3(5.,4.4,3.6)*pow(max(dot(r,vec3(.115,.736,.667)),0.),mix(220.,6.,sqrt(ro)))*(1.-ro);
 vec3 f0=mix(vec3(.04),diffuseColor.rgb,metalnessFactor);reflectedLight.indirectSpecular+=k*(f0+(1.-f0)*pow(1.-max(dot(v,normal),0.),5.)*(1.-ro))*uEnv;}`)
      .replace("#include <colorspace_fragment>", "#include <colorspace_fragment>\nif(uOpen>0.)gl_FragColor.rgb=sink(gl_FragColor.rgb,vW,cameraPosition);");
  };
  mat.customProgramCacheKey = () => "paint-" + look; return mat;
}

// 처음 한 번: 배를 위에서 본 높이 지도
export function bake(renderer, ship, moving, hidden) {
  const home = ship.parent, was = [ship.position.clone(), ship.quaternion.clone()], t = new WebGLRenderTarget(1140, 220, { type: HalfFloatType, minFilter: LinearFilter, magFilter: LinearFilter });
  const top = new Scene(), cam = new OrthographicCamera(X0, X1, Z0, -Z0, 1, 100); cam.position.y = 60; cam.up.set(0, 0, -1); cam.lookAt(0, 0, 0);
  ship.position.set(0, 0, 0); ship.quaternion.identity(); top.add(ship);
  const mat = new ShaderMaterial({ uniforms: { k: { value: 0 } }, side: 2, depthTest: false, depthWrite: false, transparent: true, blending: CustomBlending, blendEquation: MaxEquation, blendSrc: OneFactor, blendDst: OneFactor,
    vertexShader: "varying float y;void main(){vec4 q=modelMatrix*vec4(position,1.);y=q.y;gl_Position=projectionMatrix*viewMatrix*q;}", fragmentShader: "varying float y;uniform float k;void main(){gl_FragColor=vec4(y*(1.-k),y*k,0.,1.);}" }); top.overrideMaterial = mat;
  const parts = ship.children.map((c) => [c, c.visible]), auto = renderer.autoClear, old = renderer.getClearColor(new Color()), sh = renderer.shadowMap.autoUpdate; renderer.shadowMap.autoUpdate = false; renderer.setClearColor(0, 1); renderer.setRenderTarget(t); renderer.clear(); renderer.autoClear = false;
  for (const c of hidden) c.visible = false;
  for (const c of moving) c.visible = false; renderer.render(top, cam);
  for (const [c] of parts) c.visible = moving.includes(c); mat.uniforms.k.value = 1; renderer.render(top, cam);
  for (const [c, v] of parts) c.visible = v; renderer.setRenderTarget(null); renderer.autoClear = auto; renderer.setClearColor(old); renderer.shadowMap.autoUpdate = sh;
  ship.position.copy(was[0]); ship.quaternion.copy(was[1]); home.add(ship); shared.uHt.value = t.texture;
}
// 처음 한 번: 발사장을 위에서 본 높이 지도. 탑과 풀은 뺀다
export function bakeLand(renderer, groups, hidden, at) {
  const t = new WebGLRenderTarget(1088, 640, { type: HalfFloatType, minFilter: LinearFilter, magFilter: LinearFilter }), top = new Scene(), cam = new OrthographicCamera(L.x, L.x + L.w, -L.z, -L.z - L.d, 1, 200);
  cam.position.y = 120; cam.up.set(0, 0, -1); cam.lookAt(0, 0, 0); top.overrideMaterial = new ShaderMaterial({ side: 2, vertexShader: "varying float y;void main(){vec4 q=modelMatrix*vec4(position,1.);y=q.y;gl_Position=projectionMatrix*viewMatrix*q;}", fragmentShader: "varying float y;void main(){gl_FragColor=vec4(y,0.,0.,1.);}" });
  const homes = groups.map((g) => [g, g.parent, g.position.clone()]), was = hidden.map((h) => h.visible), sh = renderer.shadowMap.autoUpdate, old = renderer.getClearColor(new Color()); for (const g of groups) { g.position.set(0, 0, 0); top.add(g); } for (const h of hidden) h.visible = false;
  renderer.shadowMap.autoUpdate = false; renderer.setClearColor(0, 1); renderer.setRenderTarget(t); renderer.clear(); renderer.render(top, cam); renderer.setRenderTarget(null); renderer.setClearColor(old); renderer.shadowMap.autoUpdate = sh;
  homes.forEach(([g, p, v]) => { g.position.copy(v); p.add(g); }); hidden.forEach((h, i) => (h.visible = was[i])); shared.uHl.value = t.texture; shared.uAtL.value.copy(at);
}
// 재료마다 userData.look 에 적은 도장을 입힌다. 로켓은 무늬 사진 위에 반사만 더한다
export function dress(land, rockets) {
  const seen = new Set(), each = (gs, f) => { for (const g of gs) g.traverse((m) => { for (const q of [].concat(m.material ?? [])) if (q.isMeshStandardMaterial && !seen.has(q)) { seen.add(q); f(q); } }); };
  each(land, (q) => q.map || paint(q, q.userData.look || "far", q.userData.env ?? .4)); each(rockets, (q) => paint(q, "skin", q.map ? .75 : .5));
}
