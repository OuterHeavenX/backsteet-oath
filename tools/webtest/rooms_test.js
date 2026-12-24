// Walks through rooms in the browser and reports what each one costs: time to build it, texture memory, frame rate.
// Needs a DEBUG web export (release builds ignore the shortcut). Software WebGL: compare builds with each other, the
// absolute numbers say nothing about a real tablet.
// Usage: node tools/webtest/rooms_test.js "<url>" <outdir> room[,room...] ["<Playwright device>"]
// SLOW=3 gives a busy computer three times as long to reach the next room.
// SAVE=<save.json> walks with that game instead of a new one: game/tests/fixtures/saves_1_8_0/save_finished_all.json sees every street.
// "cm_gate~" goes there as through an exit: with BLOCK_PACK the test then takes the offer to stay where he is, looks whether the
// game goes on in the old street, and does not wait for the room.
const { chromium, devices } = require('playwright');
const fs = require('fs');

// The saves of the page lie in its IndexedDB. A new game is begun in a page of its own, so that the file is there, and then replaced.
async function put_in(ctx, url, text, slow) {
  const p = await ctx.newPage(), marks = {};
  p.on('console', m => { const k = /BO_MARK (\w+)/.exec(m.text()); if (k) marks[k[1]] = 1; });
  const until = async (n, s) => { const t = Date.now(); while (!marks[n] && Date.now() - t < s * 1000 * slow) await p.waitForTimeout(100); if (!marks[n]) throw 'no ' + n; };
  await p.goto(`${url}?bo_debug=1`);
  await until('title_ready', 60);
  await p.waitForTimeout(800);
  for (let i = 0; i < 3; i++) { await p.keyboard.press('Enter', { delay: 110 }); await p.waitForTimeout(1200 * slow); }
  await until('world_ready', 60);
  for (let i = 0; ; i++) {
    await p.waitForTimeout(1500);
    const done = await p.evaluate(text => new Promise(ok => {
      const r = indexedDB.open('/userfs');
      r.onsuccess = () => {
        const s = r.result.transaction(['FILE_DATA'], 'readwrite').objectStore('FILE_DATA'), q = s.getAllKeys();
        q.onsuccess = () => {
          const f = q.result.find(k => k.endsWith('save_1.json'));
          if (!f) { r.result.close(); return ok(false); }
          s.put({ timestamp: new Date(), mode: 33206, contents: new TextEncoder().encode(text) }, f).onsuccess = () => { r.result.close(); ok(true); };
        };
      };
    }), text);
    if (done) break;
    if (i > 40) throw 'the new game was not saved';
    await p.keyboard.press('Escape', { delay: 110 });
  }
  await p.close();
}

(async () => {
  const [url, out, rooms] = process.argv.slice(2);
  const devName = process.argv[5] || 'iPad Pro 11 landscape';
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const ctx = await browser.newContext({ ...devices[devName] });
  const slow = +(process.env.SLOW || 1);
  if (process.env.SAVE) await put_in(ctx, url, fs.readFileSync(process.env.SAVE, 'utf8'), slow);
  const page = await ctx.newPage();
  const logs = [], born = Date.now();
  const list = rooms.split(',');
  page.on('console', m => logs.push(m.text()));
  // with the stack and the last mark before it: a fault inside the engine names no place by itself
  page.on('pageerror', e => logs.push(`pageerror: ${e.message} after ${Date.now() - born} ms, behind "${logs[logs.length - 1]}"\n${e.stack || ''}`));
  const wait = ms => page.waitForTimeout(ms);
  // what the page itself holds (the engine, every file of the game that has arrived, sounds) and what the graphics process holds, in MB. Linux only
  const cdp = await browser.newBrowserCDPSession();
  const held = async () => {
    const all = (await cdp.send('SystemInfo.getProcessInfo')).processInfo, mb = {};
    for (const p of all) {
      try { const m = /VmRSS:\s+(\d+)/.exec(fs.readFileSync(`/proc/${p.id}/status`, 'utf8')); mb[p.type] = Math.max(mb[p.type] || 0, Math.round(m[1] / 1024)); } catch (e) { }
    }
    return `${mb.renderer || '?'} + ${mb.GPU || '?'}`;
  };
  const holds = [];
  // BLOCK_PACK=<seconds>: the later files of the web version cannot be reached for that long (a picture of the wait is taken)
  const block = +(process.env.BLOCK_PACK || 0) * 1000;
  let refused = 0;
  if (block) await page.route(/later\d*\.pck/, r => { if (Date.now() - born < block) { refused++; r.abort(); } else r.continue(); });
  const waitFor = async (pred, ms) => { const t = Date.now(); while (Date.now() - t < ms * slow && !pred()) await wait(150); return pred(); };
  const talk = () => { const l = logs.filter(x => x.startsWith('BO_TALK')); return l.length ? l[l.length - 1] : ''; };
  await page.goto(`${url}?bo_debug=1&bo_rooms=${rooms}`);
  const vp = page.viewportSize(), k = Math.min(vp.width / 640, vp.height / 360), gw = vp.width / k, gh = vp.height / k;
  const tap = async (x, y) => { await page.touchscreen.tap(x * k, y * k); await wait(500); };
  await waitFor(() => logs.some(l => l.includes('BO_MARK title_ready')), 60000);
  await wait(500);
  holds.push(`title ${await held()}`);
  if (process.env.SAVE) {
    for (let i = 0; i < 2; i++) { await page.keyboard.press('Enter', { delay: 110 }); await wait(1200 * slow); }      // ENTER, Continue
    if (!await waitFor(() => logs.some(l => l.includes('BO_MARK world_ready')), 60000)) throw 'the save does not start';
  } else {
    await tap(gw / 2, gh / 2); await wait(900);
    await tap(124, gh - 181); await wait(900);                   // New Game
    await tap(gw / 2, gh / 2 - 26);                              // Slot 1
    await waitFor(() => talk() === 'BO_TALK open', 25000); await wait(500);
  }
  const top = gh - 360 >= 72 ? 0 : Math.floor((gh - 360) / 2);
  for (let i = 0; i < 30 && (process.env.SAVE ? talk() === 'BO_TALK open' : talk() !== 'BO_TALK closed'); i++) { await tap(gw - 44, Math.max(top, 0) + 20); }
  if (block && await waitFor(() => logs.some(l => l.includes('BO_MARK pack_wait')), 60000)) {
    await wait(1500); await page.screenshot({ timeout: 120000, path: `${out}/web_waiting.png` });
  }
  for (const r of list) {
    if (r.endsWith('~') && block) {
      if (!await waitFor(() => logs.some(l => l.includes('BO_MARK pack_offer')), 60000)) { console.log(r, 'NO OFFER TO STAY'); break; }
      await wait(600); await page.screenshot({ timeout: 120000, path: `${out}/web_offer.png` });
      await tap(gw / 2, gh / 2 + 20); await wait(1500);
      const n = logs.length;
      await page.keyboard.down('d'); await wait(12000); await page.keyboard.up('d');
      await page.screenshot({ timeout: 120000, path: `${out}/web_stayed.png` });
      console.log('stayed:', logs.slice(n).filter(l => l.startsWith('BO_PERF')).join(' | ') || 'NO SIGN OF LIFE');
      continue;
    }
    const seen = () => logs.filter(l => l.startsWith(`BO_ROOM ${r} `)).length > (r === 'oq_kettle' ? 1 : 0);
    if (!await waitFor(seen, 40000)) { console.log(r, 'NOT REACHED'); break; }
    await wait(2600);
    holds.push(`${r} ${await held()}`);
    await page.screenshot({ timeout: 120000, path: `${out}/web_${r}.png` });
    for (let i = 0; i < 12 && talk() === 'BO_TALK open'; i++) await tap(gw - 44, Math.max(top, 0) + 20);
  }
  fs.writeFileSync(`${out}/log.txt`, logs.join('\n'));
  const mem = await page.evaluate(() => performance.memory ? Math.round(performance.memory.usedJSHeapSize / 1048576) : -1);
  console.log(logs.filter(l => /^BO_ROOM|^BO_PERF|pack_ready|pack_part|MARK song|did not arrive/.test(l)).join('\n'));
  if (block) console.log('later files refused', refused, 'times');
  // what the graphics driver says, each message once; that a photograph made it wait (ReadPixels) is the test's own doing, and so is
  // the browser's "too many errors" when nothing else was said
  const gl = new Map();
  for (const l of logs) if (/WebGL|GL_|INVALID_/.test(l) && !/ReadPixels|too many errors|Using Device/.test(l)) { const k = l.replace(/0x[0-9a-f]+/g, '..').slice(0, 200); gl.set(k, (gl.get(k) || 0) + 1); }
  console.log('graphics driver:', [...gl].map(([k, n]) => `${n} x ${k}`).join(' / ') || `nothing (${logs.filter(l => /ReadPixels/.test(l)).length} waits for photographs)`);
  console.log('page + graphics process, MB:', holds.join(' | '));
  console.log('js_heap_mb', mem, '| errors:', logs.filter(l => /rror/.test(l) && !/too many errors/.test(l)).join(' / ') || 'none');
  await browser.close();
})();
