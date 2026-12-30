"""Blocky character rig (inside bpy): bevelled box parts with pivots, painted face planes, keyframed actions."""
from __future__ import annotations

import hashlib
import math
import re

import bmesh
import bpy

WALK_CYCLE = 9  # frames per stride at 15 fps


def hex_rgb(h: str, default: str = "#888888") -> tuple:
    h = (h or default).lstrip("#")
    srgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return (*lin, 1.0)


def solid(name: str, color: str, rough: float = 0.55, emit: float = 0.0):
    key = f"{name}:{color}:{rough}:{emit}"
    m = bpy.data.materials.get(key)
    if m:
        return m
    m = bpy.data.materials.new(key)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hex_rgb(color)
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = hex_rgb(color)
        b.inputs["Emission Strength"].default_value = emit
    return m


def box(name: str, size: tuple, pivot: tuple, offset: tuple, mat, parent=None, bevel: float = 0.05):
    """A box of `size` whose origin (pivot) sits at `pivot` (in parent space); geometry shifted by `offset`."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = v.co.x * size[0] + offset[0]
        v.co.y = v.co.y * size[1] + offset[1]
        v.co.z = v.co.z * size[2] + offset[2]
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(mat)
    ob.location = pivot
    if parent:
        ob.parent = parent
    if bevel:
        bv = ob.modifiers.new("bevel", "BEVEL")
        bv.width, bv.segments, bv.limit_method = bevel, 3, "NONE"
    for p in me.polygons:
        p.use_smooth = True
    return ob


def _face_material(name: str, path: str):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path, check_existing=True)
    tex.interpolation = "Cubic"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    bsdf.inputs["Roughness"].default_value = 0.6
    if hasattr(m, "surface_render_method"):
        m.surface_render_method = "BLENDED"
    return m


def _face_plane(name, path, head, w):
    me = bpy.data.meshes.new(name)
    hw = w / 2
    me.from_pydata([(-hw, 0, -hw), (hw, 0, -hw), (hw, 0, hw), (-hw, 0, hw)], [], [(0, 1, 2, 3)])
    me.uv_layers.new().data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1])
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(_face_material(name, path))
    ob.parent = head
    return ob


def safe(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9_-]", "_", name)


def build_character(spec: dict, faces: dict, seed: int = 0):
    """faces: {"<expr>": path, "<expr>_open": path, ...}. Character faces -Y, stands on z=0."""
    n = safe(spec["name"])
    k = 0.8 if spec.get("body") == "small" else 1.0
    leg_h = 1.2 if spec.get("body") == "tall" else 1.0
    skin = solid("skin", spec.get("skin") or "#F2C7A5")
    shirt = solid("shirt", spec.get("shirt") or spec.get("outfit") or "#5B5BF7")
    pants = solid("pants", spec.get("pants") or "#2F3A4A")
    shoes = solid("shoes", spec.get("shoes") or "#202020")
    hair = solid("hair", spec.get("hair") or "#2B1B17", rough=0.8)
    accent = solid("accent", spec.get("accent") or "#FFD166")

    root = bpy.data.objects.new(f"{n}", None)
    bpy.context.scene.collection.objects.link(root)
    root.scale = (k, k, k)
    root["kind"] = "character"
    hip_z = leg_h
    torso = box(f"{n}.torso", (1.0, 0.5, 1.0), (0, 0, hip_z), (0, 0, 0.5), shirt, root)
    parts = {"torso": torso}
    for side, x in (("L", 0.25), ("R", -0.25)):
        leg = box(f"{n}.leg{side}", (0.48, 0.48, leg_h), (x, 0, hip_z), (0, 0, -leg_h / 2), pants, root)
        box(f"{n}.shoe{side}", (0.5, 0.56, 0.18), (0, 0, 0), (0, -0.02, -leg_h + 0.09), shoes, leg, bevel=0.03)
        parts[f"leg{side}"] = leg
        arm = box(f"{n}.arm{side}", (0.46, 0.46, 1.0), (x * 3.0, 0, 0.95), (0, 0, -0.45), shirt if spec.get("accessory") != "lab_coat" else solid("coat", "#F2F2F2"), torso)
        box(f"{n}.hand{side}", (0.44, 0.44, 0.22), (0, 0, 0), (0, 0, -1.0), skin, arm, bevel=0.06)
        parts[f"arm{side}"] = arm
    head = box(f"{n}.head", (0.66, 0.62, 0.62), (0, 0, 1.0), (0, 0, 0.33), skin, torso,
               bevel=0.16 if spec.get("head", "block") == "round" else 0.09)
    parts["head"] = head
    _hair(n, spec, head, hair, accent)
    _accessory(n, spec, torso, head, accent)
    faces_obj = {}
    for key, path in faces.items():
        fp = _face_plane(f"{n}.face.{key}", path, head, 0.6)
        fp.location = (0, -0.315, 0.31)
        fp.hide_render = True
        faces_obj[key] = fp
    return root, parts, faces_obj


def _hair(n, spec, head, hair, accent):
    style = spec.get("hair_style", "short")
    if style == "bald":
        return
    box(f"{n}.hair", (0.72, 0.68, 0.2), (0, 0, 0), (0, 0.02, 0.66), hair, head, bevel=0.06)
    if style in ("short", "spiky", "curly", "bun", "long"):
        box(f"{n}.hairback", (0.72, 0.18, 0.45), (0, 0, 0), (0, 0.27, 0.45), hair, head, bevel=0.05)
    if style == "bun":
        box(f"{n}.bun", (0.32, 0.3, 0.3), (0, 0, 0), (0, 0.32, 0.72), hair, head, bevel=0.12)
    elif style == "long":
        box(f"{n}.hairlong", (0.74, 0.2, 0.75), (0, 0, 0), (0, 0.3, 0.05), hair, head, bevel=0.05)
    elif style == "spiky":
        for i, x in enumerate((-0.22, 0.0, 0.22)):
            s = box(f"{n}.spike{i}", (0.18, 0.18, 0.24), (0, 0, 0), (x, 0, 0.84), hair, head, bevel=0.02)
            s.rotation_euler = (0, 0.25 * (i - 1), 0)
    elif style == "curly":
        for i in range(6):
            x, y = (-0.25 + 0.25 * (i % 3), -0.1 + 0.25 * (i // 3))
            box(f"{n}.curl{i}", (0.24, 0.24, 0.2), (0, 0, 0), (x, y, 0.76), hair, head, bevel=0.1)


def _accessory(n, spec, torso, head, accent):
    acc = spec.get("accessory", "none")
    if acc == "cap":
        box(f"{n}.cap", (0.74, 0.7, 0.22), (0, 0, 0), (0, 0.0, 0.7), accent, head, bevel=0.06)
        box(f"{n}.brim", (0.6, 0.35, 0.05), (0, 0, 0), (0, -0.45, 0.62), accent, head, bevel=0.02)
    elif acc == "hard_hat":
        box(f"{n}.hat", (0.74, 0.7, 0.26), (0, 0, 0), (0, 0, 0.74), solid("hardhat", "#F2C230"), head, bevel=0.12)
        box(f"{n}.hatbrim", (0.86, 0.82, 0.05), (0, 0, 0), (0, 0, 0.62), solid("hardhat", "#F2C230"), head, bevel=0.02)
    elif acc == "lab_coat":
        coat = solid("coat", "#F2F2F2")
        box(f"{n}.coat", (1.06, 0.56, 1.0), (0, 0, 0), (0, 0, 0.5), coat, torso, bevel=0.04)
        box(f"{n}.coattail", (1.04, 0.54, 0.5), (0, 0, 0), (0, 0, -0.22), coat, torso, bevel=0.04)
    elif acc == "backpack":
        box(f"{n}.pack", (0.8, 0.3, 0.75), (0, 0, 0), (0, 0.38, 0.5), accent, torso, bevel=0.08)
    elif acc == "headphones":
        for x in (-0.36, 0.36):
            box(f"{n}.phone{x}", (0.1, 0.3, 0.3), (0, 0, 0), (x, 0, 0.33), accent, head, bevel=0.04)
        box(f"{n}.band", (0.8, 0.08, 0.08), (0, 0, 0), (0, 0, 0.7), accent, head, bevel=0.02)
    elif acc in ("crown", "shako", "bow"):
        box(f"{n}.{acc}", (0.5, 0.5, 0.3), (0, 0, 0), (0, 0, 0.8), accent, head, bevel=0.05)


def _key(ob, path, frame, value, index=-1):
    setattr(ob, path, value)
    ob.keyframe_insert(path, frame=frame, index=index)


def animate(root, parts, action: str, frames: int, path=None):
    """Keyframe one action over frames 1..frames. path: ((x0,y0,z0),(x1,y1,z1)) for root travel."""
    if path:
        (x0, y0, z0), (x1, y1, z1) = path
        _key(root, "location", 1, (x0, y0, z0))
        _key(root, "location", frames, (x1, y1, z1))
        root.rotation_euler = (0, 0, math.atan2(-(x1 - x0), (y1 - y0)) + math.pi if (x1 - x0) or (y1 - y0) else 0)
    lL, lR, aL, aR, head, torso = (parts[k] for k in ("legL", "legR", "armL", "armR", "head", "torso"))
    swing = {"walk": 0.5, "run": 0.9}.get(action)
    cycle = 6 if action == "run" else WALK_CYCLE
    for f in range(1, frames + 1):
        t = (f - 1) / max(1, frames - 1)
        ph = 2 * math.pi * (f - 1) / cycle
        if swing:
            s = math.sin(ph) * swing
            _key(lL, "rotation_euler", f, (s, 0, 0)); _key(lR, "rotation_euler", f, (-s, 0, 0))
            _key(aL, "rotation_euler", f, (-s * 0.9, 0, 0)); _key(aR, "rotation_euler", f, (s * 0.9, 0, 0))
            _key(torso, "rotation_euler", f, (-0.18 if action == "run" else 0, 0, 0))
        elif action == "idle":
            _key(aL, "rotation_euler", f, (0.04 * math.sin(ph / 2), 0, 0.03)); _key(aR, "rotation_euler", f, (-0.04 * math.sin(ph / 2), 0, -0.03))
        elif action == "talk":
            _key(aR, "rotation_euler", f, (-0.6 - 0.3 * math.sin(ph), 0, -0.2)); _key(head, "rotation_euler", f, (0.08 * math.sin(ph * 1.5), 0, 0))
        elif action == "point":
            _key(aR, "rotation_euler", f, (-1.55 * min(1, t * 4), 0, 0))
        elif action == "look_around":
            _key(head, "rotation_euler", f, (0, 0, 0.7 * math.sin(2 * math.pi * t)))
        elif action == "recoil":
            e = min(1, t * 3)
            _key(torso, "rotation_euler", f, (0.25 * e, 0, 0))
            _key(aL, "rotation_euler", f, (-2.2 * e, 0, 0.3 * e)); _key(aR, "rotation_euler", f, (-2.2 * e, 0, -0.3 * e))
        elif action == "fall":
            e = min(1, t * 3)
            _key(root, "rotation_euler", f, (math.pi / 2 * e, 0, root.rotation_euler.z))
        elif action == "sleep":
            _key(root, "rotation_euler", f, (-math.pi / 2, 0, root.rotation_euler.z))
            _key(torso, "scale", f, (1, 1 + 0.03 * math.sin(ph / 3), 1))
        elif action == "type":
            _key(aL, "rotation_euler", f, (-1.2 + 0.12 * math.sin(ph * 2), 0, 0)); _key(aR, "rotation_euler", f, (-1.2 - 0.12 * math.sin(ph * 2), 0, 0))
        elif action == "carried":
            _key(root, "rotation_euler", f, (math.pi / 2, 0, root.rotation_euler.z))
            _key(aL, "rotation_euler", f, (0.3, 0, 0)); _key(aR, "rotation_euler", f, (0.3, 0, 0))


def set_expression(faces_obj: dict, expr: str, frames: int, talking: bool):
    """Show one face plane per frame; when talking, the mouth flaps every 2 frames."""
    closed, opened = faces_obj[expr], faces_obj.get(f"{expr}_open", faces_obj[expr])
    for ob in faces_obj.values():
        ob.hide_render = True
        ob.keyframe_insert("hide_render", frame=1)
    for f in range(1, frames + 1):
        open_now = talking and (f // 2) % 2 == 1
        closed.hide_render = open_now
        opened.hide_render = not open_now
        closed.keyframe_insert("hide_render", frame=f)
        if opened is not closed:
            opened.keyframe_insert("hide_render", frame=f)


def mesh_signature(root) -> str:
    """Identity of a built character: part names, vertex counts and material colours (not pose)."""
    items = []
    stack = list(root.children)
    while stack:
        ob = stack.pop()
        stack.extend(ob.children)
        if ob.type == "MESH" and ".face." not in ob.name:
            col = [round(x, 4) for m in ob.data.materials if m.node_tree.nodes.get("Principled BSDF")
                   for x in m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value]  # toon hull has none
            items.append((ob.name, len(ob.data.vertices), col))
    return hashlib.sha1(repr(sorted(items)).encode()).hexdigest()
