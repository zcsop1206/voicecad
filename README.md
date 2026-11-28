# voicecad

Hardware has much higher stakes than software. Not getting it right the first time is much costlier.
Verifying AI-accelerated designs is also much harder: errors and manufacturability problems hide in a
finished design.

voicecad lets you verify, document and suggest changes **while** an AI builds the part. You watch it
model in SolidCraft, speak to it through VoiceOS, and point at what you mean with the mouse. Every step
is checked, logged and committed, and a floating panel keeps your documents, research and projects in
view.

## How it works

```
VoiceOS (voice + on-screen marks) ──► supervisor MCP ◄── builder agent (Claude Code)
   │   suggest_change · document · research            next_instructions · log_step
   │   set_project · comment · control · status        resolve
   └── SolidCraft MCP, read-only gate (look, pick, select) ──┐
                                   builder: full SolidCraft MCP (live window) ┘
```

- **You speak once.** VoiceOS Agent Mode takes your words plus the screen with your mark on it, picks
  the exact face or edge in SolidCraft (`view.pick`, `select.set`), and hands the change to the builder
  with `suggest_change`. No confirmation round-trips: the call waits for the builder and VoiceOS tells
  you what was done.
- **The builder owns every edit.** VoiceOS reaches SolidCraft only through a read-only gate
  ([tools/solidcraft-mcp.js](tools/solidcraft-mcp.js)); design edits are refused there and routed to the
  builder, which applies them, re-checks the part and logs the result.
- **Checks after every step** with SolidCraft `measure` / `body_topology`: minimum wall (FDM, >= 1.2 mm),
  ISO 273 hole clearance, printer fit, closed solids and body interference. A failed check stops the
  builder until you tell it what to do.
- **Documents, research, projects.** "Document …" saves to Documents (tables welcome, e.g. a BoM).
  Research questions are saved with findings and sources. "New project: …" groups everything after it.
- **Record.** `log/events.jsonl` (machine readable), `log/design-log.md`, a screenshot and a git commit
  per step.

## The panel

`python tools/panel_server.py`, then `tools/float_panel.ps1` opens it as a small always-on-top window
next to SolidCraft (no address bar or tabs). Three tabs: **Documents**, **Research**, **Projects**. Each
project page shows its full VoiceOS conversation (read-only from VoiceOS's local history), the design
steps with their check tables and screenshots, and its documents and research.

## Modes

- **Spec build**: `claude "Read builder/BUILDER.md and build the part."` builds the L-bracket spec step by
  step (with a planted 0.8 mm wall for the checks to catch).
- **Live edit**: `claude "Read builder/LIVE.md and builder/BUILDER.md, then run live-edit mode."` builds
  nothing on its own and applies whatever you ask for to the open design (e.g. "create a new part",
  "import an ESP32 model", "make a housing around this with a removable lid").

## Setup (Windows)

1. Install [SolidCraft v0.51.2](https://github.com/tangency-labs/solidcraft/releases/tag/v0.51.2)
   (the x64 .msi installs per user to `%LOCALAPPDATA%\Programs\SolidCraft`) and start it.
   `solidcraft-cli mcp` attaches to the running window, so agents edit the document you are watching.
2. `pip install "mcp>=1.10"` (the server supports mcp 1.x and 2.x).
3. Builder: the SolidCraft installer registers a `solidcraft` MCP server for Claude Code; if not,
   `claude mcp add solidcraft -- "%LOCALAPPDATA%\Programs\SolidCraft\solidcraft-cli.exe" mcp`.
   Approve the `supervisor` server from `.mcp.json` when Claude Code asks.
4. VoiceOS: add two custom MCP servers, both `node` launchers (Studio only accepts
   `npx/uvx/bunx/pnpx/node/deno/docker`; use a path without spaces, e.g. the 8.3 short path):
   - `node C:\path\to\voicecad\tools\voicecad-supervisor.js`
   - `node C:\path\to\voicecad\tools\solidcraft-mcp.js`

   If Studio doesn't save them, quit VoiceOS and add them to `%APPDATA%\VoiceOS\config.json` under
   `customMcpServers` (`{id, name, transport: "stdio", command: "node", args: [...], enabled: true}`).
   To skip confirmation cards set `integrationConfirmModes["custom_mcp:<id>"] = "off"`.
5. Use **Agent Mode** (default Left Ctrl + Left Alt), not dictation, while SolidCraft is in front:
   dictated letters act as SolidCraft shortcuts.

## Honest notes

- The 0.8 mm upright wall in the spec is a planted mistake so the demo has a real catch to show.
- Pinned to SolidCraft v0.51.2: its MCP command schemas are not stable across releases.
- The ESP32-WROOM-32 model used in testing comes from KiCad's bundled 3D library (CC BY-SA 4.0 with
  the KiCad libraries exception); it is not stored in this repo.
- Built in an afternoon at Terminal X26.
