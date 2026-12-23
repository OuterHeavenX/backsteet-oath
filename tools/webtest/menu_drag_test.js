// Menu drag test: an emulated touch device with real CDP touch. Starts a new game, skips the intro, opens
// PAUSE > Settings and drags the list with a finger that starts ON a setting card (not in a gap), then drags it
// back, then taps a switch twice; then opens BAG and drags the Stats list from a stat row. Screenshots d01-d10:
// a drag should move the list and leave every value as it was; a tap should still flip the switch.
// Button and row positions come from touch_controls.gd, menu.gd (make_sheet sizes) and the phone captures.
// Usage: node menu_drag_test.js <url ending ?bo_debug=1> <outdir> ["<Playwright device>"]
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
  const scale = Math.min(vp.width / 640, vp.height / 360);
  const gw = vp.width / scale, gh = vp.height / scale;
  const G = (x, y) => [x * scale, y * scale];
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
  const touch = async (type, pts) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: pts.map((p, i) => ({ x: p[0], y: p[1], id: p[2] ?? i })) });
  const tap = async (gx, gy) => { const p = G(gx, gy); await touch('touchStart', [p]); await wait(70); await touch('touchEnd', []); await wait(250); };
  // a finger that lands, holds briefly like a thumb does, then slides dy game pixels in small steps
  const drag = async (gx, gy, dy) => {
    const steps = 16, p = G(gx, gy);
    await touch('touchStart', [p]); await wait(90);
    for (let i = 1; i <= steps; i++) { await touch('touchMove', [[p[0], p[1] + dy * scale * i / steps]]); await wait(18); }
    await wait(120); await touch('touchEnd', []); await wait(900);
  };
  const shot = async n => page.screenshot({ timeout: 120000, path: `${out}/${n}.png` });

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
  await tap(124, gh - 181); await wait(1200);                // New Game
  await tap(gw / 2, gh / 2 - 26);                            // slot 1
  await skipTalk(gw - 12 - 32, 8 + 12);   // SKIP: top-right corner (dialogue_box.gd SKIP_SIZE / SKIP_MARGIN)
  await wait(1000);
  // touch deck (touch_controls.gd): BAG and PAUSE sit either side of the middle of the gap between GUARD and the diamond
  const deck = Math.max(120, gh - 360), cy = gh - deck + deck / 2;
  const r = Math.min(34, Math.max(24, Math.floor((deck * 0.5 - 5) * 0.5)));
  const dx = 2 * r + 8, margin = Math.max(12, gw * 0.025), dcx = gw - margin - dx - r;
  const stickX = Math.max(64, gw * 0.11), guardX = stickX + 40 * 1.4 + 30 + r;
  const leftEdge = guardX + r + 14, rightEdge = dcx - dx - r - 14;
  const gap = Math.min(28, Math.max(18, (rightEdge - leftEdge) / 2)), mid = (leftEdge + rightEdge) / 2;
  // PAUSE sheet: make_sheet("PAUSED", 0.4, 640, 420); Settings is the left card of the third grid row
  const pw = clamp(gw - 24, 560, 640), ph = clamp(gh - 16, 300, 420), px = (gw - pw) / 2, py = (gh - ph) / 2;
  await tap(mid + gap, cy); await wait(1200);
  await shot('d01_pause');
  await tap(px + 97.5, py + 184.5); await wait(1200);
  await shot('d02_settings_top');
  // SETTINGS sheet: make_sheet("SETTINGS") 800 x 470 at most; rows at fixed heights from its top
  const sw = clamp(gw - 24, 560, 800), sh = clamp(gh - 16, 300, 470), sx = (gw - sw) / 2, sy = (gh - sh) / 2;
  const rowX = sx + 60;                                      // on the card's name, well inside the card
  await drag(rowX, sy + 281.5, -150);                        // start on "Control hints" (a switch) and slide up
  await shot('d03_settings_dragged_up');
  await drag(rowX, sy + 160, 200);                           // start on a card near the top and slide back down
  await shot('d04_settings_dragged_back');
  await tap(rowX, sy + 251.5); await wait(500);              // tap "Combat guides" (a switch): flips it
  await shot('d05_settings_tapped');
  await tap(rowX, sy + 251.5); await wait(500);              // and back
  await shot('d06_settings_tapped_back');
  await tap(sx + sw - 34.5, sy + 21.5); await wait(900);     // Back card in the header (to the pause sheet)
  await shot('d07_pause_again');
  await tap(px + pw - 34.5, py + 21.5); await wait(1200);    // Back (resume)
  await shot('d07b_closed');
  // Status & Bag: drag the Stats list from a stat row
  const mw = clamp(gw - 24, 560, 800), mh = clamp(gh - 16, 320, 470), mx = (gw - mw) / 2, my = (gh - mh) / 2;
  await tap(mid - gap, cy); await wait(1200);
  await shot('d08_status_top');
  await drag(mx + 200, my + 200, -140);
  await shot('d09_status_dragged');
  await tap(mx + mw - 42, my + 36.5); await wait(1200);
  await shot('d10_closed');
  const errs = logs.filter(l => l.includes('SCRIPT ERROR') || l.startsWith('pageerror'));
  console.log('errors:', errs.length ? errs.join(' | ') : 'none');
  await browser.close();
})();
