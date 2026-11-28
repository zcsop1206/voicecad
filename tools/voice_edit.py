"""Apply one spoken dimension change to the SolidCraft window.

The VoiceOS watcher at ~/voice-cursor-poc/watch_clipboard.swift already writes
each button release to ~/Downloads/voiceos-captures/<stamp>/prompt.txt and
screenshot-1.png. This process waits for a new folder and runs one
parameters.change on the desktop app.

  .venv/bin/python tools/voice_edit.py
"""

from __future__ import annotations

import asyncio
import json
import os
import re
import sys
import time
from pathlib import Path

from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

CAPTURES = Path.home() / "Downloads" / "voiceos-captures"
PORT_FILE = Path.home() / "Library/Application Support/SolidCraft/control/current.port"


def cli_path() -> str:
    env = os.environ.get("SOLIDCRAFT_CLI")
    if env:
        return env
    linked = Path.home() / ".local/bin/solidcraft-cli"
    if linked.exists():
        return str(linked)
    return "solidcraft-cli"


def connect_args() -> list[str]:
    port = os.environ.get("SOLIDCRAFT_CONTROL_PORT")
    if not port and PORT_FILE.is_file():
        port = PORT_FILE.read_text(encoding="utf-8").strip()
    if not port:
        raise SystemExit(
            "SolidCraft is not listening. Open the desktop app and turn on "
            "Preferences → Assistant → Agents through MCP → Let AI agents connect."
        )
    return ["mcp", "--connect", f"127.0.0.1:{port}"]


def texts(result) -> str:
    parts = []
    for block in result.content:
        text = getattr(block, "text", None)
        if text:
            parts.append(text)
    return "\n".join(parts)


def tool_failed(result) -> bool:
    err = getattr(result, "isError", None)
    if err is None:
        err = getattr(result, "is_error", False)
    return bool(err)


def user_params(params: list[dict]) -> list[dict]:
    return [item for item in params if not item.get("model")]


def find_param(params: list[dict], *needles: str) -> dict | None:
    for item in user_params(params):
        blob = f"{item.get('name', '')} {item.get('comment') or ''}".lower()
        if any(needle in blob for needle in needles):
            return item
    return None


def plan(text: str, params: list[dict]) -> tuple[str, str] | str:
    """Return (parameter name, expression) or an error string."""
    low = " ".join(text.lower().split())
    number = re.search(r"(\d+(?:\.\d+)?)\s*mm\b", low)

    if "diameter" in low or re.search(r"\bdia\b", low):
        target = find_param(params, "diameter", "dia", "bore")
        if target is None or number is None:
            return "no diameter parameter on the open model (say thickness, width, or depth)"
        return target["name"], f"{number.group(1)} mm"

    if "thinner" in low or "thicker" in low:
        target = find_param(params, "thick", "wall") or find_param(params, "height", "depth", "width")
        if target is None:
            return "no thickness parameter on the open model"
        delta = -2.0 if "thinner" in low else 2.0
        by = re.search(r"\bby\s+(\d+(?:\.\d+)?)\s*mm\b", low)
        if by:
            delta = -float(by.group(1)) if "thinner" in low else float(by.group(1))
        value = float(target["value"]) + delta
        if value < 1:
            value = 1.0
        return target["name"], f"{value:g} mm"

    for needle in ("thickness", "thick", "width", "depth", "height"):
        if needle in low and number:
            target = find_param(params, "thick" if needle == "thick" else needle)
            if target:
                return target["name"], f"{number.group(1)} mm"
    return "unmapped phrase (try: make this thinner, or thickness 5 mm)"


async def edit(text: str, screenshot: Path | None) -> str:
    args = connect_args()
    server = StdioServerParameters(command=cli_path(), args=args)
    async with stdio_client(server) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            inspected = await session.call_tool(
                "inspect_design",
                {
                    "measure": False,
                    "sketches": False,
                    "joints": False,
                    "timeline": False,
                    "bodies": False,
                },
            )
            if tool_failed(inspected):
                return texts(inspected).strip() or "inspect_design failed"
            design = json.loads(texts(inspected))
            choice = plan(text, design.get("params") or [])
            if isinstance(choice, str):
                return choice
            name, expression = choice
            changed = await session.call_tool(
                "execute",
                {
                    "command": "parameters.change",
                    "params": {"name": name, "expression": expression},
                    "verbose": False,
                },
            )
            if tool_failed(changed):
                return texts(changed).strip() or "parameters.change failed"
    shot = screenshot.name if screenshot and screenshot.is_file() else "no screenshot"
    return f"{name} = {expression} ({shot}; selection left as-is)"


def wait_for_payload(folder: Path) -> tuple[str, Path | None] | None:
    deadline = time.time() + 8
    while time.time() < deadline:
        prompt = folder / "prompt.txt"
        if prompt.is_file() and prompt.stat().st_size > 0:
            text = prompt.read_text(encoding="utf-8").strip()
            shot = folder / "screenshot-1.png"
            if text:
                return text, shot if shot.is_file() else None
        time.sleep(0.2)
    return None


def main() -> None:
    CAPTURES.mkdir(parents=True, exist_ok=True)
    seen = {path.name for path in CAPTURES.iterdir() if path.is_dir()}
    print(f"waiting {CAPTURES}", flush=True)
    print(f"solidcraft {' '.join(connect_args())}", flush=True)
    while True:
        for folder in sorted(path for path in CAPTURES.iterdir() if path.is_dir()):
            if folder.name in seen:
                continue
            payload = wait_for_payload(folder)
            seen.add(folder.name)
            if payload is None:
                print(f"skip {folder.name}", flush=True)
                continue
            text, shot = payload
            print(f"heard {text!r}", flush=True)
            try:
                line = asyncio.run(edit(text, shot))
            except Exception as exc:  # noqa: BLE001 — demo loop should keep waiting
                line = f"failed: {exc}"
            print(line, flush=True)
            (folder / "result.txt").write_text(line + "\n", encoding="utf-8")
        time.sleep(0.3)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(0)
