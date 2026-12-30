"""Visual effects (inside bpy): pillars, portals, glowing eyes, sparks, smoke, explosions. Seeded, keyframed."""
from __future__ import annotations

import math
import random

import bpy
from mathutils import Vector

from .rig import box, solid


def _glow_sphere(name, loc, radius, color, strength):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=loc, segments=24, ring_count=12)
    ob = bpy.context.object
    ob.name = name
    ob.data.materials.append(solid(name, color, emit=strength))
    return ob


def add_effect(sc, name: str, frames: int, anchor: Vector, seed: int = 0, cam=None):
    rnd = random.Random(f"{name}:{seed}")
    last = max(frames, 2)
    behind = anchor + Vector((0, 6, 0))
    if name == "fog":
        w = sc.world
        vol = next((n for n in w.node_tree.nodes if n.bl_idname == "ShaderNodeVolumePrincipled"), None)
        if vol is None:
            vol = w.node_tree.nodes.new("ShaderNodeVolumePrincipled")
            w.node_tree.links.new(vol.outputs[0], w.node_tree.nodes["World Output"].inputs["Volume"])
            vol.inputs["Density"].default_value = 0.0
        vol.inputs["Density"].default_value += 0.025
    elif name == "light_pillars":
        for i in range(4):
            col = rnd.choice(["#b86bff", "#ffb347", "#7ad7ff", "#d35bff"])
            bpy.ops.mesh.primitive_cylinder_add(radius=0.35, depth=40, location=behind + Vector((rnd.uniform(-9, 9), rnd.uniform(4, 14), 20)))
            bpy.context.object.data.materials.append(solid(f"pillar{i}", col, emit=12))
    elif name == "portal":
        bpy.ops.mesh.primitive_torus_add(major_radius=1.6, minor_radius=0.14, location=behind + Vector((0, -2, 2.2)), rotation=(math.pi / 2, 0, 0))
        ring = bpy.context.object
        ring.data.materials.append(solid("portal_ring", "#b46bff", emit=15))
        bpy.ops.mesh.primitive_circle_add(radius=1.55, fill_type="NGON", location=ring.location, rotation=(math.pi / 2, 0, 0))
        disc = bpy.context.object
        disc.data.materials.append(solid("portal_disc", "#3fd6ff", emit=5))
        for f in (1, last):
            ring.rotation_euler.y = (f / last) * math.pi
            ring.keyframe_insert("rotation_euler", frame=f)
    elif name == "glowing_eyes":
        for x in (-0.3, 0.3):
            box(f"eye{x}", (0.22, 0.05, 0.12), behind + Vector((x - 2.5, 0, 2.4)), (0, 0, 0), solid("eyeglow", "#ffdd55", emit=40), bevel=0.02)
    elif name == "sparks":
        for i in range(40):
            s = box(f"spark{i}", (0.05, 0.05, 0.05), anchor + Vector((rnd.uniform(-2, 2), rnd.uniform(-1, 2), rnd.uniform(1.5, 4))), (0, 0, 0),
                    solid("spark", "#ffcf6b", emit=30), bevel=0)
            s.keyframe_insert("location", frame=1)
            s.location += Vector((rnd.uniform(-0.6, 0.6), 0, -rnd.uniform(1, 3)))
            s.keyframe_insert("location", frame=last)
    elif name == "smoke":
        mat = bpy.data.materials.new("smoke")
        nt = mat.node_tree
        nt.nodes.remove(nt.nodes["Principled BSDF"])
        vol = nt.nodes.new("ShaderNodeVolumePrincipled")
        vol.inputs["Density"].default_value = 0.6
        vol.inputs["Color"].default_value = (0.3, 0.3, 0.32, 1)
        nt.links.new(vol.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
        for i in range(5):
            bpy.ops.mesh.primitive_ico_sphere_add(radius=rnd.uniform(0.8, 1.6), location=behind + Vector((rnd.uniform(-3, 3), rnd.uniform(-2, 2), rnd.uniform(0.5, 2.5))))
            puff = bpy.context.object
            puff.data.materials.append(mat)
            puff.keyframe_insert("location", frame=1)
            puff.location.z += 1.2
            puff.keyframe_insert("location", frame=last)
    elif name == "aura":  # pulsing energy rings round the subject, sparks rising off them
        for i, (z, r) in enumerate(((0.1, 0.95), (1.1, 0.8))):
            bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.06, location=anchor + Vector((0, 0, z)))
            ring = bpy.context.object
            ring.name = f"aura.ring{i}"
            ring.data.materials.append(solid("aura", "#38c8ff", emit=2.5))
            for f in range(1, last + 1, 4):
                k = 1 + 0.12 * math.sin(f * 0.8 + i)
                ring.scale = (k, k, 1)
                ring.keyframe_insert("scale", frame=f)
        for i in range(16):
            a = rnd.uniform(0, 2 * math.pi)
            s = box(f"aura.p{i}", (0.04, 0.04, 0.12), anchor + Vector((math.cos(a) * 0.8, math.sin(a) * 0.8, rnd.uniform(0, 1))),
                    (0, 0, 0), solid("aurap", "#8fe3ff", emit=3), bevel=0)
            s.keyframe_insert("location", frame=1)
            s.location.z += rnd.uniform(1.5, 2.5)
            s.keyframe_insert("location", frame=last)
    elif name == "energy_beam":  # a beam from the hands, out to the side of frame, growing in fast
        d = Vector((1, 0.15, 0)).normalized()  # across frame, never at the lens
        start = anchor + Vector((0.2, -0.65, 1.35))
        for part, r, col, em in (("core", 0.05, "#e8fbff", 4), ("glow", 0.14, "#38c8ff", 2.5)):
            bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=1.0, location=(0, 0, 0))
            beam = bpy.context.object
            beam.name = f"beam.{part}"
            beam.data.materials.append(solid(f"beam{part}", col, emit=em))
            beam.data.transform(__import__("mathutils").Matrix.Translation((0, 0, 0.5)))  # grow from the base
            beam.location = start
            beam.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
            for f, ln in ((1, 0.1), (max(2, last // 3), 12.0), (last, 12.0)):
                beam.scale = (1, 1, ln)
                beam.keyframe_insert("scale", frame=f)
        _glow_sphere("beam.flare", start, 0.18, "#bff0ff", 4)
    elif name == "explosion":
        core = _glow_sphere("blast", behind, 0.4, "#ff8a2a", 25)
        for f, s in ((1, 0.4), (max(2, last // 2), 3.0), (last, 3.6)):
            core.scale = (s, s, s)
            core.keyframe_insert("scale", frame=f)
        for i in range(18):
            d = box(f"debris{i}", (0.3, 0.3, 0.3), behind, (0, 0, 0), solid("debris", "#3a3530"), bevel=0.02)
            d.keyframe_insert("location", frame=1)
            d.location = behind + Vector((rnd.uniform(-6, 6), rnd.uniform(-4, 4), rnd.uniform(1, 6)))
            d.rotation_euler = (rnd.uniform(0, 6), rnd.uniform(0, 6), 0)
            d.keyframe_insert("location", frame=last)
            d.keyframe_insert("rotation_euler", frame=last)
        light = bpy.data.lights.new("blast_light", "POINT")
        light.color, light.energy = (1.0, 0.55, 0.2), 6000
        lo = bpy.data.objects.new("blast_light", light)
        sc.collection.objects.link(lo)
        lo.location = behind + Vector((0, -1, 2))
    elif name == "shake" and cam is not None:
        from .camera import add_shake
        add_shake(cam, frames, seed)
