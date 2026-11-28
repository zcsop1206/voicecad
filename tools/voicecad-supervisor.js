// VoiceOS Studio only accepts node/npx/uvx/... launch commands, so this starts the Python supervisor.
// In Studio:  node C:\path\to\voicecad\tools\voicecad-supervisor.js   (use a path without spaces, e.g. the 8.3 short path)
const { spawn } = require("child_process");
const path = require("path");
const root = path.resolve(__dirname, "..");
const py = process.env.VOICECAD_PYTHON || "python";
const child = spawn(py, [path.join(root, "supervisor", "server.py")], { stdio: "inherit", cwd: root });
child.on("exit", (code) => process.exit(code ?? 0));
child.on("error", (err) => { console.error(err.message); process.exit(1); });
