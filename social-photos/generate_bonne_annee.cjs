/* Affiche de vœux : le 0 de 2027 est un soleil qui se lève sur l'eau.
 * Sorties : social-photos/bonne-annee-2027/ (1080×1080 Instagram/LinkedIn, 1080×1920 statut WhatsApp/story).
 * Usage : node social-photos/generate_bonne_annee.cjs  (Playwright requis) */
const path = require('path');
const { chromium } = require('playwright');
const OUT = path.join(__dirname, 'bonne-annee-2027');

const FORMATS = [
  { name: 'bonne-annee-2027-carre-1080x1080.png', h: 1080, title: 212, horizon: 590, msg: 786, foot: 978, t: 112, m: 38 },
  { name: 'bonne-annee-2027-statut-1080x1920.png', h: 1920, title: 560, horizon: 1000, msg: 1290, foot: 1580, t: 124, m: 44 },
];

const html = (f) => `<!doctype html><html lang="fr"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,600&family=Inter:wght@400;500&display=block" rel="stylesheet">
<style>*{margin:0}body{width:1080px;height:${f.h}px;overflow:hidden;background:#1A1410}
.s{font-family:Fraunces,serif;font-variant-numeric:lining-nums;font-optical-sizing:auto}.i{font-family:Inter,sans-serif}</style></head><body>
<svg width="1080" height="${f.h}" viewBox="0 0 1080 ${f.h}">
<defs>
 <radialGradient id="halo"><stop offset="0" stop-color="#E8915F" stop-opacity=".62"/><stop offset=".3" stop-color="#C2410C" stop-opacity=".36"/><stop offset=".65" stop-color="#C2410C" stop-opacity=".1"/><stop offset="1" stop-color="#C2410C" stop-opacity="0"/></radialGradient>
 <radialGradient id="olive"><stop offset="0" stop-color="#65733A" stop-opacity=".3"/><stop offset="1" stop-color="#65733A" stop-opacity="0"/></radialGradient>
 <linearGradient id="sun" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFE3B0"/><stop offset=".55" stop-color="#F2A65E"/><stop offset="1" stop-color="#D9581C"/></linearGradient>
 <linearGradient id="hz"><stop offset="0" stop-color="#E8915F" stop-opacity="0"/><stop offset=".4" stop-color="#FFD9A0"/><stop offset="1" stop-color="#E8915F" stop-opacity="0"/></linearGradient>
 <linearGradient id="sea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#120D0A" stop-opacity=".62"/><stop offset="1" stop-color="#120D0A" stop-opacity=".25"/></linearGradient>
</defs>
<ellipse id="h" cy="${f.horizon - 120}" rx="820" ry="720" fill="url(#halo)"/>
<rect y="${f.horizon}" width="1080" height="${f.h - f.horizon}" fill="url(#sea)"/>
<ellipse cx="1000" cy="${f.h}" rx="620" ry="460" fill="url(#olive)"/>
<text class="s" x="540" y="${f.title}" text-anchor="middle" font-size="${f.t}" font-weight="400" letter-spacing="-2" fill="#FEF3E2">Bonne année</text>
<g id="year" class="s" font-size="380" font-weight="600" fill="#FEF3E2"><text>2</text><text>2</text><text>7</text></g>
<circle id="zero" fill="url(#sun)"/>
<rect y="${f.horizon}" width="1080" height="2.5" fill="url(#hz)"/>
<g id="reflet" fill="#F2A65E"></g>
<g class="i" text-anchor="middle" fill="#FEF3E2" font-size="${f.m}" font-weight="500">
 <text x="540" y="${f.msg}">Merci de me suivre.</text>
 <text x="540" y="${f.msg + f.m * 1.45}" font-weight="400" fill="#E3D6C1">Je vous souhaite la santé, la paix</text>
 <text x="540" y="${f.msg + f.m * 2.9}" font-weight="400" fill="#E3D6C1">et de beaux projets.</text></g>
<text class="s" x="540" y="${f.foot}" text-anchor="middle" font-size="34" font-weight="600" fill="#E8915F">Saïbo Danfakha</text>
<text class="i" x="540" y="${f.foot + 44}" text-anchor="middle" font-size="28" font-weight="500" fill="#E3D6C1">saibodanfakha.com</text>
</svg>
<script>
const layout = (hz) => {
  // Mesure réelle de l'encre des chiffres pour un espacement optique régulier
  const c = document.createElement('canvas').getContext('2d'); c.font = '600 380px Fraunces';
  const ink = d => { const m = c.measureText(d); return { l: m.actualBoundingBoxLeft, r: m.actualBoundingBoxRight, a: m.actualBoundingBoxAscent }; };
  const two = ink('2'), sev = ink('7'), R = two.a / 2 + 4, gap = 22, w = d => d.l + d.r;
  const total = w(two) * 2 + w(sev) + R * 2 + gap * 3;
  let x = (1080 - total) / 2; const t = document.querySelectorAll('#year text'), y = hz - 14;
  const put = (el, d) => { el.setAttribute('x', x + d.l); el.setAttribute('y', y); x += w(d) + gap; };
  put(t[0], two);
  const cx = x + R; x += 2 * R + gap;
  put(t[1], two); put(t[2], sev);
  const s = document.getElementById("zero"); s.setAttribute('cx', cx); s.setAttribute('cy', y - R + 4); s.setAttribute('r', R);
  document.getElementById('h').setAttribute('cx', cx);
  const W = [1, .86, .94, .66, .74, .46, .3], g = document.getElementById('reflet');
  W.forEach((k, i) => { const r = document.createElementNS('http://www.w3.org/2000/svg', 'rect'), L = 2 * R * k, h = 7 - i * .6;
    r.setAttribute('x', cx - L / 2 + [0, 9, -7, 12, -10, 6, 0][i]); r.setAttribute('y', hz + 16 + i * 17); r.setAttribute('width', L);
    r.setAttribute('height', h); r.setAttribute('rx', h / 2); r.setAttribute('opacity', .8 - i * .105); g.append(r); });
};
</script></body></html>`;

(async () => {
  const b = await chromium.launch();
  for (const f of FORMATS) {
    const p = await b.newPage({ viewport: { width: 1080, height: f.h } });
    await p.setContent(html(f), { waitUntil: 'networkidle' });
    const ok = await p.evaluate(async () => (await Promise.all(['600 380px Fraunces', '400 112px Fraunces', '400 38px Inter', '500 38px Inter']
      .map(x => document.fonts.load(x, '2027 é')))).every(a => a.length));
    if (!ok) throw new Error('Polices Google non chargées');
    await p.evaluate(hz => layout(hz), f.horizon);
    await p.screenshot({ path: path.join(OUT, f.name) });
    console.log('OK', f.name);
  }
  await b.close();
})().catch(e => { console.error(e); process.exit(1); });
