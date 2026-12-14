# SPDX-License-Identifier: GPL-3.0-or-later
# Mystic Potions — Painterly 3D / gonutyun-sketch
"""Mystic Potions - procedural mesh helpers (Blender Python API).

All geometry is generated from explicit profiles / paths so that every
vertex is reproducible and editable. Units are metres. Z is up and every
potion's pivot sits at the centre of its glass base (z = 0).
"""
import math
import bmesh
import bpy
from mathutils import Vector, Matrix

TAU = math.tau


# ---------------------------------------------------------------- profiles
def catmull(points, samples_per_seg=6):
    """Catmull-Rom spline through 2D control points (keeps end points)."""
    pts = [Vector(p) for p in points]
    out = []
    for i in range(len(pts) - 1):
        p0 = pts[i - 1] if i > 0 else pts[i] * 2 - pts[i + 1]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < len(pts) else pts[i + 1] * 2 - pts[i]
        for s in range(samples_per_seg):
            t = s / samples_per_seg
            t2, t3 = t * t, t * t * t
            v = 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                       + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)
            out.append((max(0.0, v.x), v.y))
    out.append(tuple(pts[-1]))
    return out


def offset_profile(prof, d):
    """Offset a (r, z) polyline towards the inside of the revolved solid."""
    out = []
    n = len(prof)
    for i in range(n):
        a = Vector(prof[max(0, i - 1)][:2])
        b = Vector(prof[min(n - 1, i + 1)][:2])
        t = (b - a)
        if t.length < 1e-9:
            t = Vector((0, 1))
        t.normalize()
        nrm = Vector((-t.y, t.x))  # inward for a bottom->top outer profile
        p = Vector(prof[i][:2]) + nrm * d
        out.append((max(0.0, p.x), p.y) + tuple(prof[i][2:]))
    return out


def glass_profile(outer, t, tb, lip_t=None):
    """Closed solid profile for a thick glass vessel.

    outer : list of (r, z[, tag]) from the axis at the bottom to the outer lip.
    t     : wall thickness, tb: bottom thickness.
    Returns (full_profile, inner_profile_bottom_to_top).
    """
    lip_t = lip_t or t
    z0 = outer[0][1]
    inner = offset_profile(outer, t)
    inner = [p for p in inner[1:] if p[1] > z0 + tb + 1e-5]
    if not inner:
        raise ValueError("bad profile")
    first = inner[0]
    inner_bottom = [(0.0, z0 + tb) + tuple(first[2:]),
                    (first[0] * 0.92, z0 + tb + 0.0006) + tuple(first[2:])]
    inner_up = inner_bottom + inner
    r_l, z_l = outer[-1][0], outer[-1][1]
    tag = tuple(outer[-1][2:])
    lip = [(r_l - lip_t * 0.15, z_l + lip_t * 0.32) + tag,
           (r_l - lip_t * 0.5, z_l + lip_t * 0.45) + tag,
           (r_l - lip_t * 0.85, z_l + lip_t * 0.32) + tag]
    # the inner side ends at the lip; force its last point under the lip
    inner_up[-1] = (r_l - lip_t, z_l) + tag
    full = list(outer) + lip + list(reversed(inner_up))
    return full, inner_up


def cavity_profile(inner_up, gap, z_top):
    """Liquid volume = glass cavity shrunk by `gap`, capped at z_top."""
    prof = offset_profile([(0.0, inner_up[0][1])] + list(inner_up[1:]), gap)
    prof = [(max(0.0, p[0]), p[1] + 0.0) + tuple(p[2:]) for p in prof]
    prof[0] = (0.0, inner_up[0][1] + gap) + tuple(inner_up[0][2:])
    out = [prof[0]]
    for i in range(1, len(prof)):
        if prof[i][1] >= z_top:
            # interpolate the exact radius at z_top
            a, b = prof[i - 1], prof[i]
            f = (z_top - a[1]) / max(1e-9, b[1] - a[1])
            out.append((a[0] + (b[0] - a[0]) * f, z_top) + tuple(a[2:]))
            break
        out.append(prof[i])
    out.append((0.0, z_top) + tuple(out[-1][2:]))
    return out


def r_at(prof, z):
    """Radius of a (mostly monotonic in z) profile at height z (outer side)."""
    best = None
    for a, b in zip(prof, prof[1:]):
        if (a[1] - z) * (b[1] - z) <= 0 and abs(b[1] - a[1]) > 1e-9:
            f = (z - a[1]) / (b[1] - a[1])
            r = a[0] + (b[0] - a[0]) * f
            best = r if best is None else max(best, r)
    return best if best is not None else 0.0


# ---------------------------------------------------------------- lathe
def lathe(name, prof, segs, vfun=None, ang_off=None, closed_loop=False,
          tri=False, smooth=True, sharp_angle=None, mat=None, uv_name="UVMap"):
    """Revolve a profile around Z.

    prof     : list of (r, z[, tag]); r == 0 entries become poles.
    vfun     : f(theta, r, z, tag) -> (r, z) per-vertex deformation.
    ang_off  : f(tag) -> angular offset of a ring (for cut-crystal facets).
    closed_loop : connect last profile point back to the first (ring sections).
    tri      : triangulate quads along the shortest diagonal (faceted solids).
    """
    verts, faces, uvs = [], [], []
    rings = []
    # arclength for V
    L = [0.0]
    for a, b in zip(prof, prof[1:]):
        L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    tot = L[-1] if L[-1] > 0 else 1.0
    for i, p in enumerate(prof):
        r, z = p[0], p[1]
        tag = p[2] if len(p) > 2 else 0
        if r <= 1e-7:
            rr, zz = (0.0, z)
            if vfun:
                _, zz = vfun(0.0, 0.0, z, tag)
            verts.append((0.0, 0.0, zz))
            rings.append(("p", len(verts) - 1, i))
            continue
        start = len(verts)
        off = ang_off(tag) if ang_off else 0.0
        for j in range(segs):
            th = TAU * j / segs + off
            rr, zz = (r, z)
            if vfun:
                rr, zz = vfun(th, r, z, tag)
            verts.append((rr * math.cos(th), rr * math.sin(th), zz))
        rings.append(("r", start, i))

    def quad(a, b, c, d, va, vb, ua0, ua1):
        # a,b on ring A (j, j+1); c,d on ring B (j+1, j)
        if tri:
            da = (Vector(verts[a]) - Vector(verts[c])).length
            db = (Vector(verts[b]) - Vector(verts[d])).length
            if da <= db:
                faces.append((a, b, c)); uvs.append(((ua0, va), (ua1, va), (ua1, vb)))
                faces.append((a, c, d)); uvs.append(((ua0, va), (ua1, vb), (ua0, vb)))
            else:
                faces.append((a, b, d)); uvs.append(((ua0, va), (ua1, va), (ua0, vb)))
                faces.append((b, c, d)); uvs.append(((ua1, va), (ua1, vb), (ua0, vb)))
        else:
            faces.append((a, b, c, d))
            uvs.append(((ua0, va), (ua1, va), (ua1, vb), (ua0, vb)))

    pairs = list(zip(rings, rings[1:]))
    if closed_loop:
        pairs.append((rings[-1], rings[0]))
    for A, B in pairs:
        va = L[A[2]] / tot
        vb = L[B[2]] / tot if B[2] != 0 else 1.0
        for j in range(segs):
            j1 = (j + 1) % segs
            u0, u1 = j / segs, (j + 1) / segs
            if A[0] == "r" and B[0] == "r":
                quad(A[1] + j, A[1] + j1, B[1] + j1, B[1] + j, va, vb, u0, u1)
            elif A[0] == "p" and B[0] == "r":
                faces.append((A[1], B[1] + j1, B[1] + j))
                uvs.append((((u0 + u1) / 2, va), (u1, vb), (u0, vb)))
            elif A[0] == "r" and B[0] == "p":
                faces.append((A[1] + j, A[1] + j1, B[1]))
                uvs.append(((u0, va), (u1, va), ((u0 + u1) / 2, vb)))
    return build_mesh(name, verts, faces, uvs, smooth=smooth, sharp_angle=sharp_angle,
                      mat=mat, recalc=True, uv_name=uv_name)


def build_mesh(name, verts, faces, uvs=None, smooth=True, sharp_angle=None, mat=None,
               recalc=True, uv_name="UVMap"):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    if uvs:
        uvl = me.uv_layers.new(name=uv_name)
        k = 0
        for poly, fuv in zip(me.polygons, uvs):
            for li, uv in zip(poly.loop_indices, fuv):
                uvl.data[li].uv = uv
    me.validate(clean_customdata=False)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-8)
    if recalc:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = smooth
    if smooth and sharp_angle is not None:
        lim = math.radians(sharp_angle)
        for e in bm.edges:
            if len(e.link_faces) == 2:
                if e.link_faces[0].normal.angle(e.link_faces[1].normal, 0) > lim:
                    e.smooth = False
    bm.to_mesh(me)
    bm.free()
    if mat is not None:
        me.materials.append(mat)
    obj = bpy.data.objects.new(name, me)
    return obj


# ---------------------------------------------------------------- sweeps
def sweep(name, path, section, ups=None, closed=False, cap=True, smooth=True,
          sharp_angle=40, mat=None, scales=None):
    """Sweep a closed 2D section (list of (a, b)) along a 3D path.

    ups    : per-point preferred 'b' axis (e.g. surface normal); else parallel transport.
    scales : per-point section scale (tapering).
    """
    P = [Vector(p) for p in path]
    n = len(P)
    T = []
    for i in range(n):
        a = P[max(0, i - 1)]
        b = P[min(n - 1, i + 1)]
        if closed:
            a, b = P[(i - 1) % n], P[(i + 1) % n]
        T.append((b - a).normalized())
    frames = []
    prevN = None
    for i in range(n):
        if ups is not None:
            up = Vector(ups[i])
        elif prevN is not None:
            up = prevN
        else:
            up = Vector((0, 0, 1)) if abs(T[i].z) < 0.9 else Vector((1, 0, 0))
        N = (up - T[i] * up.dot(T[i])).normalized()
        B = T[i].cross(N).normalized()
        frames.append((N, B))
        prevN = N
    m = len(section)
    verts, faces, uvs = [], [], []
    for i in range(n):
        N, B = frames[i]
        s = scales[i] if scales else 1.0
        for (a, b) in section:
            verts.append(P[i] + B * (a * s) + N * (b * s))
    segs = n if closed else n - 1
    for i in range(segs):
        i1 = (i + 1) % n
        for j in range(m):
            j1 = (j + 1) % m
            faces.append((i * m + j, i * m + j1, i1 * m + j1, i1 * m + j))
            uvs.append(((j / m, i / n), ((j + 1) / m, i / n), ((j + 1) / m, (i + 1) / n), (j / m, (i + 1) / n)))
    if cap and not closed:
        for (idx, rev) in ((0, True), (n - 1, False)):
            c = sum((Vector(verts[idx * m + j]) for j in range(m)), Vector()) / m
            ci = len(verts)
            verts.append(c)
            for j in range(m):
                j1 = (j + 1) % m
                f = (idx * m + j, idx * m + j1, ci)
                faces.append(tuple(reversed(f)) if rev else f)
                uvs.append(((0.5, 0.5), (0.5, 0.5), (0.5, 0.5)))
    return build_mesh(name, verts, faces, uvs, smooth=smooth, sharp_angle=sharp_angle, mat=mat)


def round_section(radius, n=8):
    return [(radius * math.cos(TAU * k / n), radius * math.sin(TAU * k / n)) for k in range(n)]


def band_section(w, h, bev=0.25):
    """Flat strap section, b axis = outward. Bevelled rectangle (8 pts)."""
    bw, bh = w * 0.5, h
    e = min(w, h) * bev
    return [(-bw + e, 0), (bw - e, 0), (bw, e), (bw, bh - e), (bw - e, bh), (-bw + e, bh), (-bw, bh - e), (-bw, e)]


# ---------------------------------------------------------------- surface wrap
def wrap_on_lathe(verts, surf_r, theta0, z0, lift=0.0):
    """Map flat local (x, y, h) coordinates onto a lathe surface.

    x -> arc length around the axis, y -> height, h -> offset along the radius.
    surf_r(theta, z) returns the surface radius.
    """
    out = []
    for (x, y, h) in verts:
        z = z0 + y
        r0 = surf_r(theta0, z)
        th = theta0 + x / max(r0, 1e-4)
        r = surf_r(th, z) + lift + h
        out.append((r * math.cos(th), r * math.sin(th), z))
    return out


def extrude_polygon(poly2d, h0, h1):
    """Prism from a convex-ish 2D polygon (x, y) between heights h0..h1 (local h)."""
    n = len(poly2d)
    verts = [(x, y, h0) for x, y in poly2d] + [(x, y, h1) for x, y in poly2d]
    cb, ct = len(verts), len(verts) + 1
    cx = sum(p[0] for p in poly2d) / n
    cy = sum(p[1] for p in poly2d) / n
    verts += [(cx, cy, h0), (cx, cy, h1)]
    faces = []
    for j in range(n):
        j1 = (j + 1) % n
        faces.append((j, j1, n + j1, n + j))
        faces.append((cb, j1, j))
        faces.append((ct, n + j, n + j1))
    return verts, faces


def join_objects(objs, name):
    """Join several generated objects into one mesh object (no ops/context)."""
    bm = bmesh.new()
    mats = []
    for o in objs:
        me = o.data
        for m in me.materials:
            if m not in mats:
                mats.append(m)
        tmp = bmesh.new()
        tmp.from_mesh(me)
        tmp.transform(o.matrix_basis)
        # remap material index
        for f in tmp.faces:
            src = me.materials[f.material_index] if me.materials else None
            f.material_index = mats.index(src) if src in mats else 0
        me2 = bpy.data.meshes.new("_tmp")
        tmp.to_mesh(me2)
        tmp.free()
        bm.from_mesh(me2)
        bpy.data.meshes.remove(me2)
    out = bpy.data.meshes.new(name)
    bm.to_mesh(out)
    bm.free()
    for m in mats:
        out.materials.append(m)
    for o in objs:
        me = o.data
        bpy.data.objects.remove(o)
        if me.users == 0:
            bpy.data.meshes.remove(me)
    return bpy.data.objects.new(name, out)


def ico(name, radius, subdiv=1, mat=None, scale=(1, 1, 1)):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=radius)
    bmesh.ops.scale(bm, vec=Vector(scale), verts=bm.verts)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me)
    bm.free()
    if mat:
        me.materials.append(mat)
    return bpy.data.objects.new(name, me)


def point_cloud(name, pts, attrs):
    """Vertex-only mesh with float point attributes (for geometry-node motes)."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in pts], [], [])
    for k, vals in attrs.items():
        a = me.attributes.new(k, 'FLOAT', 'POINT')
        a.data.foreach_set("value", vals)
    return bpy.data.objects.new(name, me)


def tri_count(obj):
    return sum(len(p.vertices) - 2 for p in obj.data.polygons)
