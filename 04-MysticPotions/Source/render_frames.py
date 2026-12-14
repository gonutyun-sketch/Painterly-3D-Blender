# SPDX-License-Identifier: GPL-3.0-or-later
# Mystic Potions — Painterly 3D / gonutyun-sketch
"""Render EEVEE frames for given ranges: -- <out_dir> <res_x> <res_y> <samples> <start:end> [<start:end> ...]"""
import bpy, os, sys
a = sys.argv[sys.argv.index('--') + 1:]
out, rx, ry, smp = a[0], int(a[1]), int(a[2]), int(a[3])
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = rx, ry, 100
sc.eevee.taa_render_samples = smp
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGB'
for rng in a[4:]:
    s, e = map(int, rng.split(':'))
    for f in range(s, e + 1):
        p = os.path.join(out, f"f_{f:04d}.png")
        if os.path.exists(p):
            continue
        sc.frame_set(f)
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
print("DONE")
