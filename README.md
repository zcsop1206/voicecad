# voicecad

Hardware has much higher stakes than software. Not getting it right the first time is much costlier.
Verifying AI-accelerated designs is also much harder: errors and manufacturability problems hide in a
finished design.

voicecad lets you verify, document and suggest changes **while** an AI builds the part. You watch it
model in SolidCraft, speak to it through VoiceOS, and point at what you mean with the mouse. Every step
is checked, logged and committed.

## How it works

```
VoiceOS (voice + on-screen marks) ──► supervisor MCP ◄── builder agent (Claude Code)
          │                         suggest_change · comment             │
          │                         control · status · log               │
          └────────── both connected to SolidCraft MCP (live window) ────┘
```

- **Commands**: VoiceOS Agent Mode calls the supervisor (`suggest_change`, `comment`, `control`, `status`).
- **Spoken context**: the person's words go into the design log verbatim and to the builder as context.
- **Spatial context**: VoiceOS captures the screen with the person's mark; its agent resolves the mark to
  an exact SolidCraft face (`ui.pick`, `body_topology`), highlights it (`select.set`) and confirms before
  sending the change.
- **Builder**: models one feature per step from a spec ([builder/BUILDER.md](builder/BUILDER.md)), checks it
  with SolidCraft `measure` (min wall, hole clearance, printer fit), logs it, and stops for the human when
  a check fails.
- **Record**: [log/design-log.md](log/design-log.md) plus one git commit per step.

## Setup (Windows)

1. Install [SolidCraft v0.51.2](https://github.com/tangency-labs/solidcraft/releases/tag/v0.51.2)
   (the x64 .msi installs per user to `%LOCALAPPDATA%\Programs\SolidCraft`). Start the app.
   `solidcraft-cli mcp` finds the running window by itself, so agents edit the document you are watching.
2. `pip install "mcp>=1.10"` (the server supports mcp 1.x and 2.x).
3. Builder: the SolidCraft installer registers a `solidcraft` MCP server for Claude Code; if it didn't,
   `claude mcp add solidcraft -- "%LOCALAPPDATA%\Programs\SolidCraft\solidcraft-cli.exe" mcp`.
   From this folder run `claude "Read builder/BUILDER.md and build the part."` and approve the
   `supervisor` server when asked (`.mcp.json` registers it).
4. VoiceOS: in Studio add two custom MCP servers by launch command:
   - `python <path-to-repo>\supervisor\server.py`
   - `%LOCALAPPDATA%\Programs\SolidCraft\solidcraft-cli.exe mcp` (use the full expanded path)

## Run locally (macOS)

VoiceOS does not listen on a port. The running app (`/Applications/VoiceOS.app`) starts this supervisor over stdio, and its PATH is only `/usr/bin:/bin`, so a bare `python` will not see Homebrew.

```
python3 -m venv .venv && .venv/bin/pip install "mcp>=1.10"
```

In VoiceOS: Settings → Integrations → Custom Integrations → Add. Name it `voicecad`. Launch command (absolute path):

```
/bin/sh <path-to-repo>/tools/voiceos.sh
```

That process is the supervisor (`suggest_change`, `comment`, `control`, `status`). For the Mac demo that edits the open SolidCraft desktop model from a VoiceOS release, see [DEMO.md](DEMO.md).

## Honest notes

- The 0.8 mm upright wall in the spec is a planted mistake so the demo has a real catch to show.
- Pinned to SolidCraft v0.51.2: its MCP command schemas are not stable across releases.
- Built in an afternoon at Terminal X26.
