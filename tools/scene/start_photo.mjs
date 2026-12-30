// node start_photo.mjs  첫 화면의 정지 사진을 두 배 크기 PNG 로 shots/ 에 뽑는다. 이어서 python start_photo.py 가 assets/voyage/start.webp, start_m.webp 를 만든다
import fs from "node:fs"; import path from "node:path";
import { stills, SHOTS } from "./common.mjs";
fs.mkdirSync(SHOTS, { recursive: true });
for (const [name, w, h, k] of [["start", 1920, 1080, 2], ["start_m", 390, 844, 4]]) await stills(w, h, k, [0], (_, png) => { fs.writeFileSync(path.join(SHOTS, name + ".png"), png); console.log(name + ".png"); });
