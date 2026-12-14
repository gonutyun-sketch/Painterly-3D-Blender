# SPDX-License-Identifier: GPL-3.0-or-later
# Mystic Potions — Painterly 3D / gonutyun-sketch
"""Encode a numbered PNG sequence (f_0000.png ...) to silent H.264 MP4 with Blender's own FFmpeg.

blender -b --factory-startup --python Source/assemble_video.py -- <frames_dir> <out.mp4> <res_x> <res_y> <fps>
"""
import os
import sys

import bpy

frames, out, rx, ry, fps = sys.argv[sys.argv.index('--') + 1:]
rx, ry, fps = int(rx), int(ry), int(fps)
files = sorted(f for f in os.listdir(frames) if f.startswith('f_') and f.endswith('.png'))
nums = [int(f[2:6]) for f in files]
assert nums == list(range(len(nums))), "frame sequence has gaps"
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = rx, ry, 100
sc.render.fps = fps
sc.frame_start, sc.frame_end = 1, len(files)
sc.view_settings.view_transform = 'Standard'
ed = sc.sequence_editor_create()
coll = ed.strips if hasattr(ed, 'strips') else ed.sequences
st = coll.new_image(name="seq", filepath=os.path.join(frames, files[0]), channel=1, frame_start=1)
for f in files[1:]:
    st.elements.append(f)
st.colorspace_settings.name = 'sRGB'
r = sc.render
r.image_settings.media_type = 'VIDEO'
r.image_settings.file_format = 'FFMPEG'
r.ffmpeg.format = 'MPEG4'
r.ffmpeg.codec = 'H264'
r.ffmpeg.constant_rate_factor = 'HIGH'
r.ffmpeg.ffmpeg_preset = 'GOOD'
r.ffmpeg.gopsize = fps
r.ffmpeg.audio_codec = 'NONE'
r.use_sequencer = True
r.filepath = out
bpy.ops.render.render(animation=True)
print("ENCODED", out, len(files), "frames")
