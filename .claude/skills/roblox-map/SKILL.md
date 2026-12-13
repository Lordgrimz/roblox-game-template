---
name: roblox-map
description: Design or review a Roblox level, lobby, arena or obstacle course. Use for greybox layouts, spawn fairness, route timing, jump reachability, sightlines and softlocks. Use blender-assets for an individual prop or modular piece.
---

# Roblox map layout and playability

## Establish what has to work

Read the game's movement settings, objective rules and spawn selection before choosing
dimensions. Identify the start, destination and required return or reset for each role
and phase. A drop into a checkpoint can be intentional. A drop into a lobby queue with
no exit can trap the player.

Use studs and seconds. Distinguish configured values from measured ones and assumptions.
Check avatar size, walk speed, jump mode, gravity and any special moves the route needs.
For a design review with missing numbers, describe the limit that needs testing.

## Block out the playable space

- Respect the project's existing map format. This template starts with a 512 by 512
  baseplate whose top is at Y = 0. Check for a floor underneath intended pits.
- Start with simple anchored geometry. Mark starts, exits, objectives and height changes.
  Check the view from player height before adding detail. Keep the same collision shapes
  through the art pass where possible.
- Keep Studio-owned world geometry outside Rojo-managed folders. For a versioned layout,
  follow `rojo-workflow` and use `CFrame` for placement. If generating a plan and a model,
  derive both from the same geometry so that a moved wall changes both.

## Check the layout

1. Draw a directed edge for each usable transition between walkable areas. Measure the
   narrowest clear width, overhead clearance and landing area. A drop may only work one
   way. Exclude moves the player has yet to unlock.
2. Follow those edges from **each** start to the goal. Work backwards from safe exits or
   resets to find reachable areas with no way out. If a bridge can close, repeat with its
   edges removed. Name the first blocked transition and the affected start.
3. Compare the shortest usable routes. On flat ground at constant speed, divide path
   length by speed. Include waits for moving platforms and doors. For example, a 48-stud
   path at 16 studs/s with a 2-second gate takes 5 seconds. A clear 64-stud path takes 4.
   Time jumps, turns and acceleration in play when the difference matters.
4. Check visibility separately from traversal. A gap can allow a clear view while blocking
   the avatar. Test the actual camera and interaction range from likely approach angles.
   In competitive maps also check opposing spawn views and access to the first objective.

## Verify in Studio

Use `testing` to play the relevant routes with the game's character and camera. Try the
tightest opening, miss a jump, respawn and repeat after dressing the map. Use multiple
clients when testing simultaneous spawns or shared doors. Report the route, conditions,
observed result and any remaining uncertainty. Label calculations as estimates when
Studio is unavailable. A successful Rojo build alone says nothing about traversal.
