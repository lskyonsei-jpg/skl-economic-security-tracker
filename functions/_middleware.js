// 비공개 사이트(Cloudflare Pages) 로그인: 아이디와 비밀번호.
// - 계정은 KV 바인딩 USERS("u:<아이디>")에 PBKDF2 해시로 둔다. 세션은 SESSION_SECRET 으로 서명한 쿠키.
// - Admin(/admin 계정, /admindesign 색과 레퍼런스 사진, /codebook)은 OWNER 계정 하나만 연다. 다른 계정은 주소를 직접 넣어도 403 이고 메뉴와 Codebook 링크도 받지 않는다(2026-12-30).
// - 화면 틀은 publish_site.py 가 만든 admin.html, admindesign.html 이고 여기서 계정 표와 사진만 채운다. 사진은 저장소에 두지 않고 KV("ref:<id>")에 둔다.
// - 각자 /account 에서 비밀번호를 바꾸고 로그아웃한다.
// - 첫 관리자는 /setup 에서 만든다. 계정이 하나도 없을 때만 열린다.
// - USERS 나 SESSION_SECRET 이 없으면 모든 요청을 막는다(열어 두지 않는다).
const COOKIE = "skl_s";
const SESSION_SEC = 14 * 24 * 3600;
const ITER = 100000;                       // Workers WebCrypto PBKDF2 반복 상한
const LOCK_SEC = 900, MAX_FAIL_ID = 8, MAX_FAIL_IP = 30;
const ID_RE = /^[a-z0-9][a-z0-9._-]{2,31}$/;
const PW_MIN = 8, PW_MAX = 128;
const TITLE = "SKL Economic Security Tracker";
// 로그인한 사람의 머리글자를 사이트 이름 앞에 보인다. 여기에 없는 계정은 SKL.
// 저장소가 공개이므로 아이디를 적지 않고 아이디 SHA-256 의 앞 4자리로 찾는다.
const INITIALS = { "29a6": "SJL", "8567": "JMK", "edb2": "AJW" };
// Admin 을 여는 계정(SKL). 아이디의 SHA-256 전체로 견준다.
const OWNER = "512fb93a63822eefca47c7365f7a83992524aaab2520d374a3d8b30ce7c3a392";
const OWNER_PAGES = ["/admin", "/admindesign", "/codebook"];
// 옛 주소 → 새 주소(2026-12-31). 새 주소는 프로젝트 이름을 붙여 쓰고 하이픈과 밑줄을 쓰지 않는다
const MOVED = { "/6gcompetition": "/satellites", "/subsea": "/subseacables", "/ip_risk": "/newindustrialpolicy", "/research_security": "/researchsecurity", "/reconnection_semiconductors": "/reconnectiondynamics", "/reconnection_rare_earths": "/reconnectiondynamics", "/admin_design": "/admindesign" };
const REF_MAX = 8 * 1024 * 1024, REF_TYPES = ["image/jpeg", "image/png", "image/webp"];
const te = new TextEncoder();

const b64u = (buf) => btoa(String.fromCharCode(...new Uint8Array(buf))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
const unb64u = (s) => Uint8Array.from(atob(s.replace(/-/g, "+").replace(/_/g, "/") + "===".slice((s.length + 3) % 4)), (c) => c.charCodeAt(0));
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const norm = (s) => String(s ?? "").trim().toLowerCase();
async function initials(id) {
  const d = new Uint8Array(await crypto.subtle.digest("SHA-256", te.encode(id)));
  return INITIALS[[...d.slice(0, 2)].map((b) => b.toString(16).padStart(2, "0")).join("")] || "SKL";
}
async function isOwner(id) {
  const d = new Uint8Array(await crypto.subtle.digest("SHA-256", te.encode(id)));
  return [...d].map((b) => b.toString(16).padStart(2, "0")).join("") === OWNER;
}
// 자료 서버가 같은 파일로 읽을 수 있는 다른 표기(%63odebook, //codebook, codebook.html, 대문자)를 하나로 맞춘다. 풀 수 없는 주소는 null.
function canon(pathname) {
  let p = pathname;
  try {
    for (let i = 0; i < 4 && p.includes("%"); i++) p = decodeURIComponent(p);
  } catch { return null; }
  if (p.includes("%")) return null;
  p = new URL("http://x/" + p.replace(/\\/g, "/").replace(/^\/+/, "")).pathname.toLowerCase().replace(/\/{2,}/g, "/");
  return p.replace(/\/+$/, "").replace(/\.html?$/, "").replace(/\/index$/, "") || "/";
}
const today = () => new Date().toISOString().slice(0, 10);
const rid = () => b64u(crypto.getRandomValues(new Uint8Array(12)));

function eq(a, b) {
  if (a.length !== b.length) return false;
  let r = 0;
  for (let i = 0; i < a.length; i++) r |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return r === 0;
}
async function hmac(secret, data) {
  const k = await crypto.subtle.importKey("raw", te.encode(secret), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  return b64u(await crypto.subtle.sign("HMAC", k, te.encode(data)));
}
async function pbkdf2(pw, salt, iter) {
  const k = await crypto.subtle.importKey("raw", te.encode(pw), "PBKDF2", false, ["deriveBits"]);
  return b64u(await crypto.subtle.deriveBits({ name: "PBKDF2", hash: "SHA-256", salt, iterations: iter }, k, 256));
}
async function hashPw(pw) {
  const salt = crypto.getRandomValues(new Uint8Array(16));
  return { salt: b64u(salt), iter: ITER, hash: await pbkdf2(pw, salt, ITER), v: rid() };
}
const checkPw = async (u, pw) => eq(await pbkdf2(pw, unb64u(u.salt), u.iter), u.hash);
const pwProblem = (pw, pw2) =>
  pw.length < PW_MIN ? `The password must have at least ${PW_MIN} characters.` : pw.length > PW_MAX ? "The password is too long." : pw !== pw2 ? "The two passwords do not match." : "";

// ---- 계정 저장소 ----
const getUser = async (env, id) => JSON.parse((await env.USERS.get("u:" + id)) || "null");
const putUser = (env, id, u) => env.USERS.put("u:" + id, JSON.stringify(u), { metadata: { admin: !!u.admin, created: u.created } });
async function listUsers(env) {
  const out = [];
  let cursor;
  do {
    const r = await env.USERS.list({ prefix: "u:", cursor });
    for (const k of r.keys) out.push({ id: k.name.slice(2), admin: !!k.metadata?.admin, created: k.metadata?.created || "" });
    cursor = r.list_complete ? null : r.cursor;
  } while (cursor);
  return out.sort((a, b) => a.id.localeCompare(b.id));
}
const fails = async (env, key) => Number((await env.USERS.get("f:" + key)) || 0);
async function addFail(env, key) {
  await env.USERS.put("f:" + key, String((await fails(env, key)) + 1), { expirationTtl: LOCK_SEC });
}

// ---- 세션 ----
function readCookie(req) {
  for (const p of (req.headers.get("Cookie") || "").split(";")) {
    const i = p.indexOf("=");
    if (i > 0 && p.slice(0, i).trim() === COOKIE) return p.slice(i + 1).trim();
  }
  return "";
}
async function makeCookie(env, id, u) {
  const body = b64u(te.encode(JSON.stringify({ u: id, v: u.v, exp: Math.floor(Date.now() / 1000) + SESSION_SEC })));
  return `${COOKIE}=${body}.${await hmac(env.SESSION_SECRET, body)}; Path=/; Max-Age=${SESSION_SEC}; HttpOnly; Secure; SameSite=Lax`;
}
const CLEAR = `${COOKIE}=; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Lax`;
async function session(req, env) {
  const [body, sig] = readCookie(req).split(".");
  if (!body || !sig || !eq(await hmac(env.SESSION_SECRET, body), sig)) return null;
  let p;
  try { p = JSON.parse(new TextDecoder().decode(unb64u(body))); } catch { return null; }
  if (!p.exp || p.exp < Date.now() / 1000) return null;
  const u = await getUser(env, p.u);
  return u && u.v === p.v ? { ...u, id: p.u, tag: await initials(p.u), owner: await isOwner(p.u) } : null;    // 비밀번호가 바뀌거나 계정이 지워지면 기존 세션은 끝난다
}

// ---- 화면 ----
const CSS = `
:root{color-scheme:dark}
*{box-sizing:border-box}
body{margin:0;min-height:100vh;background:#1c26b0;color:#f1e9dd;letter-spacing:-.02em;font:17px/1.6 "Pretendard","Noto Sans KR","Malgun Gothic",system-ui,sans-serif}
main{max-width:880px;margin:0 auto;padding:72px 24px}
.narrow{max-width:420px;margin:0 auto}
.brand{display:flex;align-items:center;gap:10px;font-weight:600;color:#fbf3e4;margin-bottom:36px}
.tag{font-weight:400;font-size:15px;color:#d3d4f0;border:1px solid #737ce4;border-radius:999px;padding:1px 10px}
h1{font-size:28px;font-weight:600;color:#fbf3e4;margin:0 0 24px}
h2{font-size:20px;font-weight:600;color:#fbf3e4;margin:40px 0 14px}
.box{background:#2632c4;border:1px solid #3d48d0;border-radius:14px;padding:24px}
label{display:block;color:#d3d4f0;margin-bottom:14px}
input[type=text],input[type=password]{display:block;width:100%;margin-top:6px;padding:10px 12px;background:#1c26b0;border:1px solid #737ce4;border-radius:8px;color:#f1e9dd;font:inherit}
::placeholder{color:#b7bbea;opacity:1}
input:focus{outline:2px solid #d3d4f0;outline-offset:1px}
.check{display:flex;align-items:center;gap:8px}
button,.btn{display:inline-block;padding:9px 20px;border-radius:0;border:1px solid #fbf3e4;background:#fbf3e4;color:#1c26b0;font:inherit;font-weight:600;cursor:pointer;text-decoration:none}
button.ghost,.btn.ghost{background:transparent;color:#f1e9dd;border-color:#737ce4;font-weight:400}
button.danger{background:transparent;color:#ffa99d;border-color:#ff8575;font-weight:400}
.msg{padding:10px 14px;border-radius:8px;margin-bottom:18px;background:#1c26b0;border:1px solid #737ce4}
.msg.err{background:rgba(255,133,117,.14);border-color:#ff8575;color:#ffd2cb}
table{width:100%;border-collapse:collapse}
th,td{text-align:left;padding:12px 8px;border-bottom:1px solid #3d48d0;vertical-align:middle}
th{color:#b7bbea;font-weight:400}
td form{display:inline-flex;gap:6px;align-items:center;margin:0 6px 0 0}
td input[type=password]{display:inline-block;width:170px;margin:0;padding:7px 10px}
td button{padding:6px 14px}
.row{display:flex;gap:10px;flex-wrap:wrap;align-items:center}
.muted{color:#b7bbea}
a{color:#f1e9dd}
`;
function html(title, body, status = 200, headers = {}) {
  return new Response(
    `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">` +
      `<meta name="robots" content="noindex"><title>${esc(title)} · SKL</title><style>${CSS}</style></head><body><main>${body}</main></body></html>`,
    { status, headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store", "X-Frame-Options": "DENY", "Referrer-Policy": "same-origin", ...headers } },
  );
}
const brand = (me) => `<div class="brand">${me ? TITLE.replace("SKL", me.tag) : TITLE}<span class="tag">Internal</span></div>`;
const note = (m, err) => (m ? `<p class="msg${err ? " err" : ""}">${esc(m)}</p>` : "");
const redirect = (loc, headers = {}) => new Response(null, { status: 303, headers: { Location: loc, "Cache-Control": "no-store", ...headers } });
const safeNext = (s) => (/^\/(?!\/)[^\s\\]*$/.test(String(s || "")) ? String(s) : "/");

function loginPage(next, msg = "", status = 200) {
  return html("Log in", `<div class="narrow">${brand()}<h1>Log in</h1>${note(msg, true)}
<form method="post" action="/login" class="box"><input type="hidden" name="next" value="${esc(next)}">
<label>User ID<input type="text" name="id" autocomplete="username" autocapitalize="none" spellcheck="false" required autofocus></label>
<label>Password<input type="password" name="pw" autocomplete="current-password" required></label>
<button type="submit">Log in</button></form></div>`, status);
}
function setupPage(msg = "") {
  return html("First administrator account", `<div class="narrow">${brand()}<h1>First administrator account</h1>${note(msg, true)}
<form method="post" action="/setup" class="box">
<label>User ID<input type="text" name="id" autocomplete="username" autocapitalize="none" spellcheck="false" required></label>
<label>Password<input type="password" name="pw" autocomplete="new-password" minlength="${PW_MIN}" required></label>
<label>Confirm password<input type="password" name="pw2" autocomplete="new-password" minlength="${PW_MIN}" required></label>
<button type="submit">Create</button></form></div>`);
}
const ACCOUNT_MSG = { pw: "The password has been changed." };
function accountPage(me, msg = "", err = false) {
  return html("My account", `<div class="narrow">${brand(me)}<h1>My account</h1>${note(msg, err)}
<p>User ID <b>${esc(me.id)}</b>${me.owner ? ' <span class="tag">Administrator</span>' : ""}</p>
<div class="row" style="margin:18px 0 8px"><a class="btn ghost" href="/">Back to site</a>${me.owner ? '<a class="btn ghost" href="/admin">Admin</a>' : ""}
<form method="post" action="/logout" style="margin:0"><button class="ghost" type="submit">Log out</button></form></div>
<h2>Change password</h2><form method="post" action="/account" class="box">
<input type="text" name="id" value="${esc(me.id)}" autocomplete="username" hidden>
<label>Current password<input type="password" name="cur" autocomplete="current-password" required></label>
<label>New password<input type="password" name="pw" autocomplete="new-password" minlength="${PW_MIN}" required></label>
<label>Confirm new password<input type="password" name="pw2" autocomplete="new-password" minlength="${PW_MIN}" required></label>
<button type="submit">Change</button></form></div>`);
}
const ADMIN_MSG = { added: "The account has been created.", reset: "The password has been reset.", deleted: "The account has been deleted.", ref: "The photo has been added. It may take about a minute to appear in the list.", refdel: "The photo has been deleted. It may take about a minute to disappear from the list." };
// 정적 틀(admin.html, admindesign.html)의 빈 자리를 채운다
async function shell(env, url, page, slot, body, status = 200) {
  const res = await env.ASSETS.fetch(new Request(new URL(page, url.origin)));
  if (!res.ok) return new Response("Not found", { status: 404 });
  const out = new HTMLRewriter().on(slot, { element(e) { e.setInnerContent(body, { html: true }); } }).transform(new Response(res.body, { status, headers: { "Content-Type": "text/html; charset=utf-8" } }));
  out.headers.set("Cache-Control", "no-store");
  out.headers.set("X-Robots-Tag", "noindex");
  out.headers.set("X-Frame-Options", "DENY");
  out.headers.set("Referrer-Policy", "same-origin");
  return out;
}
async function adminPage(env, url, me, msg = "", err = false) {
  const rows = (await listUsers(env)).map((u) => {
    const self = u.id === me.id;
    const id = esc(u.id);
    return `<tr><td><b>${id}</b>${self ? ' <span class="muted">(you)</span>' : ""}</td><td class="muted">${esc(u.created)}</td><td>
<form method="post" action="/admin"><input type="hidden" name="act" value="reset"><input type="hidden" name="id" value="${id}">
<input type="password" name="pw" placeholder="New password" aria-label="New password for ${id}" autocomplete="new-password" minlength="${PW_MIN}" required><button class="btn small" type="submit">Reset</button></form>
${self ? "" : `<form method="post" action="/admin" onsubmit="return confirm('Delete the account ${id}?')"><input type="hidden" name="act" value="delete"><input type="hidden" name="id" value="${id}"><button class="btn small" type="submit">Delete</button></form>`}
</td></tr>`;
  }).join("");
  return shell(env, url, "/admin", "#accounts", `${note(msg, err)}
<h2>Accounts</h2><div class="tablebox"><table><thead><tr><th>User ID</th><th>Created</th><th></th></tr></thead><tbody>${rows}</tbody></table></div>
<h2>New account</h2><form method="post" action="/admin" class="adm-new"><input type="hidden" name="act" value="add">
<label>User ID <span class="muted">(3–32 characters: lower-case letters, digits, . _ -)</span><input type="text" name="id" autocomplete="off" autocapitalize="none" spellcheck="false" required></label>
<label>Password <span class="muted">(at least ${PW_MIN} characters)</span><input type="password" name="pw" autocomplete="new-password" minlength="${PW_MIN}" required></label>
<button class="btn" type="submit">Create</button></form>`);
}
async function designPage(env, url, msg = "", err = false) {
  const { keys } = await env.USERS.list({ prefix: "ref:" });
  keys.sort((a, b) => (a.metadata?.at || 0) - (b.metadata?.at || 0));
  const items = keys.map((k) => {
    const id = esc(k.name.slice(4)), name = esc(k.metadata?.name || "");
    return `<figure><a href="/admin/ref/${id}" target="_blank" rel="noopener"><img src="/admin/ref/${id}" alt="${name}" loading="lazy"></a><figcaption><span>${name}<br><span class="muted">${esc(k.metadata?.added || "")}</span></span>
<form method="post" action="/admindesign" onsubmit="return confirm('Delete this photo?')"><input type="hidden" name="act" value="refdel"><input type="hidden" name="id" value="${id}"><button class="btn small" type="submit">Delete</button></form></figcaption></figure>`;
  }).join("");
  return shell(env, url, "/admindesign", "#refs", `${note(msg, err)}<div class="adm-refs">${items || '<p class="muted">No photos registered.</p>'}</div>
<form method="post" action="/admindesign" enctype="multipart/form-data" class="adm-new"><input type="hidden" name="act" value="ref">
<label>Photo <span class="muted">(JPG, PNG or WebP, up to 8 MB)</span><input type="file" name="file" accept="${REF_TYPES.join(",")}" required></label>
<label>Name<input type="text" name="name" maxlength="80" required></label>
<button class="btn" type="submit">Add</button></form>`);
}

function sameOrigin(req, url) {
  const o = req.headers.get("Origin");
  if (o) return o === url.origin;
  const r = req.headers.get("Referer");
  return !!r && r.startsWith(url.origin + "/");
}
const form = async (req) => { try { return await req.formData(); } catch { return new FormData(); } };

export async function onRequest(ctx) {
  const { request: req, env, next } = ctx;
  if (!env.USERS || !env.SESSION_SECRET) return html("Configuration error", "<h1>Configuration error</h1><p>The site cannot be opened because login is not configured.</p>", 503);
  const url = new URL(req.url);
  const path = url.pathname.replace(/\/+$/, "") || "/";
  const post = req.method === "POST";
  const at = canon(url.pathname);
  if (at === null) return new Response("Bad request", { status: 400 });
  const ownerOnly = OWNER_PAGES.some((p) => at === p || at.startsWith(p + "/"));
  if (post && !sameOrigin(req, url)) return new Response("Forbidden", { status: 403 });
  const me = await session(req, env);

  if (path === "/setup") {
    if ((await listUsers(env)).length) return redirect("/login");
    if (!post) return setupPage();
    const f = await form(req);
    const id = norm(f.get("id")), pw = String(f.get("pw") || ""), pw2 = String(f.get("pw2") || "");
    if (!ID_RE.test(id)) return setupPage("The user ID must have 3–32 characters: lower-case letters, digits, . _ -");
    const bad = pwProblem(pw, pw2);
    if (bad) return setupPage(bad);
    const u = { ...(await hashPw(pw)), admin: true, created: today(), by: "setup" };
    await putUser(env, id, u);
    return redirect("/admin", { "Set-Cookie": await makeCookie(env, id, u) });
  }

  if (path === "/login") {
    if (!post) {
      if (!(await listUsers(env)).length) return redirect("/setup");
      return me ? redirect(safeNext(url.searchParams.get("next"))) : loginPage(safeNext(url.searchParams.get("next")));
    }
    const f = await form(req);
    const id = norm(f.get("id")), pw = String(f.get("pw") || ""), nx = safeNext(f.get("next"));
    const ip = req.headers.get("CF-Connecting-IP") || "unknown";
    if ((await fails(env, "id:" + id)) >= MAX_FAIL_ID || (await fails(env, "ip:" + ip)) >= MAX_FAIL_IP)
      return loginPage(nx, "Too many login attempts. Try again in 15 minutes.", 429);
    const u = ID_RE.test(id) ? await getUser(env, id) : null;
    const ok = u ? await checkPw(u, pw) : (await pbkdf2(pw, new Uint8Array(16), ITER), false);   // 없는 아이디도 같은 시간이 걸리게
    if (!ok) {
      await addFail(env, "id:" + id);
      await addFail(env, "ip:" + ip);
      return loginPage(nx, "The user ID or password is incorrect.", 401);
    }
    await env.USERS.delete("f:id:" + id);
    return redirect(nx, { "Set-Cookie": await makeCookie(env, id, u) });
  }

  if (!me) {
    if (path === "/logout") return redirect("/login", { "Set-Cookie": CLEAR });
    return redirect("/login?next=" + encodeURIComponent(url.pathname + url.search), { "Set-Cookie": CLEAR });
  }

  const moved = MOVED[at] || (/^\/r\/\d{8}_\d{6}$/.test(at) ? at.replace("_", "") : "");
  if (moved && !post) return redirect(moved + url.search);

  if (path === "/logout") return post ? redirect("/login", { "Set-Cookie": CLEAR }) : redirect("/account");

  if (path === "/account") {
    if (!post) return accountPage(me, ACCOUNT_MSG[url.searchParams.get("m")] || "");
    const f = await form(req);
    const cur = String(f.get("cur") || ""), pw = String(f.get("pw") || ""), pw2 = String(f.get("pw2") || "");
    if (!(await checkPw(me, cur))) return accountPage(me, "The current password is incorrect.", true);
    const bad = pwProblem(pw, pw2);
    if (bad) return accountPage(me, bad, true);
    const { id, tag, owner, ...rest } = me;
    const u = { ...rest, ...(await hashPw(pw)) };
    await putUser(env, id, u);
    return redirect("/account?m=pw", { "Set-Cookie": await makeCookie(env, id, u) });
  }

  if (ownerOnly && !me.owner) return html("Access denied", `${brand(me)}<h1>Access denied</h1><p><a href="/">Back to site</a></p>`, 403);

  if (path === "/admin") {
    if (!post) return adminPage(env, url, me, ADMIN_MSG[url.searchParams.get("m")] || "");
    const f = await form(req);
    const act = String(f.get("act") || ""), id = norm(f.get("id")), pw = String(f.get("pw") || "");
    const fail = (m) => adminPage(env, url, me, m, true);
    if (!ID_RE.test(id)) return fail("The user ID must have 3–32 characters: lower-case letters, digits, . _ -");
    const u = await getUser(env, id);
    if (act === "add") {
      if (u) return fail(`The user ID ${id} already exists.`);
      const bad = pwProblem(pw, pw);
      if (bad) return fail(bad);
      await putUser(env, id, { ...(await hashPw(pw)), admin: false, created: today(), by: me.id });
      return redirect("/admin?m=added");
    }
    if (!u) return fail(`The account ${id} does not exist.`);
    if (act === "reset") {
      const bad = pwProblem(pw, pw);
      if (bad) return fail(bad);
      const nu = { ...u, ...(await hashPw(pw)) };
      await putUser(env, id, nu);
      return redirect("/admin?m=reset", id === me.id ? { "Set-Cookie": await makeCookie(env, id, nu) } : {});
    }
    if (id === me.id) return fail("Your own account cannot be deleted here.");
    if (act === "delete") {
      await env.USERS.delete("u:" + id);
      return redirect("/admin?m=deleted");
    }
    return fail("Unknown request.");
  }

  if (path === "/admindesign") {
    if (!post) return designPage(env, url, ADMIN_MSG[url.searchParams.get("m")] || "");
    const f = await form(req);
    const act = String(f.get("act") || "");
    if (act === "refdel") {
      const id = String(f.get("id") || "");
      if (/^[\w-]{16}$/.test(id)) await env.USERS.delete("ref:" + id);
      return redirect("/admindesign?m=refdel");
    }
    const file = f.get("file"), name = String(f.get("name") || "").trim().slice(0, 80);
    if (act !== "ref" || !file || typeof file === "string" || !name) return designPage(env, url, "Enter both a photo and a name.", true);
    if (!REF_TYPES.includes(file.type)) return designPage(env, url, "Only JPG, PNG and WebP files can be uploaded.", true);
    if (file.size > REF_MAX) return designPage(env, url, "The photo must not exceed 8 MB.", true);
    await env.USERS.put("ref:" + rid(), await file.arrayBuffer(), { metadata: { name, type: file.type, added: today(), at: Date.now() } });
    return redirect("/admindesign?m=ref");
  }

  if (path.startsWith("/admin/ref/")) {
    const { value, metadata } = await env.USERS.getWithMetadata("ref:" + path.slice(11), "arrayBuffer");
    if (!value || !REF_TYPES.includes(metadata?.type)) return new Response("Not found", { status: 404 });
    return new Response(value, { headers: { "Content-Type": metadata.type, "X-Content-Type-Options": "nosniff", "Cache-Control": "private, max-age=3600", "X-Robots-Tag": "noindex" } });
  }

  // OWNER 가 아닌 계정은 머리글자를 바꾸고 Admin 메뉴와 Codebook 링크를 뺀 화면을 받는다.
  // 캐시 확인 없이 새로 받는다(같은 브라우저에서 계정을 바꿀 때 앞 사람의 화면이 남지 않게)
  const swap = !me.owner;
  let ask = req;
  if (swap) {
    ask = new Request(req);
    ask.headers.delete("If-None-Match");
    ask.headers.delete("If-Modified-Since");
  }
  const res = await next(ask);
  let out = new Response(res.body, res);
  if (swap && (res.headers.get("Content-Type") || "").includes("text/html")) {
    out.headers.delete("ETag");
    out.headers.delete("Last-Modified");
    let buf = "";
    out = new HTMLRewriter().on("a.brand", {
      text(t) {
        buf += t.text;
        if (t.lastInTextNode) { t.replace(buf.replace("SKL", me.tag), { html: true }); buf = ""; } else t.remove();
      },
    }).on('a[href^="codebook.html"], a[href^="../codebook.html"], a[href="/admin"]', { element(e) { e.remove(); } }).transform(out);
  }
  out.headers.set("Cache-Control", "private, no-cache");
  out.headers.set("X-Robots-Tag", "noindex");
  return out;
}
