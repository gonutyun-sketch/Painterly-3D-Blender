# SPDX-License-Identifier: GPL-3.0-or-later
# Mystic Potions — Painterly 3D / gonutyun-sketch
"""Frame-sequence checks: count, gaps, size, consecutive-frame difference, loop seam.
blender -b --factory-startup --python Source/frame_metrics.py -- <frames_dir>"""
import os, sys, bpy, numpy as np
D = sys.argv[sys.argv.index('--') + 1]
fs = sorted(f for f in os.listdir(D) if f.endswith('.png'))
nums = [int(f[2:6]) for f in fs]
print("COUNT", len(fs), "GAPS", sorted(set(range(1200)) - set(nums)))
prev = first = None; diffs = []; sizes = set()
for f in fs:
    im = bpy.data.images.load(os.path.join(D, f)); sizes.add(tuple(im.size))
    a = np.array(im.pixels[:], dtype=np.float32).reshape(-1, 4)[:, :3]; bpy.data.images.remove(im)
    if first is None: first = a
    if prev is not None: diffs.append(float(np.abs(a - prev).mean()))
    prev = a
d = np.array(diffs)
print("SIZES", sizes)
print("DIFF mean=%.5f median=%.5f p95=%.5f" % (d.mean(), np.median(d), np.percentile(d, 95)))
cuts = {107, 251, 389, 539, 929, 1091}
top = sorted(((v, i + 1) for i, v in enumerate(diffs)), reverse=True)[:10]
print("TOP", [(n, round(v, 4), (n - 1) in cuts) for v, n in top])
nc = [v for i, v in enumerate(diffs) if i not in cuts and i + 1 not in cuts]
print("NONCUT max=%.5f" % max(nc))
print("LOOP f1199->f0 = %.5f" % float(np.abs(first - prev).mean()))
