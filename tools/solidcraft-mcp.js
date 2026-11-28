// Starts SolidCraft's MCP server (auto-bridges to the open SolidCraft window) for VoiceOS Studio.
// In Studio:  node C:\path\to\voicecad\tools\solidcraft-mcp.js
const { spawn } = require("child_process");
const path = require("path");
const exe = process.env.SOLIDCRAFT_CLI ||
  path.join(process.env.LOCALAPPDATA || "", "Programs", "SolidCraft", "solidcraft-cli.exe");
const child = spawn(exe, ["mcp"], { stdio: "inherit" });
child.on("exit", (code) => process.exit(code ?? 0));
child.on("error", (err) => { console.error(err.message); process.exit(1); });
