"""Vœux 2027, étape 1/3 : ciel d'aube procédural (panorama HDR).
Usage : python ciel_bonne_annee.py ciel.exr 8192 apercu.png
Requis (étapes 1 à 3) : Python 3.11, pip install bpy==5.0.1 numpy scipy pillow OpenEXR fonttools skia-pathops"""
import sys, numpy as np
from scipy.ndimage import map_coordinates, gaussian_filter
import OpenEXR

def fbm(n, beta, seed, aniso=(1, 1)):
    r = np.random.default_rng(seed)
    f = np.fft.rfft2(r.standard_normal((n, n)).astype(np.float32))
    ky = np.fft.fftfreq(n)[:, None] * n * aniso[0]; kx = np.fft.rfftfreq(n)[None] * n * aniso[1]
    k = np.hypot(kx, ky); k[0, 0] = 1
    f *= np.where(k < 2.5, 0, k ** (-beta / 2))
    a = np.fft.irfft2(f, (n, n)); return ((a - a.mean()) / a.std()).astype(np.float32)

def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def lin(h):
    c = np.array([int(h[i:i+2], 16) / 255 for i in (1, 3, 5)]); return np.where(c < .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)

def ciel(out, sun_dir, W=8192):
    H = W // 2
    u = (np.arange(W) + .5) / W; v = (np.arange(H) + .5) / H      # v = 0 en bas
    az = -(u - .5) * 2 * np.pi; el = (v - .5) * np.pi
    ce, se = np.cos(el)[:, None].astype(np.float32), np.sin(el)[:, None].astype(np.float32)
    dx, dy = ce * np.cos(az)[None].astype(np.float32), ce * np.sin(az)[None].astype(np.float32)
    s = np.asarray(sun_dir, np.float32); s /= np.linalg.norm(s)
    cosg = np.clip(dx * s[0] + dy * s[1] + se * s[2], -1, 1); g = np.degrees(np.arccos(cosg))
    # écart horizontal au soleil : sert à réchauffer le côté du levant
    sa = np.arctan2(s[1], s[0]); day = np.broadcast_to((np.cos(az - sa) * .5 + .5)[None], cosg.shape).astype(np.float32)
    e = np.degrees(el)
    def grad(stops):
        p = [a for a, _ in stops]; c = np.array([lin(h) * k for _, (h, k) in stops])
        return np.stack([np.interp(e, p, c[:, i]) for i in range(3)], -1)[:, None].astype(np.float32)
    east = grad([(-90, ("#20151A", 1)), (0, ("#FFB878", 1.15)), (2.5, ("#FFA566", 1.0)), (7, ("#F0805A", .78)), (13, ("#C2606A", .55)), (21, ("#7C4A72", .42)), (32, ("#43365F", .33)), (46, ("#231F42", .30)), (90, ("#120F26", .3))])
    west = grad([(-90, ("#20151A", 1)), (0, ("#8C7C9E", .8)), (6, ("#C08CA0", .95)), (16, ("#A487AE", .8)), (35, ("#5A5688", .6)), (90, ("#1A1838", .5))])
    m = smooth(.15, .95, day)[..., None]; sky = east * m + west * (1 - m)
    gl = lambda d: np.exp(-g / d)[..., None]
    halo = lin("#FFD9A0") * 2.4 * gl(1.9) + lin("#FFB469") * 1.0 * gl(5.5) + lin("#FF7E4A") * .42 * gl(15)
    # --- Nuages : deux nappes projetées en perspective sur un plan
    N = 4096; up = np.maximum(se, 0) + .035
    def nappe(tex, px, py, cell):
        return map_coordinates(tex, [(py * cell) % N, (px * cell) % N], order=1, mode="grid-wrap")
    warp = fbm(N, 3.2, 5)
    def couche(seed, beta, aniso, cell, lo, hi, rot, fine):
        big, tex = fbm(N, 3.4, seed + 40), fbm(N, beta, seed, aniso)
        t = tex + fine * fbm(N, 1.9, seed + 9) + 1.15 * big
        yy, xx = np.mgrid[:N, :N].astype(np.float32)
        t = map_coordinates(t, [yy + 26 * warp, xx + 26 * np.roll(warp, 900, 0)], order=1, mode="grid-wrap")
        dens = smooth(lo, hi, t)
        # lumière rasante : épaisseur traversée en direction du soleil
        c, d = np.cos(rot), np.sin(rot); R = np.array([[c, -d], [d, c]]); sd = R @ (s[:2] / np.hypot(*s[:2]))
        thick = sum(np.roll(dens, (-int(sd[1] * k), -int(sd[0] * k)), (0, 1)) for k in (6, 14, 26, 42, 62)) / 5
        lit = np.exp(-1.9 * gaussian_filter(thick, 2, mode="wrap"))
        px, py = dx / up, dy / up; qx, qy = c * px - d * py, d * px + c * py
        return nappe(dens, qx, qy, cell), nappe(lit, qx, qy, cell)
    near = np.exp(-g / 26)[..., None]; wide = np.exp(-g / 60)[..., None]
    for seed, beta, aniso, cell, lo, hi, rot, fine, op in ((11, 3.0, (1, 2.6), 420, 1.1, 3.4, .5, .12, .5), (23, 2.6, (1, 1.7), 330, 1.15, 3.1, -.25, .18, .9)):
        d, l = couche(seed, beta, aniso, cell, lo, hi, rot, fine)
        fade = smooth(1.0, 7, np.broadcast_to(e[:, None], g.shape)); a = (d * fade * op)[..., None]
        shade = lin("#4A3350") * .42 + lin("#B4524A") * .40 * wide
        light = lin("#FF9C6B") * .85 * wide + lin("#FFC98A") * 1.9 * near + lin("#8C6C9A") * .20
        sky = sky * (1 - a) + (shade * (1 - l[..., None]) + light * l[..., None]) * a
    sky = sky + halo
    disc = smooth(1.34, 1.16, g)[..., None]; sky = sky * (1 - disc) + lin("#FFE2A8") * 26 * disc
    low = (e < 0)[:, None, None]; sky = np.where(low, lin("#2A1A1E") * .5, sky)
    img = np.ascontiguousarray(sky[::-1].astype(np.float16))
    OpenEXR.File({"compression": OpenEXR.ZIP_COMPRESSION, "type": OpenEXR.scanlineimage}, {"RGB": img}).write(out)
    return sky
if __name__ == "__main__":
    from PIL import Image
    sky = ciel(sys.argv[1], (-1.0444, 10.2, .82), int(sys.argv[2]))
    H, W = sky.shape[:2]; k = W / 360; cx = int(.25 * W)
    c = sky[int(H/2 - 3*k):int(H/2 + 45*k), int(cx - 28*k):int(cx + 28*k)][::-1]
    c = 1 - np.exp(-c * 1.1); Image.fromarray((np.clip(c, 0, 1) ** (1/2.2) * 255).astype(np.uint8)).resize((1000, 857)).save(sys.argv[3])
