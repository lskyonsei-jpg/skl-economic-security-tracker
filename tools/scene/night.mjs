// node night.mjs  밤의 지구 사진의 재료(육지 경계 land.json, 도시 cities.json)를 shots/ 에 쓴다. 이어서 python night.py 가 night.webp, night_m.webp 를 만든다
// 육지: Natural Earth(world-atlas), 도시 인구: GeoNames(all-the-cities)
import fs from "node:fs"; import { createRequire } from "node:module"; import { SHOTS } from "./common.mjs";
const require = createRequire(import.meta.url), topo = require("topojson-client"), land = topo.feature(require("world-atlas/land-50m.json"), "land"), C = require("all-the-cities");
fs.mkdirSync(SHOTS, { recursive: true });
fs.writeFileSync(SHOTS + "/land.json", JSON.stringify(land));
fs.writeFileSync(SHOTS + "/cities.json", JSON.stringify(C.filter((c) => c.population > 500).map((c) => [+c.loc.coordinates[0].toFixed(3), +c.loc.coordinates[1].toFixed(3), c.population, c.country === "US" ? 1 : ["CN", "HK", "MO"].includes(c.country) ? 2 : 0])));
