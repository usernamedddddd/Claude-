"""Set kit (inside bpy): every set leaves an open floor at the origin where actors stand; front (-Y) is open."""
from __future__ import annotations

import math
import random

import bpy

from . import props as P
from .materials import material
from .rig import box, solid


def _pal(film_set, i, default):
    pal = film_set.get("palette") or []
    return pal[i] if i < len(pal) else default


def _shell(ob):
    """Walls and ceilings cast no shadow: subject-aimed lights often sit outside them and would be blocked."""
    ob.visible_shadow = False
    return ob


def _room(name, w, d, h, floor_mat, wall_mat, ceiling=False, ceil_mat=None):
    box(f"{name}.floor", (w, d + 8, 0.2), (0, 0, 0), (0, 2, -0.1), floor_mat, bevel=0)
    _shell(box(f"{name}.back", (w, 0.3, h), (0, 0, 0), (0, d / 2, h / 2), wall_mat, bevel=0))
    _shell(box(f"{name}.left", (0.3, d, h), (0, 0, 0), (-w / 2, 0, h / 2), wall_mat, bevel=0))
    _shell(box(f"{name}.right", (0.3, d, h), (0, 0, 0), (w / 2, 0, h / 2), wall_mat, bevel=0))
    box(f"{name}.skirting", (w, 0.1, 0.25), (0, 0, 0), (0, d / 2 - 0.2, 0.12), solid("skirt", "#e6dfd2"), bevel=0)
    if ceiling:
        _shell(box(f"{name}.ceiling", (w, d, 0.2), (0, 0, 0), (0, 0, h + 0.1), ceil_mat or wall_mat, bevel=0))


def _ceiling_lights(name, xs, ys, z, color="#f4f7ff"):
    for i, (x, y) in enumerate((x, y) for x in xs for y in ys):
        box(f"{name}.cl{i}", (1.2, 0.4, 0.06), (x, y, z), (0, 0, 0), solid("ceillamp", color, emit=10), bevel=0)


def bedroom(fs, rnd):
    w, d, h = 9, 8, 3.6
    _room("bedroom", w, d, h, material("wood", _pal(fs, 1, "#8a6242")), material("plain", _pal(fs, 0, "#5f6f86")), ceiling=True,
          ceil_mat=material("plain", "#e8e2d6"))
    P.bed("bed", (-2.2, 2.0, 0), 0, color=_pal(fs, 2, "#3d5a9e"))
    P.lamp("lamp", (-4.0, 3.3, 0))
    P.window("window", (1.8, d / 2 - 0.2, 1.9))
    P.door("door", (w / 2 - 0.15, 0.5, 0), math.pi / 2)
    P.cabinet("cabinet", (3.4, 3.4, 0))
    box("rug", (3.0, 2.2, 0.03), (0.6, -0.6, 0.01), (0, 0, 0), material("fabric", "#7a3b3b"), bevel=0)
    P.shelf("bedroom.shelf", (-4.25, -0.5, 0), math.pi / 2, seed=rnd.randrange(99))
    P.frame("bedroom.frame0", (-2.2, d / 2 - 0.2, 2.6), seed=rnd.randrange(99), size=(1.3, 0.8))
    P.frame("bedroom.frame1", (0.0, d / 2 - 0.2, 2.3), seed=rnd.randrange(99), size=(0.6, 0.8))
    P.clock("bedroom.clock", (3.4, d / 2 - 0.2, 2.8))
    P.plant("bedroom.plant", (-0.5, 3.3, 0), seed=rnd.randrange(9))


def apartment(fs, rnd):
    w, d, h = 11, 9, 3.4
    _room("apt", w, d, h, material("wood", _pal(fs, 1, "#9a7652")), material("plain", _pal(fs, 0, "#c8bfae")), ceiling=True,
          ceil_mat=material("plain", "#eee8dc"))
    couch = material("fabric", _pal(fs, 2, "#4f6b5a"))
    box("couch.seat", (3.2, 1.2, 0.6), (-1.5, 3.2, 0.3), (0, 0, 0), couch, bevel=0.1)
    box("couch.back", (3.2, 0.4, 1.0), (-1.5, 3.9, 0.8), (0, 0, 0), couch, bevel=0.1)
    box("tv", (2.2, 0.15, 1.3), (3.5, 4.2, 1.6), (0, 0, 0), solid("tv", "#2a4a7a", emit=2), bevel=0.03)
    box("counter", (0.9, 3.5, 1.0), (4.8, 0.5, 0.5), (0, 0, 0), material("wood", "#e0d8c8"), bevel=0.03)
    P.window("window", (-3.5, d / 2 - 0.2, 1.9))
    P.door("door", (-w / 2 + 0.15, -1.0, 0), -math.pi / 2)
    P.lamp("lamp", (-3.8, 3.6, 0))
    P.fridge("apt.fridge", (4.9, 3.0, 0), -math.pi / 2)
    P.shelf("apt.shelf", (-5.15, 1.5, 0), math.pi / 2, seed=rnd.randrange(99))
    P.coffee_table("apt.table", (-1.5, 1.6, 0))
    P.plant("apt.plant", (0.8, 3.9, 0), seed=rnd.randrange(9))
    P.frame("apt.frame0", (-1.5, d / 2 - 0.2, 2.4), seed=rnd.randrange(99), size=(1.4, 0.9))
    P.frame("apt.frame1", (1.2, d / 2 - 0.2, 2.2), seed=rnd.randrange(99), size=(0.6, 0.8))
    P.clock("apt.clock", (-3.5, d / 2 - 0.2, 3.0))


def corridor(fs, rnd):
    w, d, h = 4.5, 34, 3.2
    m = material("concrete", _pal(fs, 0, "#8a8f94"))
    box("cor.floor", (w, d + 10, 0.2), (0, 0, 0), (0, d / 2 - 4, -0.1), material("tile", _pal(fs, 1, "#6b6f73")), bevel=0)
    for x, n in ((-w / 2, "l"), (w / 2, "r")):
        _shell(box(f"cor.wall{n}", (0.3, d, h), (0, 0, 0), (x, d / 2 - 4, h / 2), m, bevel=0))
    _shell(box("cor.end", (w, 0.3, h), (0, 0, 0), (0, d - 4, h / 2), m, bevel=0))
    _shell(box("cor.ceiling", (w, d, 0.2), (0, 0, 0), (0, d / 2 - 4, h + 0.1), m, bevel=0))
    _ceiling_lights("cor", [0], [y for y in range(0, int(d) - 4, 4)], h - 0.02)
    P.pipes("cor.pipesL", (-w / 2 + 0.3, d / 2 - 4, -0.4), 0, length=d)
    P.pipes("cor.pipesR", (w / 2 - 0.3, d / 2 - 4, -0.4), 0, length=d)
    for i, y in enumerate(range(4, int(d) - 6, 7)):
        P.door(f"cor.door{i}", ((-1) ** i * (w / 2 - 0.15), y, 0), (-1) ** i * -math.pi / 2)
    P.exit_sign("cor.exit", (0, d - 4.2, 2.75))
    for i, (x, y) in enumerate(((w / 2 - 0.2, 1.0), (-w / 2 + 0.2, 14.0))):
        P.extinguisher(f"cor.extinguisher{i}", (x, y, 0.9))
    P.bench("cor.bench", (-w / 2 + 0.45, 2.5, 0), math.pi / 2)
    for i, (x, y, rot) in enumerate(((-w / 2 + 0.2, 6.5, math.pi / 2), (w / 2 - 0.2, 8.0, -math.pi / 2))):
        P.frame(f"cor.board{i}", (x, y, 1.7), rot, seed=rnd.randrange(99), size=(1.2, 0.9))


def lab(fs, rnd):
    w, d, h = 13, 11, 4.0
    _room("lab", w, d, h, material("tile", _pal(fs, 1, "#d9dde0")), material("plain", _pal(fs, 0, "#e9ecef")), ceiling=False)
    P.console("lab.console", (-3.5, 3.6, 0), 0, seed=rnd.random())
    P.desk("lab.desk", (3.6, 2.8, 0))
    P.tank("lab.tank1", (-5.2, 1.0, 0), 0, color=_pal(fs, 2, "#3affc0"))
    P.tank("lab.tank2", (5.4, 0.0, 0), 0, color="#5ab4ff")
    P.pipes("lab.pipes", (0, d / 2 - 0.4, 0), math.pi / 2, length=w)
    _ceiling_lights("lab", [-3, 0, 3], [-2, 2], h)
    P.bed("lab.cot", (0.3, 3.4, 0), 0, color="#bcd7e8")
    P.iv_stand("lab.iv", (1.9, 3.9, 0))
    P.whiteboard("lab.board", (-3.4, d / 2 - 0.2, 1.75))  # below the pipe run
    P.clock("lab.clock", (0.3, d / 2 - 0.2, 2.0))
    P.shelf("lab.shelf", (-w / 2 + 0.25, -2.0, 0), math.pi / 2, seed=rnd.randrange(99))


def control_room(fs, rnd):
    w, d, h = 12, 10, 3.8
    _room("ctrl", w, d, h, material("metal", _pal(fs, 1, "#3a3f46")), material("metal", _pal(fs, 0, "#4a5058")))
    box("ctrl.screen", (7.0, 0.15, 2.6), (0, d / 2 - 0.25, 2.2), (0, 0, 0), solid("bigscreen", _pal(fs, 2, "#ff5a3a"), emit=4), bevel=0.02)
    for i, x in enumerate((-3.0, 0.0, 3.0)):
        P.console(f"ctrl.console{i}", (x, 2.6, 0), 0, seed=i + rnd.random())
    for i in range(6):
        box(f"ctrl.gauge{i}", (0.5, 0.08, 0.5), (-5.6 + i * 0.7 if i < 3 else 3.9 + (i - 3) * 0.7, d / 2 - 0.25, 3.3), (0, 0, 0),
            solid("gauge", "#f2f2e8", emit=1), bevel=0.15)


def silo(fs, rnd):
    r = 8.0
    bpy.ops.mesh.primitive_cylinder_add(radius=r + 0.6, depth=40, location=(0, 0, 14), vertices=48)
    wall = bpy.context.object
    wall.name = "silo.wall"
    _shell(wall)
    wm = material("concrete", _pal(fs, 0, "#7d7a74")).copy()
    wm.use_backface_culling = True  # normals point inward: a camera outside sees through the near wall
    wall.data.materials.append(wm)
    for poly in wall.data.polygons:
        poly.flip()
    for i, z in enumerate((0.0, 6.0, 12.0, 18.0, 24.0)):
        P.silo_ring(f"silo.ring{i}", (0, 0, z), 0, radius=r - 0.4)
    box("silo.floor", (6, 6, 0.3), (0, 0, -0.15), (0, 0, 0), material("metal", "#5a5650"), bevel=0)
    box("silo.ladder", (0.6, 0.15, 30), (0, r - 0.5, 15), (0, 0, 0), material("metal", "#b0a070"), bevel=0)
    bpy.ops.mesh.primitive_cylinder_add(radius=1.6, depth=0.4, location=(0, 0, 0.2))
    hatch = bpy.context.object
    hatch.name = "silo.hatch"
    hatch.data.materials.append(solid("hatchglow", "#fff3d0", emit=6))


def _ground(name, color, kind="ground", size=400):
    box(name, (size, size, 0.2), (0, 0, -0.1), (0, 0, 0), material(kind, color), bevel=0)


def street(fs, rnd, night=False):
    _ground("street.ground", _pal(fs, 1, "#5f7d4a"))
    box("street.road", (8, 200, 0.05), (0, 20, 0.02), (0, 0, 0), material("asphalt", "#3a3a3e"), bevel=0)
    for x in (-5.5, 5.5):
        box(f"street.walk{x}", (3, 200, 0.18), (x, 20, 0.09), (0, 0, 0), material("tile", "#b8b2a8"), bevel=0)
    for i in range(6):
        for side in (-1, 1):
            P.house(f"street.house{i}{side}", (side * 13, -6 + i * 9, 0), 0 if side < 0 else math.pi, seed=i * 2 + (side > 0), night=night)
    for i in range(4):
        P.streetlight(f"street.light{i}", (-4.2 if i % 2 else 4.2, -4 + i * 10, 0), math.pi / 2 if i % 2 else -math.pi / 2)
    P.tower_block("street.tower", (-12, 52, 0), 0, floors=7, seed=3, night=night)
    for i in range(6):
        for side in (-1, 1):
            P.tree(f"tree{i}{side}", (side * 7.6, 1 + i * 9, 0), seed=i + (side > 0))
    for i in range(7):
        P.cloud(f"cloud{i}", (rnd.uniform(-70, 70), rnd.uniform(90, 170), rnd.uniform(28, 45)), night=night, seed=i)
    if night:
        P.moon("moon", (-35, 160, 48))
    for i, (x, y, rot) in enumerate(((-2.6, 6, 0), (2.6, 20, math.pi), (-2.6, 31, 0))):
        P.car(f"street.car{i}", (x, y, 0), rot, seed=i + rnd.randrange(9))
    P.hydrant("street.hydrant", (5.0, 3.5, 0.18))
    P.bench("street.bench", (6.6, 14.0, 0.18), -math.pi / 2)
    for i in range(4):
        for side in (-1, 1):
            k = i * 2 + (side > 0)
            hy = -6 + i * 9
            P.fence(f"street.fence{k}", (side * 9.0, hy, 0), math.pi / 2, length=6.0)
            P.mailbox(f"street.mailbox{k}", (side * 8.9, hy - 3.7, 0), math.pi / 2 * side)
            P.bush(f"street.bush{k}", (side * 10.6, hy + 4.5, 0), seed=k)


def town_night(fs, rnd):
    street(fs, rnd, night=True)
    for i in range(30):
        x, y = rnd.uniform(-70, 70), rnd.uniform(30, 120)
        if abs(x) < 8:
            continue
        P.house(f"town.h{i}", (x, y, 0), rnd.uniform(0, 6.28), seed=100 + i, night=True)


def plain(fs, rnd):
    _ground("plain.ground", _pal(fs, 1, "#c9a878"), "plain", size=600)
    for i in range(5):
        P.mountain(f"plain.mountain{i}", (-160 + i * 80 + rnd.uniform(-20, 20), rnd.uniform(220, 280), 0), seed=i)
    for i in range(10):
        a, dist = rnd.uniform(0.5, 2.6), rnd.uniform(7, 30)
        P.bush(f"plain.bush{i}", (math.cos(a) * dist, math.sin(a) * dist, 0), seed=i)
    for i in range(14):
        a, dist = rnd.uniform(0.4, 2.7), rnd.uniform(25, 120)
        s = rnd.uniform(1.5, 6)
        box(f"plain.rock{i}", (s * 1.4, s, s * 0.8), (math.cos(a) * dist, math.sin(a) * dist, s * 0.3), (0, 0, 0),
            material("concrete", "#8a7660"), bevel=0.3)


SETS = {"bedroom": bedroom, "apartment": apartment, "corridor": corridor, "lab": lab, "control_room": control_room,
        "silo": silo, "street": street, "town_night": town_night, "plain": plain}


def build_set(film_set: dict, seed: int) -> dict:
    """Builds the set and the script's extra props; returns {prop name: root} for camera subjects."""
    rnd = random.Random(f"{film_set['id']}:{seed}")
    SETS[film_set["kind"]](film_set, rnd)
    named = {}
    for i, name in enumerate(film_set.get("props") or []):
        obj = P.build_prop(name, (2.5 + (i % 3) * 1.6, 1.5 + (i // 3) * 1.6, 0), 0)
        if obj is not None:
            named[name] = obj
    return named
