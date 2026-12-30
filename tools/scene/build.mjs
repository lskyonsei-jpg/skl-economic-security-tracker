// node build.mjs [--check]  장면 소스를 assets/voyage/voyage.min.js 로 묶는다. --check 는 파일을 쓰지 않고 저장소의 묶음 파일과 같은지만 본다
import { build } from "esbuild";
import fs from "node:fs";
import { VOYAGE } from "./common.mjs";
const out = VOYAGE + "voyage.min.js";
const r = await build({ entryPoints: [VOYAGE + "voyage.js"], bundle: true, minify: true, format: "esm", write: false, outfile: out, nodePaths: [new URL("./node_modules", import.meta.url).pathname.replace(/^\/(\w:)/, "$1")] });
const made = Buffer.from(r.outputFiles[0].contents);
const same = fs.existsSync(out) && Buffer.compare(made, fs.readFileSync(out)) === 0;
if (process.argv.includes("--check")) { console.log(same ? "일치" : "불일치: node build.mjs 로 다시 묶는다"); process.exit(same ? 0 : 1); }
fs.writeFileSync(out, made); console.log(`voyage.min.js ${made.length} bytes${same ? " (변경 없음)" : ""}`);
