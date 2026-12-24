// The evenings after the story on a tablet, with a finger: the lamp map, a call, the page closed in the middle of it, the same game again.
// Usage: node after_test.js <url of a --debug build>/index.html <outdir> ["<Playwright device name>"]        needs the marks of ?bo_debug=1
const { chromium, devices } = require('playwright'); const fs = require('fs'); const path = require('path');
const url = process.argv[2] + '?bo_debug=1', out = process.argv[3] || '.', devName = process.argv[4] || 'iPad Pro 11 landscape';
const SAVE = path.join(__dirname, '../../game/tests/fixtures/saves_1_8_0/save_finished_all.json');
let failed = 0; const check = (ok, what) => { if (!ok) failed++; console.log((ok ? 'OK    ' : 'FAIL  ') + what); return ok; };
(async () => {
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
  const ctx = await browser.newContext({ ...devices[devName], deviceScaleFactor: 1 }), page = await ctx.newPage(), cdp = await ctx.newCDPSession(page);
  let logs = []; const bad = [];
  page.on('console', m => { const t = m.text(); logs.push(t); if (/SCRIPT ERROR|USER ERROR/.test(t)) bad.push(t.slice(0, 240)); if (process.env.MARKS && /^BO_(MENU|MARK|ROOM)/.test(t)) console.log('      ' + t.slice(0, 400)); });
  page.on('pageerror', e => bad.push('page: ' + e.message)); page.on('crash', () => bad.push('the page crashed'));
  const wait = ms => page.waitForTimeout(ms), vp = page.viewportSize(), scale = Math.min(vp.width / 640, vp.height / 360), gw = vp.width / scale, gh = vp.height / scale;
  const touch = (type, pts) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: pts.map((p, i) => ({ x: p[0] * scale, y: p[1] * scale, id: i })) });
  const tap = async (x, y, after = 500) => { await touch('touchStart', [[x, y]]); await wait(90); await touch('touchEnd', []); await wait(after); };
  const shot = n => page.screenshot({ timeout: 120000, path: `${out}/${n}.png` }).catch(() => {});
  const until = async (f, s) => { const t = Date.now(); while (Date.now() - t < s * 1000) { const r = f(); if (r) return r; await wait(100); } return f(); };
  const mark = (n, s) => until(() => logs.some(l => l.startsWith('BO_MARK ' + n)), s);
  const last = head => { const l = logs.filter(x => x.startsWith(head)); return l.length ? l[l.length - 1] : ''; };
  const room = () => (last('BO_ROOM').split(' ')[1] || (last('BO_PERF').match(/room=(\w+)/) || [])[1] || '');      // (the first street of a loaded game has no BO_ROOM line)
  // the menu that has come up since `from` lines ago, and one of its buttons by its words
  const menu = async (name, from, s = 40) => { const l = await until(() => logs.slice(from).filter(x => x.startsWith('BO_MENU ' + name)).pop(), s); return l ? JSON.parse(l.slice(l.indexOf('['))) : null; };
  const press = async (rows, words, after) => { const b = rows && rows.find(r => r[0].toUpperCase().includes(words.toUpperCase())); if (!b) return false; await tap(b[1], b[2], after); return true; };
  const docked = gh - 360 >= 72, cy = 360 + (gh - 360) / 2;
  const pause = async () => { const n = logs.length; for (let i = 0; i < 4; i++) { if (docked) await tap(gw / 2 + 30, cy); else await tap(gw - 22, Math.floor((gh - 360) / 2) + 22); const r = await menu('PauseMenu', n, 12); if (r) return r; } return null; };
  const store = (name, text) => page.evaluate(([name, text]) => new Promise((ok, no) => { const r = indexedDB.open('/userfs'); r.onerror = () => no('no store'); r.onsuccess = () => {
    const db = r.result, s = db.transaction(['FILE_DATA'], text ? 'readwrite' : 'readonly').objectStore('FILE_DATA'), q = s.getAllKeys(); q.onsuccess = () => {
      const f = q.result.find(k => k.endsWith(name)); if (!f) { db.close(); return ok(null); }
      if (text) { const w = s.put({ timestamp: new Date(), mode: 33206, contents: new TextEncoder().encode(text) }, f); w.onsuccess = () => { db.close(); ok(f); }; }
      else { const g = s.get(f); g.onsuccess = () => { db.close(); ok(new TextDecoder().decode(g.result.contents)); }; } }; }; }), [name, text]);
  const saved = async () => JSON.parse(await store('save_1.json')).data;
  const start = async () => { logs = []; await page.reload({ waitUntil: 'commit' }).catch(() => {}); if (!await mark('title_ready', 120)) return false; await wait(900); await page.keyboard.press('Enter', { delay: 110 }); await wait(1500);
    await page.keyboard.press('Enter', { delay: 110 }); return await mark('world_ready', 90); };

  // 1. a new game, so that the browser has a place for saves; into it goes a finished one whose evenings have begun
  await page.goto(url); if (!check(await mark('title_ready', 150), 'the title is there')) process.exit(1); await wait(900);
  for (const w of [1300, 1300, 200]) { await page.keyboard.press('Enter', { delay: 110 }); await wait(w); }
  await mark('dialogue', 60); for (let i = 0; i < 60 && !await mark('control', .1); i++) { await page.keyboard.press('Escape', { delay: 110 }); await wait(400); }
  await wait(2500);
  const d = JSON.parse(fs.readFileSync(SAVE, 'utf8')); d.data.story.flags.calls_told = true; d.data.world.room = 'oq_kettle'; d.data.world.spawn = 'x:700';
  d.data.after = { flags: { lamp_list: true }, story: { list: 1, off: 99 } };
  check(await store('save_1.json', JSON.stringify(d)), 'a finished save lies in the browser');
  check(await start(), 'it goes on where it was'); await mark('control', 40); await wait(2500); await shot('a1_street'); const cash = (await saved()).player.cash;
  // 2. the lamp map
  let n = logs.length, m = await pause(); await shot('a2_pause'); check(m, 'PAUSE opens the pause sheet'); n = logs.length;
  check(await press(m, 'lamp'), 'the hundred lamps have a card there'); let l = await menu('LampMenu', n); await shot('a3_lamps'); check(l && l.length > 10, `the map shows its lamps (${l ? l.length : 0} buttons)`);
  if (l) { await tap(l[5][1], l[5][2], 900); await shot('a4_lamp'); } await page.keyboard.press('Escape', { delay: 110 }); await wait(700); await page.keyboard.press('Escape', { delay: 110 }); await wait(900);
  // 3. a call, a few punches, and the page is gone
  const call = async () => { m = await pause(); let k = logs.length; if (!await press(m, 'call')) return ''; const b = await menu('CardBoard', k); await shot('a5_board'); if (!b) return ''; k = logs.length; await tap(b[0][1], b[0][2], 700);
    await until(() => logs.slice(k).some(x => x.startsWith('BO_ROOM')), 60); await wait(6000); return room(); };
  const where = await call(); check(where !== '', `a call leads into the street (${where})`);
  const punch = docked ? [gw - Math.max(44, gw * .07) - 62, cy + 29] : [gw - 122, Math.floor((gh - 360) / 2) + 300];
  for (let i = 0; i < 14; i++) await tap(punch[0], punch[1], 260); await shot('a6_fight');
  check(await start(), 'the page was closed in the middle of the call, and the game loads'); await mark('control', 60); await wait(2500); await shot('a7_again');
  await until(room, 20); let s = await saved(); check(room() !== '' && s.player.cash >= cash && !(s.after.calls && s.after.calls.on), `he stands in ${room()} with all his money ($${s.player.cash})`);
  // 4. another call, and this time he hangs up
  const again = await call(); check(again !== '', `the next call (${again})`); m = await pause(); await shot('a8_pause'); n = logs.length;
  const quit = m && m.find(r => /hang|leave|give/i.test(r[0]) && !/title/i.test(r[0])); check(quit, `the pause sheet offers to end it (${quit ? quit[0] : JSON.stringify(m)})`);
  if (quit) { await tap(quit[1], quit[2], 900); const c = await menu('ConfirmMenu', n, 25); await shot('a9_ask'); check(c, 'it asks once more'); n = logs.length; if (c) await press(c, c[c.length - 1][0], 600);
    check(await until(() => logs.slice(n).some(x => x.startsWith('BO_ROOM')), 60), `without a sheet he stands in the street again (${room()})`); }
  await wait(2500); await shot('a10_after'); m = await pause(); check(m && m.some(r => /lamp/i.test(r[0])), 'afterwards the evening is his again');
  check(!bad.length, 'no script error' + (bad.length ? ':\n' + [...new Set(bad)].slice(0, 6).join('\n') : ''));
  const mem = await page.evaluate(() => performance.memory ? Math.round(performance.memory.usedJSHeapSize / 1048576) : -1); console.log(`AFTERWEB: ${failed} failed, ${mem} MB in the page`); await browser.close(); process.exit(failed ? 1 : 0);
})().catch(e => { console.log('FAILED', e); process.exit(1); });
