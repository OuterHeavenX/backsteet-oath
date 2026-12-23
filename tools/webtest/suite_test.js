// Plays one of the game's own test suites inside a browser: drawn by WebGL, in the memory of a page, at the speed of a page.
// Needs the export of scene_test.js: python3 tools/export_web.py <dir> --debug --one-file --tests
// Usage: node tools/webtest/suite_test.js <url> <suite> ['{"ONLY":"calls","COUNT":"4"}'] [minutes] [outdir] ["1024x768"]
// The object holds what would stand before the command elsewhere (game/tests/README.md). It prints what the suite says, every message
// of the engine, the page and the graphics driver that sounds like a fault, and the memory of the page; with an outdir a photograph
// every 20 seconds.
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [url, suite, env = '{}', minutes = '10', out = '', size = '1024x768'] = process.argv.slice(2);
  const [width, height] = size.split('x').map(Number);
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
  const page = await (await browser.newContext({ viewport: { width, height } })).newPage();
  const bad = new Map(), born = Date.now();
  const note = t => bad.set(t, (bad.get(t) || 0) + 1);
  let last = Date.now(), done = '', most = 0;
  await page.addInitScript(e => { window.__env = e; }, JSON.parse(env));
  page.on('pageerror', e => note('page: ' + e.message));
  page.on('crash', () => { note('PAGE CRASHED'); done = 'the page crashed'; });
  page.on('console', m => {
    const t = m.text(); last = Date.now();
    if (/^(NOTE|FAIL)|TESTS:/.test(t)) console.log(`${String(Math.round((last - born) / 1000)).padStart(5)} s  ${t.slice(0, 400)}`);
    if (/TESTS: \d+ passed/.test(t)) done = t;
    if (/ERROR|rror:|WebGL|shader|Shader/.test(t) && !/WebGL 2.0|OpenGL API|leaked|still in use|GL Driver Message|ERR_CANT_OPEN|Expected key/.test(t)) note(t.slice(0, 400));
  });
  if (out) fs.mkdirSync(out, { recursive: true });
  await page.goto(`${url}?bo_debug=1&bo_test=${suite}`);
  for (let i = 0; !done && Date.now() - born < +minutes * 60000 && Date.now() - last < 240000; i++) {
    await page.waitForTimeout(1000).catch(() => { done = 'the page is gone'; });
    if (i % 20 === 19 && !done) {
      most = Math.max(most, await page.evaluate(() => performance.memory ? performance.memory.usedJSHeapSize / 1048576 : 0).catch(() => 0));
      if (out) await page.screenshot({ timeout: 120000, path: `${out}/${suite}_${String(Math.round((Date.now() - born) / 1000)).padStart(4, '0')}.png` }).catch(e => note('photo: ' + e.message));
    }
  }
  console.log(`${suite}: ${done || 'NOT FINISHED'} after ${Math.round((Date.now() - born) / 1000)} s, at most ${Math.round(most)} MB in the page`);
  for (const [t, n] of bad) console.log(`   ${n} x ${t}`);
  await browser.close();
})();
