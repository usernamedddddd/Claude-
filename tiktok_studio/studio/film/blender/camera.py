"""Auto-framed cinematic camera (inside bpy): shot type picks distance/height/lens, move keyframes the rig."""
from __future__ import annotations

import math
import random

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from . import toon

# type: (distance, camera height as fraction of subject height H or absolute, look height fraction, lens mm)
FRAMING = {
    "wide": (11.0, 0.55, 0.45, 24),
    "medium": (5.5, 0.75, 0.62, 35),
    "close": (2.7, None, None, 40),
    "extreme_close": (1.6, None, None, 50),
    "over_shoulder": (3.2, 0.85, 0.75, 35),
    "low_angle": (4.5, 0.08, 0.75, 22),
    "aerial": (7.0, 4.5, 0.0, 28),
    "pov": (0.0, None, None, 30),
    "insert": (1.8, 0.5, 0.5, 45),
}


def bounds(root) -> tuple[Vector, Vector]:
    """World bounding box of every mesh under root (or root itself)."""
    obs = [root] + [c for c in root.children_recursive]
    pts = [o.matrix_world @ Vector(c) for o in obs if o.type == "MESH" and ".face." not in o.name for c in o.bound_box]
    if not pts:
        p = root.matrix_world.translation
        return p.copy(), p.copy()
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


def head_point(root) -> Vector | None:
    for c in root.children_recursive:
        if c.name.endswith(".head"):  # front face of the head mesh; a monster's head pivot is at its feet
            bb = [Vector(v) for v in c.bound_box]
            x = (min(v.x for v in bb) + max(v.x for v in bb)) / 2
            z = (min(v.z for v in bb) + max(v.z for v in bb)) / 2
            return c.matrix_world @ Vector((x, min(v.y for v in bb), z))
    return None


def place_camera(sc, cam_spec: dict, subject, others: list, frames: int, seed: int = 0):
    bpy.context.view_layer.update()
    kind, move = cam_spec.get("type", "medium"), cam_spec.get("move", "hold")
    if subject is not None:
        lo, hi = bounds(subject)
        base = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
        H = max(hi.z - lo.z, 0.5)
        head = head_point(subject)
    else:
        base, H, head = Vector((0, 0, 0)), 2.6, None
    dist, ch, lh, lens = FRAMING[kind]
    landscape = sc.render.resolution_x > sc.render.resolution_y
    if toon.LOWPOLY and kind in ("wide", "low_angle"):
        dist *= 0.62  # full screen: people must stay readable on a phone
    if landscape and kind in ("wide", "low_angle"):
        dist *= 0.65  # 16:9 already shows the room's width; from 11 m the camera would stand outside it
    dist *= max(1.0, H / 2.6)  # distances are set for a character; a giant needs the same framing from further back
    group = toon.LOWPOLY and bool(others) and kind in ("medium", "wide", "low_angle")
    if group:  # a tall frame on one person cuts the others out: centre on everybody and stand back far enough
        xs = [base.x] + [o.matrix_world.translation.x for o in others]
        base.x = (min(xs) + max(xs)) / 2
        dist = max(dist, (max(xs) - min(xs) + 1.7) * lens / 20.25)  # 20.25 mm: sensor width of a 9:16 frame
    look_y = 0.0
    face_z =head.z if head else base.z + H * 0.85
    if kind in ("close", "extreme_close"):
        cam_z, look_z = face_z, face_z - (0.38 if kind == "close" else 0.12)
    elif kind == "pov":
        cam_z, look_z = face_z, face_z - 0.2
    elif kind == "aerial":  # fixed lift above the subject's top: 4.5x a giant's height loses it in a dark town
        extra = max(0.0, H - 2.6)
        dist = FRAMING[kind][0] + extra * 0.5
        cam_z, look_z = base.z + max(H, 2.6) + (ch - 1) * 2.6, base.z + 0.3 + extra * 0.5
        if subject is None:  # establishing shot: look up the street at the town, not down at the road
            dist, cam_z, look_y = 10.0, 14.0, 25.0
    elif kind == "insert":  # look down at the object's top (buttons, screen, paper), not its blank front
        cam_z, look_z = base.z + H + 0.9, base.z + H * 0.9
    else:
        cam_z, look_z = base.z + ch * H, base.z + lh * H
    if subject is not None and subject.get("lying"):  # asleep in bed: look down from the foot of the bed at the face
        tight, dist = kind in ("close", "extreme_close"), min(dist, 5.0)
        cam_z, look_z = base.z + (2.4 if tight else 3.0), base.z + 0.3
        if tight:
            base = Vector((head.x, head.y, base.z))
    direction = Vector((0.25, -1.0, 0)).normalized()  # slightly off-axis reads as cinematic
    if kind == "pov":
        direction = Vector((0, -1, 0))
        dist = -0.5  # just in front of the face, looking ahead
    if kind == "over_shoulder" and others:
        o = others[0].matrix_world.translation
        direction = (Vector((o.x, o.y, 0)) - Vector((base.x, base.y, 0))).normalized() if (o - base).length > 0.1 else direction
        direction = (direction + Vector((-direction.y, direction.x, 0)) * 0.35).normalized()
    rig = bpy.data.objects.new("cam_rig", None)
    sc.collection.objects.link(rig)
    rig.location = (base.x, base.y, 0)
    if move == "track" and subject is not None:
        c = rig.constraints.new("COPY_LOCATION")
        c.target, c.use_z = subject, False
        if group:
            c.use_offset, rig.location.x = True, base.x - subject.matrix_world.translation.x
            rig.location.y = 0
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    target = bpy.data.objects.new("cam_target", None)
    for o in (cam, target):
        sc.collection.objects.link(o)
        o.parent = rig
    cam.data.lens = lens
    if landscape and kind not in ("wide", "low_angle", "aerial"):  # keep the portrait framing's height
        cam.data.sensor_fit, cam.data.sensor_height = "VERTICAL", 36.0
    cam.data.clip_end = 400
    tr = cam.constraints.new("TRACK_TO")
    tr.target = target
    sc.camera = cam
    off = Vector((direction.x * dist, direction.y * dist, cam_z))
    look = Vector((0, look_y, look_z))
    if kind == "pov":
        look = Vector((0, -12, look_z))
    _move(cam, target, move, off, look, lens, frames, seed)
    return cam


def _key(ob, attr, f, val):
    setattr(ob, attr, val)
    ob.keyframe_insert(attr, frame=f)


def _move(cam, target, move, off, look, lens, frames, seed):
    last = max(frames, 2)
    side = Vector((-off.y, off.x, 0)).normalized() if off.xy.length > 0.01 else Vector((1, 0, 0))
    if move == "push_in":
        _key(cam, "location", 1, look + (off - look) * 1.12); _key(cam, "location", last, look + (off - look) * 0.85)
    elif move == "pull_out":
        _key(cam, "location", 1, look + (off - look) * 0.85); _key(cam, "location", last, look + (off - look) * 1.15)
    elif move == "dolly":
        _key(cam, "location", 1, off - side * 0.9); _key(cam, "location", last, off + side * 0.9)
    elif move == "orbit":
        for f, a in ((1, -0.3), (last, 0.3)):
            ca, sa = math.cos(a), math.sin(a)
            _key(cam, "location", f, Vector((off.x * ca - off.y * sa, off.x * sa + off.y * ca, off.z)))
    elif move == "tilt_reveal":
        cam.location = off
        _key(target, "location", 1, Vector((look.x, look.y, 0.4))); _key(target, "location", last, look)
        return
    elif move == "crash_zoom":
        cam.location = off
        k = max(2, round(last * 0.3))
        _key(cam.data, "lens", 1, lens); _key(cam.data, "lens", k, lens * 1.9)
    elif move == "shake":
        rnd = random.Random(seed)
        for f in range(1, frames + 1):
            _key(cam, "location", f, off + Vector((rnd.uniform(-1, 1), 0, rnd.uniform(-1, 1))) * 0.06)
    else:  # hold, track
        cam.location = off
    target.location = look


def add_shake(cam, frames: int, seed: int, amount: float = 0.08):
    rnd = random.Random(seed + 7)
    base = cam.location.copy()
    for f in range(1, frames + 1):
        cam.location = base + Vector((rnd.uniform(-1, 1), 0, rnd.uniform(-1, 1))) * amount
        cam.keyframe_insert("location", frame=f)


def head_frame(sc, cam, subject) -> tuple[float, float] | tuple[None, None]:
    """Head height in the frame (1 = full height) and head centre (0 = top, 1 = bottom), at frame 1."""
    head = next((c for c in subject.children_recursive if c.name.endswith(".head")), None) if subject else None
    if head is None:
        return None, None
    sc.frame_set(1)
    bpy.context.view_layer.update()
    ys = [world_to_camera_view(sc, cam, head.matrix_world @ Vector(c)).y for c in head.bound_box]
    return round(max(ys) - min(ys), 3), round(1 - (max(ys) + min(ys)) / 2, 3)


def face_y(sc, cam, subject) -> float | None:
    """Face centre height in the frame, 0 = top, 1 = bottom, at frame 1."""
    if subject is None or head_point(subject) is None:
        return None
    sc.frame_set(1)
    bpy.context.view_layer.update()
    co = world_to_camera_view(sc, cam, head_point(subject))
    return round(1 - co.y, 3)


def hide_ceilings_below(sc, cam) -> None:
    """A camera above a room's ceiling (aerial) would see only the roof slab: drop the ceiling from that shot."""
    sc.frame_set(1)
    bpy.context.view_layer.update()
    z = cam.matrix_world.translation.z
    for ob in sc.objects:
        if ob.name.endswith(".ceiling") and z > min((ob.matrix_world @ Vector(c)).z for c in ob.bound_box) - 0.3:
            ob.hide_render = True
