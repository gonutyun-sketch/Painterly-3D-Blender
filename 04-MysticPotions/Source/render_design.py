# SPDX-License-Identifier: GPL-3.0-or-later
# Mystic Potions — Painterly 3D / gonutyun-sketch
"""Design comparison sheet: Front / Side / 3/4 (painted), 3/4 clay (no colour) and silhouettes.

blender -b Blender/MysticPotions.blend --python Source/render_design.py -- <out_dir>
Renders real EEVEE images of the actual models, then stacks them with numpy.
"""
import math, os, sys
import bpy
import numpy as np
from mathutils import Vector, Euler

out_dir = sys.argv[sys.argv.index('--') + 1]
tmp = os.path.join(out_dir, "_design_tmp")
os.makedirs(tmp, exist_ok=True)
sc = bpy.context.scene
sc.frame_set(1000)  # fx fully on in the timeline
sc["dm_paint"] = 1.0
if sc.animation_data:
    sc.animation_data.action = None
sc["dm_paint"] = 1.0
sc["dm_time"] = 12.4
NAMES = ['Vitality', 'Mana', 'Venom', 'Frost', 'Arcane']
SP = 0.2
roots = {n: bpy.data.objects[f"{n}_Root"] for n in NAMES}
for o in bpy.data.collections['Stage'].objects:
    o.hide_render = True
for i, n in enumerate(NAMES):
    r = roots[n]
    r.animation_data_clear()
    r.location = ((i - 2) * SP, 0, 0)
    r.rotation_euler = (0, 0, 0)
    cut = bpy.data.objects[f"{n}_LiquidSurface"]
    cut.animation_data_clear()
    cut.rotation_euler = (0, 0, 0)
    for o in r.children:
        if 'dm_fx' in o.keys():
            o.animation_data_clear() if o.name.startswith('Arcane_') and False else None
            o['dm_fx'] = 1.0
W, H = 2400, 760
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.film_transparent = True
sc.eevee.taa_render_samples = 96
cam = sc.camera
cam.animation_data_clear()
cam.data.type = 'ORTHO'
cam.data.ortho_scale = 1.12
cam.data.sensor_fit = 'HORIZONTAL'
# lights follow the lineup: move them so each potion gets similar light
for L in bpy.data.collections['Lights_Camera'].objects:
    if L.type == 'LIGHT':
        L.data.energy *= 1.0
txt_mat = bpy.data.materials.new("Label")
txt_mat.use_nodes = True
nt = txt_mat.node_tree; nt.nodes.clear()
em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (0.06, 0.045, 0.035, 1)
o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], o.inputs[0])

def set_view(rot_deg, elev_deg):
    for i, n in enumerate(NAMES):
        r = roots[n]
        r.rotation_euler = (0, 0, math.radians(rot_deg))
        cut = bpy.data.objects[f"{n}_LiquidSurface"]
        cut.location = (r.location.x, 0, r['dm_fill'])
    e = math.radians(elev_deg)
    tgt = Vector((0, 0, 0.14))
    cam.location = tgt + Vector((0, -math.cos(e), math.sin(e))) * 2.0
    cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()

def render(path):
    sc.render.filepath = path
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    bpy.ops.render.render(write_still=True)

rows = [('front', 0, 4), ('side', 90, 4), ('three_quarter', 45, 22)]
for name, rot, elev in rows:
    set_view(rot, elev); render(os.path.join(tmp, f"{name}.png"))
# clay: colour and texture removed (single grey material, opaque)
clay = bpy.data.materials.new("Clay"); clay.use_nodes = True
pb = clay.node_tree.nodes.get('Principled BSDF'); pb.inputs['Base Color'].default_value = (0.3, 0.3, 0.3, 1); pb.inputs['Roughness'].default_value = 0.55
vl = sc.view_layers[0]
fx_hidden = []
for n in NAMES:
    for o in roots[n].children:
        if o.type == 'MESH' and (o.modifiers.get('Motes') or 'Current' in o.name):
            o.hide_render = True; fx_hidden.append(o)
vl.material_override = clay
set_view(45, 22); render(os.path.join(tmp, "clay.png"))
sil = bpy.data.materials.new("Sil"); sil.use_nodes = True
nt = sil.node_tree; nt.nodes.clear()
em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (0, 0, 0, 1)
oo = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], oo.inputs[0])
vl.material_override = sil
set_view(0, 0); render(os.path.join(tmp, "silhouette.png"))
vl.material_override = None

def load(p):
    im = bpy.data.images.load(p)
    a = np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4)
    bpy.data.images.remove(im)
    return a  # bottom-up, linear

paper = np.array([0.80, 0.74, 0.65]) ** 2.2  # warm paper (linear)
band = np.array([0.72, 0.66, 0.57]) ** 2.2
out_rows = []
for k, nm in enumerate(['front', 'side', 'three_quarter', 'clay', 'silhouette']):
    a = load(os.path.join(tmp, nm + ".png"))
    bg = np.ones((H, W, 3)) * (paper if k % 2 == 0 else band)
    if nm == 'silhouette':
        al = (a[..., 3] > 0.02).astype(np.float32)[..., None]
        rgb = bg * (1 - al) + 0.035 * al
    else:
        al = a[..., 3:4]
        rgb = a[..., :3] + bg * (1 - al)  # premultiplied over paper
    out_rows.append(rgb)
sheet = np.concatenate(list(reversed(out_rows)), axis=0)  # images are bottom-up
img = bpy.data.images.new("sheet", W, sheet.shape[0], alpha=False)
px = np.concatenate([sheet, np.ones(sheet.shape[:2] + (1,))], axis=2).astype(np.float32)
img.pixels[:] = px.ravel()
img.filepath_raw = os.path.join(out_dir, "MYSTIC_POTIONS_DESIGN_COMPARISON.png")
img.file_format = 'PNG'
img.save()
print("sheet saved", img.filepath_raw, W, sheet.shape[0])
