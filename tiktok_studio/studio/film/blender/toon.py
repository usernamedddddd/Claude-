"""Toon style (inside bpy): rounded dot-eyed characters on the blocky rig's pivots, cel shading and ink outlines."""
from __future__ import annotations

import math

import bmesh
import bpy

from .rig import safe, solid

OUTLINE = 0.03  # ink line width in metres
BIG = 6.0  # no outline on floors, walls and ground: from inside a room their hull would paint the view black
TINY = 0.2  # nor on face dots: the line would swell them into blobs


def _mesh(name, kind, scale, center, mat, parent, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    if kind == "sphere":
        bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=1.0)
    else:  # capped cylinder along z, height 2
        bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=1.0, radius2=1.0, depth=2.0)
    for v in bm.verts:
        v.co.x, v.co.y, v.co.z = v.co.x * scale[0], v.co.y * scale[1], v.co.z * scale[2]
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(mat)
    ob.parent = parent
    ob.location, ob.rotation_euler = center, rot
    return ob


def _pivot(name, loc, parent):
    ob = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent, ob.location = parent, loc
    return ob


def build_character(spec: dict, seed: int = 0):
    """Same part names and pivots as rig.build_character, so rig.animate drives it. Returns (root, parts, eyes)."""
    n = safe(spec["name"])
    k = 0.8 if spec.get("body") == "small" else 1.0
    leg_h = 1.2 if spec.get("body") == "tall" else 1.0
    skin = solid("skin", spec.get("skin") or "#F2C7A5")
    shirt = solid("shirt", spec.get("shirt") or spec.get("outfit") or "#5B5BF7")
    pants = solid("pants", spec.get("pants") or "#2F3A4A")
    shoes = solid("shoes", spec.get("shoes") or "#202020")
    hair = solid("hair", spec.get("hair") or "#2B1B17", rough=0.8)
    ink = solid("ink", "#0A0A0E")
    forearm = skin
    if spec.get("accessory") == "lab_coat":
        shirt = forearm = solid("coat", "#F2F2F2")

    root = bpy.data.objects.new(n, None)
    bpy.context.scene.collection.objects.link(root)
    root.scale = (k, k, k)
    root["kind"] = "character"
    torso = _pivot(f"{n}.torso", (0, 0, leg_h), root)
    _mesh(f"{n}.body", "sphere", (0.36, 0.24, 0.52), (0, 0, 0.5), shirt, torso)
    _mesh(f"{n}.hips", "sphere", (0.32, 0.22, 0.2), (0, 0, 0.06), pants, torso)
    _mesh(f"{n}.neck", "cyl", (0.09, 0.09, 0.12), (0, 0, 1.0), skin, torso)
    _mesh(f"{n}.belt", "cyl", (0.335, 0.235, 0.035), (0, 0, 0.18), solid("belt", "#%02x%02x%02x" % tuple(int(c * 0.55) for c in bytes.fromhex((spec.get("pants") or "#2F3A4A").lstrip("#")))), torso)
    parts = {"torso": torso}
    for side, x in (("L", 1), ("R", -1)):
        leg = _pivot(f"{n}.leg{side}", (x * 0.16, 0, leg_h), root)
        _mesh(f"{n}.thigh{side}", "cyl", (0.13, 0.13, leg_h / 2 - 0.04), (0, 0, -leg_h / 2 + 0.02), pants, leg)
        _mesh(f"{n}.foot{side}", "sphere", (0.13, 0.2, 0.08), (0, -0.07, -leg_h + 0.07), shoes, leg)
        parts[f"leg{side}"] = leg
        arm = _pivot(f"{n}.arm{side}", (x * 0.3, 0, 0.86), torso)
        tilt = _pivot(f"{n}.armtilt{side}", (0, 0, 0), arm)
        tilt.rotation_euler.y = -x * 0.2  # hang slightly out from the body; rig.animate keys only the pivot
        _mesh(f"{n}.shoulder{side}", "sphere", (0.13, 0.13, 0.13), (0, 0, 0), shirt, arm)
        _mesh(f"{n}.sleeve{side}", "cyl", (0.105, 0.105, 0.2), (0, 0, -0.2), shirt, tilt)
        _mesh(f"{n}.forearm{side}", "cyl", (0.085, 0.085, 0.2), (0, 0, -0.56), forearm, tilt)
        _mesh(f"{n}.hand{side}", "sphere", (0.11, 0.09, 0.12), (0, 0, -0.84), skin, tilt)
        parts[f"arm{side}"] = arm
    head = _pivot(f"{n}.headpivot", (0, 0, 1.06), torso)
    _mesh(f"{n}.head", "sphere", (0.34, 0.32, 0.38), (0, 0, 0.36), skin, head)
    parts["head"] = head
    face = {"eyes": [_mesh(f"{n}.eye{s}", "sphere", (0.05, 0.04, 0.075), (s * 0.12, -0.3, 0.42), ink, head) for s in (-1, 1)],
            "brows": [_mesh(f"{n}.brow{side}", "sphere", (0.065, 0.02, 0.016), (x * 0.12, -0.285, 0.56), ink, head)
                      for side, x in (("L", 1), ("R", -1))],
            "mouth": _mesh(f"{n}.mouth", "sphere", (0.07, 0.02, 0.018), (0, -0.305, 0.24), ink, head)}
    style = spec.get("hair_style", "short")
    if style != "bald":
        _mesh(f"{n}.hair", "sphere", (0.36, 0.34, 0.26), (0, 0.04, 0.55), hair, head, rot=(-0.25, 0, 0))
        if style == "long":
            _mesh(f"{n}.hairlong", "sphere", (0.34, 0.16, 0.42), (0, 0.2, 0.2), hair, head)
        elif style == "bun":
            _mesh(f"{n}.bun", "sphere", (0.15, 0.15, 0.15), (0, 0.24, 0.74), hair, head)
        elif style in ("spiky", "curly"):
            for i in range(5):
                a = -1.0 + i * 0.5
                _mesh(f"{n}.tuft{i}", "sphere", (0.12, 0.12, 0.14), (math.sin(a) * 0.26, 0.05, 0.66 + math.cos(a) * 0.06), hair, head)
    if spec.get("accessory") in ("cap", "hard_hat"):
        cap = solid("cap", "#F2C230" if spec["accessory"] == "hard_hat" else spec.get("accent") or "#FFD166")
        _mesh(f"{n}.cap", "sphere", (0.37, 0.35, 0.2), (0, 0.02, 0.62), cap, head)
    return root, parts, face


EYE_Z = {"happy": 0.55, "sad": 0.7, "angry": 0.6, "scared": 1.45, "shocked": 1.6, "glowing": 1.3, "sleeping": 0.12}
MOUTH = {"happy": (1.35, 1.6), "sad": (0.7, 0.8), "angry": (1.0, 0.65), "scared": (0.8, 3.0), "shocked": (0.8, 3.4),
         "sleeping": (0.55, 0.5)}  # (width, height) multipliers
BROW = {"angry": (-0.4, -0.02), "sad": (0.3, 0.0), "scared": (0.25, 0.05), "shocked": (0.0, 0.07)}  # (tilt, lift)


def set_expression(face: dict, expr: str, frames: int, seed: int = 0) -> None:
    """Dot eyes (with a blink every ~3 s), brows and mouth carry the expression."""
    open_z = EYE_Z.get(expr, 1.0)
    for e in face["eyes"]:
        base = tuple(e.scale)
        for f in range(1, frames + 1):
            blink = expr != "sleeping" and (f + seed) % 45 in (30, 31)
            e.scale = (base[0], base[1], base[2] * (0.12 if blink else open_z))
            e.keyframe_insert("scale", frame=f)
    mw, mh = MOUTH.get(expr, (1.0, 1.0))
    m = face["mouth"]
    m.scale = (m.scale[0] * mw, m.scale[1], m.scale[2] * mh)
    tilt, lift = BROW.get(expr, (0.0, 0.0))
    for b in face["brows"]:
        side = 1 if b.location.x > 0 else -1
        b.rotation_euler.y = side * tilt  # positive tilt raises the inner ends (sad), negative drops them (angry)
        b.location.z += lift


DIM = {"night_blue": 0.6, "horror_dark": 0.45, "alarm_red": 0.75, "portal_glow": 0.7}  # bands lose absolute light


def _toon_material(m, dim: float = 1.0) -> None:
    """Cel shading: light is cut into three flat bands (keeping the light's hue) and multiplied onto the base colour."""
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
    if bsdf is None or out is None or bsdf.inputs["Emission Strength"].default_value > 0:
        return  # glows stay glows
    if any(n.type == "TEX_IMAGE" for n in nt.nodes):
        return
    N, L = nt.nodes.new, nt.links.new
    diff = N("ShaderNodeBsdfDiffuse")
    diff.inputs["Color"].default_value = (1, 1, 1, 1)
    s2r, bw, ramp = N("ShaderNodeShaderToRGB"), N("ShaderNodeRGBToBW"), N("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.interpolation = "CONSTANT"
    for pos, level in ((0.0, 0.42), (0.045, 0.8), (0.3, 1.0)):  # light thresholds measured across the presets
        e = cr.elements[0] if pos == 0.0 else cr.elements[1] if pos == 0.045 else cr.elements.new(pos)
        e.position, e.color = pos, (level * dim,) * 3 + (1,)
    safe_bw = N("ShaderNodeMath")
    safe_bw.operation, safe_bw.inputs[1].default_value = "MAXIMUM", 0.001
    ratio = N("ShaderNodeMath")
    ratio.operation = "DIVIDE"
    tint = N("ShaderNodeVectorMath")
    tint.operation = "SCALE"
    soft = N("ShaderNodeMix")
    soft.data_type, soft.inputs[0].default_value = "RGBA", 0.45
    soft.inputs[6].default_value = (1, 1, 1, 1)
    mul = N("ShaderNodeMix")
    mul.data_type, mul.blend_type, mul.inputs[0].default_value = "RGBA", "MULTIPLY", 1.0
    em = N("ShaderNodeEmission")
    L(diff.outputs[0], s2r.inputs[0])
    L(s2r.outputs["Color"], bw.inputs[0])
    L(bw.outputs[0], ramp.inputs[0])
    L(bw.outputs[0], safe_bw.inputs[0])
    L(ramp.outputs["Color"], ratio.inputs[0])  # colour into a float socket: its grey level
    L(safe_bw.outputs[0], ratio.inputs[1])
    L(s2r.outputs["Color"], tint.inputs[0])
    L(ratio.outputs[0], tint.inputs["Scale"])
    L(tint.outputs[0], soft.inputs[7])
    base = bsdf.inputs["Base Color"]
    if base.is_linked:
        L(base.links[0].from_socket, mul.inputs[6])
    else:
        mul.inputs[6].default_value = base.default_value
    L(soft.outputs[2], mul.inputs[7])
    L(mul.outputs[2], em.inputs["Color"])
    L(em.outputs[0], out.inputs["Surface"])


def _hull():
    m = bpy.data.materials.get("toon:hull")
    if m:
        return m
    m = bpy.data.materials.new("toon:hull")
    m.use_backface_culling = True
    nt = m.node_tree
    nt.nodes.clear()
    em, out = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeOutputMaterial")
    em.inputs["Color"].default_value = (0, 0, 0, 1)
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def toonify(sc, lighting: str = "") -> None:
    """Restyle a built scene: toon materials, inverted-hull ink outlines, flat colour transform."""
    for m in list(bpy.data.materials):
        if m.node_tree and m.name != "toon:hull":
            _toon_material(m, DIM.get(lighting, 1.0))
    hull = _hull()
    bpy.context.view_layer.update()  # world matrices of parented parts
    for ob in list(sc.objects):
        if ob.type != "MESH" or not ob.data.materials or not TINY < max(ob.dimensions) <= BIG or hull.name in ob.data.materials:
            continue
        ob.data.materials.append(hull)
        s = max(ob.matrix_world.to_scale())
        mod = ob.modifiers.new("ink", "SOLIDIFY")
        mod.thickness, mod.use_flip_normals, mod.use_rim = -OUTLINE / max(s, 1e-3), True, False
        mod.material_offset = len(ob.data.materials) - 1
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    if sc.world:  # haze greys the flat colours; the fog effect adds its own when a shot asks for it
        nt = sc.world.node_tree
        for link in list(nt.nodes["World Output"].inputs["Volume"].links):
            nt.links.remove(link)
        bg = nt.nodes["Background"]
        c = bg.inputs["Color"].default_value
        coord, sep, ramp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.5, 0.8  # horizon glow to sky
        ramp.color_ramp.elements[0].color = tuple(min(1, x * 1.7 + 0.04) for x in c[:3]) + (1,)
        ramp.color_ramp.elements[1].color = (c[0] * 0.6, c[1] * 0.8, min(1, c[2] * 1.3 + 0.05), 1)
        nt.links.new(coord.outputs["Generated"], sep.inputs[0])
        nt.links.new(sep.outputs["Z"], ramp.inputs[0])
        nt.links.new(ramp.outputs[0], bg.inputs["Color"])
    for ob in sc.objects:  # small lights: soft shadow noise at 4 samples turns into speckle once cut into bands
        if ob.type == "LIGHT":
            if ob.data.type == "AREA":
                ob.data.size = 0.4
            elif ob.data.type == "SUN":
                ob.data.angle = 0.03
            else:
                ob.data.shadow_soft_size = 0.1
