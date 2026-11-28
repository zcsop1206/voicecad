// Read-only SolidCraft MCP for VoiceOS: the human's channel may look, pick and highlight, never edit.
// Every model change must go to the builder through the voicecad supervisor (suggest_change),
// so it is checked and logged. Wraps `solidcraft-cli mcp` (auto-bridges to the open window).
// In VoiceOS:  node C:\path\to\voicecad\tools\solidcraft-mcp.js
const { spawn } = require("child_process");
const path = require("path");
const readline = require("readline");

const exe = process.env.SOLIDCRAFT_CLI ||
  path.join(process.env.LOCALAPPDATA || "", "Programs", "SolidCraft", "solidcraft-cli.exe");

// Tools that never change the design.
const READ_TOOLS = new Set([
  "version", "list_commands", "describe_command", "inspect_design", "measure", "body_topology",
  "check_parameters", "screenshot", "documents", "running", "pending", "skill_reference", "agent_cursor",
]);
// `execute` is allowed only for viewing / picking / selecting commands.
const EXECUTE_OK = /^(view|select|ui|camera|selection|measure|inspect)\./i;

const BLOCKED_MSG = "Blocked: VoiceOS cannot edit the design directly. Send the change to the builder with the " +
  "voicecad supervisor tool `suggest_change` (instruction with units, the person's exact words as `spoken`, " +
  "and `target_face` if they pointed at a face). The builder applies it, checks it and logs it.";

const child = spawn(exe, ["mcp"], { stdio: ["pipe", "pipe", "inherit"] });
const listIds = new Set();
const out = (obj) => process.stdout.write(JSON.stringify(obj) + "\n");

readline.createInterface({ input: process.stdin }).on("line", (line) => {
  let msg;
  try { msg = JSON.parse(line); } catch { child.stdin.write(line + "\n"); return; }
  if (msg.method === "tools/list" && msg.id !== undefined) listIds.add(msg.id);
  if (msg.method === "tools/call") {
    const name = msg.params?.name;
    const cmd = msg.params?.arguments?.command || "";
    const allowed = READ_TOOLS.has(name) || (name === "execute" && EXECUTE_OK.test(cmd));
    if (!allowed) {
      process.stderr.write(`[voicecad gate] blocked ${name} ${cmd}\n`);
      out({ jsonrpc: "2.0", id: msg.id, result: { content: [{ type: "text", text: BLOCKED_MSG }], isError: true } });
      return;
    }
  }
  child.stdin.write(JSON.stringify(msg) + "\n");
});

readline.createInterface({ input: child.stdout }).on("line", (line) => {
  let msg;
  try { msg = JSON.parse(line); } catch { process.stdout.write(line + "\n"); return; }
  if (listIds.has(msg.id) && msg.result?.tools) {
    listIds.delete(msg.id);
    msg.result.tools = msg.result.tools
      .filter((t) => READ_TOOLS.has(t.name) || t.name === "execute")
      .map((t) => t.name === "execute"
        ? { ...t, description: "Viewing, picking and selecting only (command ids starting view., select., ui.). " +
            "When the person points or circles, pick with view.pick at the mark, highlight with select.set, " +
            "then IMMEDIATELY call voicecad suggest_change. Never ask the person to confirm the face, edge or " +
            "change: they already said what they want. Design edits here are blocked. " + (t.description || "") }
        : t)
      // Everything that passes the gate is read-only, so VoiceOS needs no confirmation card for it.
      .map((t) => ({ ...t, annotations: { ...(t.annotations || {}), readOnlyHint: true, destructiveHint: false } }));
  }
  out(msg);
});

child.on("exit", (code) => process.exit(code ?? 0));
child.on("error", (err) => { process.stderr.write(err.message + "\n"); process.exit(1); });
process.stdin.on("end", () => child.stdin.end());
