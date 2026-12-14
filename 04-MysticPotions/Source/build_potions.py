# SPDX-License-Identifier: GPL-3.0-or-later
# Mystic Potions — Painterly 3D / gonutyun-sketch
"""Build the Mystic Potions scene from scratch.

Run:  blender -b --factory-startup --python Source/build_potions.py -- <out.blend>
"""
import math
import os
import random
import sys

import bpy
from mathutils import Euler, Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dm_mesh as M  # noqa: E402
import dm_shade as S  # noqa: E402
import dm_nodes_geo as G  # noqa: E402

TAU = math.tau
FPS = 60
LOOP = 1200  # 20 s
C = S.srgb


# ======================================================================= utils
def coll(name, parent=None):
    c = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(c)
    return c


def put(obj, col, parent=None):
    col.objects.link(obj)
    if parent is not None:
        obj.parent = parent
    return obj


def smoothstep(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def hug_band(prof, zlo, zhi, th, gap=0.00025, n=7):
    """Closed ring section hugging the outer glass profile between zlo..zhi."""
    inner = [(M.r_at(prof, zlo + (zhi - zlo) * k / (n - 1)) + gap, zlo + (zhi - zlo) * k / (n - 1))
             for k in range(n)]
    e = min(th, (zhi - zlo)) * 0.35
    outer = [(r + th, z) for r, z in reversed(inner)]
    outer[0] = (outer[0][0] - e * 0.6, outer[0][1] + 0.0)
    outer[-1] = (outer[-1][0] - e * 0.6, outer[-1][1])
    sec = inner + [(inner[-1][0] + th * 0.5, zhi + e * 0.4)] + outer + [(inner[0][0] + th * 0.5, zlo - e * 0.4)]
    return sec


def surface_hit(prof, center, d, lo=0.02, hi=0.12):
    """Distance along direction d from center to the lathe surface (bisection)."""
    d = Vector(d).normalized()
    for _ in range(40):
        mid = (lo + hi) / 2
        p = center + d * mid
        if math.hypot(p.x, p.y) < M.r_at(prof, p.z):
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


# ================================================================== palettes
PAL = {
    'Vitality': dict(deep=C('#651D32'), main=C('#BC3549'), light=C('#EF786A'), metal=C('#C7A16A'), hi=C('#FFE0B0')),
    'Mana': dict(deep=C('#183255'), main=C('#356FBB'), light=C('#79C6EC'), metal=C('#B5C9D1'), hi=C('#E5F7FF')),
    'Venom': dict(deep=C('#173C36'), main=C('#33866D'), light=C('#9DCB79'), metal=C('#374841'), hi=C('#D7EDAD')),
    'Frost': dict(deep=C('#244563'), main=C('#79B9D6'), light=C('#C7E8EF'), frost=C('#E8F5F2'), metal=C('#B3C9D6'),
                  hi=C('#F4FBFF')),
    'Arcane': dict(deep=C('#31244E'), main=C('#7655A4'), light=C('#B27EC8'), star=C('#E8C9F1'), metal=C('#C8AC79'),
                   hi=C('#FFF0DA')),
}


def gold_mat(name, base, seed, rot=0.0, space='uv', scale=(26, 4, 4), oxid=0.12):
    dark = S.lerp_col(base, (0.012, 0.008, 0.006, 1), 0.85)
    mid = S.lerp_col(base, (0.03, 0.02, 0.012, 1), 0.55)
    lt = base
    top = S.lerp_col(base, (1, 0.93, 0.8, 1), 0.18)
    hi = S.lerp_col(base, (1, 0.97, 0.9, 1), 0.55)
    return S.solid_paint_material(name, dict(
        c0=dark, c1=mid, c2=lt, c3=top, hi=hi, spec=0.62, rough=0.3, oxid=oxid,
        stroke=dict(space=space, scale=scale, seed=seed, rot=rot, fine=0.4), steps=(0.28, 0.6, 1.0)))


def cork_mat(name, seed, rot):
    return S.solid_paint_material(name, dict(
        c0=C('#3d2618'), c1=C('#7a5233'), c2=C('#a97c52'), c3=C('#d3ab7c'), fibres=900.0,
        stroke=dict(space='object', scale=(90, 30, 260), seed=seed, rot=rot, fine=0.5, dist=0.8),
        steps=(0.2, 0.45, 0.8), stroke_amt=0.4))


# =================================================================== potions
class Potion:
    def __init__(self, name, idx):
        self.name = name
        self.idx = idx
        self.col = coll(f"P{idx:02d}_{name}", ROOT_COLL)
        self.root = bpy.data.objects.new(f"{name}_Root", None)
        self.root.empty_display_type = 'PLAIN_AXES'
        self.root.empty_display_size = 0.03
        self.col.objects.link(self.root)
        self.parts = {}
        self.fx_objs = []

    def add(self, key, obj):
        put(obj, self.col, self.root)
        self.parts[key] = obj
        return obj


def build_glass_and_liquid(p, outer, t, tb, segs, z_cav_top, z_fill, gmat, lmat, vfun=None, ang_off=None,
                           tri=False, smooth=True, sharp=None):
    full, inner_up = M.glass_profile(outer, t, tb)
    glass = M.lathe(f"{p.name}_Glass", full, segs, vfun=vfun, ang_off=ang_off, tri=tri, smooth=smooth,
                    sharp_angle=sharp, mat=gmat)
    p.add('glass', glass)
    glass.visible_shadow = False
    cav = M.cavity_profile(inner_up, 0.0007, z_cav_top)
    liq = M.lathe(f"{p.name}_Liquid", cav, segs, vfun=vfun, ang_off=ang_off, tri=tri, smooth=smooth,
                  sharp_angle=sharp, mat=lmat)
    p.add('liquid', liq)
    # world-space cutter whose top face is the liquid surface
    cut = M.build_mesh(f"{p.name}_LiquidSurface", [
        (-0.25, -0.25, -0.5), (0.25, -0.25, -0.5), (0.25, 0.25, -0.5), (-0.25, 0.25, -0.5),
        (-0.25, -0.25, 0.0), (0.25, -0.25, 0.0), (0.25, 0.25, 0.0), (-0.25, 0.25, 0.0)],
        [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], smooth=False)
    put(cut, CUT_COLL)
    cut.display_type = 'WIRE'
    cut.hide_render = True
    cut.visible_camera = False
    mod = liq.modifiers.new("LiquidCut", 'NODES')
    mod.node_group = G.liquid_cut_group()
    G.set_mod_input(mod, mod.node_group, 'Cutter', cut)
    G.set_mod_input(mod, mod.node_group, 'Material', lmat)
    p.cutter = cut
    p.z_fill = z_fill
    p.root['dm_fill'] = z_fill
    p.outer = outer
    p.inner_up = inner_up
    p.cavity = cav
    liq["dm_fx"] = 1.0
    return glass, liq


def lathe_part(p, key, prof, segs, mat, **kw):
    return p.add(key, M.lathe(f"{p.name}_{key}", prof, segs, mat=mat, **kw))


def motes(p, key, pts, attrs, inst, drift, rise_h, spin):
    pc = M.point_cloud(f"{p.name}_{key}", pts, attrs)
    p.add(key, pc)
    mod = pc.modifiers.new("Motes", 'NODES')
    mod.node_group = G.motes_group()
    ng = mod.node_group
    G.set_mod_input(mod, ng, 'Instance', inst)
    G.set_mod_input(mod, ng, 'Drift', drift)
    G.set_mod_input(mod, ng, 'Rise Height', rise_h)
    G.set_mod_input(mod, ng, 'Spin', spin)
    p.fx_mod = G.mod_input_struct(mod, ng, 'FX')
    p.fx_objs.append(pc)
    put(inst, PROTO_COLL)
    return pc


def sample_inside(rng, cav, n, zlo, zhi, rfac, center_fn=None):
    pts = []
    while len(pts) < n:
        z = rng.uniform(zlo, zhi)
        rmax = M.r_at(cav, z) * rfac
        r = rmax * math.sqrt(rng.random())
        a = rng.uniform(0, TAU)
        pts.append((r * math.cos(a), r * math.sin(a), z))
    return pts


# ------------------------------------------------------------------ VITALITY
def make_vitality():
    p = Potion('Vitality', 1)
    P = PAL['Vitality']
    outer = M.catmull([(0, 0), (0.040, 0), (0.052, 0.003), (0.064, 0.014), (0.072, 0.034), (0.074, 0.056),
                       (0.069, 0.082), (0.055, 0.102), (0.034, 0.116), (0.0215, 0.1235), (0.0195, 0.131),
                       (0.0195, 0.1405), (0.0225, 0.146)], 5)
    gmat = S.glass_material('Vitality_Glass', dict(
        dark=S.lerp_col(P['deep'], (0, 0, 0, 1), 0.3), light=S.lerp_col(P['light'], (1, 1, 1, 1), 0.35),
        edge=P['main'], highlight=P['hi'], transmit=S.lerp_col(P['light'], (1, 1, 1, 1), 0.82),
        stroke=dict(space='uv', scale=(30, 5, 4), seed=1.0, rot=0.15, fine=0.3)))
    lmat = S.liquid_material('Vitality_Liquid', dict(
        deep=P['deep'], main=P['main'], light=P['light'], highlight=P['hi'], fx='pulse', zmin=0.01, zmax=0.09,
        stroke=dict(space='uv', scale=(26, 4.5, 3), seed=2.0, rot=0.1, fine=0.35), steps=(0.3, 0.56, 0.86)))
    build_glass_and_liquid(p, outer, 0.0035, 0.010, 48, 0.128, 0.084, gmat, lmat)
    gold = gold_mat('Vitality_Gold', P['metal'], seed=3.0, rot=0.0, scale=(30, 6, 4))
    lathe_part(p, 'Collar', hug_band(outer, 0.1245, 0.1318, 0.0022), 48, gold, closed_loop=True)
    lathe_part(p, 'LipRim', hug_band(outer, 0.1408, 0.1462, 0.0014), 48, gold, closed_loop=True)
    # medallion with a three-leaf sprout, wrapped onto the belly (front = -Y)
    surf = lambda th, z: M.r_at(outer, z)
    parts = []
    v, f = M.extrude_polygon([(0.0145 * math.cos(TAU * k / 32), 0.0145 * math.sin(TAU * k / 32)) for k in range(32)],
                             0.0, 0.0012)
    parts.append((v, f))
    ring = M.sweep("tmp", [(0.0142 * math.cos(TAU * k / 32), 0.0142 * math.sin(TAU * k / 32), 0.0012)
                           for k in range(32)], M.round_section(0.0009, 6), ups=[(0, 0, 1)] * 32, closed=True)
    parts.append(([tuple(x.co) for x in ring.data.vertices], [tuple(pp.vertices) for pp in ring.data.polygons]))
    bpy.data.objects.remove(ring)

    def leaf(cx, cy, rot, rx, ry):
        pts = []
        for k in range(14):
            a = TAU * k / 14
            x, y = rx * math.cos(a) * (1 - 0.35 * math.sin(a)), ry * math.sin(a)
            pts.append((cx + x * math.cos(rot) - y * math.sin(rot), cy + x * math.sin(rot) + y * math.cos(rot)))
        return pts
    for poly in (leaf(-0.0052, 0.0022, 0.95, 0.0029, 0.0066), leaf(0.0052, 0.0022, -0.95, 0.0029, 0.0066),
                 leaf(0, 0.0058, 0, 0.0016, 0.0034),
                 [(-0.0009, -0.0092), (0.0009, -0.0092), (0.0009, 0.0026), (-0.0009, 0.0026)]):
        parts.append(M.extrude_polygon(poly, 0.0010, 0.0024))
    verts, faces = [], []
    for v, f in parts:
        off = len(verts)
        verts += v
        faces += [tuple(i + off for i in ff) for ff in f]
    wverts = M.wrap_on_lathe([(x, y, h) for (x, y, h) in verts], surf, -math.pi / 2, 0.054, lift=0.0002)
    med = M.build_mesh("Vitality_Medallion", wverts, faces, smooth=True, sharp_angle=50, mat=gold)
    p.add('Medallion', med)
    cork = cork_mat('Vitality_Cork', seed=4.0, rot=0.3)
    lathe_part(p, 'Cork', [(0, 0.1295), (0.0150, 0.1295), (0.0159, 0.131), (0.0159, 0.1478), (0.0200, 0.1482),
                           (0.0212, 0.1500), (0.0214, 0.1600), (0.0198, 0.1648), (0.0120, 0.1668), (0, 0.1672)],
               40, cork, sharp_angle=50)
    # FX: drifting golden motes + breathing glow (shader)
    rng = random.Random(11)
    pts = sample_inside(rng, p.cavity, 26, 0.018, p.z_fill - 0.016, 0.72)
    mote_mat = S.fx_material('Vitality_Mote', dict(kind='mote', c0=P['metal'], c1=P['hi'], strength=1.15))
    inst = M.ico("Vitality_MoteShape", 1.0, 1, mote_mat)
    motes(p, 'Motes', pts, dict(phase=[rng.random() for _ in pts], rise=[0.0] * len(pts),
                                swirl=[1.0 if rng.random() < 0.7 else 2.0 for _ in pts],
                                size=[rng.uniform(0.0009, 0.0019) for _ in pts]), inst, 0.0035, 0.0, 1.0)
    return p


# ---------------------------------------------------------------------- MANA
def make_mana():
    p = Potion('Mana', 2)
    P = PAL['Mana']
    outer = M.catmull([(0, 0), (0.030, 0), (0.040, 0.004), (0.049, 0.018), (0.0525, 0.040), (0.050, 0.064),
                       (0.043, 0.092), (0.032, 0.124), (0.021, 0.155), (0.0135, 0.182), (0.0112, 0.200),
                       (0.0108, 0.226), (0.0132, 0.233)], 5)
    gmat = S.glass_material('Mana_Glass', dict(
        dark=S.lerp_col(P['deep'], (0, 0, 0, 1), 0.2), light=S.lerp_col(P['light'], (1, 1, 1, 1), 0.4),
        edge=P['main'], highlight=P['hi'], transmit=S.lerp_col(P['light'], (1, 1, 1, 1), 0.85),
        stroke=dict(space='uv', scale=(5, 34, 4), seed=21.0, rot=0.0, fine=0.4), spec_lo=0.48, spec_hi=0.52))
    lmat = S.liquid_material('Mana_Liquid', dict(
        deep=P['deep'], main=P['main'], light=P['light'], highlight=P['hi'], fx='flow', zmin=0.01, zmax=0.12,
        stroke=dict(space='uv', scale=(4, 30, 3), seed=22.0, rot=0.0, fine=0.45), steps=(0.28, 0.52, 0.85)))
    build_glass_and_liquid(p, outer, 0.003, 0.009, 48, 0.212, 0.118, gmat, lmat)
    silver = gold_mat('Mana_Silver', P['metal'], seed=23.0, rot=0.0, scale=(4, 40, 4), oxid=0.06)
    lathe_part(p, 'FootRing', hug_band(outer, 0.0045, 0.014, 0.0017), 48, silver, closed_loop=True)
    lathe_part(p, 'LipCollar', hug_band(outer, 0.2255, 0.2318, 0.0013), 48, silver, closed_loop=True)
    # spiral silver wire: mana current wrapping the shoulder and neck
    path, ups = [], []
    n = 140
    z0, z1, turns = 0.070, 0.198, 2.25
    wr = 0.00095
    for k in range(n):
        s = k / (n - 1)
        z = z0 + (z1 - z0) * s
        a = -math.pi / 2 + turns * TAU * s
        r = M.r_at(outer, z) + wr + 0.0003
        path.append((r * math.cos(a), r * math.sin(a), z))
        ups.append((math.cos(a), math.sin(a), 0))
    p.add('Spiral', M.sweep("Mana_Spiral", path, M.round_section(wr, 8), ups=ups, mat=silver))
    for i, (k, rr) in enumerate(((0, 0.0021), (n - 1, 0.0017))):
        bead = M.ico(f"Mana_Bead{i}", rr, 2, silver)
        q = Vector(path[k]) + Vector(ups[k]) * rr * 0.6
        bead.location = q
        p.add(f'Bead{i}', bead)
    lathe_part(p, 'Cap', [(0, 0.2140), (0.0074, 0.2140), (0.0077, 0.2160), (0.0077, 0.2348), (0.0140, 0.2348),
                          (0.0146, 0.2362), (0.0146, 0.2395), (0.0128, 0.2422), (0.0070, 0.2432), (0, 0.2432)],
               40, silver, sharp_angle=45)
    lathe_part(p, 'Finial', M.catmull([(0, 0.2431), (0.0045, 0.2436), (0.0086, 0.2490), (0.0098, 0.2565),
                                       (0.0084, 0.2645), (0.0050, 0.2730), (0.0016, 0.2805), (0, 0.2830)], 5),
               32, gmat)
    # FX: two counter-wound current ribbons + rising sparks
    rmat = S.fx_material('Mana_Current', dict(kind='ribbon', c0=P['light'], c1=P['hi'], alpha=0.75, dash=26.0))
    for i, hand in enumerate((1, -1)):
        verts, faces, uvs = [], [], []
        m = 90
        za, zb = 0.020, p.z_fill - 0.014
        for k in range(m):
            s = k / (m - 1)
            z = za + (zb - za) * s
            a = hand * 1.7 * TAU * s + i * math.pi
            r = M.r_at(p.cavity, z) * (0.52 + 0.12 * math.sin(s * math.pi))
            for side in (-1, 1):
                verts.append((r * math.cos(a), r * math.sin(a), z + side * 0.0028))
        for k in range(m - 1):
            a0 = 2 * k
            faces.append((a0, a0 + 1, a0 + 3, a0 + 2))
            uvs.append(((0, k / (m - 1)), (1, k / (m - 1)), (1, (k + 1) / (m - 1)), (0, (k + 1) / (m - 1))))
        rib = M.build_mesh(f"Mana_Current{i}", verts, faces, uvs, smooth=True, mat=rmat, recalc=False)
        rib["dm_fx"] = 1.0
        p.add(f'Current{i}', rib)
        p.fx_objs.append(rib)
        rib.rotation_mode = 'XYZ'
        rib.keyframe_insert('rotation_euler', index=2, frame=0)
        rib.rotation_euler.z = hand * TAU
        rib.keyframe_insert('rotation_euler', index=2, frame=LOOP)
        set_linear(rib)
    rng = random.Random(22)
    pts = sample_inside(rng, p.cavity, 16, 0.016, 0.03, 0.4)
    hmax = p.z_fill - 0.014 - 0.03
    spark = S.fx_material('Mana_Spark', dict(kind='mote', c0=P['light'], c1=P['hi'], strength=1.1))
    inst = M.ico("Mana_SparkShape", 1.0, 1, spark, scale=(0.7, 0.7, 1.6))
    motes(p, 'Sparks', pts, dict(phase=[rng.random() for _ in pts], rise=[float(rng.choice((1, 2, 3))) for _ in pts],
                                 swirl=[1.0] * len(pts), size=[rng.uniform(0.0008, 0.0015) for _ in pts]),
          inst, 0.002, hmax, 0.0)
    return p


# --------------------------------------------------------------------- VENOM
V_CORN_A = [TAU * k / 7 + d for k, d in enumerate((0, 0.12, -0.08, 0.10, -0.05, 0.07, -0.10))]
V_CORN_R = [1.0, 0.93, 1.06, 0.97, 1.08, 0.94, 1.02]


def venom_poly(th):
    th = th % TAU
    for k in range(7):
        a0 = V_CORN_A[k]
        a1 = V_CORN_A[(k + 1) % 7] + (TAU if k == 6 else 0)
        if a0 <= th < a1 or (k == 6 and th < V_CORN_A[0]):
            p0 = Vector((V_CORN_R[k] * math.cos(a0), V_CORN_R[k] * math.sin(a0)))
            p1 = Vector((V_CORN_R[(k + 1) % 7] * math.cos(a1), V_CORN_R[(k + 1) % 7] * math.sin(a1)))
            d = Vector((math.cos(th), math.sin(th)))
            e = p1 - p0
            den = d.x * e.y - d.y * e.x
            s = (p0.x * e.y - p0.y * e.x) / den
            return s / 0.95
    return 1.0


def venom_vfun(th, r, z, tag):
    w = 1.0 - smoothstep(0.078, 0.091, z)
    rr = r * (1.0 + (venom_poly(th) - 1.0) * w)
    s = smoothstep(0.03, 0.07, z) * (1 - smoothstep(0.075, 0.094, z))
    return rr, z + 0.007 * math.cos(th - 0.7) * s


def make_venom():
    p = Potion('Venom', 3)
    P = PAL['Venom']
    outer = M.catmull([(0, 0), (0.048, 0), (0.056, 0.005), (0.060, 0.022), (0.061, 0.048), (0.057, 0.066),
                       (0.046, 0.080), (0.034, 0.088), (0.0305, 0.094), (0.0300, 0.106), (0.0335, 0.111)], 5)
    gmat = S.glass_material('Venom_Glass', dict(
        dark=S.lerp_col(P['deep'], (0, 0, 0, 1), 0.35), light=S.lerp_col(P['light'], (1, 1, 1, 1), 0.3),
        edge=P['main'], highlight=P['hi'], transmit=S.lerp_col(P['light'], (1, 1, 1, 1), 0.8),
        stroke=dict(space='object', scale=(70, 70, 240), seed=31.0, rot=0.6, fine=0.5, dist=0.9),
        base_alpha=0.06, edge_alpha=0.55))
    lmat = S.liquid_material('Venom_Liquid', dict(
        deep=P['deep'], main=P['main'], light=P['light'], highlight=P['hi'], fx='swirl', zmin=0.02, zmax=0.075,
        stroke=dict(space='object', scale=(60, 60, 200), seed=32.0, rot=-0.5, fine=0.55, dist=1.0),
        steps=(0.33, 0.58, 0.88), stroke_amt=0.4))
    build_glass_and_liquid(p, outer, 0.0045, 0.020, 42, 0.094, 0.068, gmat, lmat, vfun=venom_vfun, sharp=22)
    dark = gold_mat('Venom_DarkMetal', P['metal'], seed=33.0, rot=0.9, space='object', scale=(80, 80, 30), oxid=0.2)
    # angular neck clamp (heptagon), rotated to the body facets
    sec = hug_band(outer, 0.0915, 0.0995, 0.0026, gap=0.0005)
    sec = [(r / math.cos(math.pi / 7), z) for r, z in sec]
    clamp = M.lathe("Venom_Clamp", sec, 7, closed_loop=True, ang_off=lambda t: V_CORN_A[0], smooth=True,
                    sharp_angle=30, mat=dark)
    p.add('Clamp', clamp)
    # three straps on facet centres + rivets
    for i, k in enumerate((0, 2, 4)):
        a0 = V_CORN_A[k]
        a1 = V_CORN_A[(k + 1) % 7] + (TAU if k == 6 else 0)
        th = (a0 + a1) / 2
        path, ups = [], []
        for j in range(40):
            z = 0.003 + (0.079 - 0.003) * j / 39
            r, zz = venom_vfun(th, M.r_at(outer, z), z, 0)
            path.append((r * math.cos(th), r * math.sin(th), zz))
        # outward normal from neighbouring points (perpendicular to the path in the radial plane)
        for j in range(40):
            a = Vector(path[max(0, j - 1)])
            b = Vector(path[min(39, j + 1)])
            tng = (b - a).normalized()
            rad = Vector((math.cos(th), math.sin(th), 0))
            nrm = (rad - tng * rad.dot(tng)).normalized()
            path[j] = tuple(Vector(path[j]) + nrm * 0.0003)
            ups.append(tuple(nrm))
        strap = M.sweep(f"Venom_Strap{i}", path, M.band_section(0.0072, 0.0015), ups=ups, mat=dark, sharp_angle=40)
        p.add(f'Strap{i}', strap)
        rv = M.ico(f"Venom_Rivet{i}", 0.0019, 1, dark, scale=(1, 1, 0.6))
        q = Vector(path[-3]) + Vector(ups[-3]) * 0.0015
        rv.location = q
        rv.rotation_euler = Vector(ups[-3]).to_track_quat('Z', 'Y').to_euler()
        p.add(f'Rivet{i}', rv)
    cork = cork_mat('Venom_Cork', seed=34.0, rot=1.1)
    lathe_part(p, 'Cork', [(0, 0.0955), (0.0246, 0.0955), (0.0253, 0.0975), (0.0253, 0.1128), (0.0305, 0.1135),
                           (0.0318, 0.1155), (0.0316, 0.1270), (0.0282, 0.1310), (0.0150, 0.1318), (0, 0.1320)],
               44, cork, sharp_angle=50)
    # FX: irregular bubbles (different sizes / speeds)
    rng = random.Random(33)
    zlo = 0.026
    rmin = min(M.r_at(p.cavity, zlo + (p.z_fill - 0.01 - zlo) * k / 10) for k in range(11))
    pts = []
    for _ in range(24):
        r = rmin * 0.55 * math.sqrt(rng.random())
        a = rng.uniform(0, TAU)
        pts.append((r * math.cos(a), r * math.sin(a), zlo))
    bmat = S.fx_material('Venom_Bubble', dict(kind='bubble', c0=P['light'], c1=P['hi']))
    inst = M.ico("Venom_BubbleShape", 1.0, 2, bmat)
    motes(p, 'Bubbles', pts, dict(phase=[rng.random() for _ in pts],
                                  rise=[float(rng.choice((2, 3, 3, 4, 5, 6, 7))) for _ in pts],
                                  swirl=[0.0] * len(pts),
                                  size=[rng.choice((0.0012, 0.0016, 0.002, 0.0026, 0.0034, 0.0042)) for _ in pts]),
          inst, 0.0022, p.z_fill - 0.012 - zlo, 0.0)
    return p


# --------------------------------------------------------------------- FROST
def frost_vfun(th, r, z, tag):
    return r * (1.0 + 0.045 * math.sin(th * 3.0 + z * 61.0) * math.cos(th * 2.0 - z * 23.0)), z


def make_frost():
    p = Potion('Frost', 4)
    P = PAL['Frost']
    outer = [(0, 0, 0), (0.030, 0, 0), (0.038, 0.008, 1), (0.044, 0.040, 0), (0.046, 0.085, 1),
             (0.043, 0.125, 0), (0.034, 0.152, 1), (0.020, 0.172, 0), (0.0145, 0.180, 1), (0.0140, 0.196, 0),
             (0.0158, 0.200, 0)]
    off = lambda tag: (math.pi / 8) * tag
    gmat = S.glass_material('Frost_Glass', dict(
        dark=S.lerp_col(P['deep'], (0, 0, 0, 1), 0.15), light=S.lerp_col(P['light'], (1, 1, 1, 1), 0.3),
        edge=P['main'], highlight=P['hi'], transmit=S.lerp_col(P['light'], (1, 1, 1, 1), 0.75),
        stroke=dict(space='object', scale=(45, 45, 45), seed=41.0, rot=0.3, fine=0.6, dist=0.2),
        frost=True, frost_col=P['frost'], base_alpha=0.07, edge_alpha=0.45, spec_lo=0.48, spec_hi=0.52))
    lmat = S.liquid_material('Frost_Liquid', dict(
        deep=P['deep'], main=P['main'], light=P['light'], highlight=P['frost'], fx='shimmer', zmin=0.01, zmax=0.12,
        stroke=dict(space='object', scale=(40, 40, 60), seed=42.0, rot=0.9, fine=0.6, dist=0.2),
        steps=(0.36, 0.62, 0.92), soft=0.02))
    glass, liq = build_glass_and_liquid(p, outer, 0.0035, 0.012, 8, 0.172, 0.112, gmat, lmat, vfun=frost_vfun,
                                        ang_off=off, tri=True, smooth=False)
    glass["dm_fx"] = 1.0
    p.fx_objs.append(glass)
    silver = gold_mat('Frost_Silver', P['metal'], seed=43.0, space='object', scale=(150, 150, 40), oxid=0.0)
    sec = hug_band([(r, z) for r, z, _ in outer], 0.1805, 0.1905, 0.0016, gap=0.0002)
    sec = [(r * 1.05 / math.cos(math.pi / 8), z) for r, z in sec]
    p.add('NeckBand', M.lathe("Frost_NeckBand", sec, 8, closed_loop=True, ang_off=lambda t: math.pi / 8,
                              smooth=True, sharp_angle=30, mat=silver))
    # four tapered prongs gripping the shoulder along facet ridges
    for i in range(4):
        th = math.pi / 8 + i * TAU / 4
        path, ups = [], []
        for j in range(16):
            z = 0.1805 - (0.1805 - 0.150) * j / 15
            rr = M.r_at([(r, zz) for r, zz, _ in outer], z)
            rr, _ = frost_vfun(th, rr, z, 0)
            path.append(Vector((rr * math.cos(th), rr * math.sin(th), z)))
        for j in range(16):
            a = path[max(0, j - 1)]
            b = path[min(15, j + 1)]
            tng = (b - a).normalized()
            rad = Vector((math.cos(th), math.sin(th), 0))
            nrm = (rad - tng * rad.dot(tng)).normalized()
            path[j] = path[j] + nrm * 0.0004
            ups.append(tuple(nrm))
        scales = [1.0 - 0.7 * (j / 15) ** 1.4 for j in range(16)]
        p.add(f'Prong{i}', M.sweep(f"Frost_Prong{i}", [tuple(v) for v in path], M.band_section(0.0034, 0.0012),
                                   ups=ups, scales=scales, mat=silver))
    lathe_part(p, 'Plug', [(0, 0.1820), (0.0094, 0.1820), (0.0094, 0.2018), (0.0172, 0.2018), (0.0177, 0.2035),
                           (0.0168, 0.2062), (0, 0.2062)], 8, silver, ang_off=lambda t: math.pi / 8, smooth=True,
               sharp_angle=30)
    shard_mat = S.glass_material('Frost_Crystal', dict(
        dark=S.lerp_col(P['main'], (0, 0, 0, 1), 0.2), light=P['frost'], edge=P['light'], highlight=P['hi'],
        transmit=S.lerp_col(P['light'], (1, 1, 1, 1), 0.5),
        stroke=dict(space='object', scale=(160, 160, 160), seed=44.0, fine=0.7, dist=0.1),
        base_alpha=0.35, edge_alpha=0.45, spec_lo=0.42, spec_hi=0.46))
    shard = M.lathe("Frost_Shard", [(0, 0.2050), (0.0085, 0.2120), (0.0096, 0.2330), (0.0058, 0.2530), (0, 0.2630)],
                    6, vfun=lambda th, r, z, t: (r * (1 + 0.12 * math.sin(th * 2 + 0.7)), z), smooth=False,
                    mat=shard_mat)
    p.add('Shard', shard)
    # FX: tiny rotating ice crystals
    rng = random.Random(44)
    pts = sample_inside(rng, p.cavity, 13, 0.024, p.z_fill - 0.016, 0.62)
    cmat = S.fx_material('Frost_IceBit', dict(kind='crystal', c0=P['main'], c1=P['frost']))
    inst = M.lathe("Frost_IceBitShape", [(0, -1.0), (0.45, -0.2), (0.45, 0.25), (0, 1.0)], 6, smooth=False,
                   mat=cmat)
    motes(p, 'IceBits', pts, dict(phase=[rng.random() for _ in pts], rise=[0.0] * len(pts),
                                  swirl=[rng.choice((1.0, -1.0)) for _ in pts],
                                  size=[rng.uniform(0.0026, 0.0046) for _ in pts]), inst, 0.003, 0.0, 2.0)
    return p


# -------------------------------------------------------------------- ARCANE
def make_arcane():
    p = Potion('Arcane', 5)
    P = PAL['Arcane']
    outer = M.catmull([(0, 0.033), (0.022, 0.0355), (0.045, 0.047), (0.063, 0.066), (0.0735, 0.092),
                       (0.0755, 0.112), (0.071, 0.138), (0.058, 0.161), (0.038, 0.178), (0.019, 0.188),
                       (0.0108, 0.1935), (0.0100, 0.2005), (0.0146, 0.2105), (0.0148, 0.2155), (0.0098, 0.2255),
                       (0.0092, 0.2410), (0.0118, 0.2470)], 5)
    gmat = S.glass_material('Arcane_Glass', dict(
        dark=S.lerp_col(P['deep'], (0, 0, 0, 1), 0.2), light=S.lerp_col(P['star'], (1, 1, 1, 1), 0.2),
        edge=P['main'], highlight=P['hi'], transmit=S.lerp_col(P['star'], (1, 1, 1, 1), 0.8),
        stroke=dict(space='polar', scale=(3, 3, 9), seed=51.0, swirl=25.0, fine=0.35)))
    lmat = S.liquid_material('Arcane_Liquid', dict(
        deep=P['deep'], main=P['main'], light=P['light'], highlight=P['star'], accent=C('#D58BC9'), fx='nebula',
        zmin=0.04, zmax=0.13, stroke=dict(space='polar', scale=(2.5, 2.5, 6), seed=52.0, swirl=40.0, fine=0.4),
        steps=(0.3, 0.55, 0.87)))
    build_glass_and_liquid(p, outer, 0.003, 0.008, 56, 0.192, 0.131, gmat, lmat)
    gold = gold_mat('Arcane_Gold', P['metal'], seed=53.0, space='polar', scale=(3, 3, 12), oxid=0.08)
    # pedestal cup hugging the sphere
    hug = M.offset_profile(outer, -0.0004)
    hug = [(r, z) for r, z in hug if z <= 0.0495]
    ped = [(0, 0), (0.042, 0), (0.046, 0.002), (0.046, 0.006), (0.040, 0.009), (0.022, 0.012), (0.012, 0.016),
           (0.0095, 0.022), (0.014, 0.027), (0.030, 0.032), (0.044, 0.040), (0.0515, 0.0495)]
    ped += list(reversed(hug))
    ped[-1] = (0.0, ped[-1][1])
    lathe_part(p, 'Pedestal', ped, 56, gold, sharp_angle=40)
    # tilted orbit band following the sphere
    ctr = Vector((0, 0, 0.112))
    tilt = Euler((math.radians(19), 0, math.radians(28))).to_matrix()
    path, ups = [], []
    n = 120
    for k in range(n):
        a = TAU * k / n
        d = tilt @ Vector((math.cos(a), math.sin(a), 0))
        s = surface_hit(outer, ctr, d) + 0.0004
        path.append(tuple(ctr + d * s))
        ups.append(tuple(d))
    p.add('OrbitBand', M.sweep("Arcane_OrbitBand", path, M.band_section(0.0052, 0.0017), ups=ups, closed=True,
                               mat=gold))
    for i, k in enumerate((10, 50, 90)):
        st = M.ico(f"Arcane_Stud{i}", 0.0024, 2, gold)
        st.location = Vector(path[k]) + Vector(ups[k]) * 0.0017
        p.add(f'Stud{i}', st)
    lathe_part(p, 'Cap', [(0, 0.2320), (0.0059, 0.2320), (0.0060, 0.2488), (0.0128, 0.2488), (0.0133, 0.2505),
                          (0.0126, 0.2535), (0.0086, 0.2552), (0, 0.2556)], 40, gold, sharp_angle=45)
    cr_mat = S.glass_material('Arcane_Crystal', dict(
        dark=S.lerp_col(P['main'], (0, 0, 0, 1), 0.1), light=P['star'], edge=P['light'], highlight=P['hi'],
        transmit=S.lerp_col(P['star'], (1, 1, 1, 1), 0.4),
        stroke=dict(space='object', scale=(150, 150, 150), seed=54.0, fine=0.7, dist=0.1),
        base_alpha=0.4, edge_alpha=0.4, spec_lo=0.42, spec_hi=0.46))
    p.add('Crystal', M.lathe("Arcane_Crystal", [(0, 0.2550), (0.0060, 0.2625), (0.0064, 0.2685), (0, 0.2840)], 6,
                             smooth=False, mat=cr_mat))
    # FX: spiral of stars at different depths, inner arms turning faster
    rng = random.Random(55)
    pts, sw = [], []
    for k in range(64):
        arm = k % 3
        r = 0.006 + 0.046 * math.sqrt(rng.random())
        a = arm * TAU / 3 + math.log(r / 0.006) * 1.9 + rng.gauss(0, 0.22)
        z = 0.108 + rng.gauss(0, 0.009) + r * 0.12
        z = min(z, p.z_fill - 0.012)
        pts.append((r * math.cos(a), r * math.sin(a), z))
        sw.append(3.0 if r < 0.02 else (2.0 if r < 0.035 else 1.0))
    smat = S.fx_material('Arcane_Star', dict(kind='mote', c0=P['light'], c1=P['star'], strength=1.2))
    inst = M.ico("Arcane_StarShape", 1.0, 1, smat)
    motes(p, 'Stars', pts, dict(phase=[rng.random() for _ in pts], rise=[0.0] * len(pts), swirl=sw,
                                size=[rng.uniform(0.0007, 0.0019) for _ in pts]), inst, 0.0015, 0.0, 1.0)
    return p


# ===================================================================== scene
def set_linear(obj):
    from bpy_extras import anim_utils
    ad = obj.animation_data
    cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
    for fc in cb.fcurves:
        for k in fc.keyframe_points:
            k.interpolation = 'LINEAR'
        fc.extrapolation = 'LINEAR' if 'dm_time' in fc.data_path else 'CONSTANT'
        if fc.data_path == 'rotation_euler':
            fc.modifiers.new('CYCLES')
    return cb


def fcurves(idblock):
    from bpy_extras import anim_utils
    ad = idblock.animation_data
    return anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot).fcurves


def plinth(name, w, d, h, loc, mat, rot=0.0):
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(w, d, h), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0, 0, h / 2), verts=bm.verts)
    bmesh.ops.bevel(bm, geom=bm.edges[:] + bm.verts[:], offset=0.004, segments=3, affect='EDGES')
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.rotation_euler.z = rot
    return ob


def backdrop(mat):
    prof = [(-2.0, 0.0)]
    R = 0.45
    for k in range(13):
        a = -math.pi / 2 + (math.pi / 2) * k / 12
        prof.append((0.55 + R * math.cos(a) * 1.0, R + R * math.sin(a)))
    prof.append((0.55 + R, 2.0))
    verts, faces = [], []
    xs = (-2.5, 2.5)
    for y, z in prof:
        verts += [(xs[0], y, z), (xs[1], y, z)]
    for k in range(len(prof) - 1):
        a = 2 * k
        faces.append((a, a + 1, a + 3, a + 2))
    ob = M.build_mesh("Backdrop", verts, faces, smooth=True, mat=mat, recalc=False)
    for poly in ob.data.polygons:
        pass
    return ob


def setup_world_and_render(scene):
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.fps = FPS
    scene.frame_start = 0
    scene.frame_end = LOOP - 1
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    ee = scene.eevee
    ee.taa_render_samples = 48
    ee.taa_samples = 16
    try:
        scene.view_settings.view_transform = 'Standard'
        scene.view_settings.look = 'None'
    except Exception as e:
        print("view transform", e)
    w = bpy.data.worlds.new("DM_World")
    scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value = C('#6a5a4e')
    bg.inputs['Strength'].default_value = 0.22
    scene["dm_paint"] = 1.0
    scene["dm_time"] = 0.0


def add_light(name, kind, col, power, loc, target, size=0.3):
    ld = bpy.data.lights.new(name, kind)
    ld.color = col[:3]
    ld.energy = power
    if kind == 'AREA':
        # tall soft-box: reads as elongated, brush-like highlights on curved glass
        ld.shape = 'RECTANGLE'
        ld.size = size * 0.35
        ld.size_y = size * 1.6
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    put(ob, LIGHT_COLL)
    return ob


LAYOUT = {
    # name: (location, z-rotation, plinth (w, d, h, rot) or None)
    'Vitality': ((-0.068, -0.085, 0.0), math.radians(-12), None),
    'Mana': ((-0.100, 0.090, 0.0), math.radians(30), None),
    'Venom': ((0.074, -0.080, 0.0), math.radians(-75), None),
    'Frost': ((0.104, 0.082, 0.024), math.radians(10), (0.11, 0.10, 0.024, 0.25)),
    'Arcane': ((0.005, 0.030, 0.042), math.radians(-6), (0.13, 0.12, 0.042, -0.12)),
}

SWAY = {
    # (amp_x, k_x, amp_y, k_y, phase) - k = cycles per 20 s loop, amplitudes in radians
    'Vitality': (0.050, 3, 0.035, 2, 0.3),
    'Mana': (0.040, 2, 0.050, 3, 1.4),
    'Venom': (0.045, 4, 0.030, 3, 2.1),
    'Frost': (0.035, 3, 0.045, 2, 3.3),
    'Arcane': (0.030, 2, 0.040, 3, 4.6),
}
# a gentle 'tap' per potion during the Living Potions section (frame, strength)
NUDGE = {'Vitality': (732, 0.09), 'Mana': (770, -0.08), 'Venom': (808, 0.10), 'Frost': (846, -0.08),
         'Arcane': (884, 0.07)}


def animate_potion(p):
    root = p.root
    ax, kx, ay, ky, ph = SWAY[p.name]
    root.rotation_mode = 'XYZ'
    f0, s = NUDGE[p.name]
    for i in (0, 1):
        root.keyframe_insert('rotation_euler', index=i, frame=0)
    fcs = fcurves(root)
    for fc in fcs:
        if fc.data_path != 'rotation_euler':
            continue
        i = fc.array_index
        kp = fc.keyframe_points
        # tap: quick tilt and release (only on X for one, Y for the other axis)
        amp = s if i == 0 else s * 0.5
        for fr, v in ((0, 0.0), (f0, 0.0), (f0 + 14, amp), (f0 + 40, -amp * 0.25), (f0 + 70, 0.0), (LOOP, 0.0)):
            k = kp.insert(fr, v)
            k.interpolation = 'BEZIER'
            k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
        m = fc.modifiers.new('FNGENERATOR')
        m.function_type = 'SIN'
        m.use_additive = True
        A, k = (ax, kx) if i == 0 else (ay, ky)
        m.amplitude = A
        m.phase_multiplier = TAU * k / LOOP
        m.phase_offset = ph + i * 1.3
        m.value_offset = 0.0
    return fcs


def simulate_slosh(p, rz, loc):
    """Damped spring slosh driven by the bottle's angular acceleration (bake 3 loops, keep last)."""
    fcs = {fc.array_index: fc for fc in fcurves(p.root) if fc.data_path == 'rotation_euler'}
    th = [(fcs[0].evaluate(f), fcs[1].evaluate(f)) for f in range(LOOP)]
    dt = 1.0 / FPS
    w0 = TAU * 1.7
    zeta = 0.12
    gain = 1.4
    w = [0.0, 0.0]
    v = [0.0, 0.0]
    out = []
    for loop in range(3):
        for f in range(LOOP):
            for i in range(2):
                a_th = (th[(f + 1) % LOOP][i] - 2 * th[f][i] + th[f - 1][i]) / (dt * dt)
                acc = -w0 * w0 * w[i] - 2 * zeta * w0 * v[i] - gain * a_th
                v[i] += acc * dt
                w[i] += v[i] * dt
            if loop == 2:
                out.append((w[0], w[1]))
    cut = p.cutter
    cut.rotation_mode = 'XYZ'
    locs, rots = [], []
    for f in range(LOOP):
        R = Euler((th[f][0], th[f][1], rz), 'XYZ').to_matrix()
        c = Vector(loc) + R @ Vector((0, 0, p.z_fill))
        locs.append(c)
        rots.append((out[f][0], out[f][1], 0.0))
    cut.animation_data_create()
    act = bpy.data.actions.new(f"{p.name}_SloshAction")
    cut.animation_data.action = act
    from bpy_extras import anim_utils
    slot = cut.animation_data.action_slot
    if slot is None:
        slot = act.slots.new('OBJECT', cut.name)
        cut.animation_data.action_slot = slot
    cb = anim_utils.action_ensure_channelbag_for_slot(act, cut.animation_data.action_slot)
    for path, data in (('location', locs), ('rotation_euler', rots)):
        for i in range(3):
            fc = cb.fcurves.new(path, index=i)
            fc.keyframe_points.add(LOOP)
            co = []
            for f in range(LOOP):
                co += [float(f), float(data[f][i])]
            fc.keyframe_points.foreach_set('co', co)
            fc.keyframe_points.foreach_set('interpolation', [1] * LOOP)  # LINEAR
            fc.update()
    peak = max(max(abs(a), abs(b)) for a, b in out)
    print(f"  slosh {p.name}: peak wobble {math.degrees(peak):.2f} deg")


def key_prop(idb, prop, keys, interp='BEZIER'):
    for fr, v in keys:
        idb[prop] = v
        idb.keyframe_insert(f'["{prop}"]', frame=fr)
    for fc in fcurves(idb):
        if fc.data_path == f'["{prop}"]':
            for k in fc.keyframe_points:
                k.interpolation = interp
            return fc


# ================================================================== timeline
# 20 s @ 60 fps. Stage boundaries (frames)
T_HOOK, T_BASE, T_TOPO, T_MAT, T_PAINT, T_LIVE, T_DETAIL, T_FINAL = 0, 108, 252, 390, 540, 720, 930, 1092
FX_START = {'Vitality': 720, 'Mana': 738, 'Venom': 756, 'Frost': 774, 'Arcane': 792}


def key_series(struct, path, keys):
    """keys: (frame, value, interpolation). Works for objects, scenes and RNA structs."""
    for fr, v, _ in keys:
        if path.startswith('['):
            struct[path[2:-2]] = v
        else:
            setattr(struct, path, v)
        struct.keyframe_insert(path, frame=fr)
    idb = struct.id_data
    from bpy_extras import anim_utils
    ad = idb.animation_data
    cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
    full = path if struct == idb else struct.path_from_id(path)
    for fc in cb.fcurves:
        if fc.data_path == full:
            for k, (fr, v, it) in zip(sorted(fc.keyframe_points, key=lambda k: k.co.x), keys):
                k.interpolation = it
                k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
            fc.update()


def fx_keys(start):
    return [(0, 1.0, 'CONSTANT'), (T_BASE - 1, 1.0, 'CONSTANT'), (T_BASE, 0.0, 'CONSTANT'),
            (start, 0.0, 'BEZIER'), (start + 45, 1.0, 'BEZIER')]


def build_timeline(scene, potions):
    key_series(scene, '["dm_paint"]', [(0, 1.0, 'CONSTANT'), (T_BASE - 1, 1.0, 'CONSTANT'), (T_BASE, 0.0, 'BEZIER'),
                                        (T_PAINT, 0.0, 'BEZIER'), (T_LIVE, 1.0, 'BEZIER')])
    for p in potions:
        ks = fx_keys(FX_START[p.name])
        key_series(p.fx_mod, 'value', ks)
        for o in p.root.children:
            if 'dm_fx' in o.keys():
                key_series(o, '["dm_fx"]', ks)


# camera: (frame, location, target, lens, cut_before)
CAM_KEYS = [
    (0, (-0.30, -0.70, 0.235), (0.0, 0.0, 0.140), 35, False),
    (T_BASE - 1, (0.26, -0.68, 0.215), (0.0, 0.0, 0.140), 35, False),
    (T_BASE, (-0.05, -0.92, 0.32), (0.0, 0.0, 0.130), 35, True),
    (T_TOPO - 1, (0.33, -0.82, 0.30), (0.0, 0.0, 0.130), 35, False),
    (T_TOPO, (-0.24, -0.50, 0.25), (-0.04, 0.0, 0.125), 35, True),
    (T_MAT - 1, (0.06, -0.47, 0.22), (0.03, 0.0, 0.130), 35, False),
    (T_MAT, (0.30, -0.64, 0.20), (0.0, 0.0, 0.135), 35, True),
    (T_PAINT, (0.02, -0.72, 0.20), (0.0, 0.0, 0.135), 35, False),
    (T_LIVE, (-0.22, -0.66, 0.235), (0.0, 0.0, 0.135), 35, False),
    (T_DETAIL - 1, (0.20, -0.64, 0.22), (0.0, 0.0, 0.135), 35, False),
    (T_DETAIL, (0.16, -0.46, 0.215), (0.01, 0.02, 0.150), 45, True),
    (T_FINAL - 1, (-0.12, -0.44, 0.175), (0.0, 0.02, 0.145), 45, False),
    (T_FINAL, (0.22, -0.86, 0.28), (0.0, 0.0, 0.140), 35, True),
    (LOOP - 1, (-0.29, -0.705, 0.236), (0.0, 0.0, 0.140), 35, False),
]


def build_camera_anim(cam):
    tgt = bpy.data.objects.new("CameraTarget", None)
    put(tgt, LIGHT_COLL)
    con = cam.constraints.new('TRACK_TO')
    con.target = tgt
    con.track_axis = 'TRACK_NEGATIVE_Z'
    con.up_axis = 'UP_Y'
    for i, (fr, loc, tg, lens, cut) in enumerate(CAM_KEYS):
        cam.location = loc
        cam.keyframe_insert('location', frame=fr)
        tgt.location = tg
        tgt.keyframe_insert('location', frame=fr)
        cam.data.lens = lens
        cam.data.keyframe_insert('lens', frame=fr)
    for idb in (cam, tgt, cam.data):
        for fc in fcurves(idb):
            for k in fc.keyframe_points:
                k.interpolation = 'BEZIER'
                k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
            fc.update()


def main():
    global ROOT_COLL, CUT_COLL, PROTO_COLL, LIGHT_COLL
    out = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else None
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = "MysticPotions"
    setup_world_and_render(scene)
    ROOT_COLL = coll("MYSTIC_POTIONS")
    CUT_COLL = coll("LiquidSurfaces_Controllers")
    PROTO_COLL = coll("FX_InstanceShapes")
    LIGHT_COLL = coll("Lights_Camera")
    stage = coll("Stage")
    potions = [make_vitality(), make_mana(), make_venom(), make_frost(), make_arcane()]
    stone = S.solid_paint_material('Stage_Stone', dict(
        c0=C('#2f2724'), c1=C('#54463e'), c2=C('#7b685a'), c3=C('#a08a74'),
        stroke=dict(space='object', scale=(14, 40, 9), seed=61.0, rot=0.2, fine=0.4, dist=0.6),
        steps=(0.2, 0.45, 0.78), stroke_amt=0.45))
    put(backdrop(S.backdrop_material('Stage_Backdrop')), stage)
    for p in potions:
        loc, rz, pl = LAYOUT[p.name]
        p.root.location = loc
        p.root.rotation_euler = (0, 0, rz)
        if pl:
            put(plinth(f"Plinth_{p.name}", pl[0], pl[1], pl[2], (loc[0], loc[1], 0), stone, pl[3]), stage)
        animate_potion(p)
        simulate_slosh(p, rz, loc)
    for p in potions:
        PROTO_COLL.hide_render = False
    # prototype shapes for instancing sit far below the stage, never seen by the camera
    for o in PROTO_COLL.objects:
        o.location = (0, 0, -5)
        o.hide_render = True
    # lights
    add_light("Key_Warm", 'AREA', C('#FFE3C4'), 20.0, (-0.6, -0.65, 0.8), (0, 0, 0.12), 0.7)
    add_light("Side_Glass", 'AREA', C('#FFF3E2'), 8.0, (0.75, -0.15, 0.35), (0, 0, 0.12), 0.35)
    add_light("Fill_Cool", 'AREA', C('#B9CCF5'), 5.0, (0.45, -0.85, 0.25), (0, 0, 0.12), 1.2)
    add_light("Rim", 'AREA', C('#FFE6CC'), 12.0, (0.15, 0.75, 0.55), (0, 0, 0.13), 0.35)
    cam_d = bpy.data.cameras.new("Camera")
    cam_d.lens = 35
    cam_d.sensor_fit = 'VERTICAL'
    cam_d.clip_start = 0.01
    cam = bpy.data.objects.new("Camera", cam_d)
    put(cam, LIGHT_COLL)
    scene.camera = cam
    cam.location = (0.0, -0.75, 0.2)
    cam.rotation_euler = (Vector((0, 0.0, 0.138)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    build_camera_anim(cam)
    build_timeline(scene, potions)
    # timing helpers
    key_prop(scene, 'dm_time', [(0, 0.0), (LOOP, LOOP / FPS)], 'LINEAR')
    for fc in fcurves(scene):
        fc.extrapolation = 'LINEAR'
    # report
    tot = 0
    for p in potions:
        n = sum(M.tri_count(o) for o in p.col.objects if o.type == 'MESH' and 'Liquid' not in o.name)
        tot += n
        print(f"  {p.name}: {n} cinematic tris (excluding liquid / fx)")
    print("  total", tot)
    scene.frame_set(0)
    if out:
        bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, relative_remap=True)
        print("saved", out)


main()
