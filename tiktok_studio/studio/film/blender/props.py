"""Props kit (inside bpy): box-language furniture, machines and buildings. Each returns its root object."""
from __future__ import annotations

import math
import random

import bpy
from mathutils import Vector

from .materials import material
from .rig import box, solid


def _root(name, loc, rot):
    r = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(r)
    r.location, r.rotation_euler = loc, (0, 0, rot)
    r["kind"] = "prop"
    return r


def _point_light(name, parent, loc, rgb, energy, radius=0.2):
    d = bpy.data.lights.new(name, "POINT")
    d.color, d.energy, d.shadow_soft_size = rgb, energy, radius
    o = bpy.data.objects.new(name, d)
    bpy.context.scene.collection.objects.link(o)
    o.parent, o.location = parent, loc
    return o


def bed(name, loc, rot=0.0, color="#3d5a9e"):
    r = _root(name, loc, rot)
    wood = material("wood", "#6a4a32")
    box(f"{name}.frame", (2.2, 3.4, 0.45), (0, 0, 0), (0, 0, 0.22), wood, r)
    box(f"{name}.head", (2.2, 0.2, 1.3), (0, 0, 0), (0, 1.7, 0.65), wood, r)
    box(f"{name}.mattress", (2.0, 3.1, 0.35), (0, 0, 0), (0, 0.05, 0.6), material("fabric", "#e8e4dc"), r, bevel=0.1)
    box(f"{name}.blanket", (2.1, 2.0, 0.2), (0, 0, 0), (0, -0.55, 0.8), material("fabric", color), r, bevel=0.08)
    box(f"{name}.pillow", (1.2, 0.6, 0.22), (0, 0, 0), (0, 1.2, 0.86), material("fabric", "#f4f1ea"), r, bevel=0.1)
    return r


def lamp(name, loc, rot=0.0, on=True):
    r = _root(name, loc, rot)
    box(f"{name}.table", (0.8, 0.8, 0.8), (0, 0, 0), (0, 0, 0.4), material("wood", "#5b3d28"), r)
    box(f"{name}.base", (0.15, 0.15, 0.4), (0, 0, 0), (0, 0, 1.0), solid("lampbase", "#2a2a2a"), r)
    box(f"{name}.shade", (0.6, 0.6, 0.45), (0, 0, 0), (0, 0, 1.35), solid("shade", "#fff1d0", emit=6 if on else 0), r, bevel=0.06)
    if on:
        _point_light(f"{name}.light", r, (0, 0, 1.35), (1.0, 0.8, 0.55), 120)
    return r


def desk(name, loc, rot=0.0):
    r = _root(name, loc, rot)
    w = material("wood", "#7a5a3e")
    box(f"{name}.top", (2.0, 1.0, 0.1), (0, 0, 0), (0, 0, 1.0), w, r)
    for x in (-0.9, 0.9):
        box(f"{name}.leg{x}", (0.1, 0.9, 1.0), (0, 0, 0), (x, 0, 0.5), w, r, bevel=0.01)
    box(f"{name}.monitor", (0.9, 0.08, 0.6), (0, 0, 0), (0, 0.25, 1.4), solid("monitor", "#9fd3ff", emit=3), r, bevel=0.02)
    return r


def console(name, loc, rot=0.0, seed=0):
    r = _root(name, loc, rot)
    rnd = random.Random(seed)
    box(f"{name}.body", (2.4, 1.0, 1.0), (0, 0, 0), (0, 0, 0.5), material("metal", "#8c9096"), r)
    top = box(f"{name}.panel", (2.4, 0.9, 0.12), (0, 0, 0), (0, -0.1, 1.05), material("metal", "#5c6066"), r)
    top.rotation_euler.x = -0.35
    cols = ["#ff4a3a", "#ffd23a", "#3aff7a", "#3ab4ff", "#ffffff"]
    for i in range(12):
        c = rnd.choice(cols)
        box(f"{name}.btn{i}", (0.16, 0.16, 0.06), (0, 0, 0), (-0.95 + (i % 6) * 0.38, -0.25 + (i // 6) * 0.3, 1.13 + (i // 6) * 0.1),
            solid(f"btn{c}", c, emit=6), r, bevel=0.03)
    return r


def pipes(name, loc, rot=0.0, length=12.0):
    r = _root(name, loc, rot)
    m = material("metal", "#7a6a58")
    for i, z in enumerate((2.6, 2.95, 3.3)):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.12, depth=length, location=(0, 0, z), rotation=(math.pi / 2, 0, 0))
        p = bpy.context.object
        p.name, p.parent = f"{name}.pipe{i}", r
        p.data.materials.append(m)
    return r


def lockers(name, loc, rot=0.0, n=5):
    r = _root(name, loc, rot)
    for i in range(n):
        box(f"{name}.l{i}", (0.7, 0.6, 2.2), (0, 0, 0), ((i - (n - 1) / 2) * 0.74, 0, 1.1), material("metal", "#5b6f86"), r, bevel=0.02)
    return r


def cabinet(name, loc, rot=0.0):
    r = _root(name, loc, rot)
    box(f"{name}.body", (1.6, 0.6, 2.0), (0, 0, 0), (0, 0, 1.0), material("wood", "#5e3f2a"), r)
    return r


def window(name, loc, rot=0.0, night=True):
    r = _root(name, loc, rot)
    box(f"{name}.frame", (1.8, 0.15, 1.5), (0, 0, 0), (0, 0, 0), solid("wframe", "#e8e2d6"), r, bevel=0.02)
    box(f"{name}.glass", (1.6, 0.17, 1.3), (0, 0, 0), (0, 0, 0), solid("glass_night" if night else "glass_day", "#1a2a55" if night else "#bfe3ff", emit=1.5), r, bevel=0)
    return r


def door(name, loc, rot=0.0):
    r = _root(name, loc, rot)
    box(f"{name}.frame", (1.4, 0.2, 2.6), (0, 0, 0), (0, 0, 1.3), solid("dframe", "#e8e2d6"), r, bevel=0.02)
    box(f"{name}.door", (1.2, 0.22, 2.45), (0, 0, 0), (0, 0, 1.25), material("wood", "#6a4630"), r, bevel=0.02)
    box(f"{name}.knob", (0.1, 0.12, 0.1), (0, 0, 0), (0.45, -0.14, 1.2), solid("knob", "#d9b45a"), r, bevel=0.03)
    return r


def streetlight(name, loc, rot=0.0):
    r = _root(name, loc, rot)
    m = solid("pole", "#2b2f35")
    box(f"{name}.pole", (0.18, 0.18, 5.0), (0, 0, 0), (0, 0, 2.5), m, r, bevel=0.02)
    box(f"{name}.arm", (0.12, 1.2, 0.12), (0, 0, 0), (0, -0.55, 5.0), m, r, bevel=0.02)
    box(f"{name}.lamp", (0.5, 0.6, 0.18), (0, 0, 0), (0, -1.1, 4.9), solid("streetlamp", "#ffe2a0", emit=12), r, bevel=0.04)
    _point_light(f"{name}.light", r, (0, -1.1, 4.6), (1.0, 0.82, 0.55), 900, 0.5)
    return r


def house(name, loc, rot=0.0, seed=0, night=True):
    rnd = random.Random(seed)
    r = _root(name, loc, rot)
    w, d, h = rnd.uniform(5, 7), rnd.uniform(5, 7), rnd.uniform(3.2, 4.2)
    wall = rnd.choice(["#c9b9a3", "#a9b8c4", "#c4a38a", "#9aa88f", "#d8d2c4"])
    box(f"{name}.body", (w, d, h), (0, 0, 0), (0, 0, h / 2), material("concrete", wall), r)
    roof = box(f"{name}.roof", (w + 0.6, d * 0.75, 0.4), (0, 0, 0), (0, 0, 0), solid("roof", rnd.choice(["#5a3a32", "#3b3f4a", "#6b4a3a"])), r)
    roof.location = (0, 0, h + 0.9)
    roof.rotation_euler.x = 0.35
    roof2 = box(f"{name}.roof2", (w + 0.6, d * 0.75, 0.4), (0, 0, 0), (0, 0, 0), roof.data.materials[0], r)
    roof2.location = (0, 0, h + 0.9)
    roof2.rotation_euler.x = -0.35
    lit = solid("houselit", "#ffcf7a", emit=5) if night else solid("housewin", "#9cc8e8")
    for i, x in enumerate((-w / 4, w / 4)):
        box(f"{name}.win{i}", (1.0, 0.1, 0.9), (0, 0, 0), (x, -d / 2 - 0.02, h * 0.6), lit if rnd.random() < 0.7 else solid("dark", "#1b2233"), r, bevel=0)
    box(f"{name}.door", (0.9, 0.1, 1.9), (0, 0, 0), (0, -d / 2 - 0.02, 0.95), material("wood", "#5a3d2a"), r, bevel=0)
    return r


def tower_block(name, loc, rot=0.0, floors=6, seed=0, night=True):
    rnd = random.Random(seed)
    r = _root(name, loc, rot)
    h = floors * 2.8
    box(f"{name}.body", (8, 7, h), (0, 0, 0), (0, 0, h / 2), material("brick", "#9a4a36"), r, bevel=0.02)
    box(f"{name}.cap", (8.3, 7.3, 0.3), (0, 0, 0), (0, 0, h + 0.15), solid("capstone", "#d8d2c4"), r, bevel=0.02)
    for f in range(floors):
        for c in range(4):
            lit = night and rnd.random() < 0.45
            box(f"{name}.w{f}_{c}", (1.0, 0.1, 1.3), (0, 0, 0), (-2.7 + c * 1.8, -3.52, 1.5 + f * 2.8),
                solid("twlit" if lit else "twdark", "#ffd58a" if lit else ("#1c2433" if night else "#8fb4d0"), emit=4 if lit else 0), r, bevel=0)
    return r


def silo_ring(name, loc, rot=0.0, radius=7.0):
    r = _root(name, loc, rot)
    bpy.ops.mesh.primitive_torus_add(major_radius=radius, minor_radius=0.25, location=(0, 0, 0))
    t = bpy.context.object
    t.name, t.parent = f"{name}.rail", r
    t.data.materials.append(material("metal", "#9aa0a6"))
    # walkway round the wall, not a solid disk: a full deck hides the floor and blocks lights above the actors
    bpy.ops.mesh.primitive_torus_add(major_radius=radius - 0.6, minor_radius=0.6, location=(0, 0, -1.0))
    deck = bpy.context.object
    deck.scale.z = 0.25
    deck.name, deck.parent = f"{name}.deck", r
    deck.data.materials.append(material("metal", "#6f6a62"))
    for i in range(8):
        a = i * math.pi / 4
        box(f"{name}.light{i}", (0.3, 0.3, 0.15), (radius * math.cos(a), radius * math.sin(a), -0.8), (0, 0, 0), solid("silolamp", "#ff5a3a", emit=10), r, bevel=0.03)
    return r


def crate(name, loc, rot=0.0):
    r = _root(name, loc, rot)
    box(f"{name}.box", (1.1, 1.1, 1.1), (0, 0, 0), (0, 0, 0.55), material("wood", "#8a6a3e"), r, bevel=0.04)
    return r


def tank(name, loc, rot=0.0, color="#3affc0"):
    r = _root(name, loc, rot)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.8, depth=2.6, location=(0, 0, 1.6))
    c = bpy.context.object
    c.name, c.parent = f"{name}.liquid", r
    c.data.materials.append(solid(f"tank{color}", color, emit=3))
    box(f"{name}.cap", (1.9, 1.9, 0.3), (0, 0, 0), (0, 0, 3.05), material("metal", "#8c9096"), r)
    box(f"{name}.foot", (1.9, 1.9, 0.3), (0, 0, 0), (0, 0, 0.15), material("metal", "#8c9096"), r)
    return r


def tree(name, loc, rot=0.0, seed=0):
    r = _root(name, loc, rot)
    box(f"{name}.trunk", (0.35, 0.35, 2.4), (0, 0, 0), (0, 0, 1.2), material("wood", "#6b4a32"), r, bevel=0.1)
    leaf = solid("leaf", ("#5f8f45", "#6e9c4c", "#4f7f3e")[seed % 3])
    for i, (x, y, z, s) in enumerate(((0, 0, 3.0, 2.2), (0.7, 0.2, 2.6, 1.5), (-0.6, -0.3, 2.7, 1.6), (0.1, -0.1, 3.8, 1.5))):
        box(f"{name}.leaf{i}", (s, s, s * 0.9), (0, 0, 0), (x, y, z), leaf, r, bevel=s * 0.45)
    return r


def cloud(name, loc, rot=0.0, night=False, seed=0):
    r = _root(name, loc, rot)
    m = solid("cloud", "#3b4566" if night else "#fbf4ea")
    for i, (x, z, s) in enumerate(((0, 0, 7), (-5, -1, 5), (5, -1.2, 5.5), (2, 2, 5))):
        b = box(f"{name}.puff{i}", (s * 1.3, s * 0.8, s * 0.8), (0, 0, 0), (x, 0, z), m, r, bevel=s * 0.38)
        b.visible_shadow = False
    return r


def moon(name, loc, rot=0.0):
    r = _root(name, loc, rot)
    box(f"{name}.disc", (6, 1, 6), (0, 0, 0), (0, 0, 0), solid("moon", "#f3ecd0", emit=3), r, bevel=2.95)
    return r


def laptop_desk(name, loc, rot=0.0):
    """Low desk with an open laptop whose screen faces the character behind it (the camera sees the lid)."""
    r = _root(name, loc, rot)
    w = material("wood", "#8a6446")
    box(f"{name}.top", (1.4, 0.7, 0.08), (0, 0, 0), (0, 0, 0.85), w, r, bevel=0.02)
    for x in (-0.62, 0.62):
        box(f"{name}.leg{x}", (0.08, 0.6, 0.85), (0, 0, 0), (x, 0, 0.42), w, r, bevel=0.01)
    box(f"{name}.base", (0.6, 0.4, 0.03), (0, 0, 0), (0, 0.05, 0.905), solid("laptop", "#c9ccd2"), r, bevel=0.01)
    lid = box(f"{name}.lid", (0.6, 0.03, 0.4), (0, -0.14, 0.92), (0, 0, 0.2), solid("laptop", "#c9ccd2"), r, bevel=0.01)
    lid.rotation_euler.x = -0.25
    return r


PROPS = {"bed": bed, "lamp": lamp, "desk": desk, "console": console, "pipes": pipes, "lockers": lockers,
         "cabinet": cabinet, "window": window, "door": door, "streetlight": streetlight, "house": house,
         "tower_block": tower_block, "tree": tree, "cloud": cloud, "moon": moon, "laptop_desk": laptop_desk, "silo_ring": silo_ring, "crate": crate, "tank": tank}


def build_prop(name: str, loc, rot: float = 0.0, **kw):
    fn = PROPS.get(name.split(":")[0])
    if fn is None:
        return None
    return fn(name, Vector(loc), rot, **{k: v for k, v in kw.items() if k in fn.__code__.co_varnames})
