#!/usr/bin/env python3
"""UserPromptSubmit: a first-minute / tutorial / hook task in a game project -> point the agent at the
games base before code (Alex's order, 2026-12-03). stdlib only, never blocks, fail-open."""
import json
import os
import re
import sys

HOME = os.path.expanduser("~")
TRIGGER = re.compile(
    r"перв\w{0,3}\s+(минут|секунд)|туториал|тутор\b|обучени|обучалк|онбординг|ftue|onboarding|tutorial"
    r"|\bхук(и|ов|ами|ах)?\b|вовлеч|удержани|retention|зацеп|затяг", re.I)


def game_project(cwd):
    d = os.path.abspath(cwd)
    while d not in ("/", HOME, os.path.dirname(HOME)):
        has = lambda name: os.path.exists(os.path.join(d, name))
        code = has("src") or has("client")  # Idea Island keeps its code in client/
        if (code and (has("package.json") or has("references"))) or (has("package.json") and has("references")):
            return d
        d = os.path.dirname(d)
    return None


def factory():
    try:
        with open(os.path.join(HOME, ".claude/CLAUDE.md"), encoding="utf-8") as f:
            m = re.search(r"^- GameFactory[^`\n]*`([^`]+)`", f.read(), re.M)
        return m.group(1) if m else None
    except OSError:
        return None


def main():
    try:
        d = json.load(sys.stdin)
        if not TRIGGER.search(str(d.get("prompt", ""))):
            return
        root, gf = game_project(d.get("cwd") or os.getcwd()), factory()
        if not root or not gf:
            return
        lib = os.path.join(gf, "DesignLibrary")
        refs = os.path.join(root, "references")
        text = (
            "Задача про первую минуту, обучение или хуки. До кода: 1) разборы Alex: " + lib + "/games/*.md и "
            + lib + "/HOOKS.md (главнее базы); 2) база 54 игр: " + lib + "/benchmark/GAMES.md -> 2–3 игры того же "
            "жанра, их строки FTUE в benchmark/raw/(web-portals|mobile|roblox-survival).md и benchmark/PATTERNS.md; "
            + ("3) кадры первых секунд в " + refs + " (главный источник); " if os.path.isdir(refs) else "")
            + "затем таблица Alex «секунда | что повторяем | из какой игры (id) | видно или гипотеза» и его «да». "
            "FTUE в базе собрано по описаниям без запуска игр: помеченное [гипотеза] так и называй."
        )
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": text}},
                         ensure_ascii=False))
    except Exception as e:  # a hint must never break a prompt
        print("benchmark_hint: " + repr(e), file=sys.stderr)


if __name__ == "__main__":
    main()
