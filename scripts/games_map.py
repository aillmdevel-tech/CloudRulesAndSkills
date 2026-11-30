#!/usr/bin/env python3
"""docs/GAMES.md: every game folder, where its code lives. Called by sync.sh."""
import os, re, subprocess, sys
root = sys.argv[1]
skip = {"Rules", "PromoLibrary"}
def git(d, *a):
    r = subprocess.run(["git", "-C", d, *a], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""
print("# Игры и их репозитории\n\nФормирует `scripts/sync.sh`. Сами игры в этот репо не входят: `gh repo clone <репо>` нужным аккаунтом (`github-account-router`).\nБез удалённого репо код есть только на исходном Mac: перенести диском или сначала залить.\n")
print("| Папка | Репозиторий | Незакоммиченных файлов | Ключевые документы |\n|---|---|---|---|")
for n in sorted(os.listdir(root)):
    d = os.path.join(root, n)
    if n in skip or n.startswith(".") or "%" in n or not os.path.isdir(d): continue
    own = os.path.isdir(os.path.join(d, ".git"))
    url = re.sub(r"//[^@/]*@", "//", git(d, "remote", "get-url", "origin")) if own else ""
    dirty = len(git(d, "status", "-s").splitlines()) if own else "—"
    docs = ", ".join(x for x in ("docs/PROJECT_STATE.md", ".claude/memory-bank", "README.md") if os.path.exists(os.path.join(d, x)))
    print(f"| {n} | {url or ('локальный git, без удалённого' if own else 'нет git')} | {dirty} | {docs or '—'} |")
