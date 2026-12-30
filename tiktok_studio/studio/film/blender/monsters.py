"""Creatures (inside bpy): box-language bodies with emissive cracks and eyes."""
from __future__ import annotations

import math
import random

import bpy

from .rig import box, solid


def build_monster(spec: dict, seed: int = 0):
    rnd = random.Random(f"{spec['id']}:{seed}")
    root = bpy.data.objects.new(spec["id"], None)
    bpy.context.scene.collection.objects.link(root)
    root["kind"] = "monster"
    body = solid(f"mon{spec['color']}", spec.get("color", "#3a2a20"), rough=0.85)
    glow = solid(f"monglow{spec['glow']}", spec.get("glow", "#ffb020"), emit=8)  # higher burns to white under AgX
    kind = spec["kind"]
    if kind == "giant":
        box("m.legL", (1.4, 1.4, 4.0), (0, 0, 0), (-1.0, 0, 2.0), body, root)
        box("m.legR", (1.4, 1.4, 4.0), (0, 0, 0), (1.0, 0, 2.0), body, root)
        box("m.torso", (4.0, 2.2, 4.2), (0, 0, 0), (0, 0, 6.1), body, root)
        for x in (-2.7, 2.7):
            box(f"m.arm{x}", (1.3, 1.3, 4.6), (0, 0, 0), (x, 0, 5.4), body, root)
        box("m.head", (2.0, 1.9, 1.7), (0, 0, 0), (0, -0.1, 9.1), body, root)
        for x in (-0.8, 0.8):
            h = box(f"m.horn{x}", (0.35, 0.35, 1.2), (x, 0, 9.8), (0, 0, 0.6), body, root, bevel=0.1)
            h.rotation_euler.y = -0.4 * math.copysign(1, x)
        _cracks(root, glow, rnd, (-2, 2), (-1.12, -1.12), (2.5, 8.0), 9)
        _eyes(root, glow, 0.45, -1.06, 9.3, (0.4, 0.15))
    elif kind == "crawler":
        box("m.body", (2.0, 4.5, 1.2), (0, 0, 0), (0, 0, 1.4), body, root)
        box("m.head", (1.6, 1.4, 1.1), (0, 0, 0), (0, -2.8, 1.5), body, root)
        for i in range(4):
            for side in (-1, 1):
                leg = box(f"m.leg{i}{side}", (0.25, 0.25, 2.0), (side * 1.0, -1.5 + i * 1.1, 1.4), (side * 0.6, 0, -0.6), body, root, bevel=0.03)
                leg.rotation_euler.y = side * 0.9
        _cracks(root, glow, rnd, (-0.8, 0.8), (-2.27, -2.27), (1.0, 1.9), 3)
        _eyes(root, glow, 0.4, -3.52, 1.7, (0.25, 0.12))
    elif kind == "shadow":
        dark = solid("shadowbody", "#050507", rough=1.0)
        box("m.body", (1.0, 0.6, 5.0), (0, 0, 0), (0, 0, 2.5), dark, root, bevel=0.2)
        box("m.head", (0.8, 0.7, 0.9), (0, 0, 0), (0, 0, 5.4), dark, root, bevel=0.25)
        for x in (-0.7, 0.7):
            box(f"m.arm{x}", (0.25, 0.25, 3.6), (0, 0, 0), (x, 0, 3.0), dark, root, bevel=0.1)
        _eyes(root, glow, 0.2, -0.36, 5.5, (0.32, 0.16))
    elif kind == "eyes":
        _eyes(root, glow, 0.5, 0, 2.6, (0.4, 0.16))
    s = spec.get("scale", 1.0)
    root.scale = (s, s, s)
    return root


def _eyes(root, glow, spread, y, z, size):
    for x in (-spread, spread):
        box(f"m.eye{x}", (size[0], 0.06, size[1]), (0, 0, 0), (x, y, z), glow, root, bevel=0.02)
    light = bpy.data.lights.new("m.eyelight", "POINT")
    light.color, light.energy = (1.0, 0.7, 0.3), 150
    lo = bpy.data.objects.new("m.eyelight", light)
    bpy.context.scene.collection.objects.link(lo)
    lo.parent, lo.location = root, (0, y - 0.6, z)


def _cracks(root, glow, rnd, xr, yr, zr, n):
    for i in range(n):
        c = box(f"m.crack{i}", (rnd.uniform(0.6, 1.6), 0.05, 0.08), (rnd.uniform(*xr), rnd.uniform(*yr), rnd.uniform(*zr)),
                (0, 0, 0), glow, root, bevel=0)
        c.rotation_euler.y = rnd.uniform(-0.9, 0.9)
