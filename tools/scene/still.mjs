// node still.mjs <가로>x<세로> <위치,위치,...> [배율]  장면의 정지 화면을 shots/ 에 PNG 로 저장한다. 위치는 0(처음)~1(끝)
import fs from "node:fs"; import path from "node:path";
import { stills, SHOTS } from "./common.mjs";
const [size = "1600x900", at = "0", scale = "1"] = process.argv.slice(2), [w, h] = size.split("x").map(Number);
fs.mkdirSync(SHOTS, { recursive: true });
await stills(w, h, +scale, at.split(","), (v, png) => { const f = path.join(SHOTS, `s_${w}_${v}.png`); fs.writeFileSync(f, png); console.log(f); });
