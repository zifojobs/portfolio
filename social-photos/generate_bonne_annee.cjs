/* Affiche de vœux 2027 : texte et lumière posés sur la scène 3D (scene_bonne_annee.py → fond-*.png).
 * Sorties : social-photos/bonne-annee-2027/ (1080×1080 Instagram/LinkedIn, 1080×1920 statut WhatsApp/story).
 * Usage : node social-photos/generate_bonne_annee.cjs  (Playwright requis) */
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');
const OUT = path.join(__dirname, 'bonne-annee-2027');

const FORMATS = [
  { name: 'bonne-annee-2027-carre-1080x1080.png', bg: 'fond-carre.png', h: 1080, title: 92, t: 138, sun: 460, msg: 800, m: 36, url: 996 },
  { name: 'bonne-annee-2027-statut-1080x1920.png', bg: 'fond-statut.png', h: 1920, title: 440, t: 150, sun: 885, msg: 1345, m: 42, url: 1584 },
];

const html = (f) => `<!doctype html><html lang="fr"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400&family=Inter:wght@400;500;600&display=block" rel="stylesheet">
<style>*{margin:0;box-sizing:border-box}body{width:1080px;height:${f.h}px;overflow:hidden;position:relative;background:#120E14;text-align:center;color:#FEF3E2}
body>*{position:absolute;left:0;width:1080px}
img,.fx{top:0;height:${f.h}px}
.glow{mix-blend-mode:screen;background:radial-gradient(circle at 437px ${f.sun}px,rgba(255,150,70,.42) 0,rgba(255,130,55,.34) 138px,rgba(235,95,35,.17) 250px,rgba(200,70,25,.06) 430px,transparent 620px)}
.shade{background:linear-gradient(transparent ${f.msg - 190}px,rgba(14,8,8,.72) ${f.msg}px,rgba(14,8,8,.86))}
h1{top:${f.title}px;font:400 ${f.t}px/1 Fraunces,serif;font-variation-settings:"opsz" 144;letter-spacing:-.025em;text-shadow:0 2px 40px rgba(18,10,12,.55)}
p{font:400 ${f.m}px/1.45 Inter,sans-serif;top:${f.msg}px;color:#F0E2CC}b{font-weight:600;color:#FFF6E8}
.u{top:${f.url}px;font:500 32px/1 Inter,sans-serif;color:#F5A06A}
</style></head><body>
<img src="data:image/png;base64,${fs.readFileSync(path.join(OUT, f.bg)).toString('base64')}">
<div class="fx glow"></div><div class="fx shade"></div>
<h1>Bonne année</h1>
<p><b>Merci de me suivre.</b><br>Je vous souhaite la santé, la paix<br>et de beaux projets.</p>
<div class="u">saibodanfakha.com</div></body></html>`;

(async () => {
  const b = await chromium.launch();
  for (const f of FORMATS) {
    const p = await b.newPage({ viewport: { width: 1080, height: f.h } });
    await p.setContent(html(f), { waitUntil: 'networkidle' });
    const ok = await p.evaluate(async () => (await Promise.all(['400 138px Fraunces', '400 36px Inter', '500 32px Inter', '600 36px Inter']
      .map(x => document.fonts.load(x, 'année')))).every(a => a.length));
    if (!ok) throw new Error('Polices Google non chargées');
    await p.screenshot({ path: path.join(OUT, f.name) });
    console.log('OK', f.name);
  }
  await b.close();
})().catch(e => { console.error(e); process.exit(1); });
