#!/usr/bin/env python3
"""Roblox skills auto-switch (GameFactory). stdlib only, never blocks, never fails the prompt.

  roblox_skills_hook.py prompt  # UserPromptSubmit: a prompt about Roblox -> `roblox-skills on`
                                # (Claude Code hot-reloads ~/.claude/skills, no new chat) and,
                                # once per session, tells the model which skills lead
  roblox_skills_hook.py start   # SessionStart: Roblox project (Rojo *.project.json, or "roblox" in
                                # docs/PROJECT_STATE.md / memory-bank projectbrief) -> on;
                                # other projects on a fresh startup -> off, to keep context lean

The 34 roblox-brain skills live in ~/.claude/spares/roblox while off (list: spares/roblox.list).
"""
import glob
import json
import os
import re
import subprocess
import sys
import tempfile

HOME = os.path.expanduser("~")
TOGGLE = os.path.join(HOME, ".local/bin/roblox-skills")
LIST = os.path.join(HOME, ".claude/spares/roblox.list")
SKILLS = os.path.join(HOME, ".claude/skills")
TRIGGER = re.compile(r"roblox|роблокс|роблокc|роблоск|робокс|luau|rojo", re.I)
GUIDE = (
    "Roblox-работа: скиллы roblox-brain включены (34 шт., роли roblox-*). Порядок: "
    "`roblox-game-builder` ведёт (поверх `game-project-workflow`), `roblox-collaboration-mode` задаёт "
    "инициативу, затем доменные roblox-* по текущему этапу (код, Studio MCP, GUI, свет, VFX, данные, "
    "безопасность, монетизация, психология игрока). Конституция GameFactory и ТЗ Alex главнее советов roblox-brain."
)


def out(event, text):
    print(json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": text}}, ensure_ascii=False))


def names():
    try:
        return [n.strip() for n in open(LIST) if n.strip()]
    except OSError:
        return []


def all_on():
    n = names()
    return bool(n) and all(os.path.isdir(os.path.join(SKILLS, x)) for x in n)


def toggle(state):
    if os.access(TOGGLE, os.X_OK):
        subprocess.run([TOGGLE, state], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=8)


def flag(session):
    safe = re.sub(r"[^A-Za-z0-9_-]", "", session or "nosession")
    return os.path.join(tempfile.gettempdir(), f"roblox_skills_{safe}")


def announce(event, session):
    """Guide text once per session; the flag also marks the session as Roblox for later compactions."""
    f = flag(session)
    if not os.path.exists(f):
        open(f, "w").close()
        out(event, GUIDE)


def roblox_project(cwd):
    if not cwd:
        return False
    if glob.glob(os.path.join(cwd, "*.project.json")):  # Rojo project
        return True
    for rel in ("docs/PROJECT_STATE.md", ".claude/memory-bank/projectbrief.md"):
        try:
            with open(os.path.join(cwd, rel), encoding="utf-8", errors="ignore") as fh:
                if re.search(r"roblox|роблокс", fh.read(20000), re.I):
                    return True
        except OSError:
            pass
    return False


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    try:
        data = json.load(sys.stdin)
    except ValueError:
        data = {}
    session = data.get("session_id", "")
    if mode == "prompt":
        if TRIGGER.search(data.get("prompt", "")):
            if not all_on():
                toggle("on")
            announce("UserPromptSubmit", session)
    elif mode == "start":
        roblox_session = os.path.exists(flag(session))
        if roblox_project(data.get("cwd", "")) or roblox_session:
            if not all_on():
                toggle("on")
            if roblox_session and data.get("source") == "compact":
                out("SessionStart", GUIDE)
            else:
                announce("SessionStart", session)
        elif data.get("source", "startup") == "startup":
            toggle("off")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
