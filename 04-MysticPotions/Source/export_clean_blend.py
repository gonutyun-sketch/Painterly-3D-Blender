# SPDX-License-Identifier: GPL-3.0-or-later
# Mystic Potions — Painterly 3D / gonutyun-sketch
"""Write a distribution copy of the scene without window-manager / UI state.

blender -b Blender/MysticPotions.blend --python Source/export_clean_blend.py -- <out.blend>
bpy.data.libraries.write stores only the data-blocks (scenes, objects, meshes, materials, node groups,
actions, ...), so no remembered file-browser folders or operator settings end up in the file.
"""
import sys
import bpy

out = sys.argv[sys.argv.index('--') + 1]
ids = set()
for coll in (bpy.data.scenes, bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.node_groups,
             bpy.data.worlds, bpy.data.actions, bpy.data.cameras, bpy.data.lights, bpy.data.collections):
    ids.update(coll)
bpy.data.libraries.write(out, ids, path_remap='RELATIVE_ALL', fake_user=False, compress=False)
print("CLEAN WRITTEN", out, len(ids))
