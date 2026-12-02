"""Post 2 de l'article du 01/12/2026 (Site web pour cabinet médical au Sénégal : le guide) — skill visuel-projet.
Même direction que le carrousel « restaurant » (19/11) : panorama crème, carte dessinée continue, trajet en pointillés,
écrans qui flottent, police Schibsted Grotesk. Thème médical demandé par Saïbo (02/12) « mais toujours avec le tracé » :
le pointillé bat comme un électrocardiogramme entre les étapes, repères à croix médicale, croix de pharmacie sur la carte.
Aucune photo, aucune personne. Textes : SEO/posts/2026-12-01.md (post 2) et l'article ; rien d'inventé (barres grises).
Usage : python generate_cabinet_medical_panorama.py  →  visuels-cabinet-medical-png/Instagram-01..07.png"""
import asyncio
import os

from PIL import Image
from playwright.async_api import async_playwright

import generate_fiche_gb_panorama as gb
from generate_fiche_gb_panorama import (CAFE, CREME, SABLE1, SABLE6, TERRA, SAVANE, SEARCH, ROUGE, N, W, H,
                                        MAP_TOP, MAP_BOT, fl, ondes, pied)
import generate_restaurant_panorama as r
from generate_restaurant_panorama import bar, navig, telephone

OUT_DIR = os.path.join(gb.base.BASE_DIR, "visuels-cabinet-medical-png")
FONTS = r.FONTS
CSS = r.CSS + f"""
.pin.med b::after{{display:none}}
.croix{{position:absolute;z-index:4;width:30px;height:30px;margin:-58px 0 0 -15px}}
.croix i{{position:absolute;background:{CREME};border-radius:3px}}
.croix i:first-child{{left:10px;top:0;width:10px;height:30px}} .croix i+i{{left:0;top:10px;width:30px;height:10px}}
.champ{{border:1.5px solid #e3ddd2;border-radius:12px;padding:12px 16px;font-size:19px;color:{SABLE6};margin-top:8px;background:#fff}}
"""

# trajet : de la recherche (diapo 1) jusqu'au cabinet (diapo 7)
gb.ETAPES = [(820, 960), (1080 + 760, 1010), (2160 + 820, 900), (3240 + 860, 1010), (4320 + 880, 1060),
             (5400 + 760, 1080), (6480 + 300, 1000)]
E = gb.ETAPES


def croix_svg(x, y, s=34, c=SAVANE, o=0.55):
    t = s / 3
    return (f'<g opacity="{o}"><rect x="{x - s / 2}" y="{y - t / 2}" width="{s}" height="{t}" rx="3" fill="{c}"/>'
            f'<rect x="{x - t / 2}" y="{y - s / 2}" width="{t}" height="{s}" rx="3" fill="{c}"/></g>')


def ecg_d(x, y):
    """Un battement (tracé d'électrocardiogramme) centré en (x, y), ~220 px de large."""
    return (f"M{x - 110} {y} L{x - 52} {y} L{x - 40} {y - 18} L{x - 28} {y} L{x - 16} {y} "
            f"L{x - 6} {y - 92} L{x + 8} {y + 46} L{x + 20} {y} L{x + 44} {y} L{x + 60} {y - 24} L{x + 76} {y} L{x + 110} {y}")


def trajet_medical():
    """Pointillé du panorama + un battement au milieu de chaque tronçon qui ne chevauche pas deux diapos."""
    pts = E
    d = f"M{pts[0][0]} {pts[0][1]}"
    battements = []
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        cx = (x1 + x2) / 2
        d += f" C {cx} {y1 - 160}, {cx} {y2 + 160}, {x2} {y2}"
        my = (y1 + y2) / 2
        if 140 < cx % 1080 < 940 and int(cx // 1080) != 2:  # diapo 3 : caché sous la carte des horaires
            battements.append(ecg_d(cx, my))
    # un halo crème sous le battement efface le pointillé à cet endroit
    pulse = "".join(f'<path d="{b}" stroke="{CREME}" stroke-width="22" fill="none" stroke-linejoin="round" stroke-linecap="round"/>'
                    f'<path d="{b}" stroke="{TERRA}" stroke-width="6" fill="none" stroke-linejoin="round" stroke-linecap="round"/>'
                    for b in battements)
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="9" fill="{TERRA}"/>' for x, y in pts[1:-1])
    return (f'<svg width="{W}" height="{H}" style="position:absolute;left:0;top:0;z-index:1" xmlns="http://www.w3.org/2000/svg">'
            f'<path d="{d}" stroke="{TERRA}" stroke-width="6" fill="none" stroke-dasharray="2 18" stroke-linecap="round" opacity=".9"/>'
            f'{pulse}{dots}</svg>')


def croix_carte():
    pos = [(150, 760), (1300, 1180), (2050, 700), (2700, 1190), (3480, 720), (4500, 1180), (5050, 700), (5650, 760),
           (6350, 1180), (7300, 740)]
    return (f'<svg width="{W}" height="{H}" style="position:absolute;left:0;top:0;z-index:1" xmlns="http://www.w3.org/2000/svg">'
            + "".join(croix_svg(x, y) for x, y in pos) + '</svg>')


def pin_med(x, y, gris=False):
    return (f'<div class="ombre" style="left:{x}px;top:{y}px"></div><div class="pin med{" o" if gris else ""}" style="left:{x}px;top:{y}px"><b></b></div>'
            f'<div class="croix" style="left:{x}px;top:{y}px"><i></i><i></i></div>')


def texte(i, kick, titre, sub, taille=94):
    return r.texte(i, kick, titre, sub, taille)


def d1():
    rech = fl(80, 610, 640,
              f'<div style="padding:22px 24px 12px"><div class="gbar">{SEARCH}<span>pédiatre ouvert samedi Dakar</span></div></div>'
              + "".join(f'<div class="row"><div style="flex:1"><div class="skel" style="width:{a}%;height:17px"></div>'
                        f'<div class="skel" style="width:{b}%;margin-top:10px"></div></div>'
                        f'<div class="ok" style="background:#c9c4ba">{k}</div></div>' for k, a, b in ((1, 58, 84), (2, 50, 76), (3, 62, 70))),
              "transform:rotate(-2deg)")
    x, y = E[0]
    montre = (f'<div style="position:absolute;z-index:3;left:{x - 40}px;top:{y - 250}px;width:190px;height:190px;border-radius:50%;'
              f'background:#fff;border:8px solid {CAFE};box-shadow:0 30px 60px -12px rgba(42,24,16,.35);display:flex;flex-direction:column;'
              f'align-items:center;justify-content:center"><div style="font-size:52px;font-weight:800;letter-spacing:-.02em">10 s</div>'
              f'<div style="font-size:17px;line-height:1.15;text-align:center;color:{TERRA};font-weight:700">pour trouver<br>la réponse</div></div>')
    return (texte(0, "Guide · site de cabinet médical", 'Ton cabinet médical<br><em>a un <span style="white-space:nowrap">site&nbsp;?</span></em>',
                  "Ce que tes patients doivent y trouver en 10 secondes, dans l'ordre d'importance.", 90)
            + pin_med(300, 1110, True) + pin_med(560, 1150, True) + rech + montre
            + '<div class="swipe" style="left:780px;top:1170px">GLISSE →</div>' + pied(0))


def d2():
    x0 = 1080
    actes = "".join(f'<span class="chip">{a}</span>' for a in ("Consultation", "Suivi de grossesse", "Vaccination", "Échographie"))
    fiche = fl(x0 + 80, 600, 560,
               f'<div style="padding:24px 28px 18px"><div class="lbl">① Le praticien</div>'
               f'<div style="display:flex;align-items:center;gap:16px;margin-top:14px">'
               f'<div style="width:64px;height:64px;border-radius:50%;background:#EEF0E3;position:relative;flex:none">'
               f'<i style="position:absolute;left:26px;top:14px;width:12px;height:36px;border-radius:3px;background:{SAVANE}"></i>'
               f'<i style="position:absolute;left:14px;top:26px;width:36px;height:12px;border-radius:3px;background:{SAVANE}"></i></div>'
               f'<div style="flex:1"><div class="skel" style="width:70%;height:18px"></div><div class="skel" style="width:46%;margin-top:10px"></div></div></div>'
               f'<div style="font-size:17px;font-weight:700;color:{SABLE6};margin:20px 0 10px">Actes pratiqués au cabinet</div>{actes}</div>',
               "transform:rotate(-2deg)")
    langues = fl(x0 + 560, 960, 420,
                 f'<div style="padding:20px 24px 12px"><div class="lbl" style="margin-bottom:12px">Langues parlées</div>'
                 + "".join(f'<span class="chip" style="background:#FCEBDD;color:{TERRA}">{l}</span>' for l in ("Français", "Wolof", "Pulaar", "Sérère", "Anglais"))
                 + '</div>', "border-radius:24px 0 24px 0;transform:rotate(3deg)")
    verif = fl(x0 + 110, 1070, 360,
               f'<div style="padding:16px 22px"><div class="chk"><i>✓</i>Diplômes</div><div class="chk"><i>✓</i>Inscription à l\'Ordre</div></div>',
               "transform:rotate(-1deg)")
    return (texte(1, "① Le médecin", "Qui tu es,<br><em>ce que tu soignes</em>",
                  "Le nom, la spécialité, les actes pratiqués et les langues parlées. Simplement.")
            + fiche + langues + verif + pied(1))


def d3():
    x0 = 2160
    jours = "".join(f'<div style="display:flex;justify-content:space-between;align-items:center;padding:9px 0;font-size:21px'
                    f'{";font-weight:700;color:" + TERRA if j == "Samedi" else ""}"><span>{j}</span>{bar(150 if j != "Samedi" else 90)}</div>'
                    for j in ("Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"))
    horaires = fl(x0 + 80, 600, 400,
                  f'<div style="padding:24px 28px"><div class="lbl">② Les consultations, jour par jour</div><div style="margin-top:8px">{jours}</div></div>',
                  "transform:rotate(-2deg)")
    x, y = E[2]
    adresse = fl(x0 + 560, 1010, 420,
                 f'<div style="padding:20px 24px"><div class="lbl">L\'adresse, avec des repères</div>'
                 f'<div style="font-size:21px;margin-top:8px;line-height:1.35">{bar(300)}<br>{bar(220)}</div>'
                 f'<div style="margin-top:16px"><span class="btn">Itinéraire →</span></div></div>',
                 "border-radius:24px 0 24px 0;transform:rotate(2deg)")
    return (texte(2, "② Horaires et accès", "Les horaires exacts,<br><em>l'adresse, l'accès</em>",
                  "Visibles dès l'accueil. Puis l'adresse avec des repères et un bouton «&nbsp;Itinéraire&nbsp;».")
            + horaires + ondes(x, y - 20) + pin_med(x, y) + adresse + pied(2))


def d4():
    x0 = 3240
    page = (f'<div style="padding:34px 24px 0"><div style="font-size:27px;font-weight:800;letter-spacing:-.02em">Ton cabinet</div>'
            f'<div style="font-size:16px;color:{SAVANE};font-weight:700;margin-top:4px">Consultations sur rendez-vous</div>'
            + "".join(f'<div class="skel" style="width:{w}%;margin-top:14px"></div>' for w in (90, 76, 84))
            + f'<div style="margin-top:22px;padding:16px;border-radius:14px;background:{SABLE1}"><div style="font-size:15px;font-weight:700;color:{SABLE6}">Prendre rendez-vous</div>'
            + "".join(f'<div class="skel" style="width:{w}%;margin-top:12px;background:#e2dccf"></div>' for w in (70, 54)) + '</div></div>'
            f'<div style="position:absolute;left:0;right:0;bottom:0;padding:16px;display:flex;gap:10px;background:#fff;border-top:1px solid #eee">'
            f'<div style="flex:1;background:{TERRA};color:{CREME};border-radius:999px;padding:15px 0;text-align:center;font-weight:700;font-size:19px">Appeler</div>'
            f'<div style="flex:1;border:2.5px solid {CAFE};border-radius:999px;padding:13px 0;text-align:center;font-weight:700;font-size:19px">WhatsApp</div></div>')
    chat = fl(x0 + 80, 620, 470,
              f'<div style="display:flex;align-items:center;gap:12px;padding:16px 22px;background:{SABLE1};border-bottom:1px solid #eee">'
              f'<div class="av" style="width:42px;height:42px;font-size:19px;background:{SAVANE}">P</div><div style="font-size:19px;font-weight:600">Un patient</div></div>'
              f'<div style="padding:20px"><div class="bub">Bonjour, je souhaite un rendez-vous avec…</div>'
              f'<div style="font-size:16px;color:{SABLE6};margin-top:12px">Message prérempli : il n\'écrit que son nom et ses disponibilités.</div></div>',
              "transform:rotate(-2deg)")
    modes = fl(x0 + 100, 1040, 460,
               f'<div style="padding:20px 24px 12px"><div class="lbl" style="margin-bottom:12px">③ Selon ton secrétariat</div>'
               + "".join(f'<span class="chip">{m}</span>' for m in ("Appel", "WhatsApp", "Formulaire", "Agenda en ligne")) + '</div>',
               "border-radius:24px 0 24px 0;transform:rotate(2deg)")
    return (texte(3, "③ Le rendez-vous", "Le rendez-vous,<br><em>sans chercher</em>",
                  "Appel, WhatsApp, formulaire ou agenda en ligne&nbsp;: comme ton cabinet travaille vraiment.", 90)
            + chat + modes + telephone(x0 + 600, 560, 4, page, 590) + pied(3))


def d5():
    x0 = 4320
    urgence = fl(x0 + 80, 620, 600,
                 f'<div style="border-left:10px solid {ROUGE};padding:24px 28px">'
                 f'<div class="lbl" style="color:{ROUGE}">④ En haut de la page contact</div>'
                 f'<div style="font-size:30px;font-weight:800;line-height:1.2;letter-spacing:-.01em;margin-top:12px">En cas d\'urgence, ne nous écrivez&nbsp;pas&nbsp;:</div>'
                 f'<div style="font-size:23px;line-height:1.4;margin-top:8px">appelez les services d\'urgence ou rendez-vous aux urgences de l\'hôpital le plus proche.</div></div>',
                 "transform:rotate(-2deg)")
    sobre = fl(x0 + 540, 960, 440,
               f'<div style="padding:20px 24px"><div class="lbl" style="margin-bottom:6px">Un ton sobre</div>'
               f'<div class="chk"><div class="ko" style="width:24px;height:24px;font-size:13px">✕</div><span style="text-decoration:line-through;color:#9b9488">«&nbsp;Le meilleur cabinet de Dakar&nbsp;»</span></div>'
               f'<div class="chk"><div class="ko" style="width:24px;height:24px;font-size:13px">✕</div><span style="text-decoration:line-through;color:#9b9488">Photos «&nbsp;avant / après&nbsp;»</span></div>'
               f'<div class="chk"><i>✓</i>Des informations vérifiables</div></div>',
               "border-radius:24px 0 24px 0;transform:rotate(2deg)")
    return (texte(4, "④ Urgences et déontologie", "Les urgences&nbsp;:<br><em>une phrase claire</em>",
                  "Un message n'est jamais traité en urgence&nbsp;: dis-le. Et garde un ton sobre, sans publicité.", 90)
            + urgence + sobre + pied(4))


def d6():
    x0 = 5400
    cadenas = (f'<svg width="16" height="18" viewBox="0 0 16 18" style="vertical-align:-2px;margin-right:6px"><rect x="1" y="8" width="14" height="10" rx="2" fill="{SAVANE}"/>'
               f'<path d="M4 8 V5 a4 4 0 0 1 8 0 V8" stroke="{SAVANE}" stroke-width="2.4" fill="none"/></svg>')
    form = fl(x0 + 80, 560, 560,
              navig(f'{cadenas}https://ton-cabinet.sn/rendez-vous')
              + f'<div style="padding:14px 28px 22px">'
              f'<div class="champ">Nom</div><div class="champ">Téléphone</div>'
              f'<div style="font-size:17px;font-weight:700;color:{SABLE6};margin:16px 0 10px">Motif général</div>'
              + "".join(f'<span class="chip">{m}</span>' for m in ("Consultation", "Suivi", "Vaccination"))
              + f'<div class="champ" style="display:flex;align-items:center;justify-content:space-between;border-style:dashed">'
              f'<span style="text-decoration:line-through;color:#b1aa9e">Symptômes détaillés</span>'
              f'<div class="ko" style="width:28px;height:28px;font-size:15px">✕</div></div></div>',
              "transform:rotate(-2deg)")
    conf = fl(x0 + 600, 1000, 380,
              f'<div style="padding:18px 22px"><div class="chk"><i>✓</i>Site en HTTPS</div><div class="chk"><i>✓</i>Page «&nbsp;Confidentialité&nbsp;»</div>'
              f'<div class="chk"><i>✓</i>Une adresse du cabinet</div></div>',
              "border-radius:24px 0 24px 0;transform:rotate(3deg)")
    return (texte(5, "⑤ Données de santé", "Le formulaire&nbsp;:<br><em>le strict minimum</em>",
                  "Pas de symptômes détaillés&nbsp;: un motif général suffit pour organiser le rendez-vous.", 86)
            + form + conf + pied(5))


def d7():
    x0 = 6480
    blog = fl(x0 + 80, 700, 500,
              navig("saibodanfakha.com/blog")
              + f'<div style="padding:26px 30px"><div style="font-size:16px;font-weight:700;color:{TERRA}">Blog · 1er décembre 2026</div>'
              f'<div style="font-size:35px;font-weight:800;line-height:1.08;letter-spacing:-0.02em;margin-top:12px">Site web pour cabinet médical au Sénégal&nbsp;: le&nbsp;guide</div>'
              f'<div style="font-size:18px;color:{SABLE6};margin-top:12px">Ce qu\'il doit contenir, point par point</div></div>',
              "transform:rotate(-2deg)")
    px, py = x0 + 640, 600
    page = (f'<div style="height:150px;background:#EEF0E3;position:relative">'
            f'<i style="position:absolute;left:146px;top:36px;width:24px;height:76px;border-radius:5px;background:{SAVANE}"></i>'
            f'<i style="position:absolute;left:120px;top:62px;width:76px;height:24px;border-radius:5px;background:{SAVANE}"></i></div>'
            f'<div style="padding:18px 20px"><div style="font-size:25px;font-weight:800;line-height:1.15">Ton cabinet</div>'
            f'<div style="font-size:15px;color:{SAVANE};font-weight:700;margin-top:6px">Consultations · sur rendez-vous</div>'
            f'<div style="margin-top:14px">' + "".join(f'<div class="plat" style="font-size:17px;padding:9px 0">{p}{bar(50)}</div>' for p in ("Lundi", "Mardi", "Samedi")) + '</div>'
            f'<div style="margin-top:16px;background:{TERRA};color:{CREME};border-radius:999px;padding:14px;text-align:center;font-weight:700;font-size:19px">Prendre rendez-vous</div></div>')
    return (texte(6, "La liste complète", 'Ton cabinet répond<br><em>en 10 <span style="white-space:nowrap">secondes&nbsp;?</span></em>',
                  "Tout est dans l'article, lien en bio. Un avis sur le site de ton cabinet&nbsp;? Écris-moi.", 88)
            + ondes(px + 170, py + 300, (420, 520, 620)) + blog + telephone(px - 20, py, 5, page, 580) + pied(6, "LIEN EN BIO ↗"))


def html():
    corps = (gb.carte_svg() + croix_carte() + trajet_medical()
             + f'<div class="fade" style="top:0;height:{MAP_TOP + 140}px;background:linear-gradient({CREME} 72%,rgba(254,243,226,0))"></div>'
             + f'<div class="fade" style="top:{MAP_BOT - 110}px;bottom:0;background:linear-gradient(rgba(254,243,226,0),{CREME} 45%)"></div>'
             + "".join(f'<div class="ribbon" style="left:{k * 1080}px;right:auto;width:1080px"><i style="background:{CAFE}"></i><i style="background:{TERRA}"></i><i style="background:{SAVANE}"></i></div>' for k in range(N))
             + d1() + d2() + d3() + d4() + d5() + d6() + d7())
    return (f'<!DOCTYPE html><html lang="fr"><head><meta charset="UTF-8">{FONTS}<style>{CSS}</style></head>'
            f'<body><div class="pano">{corps}</div></body></html>')


async def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, "_panorama.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(html())
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": W, "height": H})
        await pg.goto("file:///" + path.replace("\\", "/"), wait_until="networkidle")
        await pg.evaluate("document.fonts.ready")
        bad = await pg.evaluate("""() => [...document.querySelectorAll('.tx, .foot, .swipe, .fl, .tile')].map(e => {
            const r = e.getBoundingClientRect(); return [Math.floor(r.left / 1080), Math.floor((r.right - 1) / 1080), e.className, Math.round(r.bottom)] })
            .filter(a => a[0] !== a[1] || a[3] > 1270)""")
        print("à cheval ou trop bas :", bad or "aucun")
        full = os.path.join(OUT_DIR, "_panorama.png")
        await pg.screenshot(path=full)
        await b.close()
    os.remove(path)
    im = Image.open(full)
    for i in range(N):
        cible = os.path.join(OUT_DIR, f"Instagram-{i + 1:02d}.png")
        if os.path.exists(cible):
            os.remove(cible)  # Windows refuse parfois d'écraser un PNG encore ouvert en aperçu
        im.crop((i * 1080, 0, (i + 1) * 1080, H)).save(cible)
    im.resize((W // 4, H // 4)).save(os.path.join(OUT_DIR, "_panorama-apercu.png"))
    print("[OK] 7 diapos")


if __name__ == "__main__":
    asyncio.run(main())
