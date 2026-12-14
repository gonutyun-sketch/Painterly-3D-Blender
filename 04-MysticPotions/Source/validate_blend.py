# SPDX-License-Identifier: GPL-3.0-or-later
# Mystic Potions — Painterly 3D / gonutyun-sketch
"""Mesh / file checks on the cinematic .blend. -- <report.json> <uncompressed_copy.blend>"""
import bpy, bmesh, json, sys
a = sys.argv[sys.argv.index('--') + 1:]
dg = bpy.context.evaluated_depsgraph_get()
rep = {'objects': {}, 'potions': {}}
for o in bpy.data.objects:
    if o.type != 'MESH' or o.name.endswith('Shape') or 'LiquidSurface' in o.name:
        continue
    ev = o.evaluated_get(dg)
    me = ev.to_mesh()
    bm = bmesh.new(); bm.from_mesh(me)
    nonman = sum(1 for e in bm.edges if not e.is_manifold)
    degen = sum(1 for f in bm.faces if f.calc_area() < 1e-12)
    tris = sum(len(f.verts) - 2 for f in bm.faces)
    loose = sum(1 for v in bm.verts if not v.link_edges)
    rep['objects'][o.name] = dict(tris=tris, verts=len(bm.verts), non_manifold_edges=nonman, degenerate_faces=degen,
                                  loose_verts=loose, uv_layers=len(me.uv_layers), materials=len(o.data.materials),
                                  parent=o.parent.name if o.parent else None)
    bm.free(); ev.to_mesh_clear()
for n in ['Vitality', 'Mana', 'Venom', 'Frost', 'Arcane']:
    objs = {k: v for k, v in rep['objects'].items() if k.startswith(n + '_')}
    rep['potions'][n] = dict(
        tris_static=sum(v['tris'] for k, v in objs.items() if v['verts'] > 0 and 'Motes' not in k and 'Sparks' not in k
                        and 'Bubbles' not in k and 'IceBits' not in k and 'Stars' not in k and 'Current' not in k),
        root_pivot=list(bpy.data.objects[n + '_Root'].location))
rep['images'] = [(i.name, i.filepath) for i in bpy.data.images]
rep['libraries'] = [l.filepath for l in bpy.data.libraries]
rep['texts'] = [t.name for t in bpy.data.texts]
bpy.ops.wm.save_as_mainfile(filepath=a[1], copy=True, compress=False)
json.dump(rep, open(a[0], 'w'), indent=1)
print("VALIDATED")
