"""Illustration de l'article du 05/01/2027 (suivi-évaluation d'un projet d'ONG sans Excel).

À gauche : une pile de classeurs (feuilles de tableur « v2 », « v3 final », « v3 final (2) »)
→ flèche en pointillés → à droite : un écran d'ordinateur portable qui affiche un tableau de bord
de suivi (indicateurs, barres par commune, bouton « Rapport bailleur »). Aucune personne.
Aucun chiffre réel : les valeurs affichées sont des formes, pas des données.
Sorties : public/blog/suivi-evaluation-ong.jpg (1200×675) et public/blog/suivi-evaluation-ong-carte.jpg (600×450).
Usage : python social-photos/generate_suivi_evaluation_panorama.py
"""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "public" / "blog"

SHEET_ROWS = "".join(
    f'<rect x="0" y="{34 + i * 18}" width="200" height="18" fill="{"#FFFFFF" if i % 2 else "#F6EEDD"}"/>'
    for i in range(9)
)
SHEET_GRID = "".join(f'<line x1="{x}" y1="16" x2="{x}" y2="196" stroke="#E0D4BC" stroke-width="1"/>' for x in (40, 90, 140)) + "".join(
    f'<line x1="0" y1="{34 + i * 18}" x2="200" y2="{34 + i * 18}" stroke="#E0D4BC" stroke-width="1"/>' for i in range(10)
)


def sheet(x: int, y: int, rot: float, label: str, tab: str) -> str:
    return f"""<g transform="translate({x} {y}) rotate({rot})">
  <rect x="6" y="8" width="200" height="196" rx="6" fill="#000" opacity=".3"/>
  <rect x="0" y="0" width="200" height="196" rx="6" fill="#FEF3E2"/>
  <rect x="0" y="0" width="200" height="16" rx="6" fill="{tab}"/>
  <rect x="0" y="16" width="200" height="18" fill="#E8DFCB"/>
  {SHEET_ROWS}{SHEET_GRID}
  <rect x="44" y="{34 + 4 * 18 + 3}" width="42" height="12" fill="#C2410C" opacity=".22"/>
  <rect x="94" y="{34 + 6 * 18 + 3}" width="42" height="12" fill="#C2410C" opacity=".22"/>
  <text x="10" y="12.5" font-family="Georgia" font-size="11.5" fill="#FEF3E2">{label}</text>
</g>"""


HTML = r"""<!doctype html><html><head><meta charset="utf-8"><style>
*{margin:0;padding:0;box-sizing:border-box}
body{width:1200px;height:__H__px;overflow:hidden;position:relative;background:#1A1410;font-family:Georgia,'Times New Roman',serif}
.scene{position:absolute;inset:0;
 background:
  radial-gradient(520px 420px at 264px __G1__px, rgba(194,65,12,.50), transparent 70%),
  radial-gradient(480px 400px at 912px __G2__px, rgba(181,133,42,.36), transparent 70%),
  radial-gradient(440px 260px at 720px __G3__px, rgba(47,111,111,.38), transparent 70%),
  #1A1410}
svg.bg{position:absolute;left:0;top:__O__px}
.laptop{position:absolute;left:640px;top:__LT__px;width:470px}
.lid{width:470px;height:300px;border-radius:16px 16px 6px 6px;background:#2A1810;padding:12px}
.screen{width:100%;height:100%;border-radius:8px;background:#FEF3E2;padding:16px 18px;position:relative}
.base{width:530px;height:22px;margin-left:-30px;border-radius:4px 4px 14px 14px;background:#3D2A1E;box-shadow:10px 16px 0 rgba(0,0,0,.3)}
h1{font-size:20px;color:#2A1810;font-weight:700}
.sub{font-size:11px;color:#7A6F5A;margin:2px 0 12px}
.kpis{display:flex;gap:8px;margin-bottom:12px}
.kpi{flex:1;background:#fff;border:1px solid #E8DFCB;border-radius:8px;padding:8px}
.kpi b{display:block;height:14px;border-radius:3px;margin-bottom:6px}
.kpi i{display:block;height:6px;border-radius:3px;background:#E8DFCB;width:70%}
.chart{background:#fff;border:1px solid #E8DFCB;border-radius:8px;height:112px;padding:10px 12px;display:flex;align-items:flex-end;gap:12px}
.chart span{flex:1;border-radius:4px 4px 0 0}
.btn{position:absolute;right:18px;top:16px;height:28px;padding:0 14px;border-radius:14px;background:#2A1810;color:#FEF3E2;
 font-size:12px;display:flex;align-items:center;gap:6px}
.ok{position:absolute;left:18px;bottom:12px;font-size:11px;color:#2F6F6F;display:flex;align-items:center;gap:6px}
</style></head><body><div class="scene"></div>
<svg class="bg" width="1200" height="675" viewBox="0 0 1200 675">
 SHEETS
 <!-- flèche -->
 <path d="M478 330 Q545 262 620 296" stroke="#E8DFCB" stroke-opacity=".8" stroke-width="4" stroke-dasharray="3 10" stroke-linecap="round" fill="none"/>
 <path d="M606 282 L624 298 L602 306" stroke="#E8DFCB" stroke-opacity=".8" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
</svg>
<div class="laptop"><div class="lid"><div class="screen">
 <h1>Suivi du projet</h1><div class="sub">un seul registre · une seule saisie</div>
 <div class="btn"><svg width="12" height="14" viewBox="0 0 12 14" fill="none" stroke="#FEF3E2" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M6 1 V9 M2.5 5.5 L6 9 L9.5 5.5 M1 13 H11"/></svg>Rapport bailleur</div>
 <div class="kpis">
  <div class="kpi"><b style="background:#C2410C;width:60%"></b><i></i></div>
  <div class="kpi"><b style="background:#B5852A;width:45%"></b><i></i></div>
  <div class="kpi"><b style="background:#2F6F6F;width:70%"></b><i></i></div>
 </div>
 <div class="chart">
  <span style="height:55%;background:#C2410C"></span><span style="height:80%;background:#B5852A"></span>
  <span style="height:40%;background:#2F6F6F"></span><span style="height:68%;background:#C2410C"></span>
  <span style="height:90%;background:#B5852A"></span><span style="height:60%;background:#2F6F6F"></span>
 </div>
 <div class="ok"><svg width="14" height="14" viewBox="0 0 14 14" fill="none" stroke="#2F6F6F" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="7" cy="7" r="6"/><path d="M4 7.2 L6.2 9.3 L10 5"/></svg>Indicateurs calculés automatiquement</div>
</div></div><div class="base"></div></div>
</body></html>""".replace(
    "SHEETS",
    sheet(70, 250, -9, "v2.xlsx", "#7A6F5A")
    + sheet(170, 170, 5, "v3 final.xlsx", "#B5852A")
    + sheet(250, 290, -3, "v3 final (2).xlsx", "#C2410C"),
)


def html(h: int, o: int) -> str:
    out = HTML
    for k, v in {"__H__": h, "__O__": o, "__LT__": 120 + o, "__G1__": 297 + o, "__G2__": 230 + o, "__G3__": 594 + o}.items():
        out = out.replace(k, str(v))
    return out


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        try:
            b = p.chromium.launch()
        except Exception:
            b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
        pg = b.new_page(viewport={"width": 1200, "height": 675})
        pg.set_content(html(675, 0))
        pg.screenshot(path=str(OUT / "suivi-evaluation-ong.jpg"), type="jpeg", quality=82)
        # carte 600×450 : même scène sur 1200×900 (fond prolongé en haut et en bas), réduite de moitié
        pg2 = b.new_page(viewport={"width": 1200, "height": 900}, device_scale_factor=0.5)
        pg2.set_content(html(900, 112))
        pg2.screenshot(path=str(OUT / "suivi-evaluation-ong-carte.jpg"), type="jpeg", quality=82)
        b.close()


if __name__ == "__main__":
    main()
