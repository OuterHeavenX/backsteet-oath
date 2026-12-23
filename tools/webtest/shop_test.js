// Shop purchases by touch on an emulated device: the question and Buy appear inside the shop, the shop never
// leaves the screen, and only Buy charges. Needs a DEBUG web export (the shortcut that opens a shop with $200 is
// ignored by release builds).
// Usage: node shop_test.js "<url>?bo_debug=1&bo_shop=garage" <outdir> ["<Playwright device>"]
const { chromium, devices } = require('playwright');
(async () => {
  const url = process.argv[2];
  const out = process.argv[3] || '.';
  const devName = process.argv[4] || 'iPad Pro 11 landscape';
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
  const touch = async (type, pts) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: pts.map((p, i) => ({ x: p[0], y: p[1], id: p[2] ?? i })) });
  const tap = async (gx, gy) => { const p = G(gx, gy); await touch('touchStart', [p]); await wait(70); await touch('touchEnd', []); await wait(500); };
  const shot = async n => page.screenshot({ timeout: 120000, path: `${out}/${n}.png` });
  const talk = () => { const l = logs.filter(x => x.startsWith('BO_TALK')); return l.length ? l[l.length - 1] : ''; };
  const shop = () => logs.filter(x => x.startsWith('BO_SHOP'));
  const last = re => { const l = shop().filter(x => re.test(x)); return l.length ? l[l.length - 1] : ''; };
  // the latest on-screen position of a button whose text starts with `name`
  const at = name => {
    const l = shop().filter(x => x.startsWith('BO_SHOP at ') && x.slice(x.indexOf(' ', 11) + 1).startsWith(name));
    if (!l.length) return null;
    const m = l[l.length - 1].match(/at (\d+),(\d+)/);
    return [+m[1], +m[2]];
  };
  const waitFor = async (pred, ms) => { const t = Date.now(); while (Date.now() - t < ms && !pred()) await wait(200); return pred(); };
  const ok = (what, c) => { console.log(what + ':', c ? 'OK' : 'FAIL'); return c; };
  await page.goto(url);
  const t0 = Date.now();
  while (Date.now() - t0 < 60000 && !logs.some(l => l.includes('Godot Engine'))) await wait(250);
  await wait(4000);
  console.log('device', devName, 'viewport', JSON.stringify(vp), 'game', Math.round(gw) + 'x' + Math.round(gh));
  await tap(gw / 2, gh / 2); await wait(1200);
  await tap(124, gh - 181); await wait(1200);                    // New Game
  await tap(gw / 2, gh / 2 - 26);                                // Slot 1
  await waitFor(() => talk() === 'BO_TALK open', 25000); await wait(800);
  const pfTop = (gh - 360 >= 72) ? 0 : Math.floor((gh - 360) / 2);
  for (let i = 0; i < 30 && talk() !== 'BO_TALK closed'; i++) { await tap(gw - 12 - 32, Math.max(pfTop, 0) + 8 + 12); await wait(300); }
  ok('intro skipped', await waitFor(() => talk() === 'BO_TALK closed', 5000));
  ok('the debug shortcut opened the shop', await waitFor(() => shop().some(x => x.startsWith('BO_SHOP open')) && at('Reinforced Links') !== null, 30000));
  await wait(800);
  await shot('s01_shop');
  // tap the row: the question appears in the shop
  const row = at('Reinforced Links');
  await tap(row[0], row[1]);
  ok('a tap on the row asks inside the shop', await waitFor(() => /BO_SHOP ask Upgrade Reinforced Links to tier 1 for \$\d+\?/.test(last(/^BO_SHOP (ask|answer)/)), 4000));
  await waitFor(() => at('Buy for') !== null, 3000);
  await wait(400);
  await shot('s02_asking');
  const buy = at('Buy for'), cancel = at('Cancel');
  ok('Buy sits in the detail card, away from the row', buy && buy[0] > row[0] + 150);
  // Cancel first: nothing charged
  await tap(cancel[0], cancel[1]);
  ok('Cancel answers -1 and keeps the $200', /answer -1 cash=200 /.test(last(/^BO_SHOP answer/)));
  // ask again and Buy
  await tap(row[0], row[1]);
  await waitFor(() => /^BO_SHOP ask/.test(last(/^BO_SHOP (ask|answer)/)), 4000);
  await wait(500);
  const buy2 = at('Buy for');
  await tap(buy2[0], buy2[1]);
  ok('Buy charges and the shop stays open', await waitFor(() => /BO_SHOP bought links tier 1 cash=\d+/.test(last(/^BO_SHOP bought/)), 4000));
  await wait(800);
  await shot('s03_bought');
  console.log(last(/^BO_SHOP bought/));
  console.log('errors:', logs.filter(l => /rror/.test(l)).join('\n') || 'none');
  await browser.close();
})();
