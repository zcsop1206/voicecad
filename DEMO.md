# Demo: one spoken dimension

## Open

- VoiceOS, and the watcher already running from `~/voice-cursor-poc/watch_clipboard.swift`. It writes each button release to `~/Downloads/voiceos-captures/`.
- SolidCraft desktop (not the Chrome tab) with a part open. This Mac has SolidCraft 0.51.2 and the Sample Plate. The app was started with `--control 27878`. If you open it from the Dock instead, turn on Preferences → Assistant → Agents through MCP → Let AI agents connect.

## Start

```
.venv/bin/python tools/voice_edit.py
```

From `/Users/zicongqu/voicecad`. One-time setup if the venv is missing: `python3 -m venv .venv && .venv/bin/pip install "mcp>=1.10"`.

## 30 seconds

1. Look at the Sample Plate. Thickness is 8 mm.
2. Hold the VoiceOS key (fn), say “make this thinner”, and release.
3. The line `thickness = 6 mm` prints, and the plate rebuilds in the SolidCraft window.

Other phrases that map directly: “thicker”, “thinner by 3 mm”, “thickness 5 mm”, “width 70 mm”, “depth 40 mm”. “diameter 10 mm” changes a parameter whose name contains diameter, dia, or bore. The Sample Plate has none.

The screenshot is saved by the watcher and named in the result. It is not turned into a face pick: `select.set` needs a 3D point, and the image does not include one, so the current selection is left alone.
