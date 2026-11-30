# Premise sources: released Steam hits, films, series, anime

Every «roblox ideas», «full search» and «найди идеи» run reads both halves, so the picture is whole: what grows now, what already won elsewhere, what people are watching. Output: rows for the pool, each with source, number, date, Roblox state, interpretation.

## A. Released Steam hits (last 2 years)
Window = 24 months back from today; older hits are out of the pool and serve only as background proof of a core.
1. `scout_hits.py collect` when `$S/snapshots/steam-hits.json` is older than 30 days (≈ 15 min, run in background; repeat while «без карточки осталось» > 0), then `scout_hits.py gaps --top 80 --new`. ★ = no Roblox namesake with ≥ 500 online.
2. The Roblox column sees only namesakes. For each ★ worth keeping write the **core in one verb phrase** (hide as furniture, walk a drunk body, run a press desk) and search that phrase: `scout_compete.py "<3+ phrases>" --roblox-only`. Exit 8 has no namesake while Anomaly games hold 20k.
3. Keep: one-action core, a round ≤ 10 min, works with 2–10 people, readable in one frame, MVP ≤ 10 days. A heavy game can still give one **mini-loop**: take only that.
4. Three answers per kept hit: **нет на Roblox** → port the core · **есть слабо** (like < 75 % or visits without online) → name the missing piece · **есть сильно** → only as seasoning.

## B. Films, series, anime
1. `scout_screen.py netflix`, `alltime` (monthly is enough; both cover the last 2 years), `anime`, `premieres --days 45` (background). Local charts KR/JP/TH/TW without a world place = early signal.
2. Web search, one query each, with links and dates: new Korean / Japanese / Thai / Chinese horror, survival and «rules» series of the last 90 days; webtoons and manga getting an adaptation; western high-concept films; TikTok/Shorts of the show. Titles Alex gives in Russian are distributor names: search the Russian phrase, then the original title.
3. `scout_screen.py about "Title|…"`: Wikipedia views 30 days vs 30 before = demand number.
4. **Premise test**, all five: the rule fits one sentence · the player's verb is clear · breaking the rule has an instant visible result · it repeats with variety (new rooms, jobs, rules) · friends make it funnier or more tense. Romance, courtroom, biography and dialogue plots fail the verb.
5. Extract, in this order: **rule** («после 00:00 не отвечай третьему стуку») → **threat** → **player's verb** → **loop** → **cover frame** → what makes the 20th round different.
6. **Two titles with one premise inside 90 days = a trend**, stronger than one big title. Look for this pattern first.

**Own version only:** take the premise type; title, characters, costumes, logo, exact rules, scenes and posters stay out, and the Roblox title does not name the show. Children's audience: no gore, torture, suicide, debt or sexual themes; death becomes «уволен», «пропал», «превратился». A premise that lives only on gore → refuse.

## Score
A screen title counts as a demand source (+2) with a number and date: Netflix rank/views, Wikipedia views, Steam reviews, AniList popularity. Viewing shows interest in the premise, not that people want to play it, so demand from screens alone is ≤ 3 of 6; add a game proof (Steam or Roblox next door) to go higher. Then the usual gate: competition, «Small online», 15 questions.

Done when the report has: ≥ 10 Steam hits with one of the three answers, ≥ 10 screen titles with the premise test marks, the repeated premises, and what failed with the reason.
