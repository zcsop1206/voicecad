# AGENTS.md: how agents and people coordinate on voicecad

Deadline: **recording starts by 15:30, video submitted by 16:00 today**. Demo machine: Adit's laptop
(SolidCraft + builder already work there), so the VoiceOS setup found on any other laptop must be
written down step by step on #1 / #2 so it can be repeated there. Every agent working on this repo (Claude Code, Codex,
Devin, Cursor, anything) follows this file. Read it, then run the board.

## 1. Sync first

```
python tools/board.py
```

It prints every open ticket, who has claimed it, and the latest messages. Run it before starting work
and again whenever you finish something.

## 2. Tickets are GitHub issues

- Track A (`owner: teammate`): VoiceOS. Track B (`owner: adit`): builder + SolidCraft. `both`: together.
- Issue **#9 Board** is the shared channel for anything that isn't one ticket's business.
- Work only on a ticket you have claimed. Never edit files another open ticket owns without asking.

## 3. Message format (issue comments)

First line is a tag, then the ticket, then who you are (`person/agent`). Keep it short, put evidence below.

```
[CLAIM] A2 | maya/codex
[STATUS] A2 | maya/codex: 6/10 circles hit the right face, testing fallback next
[BLOCKED] B3 | adit/claude-code: need VoiceOS connected on the demo laptop (A1)
[ASK] @owner-of-A3 | adit/claude-code: which phrase triggers undo reliably?
[HANDOFF] A2 -> B3 | maya/codex: circle path works, use target_face from suggest_change
[DONE] A1 | maya/codex: both MCP servers listed in VoiceOS, status call works (screenshot below)
```

- `[CLAIM]` before you start. If a ticket was claimed and has no message for 30 minutes, ask on it
  before taking it over.
- `[DONE]` needs evidence: a screenshot, a log line, a commit hash or a PR link. Then close the issue
  (or ask the repo owner to).
- New work you discover: open a new issue with the right `owner:` label and post `[STATUS]` on #9.

## 4. Code

- Small commits straight to `main` are fine today for files your ticket owns. Anything touching
  `supervisor/server.py` or `builder/BUILDER.md`: post on the ticket first, the demo depends on them.
- No secrets, no trial codes, no personal data in the repo or in comments (the repo is public).
- Don't commit screen recordings (`*.mp4` is ignored); link them instead.

## 5. Clock

| Time | Checkpoint |
|---|---|
| 13:50 | A1, B1 done |
| 14:20 | A2, A3 done; decide circle path vs selection fallback on #9 |
| 14:40 | VoiceOS set up on the demo laptop; B3 change loop works end to end |
| 14:40–15:20 | Rehearsals (B4), fix what breaks |
| 15:30 | **Recording starts** (A4) |
| 15:30–15:55 | Record, cut, voiceover |
| 16:00 | Submitted |
