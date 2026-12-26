"""Toon style (inside bpy): rounded dot-eyed characters on the blocky rig's pivots, cel shading and ink outlines."""
from __future__ import annotations

import math

import bmesh
import bpy

from .rig import box, safe, solid

OUTLINE = 0.03  # ink line width in metres
BIG = 6.0  # no outline on floors, walls and ground: from inside a room their hull would paint the view black
LOWPOLY = False  # set by build_shot: coarse facets instead of smooth forms
TINY = 0.2  # nor on face dots: the line would swell them into blobs


def _mesh(name, kind, scale, center, mat, parent, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    if kind == "sphere":
        bmesh.ops.create_uvsphere(bm, u_segments=9 if LOWPOLY else 24, v_segments=6 if LOWPOLY else 14, radius=1.0)
    else:  # capped cylinder along z, height 2
        bmesh.ops.create_cone(bm, cap_ends=True, segments=8 if LOWPOLY else 16, radius1=1.0, radius2=1.0, depth=2.0)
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


def _ring(name, radius, thick, center, rot, mat, parent):
    bpy.ops.mesh.primitive_torus_add(major_radius=radius, minor_radius=thick, major_segments=10 if LOWPOLY else 24,
                                     minor_segments=5)
    ob = bpy.context.active_object
    ob.name = ob.data.name = name
    ob.data.materials.append(mat)
    ob.parent, ob.location, ob.rotation_euler = parent, center, rot
    return ob


def _pivot(name, loc, parent):
    ob = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent, ob.location = parent, loc
    return ob


def _skinned_body(n: str, root, T: float, mats: dict, pivots: dict):
    """One seamless body: a skin-modifier skeleton made into a mesh, weighted to bones that copy the rig pivots."""
    from mathutils import Vector
    V = {"pelvis": (0, 0, T + 0.08), "waist": (0, 0, T + 0.45), "chest": (0, 0, T + 0.76), "neck": (0, 0, T + 1.02),
         "necktop": (0, 0, T + 1.2)}
    R = {"pelvis": 0.3, "waist": 0.31, "chest": 0.29, "neck": 0.09, "necktop": 0.09}
    E = [("pelvis", "waist"), ("waist", "chest"), ("chest", "neck"), ("neck", "necktop")]
    bones = {"torso": ("pelvis", "necktop")}
    for side, x in (("L", 1), ("R", -1)):
        for key, co, r in ((f"sh{side}", (x * 0.25, 0, T + 0.8), 0.105), (f"el{side}", (x * 0.4, 0, T + 0.47), 0.088),
                           (f"wr{side}", (x * 0.5, 0, T + 0.14), 0.072), (f"hd{side}", (x * 0.54, -0.01, T), 0.1),
                           (f"hp{side}", (x * 0.16, 0, T), 0.15), (f"kn{side}", (x * 0.16, 0, T / 2), 0.12),
                           (f"an{side}", (x * 0.16, 0, 0.1), 0.1), (f"to{side}", (x * 0.16, -0.17, 0.07), 0.085)):
            V[key], R[key] = co, r
        E += [("chest", f"sh{side}"), (f"sh{side}", f"el{side}"), (f"el{side}", f"wr{side}"), (f"wr{side}", f"hd{side}"),
              ("pelvis", f"hp{side}"), (f"hp{side}", f"kn{side}"), (f"kn{side}", f"an{side}"), (f"an{side}", f"to{side}")]
        bones |= {f"arm{side}": (f"sh{side}", f"el{side}"), f"fore{side}": (f"el{side}", f"hd{side}"),
                  f"leg{side}": (f"hp{side}", f"kn{side}"), f"shin{side}": (f"kn{side}", f"to{side}")}
    keys = list(V)
    me = bpy.data.meshes.new(f"{n}.skeleton")
    me.from_pydata([V[k] for k in keys], [(keys.index(a), keys.index(b)) for a, b in E], [])
    sk = bpy.data.objects.new(f"{n}.skeleton", me)
    bpy.context.scene.collection.objects.link(sk)
    mod = sk.modifiers.new("skin", "SKIN")
    mod.use_smooth_shade = True
    for i, k in enumerate(keys):
        r = R[k]
        me.skin_vertices[0].data[i].radius = (r, r * (0.75 if k in ("pelvis", "waist", "chest") else 1.0))
    me.skin_vertices[0].data[keys.index("pelvis")].use_root = True
    mod.branch_smoothing = 1.0  # rounder chest/hip junctions, fewer folded faces for the outline to poke through
    sub = sk.modifiers.new("sub", "SUBSURF")
    sub.levels = 1 if LOWPOLY else 2  # dense enough that the shirt/pants seam reads as a clean line
    dg = bpy.context.evaluated_depsgraph_get()
    body_me = bpy.data.meshes.new_from_object(sk.evaluated_get(dg))
    bpy.data.objects.remove(sk)
    bpy.data.meshes.remove(me)
    if LOWPOLY:  # coarse faces straddle the seams: cut the mesh there so shirt, trousers, neck and shoes end in clean lines
        bm = bmesh.new()
        bm.from_mesh(body_me)
        for z in (T + 0.19, T + 0.98, 0.17):
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1))
        bm.to_mesh(body_me)
        bm.free()
    body_me.name = f"{n}.body"
    body = bpy.data.objects.new(f"{n}.body", body_me)
    bpy.context.scene.collection.objects.link(body)
    body.parent = root
    owner = {}  # skeleton edge -> the bone that moves it
    for e in E:
        tip = e[1]
        owner[e] = ("torso" if tip in ("waist", "chest", "neck", "necktop") or tip[:2] in ("sh", "hp") else
                    f"arm{tip[-1]}" if tip.startswith("el") else f"fore{tip[-1]}" if tip[:2] in ("wr", "hd") else
                    f"leg{tip[-1]}" if tip.startswith("kn") else f"shin{tip[-1]}")

    def nearest(p):  # bones ranked by distance to their skin surface, not their axis: a fat torso beats a thin arm
        best = {}
        for (a, c), bone in owner.items():
            pa, pc = Vector(V[a]), Vector(V[c])
            ab = pc - pa
            t = max(0.0, min(1.0, (p - pa).dot(ab) / ab.length_squared))
            sd = (p - (pa + ab * t)).length - (R[a] + (R[c] - R[a]) * t)
            best[bone] = min(best.get(bone, 9.0), sd)
        return sorted((d, b) for b, d in best.items())

    groups = {b: body.vertex_groups.new(name=b) for b in bones}
    linked = {frozenset(p) for s in "LR" for p in (("torso", f"arm{s}"), (f"arm{s}", f"fore{s}"), ("torso", f"leg{s}"),
                                                     (f"leg{s}", f"shin{s}"))}
    joint = {frozenset(("torso", f"arm{s}")): Vector(V[f"sh{s}"]) for s in "LR"}  # the armpit is where slivers showed
    ink = body.vertex_groups.new(name="ink")  # outline thickness: thin where two limbs meet, so no crease slivers
    for v in body_me.vertices:  # blend only across real joints, so a hand resting by the hip never drags the hip
        d = nearest(v.co)
        j = joint.get(frozenset((d[0][1], d[1][1])))
        crease = j is not None and (v.co - j).length < 0.16
        ink.add([v.index], min(1.0, max(0.0, (d[1][0] - d[0][0]) / 0.1)) if crease else 1.0, "REPLACE")
        d = [d[0]] + [x for x in d[1:2] if frozenset((d[0][1], x[1])) in linked]
        w = [math.exp(-(dist - d[0][0]) / 0.04) for dist, _ in d]
        for (dist, bone), wi in zip(d, w):
            groups[bone].add([v.index], wi / sum(w), "REPLACE")
    for m in mats.values():
        body_me.materials.append(m)
    slot = {k: i for i, k in enumerate(mats)}
    for poly in body_me.polygons:  # colour each face by the body region it sits in
        c = poly.center
        bone = nearest(c)[0][1]
        if bone == "torso":
            region = "skin" if c.z > T + 0.98 else "pants" if c.z <= T + 0.19 else "shirt"  # seam hides under the belt
        elif bone.startswith("arm"):
            region = "shirt"
        elif bone.startswith("fore"):
            region = "skin" if c.z < T + 0.11 else "forearm"  # hand below the wrist
        else:
            region = "shoes" if c.z < 0.17 else "pants"
        poly.material_index = slot[region]
        poly.use_smooth = True
    arm_data = bpy.data.armatures.new(f"{n}.rig")
    arm_ob = bpy.data.objects.new(f"{n}.rig", arm_data)
    bpy.context.scene.collection.objects.link(arm_ob)
    arm_ob.parent = root
    bpy.context.view_layer.update()
    inv = root.matrix_world.inverted()
    bpy.context.view_layer.objects.active = arm_ob
    bpy.ops.object.mode_set(mode="EDIT")
    for b in bones:
        eb = arm_data.edit_bones.new(b)
        eb.head = (inv @ pivots[b].matrix_world).translation
        eb.tail = eb.head + Vector((0, 0.1, 0))  # along +Y with no roll: the bone's rest frame matches its pivot's
        eb.roll = 0.0
    bpy.ops.object.mode_set(mode="OBJECT")
    for b in bones:
        c = arm_ob.pose.bones[b].constraints.new("COPY_TRANSFORMS")
        c.target = pivots[b]
    am = body.modifiers.new("rig", "ARMATURE")
    am.object = arm_ob
    return body


def build_character(spec: dict, seed: int = 0):
    """Same part names and pivots as rig.build_character (plus fore/shin), so rig.animate drives it.

    Returns (root, parts, face)."""
    n = safe(spec["name"])
    k = 0.8 if spec.get("body") == "small" else 1.0
    T = leg_h = 1.2 if spec.get("body") == "tall" else 1.0
    skin = solid("skin", spec.get("skin") or "#F2C7A5")
    shirt = solid("shirt", spec.get("shirt") or spec.get("outfit") or "#5B5BF7")
    pants = solid("pants", spec.get("pants") or "#2F3A4A")
    shoes = solid("shoes", spec.get("shoes") or "#202020")
    hair = solid("hair", spec.get("hair") or "#2B1B17", rough=0.8)
    ink = solid("ink", "#0A0A0E")
    eye = spec.get("eye") or "#1D1D2B"
    eye = ink if eye == "#1D1D2B" else solid("eye", eye, emit=3)
    wear = spec.get("wear") or []
    belt = solid("belt", "#%02x%02x%02x" % tuple(int(c * 0.55) for c in bytes.fromhex((spec.get("pants") or "#2F3A4A").lstrip("#"))))
    forearm = skin
    if spec.get("accessory") == "lab_coat":
        shirt = forearm = solid("coat", "#F2F2F2")
    elif spec.get("long_sleeves"):
        forearm = shirt

    root = bpy.data.objects.new(n, None)
    bpy.context.scene.collection.objects.link(root)
    root.scale = (k, k, k)
    root["kind"] = "character"
    torso = _pivot(f"{n}.torso", (0, 0, T), root)
    parts = {"torso": torso}
    for side, x in (("L", 1), ("R", -1)):
        parts[f"leg{side}"] = leg = _pivot(f"{n}.leg{side}", (x * 0.16, 0, T), root)
        parts[f"shin{side}"] = _pivot(f"{n}.shin{side}", (0, 0, -T / 2), leg)
        parts[f"arm{side}"] = arm = _pivot(f"{n}.arm{side}", (x * 0.25, 0, 0.8), torso)
        parts[f"fore{side}"] = _pivot(f"{n}.fore{side}", (x * 0.15, 0, -0.33), arm)
    bpy.context.view_layer.update()
    body = _skinned_body(n, root, T, {"shirt": shirt, "pants": pants, "skin": skin, "forearm": forearm, "shoes": shoes}, parts)
    fat = 1.12 if LOWPOLY else 1.0  # an eight-sided belt dips inside the waist between its corners
    ring = [v.co for v in body.data.vertices if abs(v.co.z - T - 0.19) < 0.05 and abs(v.co.x) < 0.33]  # torso, not the arms
    if shirt.name.split(":")[1].lower() != pants.name.split(":")[1].lower():  # a belt only where it hides a colour change
        _mesh(f"{n}.belt", "cyl", ((max(abs(c.x) for c in ring) + 0.03) * fat, (max(abs(c.y) for c in ring) + 0.03) * fat, 0.085),
              (0, 0, 0.19), belt, torso)
    head = _pivot(f"{n}.headpivot", (0, 0, 1.06), torso)
    _mesh(f"{n}.head", "sphere", (0.34, 0.32, 0.38), (0, 0, 0.36), skin, head)
    parts["head"] = head
    face = {"eyes": [_mesh(f"{n}.eye{s}", "sphere", (0.05, 0.04, 0.075), (s * 0.12, -0.3, 0.42), eye, head) for s in (-1, 1)],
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
    accent = solid("accent", spec.get("accent") or "#FFD166")
    if "scarf" in wear:
        _mesh(f"{n}.scarf", "cyl", (0.2, 0.19, 0.075), (0, 0, 1.03), accent, torso)
        _mesh(f"{n}.scarftail", "cyl", (0.065, 0.03, 0.2), (0.11, -0.25, 0.83), accent, torso, rot=(-0.12, 0, 0))
    if "hood" in wear:
        _mesh(f"{n}.hood", "sphere", (0.27, 0.15, 0.13), (0, 0.2, 0.98), shirt, torso)
    if "stripes" in wear:
        for i, z in enumerate((0.36, 0.52, 0.68)):
            _mesh(f"{n}.stripe{i}", "cyl", (0.332, 0.256, 0.022), (0, 0, z), accent, torso)
    if "backpack" in wear:
        box(f"{n}.pack", (0.5, 0.24, 0.6), (0, 0, 0), (0, 0.36, 0.55), accent, torso, bevel=0.06)
    if "tired" in wear:
        bag = solid("bag", "#%02x%02x%02x" % tuple(int(c * 0.62) for c in bytes.fromhex((spec.get("skin") or "#F2C7A5").lstrip("#"))))
        for s in (-1, 1):
            _mesh(f"{n}.bag{s}", "sphere", (0.06, 0.02, 0.018), (s * 0.12, -0.3, 0.325), bag, head)
    if "glasses" in wear:
        for s in (-1, 1):
            _ring(f"{n}.lens{s}", 0.095, 0.014, (s * 0.12, -0.34, 0.42), (math.pi / 2, 0, 0), ink, head)
        _mesh(f"{n}.bridge", "cyl", (0.012, 0.012, 0.03), (0, -0.345, 0.43), ink, head, rot=(0, math.pi / 2, 0))
    if "headphones" in wear:
        _ring(f"{n}.band", 0.38, 0.03, (0, 0.02, 0.42), (math.pi / 2, 0, 0), accent, head)
        for s in (-1, 1):
            _mesh(f"{n}.phone{s}", "cyl", (0.12, 0.12, 0.05), (s * 0.37, 0.0, 0.38), accent, head, rot=(0, math.pi / 2, 0))
    return root, parts, face


EYE_Z = {"happy": 0.55, "sad": 0.7, "angry": 0.6, "scared": 1.45, "shocked": 1.6, "glowing": 1.3, "sleeping": 0.12}
MOUTH = {"happy": (1.35, 1.6), "sad": (0.7, 0.8), "angry": (1.0, 0.65), "scared": (0.8, 3.0), "shocked": (0.8, 3.4),
         "sleeping": (0.55, 0.5)}  # (width, height) multipliers
BROW = {"angry": (-0.4, -0.02), "sad": (0.3, 0.0), "scared": (0.25, 0.05), "shocked": (0.0, 0.07)}  # (tilt, lift)


def animate(root, parts, action: str, frames: int, path=None) -> None:
    """rig.animate's poses plus the secondary motion that makes the toon cast feel alive."""
    from .rig import WALK_CYCLE, _key, animate as base
    base(root, parts, action, frames, path)
    torso = parts["torso"]
    z0 = torso.location.z
    cycle = 6 if action == "run" else WALK_CYCLE
    elbow = {"talk": -0.7, "run": -1.3, "walk": -0.35, "recoil": -1.1, "type": -0.6, "point": 0.0, "fly": 0.0,
             "power": 0.0}.get(action, -0.15)
    (x0, y0, _), (x1, y1, _) = path or (tuple(root.location), tuple(root.location))
    for f in range(1, frames + 1):
        ph = 2 * math.pi * (f - 1) / cycle
        t = (f - 1) / max(1, frames - 1)
        if action == "fly":  # hovering hero pose: one fist up, legs trailing, gentle bob
            _key(root, "location", f, (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 1.3 + 0.08 * math.sin(2 * math.pi * f / 20)))
            _key(parts["armR"], "rotation_euler", f, (-2.9, 0, 0))
            _key(parts["armL"], "rotation_euler", f, (0.15, 0, 0.12))
            _key(parts["legL"], "rotation_euler", f, (0.25, 0, 0))
            _key(parts["legR"], "rotation_euler", f, (0.45, 0, 0))
            for side in "LR":
                _key(parts[f"shin{side}"], "rotation_euler", f, (0.35, 0, 0))
        elif action == "power":  # both hands thrust forward as the power fires
            e = min(1.0, t * 3)
            _key(parts["armL"], "rotation_euler", f, (-1.45 * e, 0, 0.15 * e))
            _key(parts["armR"], "rotation_euler", f, (-1.45 * e, 0, -0.15 * e))
            _key(parts["head"], "rotation_euler", f, (0, 0, 0.03 * math.sin(f * 2.1)))  # the strain shows
        if action in ("walk", "run"):
            for side, off in (("L", 0.0), ("R", math.pi)):  # knee folds as the foot swings through
                _key(parts[f"shin{side}"], "rotation_euler", f, (0.1 + 0.75 * max(0.0, math.sin(ph + off - 0.9)), 0, 0))
            _key(torso, "location", f, (0, 0, z0 + (0.06 if action == "run" else 0.035) * abs(math.sin(ph))))
        elif action == "idle":
            _key(torso, "scale", f, (1, 1, 1 + 0.02 * math.sin(2 * math.pi * f / 30)))  # breathing
            _key(parts["head"], "rotation_euler", f, (0, 0.06 * math.sin(2 * math.pi * f / 50), 0.1 * math.sin(2 * math.pi * f / 70)))
        sway = 0.08 * math.sin(ph) if action == "talk" else 0.0
        for side in "LR":
            _key(parts[f"fore{side}"], "rotation_euler", f, (elbow + (sway if side == "R" else 0.0), 0, 0))


def set_expression(face: dict, expr: str, frames: int, seed: int = 0, talking: bool = False) -> None:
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
    if talking:  # the mouth opens and closes every couple of frames
        z = m.scale.z
        for f in range(1, frames + 1):
            m.scale.z = z * (2.4 if (f // 2 + seed) % 2 else 1.0)
            m.keyframe_insert("scale", index=2, frame=f)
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
        if "ink" in ob.vertex_groups:
            mod.vertex_group, mod.thickness_vertex_group = "ink", 0.35
    sc.eevee.use_shadows = False  # flat toon shading shows no visible shadow; they cost 2-7x the frame time and exhaust memory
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
