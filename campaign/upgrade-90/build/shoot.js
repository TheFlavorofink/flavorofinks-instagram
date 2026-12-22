// node shoot.js jobs.json   [{html, out, w, h, scale}]  renders pages with 4 workers and reports text that does not fit
const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const { jobs, fit } = JSON.parse(fs.readFileSync(process.argv[2])); const bad = []; let i = 0;
  await Promise.all([0, 1, 2, 3].map(async () => {
    const b = await chromium.launch();
    while (i < jobs.length) {
      const j = jobs[i++]; const p = await b.newPage({ viewport: { width: j.w, height: j.h }, deviceScaleFactor: j.scale });
      await p.goto('file://' + j.html); await p.evaluate(() => document.fonts.ready); await p.evaluate(fit);
      for (const x of await p.evaluate(() => window.BAD || [])) bad.push(j.html.split('/').pop() + ': ' + x);
      await p.screenshot({ path: j.out, omitBackground: !!j.clear }); await p.close();
    }
    await b.close();
  }));
  console.log('text that does not fit:', bad.length ? bad : 'none');
})();
