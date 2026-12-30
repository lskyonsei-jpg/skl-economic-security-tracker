// 강철의 도장: 철판 이음매, 녹물, 물때, 맞닿는 곳의 그늘, 하늘 반사. 사진 파일 없이 셰이더로 그린다
import { Scene, ShaderMaterial, OrthographicCamera, WebGLRenderTarget, HalfFloatType, CustomBlending, MaxEquation, OneFactor, Matrix4, Vector4, Color, LinearFilter } from "three";
import { NOISE } from "./kit.js";

// 물의 단면: xyz 는 카메라에서 배 쪽을 보는 수평 방향, w 는 그 방향으로 잰 단면의 위치. uOpen 이 0 이면 단면이 없다
export const CUTU = { uCut: { value: new Vector4(0, 0, -1, -1e6) }, uOpen: { value: 0 } };
export const WATER = `
uniform vec4 uCut;uniform float uOpen;
vec3 wat(float y){return mix(vec3(.105,.165,.74),vec3(.030,.044,.30),smoothstep(2.,-46.,y));}
float wet(vec3 w,vec3 e){vec3 v=normalize(w-e);float t=(dot(w,uCut.xyz)-uCut.w)/max(dot(v,uCut.xyz),.05);return uOpen*step(w.y,0.)*max(t,0.);}   // 물속을 지나온 길이
vec3 sink(vec3 c,vec3 w,vec3 e){if(uOpen<.5||w.y>0.)return c;return mix(wat(w.y),c*mix(vec3(1.),vec3(.74,.80,1.06),smoothstep(0.,-30.,w.y)),exp(-wet(w,e)*.0095));}`;

const shared = { uInv: { value: new Matrix4() }, uHt: { value: null }, uDrop: { value: 0 } };
export const setInv = (m) => shared.uInv.value.copy(m).invert();
export const setDrop = (v) => (shared.uDrop.value = v);
const X0 = -58, X1 = 56, Z0 = 11;       // 높이 지도가 덮는 범위(배 기준)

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
LOOK.far = LOOK.steel.replace("run*.46", "run*.10");       // 배 밖의 구조물: 높이 지도가 없으므로 그늘은 빼고 녹도 줄인다
export function paint(mat, look = "steel", env = .9) {
  mat.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, shared, CUTU, { uEnv: { value: env } });
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nuniform mat4 uInv;varying vec3 vQ,vS,vW,vG;")
      .replace("#include <project_vertex>", "#include <project_vertex>\nvQ=position;{vec4 q=modelMatrix*vec4(position,1.);vW=q.xyz;vS=(uInv*q).xyz;vG=normalize(mat3(uInv)*mat3(modelMatrix)*normal);}");
    s.fragmentShader = s.fragmentShader.replace("#include <common>", `#include <common>
uniform sampler2D uHt;uniform float uDrop,uEnv;varying vec3 vQ,vS,vW,vG;${NOISE}${WATER}
float aa(float d){return clamp(d/max(fwidth(d),1e-4)+.5,0.,1.);}
float bx(float x,float m,float h){return aa(h-abs(x-m));}
float ln(float x,float p,float w){float d=abs(mod(x+p*.5,p)-p*.5),f=fwidth(x);return clamp((w+f*.5-d)/max(f,1e-4),0.,1.)*min(1.,w*2./max(f,1e-4));}
float shade(vec3 g){ // 위에서 본 높이 지도로 둘레가 얼마나 막혔는지 잰다
  if(vS.y<-1.)return 1.;float o=0.;for(int i=0;i<9;i++){float a=float(i)*2.399,r=i<3?.7:i<6?1.9:4.2;vec2 q=vS.xz+g.xz*r*.85+vec2(cos(a),sin(a))*r;
    vec2 h=textureLod(uHt,vec2((q.x-(${X0}.))/${X1 - X0}.,(q.y+${Z0}.)/${2 * Z0}.),0.).rg;float t=max(h.r,h.g-uDrop)-vS.y-g.y*.12;o+=clamp(t/r,0.,1.)*(i<6?1.:.8);}
  return 1.-o/8.4;}`)
      .replace("#include <color_fragment>", `#include <color_fragment>
{vec3 c=diffuseColor.rgb;float ro=0.;float wall=1.-abs(vG.y);${LOOK[look]}
 float ao=${look === "far" ? "1." : "shade(vG)"};c*=mix(vec3(.20,.20,.34),vec3(1.),pow(clamp(ao,0.,1.),1.35));diffuseColor.rgb=c;dirtR=ro;}`)
      .replace("#include <map_pars_fragment>", "#include <map_pars_fragment>\nfloat dirtR=0.;")
      .replace("#include <roughnessmap_fragment>", "#include <roughnessmap_fragment>\nroughnessFactor=clamp(roughnessFactor+dirtR,.05,1.);")
      .replace("#include <normal_fragment_maps>", `#include <normal_fragment_maps>\n{vec2 q=vec2(vQ.x+vQ.z,vQ.y)*.62;normal=normalize(normal+(vec3(vn(q),vn(q+17.),vn(q+41.))-.5)*.10);}      // 용접한 철판의 옅은 굴곡`)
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
// 발사장, 연구동, 로켓에도 같은 도장을 입힌다. 무늬 사진이 있는 재료는 그대로 둔다
export function dress(groups) {
  const seen = new Set(); for (const g of groups) g.traverse((m) => { for (const q of [].concat(m.material ?? [])) if (q.isMeshStandardMaterial && !q.map && !seen.has(q)) { seen.add(q); paint(q, "far", .4); } });
}
