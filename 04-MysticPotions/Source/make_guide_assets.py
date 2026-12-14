# SPDX-License-Identifier: GPL-3.0-or-later
# Mystic Potions — Painterly 3D / gonutyun-sketch
"""Cut guide figures from EXISTING renders (no re-rendering).
blender -b --factory-startup --python Source/make_guide_assets.py -- <project_dir> <out_dir>"""
import os, sys, shutil
import bpy, numpy as np
P, OUT = sys.argv[sys.argv.index('--') + 1:]
os.makedirs(OUT, exist_ok=True)
FR = os.path.join(P, "Previews", "frames_540")

def load(p):
    im = bpy.data.images.load(p)
    a = np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4)
    bpy.data.images.remove(im)
    return a[::-1]  # top-down

def save(a, p, fmt='PNG'):
    a = a[::-1]
    img = bpy.data.images.new("x", a.shape[1], a.shape[0], alpha=False)
    img.pixels[:] = np.ascontiguousarray(a).ravel()
    img.filepath_raw = p
    img.file_format = fmt
    if fmt == 'JPEG':
        bpy.context.scene.render.image_settings.quality = 90
    img.save()
    bpy.data.images.remove(img)

stages = {50: 'hook', 180: 'base_geometry', 300: 'topology', 450: 'base_materials', 640: 'painterly_transition',
          880: 'living_potions', 1000: 'cinematic_detail', 1150: 'final_collection'}
for f, n in stages.items():
    shutil.copyfile(os.path.join(FR, f"f_{f:04d}.png"), os.path.join(OUT, f"stage_{f:04d}_{n}.png"))
strip = [load(os.path.join(FR, f"f_{f:04d}.png"))[500:880, 0:360] for f in (732, 742, 750, 760, 776)]
gap = np.ones((380, 6, 4), np.float32)
row = []
for s in strip:
    row += [s, gap]
save(np.concatenate(row[:-1], axis=1), os.path.join(OUT, "slosh_strip_vitality_f732-776.png"))
sheet = load(os.path.join(P, "Output", "MYSTIC_POTIONS_DESIGN_COMPARISON.png"))
names = ['Vitality', 'Mana', 'Venom', 'Frost', 'Arcane']
for i, n in enumerate(names):
    cx = int(1200 + (i - 2) * 0.2 * 2400 / 1.12)
    tiles = [sheet[r * 760:(r + 1) * 760, cx - 230:cx + 230] for r in (0, 1, 3)]
    save(np.concatenate(tiles, axis=1), os.path.join(OUT, f"potion_{i + 1:02d}_{n}_front_side_clay.png"))
pv = load(os.path.join(FR, "f_0000.png"))
save(pv, os.path.join(OUT, "Preview.jpg"), 'JPEG')
print("ASSETS DONE")
