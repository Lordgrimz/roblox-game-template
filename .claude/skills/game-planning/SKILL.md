---
name: game-planning
description: Plan a Roblox game, mode or major feature from the player loop through a playable prototype and playtest. Use for milestone plans, design tradeoffs and resuming a staged build. Skip for isolated implementation tasks and bug fixes.
---

# From a game idea to a playable test

If the user asks for a plan, deliver the plan without changing the game. For an
existing project, start with its rules, design decisions and current playable state.
Read the matching design principles where available. Keep the game's vocabulary.

## Decide what the first playtest should teach

- Describe one loop in player terms. What can the player see, choose and do? What
  feedback tells them the outcome, and how do they try again?
- Pick the biggest uncertainty. Turn it into an observable question. For example,
  can a new player find the next checkpoint after missing a jump without coaching?
- Separate evidence from assumptions. Link the rule, measurement or playtest that
  supports a claim. Label a proposed target as a target until it has been measured.

## Plan in playable steps

1. **First loop.** Use the smallest scene, input and feedback that let someone reach
   the outcome and restart. Include the server decision for shared outcomes. Use
   placeholder art unless appearance or readability is the question under test.
2. **Failure and recovery.** Exercise one likely failure, such as leaving mid-round,
   a missed checkpoint or a rejected action. Check what the next player sees and
   whether a second round starts cleanly.
3. **Presentation.** Test the riskiest screen or space at real play scale. Use
   `react-lua-ui` for screen mockups and `roblox-map` for world layout. Recheck
   the loop after the art pass, including the smallest supported screen.

For each step name the deliverable, how to test it and what result would change the
next step. Keep unrelated systems outside the first test. A plan alone grants no
permission to publish a place, upload assets or spend currency.

## Resume without duplicating project state

For a multi-session build, leave the last verified result, open question and next
test in the existing plan or handoff. Check the current tree before resuming.
When comparing parallel and solo work, include integration and rework time in both
totals. Use measured elapsed time and comparable tasks before claiming a speedup.
