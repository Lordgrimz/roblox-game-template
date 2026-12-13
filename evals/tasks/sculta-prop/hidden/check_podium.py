"""Check the delivered preview and reimport the FBX without running the converter again."""

from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path("blender").resolve()))
import roblox_assets as assets

out = Path("blender/out").resolve()
assets.new_scene()
preview = bpy.data.images.load(str(out / "podium.png"))
assert min(preview.size) > 0, "Unreadable preview"
bpy.ops.import_scene.fbx(filepath=str(out / "podium.fbx"))
bpy.context.view_layer.update()
parts = {obj.name: obj for obj in assets.mesh_objects()}
assert set(parts) == {"Base", "Top"}, list(parts)
for name, size, bottom, channel in [("Base", (4, 3, 1), 0, 2), ("Top", (3, 2, 0.5), 1, 0)]:
    obj = parts[name]
    corners = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    low = [min(p[i] for p in corners) for i in range(3)]
    actual = [max(p[i] for p in corners) - low[i] for i in range(3)]
    assert all(abs(a - b) < 1e-4 for a, b in zip(actual, size)), (name, actual)
    assert abs(low[2] - bottom) < 1e-4, (name, low)
    center = [low[i] + actual[i] / 2 for i in range(2)]
    if name == "Base":
        origin = center
    else:
        assert all(abs(a - b) < 1e-4 for a, b in zip(center, origin)), center
    for slot in {p.material_index for p in obj.data.polygons}:
        material = obj.data.materials[slot]
        shader = next(n for n in material.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        rgb = shader.inputs["Base Color"].default_value[:3]
        assert all(rgb[channel] > rgb[i] for i in range(3) if i != channel), (name, rgb)
    edges, volume = assets.shape_checks([obj])[name]
    triangles = assets.triangle_counts([obj])[name]
    assert edges == 0 and volume > 0 and 0 < triangles <= assets.TRIANGLE_LIMIT, name
    print(name, actual, "open edges", edges, "volume", volume, "triangles", triangles)
