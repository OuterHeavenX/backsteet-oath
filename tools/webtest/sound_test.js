// How sounds are played in the browser version: checks the correction in game/scripts/core/web_sound.gd from inside the page.
// Works with debug and release exports. The page's own clock of sound runs in real time, however slow the picture is.
// Usage: node tools/webtest/sound_test.js "<url>" ["<Playwright device>"]
const { chromium, devices } = require('playwright');
(async () => {
  const url = process.argv[2], devName = process.argv[3] || 'iPad Pro 11 landscape';
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
  const ctx = await browser.newContext({ ...devices[devName] });
  const page = await ctx.newPage();
  const logs = [], errors = [];
  let good = 0, bad = 0;
  const check = (ok, text) => { if (ok) good++; else { bad++; console.log('FAIL', text); } };
  page.on('console', m => logs.push(m.text()));
  page.on('pageerror', e => errors.push(e.message));
  // the engine keeps its sound objects to itself: this copy of the page shows them to the test
  await page.route(/index\.js/, async r => {
    const got = await r.fetch(), body = await got.text();
    const shown = body.replace('var GodotAudio={', 'var GodotAudio=window.__GA={');
    if (shown === body) console.log('the engine\'s sound objects were not found in index.js');
    await r.fulfill({ response: got, body: shown });
  });
  const wait = ms => page.waitForTimeout(ms);
  const waitFor = async (pred, ms) => { const t = Date.now(); while (Date.now() - t < ms) { if (await pred()) return true; await wait(200); } return false; };
  await page.goto(`${url}?bo_debug=1`);
  const vp = page.viewportSize();
  await waitFor(() => logs.some(l => l.includes('title_ready')), 90000);
  check(logs.some(l => l.includes('sounds_mended')), 'the correction is in: ' + logs.filter(l => l.includes('sounds_')).join(' '));
  await wait(500);
  await page.touchscreen.tap(vp.width / 2, vp.height / 2);
  // the title song: the one node whose sound is longer than 20 s
  const song = () => page.evaluate(() => {
    for (const [id, n] of window.__GA.sampleNodes) {
      const b = n.getSample()._audioBuffer;
      if (b && b.duration > 20) return { id, at: n.getPlaybackPosition(), now: window.__GA.ctx.currentTime, long: b.duration, loop: n._source.loop, paused: n.isPaused, shared: n._source.buffer === b };
    }
    return null;
  });
  check(await waitFor(song, 60000), 'the title song plays');
  const ahead = (a, b) => ((b.at - a.at + a.long) % a.long) - ((b.now - a.now) % a.long);       // 0 = it ran on as it should
  let a = await song(); await wait(3000); let b = await song();
  check(b.now - a.now > 2 && Math.abs(ahead(a, b)) < 0.05, `it runs with the clock: ${JSON.stringify([a, b])}`);
  check(a.loop && a.shared, 'it loops by itself and has not been copied');
  // "go on" to a song that is playing changes nothing
  await page.evaluate(id => window.__GA.sample_set_pause(id, false), a.id);
  a = b; await wait(1000); b = await song();
  check(b && Math.abs(ahead(a, b)) < 0.05, `"go on" leaves it alone: ${JSON.stringify([a, b])}`);
  // stands still, and goes on from there
  await page.evaluate(id => window.__GA.sample_set_pause(id, true), a.id);
  a = await song(); await wait(2000); b = await song();
  check(a.paused && Math.abs(b.at - a.at) < 0.01, `it stands still: ${JSON.stringify([a, b])}`);
  let c = await page.evaluate(id => {
    window.__GA.sample_set_pause(id, false);
    const n = window.__GA.sampleNodes.get(id);
    return { at: n.getPlaybackPosition(), now: window.__GA.ctx.currentTime, long: n._long };
  }, a.id);
  await wait(1500); let d = await song();
  check(Math.abs(c.at - b.at) < 0.05 && Math.abs(ahead(c, d)) < 0.05 && d.loop, `and goes on from there: ${JSON.stringify([b, c, d])}`);
  // over the end: from half a second before it into the beginning, with the same source
  const over = await page.evaluate(async id => {
    const n = window.__GA.sampleNodes.get(id), nap = ms => new Promise(r => setTimeout(r, ms));
    window.__GA.sample_set_pause(id, true);
    n._at = n._long - 0.5;
    window.__GA.sample_set_pause(id, false);
    const src = n._source, t = window.__GA.ctx.currentTime;
    while (window.__GA.ctx.currentTime - t < 2) await nap(50);
    return { same: n._source === src, at: n.getPlaybackPosition(), gone: window.__GA.ctx.currentTime - t };
  }, a.id);
  check(over.same && Math.abs(over.at - (over.gone - 0.5)) < 0.05, `over its end without a gap: ${JSON.stringify(over)}`);
  // twice as fast, and back
  const fast = await page.evaluate(async id => {
    const n = window.__GA.sampleNodes.get(id), nap = ms => new Promise(r => setTimeout(r, ms)), T = () => window.__GA.ctx.currentTime;
    const p0 = n.getPlaybackPosition(), t0 = T();
    n.setPitchScale(2);
    while (T() - t0 < 1) await nap(30);
    const t1 = T(); n.setPitchScale(1);
    while (T() - t1 < 1) await nap(30);
    return n.getPlaybackPosition() - p0 - (2 * (t1 - t0) + (T() - t1));
  }, a.id);
  check(Math.abs(fast) < 0.08, `its pace counts: ${fast}`);
  // short sounds go away when they have ended (menus click)
  for (let i = 0; i < 4; i++) { await page.keyboard.press('ArrowDown'); await wait(250); }
  await wait(3000);
  const left = await page.evaluate(() => [...window.__GA.sampleNodes.values()].filter(n => n.getSample()._audioBuffer.duration < 5).length);
  check(left === 0, `${left} short sounds never ended`);
  check(errors.length === 0, 'page errors: ' + errors.join(' / '));
  console.log(`SOUND TEST: ${good} passed, ${bad} failed`);
  await browser.close();
  process.exit(bad ? 1 : 0);
})();
