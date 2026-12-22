// node props.js DIR   renders every prop twice at 900 px: _c = colours without lines, _i = lines with white fills
const { chromium } = require('playwright'), fs = require('fs'), D = process.argv[2];
(async () => {
  const P = JSON.parse(fs.readFileSync(D + '/props.json')), b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1000, height: 1000 } });
  for (const [k, v] of Object.entries(P)) for (const m of ['c', 'i']) {
    const css = m == 'c' ? '*{stroke:none!important}' : '[fill]:not([fill=none]){fill:#fff!important}';
    await p.setContent(`<style>body{margin:0;background:transparent}${css}</style><svg width="1000" height="1000" viewBox="-20 -20 440 440" stroke="#000" stroke-width="7" stroke-linecap="round" stroke-linejoin="round">${v}</svg>`);
    await p.screenshot({ path: `${D}/${k}_${m}.png`, omitBackground: true });
  }
  await b.close(); console.log(Object.keys(P).length, 'props');
})();
