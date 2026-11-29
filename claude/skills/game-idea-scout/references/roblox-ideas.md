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

Done when each source has an entry «что дал» with a link, or «ничего / не отвечает». Reddit and TikTok refuse scripts: search results only, so write «по поиску».

## 4. Ideas
Combine by step 2 of SKILL.md. At least 8 drafts, at least 2 from each of: growing game moved to another theme · repeatable template · Steam hit not on Roblox · typed phrase without a good game. One line per draft: formula + numbers.
Then `scout_compete.py "<3+ kw>" --roblox-only` for all drafts, gate «Small online» from SKILL.md. Drop «забито» and «узкая ниша» into the report's «Отсеяно».

## 5. Judge and store
For the survivors fill every field (all 15 questions with evidence, 20 bans, online chain in `retention` and `risks`), then `add FILE.json`. The script refuses an idea without references, derivation, dated numbers or a question. Rules:
- `refs`: 2–4 games, what to take and what not; one of them a small competitor with the lesson why it stayed small.
- `derived`: facts → step of thought → idea, so Alex can argue with it.
- `sources`: the pages whose number is the demand proof; the script tracks Roblox and Steam ones.
- `also`: strong direct analogs with other names.
- Re-review ideas marked «пора пересмотреть» (`add` with the updated object) or `archive` them with a reason; `verdict` «не брать» → archive at once.
- Top 3–5 → `status ID top`; Alex took one → `in_work`.

## 6. Answer
Report `$S/YYYY-MM-DD-roblox-ideas.md` (lists of steps 2–3, drafts, rejected with the diagnosis, no data). Chat ≤ 20 lines, per idea: warning first if the gap ≤ 0 · formula · total (questions + demand + gap + speed) · proof numbers with date · 2–3 reference links · how derived in one sentence · the weakest link. Then what changed in the base: added, updated, archived. If no idea reaches 16/24 with gap > 0, say «сильной идеи сейчас нет» and name the best prototype candidate.
