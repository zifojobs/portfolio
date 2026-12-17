"""Illustration de l'article du 22/12/2026 (site web pour auto-école au Sénégal).

Voiture d'auto-école (panneau sur le toit, sans conducteur visible) sur une route avec cônes
→ téléphone qui affiche « Nos permis » et un bouton « S'inscrire ». Aucune personne.
Sorties : public/blog/auto-ecole.jpg (1200×675) et public/blog/auto-ecole-carte.jpg (600×450).
Aucune lettre de catégorie de permis (C/C1 non vérifiées dans le texte officiel, 17/12/2026).
Usage : python social-photos/generate_auto_ecole_panorama.py
"""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "public" / "blog"

HTML = r"""<!doctype html><html><head><meta charset="utf-8"><style>
*{margin:0;padding:0;box-sizing:border-box}
body{width:1200px;height:675px;overflow:hidden;background:#1A1410;font-family:Georgia,'Times New Roman',serif}
.scene{position:absolute;inset:0;
 background:
  radial-gradient(520px 420px at 26% 38%, rgba(194,65,12,.55), transparent 70%),
  radial-gradient(460px 380px at 78% 30%, rgba(181,133,42,.38), transparent 70%),
  radial-gradient(420px 260px at 52% 82%, rgba(47,111,111,.35), transparent 70%),
  #1A1410}
svg{position:absolute;inset:0}
.phone{position:absolute;left:770px;top:120px;width:215px;height:420px;border-radius:30px;background:#2A1810;
 padding:12px;transform:rotate(4deg);box-shadow:14px 18px 0 rgba(0,0,0,.35)}
.screen{width:100%;height:100%;border-radius:22px;background:#FEF3E2;padding:30px 16px 16px;position:relative}
.notch{position:absolute;top:10px;left:50%;width:56px;height:9px;margin-left:-28px;border-radius:6px;background:#2A1810}
.bar{display:flex;justify-content:space-between;margin-bottom:16px}
.bar i{display:block;height:8px;border-radius:4px}
h1{font-size:21px;color:#2A1810;font-weight:700}
.sub{font-size:12px;color:#7A6F5A;margin:2px 0 14px}
.card{display:flex;align-items:center;gap:10px;background:#fff;border:1px solid #E8DFCB;border-radius:12px;padding:9px;margin-bottom:9px}
.ic{width:40px;height:40px;border-radius:9px;display:flex;align-items:center;justify-content:center;font:700 16px Georgia;color:#fff}
.t{font-size:13px;font-weight:700;color:#2A1810}
.s{font-size:10.5px;color:#7A6F5A}
.btn{position:absolute;left:16px;right:16px;bottom:18px;height:40px;border-radius:20px;background:#2A1810;color:#FEF3E2;
 font-size:14px;display:flex;align-items:center;justify-content:center}
</style></head><body><div class="scene"></div>
<svg width="1200" height="675" viewBox="0 0 1200 675">
 <!-- silhouettes de fond -->
 <g fill="#120D0A">
  <path d="M150 548 C155 470 150 430 160 410 L176 410 C186 430 182 470 188 548Z"/>
  <path d="M162 420 C140 380 110 370 92 382 M170 415 C175 380 160 360 150 350 M174 418 C200 390 230 395 245 405" stroke="#120D0A" stroke-width="9" fill="none" stroke-linecap="round"/>
  <rect x="1010" y="440" width="70" height="40" rx="4"/><rect x="1020" y="480" width="8" height="70"/><rect x="1062" y="480" width="8" height="70"/>
 </g>
 <!-- route -->
 <path d="M0 560 Q600 520 1200 548 L1200 675 L0 675Z" fill="#0F0B08"/>
 <path d="M0 600 Q600 566 1200 590" stroke="#E8DFCB" stroke-opacity=".55" stroke-width="5" stroke-dasharray="38 30" fill="none"/>
 <!-- cônes -->
 <g>
  <path d="M90 585 L104 535 L118 585Z" fill="#C2410C"/><rect x="99" y="553" width="10" height="7" fill="#FEF3E2"/><rect x="84" y="584" width="40" height="7" rx="2" fill="#7A2A08"/>
  <path d="M640 570 L652 528 L664 570Z" fill="#C2410C"/><rect x="647" y="543" width="10" height="6" fill="#FEF3E2"/><rect x="635" y="569" width="34" height="6" rx="2" fill="#7A2A08"/>
 </g>
 <!-- voiture d'auto-école, vue de profil, vitres teintées -->
 <g transform="translate(170 395)">
  <ellipse cx="200" cy="168" rx="215" ry="12" fill="#000" opacity=".35"/>
  <path d="M10 140 L10 100 Q12 82 40 78 L110 70 L160 26 Q170 18 190 18 L300 18 Q318 18 330 30 L372 72 Q400 78 404 100 L406 140 Q406 150 396 150 L20 150 Q10 150 10 140Z" fill="#FEF3E2"/>
  <path d="M10 112 L406 112 L406 124 L10 124Z" fill="#C2410C"/>
  <path d="M126 72 L168 34 Q174 30 184 30 L236 30 L236 72Z" fill="#3D352A"/>
  <path d="M248 72 L248 30 L300 30 Q310 30 318 38 L352 72Z" fill="#3D352A"/>
  <path d="M242 30 L242 150" stroke="#E8DFCB" stroke-width="3"/>
  <rect x="384" y="88" width="20" height="10" rx="3" fill="#F5C15A"/>
  <rect x="10" y="90" width="14" height="10" rx="3" fill="#C2410C"/>
  <circle cx="92" cy="150" r="34" fill="#1A1410"/><circle cx="92" cy="150" r="14" fill="#7A6F5A"/>
  <circle cx="324" cy="150" r="34" fill="#1A1410"/><circle cx="324" cy="150" r="14" fill="#7A6F5A"/>
  <!-- panneau de toit -->
  <path d="M170 18 L176 -22 L300 -22 L306 18Z" fill="#2F6F6F"/>
  <text x="238" y="5" text-anchor="middle" font-family="Georgia" font-weight="700" font-size="17" fill="#FEF3E2" letter-spacing="1">AUTO-ÉCOLE</text>
 </g>
 <!-- flèche -->
 <path d="M612 330 Q680 270 752 300" stroke="#E8DFCB" stroke-opacity=".8" stroke-width="4" stroke-dasharray="3 10" stroke-linecap="round" fill="none"/>
 <path d="M738 286 L756 302 L734 310" stroke="#E8DFCB" stroke-opacity=".8" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
</svg>
<div class="phone"><div class="screen"><div class="notch"></div>
 <div class="bar"><i style="width:40px;background:#C2410C"></i><i style="width:36px;background:#E8DFCB"></i></div>
 <h1>Nos permis</h1><div class="sub">code · conduite · examen</div>
 <div class="card"><div class="ic" style="background:#2F6F6F"><svg width="26" height="26" viewBox="0 0 26 26" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="position:static"><circle cx="6" cy="18" r="4"/><circle cx="20" cy="18" r="4"/><path d="M6 18 L11 11 L16 11 L20 18 M14 7 L17 7 L16 11"/></svg></div><div><div class="t">Moto</div><div class="s">deux-roues</div></div></div>
 <div class="card"><div class="ic" style="background:#C2410C"><svg width="26" height="26" viewBox="0 0 26 26" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="position:static"><path d="M3 17 V13 L6 8 H18 L22 13 V17 Z"/><circle cx="8" cy="18" r="2" fill="#fff"/><circle cx="18" cy="18" r="2" fill="#fff"/></svg></div><div><div class="t">Voiture</div><div class="s">premier permis</div></div></div>
 <div class="card"><div class="ic" style="background:#B5852A"><svg width="26" height="26" viewBox="0 0 26 26" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="position:static"><path d="M2 6 H15 V17 H2 Z M15 10 H20 L24 14 V17 H15"/><circle cx="7" cy="19" r="2" fill="#fff"/><circle cx="19" cy="19" r="2" fill="#fff"/></svg></div><div><div class="t">Poids lourd</div><div class="s">chauffeurs pros</div></div></div>
 <div class="btn">S'inscrire</div>
</div></div>
</body></html>"""


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        try:
            b = p.chromium.launch()
        except Exception:
            b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
        pg = b.new_page(viewport={"width": 1200, "height": 675})
        pg.set_content(HTML)
        pg.screenshot(path=str(OUT / "auto-ecole.jpg"), type="jpeg", quality=82)
        # carte 600×450 : recadrage 4:3 (voiture + téléphone) (900×675) réduit de moitié
        pg2 = b.new_page(viewport={"width": 900, "height": 675}, device_scale_factor=600 / 900)
        pg2.set_content(HTML.replace("<body>", '<body style="transform:translateX(-140px)">'))
        pg2.screenshot(path=str(OUT / "auto-ecole-carte.jpg"), type="jpeg", quality=82)
        b.close()


if __name__ == "__main__":
    main()
