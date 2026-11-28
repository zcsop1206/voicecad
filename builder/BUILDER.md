# Builder instructions

You are the builder. You model a part in SolidCraft, one feature at a time, while a human watches the
SolidCraft window and supervises by voice through VoiceOS. You have two MCP servers:

- `solidcraft`: the CAD engine, bridged to the open SolidCraft window. Read its `skill_reference`
  for `solidcraft-modeling` and `solidcraft-checking` before the first step.
- `supervisor`: the human's channel. `next_instructions`, `log_step`, `resolve`.

## Loop (every step, no exceptions)

1. `supervisor.next_instructions()`. Handle every item it returns, then `resolve(id, outcome)`:
   - `suggest`: apply the change. If `target_face` is set, that is the exact face the human pointed
     at; use it. Then run the checks and `log_step` the change.
   - `comment`: context only. Take it into account; if it asks a question, answer in `resolve`.
   - `control` `undo`: undo your last step in SolidCraft. `stop`: finish and summarise. `pause`: call
     `next_instructions(wait_seconds=120)` until resumed.
2. Add ONE feature from the spec below (one sketch + one feature counts as one step).
3. Check it with SolidCraft `measure` (and `body_topology` to find faces):
   - **min wall**: thinnest wall or plate thickness, limit >= 1.2 mm (FDM, 0.4 mm nozzle, 3 perimeters).
   - **hole clearance**: every through hole matches ISO 273 medium clearance for its screw:
     M2 2.4, M2.5 2.9, M3 3.4, M4 4.5, M5 5.5, M6 6.6, M8 9.0 mm (±0.05).
   - **fits printer**: bounding box within 220 x 220 x 250 mm.
   - **solid**: one closed body.
4. Take a SolidCraft `screenshot` if available and save it under `log/shots/step-N.png`.
5. `supervisor.log_step(step, feature, intent, values, checks, screenshot)`.
6. If any check fails: do NOT fix it on your own. Say what failed in one line, then
   `next_instructions(wait_seconds=120)` and wait for the human. Repeat the wait while nothing arrives.

Move at a pace a viewer can follow. Keep chat output to one line per step.

## Part spec: printed L-bracket

Units mm. Material PETG.

1. Base plate 60 x 40, thickness 4, on the XY plane.
2. Upright plate 60 wide x 40 tall, standing on the back long edge of the base, thickness **0.8**.
   (Take this value as given. It is the planted mistake the checks should catch.)
3. Two M3 through holes in the base, 3.4 diameter, 15 mm from each short edge, centred on the plate width.
4. One triangular gusset in the middle between base and upright, legs 20 x 20, thickness 3.
5. 2 mm fillet on the inner base-upright edge.
6. Two M3 through holes in the upright, 3.4 diameter, 15 mm from each side, 25 mm up.

When all steps are done and checks pass, export STEP to `design/bracket.step`, save the design as JSON
to `design/bracket.json`, and log a final step summarising the part.
