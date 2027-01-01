"""Scène 3D des vœux 2027 (Blender / Cycles) : chiffres posés sur l'eau, soleil à la place du 0, pirogue.
Usage : python scene_bonne_annee.py <Fraunces-600.ttf> <sortie.png> <carre|statut> [échantillons] [échelle %]
Requis : pip install bpy==5.0.1 fonttools skia-pathops (Python 3.11). Le texte est ajouté ensuite par generate_bonne_annee.cjs."""
import math
import os
import sys
import tempfile
import bpy
from fontTools.ttLib import TTFont
from fontTools.ttLib.removeOverlaps import removeOverlaps

FONT, OUT, FMT = sys.argv[1:4]
SAMPLES = int(sys.argv[4]) if len(sys.argv) > 4 else 256
PCT = int(sys.argv[5]) if len(sys.argv) > 5 else 100
H, HORIZON = {"carre": (1080, 478), "statut": (1920, 905)}[FMT]
CAM_H, DIST, FOCAL = 1.25, 16.0, 50

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def rgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)


def material(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links


def ramp(nodes, stops):
    r = nodes.new("ShaderNodeValToRGB")
    e = r.color_ramp.elements
    while len(e) < len(stops):
        e.new(.5)
    for el, (p, c) in zip(e, stops):
        el.position, el.color = p, rgb(c)
    return r


# --- Chiffres -------------------------------------------------------------
ivory, n, _ = material("ivoire")
b = n["Principled BSDF"]
b.inputs["Base Color"].default_value = rgb("#FBE9CF")
b.inputs["Roughness"].default_value = .32
b.inputs["Coat Weight"].default_value = .35
b.inputs["Coat Roughness"].default_value = .12
# Fraunces a des contours qui se chevauchent : on les fusionne, sinon les faces 3D sont trouées
tt = TTFont(FONT)
cmap = tt.getBestCmap()
removeOverlaps(tt, [cmap[ord(c)] for c in "27"])
clean = os.path.join(tempfile.mkdtemp(), "chiffres.ttf")
tt.save(clean)
font = bpy.data.fonts.load(clean)
R, GAP, EXTR = 1.5, .2, .34


def digit(ch):
    cu = bpy.data.curves.new(ch, "FONT")
    cu.body, cu.font, cu.size = ch, font, 1
    cu.extrude, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = EXTR / 4, .008, 5, 32
    o = bpy.data.objects.new("chiffre " + ch, cu)
    sc.collection.objects.link(o)
    bpy.context.view_layer.update()
    k = 3.0 / o.dimensions.y
    o.scale = (k, k, k)
    o.rotation_euler = (math.pi / 2, 0, 0)
    cu.materials.append(ivory)
    bpy.context.view_layer.update()
    xs = [(o.matrix_world @ __import__("mathutils").Vector(c)) for c in o.bound_box]
    return o, min(v.x for v in xs), max(v.x for v in xs), min(v.z for v in xs)


ds = [digit(c) for c in "227"]
total = sum(d[2] - d[1] for d in ds) + 2 * R + 3 * GAP
x = -total / 2
sun_x = 0
for i, (o, lo, hi, z) in enumerate(ds):
    o.location = (x - lo, 0, -z - .05)
    x += hi - lo + GAP
    if i == 0:
        sun_x = x + R
        x += 2 * R + GAP

# --- Soleil ---------------------------------------------------------------
bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=R, location=(sun_x, .1, R - .1))
sun = bpy.context.object
bpy.ops.object.shade_smooth()
m, n, l = material("soleil")
n.clear()
out, em = n.new("ShaderNodeOutputMaterial"), n.new("ShaderNodeEmission")
tc, sep = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ")
r = ramp(n, [(0, "#EE5A1C"), (.45, "#FFA04A"), (1, "#FFE6AE")])
l.new(tc.outputs["Generated"], sep.inputs[0])
l.new(sep.outputs["Z"], r.inputs[0])
l.new(r.outputs[0], em.inputs[0])
# Vu par la caméra : disque coloré lisible ; pour la scène : vraie source de lumière
lp, mx = n.new("ShaderNodeLightPath"), n.new("ShaderNodeMix")
mx.inputs[2].default_value, mx.inputs[3].default_value = 4.2, 1.0
l.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
gl = n.new("ShaderNodeMix")  # reflets : plus doux que la lumière émise
gl.inputs[3].default_value = 1.5
l.new(lp.outputs["Is Glossy Ray"], gl.inputs[0])
l.new(mx.outputs[0], gl.inputs[2])
l.new(gl.outputs[0], em.inputs[1])
l.new(em.outputs[0], out.inputs[0])
sun.data.materials.append(m)

# --- Eau ------------------------------------------------------------------
bpy.ops.mesh.primitive_plane_add(size=1200, location=(0, 580, 0))
water = bpy.context.object
m, n, l = material("eau")
b = n["Principled BSDF"]
b.inputs["Base Color"].default_value = rgb("#1B0F0B")
b.inputs["Roughness"].default_value = .07
b.inputs["IOR"].default_value = 1.5
geo = n.new("ShaderNodeNewGeometry")
prev = None
for scale, strength, dist in (((.55, 1.5, 1), .30, .10), ((2.2, 5.5, 1), .22, .035)):
    mp, nz, bp = n.new("ShaderNodeMapping"), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeBump")
    mp.inputs["Scale"].default_value = scale
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 1.0, 3
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = strength, dist
    l.new(geo.outputs["Position"], mp.inputs[0])
    l.new(mp.outputs[0], nz.inputs["Vector"])
    l.new(nz.outputs[0], bp.inputs["Height"])
    if prev:
        l.new(prev.outputs[0], bp.inputs["Normal"])
    prev = bp
l.new(prev.outputs[0], b.inputs["Normal"])
water.data.materials.append(m)

# --- Ciel -----------------------------------------------------------------
w = bpy.data.worlds.new("ciel")
sc.world = w
w.use_nodes = True
n, l = w.node_tree.nodes, w.node_tree.links
tc, sep = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ")
l.new(tc.outputs["Generated"], sep.inputs[0])
sky = ramp(n, [(0, "#F0A064"), (.035, "#C9683A"), (.10, "#7E3A2A"), (.20, "#43232A"), (.34, "#231820"), (.60, "#120E14")])
l.new(sep.outputs["Z"], sky.inputs[0])
mp, nz = n.new("ShaderNodeMapping"), n.new("ShaderNodeTexNoise")
mp.inputs["Scale"].default_value = (3.2, 3.2, 26)
nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 1.3, 7
nz.inputs["Roughness"].default_value = .58
l.new(tc.outputs["Generated"], mp.inputs[0])
l.new(mp.outputs[0], nz.inputs["Vector"])
cl = n.new("ShaderNodeMapRange")
for k, v in zip(("From Min", "From Max", "To Min", "To Max"), (.40, .75, .62, 1.5)):
    cl.inputs[k].default_value = v
l.new(nz.outputs[0], cl.inputs["Value"])
bg = n["Background"]
l.new(sky.outputs[0], bg.inputs[0])
l.new(cl.outputs[0], bg.inputs[1])

# --- Pirogue (sans personnage) --------------------------------------------
N, K = 64, 14
verts, faces = [], []
for i in range(N + 1):
    u = -1 + 2 * i / N
    a = abs(u)
    half = .15 * (1 - a ** 2.6) + .006
    top = .17 + .34 * a ** 3.2 + (.06 * a ** 3 if u > 0 else 0)
    keel = -.06 + .40 * a ** 5
    for side in range(K + 1):
        t = math.pi * side / K
        verts.append((u, half * math.cos(t) * (.75 + .25 * abs(math.cos(t))), top - (top - keel) * math.sin(t) ** .7))
for i in range(N):
    for j in range(K):
        q = i * (K + 1) + j
        faces.append((q, q + 1, q + K + 2, q + K + 1))
me = bpy.data.meshes.new("pirogue")
me.from_pydata(verts, [], faces)
boat = bpy.data.objects.new("pirogue", me)
sc.collection.objects.link(boat)
for p in me.polygons:
    p.use_smooth = True
so = boat.modifiers.new("épaisseur", "SOLIDIFY")
so.thickness = .018
m, n, l = material("bois peint")
b = n["Principled BSDF"]
b.inputs["Roughness"].default_value = .45
tc, sep = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ")
r = ramp(n, [(0, "#3A160C"), (.30, "#F0D9B5"), (.36, "#2F6F6F"), (.50, "#F0D9B5"), (.55, "#9C3410")])
r.color_ramp.interpolation = "CONSTANT"
l.new(tc.outputs["Generated"], sep.inputs[0])
l.new(sep.outputs["Z"], r.inputs[0])
l.new(r.outputs[0], b.inputs["Base Color"])
me.materials.append(m)
boat.location = (2.0, -6.0, 0)
boat.rotation_euler = (0, 0, math.radians(-14))
boat.scale = (.78,) * 3


# --- Lumières d'appoint ---------------------------------------------------
def area(loc, target, size, power, color):
    d = bpy.data.lights.new("appoint", "AREA")
    d.size, d.energy, d.color = size, power, rgb(color)[:3]
    o = bpy.data.objects.new("appoint", d)
    o.location = loc
    from mathutils import Vector
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    o.visible_glossy = False
    sc.collection.objects.link(o)


area((-5, -14, 9), (0, 0, 1.5), 7, 3000, "#FFE6CC")
area((7, 7, 6), (1, 0, 1.5), 5, 1100, "#FF9A55")

# --- Caméra et rendu ------------------------------------------------------
cd = bpy.data.cameras.new("cam")
cam = bpy.data.objects.new("cam", cd)
sc.collection.objects.link(cam)
sc.camera = cam
cam.location, cam.rotation_euler = (0, -DIST, CAM_H), (math.pi / 2, 0, 0)
cd.sensor_fit, cd.sensor_width, cd.lens = "HORIZONTAL", 36, FOCAL
cd.shift_y = (HORIZON - H / 2) / max(1080, 1080)
cd.clip_end = 3000
sc.render.engine = "CYCLES"
sc.cycles.samples, sc.cycles.use_denoising = SAMPLES, True
sc.cycles.sample_clamp_indirect = 6
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, H, PCT
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "None"
sc.view_settings.exposure = .0
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_depth = "8"
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
