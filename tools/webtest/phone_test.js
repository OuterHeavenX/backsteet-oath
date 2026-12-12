// Phone touch test: an emulated phone in landscape with real CDP multi-touch. Starts a new game, skips the intro,
// then walks with the on-screen stick while tapping PUNCH, and checks from the game's own debug log that Nico
// moved and that the fight changed. Works out button positions from the deck layout in touch_controls.gd.
// Usage: node phone_test.js <url ending ?bo_debug=1> <outdir> ["<Playwright device>"] [deck|overlay]
const { chromium, devices } = require('playwright');
(async () => {
  const url = process.argv[2];
  const out = process.argv[3] || '.';
  const devName = process.argv[4] || 'Pixel 7 landscape';
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const ctx = await browser.newContext({ ...devices[devName] });
  const page = await ctx.newPage();
  const logs = [];
  page.on('console', m => logs.push(m.text()));
  page.on('pageerror', e => logs.push('pageerror: ' + e.message));
  const wait = ms => page.waitForTimeout(ms);
  const cdp = await ctx.newCDPSession(page);
  const vp = page.viewportSize();
  const scale = vp.height / 360;                 // phones are wider than 16:9, so the game is 360 tall
  const gw = vp.width / scale;
  const G = (x, y) => [x * scale, y * scale];
  const touch = async (type, pts) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: pts.map((p, i) => ({ x: p[0], y: p[1], id: p[2] ?? i })) });
  const tap = async (gx, gy) => { const p = G(gx, gy); await touch('touchStart', [p]); await wait(70); await touch('touchEnd', []); await wait(250); };
  const shot = async n => page.screenshot({ path: `${out}/${n}.png` });
  const lastPerf = () => { const l = logs.filter(x => x.includes('BO_PERF')); return l.length ? l[l.length - 1] : ''; };
  const playerX = s => { const m = s.match(/player=(-?\d+),/); return m ? parseInt(m[1]) : NaN; };

  await page.goto(url);
  const t0 = Date.now();
  while (Date.now() - t0 < 60000 && !logs.some(l => l.includes('Godot Engine'))) await wait(250);
  await wait(4000);
  console.log('device', devName, 'viewport', JSON.stringify(vp), 'game', Math.round(gw) + 'x360');
  await tap(gw / 2, 180); await wait(1200);                  // title: "press any key"
  await tap(124, 360 - 181); await wait(1200);               // New Game (first button of the bottom-left menu)
  await tap(gw / 2, 180 - 26); await wait(7000);             // slot 1
  await shot('p01_intro');
  // the deck trims the top of the picture: dialogue and its SKIP button sit in the visible playfield
  const deck = 112, visH = 360 - deck;
  for (let i = 0; i < 3; i++) await tap(gw / 2 + 300 - 26, visH - 18);   // SKIP
  await wait(2500);
  await shot('p02_fight_start');
  const perf0 = lastPerf();
  // deck geometry (touch_controls.gd, docked two-row layout)
  const cy = visH + deck / 2;
  const stick = [Math.max(64, gw * 0.11), cy];
  const bx = gw - Math.max(44, gw * 0.07);
  const punch = [bx - 62, cy + 29];
  const S = G(stick[0], stick[1]), P = G(punch[0], punch[1]);
  // walk right with the stick for ~2.5 s, then keep walking while tapping PUNCH with the other thumb
  await touch('touchStart', [[S[0], S[1], 0]]);
  await touch('touchMove', [[S[0] + 38 * scale, S[1], 0]]);
  await wait(1200);
  await shot('p02b_walking');
  await wait(1300);
  for (let i = 0; i < 8; i++) {
    await touch('touchStart', [[S[0] + 38 * scale, S[1], 0], [P[0], P[1], 1]]);
    await wait(70);
    // lift only the punch finger: in CDP, touchEnd always lifts every finger, so drop it with a touchMove
    await touch('touchMove', [[S[0] + 38 * scale, S[1], 0]]);
    await wait(200);
  }
  await shot('p03_fighting');
  await touch('touchEnd', []);
  await wait(5500);                                          // BO_PERF prints every 5 s
  const perf1 = lastPerf();
  await shot('p04_after');
  const x0 = playerX(perf0), x1 = playerX(perf1);
  console.log('before:', perf0);
  console.log('after: ', perf1);
  console.log('player moved by stick:', x1 - x0, x1 > x0 + 40 ? 'OK' : 'FAIL');
  console.log('touch active:', perf1.includes('touch=true') ? 'OK' : 'FAIL');
  const errs = logs.filter(l => l.includes('SCRIPT ERROR') || l.startsWith('pageerror'));
  console.log('errors:', errs.length ? errs.join(' | ') : 'none');
  await browser.close();
})();
