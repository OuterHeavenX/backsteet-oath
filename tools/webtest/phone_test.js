// Phone touch test: an emulated phone in landscape with real CDP multi-touch. Starts a new game, skips the intro,
// then walks with the on-screen stick while tapping PUNCH, and checks from the game's own debug log that Nico
// moved and that the fight changed, then opens the Status & Bag menu with BAG, taps a stat, switches tabs and closes
// it with Back (screenshots p05-p09). Works out button positions from touch_controls.gd and status_menu.gd.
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
  const scale = Math.min(vp.width / 640, vp.height / 360);   // stretch "expand": the short side fits
  const gw = vp.width / scale, gh = vp.height / scale;
  const G = (x, y) => [x * scale, y * scale];
  const touch = async (type, pts) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: pts.map((p, i) => ({ x: p[0], y: p[1], id: p[2] ?? i })) });
  const tap = async (gx, gy) => { const p = G(gx, gy); await touch('touchStart', [p]); await wait(70); await touch('touchEnd', []); await wait(250); };
  const shot = async n => page.screenshot({ timeout: 120000, path: `${out}/${n}.png` });
  const lastPerf = () => { const l = logs.filter(x => x.includes('BO_PERF')); return l.length ? l[l.length - 1] : ''; };
  const playerX = s => { const m = s.match(/player=(-?\d+),/); return m ? parseInt(m[1]) : NaN; };

  const talk = () => { const l = logs.filter(x => x.startsWith('BO_TALK')); return l.length ? l[l.length - 1] : ''; };
  const waitFor = async (pred, ms) => { const t = Date.now(); while (Date.now() - t < ms && !pred()) await wait(200); return pred(); };
  // skip the opening conversation: wait for its text box (the debug log says when one opens), then tap SKIP until
  // it closes. A tap that misses SKIP still lands on the box and moves the talk on, so this never gets stuck.
  const skipTalk = async (skipX, skipY) => {
    await waitFor(() => talk() === 'BO_TALK open', 25000);
    for (let round = 0; round < 3; round++) {
      await wait(600);
      for (let i = 0; i < 30 && talk() !== 'BO_TALK closed'; i++) { await tap(skipX, skipY); await wait(300); }
      await wait(1500);
      if (talk() !== 'BO_TALK open') break;
    }
    console.log('intro skipped:', talk() === 'BO_TALK closed' ? 'OK' : 'FAIL');
  };

  await page.goto(url);
  const t0 = Date.now();
  while (Date.now() - t0 < 60000 && !logs.some(l => l.includes('Godot Engine'))) await wait(250);
  await wait(4000);
  console.log('device', devName, 'viewport', JSON.stringify(vp), 'game', Math.round(gw) + 'x' + Math.round(gh));
  await tap(gw / 2, gh / 2); await wait(1200);               // title: "press any key"
  await tap(124, gh - 181); await wait(1200);                // New Game (first button of the bottom-left menu)
  await tap(gw / 2, gh / 2 - 26);                            // slot 1
  await waitFor(() => talk() === 'BO_TALK open', 25000); await wait(800);
  await shot('p01_intro');
  // deck geometry (touch_controls.gd docked layout; world.gd: the deck is at least 120 tall, trimming the sky)
  const deck = Math.max(120, gh - 360), visH = gh - deck;
  // SKIP is in the top-right corner of the screen (dialogue_box.gd SKIP_SIZE 64x24 at SKIP_MARGIN 12, 8); with the
  // deck layout the conversation layer always starts at the top of the screen
  await skipTalk(gw - 12 - 32, 8 + 12);
  await wait(1000);
  await shot('p02_fight_start');
  const perf0 = lastPerf();
  const cy = visH + deck / 2;
  const r = Math.min(34, Math.max(24, Math.floor((deck * 0.5 - 5) * 0.5)));
  const dx = 2 * r + 8, margin = Math.max(12, gw * 0.025);
  const dcx = gw - margin - dx - r;
  const stick = [Math.max(64, gw * 0.11), cy];
  const punch = [dcx - dx, cy];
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
  // Status & Bag menu by touch: BAG sits between GUARD and the diamond (touch_controls.gd); the sheet's tabs
  // and Back are at fixed offsets from its top-left corner (status_menu.gd: w, h clamped, centred)
  const STICK_R = 40, RUN_RING = 1.4;
  const guardX = stick[0] + STICK_R * RUN_RING + 30 + r;
  const leftEdge = guardX + r + 14, rightEdge = dcx - dx - r - 14;
  const gap = Math.min(28, Math.max(18, (rightEdge - leftEdge) / 2));
  const bag = [(leftEdge + rightEdge) / 2 - gap, cy];
  const mw = Math.min(800, Math.max(560, gw - 24)), mh = Math.min(470, Math.max(320, gh - 16));
  const mx = (gw - mw) / 2, my = (gh - mh) / 2;
  await tap(bag[0], bag[1]); await wait(1200);
  await shot('p05_menu_stats');
  await tap(mx + 200, my + 160); await wait(700);            // a stat row: its breakdown shows on the right
  await shot('p06_menu_stat_row');
  await tap(mx + 113.5, my + 88.5); await wait(900);         // Techniques tab
  await shot('p07_menu_techniques');
  await tap(mx + 182.5, my + 88.5); await wait(900);         // Bag tab
  await shot('p08_menu_bag');
  await tap(mx + mw - 42, my + 36.5); await wait(1200);      // Back
  await shot('p09_menu_closed');
  const errs = logs.filter(l => l.includes('SCRIPT ERROR') || l.startsWith('pageerror'));
  console.log('errors:', errs.length ? errs.join(' | ') : 'none');
  await browser.close();
})();
