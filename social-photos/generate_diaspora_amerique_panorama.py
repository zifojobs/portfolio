"""Illustration de l'article du 29/12/2026 (site web au Sénégal depuis les USA ou le Canada).

Trajet en pointillés Montréal / New York → Dakar au-dessus de l'océan, deux horloges décalées
(heure d'hiver : Montréal 9:00 = Dakar 14:00), pastilles de devises ($ CA, $ US, FCFA),
téléphone qui affiche la version en ligne du site. Aucune personne, aucun visage, aucune main.
Sorties : public/blog/diaspora-amerique.jpg (1200×675) et public/blog/diaspora-amerique-carte.jpg (600×450).
Usage : python social-photos/generate_diaspora_amerique_panorama.py
"""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "public" / "blog"


def clock(cx, cy, h, m, label, color):
    import math
    ah = math.radians((h % 12) * 30 + m * 0.5 - 90)
    am = math.radians(m * 6 - 90)
    ticks = "".join(
        f'<line x1="{cx + 50 * math.cos(math.radians(a))}" y1="{cy + 50 * math.sin(math.radians(a))}" '
        f'x2="{cx + 58 * math.cos(math.radians(a))}" y2="{cy + 58 * math.sin(math.radians(a))}" stroke="#2A1810" stroke-width="3"/>'
        for a in range(0, 360, 30))
    return f'''<g>
 <circle cx="{cx}" cy="{cy}" r="66" fill="#FEF3E2" stroke="{color}" stroke-width="7"/>{ticks}
 <line x1="{cx}" y1="{cy}" x2="{cx + 30 * math.cos(ah)}" y2="{cy + 30 * math.sin(ah)}" stroke="#2A1810" stroke-width="6" stroke-linecap="round"/>
 <line x1="{cx}" y1="{cy}" x2="{cx + 46 * math.cos(am)}" y2="{cy + 46 * math.sin(am)}" stroke="#2A1810" stroke-width="4" stroke-linecap="round"/>
 <circle cx="{cx}" cy="{cy}" r="5" fill="{color}"/>
 <text x="{cx}" y="{cy + 100}" text-anchor="middle" font-family="Georgia" font-weight="700" font-size="22" fill="#FEF3E2">{label}</text>
 <text x="{cx}" y="{cy + 126}" text-anchor="middle" font-family="Georgia" font-size="18" fill="#E8DFCB">{h:02d}:{m:02d}</text>
</g>'''


HTML = r"""<!doctype html><html><head><meta charset="utf-8"><style>
*{margin:0;padding:0;box-sizing:border-box}
body{width:1200px;height:675px;overflow:hidden;background:#1A1410;font-family:Georgia,'Times New Roman',serif}
.scene{position:absolute;inset:0;
 background:
  radial-gradient(480px 380px at 18% 40%, rgba(194,65,12,.50), transparent 70%),
  radial-gradient(440px 360px at 60% 26%, rgba(181,133,42,.34), transparent 70%),
  radial-gradient(520px 300px at 48% 88%, rgba(47,111,111,.40), transparent 70%),
  #1A1410}
svg{position:absolute;inset:0}
.phone{position:absolute;left:880px;top:110px;width:215px;height:430px;border-radius:30px;background:#2A1810;
 padding:12px;transform:rotate(4deg);box-shadow:14px 18px 0 rgba(0,0,0,.35)}
.screen{width:100%;height:100%;border-radius:22px;background:#FEF3E2;padding:30px 16px 16px;position:relative}
.notch{position:absolute;top:10px;left:50%;width:56px;height:9px;margin-left:-28px;border-radius:6px;background:#2A1810}
.url{font-size:10px;color:#7A6F5A;background:#fff;border:1px solid #E8DFCB;border-radius:10px;padding:5px 9px;margin-bottom:14px}
.hero{height:92px;border-radius:12px;background:linear-gradient(135deg,#C2410C,#B5852A);margin-bottom:12px;position:relative;overflow:hidden}
.hero i{position:absolute;left:12px;bottom:14px;height:9px;border-radius:5px;background:#FEF3E2;display:block}
.line{height:8px;border-radius:4px;background:#E8DFCB;margin-bottom:8px}
.ok{display:flex;align-items:center;gap:8px;font-size:12px;color:#2A1810;margin:12px 0 6px}
.ok b{width:20px;height:20px;border-radius:50%;background:#2F6F6F;color:#fff;font-size:12px;display:flex;align-items:center;justify-content:center}
.btn{position:absolute;left:16px;right:16px;bottom:18px;height:40px;border-radius:20px;background:#2A1810;color:#FEF3E2;
 font-size:14px;display:flex;align-items:center;justify-content:center}
.tag{position:absolute;padding:9px 18px;border-radius:999px;font:700 19px Georgia;color:#FEF3E2;box-shadow:0 10px 20px -6px rgba(0,0,0,.5)}
</style></head><body><div class="scene"></div>
<svg width="1200" height="675" viewBox="0 0 1200 675">
 <!-- vagues de l'océan -->
 <g stroke="#2F6F6F" stroke-opacity=".55" stroke-width="3" fill="none" stroke-linecap="round">
  <path d="M300 470 q20 -12 40 0 t40 0 t40 0"/><path d="M470 520 q20 -12 40 0 t40 0 t40 0"/>
  <path d="M380 580 q20 -12 40 0 t40 0 t40 0"/><path d="M600 455 q20 -12 40 0 t40 0"/>
 </g>
 <!-- trajet Montréal / New York → Dakar -->
 <path d="M150 165 Q470 40 770 300" stroke="#E8DFCB" stroke-opacity=".85" stroke-width="4" stroke-dasharray="3 12" stroke-linecap="round" fill="none"/>
 <path d="M150 245 Q470 150 770 300" stroke="#E8DFCB" stroke-opacity=".55" stroke-width="4" stroke-dasharray="3 12" stroke-linecap="round" fill="none"/>
 <g font-family="Georgia" font-weight="700" font-size="20" fill="#FEF3E2">
  <circle cx="150" cy="165" r="10" fill="#B5852A"/><text x="60" y="140">Montréal</text>
  <circle cx="150" cy="245" r="10" fill="#B5852A"/><text x="60" y="285">New York</text>
  <circle cx="770" cy="300" r="13" fill="#C2410C"/><circle cx="770" cy="300" r="24" fill="none" stroke="#C2410C" stroke-width="3" opacity=".6"/>
  <text x="742" y="352">Dakar</text>
 </g>
 CLOCKS
</svg>
<div class="tag" style="left:330px;top:150px;background:#B5852A">$ CA</div>
<div class="tag" style="left:440px;top:208px;background:#2F6F6F">$ US</div>
<div class="tag" style="left:560px;top:150px;background:#C2410C">FCFA</div>
<div class="phone"><div class="screen"><div class="notch"></div>
 <div class="url">version en ligne · aperçu</div>
 <div class="hero"><i style="width:110px;bottom:30px"></i><i style="width:70px"></i></div>
 <div class="line" style="width:90%"></div><div class="line" style="width:70%"></div><div class="line" style="width:80%"></div>
 <div class="ok"><b>✓</b>Domaine à votre nom</div>
 <div class="ok"><b>✓</b>Accès remis par écrit</div>
 <div class="btn">Valider la page</div>
</div></div>
</body></html>""".replace("CLOCKS", clock(250, 420, 9, 0, "Montréal", "#B5852A") + clock(600, 420, 14, 0, "Dakar", "#C2410C"))


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        try:
            b = p.chromium.launch()
        except Exception:
            b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
        pg = b.new_page(viewport={"width": 1200, "height": 675})
        pg.set_content(HTML)
        pg.screenshot(path=str(OUT / "diaspora-amerique.jpg"), type="jpeg", quality=82)
        # carte 600×450 : l'image entière (rien n'est coupé) posée au centre d'un fond 4:3 de 1200×900, réduit de moitié
        pg2 = b.new_page(viewport={"width": 1200, "height": 900}, device_scale_factor=0.5)
        pg2.set_content(HTML.replace("<body>", '<body style="transform:translateY(112px)">')
                        .replace("body{width:1200px;height:675px;overflow:hidden;background:#1A1410;",
                                 "html{background:#1A1410}.scene{inset:-112px 0 !important}body{width:1200px;height:675px;overflow:visible;background:#1A1410;"))
        pg2.screenshot(path=str(OUT / "diaspora-amerique-carte.jpg"), type="jpeg", quality=82)
        b.close()


if __name__ == "__main__":
    main()
