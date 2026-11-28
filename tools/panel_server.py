"""voicecad panel server: serves the panel and one JSON feed.

python tools/panel_server.py        -> http://127.0.0.1:8765/

/api/data returns the supervisor events (log/events.jsonl) plus the VoiceOS Agent Mode
conversation (read-only from VoiceOS's local database), so the panel can group everything by
project. Nothing is written to VoiceOS.
"""
import json
import os
import re
import sqlite3
from datetime import datetime
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVENTS = ROOT / "log" / "events.jsonl"
VOICEOS_DB = Path(os.environ.get("APPDATA", "")) / "VoiceOS" / "voiceos.db"
PORT = int(os.environ.get("VOICECAD_PANEL_PORT", "8765"))
DEFAULT_PROJECT = os.environ.get("VOICECAD_DEFAULT_PROJECT", "L-bracket")
FRESH_PROJECT = "General"
IMG = re.compile(r"\s*\[img \d+\]\s*")


def events():
    out = []
    if EVENTS.exists():
        today = datetime.now().strftime("%Y-%m-%d")
        for line in EVENTS.read_text(encoding="utf-8").splitlines():
            try:
                e = json.loads(line)
            except json.JSONDecodeError:
                continue
            if "ts" not in e and e.get("t"):  # older events: time of day only
                e["ts"] = datetime.strptime(f"{today} {e['t']}", "%Y-%m-%d %H:%M:%S").timestamp()
            out.append(e)
    return out


SINCE = ROOT / "log" / ".since"   # panel hides VoiceOS conversation older than this (epoch seconds)


def since() -> float:
    try:
        return float(SINCE.read_text().strip())
    except (OSError, ValueError):
        return 0.0


def start_fresh() -> str:
    """Archive the live log into log/runs/fresh-<time>/ and hide older conversation. Nothing is deleted."""
    import shutil
    import time
    log = ROOT / "log"
    dest = log / "runs" / ("fresh-" + datetime.now().strftime("%H%M%S"))
    dest.mkdir(parents=True, exist_ok=True)
    for name in ("events.jsonl", "design-log.md", "shots"):
        src = log / name
        if src.exists():
            shutil.move(str(src), str(dest / name))
    now = time.time()
    SINCE.write_text(str(now))
    # Start in a neutral project; "new project: …" in VoiceOS switches it.
    (log / "events.jsonl").write_text(json.dumps({"t": datetime.now().strftime("%H:%M:%S"), "ts": now,
        "type": "project", "id": "fresh", "name": FRESH_PROJECT, "project": FRESH_PROJECT}) + "\n", encoding="utf-8")
    return str(dest.relative_to(ROOT))


def turns():
    if not VOICEOS_DB.exists():
        return []
    try:
        con = sqlite3.connect(f"file:{VOICEOS_DB}?mode=ro", uri=True, timeout=1)
        rows = con.execute(
            "select t.id, t.user_message, t.assistant_response, t.status, t.started_at, s.title "
            "from agent_turns t left join agent_sessions s on s.id = t.session_id "
            "order by t.started_at").fetchall()
        con.close()
    except sqlite3.Error:
        return []
    out = []
    cutoff = since()
    for tid, user, reply, status, started, title in rows:
        try:
            ts = datetime.fromisoformat(started.replace("Z", "+00:00")).timestamp()
        except (AttributeError, ValueError):
            continue
        if ts < cutoff:
            continue
        out.append({"id": tid, "ts": ts, "t": datetime.fromtimestamp(ts).strftime("%H:%M:%S"),
                    "user": IMG.sub(" ", user or "").strip(), "reply": reply or "", "status": status,
                    "session": title or ""})
    return out


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=str(ROOT), **k)

    def log_message(self, *a):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")  # always serve the latest panel
        super().end_headers()

    def do_GET(self):
        if self.path.split("?")[0] in ("/", "/index.html"):
            self.path = "/tools/panel.html"
        if self.path.startswith("/img?"):
            self.serve_image()
            return
        if self.path.startswith("/api/data"):
            body = json.dumps({"events": events(), "turns": turns(),
                               "default_project": DEFAULT_PROJECT}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()

    def serve_image(self):
        """Serve a local screenshot the builder saved (file:/// links in documents). PNG/JPG only,
        and only from SolidCraft's own folders, the temp folders it renders into, or this repo."""
        from urllib.parse import parse_qs, urlparse
        raw = parse_qs(urlparse(self.path).query).get("p", [""])[0]
        p = Path(raw).resolve()
        local = Path(os.environ.get("LOCALAPPDATA", ""))
        allowed = [local / "SolidCraft", Path(os.environ.get("TEMP", str(local / "Temp"))), ROOT]
        ok = p.suffix.lower() in (".png", ".jpg", ".jpeg") and p.is_file() and any(
            str(p).lower().startswith(str(a.resolve()).lower()) for a in allowed if str(a))
        if not ok:
            self.send_error(404)
            return
        data = p.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "image/png" if p.suffix.lower() == ".png" else "image/jpeg")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        if self.path == "/api/reset":
            body = json.dumps({"archived_to": start_fresh()}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        self.send_error(404)


if __name__ == "__main__":
    print(f"voicecad panel on http://127.0.0.1:{PORT}/")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
