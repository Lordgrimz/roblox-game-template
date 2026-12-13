---
name: blender-assets
description: Build Roblox models, props, modular pieces and VFX flipbooks in headless Blender. Fix mesh scale, rotation and triangle limits. Use for reskinning a mesh or generating a tileable material in Studio too. For whole-level layout and traversal use roblox-map.
---

# Blender assets

For a model that combines Sculta solids with Blender detail, or a revision after
finishing, read [Building with Sculta and Blender](references/sculta-workflow.md)
before splitting the work into parts.

Sources: Roblox Creator Docs "Blender", "General specifications" (modeling), "Importer",
"Particle emitters", "Usage guide for assets" (Open Cloud); Blender manual "Command Line
Arguments"; Blender's Python API docs.

Blender runs with no window (`-b`). You write a Python build script, run it, look at the rendered
preview, and fix the script until it looks right. The script is the source of truth and lives in
git. Its outputs (`blender/out/`) are gitignored and rebuilt on demand.

## Texture an existing asset in Studio

For a surface change alone, skip the Blender build and export steps. Identify the
target place and instance. Check which tools the connected Studio MCP exposes before
choosing a route. If the user only wants a plan, leave Studio and uploaded assets alone.

| Goal | Studio workflow |
|---|---|
| Reskin a MeshPart or Model | `generate_texture` replaces its target in place. Preview on a duplicate using its explicit `instance_path`. Set `keepExistingUv` when painted details must stay aligned with existing UVs. |
| Repeat a surface across Parts | `generate_material` creates a MaterialVariant. Set each test Part's `Material` to the returned base material and `MaterialVariant` to the returned name. Check the seam across two adjacent Parts. |
| Use an existing image | Reuse an accessible image asset ID. A reference from `store_image` is temporary. Use `upload_image` only when authorized to upload and verify the result renders on the target. |

Inspect at gameplay distance under the place's lighting. Check UV seams, scale and
readability. Changing the base material can also change friction, so retest walkable
surfaces. Keep the original until the result is accepted. If the tools are unavailable,
describe the manual Studio check and say which steps remain unverified.

## Blender setup check

```
blender --version
```

If that fails, Blender is not on PATH. On Windows the default install is
`C:\Program Files\Blender Foundation\Blender <version>\blender.exe`; ask the user to install it
(`winget install BlenderFoundation.Blender`) or add that folder to PATH. Do not install it yourself
without asking.

## The loop

1. Copy `blender/example_crate.py` to `blender/<asset>.py`. Keep the `sys.path` lines and
   `import roblox_assets`.
2. Build geometry with `bpy.data` and `bmesh`. Prefer them to `bpy.ops`: many operators need a
   UI context and fail or misbehave under `-b`.
3. End with `roblox_assets.export_fbx("<asset>")` then `roblox_assets.render_preview("<asset>")`.
4. Run from the repo root:
   `blender -b --factory-startup --python-exit-code 1 --python blender/<asset>.py`
   Arguments for your script go after `--`; read them from `sys.argv` after the `"--"` entry.
   Keep `--python-exit-code 1`: without it a script that raises still exits 0, and the PNG you
   open next is the stale one from the last good run.
5. Open `blender/out/<asset>.png` and look at it. Fix and rerun. Never report an asset done
   without having looked at its preview.
6. Tell the user how to bring it in (see "Into Studio" below). You cannot import into Studio
   from the command line.

**From a Sculta script** (see `sculta`). Write `blender/<asset>.sculta` in studs without
`unit()` or `units()`. Run `python scripts/sculta-to-fbx.py blender/<asset>.sculta` in
place of steps 1-4. The converter imports all named parts from the GLB, checks parts and
materials, merges split vertices where needed and rejects open meshes. On success, inspect
`blender/out/<asset>.png` and deliver the matching FBX as in steps 5-6. Earlier files can
remain after a failed run, so check the exit code first.

If Sculta is missing from PATH, you can run the sample with npm and Blender installed.
This downloads the pinned CLI into npm's cache if needed.

```sh
npm exec --yes --package=sculta-3d@0.4.6 -- python scripts/sculta-to-fbx.py blender/example_sculta_crate.sculta
```

`roblox_assets.py` already does the Roblox parts: an empty scene with Unit System None (1 Blender
unit = 1 stud), the FBX settings from Roblox's Blender guide (Apply Scalings: FBX Unit Scale,
Forward Z, Up Y, selected objects only, modifiers applied, textures embedded), checks that stop
the export when a mesh is over Roblox's triangle limit, inside out or flat (and warn on open
edges), and Cycles on CPU for renders (EEVEE also renders under `-b` but was 4x slower here).

## Roblox limits and rules

- **20,000 triangles per mesh**, counted after modifiers. Split a bigger model into several
  mesh objects; each becomes its own MeshPart.
- Geometry should be **watertight**, **quads where possible**, and **never zero thickness**:
  a wall is a box, not a plane. The export enforces volume; the preview cannot show inside-out
  faces, so a negative scale baked into a bmesh is caught there, not by looking.
- **Front faces Blender -Y.** The export maps Blender (x, y, z) to Roblox (-x, z, y), so -Y
  becomes the MeshPart's Front and Blender +X becomes Roblox -X.
- One mesh object = one MeshPart. Name objects clearly; the names carry into Studio.
- Model at real game scale in studs. A default character is about 5 studs tall; doors are
  about 7-8 studs tall, ceilings 10-12.
- Put each object's origin where it should pivot in Studio (the base center of a prop).
- Collision is set on the MeshPart in Studio (`CollisionFidelity`). For complex meshes, give
  players simple invisible Parts to collide with, or set the mesh to `Box`/`Hull`.

## What to build in Blender, and what not

| Want | Do |
|---|---|
| Props (crates, furniture, rocks, signs) | One script per prop, one mesh each |
| Rooms, buildings | Modular kit: wall, wall-with-door, floor tile, corner, stairs at a shared grid size (say 8 studs). Lay them out in Studio or from Luau, not as one giant mesh |
| A map or level | Use `roblox-map` for layout and traversal. Build modular pieces here and assemble them with Roblox Terrain and Parts. |
| VFX | Not meshes. Roblox effects are `ParticleEmitter`, `Beam` and `Trail` (see `roblox-performance`). Blender makes their textures: animate the effect, then `roblox_assets.render_flipbook("<name>", start, end, grid=8)` writes one transparent sprite sheet, frames left to right, top to bottom. Set the emitter's `FlipbookLayout` to the matching `Grid2x2`, `Grid4x4` or `Grid8x8`. `FlipbookMode = OneShot` plays the sheet once over each particle's `Lifetime`; `FlipbookFramerate` caps at 30. Clients low on memory turn flipbooks off, so the effect must still read as a still frame |
| Characters, creatures, organic or highly detailed models | Code-built geometry looks crude here. Prefer a free asset (Poly Haven is CC0; the script can import a downloaded `.glb`/`.fbx` and re-export) or ask the user to provide one |

## Into Studio

- **By hand (default):** Studio, File > Import 3D, pick `blender/out/<asset>.fbx`. Defaults
  match the export (Scale Unit: Stud, World Forward: Front, World Up: Top). "Import Only As
  Model" is on by default; "Merge Meshes" merges every MeshPart into one.
- **Colors:** a plain Blender material color does not come through. A crate exported with a
  brown Principled BSDF imported as grey Plastic (checked in Studio, December 2026). Set the
  MeshPart's `Color` and `Material` in Studio or from Luau, or give the mesh an image texture,
  which the FBX embeds.
- **Open Cloud (optional):** `python scripts/upload-asset.py blender/out/<asset>.fbx --name "<Name>"`
  uploads it as a Model package (20 MB limit) and prints the asset ID; `--asset-id <id>` uploads a
  new version; `--dry-run` sends nothing. Needs `ROBLOX_API_KEY` (Assets API, Read and Write) and
  `ROBLOX_CREATOR_USER_ID` or `ROBLOX_CREATOR_GROUP_ID`. Only run it when the user asks; the
  user inserts it from Toolbox > Inventory > My Packages. Roblox takes about 10-15 seconds to
  process a small FBX; the script waits (create and `--asset-id` update both checked, December 2026).
- **Keeping it in git:** the build script is what you commit. After importing, Studio holds the
  MeshPart. If the game needs it synced, save it from Studio as `.rbxm` into `assets/` (see
  "Studio versus git" in AGENTS.md).

## Checklist

- [ ] Script in `blender/`, outputs only in `blender/out/`
- [ ] Export passed: every mesh under 20,000 triangles, positive volume, no open-edge warnings
- [ ] Sized in studs; origin at the pivot
- [ ] Preview rendered and looked at
- [ ] User told how to import, with the FBX path, and which colors to set in Studio

## Optional: Blender's official MCP server

When the user has Blender open and wants you to work in that window, Blender Lab's MCP server
(see AGENTS.md) gives you its scene, viewport screenshots and a search over Blender's Python API
and manual docs. Use `search_api_docs` when unsure of a bpy call, with plain words or parameter
names (`fbx`, `apply_scale_options`): dotted paths like `export_scene.fbx` match nothing. For a
known dotted name use `get_python_api_docs`. Still keep the asset's build
script in `blender/`: what you do in a live session is not in git.
