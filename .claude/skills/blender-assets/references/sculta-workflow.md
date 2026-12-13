# Building a Roblox asset with Sculta and Blender

Use this workflow when an asset combines precise solids with Blender finishing, or
when a dimension is likely to change after the art pass. A single-tool prop can
stay in one tool. The converter alone is enough for an all-Sculta model.

## Assign each component a source

Before modeling, list each independently editable part, its owner, dimensions in
studs, pivot, attachment points and material name. Agree on Z up and a ground plane
at Z = 0. Use a stable origin for each repeatable module and check its grid spacing.

| Component | Source to edit | Keep stable across revisions |
|---|---|---|
| Housing, dial rim, bolt pattern | Sculta | Mount center, bore axis and part names |
| Wall bay, sill, frame | Sculta | Grid edge, opening and adjoining surfaces |
| Foliage, irregular rock, draped fabric | Blender | Root or contact point and silhouette |
| UVs, paint, labels, detail and final assembly | Blender | Material slots, attachment rules and source artwork |

Give exported parts and materials unique, stable names. Prefix temporary Sculta
cutters with `_`. Keep separate pieces separate when they need different pivots,
materials or later edits.

## Build in one direction

1. Write the solids in `blender/<asset>_core.sculta`. Use `sculta spec` to confirm
   syntax for the installed version. One default unit represents one stud.
2. Run `python scripts/sculta-to-fbx.py blender/<asset>_core.sculta`. Stop on
   failure. The converter automates strict scene export, GLB import, seam welding
   where needed, mesh checks and a core FBX and PNG. A previous pair may still
   exist after failure. Check the successful run's preview and dimensions.
3. Keep the Blender work in `blender/<asset>.py`. Start from a clean scene and
   import `blender/out/<asset>_core.fbx` with `bpy.ops.import_scene.fbx`. Resolve
   objects by name, fail on missing or ambiguous matches and check world-space
   dimensions. Derive mount positions from the imported geometry or fixed anchors.
   Reapply materials and UV operations by name and build the organic detail here.
4. Use `roblox_assets.shape_checks` on the **assembled** meshes. Require zero open
   edges, positive volume and at most 20,000 triangles per mesh. Call
   `roblox_assets.export_fbx("<asset>")` and `roblox_assets.render_preview("<asset>")`
   under a different name from the core. Run the script with
   `blender -b --factory-startup --python-exit-code 1 --python blender/<asset>.py`.
   Keep generated files in `blender/out/`.

## Revise without discarding the finish

Inspect the assembled PNG at play scale. Look for floating detail, hidden openings,
intersections and seams between modules. Feed a wrong width or cutout back to the
Sculta source. Correct the paint, foliage or placement in the Blender source.
Never send the finished assembly back through Sculta.

For example, widen a panel in the core, rebuild it, then rerun the unchanged Blender
script. Compare the before and after dimensions, part names, attachment positions and
materials. Check that a second build creates no duplicates. If the finish was made by
hand, keep an editable Blender master separate from the generated files. Replace only
the affected source mesh in a working copy and check modifiers, UVs and paint before
saving. A topology change may require a new unwrap or rebake. The converter cannot
preserve hand edits made directly to an output FBX.

Reimport the final FBX in a clean scene and check scale, orientation, pivots, mesh
health and material assignments. Verify collision, clearance, visibility and surface
appearance separately in Studio. Plain material colors can arrive grey. Report which
checks ran and which still require Studio.
