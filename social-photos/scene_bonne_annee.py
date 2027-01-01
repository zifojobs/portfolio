"""Vœux 2027, étape 2/3 : scène 3D Blender (Cycles). 2027 taillé dans le sel au bord d'un salin,
soleil aligné dans l'ouverture du 0, tas de sel, pirogue vide. Un seul soleil visible : derrière les chiffres
le sol est une croûte mate, et l'eau ne reçoit qu'un reflet large (pas de disque).
Usage : python scene_bonne_annee.py Fraunces-600.ttf ciel.exr sortie.exr <carre|statut> 48 130"""
import math, os, sys, tempfile
import bpy, numpy as np
from mathutils import Vector
from fontTools.ttLib import TTFont
from fontTools.ttLib.removeOverlaps import removeOverlaps
FONT, SKY, OUT, FMT = sys.argv[1:5]
SPP = int(sys.argv[5]); PCT = int(sys.argv[6])
# hauteur image, ligne d'horizon (px depuis le haut)
H, HORIZON = {"carre": (1080, 520), "statut": (1920, 985)}[FMT]
DIST, FOCAL, CAM_H = 10.2, 36, .92
rng = np.random.default_rng(2027)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def rgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)
def mat(name, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links; b = n["Principled BSDF"]
    for k, v in kw.items(): b.inputs[k.replace("_", " ")].default_value = v
    return m, n, l, b
def noise(n, l, src, scale, detail, rough=.5):
    t = n.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = scale; t.inputs["Detail"].default_value = detail
    t.inputs["Roughness"].default_value = rough; l.new(src, t.inputs["Vector"]); return t
def bump(n, l, h, strength, dist, prev=None):
    b = n.new("ShaderNodeBump"); b.inputs["Strength"].default_value = strength; b.inputs["Distance"].default_value = dist
    l.new(h, b.inputs["Height"])
    if prev: l.new(prev.outputs[0], b.inputs["Normal"])
    return b
def mesh(name, v, f, m, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(m)
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    me.polygons.foreach_set("use_smooth", np.full(len(me.polygons), smooth)); return o
def vnoise(x, y, seed=0):
    """Bruit fractal lisse en 2D (somme de sinus aléatoires)."""
    r = np.random.default_rng(seed); z = 0
    for o in range(5):
        for _ in range(5):
            a = r.uniform(0, 2 * np.pi); k = 1.3 * 2 ** o
            z = z + np.sin((x * np.cos(a) + y * np.sin(a)) * k + r.uniform(0, 6.3)) / 1.75 ** o
    return z / 5

# ---------- Matière : sel ----------
def sel(name, sss, grain):
    m, n, l, b = mat(name, Base_Color=rgb("#F6EEE8"), Roughness=.42, Subsurface_Weight=sss, Subsurface_Scale=.16, IOR=1.54)
    b.inputs["Subsurface Radius"].default_value = (1.0, .52, .34)
    g = n.new("ShaderNodeNewGeometry").outputs["Position"]
    big = noise(n, l, g, 1.6, 6, .6)
    v = n.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 46; l.new(g, v.inputs["Vector"])
    fine = noise(n, l, g, 70, 3)
    b1 = bump(n, l, big.outputs[0], .35 * grain, .06); b2 = bump(n, l, v.outputs["Distance"], .30 * grain, .012, b1)
    b3 = bump(n, l, fine.outputs[0], .25 * grain, .006, b2); l.new(b3.outputs[0], b.inputs["Normal"])
    return m
salt = sel("sel taillé", .85, 1.0); crust = sel("sel brut", .6, 2.2)
crystal, *_ = mat("cristaux", Base_Color=rgb("#FFF8F2"), Roughness=.10, Transmission_Weight=.2, IOR=1.54, Subsurface_Weight=.4, Subsurface_Scale=.05)

# ---------- Chiffres ----------
tt = TTFont(FONT); cmap = tt.getBestCmap(); removeOverlaps(tt, [cmap[ord(c)] for c in "027"])
clean = os.path.join(tempfile.mkdtemp(), "c.ttf"); tt.save(clean); font = bpy.data.fonts.load(clean)
def digit(ch):
    cu = bpy.data.curves.new(ch, "FONT"); cu.body, cu.font, cu.size = ch, font, 1
    cu.extrude, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = .095, .0065, 3, 40
    o = bpy.data.objects.new("chiffre " + ch, cu); sc.collection.objects.link(o); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o); bpy.data.objects.remove(o)
    v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3)
    k = 3.0 / (v[:, 1].max() - v[:, 1].min()); v *= k
    w = np.stack([v[:, 0] - v[:, 0].min(), -v[:, 2], v[:, 1] - v[:, 1].min()], 1)
    me.vertices.foreach_set("co", w.ravel()); me.update(); me.materials.clear(); me.materials.append(salt)
    o = bpy.data.objects.new("chiffre " + ch, me); sc.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(32)) if hasattr(me, "set_sharp_from_angle") else None
    return o, w
GAP, SINK = .10, .16
ds = [digit(c) for c in "2027"]; x = -(sum(w[:, 0].max() for _, w in ds) + 3 * GAP) / 2
pts = []
for i, (o, w) in enumerate(ds):
    o.location = (x, 0, -SINK); w += (x, 0, -SINK); pts.append(w)
    if i == 1: X0 = x + w[:, 0].max() - x; X0 = (w[:, 0].min() + w[:, 0].max()) / 2
    x = w[:, 0].max() + GAP
ZC = 1.5 - SINK
SUN = Vector((X0, DIST, .82)).normalized()
print("SUN", tuple(round(a, 4) for a in SUN), "X0", X0)

# ---------- Cristaux cubiques accrochés aux chiffres ----------
CV = np.array([[a, b, c] for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], float)
CF = np.array([[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])
def cubes(name, P, S):
    q = rng.normal(size=(len(P), 4)); q /= np.linalg.norm(q, axis=1)[:, None]; w, a, b, c = q.T
    R = np.stack([1-2*(b*b+c*c), 2*(a*b-c*w), 2*(a*c+b*w), 2*(a*b+c*w), 1-2*(a*a+c*c), 2*(b*c-a*w), 2*(a*c-b*w), 2*(b*c+a*w), 1-2*(a*a+b*b)], 1).reshape(-1, 3, 3)
    V = np.einsum("nij,kj->nki", R, CV) * S[:, None, None] * rng.uniform(.75, 1.2, (len(P), 1, 3)) + P[:, None]
    F = CF[None] + 8 * np.arange(len(P))[:, None, None]
    return mesh(name, V.reshape(-1, 3).tolist(), F.reshape(-1, 4).tolist(), crystal)
P, S = [], []
for (o, _), w in zip(ds, pts):
    me = o.data; me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3)
    A, B, C = w[t[:, 0]], w[t[:, 1]], w[t[:, 2]]; ar = np.linalg.norm(np.cross(B - A, C - A), axis=1)
    k = rng.choice(len(t), 60000, p=ar / ar.sum()); r1, r2 = np.sqrt(rng.random(60000)), rng.random(60000)
    p = A[k] * (1 - r1)[:, None] + B[k] * (r1 * (1 - r2))[:, None] + C[k] * (r1 * r2)[:, None]
    n = vnoise(p[:, 0] * 1.7, p[:, 2] * 1.7 + p[:, 1], 3)
    dens = np.clip(.80 - p[:, 2] / .62 + .50 * n, 0, 1) ** 1.8 + .010 * (n > .6)
    keep = (rng.random(60000) < dens * .62) & (p[:, 2] > -.05); p = p[keep]
    P.append(p); S.append(np.clip(rng.lognormal(-4.35, .5, len(p)), .005, .036) * np.clip(1.25 - p[:, 2] * .35, .5, 1.2))
cubes("cristaux", np.concatenate(P), np.concatenate(S)); print("cristaux", sum(map(len, P)))

# ---------- Banc de sel au pied des chiffres ----------
foot = np.concatenate([w[w[:, 2] < .12] for w in pts])[:, :2]
from scipy.spatial import cKDTree
tree = cKDTree(foot)
gx, gy = np.meshgrid(np.linspace(-6.4, 6.4, 900), np.linspace(-2.1, 2.6, 330))
d = tree.query(np.c_[gx.ravel(), gy.ravel()])[0].reshape(gx.shape)
nz = vnoise(gx, gy, 1); n2 = vnoise(gx * 5, gy * 5, 2)
hz = .13 * np.exp(-(d / .24) ** 1.3) * (1 + .5 * nz) + .075 * np.exp(-(d / 1.1) ** 2) + .05 * nz + .012 * n2 - .070 - .05 * np.clip(np.abs(gy + .1) - .8, 0, 2)
ny, nx = gx.shape; idx = np.arange(nx * ny).reshape(ny, nx)
quads = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
keepq = (hz.ravel()[quads] > -.06).any(1)
mesh("banc", np.c_[gx.ravel(), gy.ravel(), hz.ravel()].tolist(), quads[keepq].tolist(), crust, True)
land = np.flatnonzero(hz.ravel() > .004); pr = np.exp(-d.ravel()[land] / .45) + .05
k = rng.choice(land, 15000, p=pr / pr.sum()); p = np.c_[gx.ravel()[k], gy.ravel()[k], hz.ravel()[k]] + rng.normal(0, .008, (15000, 3))
cubes("grains", p, np.clip(rng.lognormal(-4.55, .5, 15000), .004, .03))

# ---------- Salin : croûte mate derrière les chiffres (pas de second soleil en reflet) ----------
pan = sel("croûte du salin", .3, 1.6); n, l = pan.node_tree.nodes, pan.node_tree.links; b = n["Principled BSDF"]
b.inputs["Roughness"].default_value = .85; b.inputs["Specular IOR Level"].default_value = .12
vo = n.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = 1.15
l.new(n.new("ShaderNodeNewGeometry").outputs["Position"], vo.inputs["Vector"])
ed_ = n.new("ShaderNodeMapRange"); ed_.inputs["From Max"].default_value = .07; ed_.inputs["To Min"].default_value, ed_.inputs["To Max"].default_value = 1, 0
l.new(vo.outputs["Distance"], ed_.inputs["Value"]); l.new(bump(n, l, ed_.outputs[0], .9, .05, b.inputs["Normal"].links[0].from_node).outputs[0], b.inputs["Normal"])
px, pt = np.meshgrid(np.linspace(-1, 1, 1100), np.linspace(0, 1, 420)); py = -.35 + 420 * pt ** 4; px = px * (7.5 + .75 * (py + .35))
pz = .020 + .020 * vnoise(px * .9, py * .9, 21) + .006 * vnoise(px * 4, py * 4, 22) - .09 * np.clip(.12 + .22 * vnoise(px * .8, py * 0, 23) - py, 0, 1) ** .7
ny, nx = px.shape; idx = np.arange(nx * ny).reshape(ny, nx)
mesh("salin", np.c_[px.ravel(), py.ravel(), pz.ravel()].tolist(), np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4).tolist(), pan, True)

# ---------- Tas de sel au loin ----------
def heap(cx, cy, r, h, seed):
    a, q = np.meshgrid(np.linspace(0, 2 * np.pi, 97)[:-1], np.linspace(0, 1, 40))
    rr = r * q * (1 + .07 * np.sin(3 * a + seed) + .05 * np.sin(7 * a + 2 * seed))
    z = h * (np.sqrt((1 - q) ** 2 + .012) - .11) * (1 + .05 * np.sin(5 * a + seed)) + .03 * h * vnoise(rr * np.cos(a) * 3 / r, rr * np.sin(a) * 3 / r, int(seed * 10))
    v = np.stack([cx + rr * np.cos(a), cy + rr * np.sin(a), z - .03 * h], -1).reshape(-1, 3); m = 96
    f = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(39) for j in range(m)]
    mesh("tas", v.tolist(), f, crust, True)
for row, (cy, n, r0) in enumerate(((9, 6, .95), (16, 8, 1.1), (27, 11, 1.2), (46, 15, 1.25), (80, 20, 1.3))):
    half = (cy + DIST) * .62
    for i in range(n):
        cx = -half + 2 * half * (i + .5 + rng.uniform(-.28, .28)) / n
        if abs(cx - X0 * (cy + DIST) / DIST) < 1.5 + .05 * cy: continue       # couloir du soleil dégagé
        r = r0 * rng.uniform(.75, 1.25); heap(cx, cy + rng.uniform(-2, 2), r, r * rng.uniform(.62, .74), rng.uniform(0, 9))
# rive lointaine (mangrove)
xs = np.linspace(-420, 420, 1400); top = 2.6 + .9 * vnoise(xs * .05, xs * 0, 8) + .35 * vnoise(xs * .5, xs * 0, 9)
v = np.r_[np.c_[xs, np.full(1400, 420), np.full(1400, -1)], np.c_[xs, np.full(1400, 420), np.maximum(top, .3)]]
shore, n, l, b = mat("rive", Base_Color=rgb("#2A1E22"), Roughness=1.0)
mesh("rive", v.tolist(), [(i, i + 1, i + 1401, i + 1400) for i in range(1399)], shore)

# ---------- Eau ----------
water, n, l, b = mat("eau", Base_Color=rgb("#150E12"), Roughness=.015, IOR=1.9)
g = n.new("ShaderNodeNewGeometry").outputs["Position"]
def mapped(s):
    m = n.new("ShaderNodeMapping"); m.inputs["Scale"].default_value = s; l.new(g, m.inputs[0]); return m.outputs[0]
mask = noise(n, l, mapped((.22, .5, 1)), 1, 2); mr = n.new("ShaderNodeMapRange")
mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = .42, .68; mr.inputs["To Min"].default_value = .22
l.new(mask.outputs[0], mr.inputs["Value"])
def scaled(t):
    k = n.new("ShaderNodeMath"); k.operation = "MULTIPLY"; l.new(t.outputs[0], k.inputs[0]); l.new(mr.outputs[0], k.inputs[1]); return k.outputs[0]
b1 = bump(n, l, noise(n, l, mapped((.5, 1.3, 1)), 1, 2).outputs[0], .26, .10)
b2 = bump(n, l, scaled(noise(n, l, mapped((3.2, 9, 1)), 1, 3)), .6, .042, b1)
l.new(b2.outputs[0], b.inputs["Normal"])
mesh("eau", [(-900, -60, 0), (900, -60, 0), (900, 1500, 0), (-900, 1500, 0)], [(0, 1, 2, 3)], water)

# ---------- Pirogue ----------
def pirogue(loc, rot, L):
    N, K = 120, 16; u = np.linspace(-1, 1, N + 1); a = np.abs(u)
    half = .085 * np.clip(1 - a ** 2.4, 0, 1) ** .8 + .004
    top = .125 + np.where(u > 0, .10 * a ** 2.4 + .15 * a ** 7, .07 * a ** 2.4 + .09 * a ** 7); keel = -.03 + np.where(u > 0, .10 * a ** 4 + .27 * a ** 12, .08 * a ** 4 + .20 * a ** 12)
    th = np.linspace(0, np.pi, K + 1)[None]
    Y = half[:, None] * np.sign(np.cos(th)) * np.abs(np.cos(th)) ** .7; Z = top[:, None] - (top - keel)[:, None] * np.sin(th) ** .8
    X = np.broadcast_to(u[:, None], Y.shape); col = (Z - Z.min()) / (Z.max() - Z.min())
    v = np.stack([X, Y, Z], -1).reshape(-1, 3); f = [(i*(K+1)+j, i*(K+1)+j+1, (i+1)*(K+1)+j+1, (i+1)*(K+1)+j) for i in range(N) for j in range(K)]
    m, n, l, b = mat("bois peint", Roughness=.4)
    at = n.new("ShaderNodeAttribute"); at.attribute_name = "bande"; r = n.new("ShaderNodeValToRGB"); e = r.color_ramp; e.interpolation = "CONSTANT"
    st = [(0, "#2A1712"), (.42, "#F3E2C6"), (.50, "#1F6E74"), (.72, "#F3E2C6"), (.78, "#D2511B"), (.93, "#F2B33D")]
    while len(e.elements) < len(st): e.elements.new(.5)
    for el, (p, c) in zip(e.elements, st): el.position, el.color = p, rgb(c)
    l.new(at.outputs["Fac"], r.inputs[0]); l.new(r.outputs[0], b.inputs["Base Color"])
    o = mesh("pirogue", v.tolist(), f, m, True)
    frac = np.broadcast_to(1 - np.sin(th) ** .8, Y.shape)       # 0 = quille, 1 = plat-bord
    o.data.attributes.new("bande", "FLOAT", "POINT").data.foreach_set("value", frac.ravel().astype(np.float32).copy())
    s = o.modifiers.new("e", "SOLIDIFY"); s.thickness = .012; s.offset = 1
    o.location, o.rotation_euler, o.scale = loc, (0, math.radians(-1.5), math.radians(rot)), (L / 2,) * 3
    wood, *_ = mat("banc bois", Base_Color=rgb("#6B4026"), Roughness=.7)
    for ub in (-.55, -.25, .08, .4):
        w = .085 * (1 - abs(ub) ** 2.4) ** .8; z = .112 + .09 * abs(ub) ** 2.4
        bv = CV * (.018, w, .006) + (ub, 0, z); q = mesh("banc", bv.tolist(), CF.tolist(), wood); q.parent = o
PX = {"carre": (1.68, -4.5, 164, 1.62), "statut": (1.45, -5.2, 164, 1.55)}[FMT]
pirogue((PX[0], PX[1], .01), PX[2], PX[3])

# ---------- Lumière ----------
w = bpy.data.worlds.new("aube"); sc.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links
im = n.new("ShaderNodeTexEnvironment"); im.image = bpy.data.images.load(SKY); im.image.colorspace_settings.name = "Linear Rec.709"
cl = n.new("ShaderNodeVectorMath"); cl.operation = "MINIMUM"; cl.inputs[1].default_value = (2.6, 2.0, 1.3); l.new(im.outputs[0], cl.inputs[0])
lp, mx = n.new("ShaderNodeLightPath"), n.new("ShaderNodeMix"); mx.data_type = "RGBA"   # le disque n'est vu que par la caméra
l.new(lp.outputs["Is Camera Ray"], mx.inputs["Factor"]); l.new(cl.outputs[0], mx.inputs[6]); l.new(im.outputs[0], mx.inputs[7])
l.new(mx.outputs[2], n["Background"].inputs[0]); n["Background"].inputs[1].default_value = 1
ld = bpy.data.lights.new("soleil", "SUN"); ld.energy, ld.angle, ld.color = 7.5, math.radians(1.6), rgb("#FFB873")[:3]
so = bpy.data.objects.new("soleil", ld); so.rotation_euler = SUN.to_track_quat("Z", "Y").to_euler(); sc.collection.objects.link(so)
# reflet séparé, large et doux : un chemin de lumière, pas un disque
lg = bpy.data.lights.new("reflet", "SUN"); lg.energy, lg.angle, lg.color = .13, math.radians(3.8), rgb("#FFB468")[:3]
go = bpy.data.objects.new("reflet", lg); go.rotation_euler = so.rotation_euler; sc.collection.objects.link(go)
for lamp, name, mode in ((so, "sans eau", "EXCLUDE"), (go, "eau seule", "INCLUDE")):
    col = bpy.data.collections.new(name); col.objects.link(bpy.data.objects["eau"])
    lamp.light_linking.receiver_collection = col; col.collection_objects[0].light_linking.link_state = mode
ad = bpy.data.lights.new("ciel ouest", "AREA"); ad.size, ad.energy, ad.color = 9, 1250, rgb("#FFE2D8")[:3]
ao = bpy.data.objects.new("ciel ouest", ad); ao.location = (-4, -13, 7); ao.rotation_euler = (Vector((0, 0, 1.3)) - ao.location).to_track_quat("-Z", "Y").to_euler()
ao.visible_glossy = False; sc.collection.objects.link(ao)

# ---------- Caméra et rendu ----------
cd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
cam.location, cam.rotation_euler = (0, -DIST, CAM_H), (math.pi / 2, 0, 0)
cd.sensor_fit, cd.sensor_width, cd.lens = "HORIZONTAL", 36, FOCAL; cd.shift_y = (HORIZON - H / 2) / 1080; cd.clip_end = 3000; cd.dof.use_dof = True; cd.dof.focus_distance = DIST - .2; cd.dof.aperture_fstop = 2.8
sc.render.engine = "CYCLES"; c = sc.cycles; c.samples, c.use_denoising, c.adaptive_threshold = SPP, True, .02
c.sample_clamp_indirect, c.caustics_reflective, c.caustics_refractive, c.max_bounces, c.transmission_bounces = 5, False, False, 8, 6
r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, H, PCT
bpy.context.view_layer.use_pass_z = True
sc.view_settings.view_transform = "Standard"
i = r.image_settings; i.media_type = "MULTI_LAYER_IMAGE"; i.file_format = "OPEN_EXR_MULTILAYER"; i.color_depth = "16"
r.filepath = OUT; bpy.ops.render.render(write_still=True)
