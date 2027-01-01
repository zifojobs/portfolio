"""Vœux 2027, étape 3/3 : développement photo (brume, rayons, halo, courbe, grain).
Usage : python developpement_bonne_annee.py sortie.exr bonne-annee-2027/fond-<format>.png <carre|statut>
Le texte est ajouté ensuite par generate_bonne_annee.cjs."""
import sys, numpy as np, OpenEXR
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom, map_coordinates
SRC, OUT, FMT = sys.argv[1:4]; EXPO = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
HZ = {"carre": 520, "statut": 985}[FMT]
f = OpenEXR.File(SRC); ch = {p.name(): p.channels for p in f.parts}
c = next(v for k, v in ch["ViewLayer.Combined"].items()).pixels[..., :3].astype(np.float32)
z = next(iter(ch["ViewLayer.Depth"].values())).pixels.astype(np.float32).squeeze()
H, W = z.shape; k = W / 1080; sx, sy = (540 - 1080 * .1024) * k, (HZ - 86.8) * k
lin = lambda h: np.array([(int(h[i:i+2], 16) / 255) ** 2.2 for i in (1, 3, 5)], np.float32)
yy, xx = np.mgrid[:H, :W].astype(np.float32); r = np.hypot(xx - sx, yy - sy) / k
# cristaux à l'ombre au pied du premier 2 : on les ramène au blanc rosé du sel (sinon tache brune)
for px, py, rx, ry in ((130, 66, 40, 52), (291, 66, 22, 44)):
    m = np.clip(1.6 - np.hypot((xx / k - px) / rx, (yy / k - HZ - py) / ry) * 1.6, 0, 1) * np.clip((c[..., 0] / np.maximum(c[..., 2], 1e-4) - 1.5) * 2, 0, 1) * (z < 11.5)
    m = gaussian_filter(m, 1.0 * k)[..., None]; L0 = (c @ np.array([.2126, .7152, .0722], np.float32))[..., None]
    c = c * (1 - m) + np.array([1.14, .97, .98], np.float32) * (L0 * 1.5 + .13) * m
# brume de distance, dorée côté soleil
far = np.clip(z, 0, 1e5); T = np.exp(-np.maximum(far - 14, 0) / 75)[..., None]; T = .30 + .70 * T; T = np.where((z > 2000)[..., None], 1, T)
T = gaussian_filter(T[..., 0], .7 * k)[..., None]
hz = lin("#F2A57E") * .85 + lin("#FFC98A") * 1.3 * np.exp(-r / 210)[..., None]
c = c * T + hz * (1 - T)
# brume rasante au ras de l'eau, derrière les chiffres
band = np.exp(-((yy / k - HZ) / 17) ** 2) * gaussian_filter((far > 13).astype(np.float32), .7 * k); c = c * (1 - .42 * band[..., None]) + hz * 1.05 * (.42 * band)[..., None]
def blur(a, s):
    q = max(1, int(s * k / 6)); b = a[:H // q * q, :W // q * q].reshape(H // q, q, W // q, q, 3).mean((1, 3))
    b = np.stack([gaussian_filter(b[..., i], s * k / q, mode="nearest") for i in range(3)], -1)
    o = np.stack([zoom(b[..., i], (H / b.shape[0], W / b.shape[1]), order=1) for i in range(3)], -1); return o[:H, :W]
hot = np.maximum(c - 1.0, 0); hot = np.minimum(hot, 26)
# rayons : flou radial depuis le soleil, à travers l'ouverture du 0
q = max(1, int(2 * k)); h2 = np.minimum(c[::q, ::q], 9) * np.clip((c[::q, ::q].max(-1, keepdims=True) - .95) * 1.5, 0, 1); acc = np.zeros_like(h2); yq, xq = np.mgrid[:h2.shape[0], :h2.shape[1]].astype(np.float32)
for i in range(70):
    t = 1 - .62 * i / 70; p = [(yq - sy / q) * t + sy / q, (xq - sx / q) * t + sx / q]
    acc += np.stack([map_coordinates(h2[..., j], p, order=1, mode="nearest") for j in range(3)], -1) * .972 ** i
acc = np.stack([zoom(gaussian_filter(acc[..., j] / 70, 1.2), (H / acc.shape[0], W / acc.shape[1]), order=1)[:H, :W] for j in range(3)], -1)
bloom = .30 * blur(hot, 5) + .30 * blur(hot, 18) + .26 * blur(hot, 55) + .24 * blur(hot, 150)
acc *= np.exp(-np.maximum(yy / k - HZ - 130, 0) / 110)[..., None]
c = c + bloom * lin("#FFD2A0") * 1.1 + acc * lin("#FFB877") * .24
# courbe filmique douce : hautes lumières qui fondent vers le crème
c *= EXPO; L = (c @ np.array([.2126, .7152, .0722], np.float32))[..., None]
tm = lambda x: x * (1 + x / 16) / (1 + x * .86)
a, b = tm(c), c * (tm(L) / np.maximum(L, 1e-5)); c = np.clip(.62 * a + .38 * b, 0, 1)
s = c ** (1 / 2.2); s = s + .34 * (s - .45) * (4 * s * (1 - s)); g = s.mean(-1, keepdims=True); s = g + (s - g) * 1.06
s *= 1 - .20 * np.clip(np.hypot((xx / W - .5) * 1.1, (yy / H - .5)) - .38, 0, 1)[..., None] * 2
n = np.random.default_rng(1).normal(0, 1, (H, W)).astype(np.float32); s += (gaussian_filter(n, .6) * .011)[..., None]
Image.fromarray((np.clip(s, 0, 1) * 255 + .5).astype(np.uint8)).resize((1080, round(H / k)), Image.LANCZOS).save(OUT)
