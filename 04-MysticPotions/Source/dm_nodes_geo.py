# SPDX-License-Identifier: GPL-3.0-or-later
# Mystic Potions — Painterly 3D / gonutyun-sketch
"""Geometry-node groups for Mystic Potions (built through the Python API)."""
import math
import bpy
from dm_shade import NB, arrange, _iface


def _gn(name):
    ng = bpy.data.node_groups.new(name, 'GeometryNodeTree')
    try:
        ng.is_modifier = True
    except Exception:
        pass
    return ng


def liquid_cut_group():
    """DM_LiquidCut: intersects the closed liquid volume with a world-levelled cutter box.

    The cutter object's top face is the liquid surface. It is animated in world space
    (gravity + damped slosh), so the liquid surface stays level while the bottle tilts.
    """
    name = 'DM_LiquidCut'
    if name in bpy.data.node_groups:
        return bpy.data.node_groups[name]
    ng = _gn(name)
    _iface(ng, 'Geometry', 'INPUT', 'NodeSocketGeometry')
    _iface(ng, 'Cutter', 'INPUT', 'NodeSocketObject')
    _iface(ng, 'Material', 'INPUT', 'NodeSocketMaterial')
    _iface(ng, 'Geometry', 'OUTPUT', 'NodeSocketGeometry')
    b = NB(ng)
    gi = b.node('NodeGroupInput')
    go = b.node('NodeGroupOutput')
    oi = b.node('GeometryNodeObjectInfo', transform_space='RELATIVE')
    b.put(oi.inputs['Object'], gi.outputs['Cutter'])
    bo = b.node('GeometryNodeMeshBoolean', operation='INTERSECT')
    try:
        bo.solver = 'MANIFOLD'
    except Exception:
        bo.solver = 'EXACT'
    b.links.new(gi.outputs['Geometry'], bo.inputs['Mesh 2'])
    b.links.new(oi.outputs['Geometry'], bo.inputs['Mesh 2'])
    sm = b.node('GeometryNodeSetMaterial')
    b.links.new(bo.outputs[0], sm.inputs['Geometry'])
    b.put(sm.inputs['Material'], gi.outputs['Material'])
    b.links.new(sm.outputs[0], go.inputs[0])
    arrange(ng)
    return ng


def motes_group():
    """DM_Motes: animated instances (motes, bubbles, ice crystals, stars).

    Per-point attributes written by the build script:
      phase  0..1   individual offset
      rise   cycles per 20 s of the upward loop (0 = no rising)
      swirl  turns per 20 s around the bottle axis (signed)
      size   instance radius in metres
    Every motion is periodic in 20 s, so the clip loops seamlessly.
    """
    name = 'DM_Motes'
    if name in bpy.data.node_groups:
        return bpy.data.node_groups[name]
    ng = _gn(name)
    _iface(ng, 'Geometry', 'INPUT', 'NodeSocketGeometry')
    _iface(ng, 'Instance', 'INPUT', 'NodeSocketObject')
    _iface(ng, 'Drift', 'INPUT', 'NodeSocketFloat', 0.003)
    _iface(ng, 'Rise Height', 'INPUT', 'NodeSocketFloat', 0.0)
    _iface(ng, 'Spin', 'INPUT', 'NodeSocketFloat', 1.0)
    _iface(ng, 'FX', 'INPUT', 'NodeSocketFloat', 1.0, 0.0, 1.0)
    _iface(ng, 'Geometry', 'OUTPUT', 'NodeSocketGeometry')
    b = NB(ng)
    gi = b.node('NodeGroupInput')
    go = b.node('NodeGroupOutput')
    t = b.node('GeometryNodeInputSceneTime').outputs['Seconds']
    pos = b.node('GeometryNodeInputPosition').outputs[0]

    def attr(n):
        a = b.node('GeometryNodeInputNamedAttribute', data_type='FLOAT', label=n)
        a.inputs['Name'].default_value = n
        return a.outputs[0]

    phase, rise, swirl, size = attr('phase'), attr('rise'), attr('swirl'), attr('size')
    w = math.tau / 20.0
    ang = b.mul(b.mul(t, swirl), w)
    vr = b.node('ShaderNodeVectorRotate', rotation_type='Z_AXIS')
    b.put(vr.inputs['Vector'], pos)
    b.put(vr.inputs['Angle'], ang)

    def wave(per, k):
        ph = b.madd(t, 1.0 / per, b.mul(phase, k))
        return b.math('SINE', b.mul(ph, math.tau))
    drift = b.vmath('SCALE', b.xyz(wave(5.0, 1.0), wave(4.0, 1.7), wave(10.0, 2.3)), None)
    b.put(drift.node.inputs['Scale'], gi.outputs['Drift'])
    fr = b.math('FRACT', b.madd(b.mul(rise, t), 1.0 / 20.0, phase))
    rising = b.math('GREATER_THAN', rise, 0.001)
    zadd = b.mul(b.mul(fr, gi.outputs['Rise Height']), rising)
    env = b.math('POWER', b.math('SINE', b.mul(fr, math.pi)), 0.5)
    env = b.mixf(rising, 1.0, env)
    newpos = b.vmath('ADD', b.vmath('ADD', vr.outputs[0], drift), b.xyz(0, 0, zadd))
    sp = b.node('GeometryNodeSetPosition')
    b.links.new(gi.outputs['Geometry'], sp.inputs['Geometry'])
    b.put(sp.inputs['Position'], newpos)
    oi = b.node('GeometryNodeObjectInfo', transform_space='ORIGINAL')
    b.put(oi.inputs['Object'], gi.outputs['Instance'])
    iop = b.node('GeometryNodeInstanceOnPoints')
    b.links.new(sp.outputs[0], iop.inputs['Points'])
    b.links.new(oi.outputs['Geometry'], iop.inputs['Instance'])
    spin = b.mul(b.mul(t, gi.outputs['Spin']), w)
    eul = b.xyz(b.madd(phase, 7.0, spin), b.madd(phase, 3.0, spin), b.mul(phase, 5.0))
    e2r = b.node('FunctionNodeEulerToRotation')
    b.put(e2r.inputs[0], eul)
    b.links.new(e2r.outputs[0], iop.inputs['Rotation'])
    sc = b.mul(b.mul(size, env), gi.outputs['FX'])
    b.put(iop.inputs['Scale'], b.xyz(sc, sc, sc))
    b.links.new(iop.outputs[0], go.inputs[0])
    arrange(ng)
    return ng


def set_mod_input(mod, ng, name, value):
    ident = ng.interface.items_tree[name].identifier
    try:
        getattr(mod.properties.inputs, ident).value = value   # Blender 5.x
    except AttributeError:
        mod[ident] = value                              # Blender 4.x
    return ident


def mod_input_struct(mod, ng, name):
    """RNA struct holding a modifier input value (keyframe its 'value')."""
    return getattr(mod.properties.inputs, ng.interface.items_tree[name].identifier)
