# Demo: VoiceOS drives the open SolidCraft window

VoiceOS's own model calls SolidCraft. There is no phrase list and no Cursor agent in between.

## Open

- SolidCraft desktop, with the Sample Plate (or your part) in front. This session is listening on `127.0.0.1:27878` because it was started with `--control 27878`. If you open the app from the Dock, turn on Preferences → Assistant → Agents through MCP → Let AI agents connect. The wrapper reads `~/Library/Application Support/SolidCraft/control/current.port` and falls back to 27878.

## Add it in VoiceOS

Settings → Integrations → Custom Integrations → Add.

- Name: `solidcraft`
- Launch command:

```
/bin/sh /Users/zicongqu/voicecad/tools/solidcraft-mcp.sh
```

VoiceOS's PATH is only `/usr/bin:/bin`, so the command has to be that absolute `/bin/sh` line. The script runs `/Users/zicongqu/.local/bin/solidcraft-cli mcp --connect 127.0.0.1:<port>`.

## Say

Hold the VoiceOS key, look at the boss in the middle of the Sample Plate, and say “make this cylinder taller.” VoiceOS's model should read `skill_reference` first, then change the Boss extrude distance (`d7`, 14 mm on the sample) through `execute` `parameters.change` or `timeline.edit`.

The button-release watcher under `~/Downloads/voiceos-captures` is not this path. Do not start `tools/voice_edit.py`.
