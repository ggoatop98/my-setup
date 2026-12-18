// 네이버 메일로 파일(대용량 포함)을 보낸다. ego 브라우저(ego-browser CLI)에서 돈다.
// 쓰는 법: 실행 파일에서 import 한 뒤 await sendNaverMail({...}) 를 부른다. SKILL.md 참고.
// taskSpace 같은 도우미는 ego-browser nodejs 가 전역으로 넣어 준다.

export async function sendNaverMail({ to, subject, body = "", files = [], send = false, shotDir }) {
  const fs = await import("node:fs");
  const path = await import("node:path");
  if (!Array.isArray(to)) to = [to];
  if (!to.length || !to.every((a) => /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(a))) throw new Error("받는 주소가 이상하다: " + to.join(", "));
  for (const f of files) if (!fs.existsSync(f)) throw new Error("파일이 없다: " + f);
  shotDir = shotDir || path.join(path.dirname(files[0] || "{{HOME_FWD}}/ego"), "naver-send-shots");
  fs.mkdirSync(shotDir, { recursive: true });
  const stamp = new Date().toISOString().replace(/[:.]/g, "-");

  const task = await globalThis.taskSpace("naver mail send " + stamp);
  const page = task.page("p1");
  const out = { taskSpaceId: task.spaceId, sent: false };
  try {
    await page.goto("https://mail.naver.com/v2/new", { timeout: 30000 });
    await page.waitForTimeout(2500);
    const url = await page.url();
    if (/nid\.naver\.com|login/i.test(url)) {
      out.error = "LOGIN_REQUIRED";
      out.url = url;
      out.shot = await page.screenshot({ path: path.join(shotDir, `login-${stamp}.png`).replace(/\\/g, "/") });
      await task.handOff();
      return out;
    }
    await page.waitForSelector("#recipient_input_element", { state: "visible", timeout: 20000 });

    for (const a of to) {
      await page.fill("#recipient_input_element", a);
      await page.press("#recipient_input_element", "Enter");
      await page.waitForTimeout(300);
    }
    await page.fill("#subject_title", subject);

    if (body) {
      const r = await page.evaluate(() => {
        const f = [...document.querySelectorAll("iframe")].find((f) => { const r = f.getBoundingClientRect(); return r.width > 600 && r.height > 150; });
        const r = f?.getBoundingClientRect();
        return r ? { x: r.x + 60, y: r.y + 30 } : null;
      });
      if (!r) throw new Error("본문 편집기를 찾지 못했다");
      await page.mouse.click(r.x, r.y, { label: "focus mail body" });
      await page.keyboard.insertText(body);
    }

    if (files.length) {
      await page.setInputFiles("#ATTACH_LOCAL_FILE_ELEMENT_ID", files.map((f) => f.replace(/\\/g, "/")));
      await page.waitForTimeout(3000);
    }

    const check = await page.evaluate(() => ({
      subject: document.querySelector("#subject_title")?.value,
      // 받는사람 칸(입력창의 조상 중 주소가 보이는 첫 칸)에 들어간 주소만 읽는다
      recipients: (() => {
        let el = document.querySelector("#recipient_input_element");
        for (let i = 0; el && i < 6; i++, el = el.parentElement) {
          const m = (el.innerText || "").match(/[^\s@,]+@[^\s@,]+\.[A-Za-z]{2,}/g);
          if (m) return [...new Set(m)];
        }
        return [];
      })(),
      attachText: (document.body.innerText.match(/파일명[\s\S]{0,400}/) || [""])[0].slice(0, 400),
    }));
    out.check = check;
    try { out.before = await page.screenshot({ path: path.join(shotDir, `before-send-${stamp}.png`).replace(/\\/g, "/") }); } catch (e) { out.beforeShotError = String(e.message || e); }   // 캡처가 멈춰도 보내기는 계속한다

    if (!send) { out.dryRun = true; return out; }

    await page.click("button.button_write_task", { label: "send the mail" });
    // 대용량 첨부는 업로드가 끝나야 완료 화면이 나온다. 최대 30분 기다린다.
    await page.waitForFunction(() => /메일을 성공적으로 보냈습니다/.test(document.body.innerText) || /\/new\/done/.test(location.href), undefined, { timeout: 30 * 60 * 1000 });
    out.sent = true;
    try { out.after = await page.screenshot({ path: path.join(shotDir, `sent-${stamp}.png`).replace(/\\/g, "/") }); } catch {}
    return out;
  } catch (e) {
    out.error = String(e && e.message || e);
    try { out.errShot = await page.screenshot({ path: path.join(shotDir, `error-${stamp}.png`).replace(/\\/g, "/") }); } catch {}
    return out;
  }
}
