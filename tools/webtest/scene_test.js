// Photographs any moment of the game in a browser: the same steps as tools/shots.sh, drawn by WebGL.
// Needs its own export: python3 tools/export_web.py <dir> --debug --one-file --tests
// Usage: node tools/webtest/scene_test.js <url> <outdir> <runs.json> [pages at the same time] [name,name,..]
// runs.json: [{"name": "bus", "size": "1024x768", "SHOT_ROOM": "int_diner", "SHOT_STAGE": "epilogue", "SHOT_FLAGS": "..", "SHOT_STEPS": ".."}, ..]
// Every message of the engine, the page and the graphics driver that sounds like a fault is printed.
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [url, out, file, side = '2', only = ''] = process.argv.slice(2);
  const runs = JSON.parse(fs.readFileSync(file, 'utf8')).filter(r => !only || only.split(',').includes(r.name));
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
  const one = async r => {
    const [width, height] = (r.size || '1024x768').split('x').map(Number);
    const ctx = await browser.newContext({ viewport: { width, height } });
    const page = await ctx.newPage();
    const bad = new Map(), names = [];
    const note = t => bad.set(t, (bad.get(t) || 0) + 1);
    let last = Date.now(), done = false, chain = Promise.resolve();
    await page.addInitScript(env => { window.__shot = env; }, r);
    page.on('pageerror', e => note('page: ' + e.message));
    page.on('crash', () => { note('PAGE CRASHED'); done = true; });
    page.on('console', m => {
      const t = m.text(); last = Date.now();
      if (/ERROR|rror:|WebGL|shader|Shader/.test(t) && !/WebGL 2.0|OpenGL API|leaked|still in use|GL Driver Message/.test(t)) note(t.slice(0, 400));
      const s = t.match(/^shot (\S+)/);
      if (s) chain = chain.then(async () => {
        await page.screenshot({ timeout: 120000, path: `${out}/${r.name}_${s[1]}.png` });
        names.push(s[1]);
        if (s[1] === 'z_end') done = true;
        await page.evaluate(n => { window.__shot_taken = n; }, s[1]);
      }).catch(e => note('photo: ' + e.message));
    });
    const born = Date.now();
    await page.goto(`${url}?bo_debug=1&bo_test=shots`);
    const most = (r.minutes || 6) * 60000;
    while (!done && Date.now() - born < most && Date.now() - last < 180000) await page.waitForTimeout(500).catch(() => { done = true; });
    console.log(`${r.name}: ${names.join(' ')}${names.includes('z_end') ? '' : '  NOT FINISHED'} in ${Math.round((Date.now() - born) / 1000)} s`);
    for (const [t, n] of bad) console.log(`   ${n} x ${t}`);
    await ctx.close();
  };
  fs.mkdirSync(out, { recursive: true });
  const queue = runs.slice();
  await Promise.all(Array.from({ length: +side }, async () => { while (queue.length) await one(queue.shift()); }));
  await browser.close();
})();
