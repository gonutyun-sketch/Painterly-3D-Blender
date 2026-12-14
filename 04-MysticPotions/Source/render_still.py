# SPDX-License-Identifier: GPL-3.0-or-later
# Mystic Potions — Painterly 3D / gonutyun-sketch
"""Render a single still of the current .blend: -- <out.png> <frame> <res_x> <res_y> [samples]"""
import bpy, sys
a = sys.argv[sys.argv.index('--') + 1:]
sc = bpy.context.scene
sc.frame_set(int(a[1]))
sc.render.resolution_x, sc.render.resolution_y = int(a[2]), int(a[3])
sc.render.resolution_percentage = 100
if len(a) > 4: sc.eevee.taa_render_samples = int(a[4])
sc.render.image_settings.file_format = 'PNG'
sc.render.filepath = a[0]
bpy.ops.render.render(write_still=True)
