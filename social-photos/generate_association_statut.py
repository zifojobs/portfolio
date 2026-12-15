"""Statut WhatsApp 1080x1920 du post 2 (article du 15/12/2026, site web pour association de ressortissants),
même style que generate_association_panorama.py : page du cahier en fond, du cahier au site de l'association.
Texte du statut : SEO/posts/2026-12-15.md (post 2), le lien va sous l'image.
Usage : python generate_association_statut.py  →  visuels-association-panorama-png/Statut-WhatsApp.png"""
import asyncio
import os

from playwright.async_api import async_playwright

import generate_fiche_gb_panorama as gb
import generate_association_panorama as ap
from generate_fiche_gb_panorama import CAFE, CREME, TERRA, SAVANE, SABLE6, LOGO_URI, fl
from generate_restaurant_panorama import bar, telephone

W, H = 1080, 1920
BIG = f"""html,body,.pano{{width:{W}px!important;height:{H}px!important}}
.tx{{top:190px}} .kick{{font-size:32px}} .trema i{{width:15px;height:15px}} h1{{font-size:100px}}
.sub{{font-size:40px;max-width:920px}} .foot img{{height:44px;width:calc(44px * {gb.LOGO_RATIO:.3f})}} .cta{{font-size:28px}}"""


def corps():
    lignes = "".join(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="#E2D3B6" stroke-width="2"/>' for y in range(860, 1760, 52))
    fond = (f'<svg width="{W}" height="{H}" style="position:absolute;left:0;top:0">{lignes}'
            f'<line x1="56" y1="820" x2="56" y2="1800" stroke="#E7A98B" stroke-width="3"/></svg>')
    cahier = fl(80, 960, 560,
                f'<div style="padding:26px 30px;background:#FFFDF8"><div style="font-size:30px;font-weight:800">Cahier de la caisse</div>'
                + "".join(f'<div class="ligne">{a}<span style="flex:1"></span>{bar(w)}<span class="q">?</span></div>'
                          for a, w in (("Cotisations", 90), ("Don · forage", 110), ("Dépense", 80)))
                + '</div>', "transform:rotate(-4deg)")
    page = (f'<div style="height:150px;background:#E3E8CF"></div><div style="padding:18px 20px">'
            f'<div style="font-size:23px;font-weight:800">Nos projets au village</div>'
            f'<div class="badge" style="background:#EEF0E2;color:{SAVANE};margin-top:12px">Forage · terminé ✓</div>'
            + "".join(f'<div class="skel" style="width:{w}%;margin-top:14px"></div>' for w in (90, 72, 84, 60)) + '</div>')
    fleche = (f'<svg width="160" height="110" style="position:absolute;z-index:4;left:470px;top:1250px" viewBox="0 0 120 80">'
              f'<path d="M6 20 Q 50 80 104 46" stroke="{TERRA}" stroke-width="7" fill="none" stroke-linecap="round"/>'
              f'<path d="M84 34 L106 46 L86 62" stroke="{TERRA}" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>')
    txt = (f'<div class="tx" style="left:80px"><div class="kick"><span class="trema"><i></i><i></i></span>Guide · associations</div>'
           f'<h1>Ton association<br>a besoin<br><em>d\'un <span style="white-space:nowrap">site&nbsp;?</span></em></h1>'
           f'<p class="sub">Ce qu\'il doit contenir, et les pièges à&nbsp;éviter.</p></div>')
    pied = f'<div class="foot" style="left:80px"><img src="{LOGO_URI}" alt="Saïbo Danfakha"><div class="cta">LIEN CI-DESSOUS ↓</div></div>'
    return (fond + f'<div class="fade" style="top:780px;height:200px;background:linear-gradient({CREME},rgba(254,243,226,0))"></div>'
            + f'<div class="fade" style="top:1640px;bottom:0;background:linear-gradient(rgba(254,243,226,0),{CREME} 55%)"></div>'
            + f'<div class="ribbon"><i style="background:{CAFE}"></i><i style="background:{TERRA}"></i><i style="background:{SAVANE}"></i></div>'
            + txt + cahier + fleche + telephone(660, 1120, 5, page, 560) + pied)


async def main():
    path = os.path.join(ap.OUT_DIR, "_statut.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(f'<!DOCTYPE html><html lang="fr"><head><meta charset="UTF-8">{ap.r.FONTS}<style>{ap.CSS}{BIG}</style></head>'
                f'<body><div class="pano">{corps()}</div></body></html>')
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": W, "height": H})
        await pg.goto("file:///" + path.replace("\\", "/"), wait_until="networkidle")
        await pg.evaluate("document.fonts.ready")
        await pg.screenshot(path=os.path.join(ap.OUT_DIR, "Statut-WhatsApp.png"))
        await b.close()
    os.remove(path)
    print("[OK] Statut-WhatsApp.png")


if __name__ == "__main__":
    asyncio.run(main())
