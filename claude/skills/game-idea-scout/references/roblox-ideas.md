# Mode «roblox ideas»: a Roblox idea through Roblox

Result: top 3–5 ideas with references, how each was derived, and the diagnosis, stored in the living base. `B=$S/roblox-ideas`; every action goes through `scripts/roblox_ideas.py` (field list and cleaning rules: its docstring). Do not edit the JSON or `IDEAS.md` by hand.

«Покажи базу» → `list`, answer from `IDEAS.md`. «Обнови базу» and «найди идею» → all steps.

## 1. Fresh numbers
`scout_roblox.py snapshot`, `scout_steam.py released` if today's are missing, then `roblox_ideas.py refresh`. Read its alerts: a changed diagnosis or an archived idea goes to the chat.

## 2. Roblox itself
- `scout_roblox.py report --max-age 60 --top 40 --days 3`, `niches`, `clusters`.
- `roblox_ideas.py inbox --top 80`: young or growing games and Steam releases nobody has judged.
- Descriptions, server size and update dates of the 10–15 most interesting (`games.roblox.com/v1/games?universeIds=`).

Write three lists: **растёт** (positive «к рынку», like ≥ 80 %), **ниша пускает новых**, **повторяемый шаблон** (the same title pattern or authors succeeded ≥ 2 times; compare the second game with the first: smaller = fading).
Done when every list has numbers, and each inbox candidate you read is either taken further or dismissed (`dismiss` with a reason).

## 3. Outside Roblox
- `roblox_ideas.py signals`: what players type in YouTube, Google and Roblox search (lines «НОВОЕ» first), DevForum week top, news.
- YouTube: `scout_youtube.py <scratchpad>/yt --queries "a|b|c" --per 6 --detail 8` on the titles and phrases from step 2 (scratchpad, so the daily snapshot stays whole).
- Web search, one query each: Reddit (r/roblox, r/robloxgamedev), TikTok/Shorts trend, «fastest growing new Roblox games <month year>», a forum or wiki discussion of the 2 strongest templates (what players praise and complain about). Open the 2–3 best pages.
- Steam: `scout_steam.py hot`, co-op / job-sim / incremental ≤ 45 days.
- Released Steam hits, films, series, anime: [premise-sources.md](premise-sources.md), both halves.

Done when each source has an entry «что дал» with a link, or «ничего / не отвечает». Reddit and TikTok refuse scripts: search results only, so write «по поиску».

## 4. Origins: where hits come from
Hits are **mutations**: a formula proven days ago, with one part changed. Evidence, lags and the 133-game table: `$S/2026-11-30-roblox-origins.md`.
1. **Roots.** `scout_origin.py roots`: young games by the day they first averaged ≥ 10k (★ = ≤ 14 days ago, the formulas to mutate now). `dossier PLACE,…` for the 5–8 most copyable: ancestor games, creator's earlier games, description, daily curve.
2. **Decompose** each root: **modifier** (what is new: Realistic, But Guns, Can You Pass, hands-on job, rule each round) × **noun** × **loop** × **cover frame**. Write its origin with a date: Roblox ancestor · Steam · mobile · Minecraft/YouTube/TikTok · a dead predecessor with one part missing. Origin without a dated source = «гипотеза».
3. **Window.** `scout_origin.py wave "kw|kw" --match REGEX --since <root's birth> --root PLACE`:
   - «ОТКРЫТО» → same modifier, new noun.
   - «ТОЛЬКО С ДРУГИМ…» → other verb or object (copies of Throw Food with only a new target topped out at 5–8k, changed verb or object reached 14–55k).
   - «ПОЗДНО» → carry the modifier to another genre.
   Winners of past waves entered 4–19 days after the root reached ≥ 10k, so an idea whose MVP lands later is scored as late.
4. **Mutate**, one of five moves, each with its proof:
   - **noun shift**: modifier + a noun with a crowd outside Roblox (mobile ≥ 10M installs, Steam ≥ 1k reviews, YouTube) and no direct Roblox game;
   - **missing piece**: a dead or old game with visits + what it lacked (agency, goal, quality);
   - **fix the leader**: leader ≥ 5k with like < 75 % → same fantasy, the complaint fixed;
   - **import**: a Steam or mobile hit with a one-action core that Roblox lacks or does badly: fresh (≤ 60 days) rides the wave, older needs a live audience now;
   - **premise**: a film or series rule turned into a loop, best when two titles of the last 90 days share it ([premise-sources.md](premise-sources.md)).
5. **Counter-check** every draft: the same move that failed (name, number), because the search hides dead games. Seen failing: same noun again, same verb with a new target, «Illegal X» without the shooting, height without skill.
6. **Cover and audience**: one frame readable without text; the Kids/Select default bans free-form drawing and chat needs an age check, so those ideas reach fewer players.

Done when every ★ root has a row (origin, window, move taken or refused with the reason) in the report.

## 5. Ideas
At least 10 drafts, at least 2 from each of the moves of step 4 where the roots allow it, plus typed phrases without a good game. Mix by step 2 of SKILL.md when a draft needs a loop. One line per draft: formula + numbers.
Then `scout_compete.py "<3+ kw>" --roblox-only` for all drafts, gate «Small online» from SKILL.md. Drop «забито» and «узкая ниша» into the report's «Отсеяно».

## 6. Judge and store
For the survivors fill every field (all 15 questions with evidence, 20 bans, online chain in `retention` and `risks`), then `add FILE.json`. The script refuses an idea without references, derivation, dated numbers or a question. Rules:
- `refs`: 2–4 games, what to take and what not; one of them a small competitor with the lesson why it stayed small.
- `derived`: facts → step of thought → idea, so Alex can argue with it.
- `sources`: the pages whose number is the demand proof; the script tracks Roblox and Steam ones.
- `also`: strong direct analogs with other names.
- Re-review ideas marked «пора пересмотреть» (`add` with the updated object) or `archive` them with a reason; `verdict` «не брать» → archive at once.
- Top 3–5 → `status ID top`; Alex took one → `in_work`.

## 7. Answer
Report `$S/YYYY-MM-DD-roblox-ideas.md` (lists of steps 2–3, root table of step 4, drafts, rejected with the diagnosis, no data). Chat ≤ 20 lines, per idea: warning first if the gap ≤ 0 · formula · total (questions + demand + gap + speed) · proof numbers with date · 2–3 reference links · how derived in one sentence (root + move) · the window and its last sensible release date · the weakest link. Then what changed in the base: added, updated, archived. If no idea reaches 16/24 with gap > 0, say «сильной идеи сейчас нет» and name the best prototype candidate.

## Stock simulators (tap → number → world change → pets, rebirths, offline income)
Alex asks for «стандартную Roblox-игру», «адаптацию популярной механики» → run steps 1, 4–7 with these changes. Evidence: `$S/2026-11-30-stock-sims.md`.
- **Source:** `scout_templates.py report` (scan older than 3 days → `scan`, ~20 min). Pick a family by its 15–45-day cohort, never by 0–14 (take-off median 16 days: Fish for Secret Animals had 35 online on day 9, 12k on day 18).
- **Two formulas:** *distance* (one timed verb → further = rarer creature → pen income → train stat → zones; ceiling 10–50k, short wave) and *+1* (tap = number → obstacle visibly goes → reward seen inside it → pets, rebirth, worlds; usual ceiling 2–7k, like 94–99 %, lives for weeks).
- **Move:** change ≥ 2 of four parts: verb · direction (far → up → down → inside) · what appears · why friends. One changed word fails (Throw Food For Dragons 407, Melt Ice for Treasure 86). Winners' verbs already exist dead under other teams (Whistle For Animals 213 vs Wake Up An Animal 10k), so quality and cover decide too: `--verbs "word"` shows both.
- **Cover:** one projectile or creature fills the frame, plain sky, giant mouth or «?», no scene.
- **IP:** Evolution leaders ride Venom, Iron Man, Jutsu; take the ladder of forms, not the franchise.
