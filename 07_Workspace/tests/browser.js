// Use the workspace the way a person does: ask, teach, correct, reload, then open the individual skills.
// node tests/browser.js [folder for screenshots]     needs Node with Playwright, and PYTHON if python3 lacks the requirements
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const { mkdtempSync } = require('fs');
const { tmpdir } = require('os');
const path = require('path');
const shots = process.argv[2], port = 8790 + Math.floor(Math.random() * 100), origin = `http://127.0.0.1:${port}`;
const gcd = (a, b) => (b ? gcd(b, a % b) : a), lcm = (a, b) => a * b / gcd(a, b);
const ask = (a, b) => `What is the least common multiple of ${a} and ${b}?`;
const BLANK = ['problem', 'investigate', 'construct', 'compose', 'diagnose', 'generations', 'campaigns', 'projects', 'discover', 'repair', 'decide', 'translate', 'pilots', 'reason', 'mechanisms'];
const check = (ok, text) => { if (!ok) throw new Error(text); console.log('ok  ' + text); };

async function conversation(page) {
  await page.waitForSelector('#say');
  await page.fill('#say', ask(12, 18)); await page.keyboard.press('Enter');
  await page.waitForSelector('#teach', { timeout: 20000 });
  check(true, 'an unknown request asks for worked examples');
  for (let i = 0; i < 7; i++) await page.click('[data-action=moreRows]:not(form *)');
  const pairs = [[4, 6], [10, 15], [7, 3], [8, 12], [9, 6], [21, 14], [5, 11], [16, 24], [30, 45], [13, 26]];
  for (const [i, [a, b]] of pairs.entries()) {
    await page.fill(`#teach [data-row="${i}"][data-side="0"]`, ask(a, b));
    await page.fill(`#teach [data-row="${i}"][data-side="1"]`, String(lcm(a, b)));
  }
  await page.click('[data-action=teach]');
  // It may answer at once, or say it is not yet sure enough and offer its best guess.
  await page.waitForSelector('.said, [data-action=settle]', { timeout: 60000 });
  if (!await page.locator('.said').count()) await page.click('[data-action=settle]');
  await page.waitForSelector('.said', { timeout: 60000 });
  check((await page.textContent('.said')).includes('36'), 'the same request is finished once the method is learned');
  await page.click('[data-action=right]'); await page.waitForTimeout(500);
  await page.reload(); await page.waitForSelector('#say');
  const before = await page.locator('.said').count();
  await page.fill('#say', ask(14, 35)); await page.keyboard.press('Enter');
  await page.waitForFunction(n => document.querySelectorAll('.said').length > n, before, { timeout: 30000 });
  check((await page.locator('.said').last().textContent()).includes('70'), 'a later request after a reload needs no teaching');
}

async function skill(page, name, width) {
  await page.click('#header [data-action="search"]');
  await page.fill('#query', 'eic.' + name);
  await page.click(`dialog [data-value="eic.${name}"]`);
  await page.waitForSelector('#submit');
  if (await page.locator('#field-project').count()) await page.fill('#field-project', 'browser' + width);
  await page.click('#submit');
  await page.waitForFunction(() => { const c = document.querySelector('.canvasBody .testline'); return c && c.textContent.trim(); }, null, { timeout: 60000 });
  const wide = await page.evaluate(() => document.documentElement.scrollWidth > innerWidth);
  check(!wide, `${width} ${name}: ${(await page.textContent('.canvasBody .testline')).trim().slice(0, 90)}`);
}

(async () => {
  const root = path.resolve(__dirname, '..');
  const server = spawn(process.env.PYTHON || 'python3', ['-m', 'uvicorn', 'bridge.server:app', '--port', String(port), '--log-level', 'warning'],
    { cwd: root, env: { ...process.env, EIC_STATE_DIR: mkdtempSync(path.join(tmpdir(), 'eic-browser-')) }, stdio: ['ignore', 'inherit', 'inherit'] });
  let browser;
  try {
    for (let i = 0; ; i++) {
      try { if ((await fetch(origin)).ok) break; } catch (e) { if (i > 80) throw e; }
      await new Promise(r => setTimeout(r, 250));
    }
    browser = await chromium.launch();
    await Promise.all([[1440, 900], [390, 844]].map(async ([width, height]) => {
      const page = await browser.newPage({ viewport: { width, height }, hasTouch: width < 800 }), errors = [];
      page.on('pageerror', e => errors.push(e.message)); page.on('console', m => m.type() === 'error' && errors.push(m.text()));
      await page.goto(origin);
      if (width > 800) await conversation(page);
      else await page.waitForSelector('#say');
      if (shots) await page.screenshot({ path: path.join(shots, `ask-${width}.png`) });
      for (const name of BLANK) {
        await skill(page, name, width);
        if (shots) await page.screenshot({ path: path.join(shots, `${name}-${width}.png`) });
      }
      check(!errors.length, `${width} no errors in the page ${errors.join(' | ').slice(0, 300)}`);
    }));
  } finally {
    if (browser) await browser.close();
    server.kill();
  }
})().catch(e => { console.log('FAILED', e.message.slice(0, 600)); process.exitCode = 1; });
