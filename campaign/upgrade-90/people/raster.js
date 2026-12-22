// node raster.js <node_modules with react, react-dom, react-peeps, react-open-doodles> <out dir>
// Exports every part of the CC0 "Open Peeps" and "Open Doodles" drawings (Pablo Stanley) as separate PNG layers:
// blue channel = ink, white = paper, transparent = nothing. person.py colours and paints them.
const [,, base, out] = process.argv; const path = require('path'), fs = require('fs');
const React = require(path.join(base, 'react')), S = require(path.join(base, 'react-dom/server')), P = require(path.join(base, 'react-peeps')), D = require(path.join(base, 'react-open-doodles'));
const { chromium } = require('playwright'); const lib = path.join(base, 'react-peeps/lib/peeps/');
const g = (c, t) => `<g transform="translate(${t})">${S.renderToStaticMarkup(React.createElement(c, { strokeColor: '#0000ff', backgroundColor: '#ffffff' }))}</g>`;
const jobs = []; const add = (n, x, y, w, h, body) => jobs.push([n, w * .75, h * .75, `<svg xmlns="http://www.w3.org/2000/svg" width="${w * .75}" height="${h * .75}" viewBox="${x} ${y} ${w} ${h}">${body}</svg>`]);
for (const [k, c] of Object.entries({ ...P.BustPose, ...P.SittingPose, ...P.StandingPose })) add('body_' + k, -700, -100, 2200, 3240, g(c, '0 0'));
for (const [k, c] of Object.entries(P.Hair)) add('hair_' + k, 0, -100, 900, 900, g(c, '225 0'));
for (const [k, c] of Object.entries(P.Face)) add('face_' + k, 0, -100, 900, 900, g(c, '384 186'));
for (const [k, c] of Object.entries(P.FacialHair)) add('beard_' + k, 0, -100, 900, 900, g(c, '348 338'));
for (const [k, c] of Object.entries(P.Accessories)) add('acc_' + k, 0, -100, 900, 900, g(c, '272 241'));
for (const [k, c] of Object.entries(D)) jobs.push(['doodle_' + k.replace('Doodle', ''), 1400, 1050, `<div style="width:1400px;height:1050px">${S.renderToStaticMarkup(React.createElement(c, { ink: '#0000ff', accent: '#ff0000', style: { width: 1400, height: 1050 } }))}</div>`]);
(async () => {
  fs.mkdirSync(out, { recursive: true }); let i = 0;
  await Promise.all([0, 1, 2].map(async () => { const b = await chromium.launch(), p = await b.newPage();
    while (i < jobs.length) { const [n, w, h, s] = jobs[i++]; await p.setViewportSize({ width: Math.round(w), height: Math.round(h) }); await p.setContent(`<style>*{margin:0}svg{display:block}</style>${s}`); await p.screenshot({ path: `${out}/${n}.png`, omitBackground: true }); }
    await b.close(); }));
  console.log(jobs.length, 'parts');
})();
