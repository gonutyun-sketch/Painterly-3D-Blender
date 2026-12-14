# SPDX-License-Identifier: GPL-3.0-or-later
# Mystic Potions — Painterly 3D / gonutyun-sketch
"""Mystic Potions painterly shading system for EEVEE (Blender 5.x).

Core idea: real scene lights are evaluated (Diffuse / Glossy BSDF -> Shader to RGB),
then the light value is perturbed by object/UV-space brush strokes and mapped onto a
small hand-picked palette with soft band edges. Strokes live in UV or object space, so
they stick to the surface while objects or the camera move.

Scene / object custom properties read by the shaders (Attribute node):
  dm_paint (scene)  0 = plain base material, 1 = fully painted (reveal mask in between)
  dm_time  (scene)  seconds, keyed linear (frame / fps)
  dm_fx    (object) 0..1 strength of the potion's internal magic
"""
import math
import bpy


def srgb(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (lin[0], lin[1], lin[2], 1.0)


def lerp_col(a, b, f):
    return tuple(a[i] + (b[i] - a[i]) * f for i in range(3)) + (1.0,)


# ------------------------------------------------------------------ builder
class NB:
    def __init__(self, tree):
        self.t = tree
        self.nodes = tree.nodes
        self.links = tree.links

    def node(self, typ, label=None, **props):
        n = self.nodes.new(typ)
        for k, v in props.items():
            setattr(n, k, v)
        if label:
            n.label = label
        return n

    def put(self, sock, v):
        if v is None:
            return
        if isinstance(v, bpy.types.NodeSocket):
            self.links.new(v, sock)
        else:
            sock.default_value = v

    def math(self, op, a, b=None, c=None, clamp=False):
        n = self.node('ShaderNodeMath', operation=op, use_clamp=clamp)
        self.put(n.inputs[0], a)
        self.put(n.inputs[1], b)
        if c is not None:
            self.put(n.inputs[2], c)
        return n.outputs[0]

    def add(self, *xs):
        out = xs[0]
        for x in xs[1:]:
            out = self.math('ADD', out, x)
        return out

    def mul(self, a, b):
        return self.math('MULTIPLY', a, b)

    def madd(self, a, b, c):
        return self.math('MULTIPLY_ADD', a, b, c)

    def smooth(self, x, lo, hi, tmin=0.0, tmax=1.0):
        n = self.node('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP', clamp=True)
        self.put(n.inputs[0], x)
        self.put(n.inputs[1], lo)
        self.put(n.inputs[2], hi)
        self.put(n.inputs[3], tmin)
        self.put(n.inputs[4], tmax)
        return n.outputs[0]

    def mixc(self, f, a, b):
        n = self.node('ShaderNodeMix', data_type='RGBA', blend_type='MIX', clamp_factor=True)
        self.put(n.inputs[0], f)
        self.put(n.inputs[6], a)
        self.put(n.inputs[7], b)
        return n.outputs[2]

    def mixf(self, f, a, b):
        n = self.node('ShaderNodeMix', data_type='FLOAT', clamp_factor=True)
        self.put(n.inputs[0], f)
        self.put(n.inputs[2], a)
        self.put(n.inputs[3], b)
        return n.outputs[0]

    def rgb(self, col, label=None):
        n = self.node('ShaderNodeRGB', label=label)
        n.outputs[0].default_value = col
        return n.outputs[0]

    def value(self, v, label=None):
        n = self.node('ShaderNodeValue', label=label)
        n.outputs[0].default_value = v
        return n.outputs[0]

    def xyz(self, x, y, z):
        n = self.node('ShaderNodeCombineXYZ')
        self.put(n.inputs[0], x); self.put(n.inputs[1], y); self.put(n.inputs[2], z)
        return n.outputs[0]

    def sep(self, v):
        n = self.node('ShaderNodeSeparateXYZ')
        self.put(n.inputs[0], v)
        return n.outputs

    def vmath(self, op, a, b=None, out=0):
        n = self.node('ShaderNodeVectorMath', operation=op)
        self.put(n.inputs[0], a)
        self.put(n.inputs[1], b)
        return n.outputs[out]

    def attr(self, name, kind='VIEW_LAYER'):
        n = self.node('ShaderNodeAttribute', attribute_type=kind, attribute_name=name, label=name)
        return n.outputs['Fac']

    def coord(self):
        return self.node('ShaderNodeTexCoord').outputs

    def light_value(self, rough=None):
        """Real lighting evaluated as a scalar (Shader to RGB)."""
        if rough is None:
            b = self.node('ShaderNodeBsdfDiffuse')
            b.inputs['Color'].default_value = (1, 1, 1, 1)
        else:
            b = self.node('ShaderNodeBsdfGlossy')
            b.inputs['Color'].default_value = (1, 1, 1, 1)
            b.inputs['Roughness'].default_value = rough
        s2r = self.node('ShaderNodeShaderToRGB')
        self.links.new(b.outputs[0], s2r.inputs[0])
        bw = self.node('ShaderNodeRGBToBW')
        self.links.new(s2r.outputs['Color'], bw.inputs[0])
        return bw.outputs[0]

    def group(self, ng, **ins):
        g = self.node('ShaderNodeGroup')
        g.node_tree = ng
        for k, v in ins.items():
            self.put(g.inputs[k.replace('_', ' ')], v)
        return g.outputs


def arrange(tree):
    """Simple left-to-right layered layout so the generated trees stay readable."""
    nodes = list(tree.nodes)
    depth = {n: 0 for n in nodes}
    changed = True
    it = 0
    while changed and it < 200:
        changed = False
        it += 1
        for l in tree.links:
            a, b = l.from_node, l.to_node
            if depth[a] < depth[b] + 1:
                depth[a] = depth[b] + 1
                changed = True
    cols = {}
    for n in nodes:
        cols.setdefault(depth[n], []).append(n)
    for d, ns in cols.items():
        for i, n in enumerate(ns):
            n.location = (-d * 230, -i * 190 + len(ns) * 95)


# ------------------------------------------------------------------ groups
def _iface(ng, name, io, typ, default=None, mn=None, mx=None):
    s = ng.interface.new_socket(name=name, in_out=io, socket_type=typ)
    if default is not None and hasattr(s, 'default_value'):
        s.default_value = default
    if mn is not None and hasattr(s, 'min_value'):
        s.min_value = mn
    if mx is not None and hasattr(s, 'max_value'):
        s.max_value = mx
    return s


def strokes_group():
    """DM_Strokes: anisotropic two-scale stroke field (0..1).

    Elongating the noise along one axis of a UV / object-space coordinate gives
    stroke-like streaks that follow that coordinate (e.g. around the bottle).
    """
    name = 'DM_Strokes'
    if name in bpy.data.node_groups:
        return bpy.data.node_groups[name]
    ng = bpy.data.node_groups.new(name, 'ShaderNodeTree')
    _iface(ng, 'Vector', 'INPUT', 'NodeSocketVector')
    _iface(ng, 'Scale', 'INPUT', 'NodeSocketVector', (20, 3, 3))
    _iface(ng, 'Rotation', 'INPUT', 'NodeSocketFloat', 0.0)
    _iface(ng, 'Seed', 'INPUT', 'NodeSocketFloat', 0.0)
    _iface(ng, 'Fine', 'INPUT', 'NodeSocketFloat', 0.35, 0, 1)
    _iface(ng, 'Distortion', 'INPUT', 'NodeSocketFloat', 0.4)
    _iface(ng, 'Stroke', 'OUTPUT', 'NodeSocketFloat')
    b = NB(ng)
    gi = b.node('NodeGroupInput')
    go = b.node('NodeGroupOutput')
    mp = b.node('ShaderNodeMapping', vector_type='POINT')
    b.put(mp.inputs['Vector'], gi.outputs['Vector'])
    b.put(mp.inputs['Rotation'], b.xyz(0, 0, gi.outputs['Rotation']))
    b.put(mp.inputs['Scale'], gi.outputs['Scale'])
    n1 = b.node('ShaderNodeTexNoise', noise_dimensions='4D')
    b.put(n1.inputs['Vector'], mp.outputs[0])
    b.put(n1.inputs['W'], gi.outputs['Seed'])
    n1.inputs['Scale'].default_value = 1.0
    n1.inputs['Detail'].default_value = 2.5
    n1.inputs['Roughness'].default_value = 0.55
    b.put(n1.inputs['Distortion'], gi.outputs['Distortion'])
    fine_v = b.vmath('SCALE', mp.outputs[0], None)
    fine_n = fine_v.node
    fine_n.inputs['Scale'].default_value = 3.3
    n2 = b.node('ShaderNodeTexNoise', noise_dimensions='4D')
    b.put(n2.inputs['Vector'], fine_v)
    b.put(n2.inputs['W'], b.math('ADD', gi.outputs['Seed'], 7.31))
    n2.inputs['Scale'].default_value = 1.0
    n2.inputs['Detail'].default_value = 1.0
    n2.inputs['Roughness'].default_value = 0.4
    mixed = b.mixf(gi.outputs['Fine'], n1.outputs['Fac'], n2.outputs['Fac'])
    out = b.smooth(mixed, 0.3, 0.7)
    b.put(go.inputs['Stroke'], out)
    arrange(ng)
    return ng


def bands_group():
    """DM_PaintBands: maps a light value to 4 painted colours with stroke-broken edges."""
    name = 'DM_PaintBands'
    if name in bpy.data.node_groups:
        return bpy.data.node_groups[name]
    ng = bpy.data.node_groups.new(name, 'ShaderNodeTree')
    _iface(ng, 'Value', 'INPUT', 'NodeSocketFloat', 0.5)
    _iface(ng, 'Stroke', 'INPUT', 'NodeSocketFloat', 0.5)
    _iface(ng, 'Stroke Amount', 'INPUT', 'NodeSocketFloat', 0.3)
    for i, d in enumerate([(0.1, 0.1, 0.1, 1), (0.3, 0.3, 0.3, 1), (0.6, 0.6, 0.6, 1), (1, 1, 1, 1)]):
        _iface(ng, f'Color {i}', 'INPUT', 'NodeSocketColor', d)
    for i, d in enumerate([0.3, 0.55, 0.85]):
        _iface(ng, f'Step {i + 1}', 'INPUT', 'NodeSocketFloat', d)
    _iface(ng, 'Softness', 'INPUT', 'NodeSocketFloat', 0.04)
    _iface(ng, 'Color', 'OUTPUT', 'NodeSocketColor')
    _iface(ng, 'Painted Value', 'OUTPUT', 'NodeSocketFloat')
    b = NB(ng)
    gi = b.node('NodeGroupInput')
    go = b.node('NodeGroupOutput')
    centered = b.math('SUBTRACT', gi.outputs['Stroke'], 0.5)
    lp = b.madd(centered, gi.outputs['Stroke Amount'], gi.outputs['Value'])
    col = gi.outputs['Color 0']
    for i in range(3):
        st = gi.outputs[f'Step {i + 1}']
        lo = b.math('SUBTRACT', st, gi.outputs['Softness'])
        hi = b.math('ADD', st, gi.outputs['Softness'])
        f = b.smooth(lp, lo, hi)
        col = b.mixc(f, col, gi.outputs[f'Color {i + 1}'])
    b.put(go.inputs['Color'], col)
    b.put(go.inputs['Painted Value'], lp)
    arrange(ng)
    return ng


# ------------------------------------------------------------------ helpers
def new_mat(name, blend=False):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if m.node_tree is None:
        m.use_nodes = True
    m.node_tree.nodes.clear()
    # All transparent surfaces use EEVEE 'Dithered' transparency (stochastic; converges with samples).
    m.surface_render_method = 'DITHERED'
    return m


def reveal_mask(b, seed, scale=4.0):
    """Paint reveal (dm_paint 0..1) with an irregular painted front."""
    paint = b.attr('dm_paint')
    co = b.coord()['Object']
    n = b.node('ShaderNodeTexNoise', noise_dimensions='4D')
    b.put(n.inputs['Vector'], co)
    n.inputs['W'].default_value = seed
    n.inputs['Scale'].default_value = scale
    n.inputs['Detail'].default_value = 3.0
    front = b.madd(paint, 1.3, -0.15)
    lo = b.math('SUBTRACT', n.outputs['Fac'], 0.06)
    hi = b.math('ADD', n.outputs['Fac'], 0.06)
    return b.smooth(front, lo, hi)


def stroke_field(b, P):
    """Per-potion stroke field. P['space'] in {'uv', 'object', 'polar'}."""
    co = b.coord()
    if P['space'] == 'uv':
        vec = co['UV']
    elif P['space'] == 'polar':
        o = b.sep(co['Object'])
        ang = b.math('ARCTAN2', o[1], o[0])
        rad = b.vmath('LENGTH', b.xyz(o[0], o[1], 0), None, out=1)
        # swirl: angle bends with radius -> curved strokes around the centre
        sw = b.madd(rad, P.get('swirl', 30.0), ang)
        vec = b.xyz(b.math('SINE', sw), b.math('COSINE', sw), b.mul(o[2], 6.0))
    else:
        vec = co['Object']
    g = b.group(strokes_group(), Vector=vec, Scale=P['scale'], Rotation=P.get('rot', 0.0),
                Seed=P['seed'], Fine=P.get('fine', 0.35), Distortion=P.get('dist', 0.4))
    return g['Stroke']


# ------------------------------------------------------------------ materials
def glass_material(name, P):
    """Painterly thick glass: lit body + brushed highlights + tinted rims."""
    m = new_mat(name, blend=True)
    b = NB(m.node_tree)
    out = b.node('ShaderNodeOutputMaterial')
    L = b.light_value()
    S = b.light_value(rough=P.get('rough', 0.07))
    lw = b.node('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.42
    facing = lw.outputs['Facing']
    st = stroke_field(b, P['stroke'])
    stc = b.math('SUBTRACT', st, 0.5)
    reveal = reveal_mask(b, P['stroke']['seed'] + 11)

    dark, light, hi, edgec = P['dark'], P['light'], P['highlight'], P['edge']
    # --- painted
    spec_p = b.smooth(b.madd(stc, 0.55, S), P.get('spec_lo', 0.5), P.get('spec_hi', 0.54))
    edge_p = b.smooth(b.madd(stc, 0.3, facing), 0.5, 0.92)
    lit_p = b.smooth(b.madd(stc, 0.45, L), 0.3, 0.55)
    col_p = b.mixc(lit_p, b.rgb(dark, 'Glass Shadow'), b.rgb(light, 'Glass Light'))
    col_p = b.mixc(b.mul(edge_p, 0.85), col_p, b.rgb(edgec, 'Glass Edge'))
    col_p = b.mixc(spec_p, col_p, b.rgb(hi, 'Glass Highlight'))
    a_p = b.add(P.get('base_alpha', 0.04), b.mul(edge_p, P.get('edge_alpha', 0.5)), b.mul(spec_p, 0.95))
    # --- plain base material (before the painterly pass)
    spec_b = b.smooth(S, 0.35, 0.85)
    col_b = b.mixc(L, b.rgb((0.55, 0.57, 0.6, 1)), b.rgb((0.85, 0.87, 0.9, 1)))
    col_b = b.mixc(spec_b, col_b, (1, 1, 1, 1))
    a_b = b.add(0.05, b.mul(facing, 0.35), b.mul(spec_b, 0.6))
    col = b.mixc(reveal, col_b, col_p)
    alpha = b.mixf(reveal, a_b, a_p)
    if P.get('frost'):
        col, alpha = frost_layer(b, col, alpha, facing, P)
    alpha = b.math('MINIMUM', alpha, 1.0)
    em = b.node('ShaderNodeEmission')
    b.put(em.inputs['Color'], col)
    em.inputs['Strength'].default_value = 1.0
    tr = b.node('ShaderNodeBsdfTransparent')
    tr.inputs['Color'].default_value = P.get('transmit', (0.96, 0.96, 0.96, 1))
    mix = b.node('ShaderNodeMixShader')
    b.put(mix.inputs[0], alpha)
    b.links.new(tr.outputs[0], mix.inputs[1])
    b.links.new(em.outputs[0], mix.inputs[2])
    b.links.new(mix.outputs[0], out.inputs['Surface'])
    arrange(m.node_tree)
    return m


def frost_layer(b, col, alpha, facing, P):
    """Crystalline frost that creeps over facet edges and recedes (20 s loop)."""
    t = b.attr('dm_time')
    fx = b.attr('dm_fx', 'OBJECT')
    co = b.coord()['Object']
    vor = b.node('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE')
    b.put(vor.inputs['Vector'], co)
    vor.inputs['Scale'].default_value = 140.0
    vor.inputs['Randomness'].default_value = 1.0
    n = b.node('ShaderNodeTexNoise')
    b.put(n.inputs['Vector'], co)
    n.inputs['Scale'].default_value = 22.0
    n.inputs['Detail'].default_value = 4.0
    o = b.sep(co)
    # frost gathers low on the body and near silhouette edges
    low = b.smooth(o[2], 0.11, 0.02)
    grow = b.add(b.mul(n.outputs['Fac'], 0.9), b.mul(facing, 0.35), b.mul(low, 0.25))
    # threshold breathes with a 10 s period (2 cycles / 20 s) -> seamless loop
    phase = b.math('SINE', b.mul(t, math.tau / 10.0))
    th = b.math('SUBTRACT', 0.98, b.mul(fx, b.madd(phase, 0.1, 0.16)))
    fmask = b.smooth(grow, th, b.math('ADD', th, 0.05))
    crack = b.smooth(vor.outputs['Distance'], 0.07, 0.0)
    fcol = b.mixc(crack, b.rgb(P['frost_col'], 'Frost'), b.rgb(P['highlight']))
    col = b.mixc(b.mul(fmask, 0.85), col, fcol)
    alpha = b.math('MAXIMUM', alpha, b.mul(fmask, b.madd(crack, 0.25, 0.5)))
    return col, alpha


def liquid_material(name, P):
    m = new_mat(name, blend=True)
    b = NB(m.node_tree)
    out = b.node('ShaderNodeOutputMaterial')
    L = b.light_value()
    S = b.light_value(rough=0.1)
    lw = b.node('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.5
    facing = lw.outputs['Facing']
    co = b.coord()
    o = b.sep(co['Object'])
    nz = b.sep(co['Normal'])[2]
    top = b.smooth(nz, 0.75, 0.95)
    t = b.attr('dm_time')
    fx = b.attr('dm_fx', 'OBJECT')
    st = stroke_field(b, P['stroke'])
    stc = b.math('SUBTRACT', st, 0.5)
    reveal = reveal_mask(b, P['stroke']['seed'] + 23)
    zr = b.smooth(o[2], P['zmin'], P['zmax'])
    ang = b.math('ARCTAN2', o[1], o[0])
    rad = b.vmath('LENGTH', b.xyz(o[0], o[1], 0), None, out=1)

    val = b.add(b.mul(L, 0.55), b.mul(b.math('SUBTRACT', 1, facing), 0.22),
                b.mul(b.math('SUBTRACT', 1, zr), 0.14), -0.06)
    fxcol = None
    kind = P['fx']
    if kind == 'pulse':
        # warm heartbeat-like breathing, 2.5 s period (8 cycles / 20 s)
        pulse = b.math('SINE', b.mul(t, math.tau / 2.5))
        pulse = b.math('POWER', b.madd(pulse, 0.5, 0.5), 3.0)
        val = b.add(val, b.mul(b.mul(pulse, fx), 0.09))
    elif kind == 'flow':
        # two crossing helical currents rising (2 s and 2.5 s periods)
        def current(k, zf, per, w):
            ph = b.add(b.mul(ang, k), b.mul(o[2], zf), b.mul(t, -math.tau / per))
            s = b.madd(b.math('SINE', ph), 0.5, 0.5)
            s = b.madd(stc, 0.35, s)
            return b.smooth(s, 1.0 - w, 1.0 - w * 0.35)
        flow = b.math('MAXIMUM', current(2.0, 70.0, 2.0, 0.16), current(-3.0, 55.0, 2.5, 0.12))
        fxcol = (b.mul(flow, b.mul(fx, 0.85)), P['highlight'])
    elif kind == 'swirl':
        # slow vortex: color layers rotate with a 10 s period
        ph = b.add(b.mul(ang, 2.0), b.mul(rad, 90.0), b.mul(o[2], 40.0), b.mul(t, math.tau / 10.0))
        sw = b.math('SINE', ph)
        val = b.add(val, b.mul(b.mul(sw, fx), 0.09))
    elif kind == 'shimmer':
        ph = b.add(b.mul(o[2], 120.0), b.mul(t, -math.tau / 4.0), b.mul(stc, 3.0))
        sh = b.smooth(b.math('SINE', ph), 0.8, 1.0)
        fxcol = (b.mul(sh, b.mul(fx, 0.35)), P['highlight'])
    elif kind == 'nebula':
        # painterly vortex: polar coordinates twisted by radius, rotating 20 s / 10 s
        tw = b.add(ang, b.mul(rad, -70.0), b.mul(t, math.tau / 20.0))
        v1 = b.xyz(b.math('SINE', tw), b.math('COSINE', tw), b.mul(o[2], 14.0))
        nn = b.node('ShaderNodeTexNoise', noise_dimensions='4D')
        b.put(nn.inputs['Vector'], v1)
        nn.inputs['Scale'].default_value = 2.2
        nn.inputs['Detail'].default_value = 3.0
        b.put(nn.inputs['W'], b.math('SINE', b.mul(t, math.tau / 10.0)))
        neb = b.smooth(b.madd(stc, 0.25, nn.outputs['Fac']), 0.5, 0.68)
        fxcol = (b.mul(neb, b.mul(fx, 0.75)), P['accent'])
        val = b.add(val, b.mul(b.mul(neb, fx), 0.08))

    bands = b.group(bands_group(), Value=val, Stroke=st, Stroke_Amount=P.get('stroke_amt', 0.34),
                    Color_0=b.rgb(P['deep'], 'Deep'), Color_1=b.rgb(P['main'], 'Main'),
                    Color_2=b.rgb(P['light'], 'Light'),
                    Color_3=b.rgb(lerp_col(P['light'], P['highlight'], 0.3), 'Light 2'),
                    Step_1=P.get('steps', (0.3, 0.55, 0.86))[0], Step_2=P.get('steps', (0.3, 0.55, 0.86))[1],
                    Step_3=P.get('steps', (0.3, 0.55, 0.86))[2], Softness=P.get('soft', 0.035))
    col_p = bands['Color']
    if fxcol:
        col_p = b.mixc(fxcol[0], col_p, b.rgb(fxcol[1], 'FX'))
    # liquid surface (top cap): lighter, with brushed sheen
    sheen = b.smooth(b.madd(stc, 0.6, S), 0.45, 0.55)
    topcol = b.mixc(sheen, b.rgb(P['light']), b.rgb(P['highlight']))
    col_p = b.mixc(b.mul(top, 0.75), col_p, topcol)
    glint = b.smooth(b.madd(stc, 0.5, S), 0.52, 0.56)
    col_p = b.mixc(b.mul(glint, 0.9), col_p, b.rgb(P['highlight'], 'Glint'))
    col_b = b.mixc(b.smooth(val, 0.1, 0.9), b.rgb(P['deep']), b.rgb(P['light']))
    col = b.mixc(reveal, col_b, col_p)
    a_p = b.add(P.get('alpha', 0.6), b.mul(facing, 0.36))
    alpha = b.mixf(reveal, 0.9, a_p)
    alpha = b.math('MAXIMUM', alpha, top)
    em = b.node('ShaderNodeEmission')
    b.put(em.inputs['Color'], col)
    tr = b.node('ShaderNodeBsdfTransparent')
    tr.inputs['Color'].default_value = lerp_col(P['light'], (1, 1, 1, 1), 0.35)
    mix = b.node('ShaderNodeMixShader')
    b.put(mix.inputs[0], b.math('MINIMUM', alpha, 1.0))
    b.links.new(tr.outputs[0], mix.inputs[1])
    b.links.new(em.outputs[0], mix.inputs[2])
    b.links.new(mix.outputs[0], out.inputs['Surface'])
    arrange(m.node_tree)
    return m


def solid_paint_material(name, P):
    """Metal / cork / wood: opaque painterly surface lit by the scene."""
    m = new_mat(name)
    b = NB(m.node_tree)
    out = b.node('ShaderNodeOutputMaterial')
    L = b.light_value()
    st = stroke_field(b, P['stroke'])
    stc = b.math('SUBTRACT', st, 0.5)
    reveal = reveal_mask(b, P['stroke']['seed'] + 31)
    val = L
    co = b.coord()['Object']
    if P.get('fibres'):
        # cork: fine pores / fibres as small dark flecks (object space)
        v = b.node('ShaderNodeTexVoronoi')
        b.put(v.inputs['Vector'], co)
        v.inputs['Scale'].default_value = P['fibres']
        fl = b.smooth(v.outputs['Distance'], 0.0, 0.25)
        val = b.add(b.mul(val, 0.9), b.mul(fl, 0.12), -0.05)
    if P.get('oxid'):
        n = b.node('ShaderNodeTexNoise')
        b.put(n.inputs['Vector'], co)
        n.inputs['Scale'].default_value = 35.0
        n.inputs['Detail'].default_value = 3.0
        val = b.add(val, b.mul(b.smooth(n.outputs['Fac'], 0.55, 0.75), -P['oxid']))
    bands = b.group(bands_group(), Value=val, Stroke=st, Stroke_Amount=P.get('stroke_amt', 0.3),
                    Color_0=b.rgb(P['c0'], 'Shadow'), Color_1=b.rgb(P['c1'], 'Mid'),
                    Color_2=b.rgb(P['c2'], 'Light'), Color_3=b.rgb(P['c3'], 'Top Light'),
                    Step_1=P.get('steps', (0.22, 0.48, 0.8))[0], Step_2=P.get('steps', (0.22, 0.48, 0.8))[1],
                    Step_3=P.get('steps', (0.22, 0.48, 0.8))[2], Softness=P.get('soft', 0.04))
    col_p = bands['Color']
    if P.get('spec') is not None:
        S = b.light_value(rough=P.get('rough', 0.3))
        spec = b.smooth(b.madd(stc, 0.5, S), P['spec'], P['spec'] + 0.05)
        col_p = b.mixc(spec, col_p, b.rgb(P['hi'], 'Glint'))
        lw = b.node('ShaderNodeLayerWeight')
        lw.inputs['Blend'].default_value = 0.3
        rim = b.smooth(b.madd(stc, 0.3, lw.outputs['Fresnel']), 0.55, 0.75)
        col_p = b.mixc(b.mul(rim, 0.35), col_p, b.rgb(P['c2']))
    col_b = b.mixc(L, b.rgb(P['c0']), b.rgb(P['c2']))
    col = b.mixc(reveal, col_b, col_p)
    em = b.node('ShaderNodeEmission')
    b.put(em.inputs['Color'], col)
    b.links.new(em.outputs[0], out.inputs['Surface'])
    arrange(m.node_tree)
    return m


def fx_material(name, P):
    """Small magic elements: motes, bubbles, ice crystals, stars, current ribbons."""
    m = new_mat(name, blend=True)
    b = NB(m.node_tree)
    out = b.node('ShaderNodeOutputMaterial')
    lw = b.node('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.4
    kind = P['kind']
    if kind == 'ribbon':
        t = b.attr('dm_time')
        fx = b.attr('dm_fx', 'OBJECT')
        uv = b.sep(b.coord()['UV'])
        # u across the ribbon, v along it; dashes travel upward (period 2 s)
        across = b.smooth(b.math('ABSOLUTE', b.math('SUBTRACT', uv[0], 0.5)), 0.5, 0.15)
        n = b.node('ShaderNodeTexNoise')
        b.put(n.inputs['Vector'], b.xyz(b.mul(uv[0], 2.0), b.mul(uv[1], 14.0), 0))
        n.inputs['Scale'].default_value = 1.0
        ph = b.add(b.mul(uv[1], P.get('dash', 22.0)), b.mul(t, -math.tau / 2.0), b.mul(n.outputs['Fac'], 4.0))
        dash = b.smooth(b.math('SINE', ph), 0.1, 0.9)
        ends = b.mul(b.smooth(uv[1], 0.0, 0.12), b.smooth(uv[1], 1.0, 0.8))
        a = b.mul(b.mul(b.mul(across, dash), ends), b.mul(fx, P.get('alpha', 0.7)))
        col = b.mixc(across, b.rgb(P['c0']), b.rgb(P['c1']))
    else:
        L = b.light_value()
        facing = lw.outputs['Facing']
        if kind == 'bubble':
            rim = b.smooth(facing, 0.45, 0.85)
            S = b.light_value(rough=0.12)
            spec = b.smooth(S, 0.5, 0.56)
            col = b.mixc(spec, b.rgb(P['c0']), b.rgb(P['c1']))
            a = b.math('MAXIMUM', b.mul(rim, 0.7), spec)
        elif kind == 'crystal':
            col = b.mixc(b.smooth(L, 0.25, 0.6), b.rgb(P['c0']), b.rgb(P['c1']))
            a = b.add(0.55, b.mul(facing, 0.4))
        else:  # mote / star
            core = b.smooth(facing, 0.75, 0.15)
            col = b.mixc(core, b.rgb(P['c0']), b.rgb(P['c1']))
            a = b.mul(b.add(0.25, b.mul(core, 0.75)), P.get('alpha', 1.0))
    em = b.node('ShaderNodeEmission')
    b.put(em.inputs['Color'], col)
    em.inputs['Strength'].default_value = P.get('strength', 1.0)
    tr = b.node('ShaderNodeBsdfTransparent')
    mix = b.node('ShaderNodeMixShader')
    b.put(mix.inputs[0], b.math('MINIMUM', a, 1.0))
    b.links.new(tr.outputs[0], mix.inputs[1])
    b.links.new(em.outputs[0], mix.inputs[2])
    b.links.new(mix.outputs[0], out.inputs['Surface'])
    arrange(m.node_tree)
    return m


def backdrop_material(name):
    """Warm painted still-life backdrop (floor + wall), lit so it receives shadows."""
    m = new_mat(name)
    b = NB(m.node_tree)
    out = b.node('ShaderNodeOutputMaterial')
    L = b.light_value()
    co = b.coord()['Object']
    o = b.sep(co)
    st = b.group(strokes_group(), Vector=co, Scale=(9.0, 26.0, 7.0), Rotation=0.4, Seed=41.0,
                 Fine=0.45, Distortion=0.5)['Stroke']
    hgt = b.smooth(o[2], 0.0, 0.7)
    val = b.add(b.mul(L, 0.6), b.mul(b.math('SUBTRACT', 1, hgt), 0.22), -0.04)
    bands = b.group(bands_group(), Value=val, Stroke=st, Stroke_Amount=0.12,
                    Color_0=b.rgb(srgb('#3a302c')), Color_1=b.rgb(srgb('#5c4b42')),
                    Color_2=b.rgb(srgb('#7d6857')), Color_3=b.rgb(srgb('#9c8670')),
                    Step_1=0.16, Step_2=0.34, Step_3=0.6, Softness=0.12)
    col = bands['Color']
    em = b.node('ShaderNodeEmission')
    b.put(em.inputs['Color'], col)
    b.links.new(em.outputs[0], out.inputs['Surface'])
    arrange(m.node_tree)
    return m
