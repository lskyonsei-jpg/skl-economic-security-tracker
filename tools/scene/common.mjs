// 장면 도구의 공통 부분: 경로, 브라우저, 정지 화면
import { chromium } from "playwright-core";
import http from "node:http"; import fs from "node:fs"; import path from "node:path"; import { fileURLToPath } from "node:url";
export const HERE = path.dirname(fileURLToPath(import.meta.url)), ROOT = path.resolve(HERE, "../.."), VOYAGE = ROOT.replace(/\\/g, "/") + "/assets/voyage/";
export const SHOTS = path.join(HERE, "shots");
const TYPE = { ".js": "text/javascript", ".css": "text/css", ".html": "text/html; charset=utf-8", ".json": "application/json", ".webp": "image/webp", ".jpg": "image/jpeg" };
// 설치된 브라우저를 쓴다. 기본은 Edge, 다른 브라우저는 BROWSER=chrome 처럼 정한다
export const launch = () => chromium.launch({ channel: process.env.BROWSER || "msedge", headless: true, args: ["--ignore-gpu-blocklist", ...(process.platform === "win32" ? ["--use-angle=d3d11"] : [])] });
// 폴더 하나를 임시 포트로 연다. page 는 "/" 에 보낼 HTML
export async function serve(dir, page) {
  const srv = http.createServer((q, r) => {
    const f = decodeURIComponent(q.url.split("?")[0]); if (f === "/" && page) { r.setHeader("content-type", TYPE[".html"]); return r.end(page); }
    const p = path.join(dir, f === "/" ? "index.html" : f); if (!p.startsWith(path.resolve(dir)) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { r.statusCode = 404; return r.end(); }
    r.setHeader("content-type", TYPE[path.extname(p)] || "application/octet-stream"); r.end(fs.readFileSync(p));
  });
  await new Promise((ok) => srv.listen(0, "127.0.0.1", ok)); return { url: `http://127.0.0.1:${srv.address().port}/`, close: () => srv.close() };
}
const PAGE = `<!doctype html><body style="margin:0;overflow:hidden"><div id=s style="width:100vw;height:100vh"><canvas style="width:100%;height:100%;display:block"></canvas></div><script type=module>import{start}from"/voyage.min.js";const m=innerWidth/innerHeight<.9?"_m":"";start({canvas:document.querySelector("canvas"),stage:document.querySelector("#s"),root:document.body,earth:"/earth.webp",night:"/night"+m+".webp",lab:"/lab"+m+".webp",still:+location.search.slice(1)})</script>`;
// 장면의 위치 at(0~1)마다 PNG 를 만들어 save(at, buffer) 로 넘긴다
export async function stills(width, height, scale, at, save) {
  const srv = await serve(path.resolve(VOYAGE), PAGE), b = await launch();
  try {
    const p = await (await b.newContext({ viewport: { width, height }, deviceScaleFactor: scale })).newPage();
    p.on("console", (m) => m.type() === "error" && !/favicon|404/.test(m.text()) && console.log(m.text().slice(0, 500))); p.on("pageerror", (e) => console.log("오류", e.message));
    for (const v of at) { await p.goto(srv.url + "?" + v, { timeout: 120000 }); await p.waitForFunction(() => document.documentElement.dataset.still, null, { timeout: 120000 }); await p.waitForTimeout(150); await save(v, await p.screenshot()); }
  } finally { await b.close(); srv.close(); }
}
