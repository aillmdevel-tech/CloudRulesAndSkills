---
name: codex-collab
description: Use whenever a game needs raster art or images — UI stickers, icons, hand/arrow/bubble pieces, characters as stickers, covers, textures, concept frames, style variants ("нарисуй", "сгенерируй картинку/арт/иконку/наклейку", "сделай через Codex/GPT") — and when UI, animation or game-feel work would gain from a second designer: ideas with exact values, a critique of a frame, or a UI/animation change built in parallel ("спроси у Codex", "пусть Codex", "идеи для анимации", "оживи UI"). Bridges Claude Code to the local Codex CLI (built-in image_gen, read-only ideas, code edits on a snapshot that come back as a patch).
---

# Codex as the art and UI partner

Codex CLI (`codex`, logged into Alex's account) runs from the terminal through `codex-ask`. Claude stays the lead:
writes the brief, checks every result by eye, puts files into the project and decides what goes in.

```bash
codex-ask art    -C <project> -o <dir> [-i ref.png ...] "brief"   # PNG with alpha → <dir>, paths printed
codex-ask idea   -C <project> [-i frame.jpg ...] "question"      # read-only answer with numbers and files
codex-ask ui     -C <project> [-i ref.png ...] "task"            # edits a snapshot → <log>/ui.patch
codex-ask resume <thread> -C <project> "follow-up"               # same Codex thread (variants, "ещё раз, но…")
```
Logs: `<project>/tools/out/codex/<time>-<mode>/` (`answer.md`, `thread.txt`, `events.jsonl`, `ui.patch`).
Time: an image takes about 2–3 min, an idea about 1.5 min, a small UI task about 1 min. Run anything longer than 2 min with
`run_in_background`, several art briefs in parallel when they are independent.

## Art (first choice for raster art)
1. Brief in one message: what the asset is, its use in the game (size on screen), style references through `-i`
   (the game's style frame or approved sheet, the hero/host frame), "transparent background", size 1024².
   A set of pieces = one call per piece, or one sheet on white for `cut_*.py`-style cutting.
2. Open every PNG with Read. Wrong look → `resume` with the concrete fix, not a new thread.
3. Final file → the project (`public/assets/...` as webp through the project's cutter/resizer); keep the sheet and the
   prompt in `.studioigor/refs/<set>/` or `references/`.
4. New look still goes through the "reference | in game" sheet and Alex's yes (CLAUDE.md, visual steps).
ChatGPT in Alex's Chrome stays the fallback when `codex-ask art` fails or Alex asks for it.

## Ideas and critique
`idea` with the current frame(s) through `-i` and the files to read. Ask for concrete values (ms, easing, px, colours).
Treat the answer as a proposal: pick, adapt, implement yourself.

## UI code by Codex
`ui` copies the current working tree (uncommitted files too, through a throwaway index; the real index and files stay
untouched) into `.claude/worktrees/codex-<time>` and runs Codex there with workspace-write. Then:
read `ui.patch` → `git apply --check` → `git apply` in the project → tsc + frame check →
`git worktree remove --force <worktree>`. Never let a patch in unseen. One `ui` task per set of files at a time.

## Limits
Codex never commits, pushes, publishes or deletes (the bridge says so in every prompt; `art`/`idea` run read-only).
No secrets or Alex's personal data in briefs. If `codex` reports auth problems, Alex logs in himself (`codex login`).
