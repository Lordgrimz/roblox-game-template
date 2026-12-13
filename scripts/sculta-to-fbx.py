"""Convert a Sculta script into a Roblox-ready FBX and a preview PNG.

    python scripts/sculta-to-fbx.py blender/example_sculta_crate.sculta [--name NAME]

Write the script in studs: 1 Sculta unit = 1 stud. Do not call units(); the GLB would then be
rescaled to metres. Sculta is Z-up, like Blender, and the FBX export turns Z into Roblox's Y.

Steps: Sculta writes a strict multi-part GLB (--scene) to a temp folder, then headless Blender
(blender/sculta_import.py) imports it, checks that every named part and material came through,
merges split vertices on meshes that need it, runs the Roblox checks in roblox_assets.py and
writes blender/out/<name>.fbx and blender/out/<name>.png after both files are ready.

Finds Sculta with --sculta, $SCULTA or PATH (`npm i -g sculta-3d`; Windows npm .cmd shims work),
and Blender with --blender, $BLENDER or PATH. load() paths in the script must be absolute,
because Sculta runs in the temp folder.
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "blender", "out")
IMPORTER = os.path.join(ROOT, "blender", "sculta_import.py")


def find_tool(explicit, env, name, hint):
    path = explicit or os.environ.get(env) or shutil.which(name)
    if not path or not os.path.isfile(path):
        sys.exit(f"ERROR: {name} not found. {hint} Or pass --{name} <path> or set {env}.")
    return os.path.abspath(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("script", help="Sculta-Pipe file, in studs")
    parser.add_argument("--name", help="output name in blender/out/ (default: the script's stem)")
    parser.add_argument("--sculta", help="Sculta CLI path")
    parser.add_argument("--blender", help="Blender executable path")
    args = parser.parse_args()

    script = os.path.abspath(args.script)
    if not os.path.isfile(script):
        sys.exit(f"ERROR: no such file: {script}")
    with open(script, encoding="utf-8-sig") as f:
        source = f.read()
    if re.search(r"^[^#\n]*\bunits?\s*\(", source, re.MULTILINE):
        sys.exit("ERROR: remove unit(...) or units(...). Write the script in studs (1 unit = 1 stud).")

    name = args.name or os.path.splitext(os.path.basename(script))[0]
    if not re.fullmatch(r"[\w-][\w -]*", name) or name.endswith(" "):
        sys.exit(f"ERROR: choose a simple filename with --name, received {name!r}")
    sculta = find_tool(args.sculta, "SCULTA", "sculta", "Install it with `npm i -g sculta-3d`.")
    blender = find_tool(args.blender, "BLENDER", "blender", "Install Blender 4.2+ and add it to PATH.")

    os.makedirs(OUT_DIR, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="sculta-", dir=OUT_DIR) as tmp:
        # Keep user paths off the Windows npm shim's command line.
        result = subprocess.run(
            [sculta, "eval", "--strict", "--scene", "--out", "scene.glb", "-"],
            input=source.encode("utf-8"),
            cwd=tmp,
        )
        glb = os.path.join(tmp, "scene.glb")
        if result.returncode or not os.path.isfile(glb) or not os.path.getsize(glb):
            sys.exit(f"ERROR: Sculta did not produce a usable GLB (exit {result.returncode}).")

        result = subprocess.run(
            [blender, "-b", "--factory-startup", "--python-exit-code", "1",
             "--python", IMPORTER, "--", glb, name],
            stdin=subprocess.DEVNULL,
        )
        if result.returncode:
            sys.exit(f"ERROR: Blender import or checks failed (exit {result.returncode}).")
        outputs = [f"{name}.fbx", f"{name}.png"]
        for filename in outputs:
            path = os.path.join(tmp, filename)
            if not os.path.isfile(path) or not os.path.getsize(path):
                sys.exit(f"ERROR: Blender did not write {filename}.")
        for filename in outputs:
            os.replace(os.path.join(tmp, filename), os.path.join(OUT_DIR, filename))

    for filename in outputs:
        print(f"WROTE {os.path.join(OUT_DIR, filename)}")


if __name__ == "__main__":
    main()
