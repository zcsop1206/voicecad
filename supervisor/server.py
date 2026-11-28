"""voicecad supervisor: the channel between the human (via VoiceOS) and the AI builder.

Both VoiceOS and the builder start their own copy of this server over stdio, so all
state lives in one append-only file (log/events.jsonl) that every copy reads.

Human side (VoiceOS Agent Mode): suggest_change, comment, control, status.
Builder side (Claude Code):      next_instructions, log_step, resolve.
"""

from __future__ import annotations

import json
import os
import subprocess
import time
import uuid
from datetime import datetime
from pathlib import Path

try:  # mcp 2.x
    from mcp.server.mcpserver import MCPServer as FastMCP
except ImportError:  # mcp 1.x
    from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations

# VoiceOS shows a confirmation card for custom tools unless they are marked read-only.
# Only suggest_change (a design change) should ask; notes, steering and status should be instant.
NO_CARD = ToolAnnotations(readOnlyHint=True, destructiveHint=False)

ROOT = Path(os.environ.get("VOICECAD_HOME", Path(__file__).resolve().parent.parent))
LOG_DIR = ROOT / "log"
EVENTS = LOG_DIR / "events.jsonl"
DESIGN_LOG = LOG_DIR / "design-log.md"
COMMIT = os.environ.get("VOICECAD_COMMIT") == "1"
WAIT_FOR_BUILDER_S = float(os.environ.get("VOICECAD_WAIT", "25"))

mcp = FastMCP("voicecad-supervisor")


# ---------- event store ----------

def _now() -> str:
    return datetime.now().strftime("%H:%M:%S")


DEFAULT_PROJECT = os.environ.get("VOICECAD_DEFAULT_PROJECT", "L-bracket")


def _current_project() -> str:
    name = DEFAULT_PROJECT
    for e in _events():
        if e.get("type") == "project":
            name = e.get("name") or name
    return name


def _append(event: dict) -> dict:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    project = event.get("name") if event.get("type") == "project" else _current_project()
    event = {"t": _now(), "ts": round(time.time(), 3), "project": project, **event}
    with EVENTS.open("a", encoding="utf-8") as f:
        f.write(json.dumps(event, ensure_ascii=False) + "\n")
    return event


def _events() -> list[dict]:
    if not EVENTS.exists():
        return []
    out = []
    for line in EVENTS.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return out


def _state() -> dict:
    items: dict[str, dict] = {}
    paused = False
    last_step = None
    for e in _events():
        kind = e.get("type")
        if kind in ("suggest", "comment", "control"):
            items[e["id"]] = {**e, "delivered": False, "resolved": None}
            if kind == "control" and e.get("action") == "pause":
                paused = True
            if kind == "control" and e.get("action") in ("resume", "stop"):
                paused = False
        elif kind == "delivered":
            for i in e.get("ids", []):
                if i in items:
                    items[i]["delivered"] = True
        elif kind == "resolved":
            if e.get("id") in items:
                items[e["id"]]["resolved"] = e.get("outcome")
        elif kind == "step":
            last_step = e
    return {"items": items, "paused": paused, "last_step": last_step}


def _md(text: str) -> None:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    new = not DESIGN_LOG.exists()
    with DESIGN_LOG.open("a", encoding="utf-8") as f:
        if new:
            f.write("# Design log\n\nWritten as the part is built: what the AI did, what was checked, what the human said.\n\n")
        f.write(text.rstrip() + "\n\n")


def _commit(message: str) -> None:
    if not COMMIT:
        return
    try:
        subprocess.run(["git", "add", "log", "design"], cwd=ROOT, check=False, capture_output=True)
        subprocess.run(["git", "commit", "-q", "-m", message], cwd=ROOT, check=False, capture_output=True)
    except OSError:
        pass


def _target_text(target_face: int | None, target_desc: str) -> str:
    bits = []
    if target_face is not None:
        bits.append(f"face {target_face}")
    if target_desc:
        bits.append(target_desc)
    return " / ".join(bits) if bits else "no target"


# ---------- human side (VoiceOS) ----------

@mcp.tool(annotations=NO_CARD)
def suggest_change(instruction: str, spoken: str, target_face: int | None = None,
                   target_desc: str = "", screen_x: float | None = None,
                   screen_y: float | None = None) -> str:
    """Send a design change from the human to the AI builder.

    Use when the person asks to change the part ("thicken this to 2 mm", "make the holes M4").
    If they point at something (a circle or mark on screen, or 'this'/'here'), find the exact
    face or edge in SolidCraft (`view.pick` at the mark, or `body_topology`), highlight it with
    `select.set`, then call this tool straight away. Do NOT ask the person to confirm the face or
    the change: they said what they want. Only ask if the request is truly impossible to place.
    The call waits for the builder and returns what it did; tell the person that result.

    This is the ONLY way to change the design; never edit SolidCraft directly.
    Units: CAD changes here are in millimetres. If the transcript says "cm" for a small wall or hole
    change, it was almost certainly "mm": say the value back in mm when you confirm.

    instruction: the change in plain engineering terms, with units.
    spoken: the person's ORIGINAL request, verbatim, for the design log (e.g. "thicken this to two
      millimetres"), never their confirmation ("yes", "do it").
    target_face: SolidCraft face index the change applies to, if any.
    target_desc: short description of the target ("upright wall", "both mounting holes").
    screen_x, screen_y: centre of the person's mark on screen, in pixels, if known.
    """
    e = _append({"type": "suggest", "id": uuid.uuid4().hex[:6], "instruction": instruction,
                 "spoken": spoken, "target_face": target_face, "target_desc": target_desc,
                 "screen": [screen_x, screen_y] if screen_x is not None else None})
    _md(f"**{e['t']} human, change request** ({_target_text(target_face, target_desc)})  \n"
        f"> \"{spoken}\"  \n"
        f"Sent to builder as: {instruction}")
    # Wait for the builder so the person hears the result, not "queued".
    deadline = time.time() + WAIT_FOR_BUILDER_S
    while time.time() < deadline:
        r = _state()["items"].get(e["id"], {}).get("resolved")
        if r:
            return f"Done: {r}"
        time.sleep(0.5)
    seen = _state()["items"].get(e["id"], {}).get("delivered")
    return ("The builder is applying it now; it will show in SolidCraft in a few seconds."
            if seen else "Sent to the builder; it will apply it as soon as it finishes its current step.")


@mcp.tool(annotations=NO_CARD)
def comment(text: str, spoken: str, target_face: int | None = None, target_desc: str = "") -> str:
    """Record a short note, reason or observation for the BUILDER (context, not a change).
    For anything the person wants documented use `document`; for research results use `research`.
    It goes into the design log and is passed to the builder. Use for 'note that...', 'the reason is...',
    'remember we print in PETG', and for questions the builder should answer in the log.

    text: the note, cleaned up. spoken: the person's words verbatim.
    """
    e = _append({"type": "comment", "id": uuid.uuid4().hex[:6], "text": text, "spoken": spoken,
                 "target_face": target_face, "target_desc": target_desc})
    _md(f"**{e['t']} human, note** ({_target_text(target_face, target_desc)})  \n> \"{spoken}\"")
    return f"Noted ({e['id']})."


@mcp.tool(annotations=NO_CARD)
def document(title: str, text: str, spoken: str) -> str:
    """Save something the person wants documented. Use whenever they say document, record, write
    down, log, note for the record, make a table / bill of materials / spec / summary of changes.
    Write the full content in `text` (markdown tables welcome, e.g. a BoM with part, qty, value,
    source). It appears under Documents in the voicecad panel and in the current project.

    title: short name ("Microphone BoM", "Last two changes"). spoken: their words, verbatim.
    """
    e = _append({"type": "document", "id": uuid.uuid4().hex[:6], "title": title, "text": text,
                 "spoken": spoken})
    _md(f"**{e['t']} document: {title}**  \n> \"{spoken}\"\n\n{text}")
    return f"Saved to Documents as \"{title}\" in project {e['project']}."


@mcp.tool(annotations=NO_CARD)
def research(topic: str, findings: str, sources: list[str], spoken: str) -> str:
    """Save research results. Call this after EVERY research question (look up, find out, what is
    the typical..., compare, which part should...), even if the person did not ask to save it:
    do the research with your own web tools first, then put the answer here. Say plainly what was
    and was not verified. It appears under Research in the voicecad panel and in the project.

    topic: the question in a few words. findings: the answer (markdown ok). sources: URLs.
    spoken: their words, verbatim.
    """
    e = _append({"type": "research", "id": uuid.uuid4().hex[:6], "topic": topic,
                 "findings": findings, "sources": sources or [], "spoken": spoken})
    src = "\n".join(f"- {s}" for s in sources or [])
    _md(f"**{e['t']} research: {topic}**  \n> \"{spoken}\"\n\n{findings}\n\n{src}")
    return f"Saved to Research as \"{topic}\" in project {e['project']}."


@mcp.tool(annotations=NO_CARD)
def set_project(name: str, spoken: str = "") -> str:
    """Start or switch the current project ("let's make a microphone", "back to the bracket",
    "new project: drone arm"). Everything afterwards (changes, documents, research, conversation)
    is grouped under this project in the voicecad panel. Use a short name ("Microphone")."""
    name = name.strip() or DEFAULT_PROJECT
    _append({"type": "project", "id": uuid.uuid4().hex[:6], "name": name, "spoken": spoken})
    _md(f"## Project: {name}")
    return f"Current project is now {name}."


@mcp.tool(annotations=NO_CARD)
def control(action: str, spoken: str = "") -> str:
    """Steer the builder: action is one of 'pause', 'resume', 'undo' (revert the last step), 'stop'.
    'undo' and 'stop' are handled by the builder at its next check-in; 'pause' holds it there.
    """
    action = action.strip().lower()
    if action not in ("pause", "resume", "undo", "stop"):
        return "Unknown action. Use pause, resume, undo or stop."
    e = _append({"type": "control", "id": uuid.uuid4().hex[:6], "action": action, "spoken": spoken})
    _md(f"**{e['t']} human, {action}**" + (f"  \n> \"{spoken}\"" if spoken else ""))
    return f"{action} sent to the builder."


@mcp.tool(annotations=NO_CARD)
def status() -> str:
    """What the builder is doing: last finished step, its checks, paused or not, and requests
    that are still pending. Use when the person asks 'where are we' or 'did it pass'."""
    s = _state()
    lines = [f"Project: {_current_project()}", f"Paused: {'yes' if s['paused'] else 'no'}",
             "Everything is shown in the voicecad panel: http://127.0.0.1:8765/"]
    st = s["last_step"]
    if st:
        lines.append(f"Last step {st.get('step')}: {st.get('feature')} ({st.get('intent')})")
        for c in st.get("checks") or []:
            lines.append(f"  {'PASS' if c.get('pass') else 'FAIL'} {c.get('name')}: {c.get('value')} (limit {c.get('limit')})")
    else:
        lines.append("No steps logged yet.")
    pending = [i for i in s["items"].values() if i["resolved"] is None and i["type"] != "comment"]
    for i in pending:
        what = i.get("instruction") or i.get("action")
        lines.append(f"Pending {i['id']}: {what} ({'seen' if i['delivered'] else 'not yet seen'} by builder)")
    return "\n".join(lines)


# ---------- builder side (Claude Code) ----------

@mcp.tool()
def next_instructions(wait_seconds: int = 0) -> str:
    """Builder: call before every modeling step. Returns new human requests (changes, notes,
    undo/stop) as JSON. If the human paused, or you pass wait_seconds, this waits up to that
    many seconds (max 120) for something new to arrive. Handle every returned change/control,
    then call resolve(id, outcome) for each."""
    deadline = time.time() + max(0, min(int(wait_seconds), 120))
    while True:
        s = _state()
        new = [i for i in s["items"].values() if not i["delivered"]]
        if new or (not s["paused"] and time.time() >= deadline):
            break
        if time.time() >= deadline and s["paused"]:
            return json.dumps({"paused": True, "items": [],
                               "note": "Human paused the build. Call again to keep waiting."})
        time.sleep(1.0)
    if new:
        _append({"type": "delivered", "ids": [i["id"] for i in new]})
    clean = [{k: v for k, v in i.items() if k not in ("delivered", "resolved", "t")} for i in new]
    return json.dumps({"paused": _state()["paused"], "items": clean}, ensure_ascii=False)


@mcp.tool()
def log_step(step: int, feature: str, intent: str, values: str, checks: list[dict] | None = None,
             screenshot: str = "") -> str:
    """Builder: call after every modeling step and after every applied change.

    step: running step number. feature: what was added/changed ("upright extrude").
    intent: why, in one sentence. values: key dimensions, e.g. "thickness 0.8 mm, height 40 mm".
    checks: list of {"name", "value", "limit", "pass"} from SolidCraft `measure`.
    screenshot: path to a screenshot of the model after the step, relative to the repo, if saved.
    """
    checks = checks or []
    e = _append({"type": "step", "step": step, "feature": feature, "intent": intent,
                 "values": values, "checks": checks, "screenshot": screenshot})
    fails = [c for c in checks if not c.get("pass")]
    out = [f"### Step {step}: {feature}  ({e['t']})", f"Intent: {intent}  ", f"Values: {values}"]
    if checks:
        out.append("")
        out.append("| Check | Measured | Limit | Result |")
        out.append("|---|---|---|---|")
        for c in checks:
            out.append(f"| {c.get('name')} | {c.get('value')} | {c.get('limit')} | {'pass' if c.get('pass') else '**FAIL**'} |")
    if screenshot:
        rel = screenshot.replace("\\", "/")
        rel = rel[4:] if rel.startswith("log/") else f"../{rel}"
        out.append(f"\n![step {step}]({rel})")
    _md("\n".join(out))
    _commit(f"step {step}: {feature}" + (" (check failed)" if fails else ""))
    if fails:
        return ("Logged. Checks failed: " + ", ".join(c.get("name", "?") for c in fails) +
                ". Do not fix this yourself: report it and call next_instructions(wait_seconds=120) "
                "to wait for the human.")
    return "Logged."


@mcp.tool()
def resolve(id: str, outcome: str) -> str:
    """Builder: mark a human request as handled. outcome: what you did, with the new values,
    or why you did not do it."""
    _append({"type": "resolved", "id": id, "outcome": outcome})
    _md(f"**{_now()} builder, done ({id})**: {outcome}")
    return "Resolved."


if __name__ == "__main__":
    mcp.run()
