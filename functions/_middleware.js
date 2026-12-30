// 비공개 사이트(Cloudflare Pages) 로그인: 아이디와 비밀번호.
// - 계정은 KV 바인딩 USERS("u:<아이디>")에 PBKDF2 해시로 둔다. 세션은 SESSION_SECRET 으로 서명한 쿠키.
// - 관리자가 /admin 에서 계정을 만들고, 비밀번호를 다시 정하고, 지운다. 각자 /account 에서 비밀번호를 바꾸고 로그아웃한다.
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
const te = new TextEncoder();

const b64u = (buf) => btoa(String.fromCharCode(...new Uint8Array(buf))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
const unb64u = (s) => Uint8Array.from(atob(s.replace(/-/g, "+").replace(/_/g, "/") + "===".slice((s.length + 3) % 4)), (c) => c.charCodeAt(0));
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const norm = (s) => String(s ?? "").trim().toLowerCase();
async function initials(id) {
  const d = new Uint8Array(await crypto.subtle.digest("SHA-256", te.encode(id)));
  return INITIALS[[...d.slice(0, 2)].map((b) => b.toString(16).padStart(2, "0")).join("")] || "SKL";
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
  pw.length < PW_MIN ? `비밀번호는 ${PW_MIN}자 이상이어야 합니다.` : pw.length > PW_MAX ? "비밀번호가 너무 깁니다." : pw !== pw2 ? "두 비밀번호가 다릅니다." : "";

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
  return u && u.v === p.v ? { ...u, id: p.u, tag: await initials(p.u) } : null;    // 비밀번호가 바뀌거나 계정이 지워지면 기존 세션은 끝난다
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
    `<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">` +
      `<meta name="robots" content="noindex"><title>${esc(title)} · SKL</title><style>${CSS}</style></head><body><main>${body}</main></body></html>`,
    { status, headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store", "X-Frame-Options": "DENY", "Referrer-Policy": "same-origin", ...headers } },
  );
}
const brand = (me) => `<div class="brand">${me ? TITLE.replace("SKL", me.tag) : TITLE}<span class="tag">Internal</span></div>`;
const note = (m, err) => (m ? `<p class="msg${err ? " err" : ""}">${esc(m)}</p>` : "");
const redirect = (loc, headers = {}) => new Response(null, { status: 303, headers: { Location: loc, "Cache-Control": "no-store", ...headers } });
const safeNext = (s) => (/^\/(?!\/)[^\s\\]*$/.test(String(s || "")) ? String(s) : "/");

function loginPage(next, msg = "", status = 200) {
  return html("로그인", `<div class="narrow">${brand()}<h1>로그인</h1>${note(msg, true)}
<form method="post" action="/login" class="box"><input type="hidden" name="next" value="${esc(next)}">
<label>아이디<input type="text" name="id" autocomplete="username" autocapitalize="none" spellcheck="false" required autofocus></label>
<label>비밀번호<input type="password" name="pw" autocomplete="current-password" required></label>
<button type="submit">로그인</button></form></div>`, status);
}
function setupPage(msg = "") {
  return html("첫 관리자 계정", `<div class="narrow">${brand()}<h1>첫 관리자 계정</h1>${note(msg, true)}
<form method="post" action="/setup" class="box">
<label>아이디<input type="text" name="id" autocomplete="username" autocapitalize="none" spellcheck="false" required></label>
<label>비밀번호<input type="password" name="pw" autocomplete="new-password" minlength="${PW_MIN}" required></label>
<label>비밀번호 확인<input type="password" name="pw2" autocomplete="new-password" minlength="${PW_MIN}" required></label>
<button type="submit">만들기</button></form></div>`);
}
const ACCOUNT_MSG = { pw: "비밀번호를 바꿨습니다." };
function accountPage(me, msg = "", err = false) {
  return html("내 계정", `<div class="narrow">${brand(me)}<h1>내 계정</h1>${note(msg, err)}
<p>아이디 <b>${esc(me.id)}</b>${me.admin ? ' <span class="tag">관리자</span>' : ""}</p>
<div class="row" style="margin:18px 0 8px"><a class="btn ghost" href="/">사이트로</a>${me.admin ? '<a class="btn ghost" href="/admin">계정 관리</a>' : ""}
<form method="post" action="/logout" style="margin:0"><button class="ghost" type="submit">로그아웃</button></form></div>
<h2>비밀번호 변경</h2><form method="post" action="/account" class="box">
<input type="text" name="id" value="${esc(me.id)}" autocomplete="username" hidden>
<label>현재 비밀번호<input type="password" name="cur" autocomplete="current-password" required></label>
<label>새 비밀번호<input type="password" name="pw" autocomplete="new-password" minlength="${PW_MIN}" required></label>
<label>새 비밀번호 확인<input type="password" name="pw2" autocomplete="new-password" minlength="${PW_MIN}" required></label>
<button type="submit">바꾸기</button></form></div>`);
}
const ADMIN_MSG = { added: "계정을 만들었습니다.", reset: "비밀번호를 다시 정했습니다.", deleted: "계정을 지웠습니다.", role: "권한을 바꿨습니다." };
async function adminPage(env, me, msg = "", err = false) {
  const rows = (await listUsers(env)).map((u) => {
    const self = u.id === me.id;
    const id = esc(u.id);
    return `<tr><td><b>${id}</b>${self ? ' <span class="muted">(나)</span>' : ""}</td><td>${u.admin ? "관리자" : "사용자"}</td><td class="muted">${esc(u.created)}</td><td>
<form method="post" action="/admin"><input type="hidden" name="act" value="reset"><input type="hidden" name="id" value="${id}">
<input type="password" name="pw" placeholder="새 비밀번호" autocomplete="new-password" minlength="${PW_MIN}" required><button class="ghost" type="submit">재설정</button></form>
${self ? "" : `<form method="post" action="/admin"><input type="hidden" name="act" value="role"><input type="hidden" name="id" value="${id}"><button class="ghost" type="submit">${u.admin ? "관리자 해제" : "관리자 지정"}</button></form>
<form method="post" action="/admin" onsubmit="return confirm('${id} 계정을 지울까요?')"><input type="hidden" name="act" value="delete"><input type="hidden" name="id" value="${id}"><button class="danger" type="submit">삭제</button></form>`}
</td></tr>`;
  }).join("");
  return html("계정 관리", `${brand(me)}<h1>계정 관리</h1>${note(msg, err)}
<div class="row" style="margin-bottom:8px"><a class="btn ghost" href="/">사이트로</a><a class="btn ghost" href="/account">내 계정</a></div>
<h2>새 계정</h2><form method="post" action="/admin" class="box"><input type="hidden" name="act" value="add">
<label>아이디 <span class="muted">(영문 소문자, 숫자, . _ - 로 3~32자)</span><input type="text" name="id" autocomplete="off" autocapitalize="none" spellcheck="false" required></label>
<label>비밀번호 <span class="muted">(${PW_MIN}자 이상)</span><input type="password" name="pw" autocomplete="new-password" minlength="${PW_MIN}" required></label>
<label class="check"><input type="checkbox" name="admin" value="1"> 관리자</label>
<button type="submit">만들기</button></form>
<h2>계정 목록</h2><table><thead><tr><th>아이디</th><th>권한</th><th>만든 날</th><th></th></tr></thead><tbody>${rows}</tbody></table>`);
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
  if (!env.USERS || !env.SESSION_SECRET) return html("설정 오류", "<h1>설정 오류</h1><p>로그인 설정이 없어 사이트를 열 수 없습니다.</p>", 503);
  const url = new URL(req.url);
  const path = url.pathname.replace(/\/+$/, "") || "/";
  const post = req.method === "POST";
  const own = ["/login", "/setup", "/logout", "/account", "/admin"].includes(path);
  if (own && post && !sameOrigin(req, url)) return new Response("Forbidden", { status: 403 });
  const me = await session(req, env);

  if (path === "/setup") {
    if ((await listUsers(env)).length) return redirect("/login");
    if (!post) return setupPage();
    const f = await form(req);
    const id = norm(f.get("id")), pw = String(f.get("pw") || ""), pw2 = String(f.get("pw2") || "");
    if (!ID_RE.test(id)) return setupPage("아이디는 영문 소문자, 숫자, . _ - 로 3~32자입니다.");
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
      return loginPage(nx, "로그인 시도가 너무 많습니다. 15분 뒤에 다시 해 주세요.", 429);
    const u = ID_RE.test(id) ? await getUser(env, id) : null;
    const ok = u ? await checkPw(u, pw) : (await pbkdf2(pw, new Uint8Array(16), ITER), false);   // 없는 아이디도 같은 시간이 걸리게
    if (!ok) {
      await addFail(env, "id:" + id);
      await addFail(env, "ip:" + ip);
      return loginPage(nx, "아이디 또는 비밀번호가 맞지 않습니다.", 401);
    }
    await env.USERS.delete("f:id:" + id);
    return redirect(nx, { "Set-Cookie": await makeCookie(env, id, u) });
  }

  if (!me) {
    if (path === "/logout") return redirect("/login", { "Set-Cookie": CLEAR });
    return redirect("/login?next=" + encodeURIComponent(url.pathname + url.search), { "Set-Cookie": CLEAR });
  }

  if (path === "/logout") return post ? redirect("/login", { "Set-Cookie": CLEAR }) : redirect("/account");

  if (path === "/account") {
    if (!post) return accountPage(me, ACCOUNT_MSG[url.searchParams.get("m")] || "");
    const f = await form(req);
    const cur = String(f.get("cur") || ""), pw = String(f.get("pw") || ""), pw2 = String(f.get("pw2") || "");
    if (!(await checkPw(me, cur))) return accountPage(me, "현재 비밀번호가 맞지 않습니다.", true);
    const bad = pwProblem(pw, pw2);
    if (bad) return accountPage(me, bad, true);
    const { id, tag, ...rest } = me;
    const u = { ...rest, ...(await hashPw(pw)) };
    await putUser(env, id, u);
    return redirect("/account?m=pw", { "Set-Cookie": await makeCookie(env, id, u) });
  }

  if (path === "/admin") {
    if (!me.admin) return html("권한 없음", `${brand(me)}<h1>권한 없음</h1><p>관리자만 볼 수 있습니다.</p><p><a href="/">사이트로</a></p>`, 403);
    if (!post) return adminPage(env, me, ADMIN_MSG[url.searchParams.get("m")] || "");
    const f = await form(req);
    const act = String(f.get("act") || ""), id = norm(f.get("id")), pw = String(f.get("pw") || "");
    const fail = (m) => adminPage(env, me, m, true);
    if (!ID_RE.test(id)) return fail("아이디는 영문 소문자, 숫자, . _ - 로 3~32자입니다.");
    const u = await getUser(env, id);
    if (act === "add") {
      if (u) return fail(`${id} 는 이미 있는 아이디입니다.`);
      const bad = pwProblem(pw, pw);
      if (bad) return fail(bad);
      await putUser(env, id, { ...(await hashPw(pw)), admin: f.get("admin") === "1", created: today(), by: me.id });
      return redirect("/admin?m=added");
    }
    if (!u) return fail(`${id} 계정이 없습니다.`);
    if (act === "reset") {
      const bad = pwProblem(pw, pw);
      if (bad) return fail(bad);
      const nu = { ...u, ...(await hashPw(pw)) };
      await putUser(env, id, nu);
      return redirect("/admin?m=reset", id === me.id ? { "Set-Cookie": await makeCookie(env, id, nu) } : {});
    }
    if (id === me.id) return fail("자기 계정은 여기서 지우거나 권한을 바꿀 수 없습니다.");
    if (act === "delete") {
      await env.USERS.delete("u:" + id);
      return redirect("/admin?m=deleted");
    }
    if (act === "role") {
      await putUser(env, id, { ...u, admin: !u.admin, v: rid() });
      return redirect("/admin?m=role");
    }
    return fail("알 수 없는 요청입니다.");
  }

  // 머리글자가 다른 계정은 캐시 확인 없이 새로 받는다(같은 브라우저에서 계정을 바꿀 때 앞 사람의 화면이 남지 않게)
  const swap = me.tag !== "SKL";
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
    }).transform(out);
  }
  out.headers.set("Cache-Control", "private, no-cache");
  out.headers.set("X-Robots-Tag", "noindex");
  return out;
}
