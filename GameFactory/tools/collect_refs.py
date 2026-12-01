#!/usr/bin/env python3
"""Reference breakdowns of all games -> GameFactory/ReferenceNotes/<game>/ (text only, no code, no game docs/plans).
  collect_refs.py                 copy texts and rewrite ReferenceNotes/README.md
  collect_refs.py --boards DEST   copy storyboard sheets (jpg) to DEST/<game>/storyboard/ (used by media_sync.sh push)
Only adds/updates; a game missing on this machine keeps its notes. Run by scripts/sync.sh."""
import os, re, shutil, sys
from pathlib import Path

GF = Path(__file__).resolve().parent.parent
_m = re.search(r"^- Папка игр: `(.+?)`", (Path.home() / ".claude/CLAUDE.md").read_text(), re.M)  # GF depth differs per machine
if not _m:
    sys.exit("games folder not found in ~/.claude/CLAUDE.md")
GAMES = Path(_m.group(1))
OUT = GF / "ReferenceNotes"
SKIP = {"Rules", "PromoLibrary", "Characters", "CharacterKit", "Enot"}
TEXT = re.compile(
    r"^(references/.*\.(md|txt)|docs/(spec|research|reference)/.*\.(md|txt)"
    r"|docs/(handoff/)?(REFERENCES|REFERENCE_ANALYSIS|VIDEO_STORYBOARD|GAMEPLAY_BREAKDOWN|ART_REFERENCE|ART_SPEC)\.md"
    r"|docs/(ART_SPEC|ART_REFERENCE)\.md)$")
DROP = re.compile(r"raw|/TZ-|_TZ\.md|BASELINE|COLLISION_AUDIT|GAP\.md|SpiderArmPlace|full-thirteen|SOURCE_PACKAGE|CAMERA_DIAG|spec/v3/|robots|/node_modules/")


def games():
    return [d for d in sorted(GAMES.iterdir()) if d.is_dir() and not d.is_symlink() and d.name not in SKIP and "%" not in d.name]


def walk(game):
    for root, dirs, files in os.walk(game):
        dirs[:] = [d for d in dirs if d not in {"node_modules", ".git", "Library", "dist", "Assets", "videos"}]
        for f in files:
            yield Path(root) / f


def put(src, dst):
    if dst.exists() and dst.stat().st_size == src.stat().st_size and dst.stat().st_mtime >= src.stat().st_mtime:
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


if len(sys.argv) > 2 and sys.argv[1] == "--boards":
    dest, n = Path(sys.argv[2]), 0
    for g in games():
        for p in walk(g):
            parts = p.relative_to(g).parts
            k = next((i for i, x in enumerate(parts) if x in ("storyboard", "storyboards")), None)
            if k is None or p.suffix.lower() not in (".jpg", ".png", ".webp"):
                continue
            prefix = () if parts[0] == "references" else (parts[k - 1],)
            put(p, dest.joinpath(g.name, "storyboard", *prefix, *parts[k + 1:])); n += 1
    print("storyboard sheets:", n)
    sys.exit()

OUT.mkdir(exist_ok=True)
for g in games():
    for p in walk(g):
        rel = p.relative_to(g).as_posix()
        if TEXT.match(rel) and not DROP.search("/" + rel) and 900 <= p.stat().st_size < 200_000:
            put(p, OUT / g.name / rel)

lines = ["# ReferenceNotes: разборы референсов по играм", "",
         "Копии текстов из проектов (собирает `tools/collect_refs.py`, руками не править). Кода и планов игр здесь нет.",
         "Раскадровки: `<игра>/storyboard/` (приходят через `media_sync.sh pull`; на исходном Mac лежат в самих проектах).",
         "`MEDIA.md` описывает, что Alex прислал и зачем; сами видео и скриншоты остаются на исходном Mac.", ""]
for d in sorted(x for x in OUT.iterdir() if x.is_dir()):
    files = sorted(p for p in d.rglob("*") if p.suffix in (".md", ".txt"))
    if not files:
        continue
    lines += [f"## {d.name}"]
    for p in files:
        head = next((l.lstrip("# ").strip() for l in p.read_text(errors="ignore").splitlines() if l.startswith("# ")), "")
        rel = p.relative_to(OUT).as_posix()
        lines.append(f"- [{p.relative_to(d).as_posix()}](<{rel}>)" + (f": {head[:110]}" if head else ""))
    lines.append("")
(OUT / "README.md").write_text("\n".join(lines))
print("ReferenceNotes:", sum(1 for p in OUT.rglob("*") if p.is_file()), "files")
