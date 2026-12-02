"""Statut WhatsApp 1080x1920 du post 2 (article du 01/12/2026, site web pour cabinet médical), même style que
generate_cabinet_medical_panorama.py : carte, tracé en pointillés qui bat comme un électrocardiogramme, croix médicales,
le formulaire minimal et, au bout du tracé, le téléphone du cabinet avec « Prendre rendez-vous ».
Texte du statut : SEO/posts/2026-12-01.md (post 2), le lien va sous l'image.
Usage : python generate_cabinet_medical_statut.py  →  visuels-cabinet-medical-png/Statut-WhatsApp.png"""
import asyncio
import os

from playwright.async_api import async_playwright

import generate_fiche_gb_panorama as gb
import generate_cabinet_medical_panorama as m
from generate_fiche_gb_panorama import CAFE, CREME, SABLE1, SABLE6, TERRA, SAVANE, LOGO_URI

W, H = 1080, 1920
gb.W, gb.H, gb.MAP_TOP, gb.MAP_BOT = W, H, 760, 1700

BIG = f"""html,body,.pano{{width:{W}px!important;height:{H}px!important}}
.tx{{top:190px}} .kick{{font-size:32px}} .trema i{{width:15px;height:15px}} h1{{font-size:112px}}
.sub{{font-size:40px;max-width:920px}} .foot img{{height:44px;width:calc(44px * {gb.LOGO_RATIO:.3f})}} .cta{{font-size:28px}}
.plat{{font-size:23px}} .champ{{font-size:22px}} .chip{{font-size:21px}}"""


def telephone(px, py):
    jours = "".join(f'<div class="plat">{j}{m.bar(70)}</div>' for j in ("Lundi", "Mardi", "Mercredi", "Samedi"))
    page = (f'<div style="height:170px;background:#EEF0E3;position:relative">'
            f'<i style="position:absolute;left:180px;top:40px;width:28px;height:88px;border-radius:6px;background:{SAVANE}"></i>'
            f'<i style="position:absolute;left:150px;top:70px;width:88px;height:28px;border-radius:6px;background:{SAVANE}"></i></div>'
            f'<div style="padding:24px 28px 0"><div style="font-size:34px;font-weight:800;letter-spacing:-.02em">Ton cabinet</div>'
            f'<div style="font-size:19px;color:{SAVANE};font-weight:700;margin-top:6px">Consultations sur rendez-vous</div>'
            f'<div style="margin-top:14px">{jours}</div></div>'
            f'<div style="position:absolute;left:0;right:0;bottom:0;padding:18px;background:#fff;border-top:1px solid #eee">'
            f'<div style="background:{TERRA};color:{CREME};border-radius:999px;padding:17px 0;text-align:center;font-weight:700;font-size:22px">Prendre rendez-vous</div></div>')
    return (f'<div style="position:absolute;z-index:3;left:{px}px;top:{py}px;width:420px;height:760px;background:{CAFE};border-radius:58px;padding:16px;'
            f'box-shadow:0 60px 110px -20px rgba(42,24,16,.45);transform:rotate(5deg)">'
            f'<div style="background:#fff;height:100%;border-radius:44px;overflow:hidden;position:relative">{page}</div></div>')


def corps():
    form = gb.fl(70, 900, 470,
                 f'<div style="padding:24px 26px 24px"><div class="lbl">Le formulaire</div>'
                 f'<div class="champ">Nom</div><div class="champ">Téléphone</div>'
                 f'<div style="font-size:19px;font-weight:700;color:{SABLE6};margin:16px 0 10px">Motif général</div>'
                 + "".join(f'<span class="chip">{x}</span>' for x in ("Consultation", "Suivi"))
                 + f'<div class="champ" style="display:flex;align-items:center;justify-content:space-between;border-style:dashed">'
                 f'<span style="text-decoration:line-through;color:#b1aa9e">Symptômes détaillés</span>'
                 f'<div class="ko" style="width:30px;height:30px;font-size:16px">✕</div></div></div>',
                 "transform:rotate(-4deg)")
    battement = m.ecg_d(330, 1560)
    trajet = (f'<svg width="{W}" height="{H}" style="position:absolute;left:0;top:0;z-index:1">'
              f'<path d="M150 1450 C 180 1560, 220 1560, 330 1560 S 520 1540, 600 1470" stroke="{TERRA}" stroke-width="7" fill="none" stroke-dasharray="2 20" stroke-linecap="round"/>'
              f'<path d="{battement}" stroke="{CREME}" stroke-width="24" fill="none" stroke-linejoin="round" stroke-linecap="round"/>'
              f'<path d="{battement}" stroke="{TERRA}" stroke-width="7" fill="none" stroke-linejoin="round" stroke-linecap="round"/></svg>')
    croix = (f'<svg width="{W}" height="{H}" style="position:absolute;left:0;top:0;z-index:1">'
             + "".join(m.croix_svg(x, y, 40) for x, y in ((960, 830), (130, 1690), (560, 1700))) + '</svg>')
    pied = f'<div class="foot" style="left:80px"><img src="{LOGO_URI}" alt="Saïbo Danfakha"><div class="cta">LIEN CI-DESSOUS ↓</div></div>'
    txt = (f'<div class="tx" style="left:80px"><div class="kick"><span class="trema"><i></i><i></i></span>Médecin, dentiste, kiné</div>'
           f'<h1>Ton cabinet<br><em>a un <span style="white-space:nowrap">site&nbsp;?</span></em></h1>'
           f'<p class="sub">Ce qu\'il doit contenir pour que tes patients prennent rendez-vous.</p></div>')
    return (gb.carte_svg() + croix + trajet
            + f'<div class="fade" style="top:0;height:900px;background:linear-gradient({CREME} 75%,rgba(254,243,226,0))"></div>'
            + f'<div class="fade" style="top:1600px;bottom:0;background:linear-gradient(rgba(254,243,226,0),{CREME} 45%)"></div>'
            + f'<div class="ribbon"><i style="background:{CAFE}"></i><i style="background:{TERRA}"></i><i style="background:{SAVANE}"></i></div>'
            + txt + gb.ondes(790, 1340, (480, 600, 720)) + form + telephone(570, 860) + pied)


async def main():
    path = os.path.join(m.OUT_DIR, "_statut.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(f'<!DOCTYPE html><html lang="fr"><head><meta charset="UTF-8">{m.FONTS}<style>{m.CSS}{BIG}</style></head>'
                f'<body><div class="pano">{corps()}</div></body></html>')
    cible = os.path.join(m.OUT_DIR, "Statut-WhatsApp.png")
    if os.path.exists(cible):
        os.remove(cible)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": W, "height": H})
        await pg.goto("file:///" + path.replace("\\", "/"), wait_until="networkidle")
        await pg.evaluate("document.fonts.ready")
        await pg.screenshot(path=cible)
        await b.close()
    os.remove(path)
    print("[OK] Statut-WhatsApp.png")


if __name__ == "__main__":
    asyncio.run(main())
