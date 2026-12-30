// 위성군: 2단의 덮개 안에 납작하게 쌓여 있다가 차례로 빠져나와 태양전지판을 펴고 세 줄로 늘어선 뒤 서로 이어진다. 좌표는 카메라 기준이다
import { Group, InstancedMesh, BoxGeometry, CylinderGeometry, MeshStandardMaterial, Matrix4, Vector3, Quaternion, Euler, Color, BufferAttribute, BufferGeometry, LineSegments, ShaderMaterial, DynamicDrawUsage } from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { rnd, canvasTex, clamp, lerp, smoothstep, IVORY, CORAL } from "./kit.js";

const N = 21, ROWS = [[.80, .30, 150], [.56, .34, 98], [.24, .40, 46]];       // 줄마다 화면에서의 높이, 휘어진 정도, 카메라까지의 거리
export function makeFleet() {
  const g = new Group(), tint = (geo, c) => { const k = new Color(c), n = geo.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) k.toArray(a, i * 3); geo.setAttribute("color", new BufferAttribute(a, 3)); return geo; };
  const part = (w, h, d, x, y, z, c) => tint(new BoxGeometry(w, h, d).translate(x, y, z), c), dish = (x, z) => tint(new CylinderGeometry(.24, .20, .07, 20).translate(x, -.14, z), 0x27307f);
  const bus = mergeGeometries([part(2.1, .17, 1.15, 0, 0, 0, IVORY), part(.16, .2, 1.18, .93, 0, 0, CORAL), part(.16, .2, 1.18, -.93, 0, 0, CORAL), part(.95, .06, .7, .1, .11, .1, 0xcfd3f6), part(.34, .16, .34, -.58, .15, -.2, 0x8d90b8), part(.12, .34, .12, .66, .24, -.34, 0xe8c890), ...[-.66, .62].map((x) => tint(new CylinderGeometry(.27, .16, .10, 24).translate(x, .17, .26), 0xe9dfcc)), dish(-.66, .24), dish(-.1, .24), dish(-.38, -.26), dish(.5, 0)]);
  const wing = mergeGeometries([1, -1].map((s) => new BoxGeometry(3.7, .035, 1.05).translate(s * 2.95, 0, 0)));
  const cell = canvasTex(512, 128, (x, w, h) => { x.fillStyle = "#98a2ee"; x.fillRect(0, 0, w, h); for (let i = 0; i < 16; i++) for (let j = 0; j < 4; j++) { const k = rnd() * 26; x.fillStyle = `rgb(${30 + k},${42 + k},${158 + k})`; x.fillRect(i * 32 + 1.5, j * 32 + 1.5, 29, 29); } });
  const mBus = new MeshStandardMaterial({ vertexColors: true, roughness: .45, metalness: .15, transparent: true }), mWing = new MeshStandardMaterial({ map: cell, roughness: .28, metalness: .3, emissive: 0x16207c, emissiveIntensity: .5, transparent: true });
  const a = new InstancedMesh(bus, mBus, N), b = new InstancedMesh(wing, mWing, N); for (const m of [a, b]) { m.instanceMatrix.setUsage(DynamicDrawUsage); m.frustumCulled = false; m.renderOrder = 3.7; g.add(m); }
  // 이웃한 위성을 잇는 선. 같은 줄의 옆과 다음 줄의 위성을 잇는다
  const pairs = []; for (let i = 0; i < N; i++) { if (i + 3 < N) pairs.push([i, i + 3]); if (i % 3 < 2) pairs.push([i, i + 1]); }
  const lp = new BufferAttribute(new Float32Array(pairs.length * 6), 3), lk = new BufferAttribute(new Float32Array(pairs.length * 4), 2), lg = new BufferGeometry(); lp.setUsage(DynamicDrawUsage); lk.setUsage(DynamicDrawUsage); lg.setAttribute("position", lp); lg.setAttribute("k", lk);
  const lu = { uT: { value: 0 } }, line = new LineSegments(lg, new ShaderMaterial({ uniforms: lu, transparent: true, depthWrite: false,
    vertexShader: "attribute vec2 k;varying vec2 q;void main(){q=k;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}",
    fragmentShader: "varying vec2 q;uniform float uT;void main(){float h=exp(-fract(q.x-uT*.35)*7.);gl_FragColor=vec4(mix(vec3(1.,.50,.43),vec3(1.,.96,.88),h),q.y*(.60+.40*h));}" })); line.frustumCulled = false; line.renderOrder = 3.6; g.add(line);

  const seat = Array.from({ length: N }, (_, i) => { const r = i % 3, c = Math.floor(i / 3); return { r, x: lerp(-.30, 1.06, (c + .5 + (r - 1) * .22) / (N / 3)), e: new Euler(.80 + rnd() * .30, -.45 + rnd() * .4, -.30 + (c / 6) * .5), t: i / N, w: rnd() * 6 }; });
  const P = seat.map(() => new Vector3()), O = new Float32Array(N), m4 = new Matrix4(), s3 = new Vector3(), q0 = new Quaternion(), q1 = new Quaternion(), from = new Vector3(), mid = new Vector3(), to = new Vector3();
  // base, nose, quat: 카메라에서 본 2단의 자리, 앞쪽 방향, 자세. out 은 빠져나온 정도, far 는 멀어진 정도
  g.userData.fly = ({ base, nose, quat, out, far, time, half, aspect, tall }) => {
    lu.uT.value = time;
    seat.forEach((s, i) => {
      const k = N - 1 - i, u = clamp((out - s.t * .58) / .42, 0, 1), f = 1 - Math.pow(1 - u, 2.4), [y, bend, d0] = ROWS[s.r], d = d0 * (tall ? 1.8 : 1) * (1 + far * far * 5), x = s.x + (out - .5) * .05, X = tall ? (x - .38) * 1.45 : x;
      from.copy(nose).multiplyScalar(11.5 + (k / N) * 4.4 + smoothstep(u, 0, .12) * 2).add(base); to.set(X * half * aspect * d, ((tall ? .16 : 0) + y * (tall ? .82 : 1) - bend * (x - .35) * (x - .35)) * half * d + Math.sin(time * .5 + s.w) * .15, -d);
      mid.copy(from).addScaledVector(nose, 17); P[i].copy(from).multiplyScalar((1 - f) * (1 - f)).addScaledVector(mid, 2 * f * (1 - f)).addScaledVector(to, f * f);
      q1.setFromEuler(s.e); q0.copy(quat).slerp(q1, smoothstep(u, .04, .75)); const z = 1 - smoothstep(far, .55, 1), open = smoothstep(u, .22, .62); O[i] = smoothstep(u, .80, 1) * (1 - smoothstep(far, .1, .6));
      a.setMatrixAt(i, m4.compose(P[i], q0, s3.setScalar(z))); b.setMatrixAt(i, m4.compose(P[i], q0, s3.set(Math.max(open, .02) * z, z, z * (open > 0 ? 1 : .02))));
    });
    a.instanceMatrix.needsUpdate = b.instanceMatrix.needsUpdate = true;
    pairs.forEach(([i, j], n) => { const o = Math.min(O[i], O[j]); P[i].toArray(lp.array, n * 6); P[j].toArray(lp.array, n * 6 + 3); lk.array.set([n * .37, o, n * .37 + 1, o], n * 4); }); lp.needsUpdate = lk.needsUpdate = true;
  };
  return g;
}
