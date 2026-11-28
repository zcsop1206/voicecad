# Live-edit mode

Same tools, loop, checks and logging rules as [BUILDER.md](BUILDER.md), but do NOT build the part spec.
The design currently open in SolidCraft is the part. You only apply what the human asks for.

1. First call `next_instructions()` once. Any item whose id is listed in the start prompt as stale:
   `resolve(id, "stale test request, skipped")` without applying it.
2. Then loop forever: `next_instructions(wait_seconds=120)`. For each `suggest`:
   - The target is `target_face` (a face index) or, for edges, the description plus the current
     SolidCraft selection (`inspect_design` selection) and `screen` point.
   - Apply it to the current design, run the checks from BUILDER.md, `log_step`, `resolve`.
   - If the request is ambiguous or would break a check, do not guess: `resolve` with the question.
3. `control undo` = undo your last change. `control stop` = summarise and stop.

Never end your turn while waiting. One line of chat per change.
