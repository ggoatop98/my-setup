#!/usr/bin/env node
/* 화살표 키로 넘어가는 자료인지 실제 브라우저로 확인한다.
   설치할 것은 없다: Node 22 이상과, 이 컴퓨터의 크롬 또는 엣지만 있으면 된다(화면에 창은 뜨지 않는다).

   쓰는 법
     node check_keys.mjs "자료.html"                    리모컨을 넣기 전: 화살표 키로 넘어가는지 확인
     node check_keys.mjs "자료.html" --e2e              리모컨을 넣은 뒤: QR 창 → 폰 화면 → 다음/이전/마우스까지 실제로 시험
     node check_keys.mjs "자료.html" --shots 폴더       그때그때의 화면 사진을 폴더에 남긴다(눈으로 확인할 때)
     node check_keys.mjs "자료.html" --json             결과를 JSON 으로도 찍는다
     (자료 자리에 http://… 주소를 줘도 된다. 브라우저를 직접 고르려면 --browser 경로 또는 CHROME_PATH)

   확인하는 방법
     리모컨(remote.js)이 보내는 것과 똑같은 "만든 키 신호"(keydown/keyup, ArrowRight/ArrowLeft)를 페이지에 보내고,
     그 앞뒤로 화면이 바뀌었는지(화면 사진, 요소들의 상태, 보이는 글, 주소 끝의 #값·스크롤 자리)를 견준다.
     가만히 두어도 혼자 움직이는 부분은 판정에서 뺀다. 화살표 키로 안 넘어가면 무엇으로는 넘어가는지도 찾아본다.

   끝날 때의 값
     0 = 화살표 키로 넘어간다(--e2e 면 리모컨 시험도 통과)
     2 = 화살표 키로 넘어가지 않는다          → 사용자에게 알린다
     3 = 판정하지 못했다(화면이 계속 움직임 등) → 사진을 보고 직접 확인한다
     4 = 화살표 키로는 넘어가지만 리모컨 시험이 통과하지 못했다
     1 = 확인 자체를 못 했다(파일 없음, 브라우저 없음 등) */
import { spawn } from "node:child_process";
import { createHash } from "node:crypto";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { pathToFileURL } from "node:url";

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const sha = (s) => createHash("sha1").update(s).digest("hex");

/* ── 받은 값 ── */
const args = process.argv.slice(2);
const opt = { e2e: false, json: false, shots: "", browser: "", target: "" };
for (let i = 0; i < args.length; i++) {
  const a = args[i];
  if (a === "--e2e") opt.e2e = true;
  else if (a === "--json") opt.json = true;
  else if (a === "--shots") opt.shots = args[++i] || "";
  else if (a === "--browser") opt.browser = args[++i] || "";
  else if (a === "-h" || a === "--help") opt.target = "";
  else if (!opt.target) opt.target = a;
}
if (!opt.target) {
  console.log(fs.readFileSync(new URL(import.meta.url), "utf8").split("*/")[0].replace(/^#!.*\n\/\*\s?/, ""));
  process.exit(1);
}
if (typeof WebSocket === "undefined") fail("Node 22 이상이 필요합니다(지금: " + process.version + ").");

const isUrl = /^https?:\/\//i.test(opt.target);
if (!isUrl && !fs.existsSync(opt.target)) fail("파일이 없습니다: " + opt.target);
const pageUrl = isUrl ? opt.target : pathToFileURL(path.resolve(opt.target)).href;
if (opt.shots) fs.mkdirSync(opt.shots, { recursive: true });

function fail(msg) { console.error("확인하지 못했습니다: " + msg); process.exit(1); }

/* ── 브라우저 찾기와 띄우기 ── */
function findBrowser() {
  const e = process.env;
  const pf = e.PROGRAMFILES || "C:\\Program Files", pf86 = e["PROGRAMFILES(X86)"] || "C:\\Program Files (x86)";
  return [
    opt.browser, e.CHROME_PATH,
    path.join(pf, "Google\\Chrome\\Application\\chrome.exe"),
    path.join(pf86, "Google\\Chrome\\Application\\chrome.exe"),
    e.LOCALAPPDATA && path.join(e.LOCALAPPDATA, "Google\\Chrome\\Application\\chrome.exe"),
    path.join(pf86, "Microsoft\\Edge\\Application\\msedge.exe"),
    path.join(pf, "Microsoft\\Edge\\Application\\msedge.exe"),
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser", "/usr/bin/microsoft-edge",
  ].find((p) => p && fs.existsSync(p));
}

class Cdp {
  constructor(ws) {
    this.ws = ws; this.n = 0; this.waiting = new Map(); this.listeners = new Set();
    ws.addEventListener("message", (e) => {
      const m = JSON.parse(e.data);
      if (m.id && this.waiting.has(m.id)) {
        const w = this.waiting.get(m.id); this.waiting.delete(m.id);
        if (m.error) w.no(new Error(m.error.message)); else w.ok(m.result);
      } else if (m.method) for (const fn of this.listeners) fn(m);
    });
  }
  send(method, params = {}, sessionId) {
    const id = ++this.n, msg = { id, method, params };
    if (sessionId) msg.sessionId = sessionId;
    return new Promise((ok, no) => { this.waiting.set(id, { ok, no }); this.ws.send(JSON.stringify(msg)); });
  }
  once(sessionId, method, ms) {
    return new Promise((ok) => {
      const fn = (m) => { if (m.method === method && m.sessionId === sessionId) { done(); ok(true); } };
      const t = setTimeout(() => { done(); ok(false); }, ms);
      const done = () => { clearTimeout(t); this.listeners.delete(fn); };
      this.listeners.add(fn);
    });
  }
}

async function openPage(cdp, url, w, h) {
  const { targetId } = await cdp.send("Target.createTarget", { url: "about:blank", newWindow: true });
  const { sessionId } = await cdp.send("Target.attachToTarget", { targetId, flatten: true });
  const s = (method, params) => cdp.send(method, params, sessionId);
  cdp.listeners.add((m) => {                    // 알림창이 떠서 멈추는 일이 없게 닫아 준다
    if (m.sessionId === sessionId && m.method === "Page.javascriptDialogOpening") s("Page.handleJavaScriptDialog", { accept: true }).catch(() => {});
  });
  await s("Page.enable");
  await s("Runtime.enable");
  await s("Emulation.setDeviceMetricsOverride", { width: w, height: h, deviceScaleFactor: 1, mobile: false });
  const loaded = cdp.once(sessionId, "Page.loadEventFired", 90000);
  await s("Page.navigate", { url });
  const ok = await loaded;
  const ev = async (expression) => {
    const r = await s("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true, userGesture: true });
    if (r.exceptionDetails) throw new Error((r.exceptionDetails.exception && r.exceptionDetails.exception.description) || r.exceptionDetails.text);
    return r.result.value;
  };
  return { s, ev, loaded: ok, w, h };
}

async function until(fn, ms, step = 250) {
  const end = Date.now() + ms;
  for (;;) {
    const v = await fn().catch(() => null);
    if (v) return v;
    if (Date.now() > end) return null;
    await sleep(step);
  }
}

/* ── 화면의 상태를 한 줄로 줄인 것. 앞뒤가 다르면 "바뀌었다" ── */
const SIG = `(() => {
  const hash = () => { let h = 2166136261; return { add(s) { for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619) >>> 0; } }, get v() { return h; } }; };
  const d = hash(), all = document.querySelectorAll("*");
  const watch = ["aria-hidden", "aria-current", "aria-selected", "open", "data-state", "data-step", "data-active", "data-index", "data-slide"];
  for (const el of all) {
    if (el.hasAttribute("data-lesson-remote") || el.id === "__lr_check_hide") continue;
    const c = el.getAttribute("class"); if (c) d.add(c);
    const s = el.getAttribute("style"); if (s) d.add(s);
    if (el.hidden) d.add("H");
    for (const a of watch) { const v = el.getAttribute(a); if (v !== null) d.add(a + "=" + v); }
    d.add("|");
  }
  d.add(String(all.length));
  const t = hash(), text = (document.body && document.body.innerText) || "";
  t.add(text);
  return { dom: d.v, text: t.v + ":" + text.length, loc: location.hash + " @" + Math.round(scrollX) + "," + Math.round(scrollY) + " " + document.title };
})()`;
const FIELDS = ["shot", "dom", "text", "loc"];
const FIELD_NAME = { shot: "화면 사진", dom: "요소 상태", text: "보이는 글", loc: "주소·스크롤" };

/* 리모컨(remote.js)의 press() 와 같은 신호 */
const PRESS = `(function (key, code) {
  var t = document.activeElement || document.body || document.documentElement;
  ["keydown", "keyup"].forEach(function (type) {
    var ev = new KeyboardEvent(type, { key: key, code: key, bubbles: true, cancelable: true, composed: true, view: window });
    try {
      Object.defineProperty(ev, "keyCode", { get: function () { return code; } });
      Object.defineProperty(ev, "which", { get: function () { return code; } });
    } catch (e) {}
    t.dispatchEvent(ev);
  });
})`;

/* 화면에 보이는 "다음" 단추 찾기(화살표 키로 안 넘어갈 때, 무엇으로 넘어가는지 알려 주려고) */
const NEXT_BUTTON = `(() => {
  const rx = /다음|넘기|next|forward|fwd|▶|→|›|»|>/i;
  for (const el of document.querySelectorAll("button, [onclick], [role=button], input[type=button]")) {
    if (el.closest("[data-lesson-remote]") || el.disabled) continue;
    const r = el.getBoundingClientRect(), st = getComputedStyle(el);
    if (r.width < 4 || r.height < 4 || r.bottom < 0 || r.top > innerHeight || r.right < 0 || r.left > innerWidth) continue;
    if (st.visibility === "hidden" || st.display === "none") continue;
    const shown = (el.innerText || el.value || el.getAttribute("aria-label") || el.title || "").trim();
    if (rx.test(shown + " " + el.id + " " + (el.getAttribute("class") || "")))
      return { x: r.left + r.width / 2, y: r.top + r.height / 2, label: shown.slice(0, 20), id: el.id || "" };
  }
  return null;
})()`;

let shotNo = 0;
function saveShot(name, png) {
  if (!opt.shots || !png) return "";
  const file = path.join(opt.shots, String(++shotNo).padStart(2, "0") + "-" + name + ".png");
  fs.writeFileSync(file, Buffer.from(png, "base64"));
  return file;
}

async function snap(page) {
  const sig = await page.ev(SIG);
  await page.s("Page.bringToFront").catch(() => {});
  const png = (await page.s("Page.captureScreenshot", { format: "png" })).data;
  return { ...sig, shot: sha(png), png };
}

/* 가만히 두었을 때 스스로 바뀌는 항목은 판정에 쓰지 않는다 */
async function baseline(page) {
  let a = await snap(page);
  for (let i = 0; ; i++) {
    await sleep(700);
    const b = await snap(page);
    const stable = FIELDS.filter((f) => a[f] === b[f]);
    if (stable.length === FIELDS.length || i >= 3) return { snap: b, stable };
    a = b;
  }
}

async function attempt(page, act, waitMs = 1200) {
  const base = await baseline(page);
  await act();
  await sleep(waitMs);
  const after = await snap(page);
  const by = base.stable.filter((f) => after[f] !== base.snap[f]);
  return { changed: by.length > 0, by, judged: base.stable, before: base.snap, after };
}

const HIDE_ON = `(() => { if (document.getElementById("__lr_check_hide")) return; const s = document.createElement("style"); s.id = "__lr_check_hide"; s.textContent = "[data-lesson-remote]{display:none!important}"; document.documentElement.appendChild(s); })()`;
const HIDE_OFF = `(() => { const s = document.getElementById("__lr_check_hide"); if (s) s.remove(); })()`;

/* ── 본 작업 ── */
async function main() {
  const exe = findBrowser();
  if (!exe) fail("크롬이나 엣지를 찾지 못했습니다. --browser 로 실행 파일 경로를 알려 주세요.");
  const profile = fs.mkdtempSync(path.join(os.tmpdir(), "lesson-remote-check-"));
  const child = spawn(exe, [
    "--headless=new", "--remote-debugging-port=0", "--user-data-dir=" + profile,
    "--no-first-run", "--no-default-browser-check", "--mute-audio", "--hide-scrollbars", "--window-size=1280,720",
    "--disable-background-timer-throttling", "--disable-backgrounding-occluded-windows", "--disable-renderer-backgrounding",
    "--autoplay-policy=no-user-gesture-required", "about:blank",
  ], { stdio: "ignore" });
  let cdp = null;
  const result = { target: opt.target, browser: path.basename(exe), verdict: "error", exit: 1 };
  const cleanup = async () => {
    try { if (cdp) await Promise.race([cdp.send("Browser.close"), sleep(1500)]); } catch {}
    try { child.kill(); } catch {}
    await sleep(300);
    for (let i = 0; i < 5; i++) { try { fs.rmSync(profile, { recursive: true, force: true }); break; } catch { await sleep(400); } }
  };
  const guard = setTimeout(async () => { console.error("확인하지 못했습니다: 5분이 지나도 끝나지 않았습니다."); await cleanup(); process.exit(1); }, 300000);

  try {
    const portFile = path.join(profile, "DevToolsActivePort");
    const lines = await until(async () => fs.existsSync(portFile) && fs.readFileSync(portFile, "utf8").trim().split(/\r?\n/).length >= 2 && fs.readFileSync(portFile, "utf8").trim().split(/\r?\n/), 30000, 150);
    if (!lines) throw new Error("브라우저가 뜨지 않았습니다: " + exe);
    const ws = new WebSocket("ws://127.0.0.1:" + lines[0] + lines[1]);
    await new Promise((ok, no) => { ws.addEventListener("open", ok); ws.addEventListener("error", () => no(new Error("브라우저에 연결하지 못했습니다."))); });
    cdp = new Cdp(ws);

    const page = await openPage(cdp, pageUrl, 1280, 720);
    if (!page.loaded) result.note = "90초 안에 다 불러오지 못해, 불러온 데까지로 확인했습니다.";
    await sleep(1500);

    /* 리모컨 한 줄이 이미 들어 있는가 */
    const hasLine = await page.ev(`!!document.querySelector('script[src*="lesson-remote/remote.js"]')`);
    const remoteLoaded = hasLine ? !!(await until(() => page.ev("!!window.__lessonRemote"), 8000)) : false;
    result.remote = { line: hasLine, loaded: remoteLoaded };
    await page.ev(HIDE_ON);                     // 리모컨의 단추가 떴다 사라지는 것이 판정에 섞이지 않게

    /* 키 입력을 듣는 곳 */
    result.keyListeners = {};
    for (const [name, expr] of [["window", "window"], ["document", "document"], ["body", "document.body"]]) {
      try {
        const r = await page.s("Runtime.evaluate", { expression: expr });
        if (!r.result.objectId) continue;
        const l = await page.s("DOMDebugger.getEventListeners", { objectId: r.result.objectId });
        let n = l.listeners.filter((x) => /^key(down|up|press)$/.test(x.type)).length;
        if (name === "window" && remoteLoaded) n -= 1;      // 리모컨 자신이 R 키를 듣는 것은 뺀다
        if (n > 0) result.keyListeners[name] = n;
      } catch {}
    }
    result.iframes = await page.ev(`document.querySelectorAll("iframe").length`);

    const synth = (key, code) => () => page.ev(`(${PRESS})(${JSON.stringify(key)}, ${code})`);
    const real = (key, code, vk, text) => async () => {
      const base = { key, code, windowsVirtualKeyCode: vk, nativeVirtualKeyCode: vk };
      await page.s("Input.dispatchKeyEvent", { type: text ? "keyDown" : "rawKeyDown", ...base, ...(text ? { text } : {}) });
      await page.s("Input.dispatchKeyEvent", { type: "keyUp", ...base });
    };
    const clickCenter = async () => {
      for (const type of ["mousePressed", "mouseReleased"]) await page.s("Input.dispatchMouseEvent", { type, x: page.w / 2, y: page.h / 2, button: "left", clickCount: 1 });
    };
    const brief = (r) => ({ changed: r.changed, by: r.by, judged: r.judged });

    /* 1) 리모컨과 같은 방식의 → / ← */
    const right = await attempt(page, synth("ArrowRight", 39));
    saveShot("처음", right.before.png);
    saveShot("오른쪽-키-뒤", right.after.png);
    result.right = brief(right);
    if (right.changed) {
      /* 첫 장면에서는 ← 로 돌아갈 곳이 없고, 첫 → 가 "시작 영상 건너뛰기"처럼 제자리 동작인 자료도 있다.
         그래서 → 를 한 번 더 눌러 안쪽으로 들어간 다음 ← 를 본다. */
      const right2 = await attempt(page, synth("ArrowRight", 39));
      saveShot("오른쪽-키-한-번-더", right2.after.png);
      result.right2 = brief(right2);
      const left = await attempt(page, synth("ArrowLeft", 37));
      saveShot("왼쪽-키-뒤", left.after.png);
      result.left = brief(left);
      result.verdict = "ok";
    } else if (!right.judged.length) {
      result.verdict = "unknown";
    } else {
      /* 2) 안 넘어가면: 무엇으로는 넘어가는지 찾아본다(사용자에게 알릴 때 쓴다) */
      result.verdict = "no";
      const others = [
        ["진짜 → 키(키보드로 직접 누른 것)", real("ArrowRight", "ArrowRight", 39)],
        ["PageDown 키", real("PageDown", "PageDown", 34)],
        ["스페이스 키", real(" ", "Space", 32, " ")],
        ["Enter 키", real("Enter", "Enter", 13, "\r")],
        ["화면 가운데 클릭", clickCenter],
        ["↓ 키", real("ArrowDown", "ArrowDown", 40)],
      ];
      result.tried = [];
      for (const [name, act] of others) {
        const r = await attempt(page, act);
        result.tried.push({ name, changed: r.changed });
        if (r.changed) { result.worksWith = name; saveShot("다른-방법-뒤", r.after.png); break; }
      }
      if (!result.worksWith) {                  // 화면에 "다음" 단추가 있는 자료
        const b = await page.ev(NEXT_BUTTON).catch(() => null);
        if (b) {
          const name = "화면의 ‘" + (b.label || "다음") + "’ 단추 누르기";
          const r = await attempt(page, async () => {
            for (const type of ["mousePressed", "mouseReleased"]) await page.s("Input.dispatchMouseEvent", { type, x: b.x, y: b.y, button: "left", clickCount: 1 });
          });
          result.tried.push({ name, changed: r.changed });
          if (r.changed) { result.worksWith = name; result.button = b; saveShot("다른-방법-뒤", r.after.png); }
        }
      }
    }

    /* 3) 리모컨 전체 시험: QR 창 → 폰 화면 → 다음 / 이전 / 마우스 */
    if (opt.e2e) result.e2e = await e2e(cdp, page, result);

    result.exit = result.verdict === "ok" ? (opt.e2e && !result.e2e.pass ? 4 : 0) : result.verdict === "no" ? 2 : 3;
  } catch (e) {
    result.verdict = "error"; result.error = String(e && e.message || e); result.exit = 1;
  }
  clearTimeout(guard);
  await cleanup();
  report(result);
  process.exit(result.exit);
}

async function e2e(cdp, page, result) {
  const out = { pass: false, steps: [] };
  const step = (name, ok, more) => { out.steps.push({ name, ok: !!ok, ...(more ? { more } : {}) }); return !!ok; };
  let room = "", db = "";
  try {
    if (!step("자료에 리모컨 한 줄이 들어 있고 불러와짐", result.remote.line && result.remote.loaded,
      !result.remote.line ? "한 줄이 없습니다. add_remote.py 로 먼저 넣으세요." : !result.remote.loaded ? "remote.js 를 불러오지 못했습니다(인터넷 연결, 또는 밖의 스크립트를 막는 설정)." : "")) return out;

    await page.ev(HIDE_OFF);
    await page.ev(`document.querySelector("[data-lesson-remote]").shadowRoot.querySelector(".tab").click()`);   // "폰 리모컨" 단추(R 키와 같은 동작)
    const url = await until(() => page.ev("window.__lessonRemote.url"), 20000);
    if (!step("QR 창이 열리고 리모컨 주소가 만들어짐", url, url || "설정(config.js)이나 QR 그리는 부분을 불러오지 못했습니다.")) return out;
    room = String(url).split("#")[1] || "";
    db = await page.ev(`(window.LESSON_REMOTE && window.LESSON_REMOTE.db) || ""`);
    await sleep(500);
    saveShot("QR-창", (await snap(page)).png);

    const phone = await openPage(cdp, url, 390, 780);
    const joined = await until(() => page.ev("window.__lessonRemote.connected === true"), 25000);
    const phoneState = await until(() => phone.ev(`document.body.dataset.state === "ok"`), joined ? 8000 : 500);
    if (!step("폰 화면이 수업 화면과 연결됨", joined && phoneState, joined && phoneState ? "" : "폰 화면의 안내: " + (await phone.ev(`document.getElementById("status").textContent`).catch(() => "?")))) {
      saveShot("폰-화면", (await snap(phone)).png);
      return out;
    }
    await sleep(2600);                          // 연결되면 QR 창이 스스로 닫힌다
    await page.ev(HIDE_ON);

    const center = (id) => phone.ev(`(() => { const r = document.getElementById(${JSON.stringify(id)}).getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; })()`);
    const tap = (id) => async () => {
      const p = await center(id);
      await phone.s("Page.bringToFront").catch(() => {});
      await phone.s("Input.dispatchMouseEvent", { type: "mousePressed", x: p.x, y: p.y, button: "left", buttons: 1, clickCount: 1 });
      await phone.s("Input.dispatchMouseEvent", { type: "mouseReleased", x: p.x, y: p.y, button: "left", clickCount: 1 });
    };

    const next = await attempt(page, tap("next"), 2500);
    saveShot("폰-다음-뒤", next.after.png);
    step("폰에서 ‘다음’ → 수업 화면이 바뀜", next.changed);
    const prev = await attempt(page, tap("prev"), 2500);
    saveShot("폰-이전-뒤", prev.after.png);
    step("폰에서 ‘이전’ → 수업 화면이 바뀜", prev.changed);

    /* 마우스 판을 문지르면 수업 화면에 화살표가 나타나는가 */
    const p = await center("pad");
    await phone.s("Page.bringToFront").catch(() => {});
    await phone.s("Input.dispatchMouseEvent", { type: "mousePressed", x: p.x - 60, y: p.y, button: "left", buttons: 1, clickCount: 1 });
    for (let i = 1; i <= 10; i++) { await phone.s("Input.dispatchMouseEvent", { type: "mouseMoved", x: p.x - 60 + i * 12, y: p.y + i * 4, button: "left", buttons: 1 }); await sleep(30); }
    await phone.s("Input.dispatchMouseEvent", { type: "mouseReleased", x: p.x + 60, y: p.y + 40, button: "left", clickCount: 1 });
    const cursor = await until(() => page.ev(`(() => { const c = document.querySelector("[data-lesson-remote]").shadowRoot.querySelector(".cur"); return c.classList.contains("show"); })()`), 5000, 150);
    await page.ev(HIDE_OFF);
    saveShot("마우스-화살표", (await snap(page)).png);
    saveShot("폰-화면", (await snap(phone)).png);
    step("폰의 마우스 판을 문지름 → 수업 화면에 화살표가 나타남", cursor);

    out.pass = out.steps.every((s) => s.ok);
  } catch (e) {
    step("시험 도중 오류", false, String(e && e.message || e));
  } finally {
    if (room && db) {                           // 시험에 쓴 방은 지운다
      try { const r = await fetch(db.replace(/\/+$/, "") + "/rooms/" + room + ".json", { method: "DELETE" }); out.roomDeleted = r.ok; } catch { out.roomDeleted = false; }
    }
  }
  return out;
}

function report(r) {
  const L = [];
  L.push("[자료] " + r.target);
  if (r.error) { L.push("[판정] 확인하지 못했습니다: " + r.error); return finish(); }
  if (r.note) L.push("  " + r.note);
  L.push("  리모컨 한 줄: " + (r.remote.line ? (r.remote.loaded ? "들어 있음(불러와짐)" : "들어 있지만 불러오지 못함") : "아직 없음"));
  const kl = Object.entries(r.keyListeners || {}).map(([k, n]) => k + " " + n + "개").join(", ");
  L.push("  키 입력을 듣는 곳: " + (kl || "찾지 못함"));
  if (r.iframes) L.push("  iframe " + r.iframes + "개 (장면이 iframe 안에 있으면 리모컨 신호가 닿지 않는다)");
  const how = (x) => x.changed ? "화면이 바뀜 (" + x.by.map((f) => FIELD_NAME[f]).join(", ") + ")" : x.judged.length ? "바뀌지 않음" : "판정 못 함(화면이 계속 움직임)";
  L.push("  → 키(리모컨이 보내는 방식): " + how(r.right));
  if (r.right2) L.push("  → 키 한 번 더: " + how(r.right2));
  if (r.left) L.push("  ← 키(리모컨이 보내는 방식): " + how(r.left));
  if (r.tried) for (const t of r.tried) L.push("  " + t.name + ": " + (t.changed ? "화면이 바뀜" : "바뀌지 않음"));
  if (r.verdict === "ok") {
    L.push("[판정] 화살표 키로 넘어갑니다. 리모컨을 넣어도 됩니다." + (r.left && !r.left.changed ? " (단, ← 키로 되돌아가는 것은 확인되지 않았습니다.)" : ""));
  } else if (r.verdict === "no") {
    L.push("[판정] 화살표 키로 넘어가지 않습니다. 이대로는 리모컨의 ‘다음/이전’이 통하지 않으니 사용자에게 알리세요."
      + (r.worksWith ? " (대신 통한 것: " + r.worksWith + (r.button && r.button.id ? ", 그 단추의 id: " + r.button.id : "") + ")"
        : " (다른 키, 화면 가운데 클릭, ‘다음’ 단추로도 바뀌지 않았습니다. 자료의 코드를 열어 무엇으로 넘기는지 찾아보세요.)"));
  } else {
    L.push("[판정] 판정하지 못했습니다. 화면이 가만히 있지 않아 앞뒤를 견줄 수 없었습니다. --shots 로 사진을 남겨 직접 보거나 브라우저에서 확인하세요.");
  }
  if (r.e2e) {
    L.push("[리모컨 시험]");
    for (const s of r.e2e.steps) L.push("  " + (s.ok ? "됨  " : "안 됨") + "  " + s.name + (s.more ? " — " + s.more : ""));
    L.push("  → " + (r.e2e.pass ? "통과: 폰으로 넘기고 마우스를 움직일 수 있습니다." : "통과하지 못했습니다."));
    if (r.e2e.roomDeleted !== undefined) L.push("  시험에 쓴 방(중계소에 잠깐 만든 것): " + (r.e2e.roomDeleted ? "지웠습니다." : "지우지 못했습니다."));
  }
  if (opt.shots) L.push("[사진] " + path.resolve(opt.shots));
  finish();

  function finish() {
    console.log(L.join("\n"));
    if (opt.json) console.log(JSON.stringify(r, null, 1));
  }
}

main();
