---
name: game-playtest
description: Use for the final test of a finished browser game by cold AI newbies — "финальный тест", "плейтест", "поиграй как новый игрок", "прогони новичками/персонами", "что не видит первый игрок", "проверь глазами новичка", and when Alex wants a game ready for the Playgama sandbox. Runs after his fixes, the local moderator and publishing. Persona subagents play the real build turn by turn with think-aloud and no project context, then report where they got lost and what to fix; the lead merges them into docs/PLAYTEST.md + TASKS.md, turns the best run into a replay script and checks stability with jittered replays.
---

# Финальный плейтест новичками

Инструменты: `/Users/mac/Downloads/WebAIGames/Rules/GameFactory/tools/playtest/` (`play.py` — плеер для агента, `trace2actions.py` — трасса → сценарий, `replay.py` — повтор сценария; справка в шапке каждого файла). Ниже `PT` = этот путь. Python с Playwright — `/usr/local/bin/python3`, тяжёлые команды через `~/.local/bin/resource-run` (exit 75 = слоты заняты: жди и повторяй).

**Пошаговый режим** (по умолчанию): `vclock.js` останавливает время игры между командами, игра идёт только внутри действия. Поэтому медленный агент может играть даже в экшен. `--realtime` нужен, если игре нужно реальное время (idle, таймеры) или в трассе пишет `game did not render`.

**Где играть:** локальная прод-сборка — все прогоны. Живой URL площадки — только по просьбе Alex: один прогон одной персоны, чтобы проверить, что опубликованная сборка совпадает с локальной. Метрики сандбокса Playgama считают реальных людей. Тест готовит игру к ним, а 100 игроков дают живые люди (чаты, Discord, r/WebGames, кросс-промо). Если Alex спрашивает про сандбокс, скажи это одной строкой.

## Шаги
1. **Контекст.** Прочитай `docs/PROJECT_STATE.md`, вердикт `docs/moderation/REPORT.md`, `docs/GAME_SKELETON.md` (колонки 01–06, 09–11) и `GameFactory/LESSONS/testing.md`. Модератор не пройден или игра не опубликована — отметь это в шапке отчёта и продолжай.
2. **Сборка.** `npm run build` в корне игры (лог в `tools/out/qa/`). Готово, когда есть свежий `dist/`.
3. **Персоны.** Возьми `tools/playtest.json` проекта (`{"personas": [...], "realtime": false}`), иначе набор по умолчанию из [references/personas.md](references/personas.md). Имя прогона — `<персона>-<ММДД>`.
4. **Прогон каждой персоны** (не больше двух одновременно, каждая со своим `-r`):
   1. `resource-run /usr/local/bin/python3 PT/play.py -r <run> start --project <игра> --persona "<персона>" <флаги персоны>`.
   2. Открой первый кадр. Игра загружена и видна → дальше. Пустой экран или ошибка → `stop`, чини причину, не трать персону.
   3. Запусти сабагента: Agent, `general-purpose`, описание `Playtest <run>`. Промпт — [references/player-prompt.md](references/player-prompt.md) с подставленными полями, и больше ни слова об игре. Двоих сразу запускай с `run_in_background: true`.
   4. Когда сабагент вернулся: `python3 PT/play.py -r <run> stop`, открой `trace.md` и `sheet.jpg`. Прогон засчитан, если в нём ≥ 5 ходов, отчёт в нужном формате и сабагент брал только кадры. Иначе перезапусти эту персону.
5. **Сводка.** Собери `docs/PLAYTEST.md` по [references/report.md](references/report.md). Каждую P1 подтверди кадром: открой кадр, который назвал игрок. Если игрок ошибся в прочтении, а игра показывает всё ясно, пиши это как «сигнал слабый», а не как баг. Проблемы P1 и P2 перенеси в `docs/TASKS.md` с секундой и кадром.
6. **Сценарий новичка.** Возьми прогон, который продвинулся дальше всех: `python3 PT/trace2actions.py <out прогона> --out <игра>/tools/playtest.actions.json --secs 120`.
7. **Повтор.** `resource-run /usr/local/bin/python3 PT/replay.py --project <игра> --runs 5` (флаг `--mobile`, если сценарий снят с телефонной персоны). Каждый ✗ проверь по `runN_last.jpg` и ошибкам. Ложный ✗ (сценарий упёрся в другое расположение UI) идёт в TASKS как «сценарий», а не как «игра».
8. **Отчёт Alex.** Коротко: P1 списком (проблема → секунда → что сделать), оценки персон, повтор N/N, путь к `docs/PLAYTEST.md`. Затем вопрос: чинить P1 сейчас? После правок повтори шаги 2–7 теми же персонами и добавь в таблицу оценок колонку «было».
9. **Память.** Обнови `docs/STATUS.md` и `docs/PROJECT_STATE.md`. Нетривиальный сбой инструмента запиши уроком в `LESSONS/testing.md`.
