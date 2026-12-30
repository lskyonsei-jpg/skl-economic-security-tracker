// node perf.mjs <사이트 폴더> [mobile]  첫 화면의 준비 시간, 정지 중 그리기 횟수, 스크롤 중 프레임 간격과 끊긴 자리(50ms 초과)를 잰다
// 사이트 폴더는 publish_site.py --scope private 로 만든 것. 다른 작업이 컴퓨터를 쓰는 동안에는 값이 나빠지므로 두 판을 견줄 때는 번갈아 잰다
import path from "node:path"; import { launch, serve } from "./common.mjs";
const [dir, mob] = process.argv.slice(2); if (!dir) { console.log("사이트 폴더를 적는다: node perf.mjs ../../site_private"); process.exit(1); }
const srv = await serve(path.resolve(dir)), b = await launch();
try {
  const p = await (await b.newContext(mob ? { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 3 } : { viewport: { width: 1600, height: 900 } })).newPage();
  p.on("pageerror", (e) => console.log("오류", e.message));
  await p.addInitScript(() => { window.DC = 0; const P = WebGL2RenderingContext.prototype; for (const k of ["drawElements", "drawArrays", "drawElementsInstanced", "drawArraysInstanced"]) { const f = P[k]; P[k] = function (...a) { window.DC++; return f.apply(this, a); }; } });
  await p.goto(srv.url + "index.html"); await p.waitForSelector("body.live", { timeout: 90000 });
  console.log("준비", await p.evaluate(() => Math.round(performance.now())), "ms");
  console.log("파일(KB)", await p.evaluate((u) => performance.getEntriesByType("resource").filter((e) => e.name.startsWith(u)).map((e) => e.name.split("/").pop().split("?")[0] + " " + Math.round(e.encodedBodySize / 1024)).join(", "), srv.url));
  await p.waitForTimeout(900);
  console.log("정지 중 그리기", await p.evaluate(() => new Promise((r) => { const a = DC; setTimeout(() => r(DC - a), 1000); })), "회/초");
  for (const up of [false, true]) console.log(up ? "올라가기" : "내려가기", await p.evaluate((up) => new Promise((ok) => {
    const H = document.documentElement.scrollHeight - innerHeight, D = [], L = [], s = performance.now(); let l = s; scrollTo(0, up ? H : 0);
    const f = (t) => { const u = Math.min(1, (t - s) / 16000), y = up ? 1 - u : u; if (t > l) { D.push(t - l); if (t - l > 50) L.push(`${y.toFixed(2)}:${Math.round(t - l)}`); } l = t; scrollTo(0, H * y); if (u < 1) return requestAnimationFrame(f); D.sort((a, b) => a - b); ok(`중앙 ${D[D.length >> 1].toFixed(1)}ms, 95% ${D[Math.floor(D.length * .95)].toFixed(1)}ms, 최대 ${D.at(-1).toFixed(0)}ms, 끊긴 자리(위치:ms) ${L.join(" ") || "없음"}`); };
    requestAnimationFrame(f); }), up));
} finally { await b.close(); srv.close(); }
