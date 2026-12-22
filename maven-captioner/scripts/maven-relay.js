// Relay helpers for Maven Oberon captioning (omp eval, JS). Drives the user's own
// browser through the omp relay; no CDP port needed.
//   const M = await import(process.env.HOME + "/.agents/skills/maven-captioner/scripts/maven-relay.js");
//   const mv = await M.attach(browser);          // binds tab "maven_nb"
//   await M.status(mv)  -> { unit, elapsed, page }
// The caption form lives in the srcdoc iframe; the outer page holds Skip/Release/Report.

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const DETAILED_PH = "Write your detailed caption here…";
const SHORT_PH = "Write your short caption here…";

export async function attach(browser) {
  try {
    return browser.tab("maven_nb");
  } catch {
    const t = (await browser.targets()).find((x) => /appen-maven/.test(x.url));
    if (!t) throw new Error("no Maven tab open in the browser");
    return browser.open({ name: "maven_nb", app: "relay", target: t.target || t.url, persist: true });
  }
}

const frame = (mv) => mv.frame("about:srcdoc");

// page: "unit" | "ready" (Get Next Unit) | "dashboard" | "load_error" | "loading"
export async function status(mv) {
  const t = await mv.text();
  const unit = t.match(/Unit ([0-9a-f-]{36})/)?.[1] || null;
  const el = t.match(/TIME\s+(\d+):(\d\d)/);
  const elapsed = el ? +el[1] * 60 + +el[2] : null;
  const page = /didn't load completely/.test(t) ? "load_error"
    : unit ? "unit"
    : /Get Next Unit/.test(t) ? "ready"
    : /IN PROGRESS|REVIEWED WORK/.test(t) ? "dashboard"
    : "loading";
  return { unit, elapsed, page, session: +(t.match(/Session (\d+)/)?.[1] ?? NaN) };
}

// Bring a unit on screen: Continue on the dashboard, Get Next Unit, or the page's Reload.
export async function openUnit(mv, tries = 25) {
  for (let i = 0; i < tries; i++) {
    const s = await status(mv);
    if (s.page === "unit") {
      try { if (await frame(mv).evaluate(() => document.querySelectorAll("textarea").length)) return s; } catch {}
    }
    if (s.page === "ready") await mv.click("text/Get Next Unit").catch(() => {});
    else if (s.page === "load_error") await mv.click("text/Reload").catch(() => {});
    else if (s.page === "dashboard") await mv.click("text/Continue").catch(() => {});
    await sleep(3000);
  }
  throw new Error("unit did not load");
}

// Unit content: AI reference text, image URL and load state, field values.
export async function read(mv) {
  return frame(mv).evaluate(() => {
    const img = [...document.querySelectorAll("img")].find((i) => /amazonaws|\.jpe?g|\.png|\.webp|\.avif/i.test(i.currentSrc || i.src));
    const body = document.body.innerText;
    const a = body.indexOf("AI-ASSISTED REFERENCE");
    const b = body.indexOf("Please indicate if you find any issue");
    return {
      image: img ? { src: img.currentSrc || img.src, w: img.naturalWidth, h: img.naturalHeight, loaded: img.complete && img.naturalWidth > 0 } : null,
      reference: a >= 0 ? body.slice(a, b > a ? b : a + 1500).trim() : null,
      detailed: [...document.querySelectorAll("textarea")].find((t) => t.placeholder === "Write your detailed caption here…")?.value ?? null,
      short: [...document.querySelectorAll("textarea")].find((t) => t.placeholder === "Write your short caption here…")?.value ?? null,
      tags: [...document.querySelectorAll("input[type=checkbox]")].map((c) => ({ label: c.parentElement.innerText.trim(), checked: c.checked })),
    };
  });
}

// Save the task image (fetched inside the page with its cookies) to a local file for viewing.
export async function saveImage(mv, path) {
  const b64 = await frame(mv).evaluate(async () => {
    const img = [...document.querySelectorAll("img")].find((i) => /amazonaws|\.jpe?g|\.png|\.webp|\.avif/i.test(i.currentSrc || i.src));
    if (!img || !img.naturalWidth) return null;
    const c = document.createElement("canvas");
    c.width = img.naturalWidth; c.height = img.naturalHeight;
    try { c.getContext("2d").drawImage(img, 0, 0); return c.toDataURL("image/png").split(",")[1]; } catch { return "TAINTED"; }
  });
  if (!b64) return { ok: false, reason: "image not loaded" };
  if (b64 === "TAINTED") {
    const src = (await read(mv)).image.src;
    const r = await fetch(src);
    const buf = Buffer.from(await r.arrayBuffer());
    if (!r.ok || buf.slice(0, 5).toString() === "<?xml") return { ok: false, reason: `fetch ${r.status}: ${buf.slice(0, 200)}` };
    await Bun.write(path, buf);
    return { ok: true, path };
  }
  await Bun.write(path, Buffer.from(b64, "base64"));
  return { ok: true, path };
}

async function setTextarea(mv, placeholder, value) {
  await frame(mv).evaluate((p) => {
    const t = [...document.querySelectorAll("textarea")].find((x) => x.placeholder === p);
    t.focus(); t.select();
  }, placeholder);
  await mv.run(async ({ page }, v) => { await page.keyboard.sendCharacter(v); await page.keyboard.press("Tab"); }, { args: [value] });
  await sleep(400);
  return frame(mv).evaluate((p) => [...document.querySelectorAll("textarea")].find((x) => x.placeholder === p).value, placeholder);
}

// issue: "N" (no issue) or "Y". tags: labels to tick, e.g. ["PII/PHI"].
export async function fill(mv, { detailed, short, issue = "N", tags = [] }) {
  const o = await mv.observe();
  const radio = o.elements.find((e) => e.role === "radio" && (issue === "N" ? /^No/ : /^Yes/).test(e.name));
  await mv.id(radio.id).click();
  for (const label of tags) {
    const cb = o.elements.find((e) => e.role === "checkbox" && e.name === label);
    if (cb) await mv.id(cb.id).check();
  }
  const d = await setTextarea(mv, DETAILED_PH, detailed);
  const s = await setTextarea(mv, SHORT_PH, short);
  return { detailedOk: d === detailed, shortOk: s === short, words: { detailed: detailed.trim().split(/\s+/).length, short: short.trim().split(/\s+/).length } };
}

async function verdictText(F) {
  const t = await F.evaluate(() => document.body.innerText);
  const i = t.indexOf("Validate Captions");
  return i < 0 ? "" : t.slice(i, i + 900).split("Describe the visible")[0].trim();
}

// Click Validate Captions and wait for the verdict.
// -> { valid, retryable, message }. retryable = provider/auth error (validation never ran).
// A verdict from an earlier run stays on the page until the new run starts, so text equal to
// the pre-click text counts only after the page was seen to change.
export async function validate(mv, timeoutMs = 120000) {
  const F = frame(mv);
  const before = await verdictText(F);
  await F.evaluate(() => [...document.querySelectorAll("button")].find((b) => /Validate Captions/.test(b.innerText)).click());
  const end = Date.now() + timeoutMs;
  let changed = false;
  while (Date.now() < end) {
    const seg = await verdictText(F);
    changed ||= seg !== before;
    if (changed && !/Validating/.test(seg) && /✅|❌|⚠️/.test(seg)) {
      return { valid: /✅/.test(seg), retryable: /Validation did not complete|Error 4\d\d|Error 5\d\d/.test(seg), message: seg.replace(/^Validate Captions\s*/, "") };
    }
    await sleep(changed ? 1000 : 100);
  }
  return { valid: false, retryable: true, message: changed ? "timeout waiting for validation" : "no new verdict appeared after the click" };
}

// Wait until at least minSeconds elapsed on the unit, then click Submit once.
// status is null when no submit POST from this click was seen; it never reports an earlier unit's POST.
export async function submit(mv, minSeconds = 180) {
  for (;;) {
    const s = await status(mv);
    if (s.elapsed !== null && s.elapsed >= minSeconds) break;
    await sleep(5000);
  }
  const F = frame(mv);
  const btn = await F.evaluate(() => { const b = document.querySelector("#submit-btn"); return b ? { disabled: b.disabled, text: b.innerText.trim() } : null; });
  if (!btn) throw new Error("#submit-btn not found");
  if (btn.disabled) throw new Error("Submit is disabled: " + btn.text);
  const isSubmit = (r) => /\/submit$/.test(r.url) && r.method === "POST";
  const lastSeq = Math.max(0, ...(await mv.requests()).filter(isSubmit).map((r) => r.seq));
  await F.evaluate(() => document.querySelector("#submit-btn").click());
  let req;
  for (let i = 0; i < 30 && req?.status == null; i++) {
    await sleep(1000);
    req = (await mv.requests()).filter((r) => isSubmit(r) && r.seq > lastSeq).at(-1);
  }
  return { status: req?.status ?? null, after: await status(mv) };
}

// Outer-page Skip. Confirms with the skip POST.
export async function skip(mv) {
  const o = await mv.observe();
  const b = o.elements.find((e) => e.role === "button" && /Skip/.test(e.name));
  await mv.id(b.id).click();
  for (let i = 0; i < 15; i++) {
    await sleep(2000);
    if (!/Skipping/.test(await mv.text())) break;
  }
  const req = (await mv.requests()).filter((r) => /\/skip$/.test(r.url) && r.method === "POST").at(-1);
  return { status: req?.status ?? null };
}
