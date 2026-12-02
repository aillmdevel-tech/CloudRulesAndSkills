---
name: game-project-workflow
description: Use when starting or steering a browser game project — a new game, a «быстрая игра» (2–5 day portfolio test), a game spec/ТЗ, a prototype, a Roblox-like or Steam/indie-inspired game, or an undecided game idea ("создаём игру", "вот ТЗ", "новый Roblox-like проект", "материалы в input/", "начинай новый игровой проект", "сделай прототип", "MVP принят", "разбери правки"), and when resuming a game project in a new chat. Runs Alex's single pipeline — idea filter (15 questions) → materials → spec + 17-column player-path skeleton with gaps → gap-only questions → Steam style approval + budget → ready-made assets/projects search → plan → MVP scene with three checkpoints (style frame, game feel + first-minute check, finished scene) → expansion → post-launch funnel — in ONE chat, routes to the right skills, guards the agreed scope, keeps PROJECT_STATE.md / DECISIONS.md current.
---

# Game project workflow (GameFactory)

The human version of this pipeline is `GameFactory/WORKFLOW.md`; keep both identical in meaning. This skill coordinates other skills; it does not replace them.

## Always
- **One chat per project.** Never start sessions or new chats; never offer session cards. Subagents only for bulky routine (video → frames, code search, smoke) with a ≤10-line report; the lead checks the result. New chat only when Alex writes «упакуй контекст» (`chat-handoff` save mode) or starts another project.
- **Model and effort are Alex's choice.** Don't switch or request them; if a task seems to need a different level, say so in one line.
- **Package loop** after every batch of game edits: code → `tsc --noEmit` + build → the check level that fits (point check · smoke · moderator: `game-autotest` «Уровни») → reference | game screenshots (`game-visual-comparison`) → fix top diffs → git commit → update `docs/PROJECT_STATE.md` + memory-bank → `docs/STATUS.md` (below).
- **Status board:** `docs/STATUS.md` (template `templates/docs/STATUS.md`) holds stage, done, next, waiting for Alex, links, platforms. Rewrite it at the end of every package and whenever a question to Alex opens or closes, then `python3 <GameFactory>/tools/status_board.py` rebuilds `WebAIGames/STATUS.html`. «доска» / «статус» → rebuild, send the top «Ждёт Alex» lines and the file path.
- **Add nothing of your own.** Scope = ТЗ + Alex's answers. Any extra idea is a question, never an implementation.
- **Design filter:** every decision is checked against `<GameFactory>/DESIGN/CONSTITUTION.md` (5-step formula, 10 measurable laws, 28 bans), the genre rules (`DESIGN/GENRES.md`) and the target platforms (`DESIGN/PLATFORMS.md`). A violation in the ТЗ or in your plan is raised as a question, never silently fixed.
- **Gates G0–G6** (`DESIGN/GATES.md`) close the steps below. A gate is closed when every line has evidence (file, frame, command output) newer than the code; a FAIL or «не проверено» line blocks the next step unless Alex accepts the risk in `docs/DECISIONS.md`. Results go to the project's `docs/GATES.md`.
- **Checks while building are point checks** (one command, one scenario, one metric); smoke once at the end of a stage; the complex QA pass runs only at G5, when the game is complete.
- **Bug shield:** before a package of edits read the headings + «Правило» lines of `<GameFactory>/LESSONS/<topic>.md` for the touched area; after a non-trivial fix append a lesson there (format in `LESSONS/README.md`).
- **Mechanics library:** a mechanic Alex accepted, or one that took >2 iterations → `<GameFactory>/MECHANICS/<genre>-<name>.md` (template `_TEMPLATE.md`) + its test in `tools/mechanics.py`; new plans look there first.
- Size the process to the request: a bug fix or tweak skips steps −1…6.

## 0. Orient
- Existing project: project `CLAUDE.md`, the current block of `docs/PROJECT_STATE.md`, then only the docs the task needs. `git status` before large edits.
- New project: `bash ~/.claude/skills/game-project-workflow/scripts/new_project.sh <GameName> [parent-dir] [--levelcopier] [--minimal]` (folders, project `CLAUDE.md`, doc templates; code after the plan).

## −1. Idea (no game yet, or the idea was never filtered)
Ideas from `game-idea-scout` or Alex → 15 questions (`DESIGN/IDEA_FILTER.md`) → `docs/IDEA.md` (template). Any of questions 1–3 = 0 → stop and offer two fixes of fantasy/action. Similar games and patterns: `game-design-library` (consult mode) and `DesignLibrary/benchmark/GAMES.md`. Close **G0**.

## 1. Materials
Alex puts the Roblox original video, its transcript and the full ТЗ (whole game loop) into `input/`. Steam links for style → add to `GameFactory/StyleLibrary` (its README). Missing materials are not blocking: note the gap.

## 2. Analysis (no code)
- Video/screenshots → `game-reference-analysis`; LevelCopier/GLB+JSON → `levelcopier-asset-pipeline`; original game named → web research into `docs/REFERENCE_ANALYSIS.md`.
- Output: `docs/spec/` (mechanics, visual, ui, vfx, animation, camera, audio). Tag every item **[видно]** (seen in video), **[из ТЗ]**, or **[пробел]** (gap or contradiction between ТЗ and video).
- Also `docs/GAME_SKELETON.md` (template; questions per column in `DESIGN/SKELETON.md`): 17 columns of the player's path. Empty column = **[пробел]**. Patterns for holes from `game-design-library`, offered as recommendations in step 3. Columns 06 (pace sheet), 07 (threat sheet), 10–12 + 15 (meta sheet) and 16 (monetization map) are the G1 material: fill them with seconds and numbers, not prose. Optional board: `python3 <GameFactory>/DESIGN/tools/skeleton_canvas.py docs/GAME_SKELETON.md`.

## 3. Gap-only questions (start yourself, Alex doesn't call it)
Use the `grilling` round format, with these rules overriding it:
- Ask only about **[пробел]** items and ТЗ/video contradictions. Never ask what the ТЗ or video already answers; never propose new features.
- ≤5 questions per round, numbered, each with your recommended implementation; «не знаю» or «да» accepts it.
- Record every answer in `docs/DECISIONS.md` immediately and retag the spec item and skeleton column.
- **Gate: no code until every [пробел] is closed and G1 passes.**

## 4. Style and budget
- `game-art-first` §0: board of 3–6 Steam games fitting this ТЗ (StyleLibrary first) → Alex approves one → 3 quick variants and the **style freeze** (`game-art-first` §2).
- **Check 0, distinctness** (web/mobile and Roblox): `DESIGN/DISTINCT.md` → `docs/DISTINCT.md`. Blender starts after PASS; repeat at A, before promo and before submission. Then **G2** (phone-size style frame, readability, UI thresholds).
- `docs/ART_SPEC.md`: palette, light, post, brightness/saturation corridor, the one signature trick.
- `docs/GAME_DESIGN.md` «Бюджет» from `DESIGN/PERFORMANCE.md` (phone ≥ 30 FPS real / ≥ 50 FPS CPU×4 emulation, p95 ≤ 33 ms, ≤ 150 draw calls, ≤ 300k triangles, ≤ 60 programs compiled before play, first load ≤ 10 MB, render scale ≥ 1.25 on phones). Pick the style so it fits. Every package that adds content runs `python3 tools/perf_phone.py` (template `templates/autotest/perf_phone.py`); over budget = profile the cause and fix it before new content, never by blurring the resolution.
- Stack: [references/stack-selection.md](references/stack-selection.md); Three.js = `GameFactory/THREEJS_STACK.md`.

## 5. Ready-made (after style approval, before the plan)
One pass via `game-art-first` §3: CC0 assets in the approved style (Poly Haven, Poly Pizza, Kenney, Quaternius; Blender MCP `search_assets`), open GitHub projects with similar mechanics, libraries → `docs/REFERENCES.md` (link, licence, what we take, fit 1–5). Download only after Alex's OK.

## 6. Plan
Briefly: how you see the game, what is reused from `REFERENCES.md` and `MECHANICS/` vs built in Blender, exact MVP contents (step 7), stages to the end. Write `docs/plans/YYYY-MM-DD-master.md` (stages, checkboxes, acceptance criteria, verification commands, where each reference/asset lives) + one line in `docs/plans/CURRENT.md`. Start on «приступай».

## 7. MVP scene = the first 2–3 minutes of the game from the ТЗ
Small but fully finished. The first minute is a small version of the whole game and starts with play, not a lobby (law 1: in play ≤ 5 s, action ≤ 10 s, result ≤ 15 s, reward ≤ 30 s, next goal ≤ 60 s, dead time ≤ 8 s / 6 s for round, action and shooter games). Funnel events from the start: copy `templates/funnel/funnel.ts` → `src/funnel.ts`, `funnel.mark(...)` at each step and `funnel.beat(...)` on every player decision (`DESIGN/FUNNEL.md`). Game feel, mechanics, elements, VFX and character behaviour come from the Roblox original; the look from the approved Steam game.
- **Contents:** one starting zone built in Blender in the approved style (ground, borders, 5–10 decor kinds, sky, fog, light); character or vehicle with controls, camera and animations as in the original; 3–5 interactive object kinds with physics and collisions; one complete short loop from the ТЗ (action → result → reward); VFX, post-processing, action sounds and royalty-free music; minimal HUD.
- **Not included:** other locations, shop, platform SDK, full mobile layout. **Included:** minimal touch controls (the phone measurement needs them) and a result screen with a progress bar and one unlock (meta stub) — the «why again» check needs it.
- **Three checkpoints for Alex**, work autonomously between them:
  - **A. Style frame** — a corner of the zone in Blender + engine screenshot beside the Steam reference (`game-art-first`).
  - **B. Game feel + first minute** — controls, camera and core mechanic on that zone, compared with the original video; all feel parameters in one config file. Then **G3**: `first_minute.py` VERDICT PASS + the cold-read subagent on its sheet (`DESIGN/FIRST_MINUTE.md`, via `game-autotest`), `npm run mechanics`, `perf_phone.py` PASS; failures → `docs/TASKS.md` and fixed before showing B. Give Alex the LAN link for a phone run; with no phone result G3 stays open («FPS на телефоне не проверен»).
  - **C. Finished scene** — objects, loop, VFX, sound, HUD, budget met; game link + comparison sheets + «как в оригинале / отличается и почему».
- Real provided models/scenes; primitives only as labelled placeholders (`// PLACEHOLDER` + listed in PROJECT_STATE).
- Debug surface from the start: `window.__game` (state, teleport, set camera, pause, seed RNG) behind `import.meta.env.DEV`.
- Stack skills: Three.js → `threejs-aaa-graphics-builder` (render polish after A, scorecard for C) and `threejs-debug-profiler` (bugs, lags, budget), see [references/threejs-skills.md](references/threejs-skills.md); PlayCanvas → its skills only if Alex enabled them. UI → `frontend-design` + `game-ui-motion-sound` (UIFX). Characters → `character-animation`. Unusual locomotion → [references/procedural-motion.md](references/procedural-motion.md).

## 8. Expansion to the end
After «MVP принят»: stages of the master plan (locations, content, economy, UI, platforms), each package with the package loop. Alex's feedback (text or voice video) is analysed like step 2 → `docs/TASKS.md` → fix → verify. Game complete → **G5** before showing a publisher or submitting: the complex QA pass, meta minimum (`DESIGN/META.md`), platform checklist (`DESIGN/PLATFORMS.md`), the publisher checklist in `DESIGN/GATES.md`. Before submission: moderator (`game-autotest`) and promo materials (`game-promo-kit`: ad/preview videos, screenshots, covers per platform rules and language).

## 9. After launch: funnel (G6)
3–7 days after publishing: platform dashboard numbers + our event diary → biggest drop → one gameplay change → new build → new funnel (`DESIGN/FUNNEL.md`; `retro` funnel mode). Numbers in `docs/LAUNCH.md`, card `DesignLibrary/games/our-<slug>.md`. Holds players → invest (content, Roblox port `DESIGN/ROBLOX.md`); doesn't → lesson to the base, next idea.

## Fast game («быстрая игра»)
Portfolio mode, publish in 2–5 days: steps −1 → 2 (skeleton) → 7 reduced. One zone, one main action, one loop, 3-horizon goals, a small meta minimum (5–10 unlocks, a collection, a daily reason to return), funnel, platform SDK. Same gate thresholds, smaller scope. Style from StyleLibrary without a board (Alex confirms in one phrase). Checkpoints A+B merged (style frame + first minute + perf); C = smoke, moderator, minimal promo (cover + 1 preview). Growth only for the game with the best funnel.

## Testing (before saying «готово»)
`tsc --noEmit`, build, dev server, budget (`threejs-debug-profiler` in Three.js), real browser (Playwright via `webapp-testing` or the built-in browser): no console errors, controls, logic, collisions/physics, camera, UI, frame time, budget. Visual claims need screenshots against the reference. Report only what actually ran.

## Working style
- Dependencies per project (npm), never global. Add a library only when it pays for itself.
- No refactors for beauty. Small runnable iterations.
- Publishing, uploading files to external services, deleting user files — ask first.
