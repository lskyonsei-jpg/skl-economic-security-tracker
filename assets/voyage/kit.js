// 첫 화면 장면의 공용 도구: 난수, 재료, 상자와 막대, 잡음 함수, 메시 합치기
import { Mesh, BoxGeometry, CylinderGeometry, CanvasTexture, SRGBColorSpace, MeshStandardMaterial, MathUtils, Matrix4 } from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
export const { lerp, clamp, smoothstep } = MathUtils;
export const IVORY = 0xf6ecd9, CORAL = 0xf25f4c;

let seed = 7; export const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
export function canvasTex(w, h, draw) {
  const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h);
  const t = new CanvasTexture(c); t.colorSpace = SRGBColorSpace; t.anisotropy = 8; return t;
}
export const std = (color, rough = .7, metal = 0, extra = {}) => new MeshStandardMaterial({ color, roughness: rough, metalness: metal, ...extra });
export function box(parent, mat, w, h, d, x, y, z, ry = 0) {
  const m = new Mesh(new BoxGeometry(w, h, d), mat); m.position.set(x, y, z); m.rotation.y = ry; m.castShadow = m.receiveShadow = true; parent.add(m); return m;
}
export function rod(parent, mat, r, len, x, y, z, rx = 0, rz = 0) {
  const m = new Mesh(new CylinderGeometry(r, r, len, 8), mat); m.position.set(x, y, z); m.rotation.set(rx, 0, rz); m.castShadow = true; parent.add(m); return m;
}

export const NOISE = `
float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*vn(p);p=mat2(1.6,1.2,-1.2,1.6)*p;a*=.5;}return s;}`;

// 재료가 같은 메시를 하나로 합친다. 그리기 명령이 수백 개에서 수십 개로 준다. keep 에 든 자식은 따로 움직이므로 남긴다
export function fuse(group, keep = []) {
  group.updateMatrixWorld(true); const inv = new Matrix4().copy(group.matrixWorld).invert(), sets = new Map(), drop = [];
  (function walk(o) {
    for (const c of o.children) { if (keep.includes(c)) continue; walk(c); }
    if (!o.isMesh || o.isInstancedMesh || Array.isArray(o.material)) return;
    const k = o.material.uuid + Object.keys(o.geometry.attributes).sort() + !!o.geometry.index + o.castShadow;
    if (!sets.has(k)) sets.set(k, []); sets.get(k).push(o);
  })(group);
  for (const list of sets.values()) {
    if (list.length < 2) continue;
    const geo = mergeGeometries(list.map((o) => o.geometry.clone().applyMatrix4(new Matrix4().multiplyMatrices(inv, o.matrixWorld))));
    const m = new Mesh(geo, list[0].material); m.castShadow = list[0].castShadow; m.receiveShadow = list.some((o) => o.receiveShadow); drop.push(...list); group.add(m);
  }
  for (const o of drop) o.removeFromParent();
  return group;
}
