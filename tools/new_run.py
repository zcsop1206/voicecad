"""Start a clean run: archive the current log into log/runs/<name>/ and empty the live log.

python tools/new_run.py rehearsal-1

Then in SolidCraft start a new design (File > New, or the builder's `new_design` tool) and run the builder.
"""
import shutil
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOG = ROOT / "log"
name = sys.argv[1] if len(sys.argv) > 1 else datetime.now().strftime("run-%H%M")
dest = LOG / "runs" / name
dest.mkdir(parents=True, exist_ok=False)
for item in ("events.jsonl", "design-log.md", "shots"):
    src = LOG / item
    if src.exists():
        shutil.move(str(src), str(dest / item))
# image links are relative (shots/step-N.png), so the archived log still renders
print(f"Archived to {dest.relative_to(ROOT)}. Live log is empty.")
