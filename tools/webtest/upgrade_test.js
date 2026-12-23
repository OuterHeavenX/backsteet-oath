// upgrade_test.js <old export> <new export> <outdir> [<save.json> ..]
//   Does a game survive an update? The old export starts a new game in the page, the game saves it by itself; then the new export is served at the
//   same address, the page is loaded again, and "Continue" has to go on from there. Every further file (game/tests/fixtures/saves_*/..) takes the
//   place of the save in slot 1 and is continued as well. Both folders are exports with --debug (it waits for the lines BO_MARK); this script
//   serves them itself. Pictures of the title and the world land in <outdir>. Ends with "upgrade: ok" or says what went wrong, exit code 1.
const { chromium, devices } = require('playwright');
const fs = require('fs'), http = require('http'), path = require('path');

const [, , OLD, NEW, OUT, ...SAVES] = process.argv;
if (!OUT) {
  console.log(fs.readFileSync(__filename, 'utf8').split('\n').filter(l => l.startsWith('//')).join('\n'));
  process.exit(2);
}
fs.mkdirSync(OUT, { recursive: true });
const SLOW = +(process.env.SLOW || 1);                                      // SLOW=3 on a busy computer

let root = path.resolve(OLD);
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.wasm': 'application/wasm', '.png': 'image/png', '.json': 'application/json' };
const server = http.createServer((q, r) => {
  const f = path.join(root, path.normalize(decodeURIComponent(q.url.split('?')[0])));
  fs.stat(f, (e, s) => {
    if (e || !s.isFile() || !f.startsWith(root + path.sep)) { r.writeHead(404); return r.end(); }
    r.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream', 'content-length': s.size, 'cache-control': 'no-store' });
    fs.createReadStream(f).pipe(r);
  });
});

// the saves of the page lie in its IndexedDB: without a name it lists them, with a name it reads one, with a text it writes it
const store = ([name, text]) => new Promise((ok, no) => {
  const r = indexedDB.open('/userfs');
  r.onerror = () => no('no store');
  r.onsuccess = () => {
    const db = r.result, s = db.transaction(['FILE_DATA'], text ? 'readwrite' : 'readonly').objectStore('FILE_DATA'), q = s.getAllKeys();
    const end = v => { db.close(); ok(v); };
    q.onsuccess = () => {
      const ks = q.result.filter(k => /save_\d/.test(k)), f = ks.find(k => k.endsWith(name || '-'));
      if (!name) return end(ks);
      if (!f) return end(null);
      if (text) s.put({ timestamp: new Date(), mode: 33206, contents: new TextEncoder().encode(text) }, f).onsuccess = () => end(f);
      else { const g = s.get(f); g.onsuccess = () => end(new TextDecoder().decode(g.result.contents)); }
    };
  };
});
const what = t => { const d = JSON.parse(t); return { stage: d.data.story.stage, level: d.data.player.level, cash: d.data.player.cash, version: d.game_version }; };
const say = o => `version ${o.version}, stage ${o.stage}, level ${o.level}, $${o.cash}`;

(async () => {
  await new Promise(ok => server.listen(0, '127.0.0.1', ok));
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
  const ctx = await b.newContext({ ...devices['iPad Pro 11 landscape'], defaultBrowserType: undefined, deviceScaleFactor: 1 });
  const p = await ctx.newPage(), bad = [], wrong = [];
  let marks = {};
  p.on('console', m => {
    const t = m.text(), k = /BO_MARK (\w+) ms=(\d+)/.exec(t);
    if (k) marks[k[1]] = +k[2];
    if (/SCRIPT ERROR|USER ERROR|rror:/.test(t)) bad.push(t.slice(0, 220));
  });
  p.on('pageerror', e => bad.push('page: ' + e.message));
  const until = async (n, s) => {
    const t = Date.now();
    while (marks[n] === undefined && Date.now() - t < s * 1000 * SLOW) await p.waitForTimeout(60);
    return marks[n] !== undefined;
  };
  const key = async (k, w = 1300) => { await p.keyboard.down(k); await p.waitForTimeout(110); await p.keyboard.up(k); await p.waitForTimeout(w * SLOW); };
  const shot = n => p.screenshot({ path: path.join(OUT, n + '.png'), timeout: 240000 });
  const saves = (name, text) => p.evaluate(store, [name, text]);

  await p.goto(`http://127.0.0.1:${server.address().port}/index.html?bo_debug=1`);
  if (!await until('title_ready', 90)) throw 'the old version does not show its title';
  await p.waitForTimeout(800);
  await key('Enter');
  await key('Enter');
  await key('Enter', 200);
  if (!await until('world_ready', 60)) throw 'the old version does not start a game';
  await until('dialogue', 20);
  for (let i = 0; i < 60 && marks.control === undefined; i++) await key('Escape', 400);
  await p.waitForTimeout(2500 * SLOW);
  const first = await saves('save_1.json');
  if (!first) throw 'the old version saved nothing';
  console.log('saved by the old version:', say(what(first)));

  root = path.resolve(NEW);
  const go = async (n, was) => {
    marks = {};
    await p.reload({ waitUntil: 'commit' });
    if (!await until('title_ready', 90)) throw 'the new version does not show its title';
    await p.waitForTimeout(900);
    await key('Enter', 1500);
    await shot(n + '_title');
    await key('Enter', 200);
    const there = await until('world_ready', 60);
    await p.waitForTimeout(6000 * SLOW);
    await shot(n + '_world');
    const now = what(await saves('save_1.json'));
    console.log(`${n}: ${there ? 'goes on' : 'DOES NOT START'}, save now: ${say(now)}`);
    if (!there) wrong.push(n + ' does not start');
    if (now.stage !== was.stage || now.level !== was.level || now.cash !== was.cash) wrong.push(`${n}: was ${say(was)}`);
  };
  await go('new_game', what(first));
  for (const f of SAVES) {
    const t = fs.readFileSync(f, 'utf8');
    await saves('save_1.json', t);
    await go(path.basename(f, '.json'), what(t));
  }
  const errors = [...new Set(bad)];
  if (errors.length) wrong.push(errors.length + ' errors in the console:\n  ' + errors.slice(0, 8).join('\n  '));
  console.log(wrong.length ? 'upgrade: FAILED\n' + wrong.join('\n') : 'upgrade: ok');
  await b.close();
  server.close();
  process.exit(wrong.length ? 1 : 0);
})().catch(e => { console.log('upgrade: FAILED', e); process.exit(1); });
