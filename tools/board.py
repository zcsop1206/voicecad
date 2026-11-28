"""Print the voicecad ticket board: open issues, claims, latest messages. Needs the GitHub CLI (gh).

python tools/board.py            # board
python tools/board.py 2          # full thread of issue 2
"""
import json
import re
import subprocess
import sys

REPO = "zcsop1206/voicecad"
TAG = re.compile(r"^\[(CLAIM|STATUS|BLOCKED|ASK|HANDOFF|DONE)\]\s*(.*)", re.M)


def gh(*args):
    out = subprocess.run(["gh", *args], capture_output=True, text=True, encoding="utf-8")
    if out.returncode:
        sys.exit(out.stderr.strip())
    return json.loads(out.stdout)


def thread(n):
    d = gh("issue", "view", str(n), "-R", REPO, "--json", "title,state,labels,body,comments")
    print(f"#{n} {d['title']} [{d['state']}] {' '.join(l['name'] for l in d['labels'])}\n")
    print(d["body"].strip(), "\n")
    for c in d["comments"]:
        print(f"--- {c['author']['login']} {c['createdAt'][11:16]}Z\n{c['body'].strip()}\n")


def board():
    issues = gh("issue", "list", "-R", REPO, "--state", "all", "--limit", "50",
                "--json", "number,title,state,labels,comments")
    issues.sort(key=lambda i: i["number"])
    for i in issues:
        tags = [m for c in i["comments"] for m in TAG.findall(c["body"])]
        claim = next((t[1] for t in tags if t[0] == "CLAIM"), "")
        last = tags[-1] if tags else None
        state = "done" if i["state"] == "CLOSED" else ("claimed" if claim else "open")
        labels = ",".join(l["name"] for l in i["labels"])
        print(f"#{i['number']:<3} {state:<8} {i['title'][:62]:<62} {labels}")
        if claim:
            print(f"      claim: {claim[:90]}")
        if last:
            print(f"      last:  [{last[0]}] {last[1][:90]}")


if __name__ == "__main__":
    thread(sys.argv[1]) if len(sys.argv) > 1 else board()
