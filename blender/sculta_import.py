"""Import a Sculta GLB, check it for Roblox and export it. Run by scripts/sculta-to-fbx.py:

    blender -b --factory-startup --python-exit-code 1 --python blender/sculta_import.py -- <glb> <name>

Writes the FBX and PNG beside the temporary GLB, or exits non-zero.
"""

import json
import os
import re
import struct
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bmesh  # noqa: E402
import bpy  # noqa: E402
import roblox_assets  # noqa: E402

# glTF stores a vertex once per normal and UV, so hard edges import as open seams. Merge
# vertices this close together (studs), and only in a mesh that has open edges.
MERGE_DISTANCE = 1e-6


def read_glb_json(path):
    with open(path, "rb") as f:
        magic, _, _ = struct.unpack("<4sII", f.read(12))
        length, kind = struct.unpack("<I4s", f.read(8))
        if magic != b"glTF" or kind != b"JSON":
            raise SystemExit(f"Not a binary glTF file: {path}")
        return json.loads(f.read(length))


def base_name(name):
    # Blender renames a clash "Name.001".
    return re.sub(r"\.\d{3}$", "", name)


def main():
    glb, name = sys.argv[sys.argv.index("--") + 1 :][:2]
    gltf = read_glb_json(glb)
    want_parts = Counter(n.get("name", "") for n in gltf.get("nodes", []) if "mesh" in n)
    want_materials = {m.get("name", "") for m in gltf.get("materials", [])}
    if not want_parts:
        raise SystemExit("The GLB has no mesh parts.")

    roblox_assets.new_scene()
    bpy.ops.import_scene.gltf(filepath=glb)
    objects = roblox_assets.mesh_objects()

    got_parts = Counter(base_name(obj.name) for obj in objects)
    if got_parts != want_parts:
        raise SystemExit(f"Parts changed on import: GLB {dict(want_parts)}, Blender {dict(got_parts)}")
    got_materials = {base_name(m.name) for obj in objects for m in obj.data.materials if m}
    if got_materials != want_materials:
        raise SystemExit(f"Materials changed on import: GLB {want_materials}, Blender {got_materials}")
    print(f"PARTS {sorted(want_parts)}  MATERIALS {sorted(want_materials)}")

    checks = roblox_assets.shape_checks(objects)
    for mesh in {obj.data for obj in objects if checks[obj.name][0]}:
        bm = bmesh.new()
        bm.from_mesh(mesh)
        before = len(bm.verts)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=MERGE_DISTANCE)
        print(f"MERGED {mesh.name}: {before - len(bm.verts)} split vertices")
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()

    still_open = {n: e for n, (e, _) in roblox_assets.shape_checks(objects).items() if e}
    if still_open:
        raise SystemExit(f"Not watertight after merging split vertices (open edges): {still_open}")

    roblox_assets.OUT_DIR = os.path.dirname(os.path.abspath(glb))
    roblox_assets.export_fbx(name, objects)
    roblox_assets.render_preview(name, objects)


main()
