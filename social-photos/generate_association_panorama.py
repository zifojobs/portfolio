"""Post 2 de l'article du 15/12/2026 (Site web pour association de ressortissants : le guide) — skill visuel-projet.
Même direction que generate_italie_panorama.py (19/11) : couleurs de la fiche Google, Schibsted Grotesk seule,
écrans qui flottent, aucune photo, jamais le vert de WhatsApp.
Idée : le décor continu n'est plus une carte mais LA PAGE DU CAHIER du trésorier (lignes réglées sur les 7 diapos) ;
le trajet en pointillés part du cahier (diapo 1) et arrive au site de l'association (diapo 7).
Textes : SEO/posts/2026-12-15.md (Post 2) et l'article. Aucun montant, aucun nom de membre (barres grises).
Usage : python generate_association_panorama.py  →  visuels-association-panorama-png/Instagram-01..07.png"""
import asyncio
import math
import os

from PIL import Image
from playwright.async_api import async_playwright

import generate_fiche_gb_panorama as gb
import generate_restaurant_panorama as r
import generate_italie_panorama as it
from generate_fiche_gb_panorama import CAFE, CREME, SABLE1, SABLE6, TERRA, SAVANE, W, H, N, MAP_TOP, MAP_BOT, fl, pin, ondes, pied
from generate_restaurant_panorama import texte, bar, navig, telephone

OUT_DIR = os.path.join(gb.base.BASE_DIR, "visuels-association-panorama-png")
ROUGE = "#B3261E"
CSS = r.CSS + f"""
.pg{{display:flex;align-items:center;gap:14px;padding:15px 24px;border-top:1px solid #eee;font-size:22px;font-weight:600}}
.pg .n{{width:34px;height:34px;border-radius:50%;background:{SABLE1};border:2px solid {CAFE};display:flex;align-items:center;justify-content:center;font-size:17px;font-weight:800;flex:none}}
.pg.top{{background:#FCEBDD}} .pg.top .n{{background:{TERRA};border-color:{TERRA};color:#fff}}
.ligne{{display:flex;align-items:center;gap:14px;padding:13px 0;border-bottom:1.5px solid #E8DFCB;font-size:21px;font-weight:500}}
.ligne .q{{margin-left:auto;font-weight:800;color:{TERRA};font-size:26px}}
.cle{{display:flex;justify-content:space-between;align-items:center;padding:14px 0;border-bottom:1px solid #eee;font-size:21px}}
.cle b{{color:{SAVANE}}}
.badge{{display:inline-block;font-size:17px;font-weight:700;border-radius:999px;padding:6px 14px}}
.grp{{display:flex;align-items:center;gap:12px;padding:16px 22px;background:{SABLE1};border-bottom:1px solid #eee}}
"""

# trajet : du cahier (diapo 1) au site de l'association (diapo 7)
Y0, AMP = 1000, 70
gb.ETAPES = [(k * 1080 + (860 if k == 0 else 540 if k == 6 else 540), 0) for k in range(N)]
gb.ETAPES[:] = [(x, round(Y0 + AMP * math.sin(x / 520))) for x, _ in gb.ETAPES]
E = gb.ETAPES


def cahier_fond():
    """La page réglée du cahier, continue sur les 7 diapos ; la marge rouge seulement au début."""
    lignes = "".join(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="#E2D3B6" stroke-width="2"/>'
                     for y in range(MAP_TOP - 40, MAP_BOT + 80, 48))
    marge = f'<line x1="56" y1="{MAP_TOP - 80}" x2="56" y2="{MAP_BOT + 80}" stroke="#E7A98B" stroke-width="3"/>'
    trous = "".join(f'<circle cx="26" cy="{y}" r="9" fill="#F1E2C8"/>' for y in range(MAP_TOP + 20, MAP_BOT, 150))
    return f'<svg width="{W}" height="{H}" style="position:absolute;left:0;top:0" xmlns="http://www.w3.org/2000/svg">{lignes}{marge}{trous}</svg>'


def trajet():
    d = f"M{E[0][0]} {E[0][1]}" + "".join(f" L{x} {Y0 + AMP * math.sin(x / 520):.0f}" for x in range(E[0][0] + 30, E[-1][0] + 1, 30))
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="9" fill="{TERRA}"/>' for x, y in E[1:-1])
    return (f'<svg width="{W}" height="{H}" style="position:absolute;left:0;top:0;z-index:1" xmlns="http://www.w3.org/2000/svg">'
            f'<path d="{d}" stroke="{TERRA}" stroke-width="7" fill="none" stroke-dasharray="2 20" stroke-linecap="round"/>{dots}</svg>')


def d1():
    cahier = fl(90, 590, 560,
                f'<div style="padding:24px 30px 26px;background:#FFFDF8">'
                f'<div style="font-size:26px;font-weight:800;letter-spacing:-.02em">Cahier de la caisse</div>'
                + "".join(f'<div class="ligne">{a}<span style="flex:1"></span>{bar(w)}<span class="q">{q}</span></div>'
                          for a, w, q in (("Cotisations", 90, "✓"), ("Cotisations", 70, "?"), ("Don · forage", 110, "?"), ("Dépense", 80, "?")))
                + '</div>', "transform:rotate(-3deg)")
    bulle = (f'<div style="position:absolute;z-index:4;left:640px;top:720px;width:360px;background:#fff;border-radius:24px 24px 24px 6px;'
             f'padding:20px 24px;font-size:24px;font-weight:600;line-height:1.3;box-shadow:0 30px 60px -14px rgba(42,24,16,.35);transform:rotate(3deg)">'
             f'<div class="lbl" style="margin-bottom:6px">Groupe de l\'association</div>Où en est la caisse&nbsp;?</div>')
    return (texte(0, "Guide · associations", 'Ton association<br>de ressortissants<br><em>a-t-elle un <span style="white-space:nowrap">site&nbsp;?</span></em>',
                  "Le guide pour le bureau, étape par étape.", 86)
            + cahier + bulle
            + '<div class="swipe" style="left:780px;top:1170px">GLISSE →</div>' + pied(0))


def d2():
    x0 = 1080
    msgs = (("Réunion samedi&nbsp;?", False), ("Toutes nos condoléances 🤲", False), ("Qui a le PV de la dernière AG&nbsp;?", True),
            ("Bienvenue aux nouveaux&nbsp;!", False), ("Et la caisse, on en est où&nbsp;?", True))
    groupe = fl(x0 + 150, 560, 640,
                f'<div class="grp"><div class="av" style="width:46px;height:46px;font-size:20px;background:{SAVANE}">A</div>'
                f'<div><div style="font-size:21px;font-weight:700">Groupe de l\'association</div>'
                f'<div style="font-size:16px;color:{SABLE6}">Messages non lus</div></div></div>'
                f'<div style="padding:18px 22px;display:flex;flex-direction:column;gap:11px">'
                + "".join(f'<div class="bub{" me" if q else ""}" style="{"font-weight:700;color:" + TERRA if q else ""}">{t}</div>' for t, q in msgs)
                + '</div>', "transform:rotate(-2deg)")
    return (texte(1, "① Le groupe WhatsApp", "Il reste utile,<br><em>mais rien ne s'y retrouve</em>",
                  "Le compte rendu de l'AG est noyé. Le nouveau membre n'a rien vu.", 84)
            + groupe + pied(1))


def d3():
    x0 = 2160
    pages = ("Accueil", "Projets réalisés", "Le bureau", "Actualités", "Nous soutenir")
    site = fl(x0 + 110, 600, 560,
              navig("ton-association.sn")
              + "".join(f'<div class="pg{" top" if k == 1 else ""}"><div class="n">{k + 1}</div>{p}'
                        f'{"<span class=badge style=margin-left:auto;background:#fff;color:" + TERRA + ">la plus importante</span>" if k == 1 else ""}</div>'
                        for k, p in enumerate(pages)),
              "transform:rotate(-2deg)")
    page = (f'<div style="height:130px;background:#E3E8CF"></div><div style="padding:16px 18px">'
            f'<div style="font-size:21px;font-weight:800">Nos projets au village</div>'
            + "".join(f'<div class="skel" style="width:{w}%;margin-top:12px"></div>' for w in (90, 72, 84)) + '</div>')
    return (texte(2, "② Le site public", "Cinq pages<br><em>suffisent</em>",
                  "Accueil, projets réalisés, bureau, actualités, nous soutenir.")
            + site + telephone(x0 + 700, 700, 5, page, 440) + pied(2))


def forage(fini):
    """Petit forage dessiné : la plaine vide (avant), puis le château d'eau et le robinet (après)."""
    sol = f'<rect x="0" y="210" width="400" height="70" fill="{"#D3DDBA" if fini else "#E7D8BC"}"/>'
    if not fini:
        return (sol + f'<path d="M60 210 q 20 -18 40 0 M250 210 q 25 -20 50 0" stroke="#C9B48E" stroke-width="5" fill="none"/>'
                f'<circle cx="320" cy="60" r="30" fill="#F2C48A"/>')
    return (sol + f'<g stroke="{CAFE}" stroke-width="7" stroke-linecap="round"><line x1="150" y1="210" x2="170" y2="110"/>'
            f'<line x1="250" y1="210" x2="230" y2="110"/><line x1="160" y1="160" x2="240" y2="160"/></g>'
            f'<rect x="140" y="50" width="120" height="66" rx="10" fill="{SAVANE}"/>'
            f'<rect x="140" y="50" width="120" height="16" rx="6" fill="{CAFE}"/>'
            f'<path d="M290 210 L290 170 L320 170" stroke="{CAFE}" stroke-width="8" fill="none"/>'
            f'<path d="M320 182 q 0 14 6 20 q 6 -6 6 -20 z" fill="#6FA8C9"/><circle cx="326" cy="200" r="8" fill="#6FA8C9"/>')


def d4():
    x0 = 3240
    carte = lambda x, y, rot, lbl, fini: fl(x, y, 410,
        f'<div style="position:relative"><svg viewBox="0 0 400 280" width="410" height="287" style="display:block;background:#FFF8EC">{forage(fini)}</svg>'
        f'<span class="badge" style="position:absolute;left:16px;top:14px;background:{CAFE if not fini else SAVANE};color:#fff">{lbl}</span></div>'
        f'<div style="padding:16px 20px 20px;font-size:21px;font-weight:700">{"Le terrain, avant le projet" if not fini else "Forage · terminé ✓"}</div>',
        f"transform:rotate({rot}deg);border-radius:0 40px 0 40px")
    fleche = (f'<svg width="120" height="80" style="position:absolute;z-index:4;left:{x0 + 470}px;top:760px" viewBox="0 0 120 80">'
              f'<path d="M6 50 Q 60 0 104 40" stroke="{TERRA}" stroke-width="7" fill="none" stroke-linecap="round"/>'
              f'<path d="M88 26 L108 42 L84 52" stroke="{TERRA}" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>')
    return (texte(3, "③ Les projets réalisés", "Des photos avant/après,<br><em>c'est ce qui fait donner</em>",
                  "Ce qui a été fait, où, quand, avec quelles contributions.", 80)
            + carte(x0 + 70, 620, -3, "Avant", False) + carte(x0 + 590, 660, 2, "Après", True) + fleche + pied(3))


def d5():
    x0 = 4320
    bureau = fl(x0 + 80, 600, 500,
                f'<div style="padding:22px 26px"><div class="lbl">Le bureau enregistre</div>'
                + "".join(f'<div class="chk"><i>✎</i>{t}<span style="flex:1"></span>{bar(w)}</div>'
                          for t, w in (("Versement", 90), ("Don", 70), ("Dépense", 110), ("Réunion et PV", 60)))
                + '</div>', "transform:rotate(-2deg)")
    page = (f'<div style="padding:34px 22px 0"><div style="font-size:15px;color:{SABLE6};font-weight:600">Espace membre</div>'
            f'<div style="font-size:25px;font-weight:800;letter-spacing:-.02em;margin-top:4px">Ma situation</div>'
            f'<div class="badge" style="background:#EEF0E2;color:{SAVANE};margin-top:12px">À jour ✓</div>'
            f'<div style="font-size:17px;font-weight:700;margin-top:24px">Caisse de l\'association</div>'
            + "".join(f'<div style="margin-top:12px">{bar(w)}</div>' for w in (250, 190, 220))
            + f'<div style="margin-top:22px;font-size:15px;color:{SABLE6}">🔒 Lecture seule</div></div>')
    return (texte(4, "④ La caisse", "Le bureau écrit,<br><em>les membres consultent</em>",
                  "Un calcul fait par la machine ne se discute pas en réunion.", 86)
            + bureau + telephone(x0 + 640, 640, 4, page, 520) + pied(4))


def d6():
    x0 = 5400
    cles = "".join(f'<div class="cle"><span>{a}</span><b>Association ✓</b></div>' for a in ("Nom de domaine", "Hébergement", "Accès administrateur"))
    titre = fl(x0 + 80, 620, 580,
               f'<div style="padding:24px 30px"><div class="lbl">⑤ Au nom de qui&nbsp;?</div>{cles}'
               f'<div style="display:flex;align-items:center;gap:12px;margin-top:16px"><div class="ko" style="width:40px;height:40px;font-size:20px">✕</div>'
               f'<span style="font-size:19px;color:{SABLE6}">Au nom d\'un membre du bureau</span></div></div>',
               "transform:rotate(-2deg)")
    fiche = fl(x0 + 640, 870, 360,
               f'<div style="padding:20px 24px"><div style="font-size:22px;font-weight:800">Fiche des accès</div>'
               f'<div style="font-size:17px;color:{SABLE6};margin-top:6px">Transmise à chaque passation</div>'
               f'<div style="margin-top:12px">{bar(260)}<br>{bar(200)}</div></div>',
               "border-radius:24px 0 24px 0;transform:rotate(4deg)")
    return (texte(5, "⑤ Les accès", "Le site appartient<br><em>à l'association</em>",
                  "Le bureau change, le site reste. Pas au nom d'un membre.", 90)
            + titre + fiche + pied(5))


def d7():
    x0 = 6480
    blog = fl(x0 + 70, 660, 520,
              navig("saibodanfakha.com/blog")
              + f'<div style="padding:26px 30px"><div style="font-size:16px;font-weight:700;color:{TERRA}">Blog · 15 décembre 2026</div>'
              f'<div style="font-size:34px;font-weight:800;line-height:1.08;letter-spacing:-0.02em;margin-top:12px">Site web pour association de ressortissants&nbsp;: le guide</div>'
              f'<div style="font-size:18px;color:{SABLE6};margin-top:12px">Les pages, les dons, la caisse, les accès, et les questions à poser avant de signer</div></div>',
              "transform:rotate(-2deg)")
    return (texte(6, "Le guide complet", 'Un projet pour<br><em>ton <span style="white-space:nowrap">association&nbsp;?</span></em>',
                  "Le guide complet est dans l'article, lien en bio. Écris-moi.", 90)
            + it.baobab(x0 + 840, 1120, 230) + blog
            + pied(6, "LIEN EN BIO ↗"))


def html():
    corps = (cahier_fond() + trajet()
             + f'<div class="fade" style="top:0;height:{MAP_TOP + 120}px;background:linear-gradient({CREME} 72%,rgba(254,243,226,0))"></div>'
             + f'<div class="fade" style="top:{MAP_BOT - 20}px;bottom:0;background:linear-gradient(rgba(254,243,226,0),{CREME} 45%)"></div>'
             + "".join(f'<div class="ribbon" style="left:{k * 1080}px;right:auto;width:1080px"><i style="background:{CAFE}"></i><i style="background:{TERRA}"></i><i style="background:{SAVANE}"></i></div>' for k in range(N))
             + d1() + d2() + d3() + d4() + d5() + d6() + d7())
    return (f'<!DOCTYPE html><html lang="fr"><head><meta charset="UTF-8">{r.FONTS}<style>{CSS}</style></head>'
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
        bad = await pg.evaluate("""() => [...document.querySelectorAll('.tx, .foot, .swipe, .fl')].map(e => {
            const r = e.getBoundingClientRect(); return [Math.floor(r.left / 1080), Math.floor((r.right - 1) / 1080), e.className, Math.round(r.bottom)] })
            .filter(a => a[0] !== a[1])""")
        print("éléments à cheval sur deux diapos :", bad or "aucun")
        full = os.path.join(OUT_DIR, "_panorama.png")
        await pg.screenshot(path=full)
        await b.close()
    os.remove(path)
    im = Image.open(full)
    for i in range(N):
        im.crop((i * 1080, 0, (i + 1) * 1080, H)).save(os.path.join(OUT_DIR, f"Instagram-{i + 1:02d}.png"))
    im.resize((W // 4, H // 4)).save(os.path.join(OUT_DIR, "_panorama-apercu.png"))
    os.remove(full)
    print("[OK] 7 diapos")


if __name__ == "__main__":
    asyncio.run(main())
