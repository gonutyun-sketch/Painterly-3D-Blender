# SPDX-License-Identifier: GPL-3.0-or-later
# Mystic Potions — Painterly 3D / gonutyun-sketch
"""Screenshot real Blender editors (Shader / Geometry node trees, Properties) for the guide.

blender <scene.blend> --window-geometry 0 0 1600 1000 --python Source/capture_ui.py -- <out_dir>
Uses bpy.ops.screen.screenshot_area on the actual editors. The .blend is not saved.
"""
import os
import sys

import bpy

OUT = sys.argv[sys.argv.index('--') + 1]
os.makedirs(OUT, exist_ok=True)

# (file, editor, tree_type, data, object to activate, properties context)
SHOTS = [
    ("nodes_vitality_liquid.png", 'NODE_EDITOR', 'ShaderNodeTree', ('mat', 'Vitality_Liquid'), 'Vitality_Liquid', None),
    ("nodes_mana_glass.png", 'NODE_EDITOR', 'ShaderNodeTree', ('mat', 'Mana_Glass'), 'Mana_Glass', None),
    ("nodes_group_paintbands.png", 'NODE_EDITOR', 'ShaderNodeTree', ('group', 'DM_PaintBands'), None, None),
    ("nodes_group_strokes.png", 'NODE_EDITOR', 'ShaderNodeTree', ('group', 'DM_Strokes'), None, None),
    ("geonodes_liquidcut.png", 'NODE_EDITOR', 'GeometryNodeTree', ('group', 'DM_LiquidCut'), 'Vitality_Liquid', None),
    ("geonodes_motes.png", 'NODE_EDITOR', 'GeometryNodeTree', ('group', 'DM_Motes'), 'Venom_Bubbles', None),
    ("props_render.png", 'PROPERTIES', None, None, None, 'RENDER'),
    ("props_modifiers_bubbles.png", 'PROPERTIES', None, None, 'Venom_Bubbles', 'MODIFIER'),
    ("props_key_light.png", 'PROPERTIES', None, None, 'Key_Warm', 'DATA'),
]


def big_area():
    win = bpy.context.window_manager.windows[0]
    area = max(win.screen.areas, key=lambda a: a.width * a.height)
    return win, area


def activate(name):
    vl = bpy.context.view_layer
    for o in vl.objects:
        o.select_set(False)
    if name:
        ob = bpy.data.objects[name]
        ob.hide_set(False)
        ob.select_set(True)
        vl.objects.active = ob


def prepare(i):
    fn, ed, tt, data, obj, ctx = SHOTS[i]
    win, area = big_area()
    activate(obj)
    area.type = ed
    sp = area.spaces.active
    if ed == 'NODE_EDITOR':
        sp.tree_type = tt
        if tt == 'ShaderNodeTree':
            sp.shader_type = 'OBJECT'
        sp.pin = True
        tree = bpy.data.materials[data[1]].node_tree if data[0] == 'mat' else bpy.data.node_groups[data[1]]
        sp.node_tree = tree
        sp.show_region_ui = False
        sp.show_region_toolbar = False
        for n in tree.nodes:
            n.select = False
    else:
        sp.context = ctx


def frame(i):
    fn, ed, *_ = SHOTS[i]
    win, area = big_area()
    if ed == 'NODE_EDITOR':
        reg = [r for r in area.regions if r.type == 'WINDOW'][0]
        with bpy.context.temp_override(window=win, area=area, region=reg):
            bpy.ops.node.view_all()


def shoot(i):
    fn = SHOTS[i][0]
    win, area = big_area()
    with bpy.context.temp_override(window=win, area=area):
        bpy.ops.screen.screenshot_area(filepath=os.path.join(OUT, fn))
    print("SHOT", fn)


STEP = {'i': 0, 'phase': 0}


def tick():
    i = STEP['i']
    if i >= len(SHOTS):
        print("UI CAPTURE DONE")
        bpy.ops.wm.quit_blender()
        return None
    ph = STEP['phase']
    if ph == 0:
        prepare(i)
    elif ph == 1:
        frame(i)
    else:
        shoot(i)
        STEP['i'] += 1
        STEP['phase'] = -1
    STEP['phase'] += 1
    return 0.8


def start():
    bpy.context.scene.frame_set(1000)
    win, area = big_area()
    with bpy.context.temp_override(window=win, area=area):
        bpy.ops.screen.screen_full_area(use_hide_panels=True)
    bpy.app.timers.register(tick, first_interval=1.0)


bpy.app.timers.register(lambda: (start(), None)[1], first_interval=3.0)
