# SPDX-License-Identifier: GPL-3.0-or-later
# Mystic Potions — Painterly 3D / gonutyun-sketch
"""Capture the real Blender 3D viewport (Solid shading, floor grid, axes, wireframe overlay).

Must run with the UI (not -b):
  blender Blender/MysticPotions.blend --window-geometry 0 0 1600 1000 --python Source/capture_viewport.py -- <frames_dir> <out_dir> <res_x> <res_y>
Uses bpy.ops.render.opengl(view_context=True) - Blender's own "Viewport Render" - through the scene camera.
The .blend is not saved.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

A = sys.argv[sys.argv.index('--') + 1:]
FRAMES, OUT, RX, RY = A[0], A[1], int(A[2]), int(A[3])
T_BASE, T_TOPO, T_MAT = 108, 252, 390
NAMES = ['Vitality', 'Mana', 'Venom', 'Frost', 'Arcane']


def view3d():
    win = bpy.context.window_manager.windows[0]
    area = max((a for a in win.screen.areas if a.type == 'VIEW_3D'), key=lambda a: a.width * a.height)
    reg = [r for r in area.regions if r.type == 'WINDOW'][0]
    return win, area, reg


def setup():
    win, area, reg = view3d()
    sp = area.spaces[0]
    sh = sp.shading
    sh.type = 'SOLID'
    sh.light = 'STUDIO'
    sh.color_type = 'MATERIAL' if False else 'SINGLE'
    sh.single_color = (0.8, 0.8, 0.8)
    sh.show_xray = False
    sh.show_shadows = False
    sh.show_cavity = False
    ov = sp.overlay
    ov.show_floor = True
    ov.show_axis_x = True
    ov.show_axis_y = True
    ov.show_extras = False
    ov.show_relationship_lines = False
    ov.show_outline_selected = False
    ov.show_object_origins = False
    ov.show_cursor = False
    ov.show_text = False
    ov.show_stats = False
    ov.show_bones = False
    ov.wireframe_threshold = 1.0
    ov.wireframe_opacity = 0.85
    sp.show_gizmo = False
    sp.region_3d.view_perspective = 'CAMERA'
    sp.lock_camera = False
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    hide = list(bpy.data.collections['Stage'].objects) + list(bpy.data.collections['LiquidSurfaces_Controllers'].objects) \
        + list(bpy.data.collections['FX_InstanceShapes'].objects)
    for o in hide:
        o.hide_set(True)
    return win, area, reg, sp


def shoot(win, area, reg, path):
    sc = bpy.context.scene
    sc.render.filepath = path
    with bpy.context.temp_override(window=win, area=area, region=reg):
        bpy.ops.render.opengl(write_still=True, view_context=True)


def run():
    win, area, reg, sp = setup()
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = RX, RY, 100
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    for f in range(T_BASE, T_MAT):
        sc.frame_set(f)
        sp.overlay.show_wireframes = f >= T_TOPO
        shoot(win, area, reg, os.path.join(FRAMES, f"f_{f:04d}.png"))
    # topology sheet: line-up, 3/4 view, wireframe on real meshes
    sc.frame_set(1000)
    for i, n in enumerate(NAMES):
        r = bpy.data.objects[f"{n}_Root"]
        r.animation_data_clear()
        r.location = ((i - 2) * 0.2, 0, 0)
        r.rotation_euler = (0, 0, math.radians(35))
    cam = sc.camera
    cam.animation_data_clear()
    cam.constraints.clear()
    cam.data.animation_data_clear()
    cam.data.type = 'ORTHO'
    cam.data.sensor_fit = 'HORIZONTAL'
    cam.data.ortho_scale = 1.1
    tgt = Vector((0, 0, 0.14))
    e = math.radians(16)
    cam.location = tgt + Vector((0, -math.cos(e), math.sin(e))) * 2.0
    cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.resolution_x, sc.render.resolution_y = 2400, 900
    sp.overlay.show_wireframes = True
    sp.overlay.wireframe_opacity = 1.0
    sc.frame_set(1001)
    shoot(win, area, reg, os.path.join(OUT, "MYSTIC_POTIONS_TOPOLOGY.png"))
    print("CAPTURE DONE")
    bpy.ops.wm.quit_blender()


def start():
    win, area, reg = view3d()
    with bpy.context.temp_override(window=win, area=area, region=reg):
        bpy.ops.screen.screen_full_area(use_hide_panels=True)
    bpy.app.timers.register(lambda: (run(), None)[1], first_interval=2.0)


bpy.app.timers.register(lambda: (start(), None)[1], first_interval=3.0)
