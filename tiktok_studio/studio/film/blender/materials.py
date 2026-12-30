"""Procedural materials (inside bpy): shader nodes only, no downloaded textures."""
from __future__ import annotations

import bpy

from .rig import hex_rgb, solid


def material(kind: str, color: str, name: str = ""):
    key = f"mat:{kind}:{color}:{name}"
    m = bpy.data.materials.get(key)
    if m:
        return m
    if kind == "glow":
        return solid(key, color, emit=8)
    m = bpy.data.materials.new(key)
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    base = hex_rgb(color)
    dark = tuple(c * 0.55 for c in base[:3]) + (1,)
    coord = nt.nodes.new("ShaderNodeTexCoord")
    bsdf.inputs["Roughness"].default_value = 0.7
    if kind == "brick":
        t = nt.nodes.new("ShaderNodeTexBrick")
        t.inputs["Color1"].default_value, t.inputs["Color2"].default_value = base, dark
        t.inputs["Mortar"].default_value = (0.75, 0.72, 0.68, 1)
        t.inputs["Scale"].default_value = 1.6
        t.inputs["Mortar Size"].default_value = 0.02
        nt.links.new(coord.outputs["Object"], t.inputs["Vector"])
        nt.links.new(t.outputs["Color"], bsdf.inputs["Base Color"])
    elif kind == "tile":
        t = nt.nodes.new("ShaderNodeTexChecker")
        t.inputs["Color1"].default_value = base
        t.inputs["Color2"].default_value = tuple(min(1, c * 0.85) for c in base[:3]) + (1,)
        t.inputs["Scale"].default_value = 1.0
        nt.links.new(coord.outputs["Object"], t.inputs["Vector"])
        nt.links.new(t.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.35
    elif kind == "wood":
        t = nt.nodes.new("ShaderNodeTexWave")
        t.inputs["Scale"].default_value = 3.0
        t.inputs["Distortion"].default_value = 4.0
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = dark, base
        nt.links.new(coord.outputs["Object"], t.inputs["Vector"])
        nt.links.new(t.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    elif kind in ("concrete", "metal", "fabric", "asphalt", "ground", "plain"):
        t = nt.nodes.new("ShaderNodeTexNoise")
        t.inputs["Scale"].default_value = {"concrete": 6, "metal": 12, "fabric": 30, "asphalt": 25, "ground": 3, "plain": 2}[kind]
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = tuple(c * 0.8 for c in base[:3]) + (1,)
        ramp.color_ramp.elements[1].color = tuple(min(1, c * 1.1) for c in base[:3]) + (1,)
        nt.links.new(coord.outputs["Object"], t.inputs["Vector"])
        nt.links.new(t.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        if kind == "metal":
            bsdf.inputs["Metallic"].default_value = 0.8
            bsdf.inputs["Roughness"].default_value = 0.35
        if kind == "fabric":
            bsdf.inputs["Roughness"].default_value = 0.95
    else:
        bsdf.inputs["Base Color"].default_value = base
    return m
