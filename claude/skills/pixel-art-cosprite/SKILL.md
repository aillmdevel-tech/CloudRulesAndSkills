---
name: pixel-art-cosprite
description: Use for any pixel-art work — sprites, character animations (idle/run/attack/hit), tilesets, pixel VFX, parallax backgrounds, pixel UI/fonts, pixel fight clips for YouTube — or when Alex mentions cosprite ("пиксель-арт", "нарисуй спрайт", "анимация удара", "тайлсет", "пиксельная игра/боёвка", "пиксельный ролик", "открой в cosprite"). Draws in the project folder in the cosprite/sprite@1 format with the bundled CLI, checks every render by eye, and opens cosprite as the live editor for Alex.
---

# Pixel art with cosprite

cosprite (`/Users/mac/Downloads/WebAIGames/Rules/cosprite`, MIT) is a local pixel-art editor. Sprites are plain JSON files; whatever lands in the project folder shows up live in the editor, and Alex edits it by hand and undoes with ⌘Z. **Draw from this chat**: you write the files, cosprite is Alex's window into them. The chat inside cosprite needs a standalone `claude` CLI that is signed in — on this Mac it is not installed, so this chat is the main path.

## 1. Open the project in cosprite
1. Pixel assets live in the game project (e.g. `<game>/art/` or the engine's folder), not in `Rules/cosprite/workspace` (that is the Neon Rooftop sample — read it for reference, never copy its art into a game).
2. Start the editor in the background: `cosprite <project-folder> --no-open`, then open http://127.0.0.1:4777 in the built-in browser for Alex. Port busy → `--port 4800`.
3. On first open cosprite seeds into the project: `.studio/agent-guide.md` (formats, folders, CLI), and skills `pixel-sprite`, `animation-cycle`, `tileset`, `sprite-from-reference` in `.claude/skills/`. It never overwrites the project's own CLAUDE.md, only adds an import line. Read `.studio/agent-guide.md` before drawing.

## 2. Draw
Follow the seeded skill for the job: new sprite → `pixel-sprite`; animation → `animation-cycle`; tiles → `tileset`; from a picture → `sprite-from-reference`. Bigger frames (48–64 px) are easier drawn in Python/PIL into a PNG and converted:

```
node /Users/mac/Downloads/WebAIGames/Rules/cosprite/bin/sprite.mjs from-png <in.png> <out.sprite.json> --frame-width W --frame-height H
node /Users/mac/Downloads/WebAIGames/Rules/cosprite/bin/sprite.mjs render <file> .studio/tmp/check.png --scale 8 --sheet
```

The step is done when the `--sheet` render has been viewed with Read and every frame reads at 1x: clean silhouette, fixed pivot, loop closes. Fight moves need anticipation → smear strike → hold → recover.

## 3. Style gate (checkpoint A)
First asset of a project = one hero: idle + one attack. Show the render to Alex and wait for «да» before the rest of the moveset; the palette and size become frozen (`game-art-first`, StyleLibrary, `DISTINCT.md` apply as usual).

## 4. Out to the game or video
- Game: `render <file> exports/<name>.png --sheet` → spritesheet for Phaser/Three.js; tags = animation names.
- YouTube fight clip: no ready pipeline yet. Plan: sprites + choreography timeline in code → frame-by-frame render 1920×1080 (nearest-neighbour) → ffmpeg → music/SFX. Agree on a 20–30 s pilot with Alex before building it, and record the working pipeline in GameFactory afterwards.
