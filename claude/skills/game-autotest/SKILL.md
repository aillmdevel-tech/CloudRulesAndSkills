---
name: game-autotest
description: Use when the user asks to check/test a browser game with the factory's automatic checks — "проверь игру модератором", "проверь нашим модератором", "модератор Playgama/CrazyGames/Яндекс", "можно отправлять на площадку?", "прогони смоук", "проверь что игра работает", "настрой автопроверки/смоук/модератор для проекта", "проверь первую минуту", "холодный взгляд", "протестируй механики" — and ALSO on your own: run smoke at the end of a finished stage/plan before saying «готово» in any game project that has tools/smoke.py. Calls the project's npm scripts, reads the short result, reports to the user; sets up smoke+moderator from GameFactory templates in a project that lacks them.
---

# Автопроверки игры: смоук + модератор (любой проект)

Шаблон и эталон: `/Users/mac/Downloads/WebAIGames/Rules/GameFactory/templates/autotest/` (читай `ADAPT.md` там только при настройке/правке). Эталонная реализация — SpiderArm (`tools/smoke.py`, `tools/lib/`, `tools/moderator/`, `docs/TESTING.md`).

## Что это
- **Смоук** `npm run smoke` — «игра вообще работает?» (~30–60 с, PASS/FAIL, exit 0/1, скриншоты `tools/out/smoke/`). Визуал не оценивает.
- **Модератор** `npm run moderate -- --platform <имя>` — «пройдём модерацию площадки?». Правила `tools/moderator/rules/<площадка>.json`, живой отчёт `docs/moderation/REPORT.md`, вердикт «можно / нельзя отправлять», exit 0/1.

  Приёмка `accept.*` (`quality.py`): первый кадр, подсказка, цель, табличка, обложка, двойники, свежесть правил. Ворота `gate` закрываются доказательством в `docs/moderation/manual.json`; критерии — `playgama-crazy-publisher/references/acceptance.md`. Данные игры — `tools/moderator/game.json` (образец `game.example.json`).
- **Тесты механик** `npm run mechanics` — «каждая механика делает то, что обещает?» (настроить → действие как игрок → ждать результат в `window.__game`; `tools/mechanics.py`, библиотека `tools/lib/mechanics.py`, кадры `tools/out/mechanics/`).
- **Первая минута** `npm run first-minute` — первые 120 с новичка: кадры 1…120 с, лист `tools/out/first_minute/sheet.jpg`, события воронки, время загрузки. Печатает таблицу ворот G3 и VERDICT, exit 1 при FAIL (пороги и мёртвое время — `GameFactory/DESIGN/FIRST_MINUTE.md`, ужесточение — `tools/first_minute.gates.json`; без `window.__game.funnel` = FAIL). Затем **холодный взгляд**: сабагент (Agent, без контекста проекта) получает только путь к `sheet.jpg` и промпт из `GameFactory/DESIGN/FIRST_MINUTE.md`; ведущий сверяет ответы со скелетом и пишет `docs/FIRST_MINUTE.md` (таблица PASS/FAIL по порогам). Провалы → `docs/TASKS.md` с секундой и кадром.
- **Перф телефона** `python3 tools/perf_phone.py --label <сцена> [--start "<JS входа в сцену>"]` — эмуляция 844×390@3, CPU×4: FPS p50/p95, длинные кадры, draw calls, tris, программы, heap, render scale, МБ и запросы загрузки → `tools/out/perf/<label>.json`, VERDICT, exit 1 при FAIL. Бюджет — `GameFactory/DESIGN/PERFORMANCE.md`, переопределение — `tools/perf.budget.json`. FAIL → профилировать причину по алгоритму PERFORMANCE.md, не снижать разрешение.

## Уровни (без просьбы; слово Alex о проверках главнее)
Во время разработки — только точечные проверки (одна команда, один сценарий, одна метрика). Комплексное QA — на воротах G5 (`GameFactory/DESIGN/GATES.md`), когда игра завершена.
| Что сделано | Проверка |
|---|---|
| Правка, фикс, пакет мелких правок | **точечная**: `tsc` + сборка, один прогон затронутого сценария (кадр, один тест механики или `--only`), консоль чистая |
| Этап или план завершён, перед «готово» по этапу | **смоук** один раз + тесты механик (`tools/mechanics.py`) |
| Пакет добавил контент (модели, VFX, ботов, сцену) | точечная + `perf_phone.py --label <сцена>` |
| Ворота G3 (проверка B) | `first_minute.py` VERDICT + холодный взгляд + `perf_phone.py` + `npm run mechanics` |
| **G5: игра завершена**, перед издателем или площадкой | комплексное QA: смоук, модератор, первая минута ПК + телефонный профиль, длинный прогон `--secs 240`, три холодных взгляда, `perf_phone.py` по всем сценам, soak 3 матча, чек-лист издателя из GATES.md |
| После G5, модератора и публикации; «финальный тест», «плейтест» | **плейтест новичками** — скилл `game-playtest` |

- Провалился один шаг смоука → чини и повторяй только его; полный смоук ещё один раз в конце.
- Флейк (прошло на повторе без правки) → строка в `docs/TASKS.md`, дальше. Больше двух полных прогонов на этап — только после «да» Alex.
- Alex написал «не проверяй», «проверю сам» → `tsc` + сборка и список непроверенного в отчёте.
- Только документы и конфиги → без прогонов.
- Первая минута: перед показом проверки B, после пакета правок, меняющего начало игры, и перед модератором. FAIL вердикта = ворота не закрыты, B не показывается.
- Модератор: только когда Alex просит или явно готовится отправка на площадку («залей на Playgama», «отправляем»). Площадку называет Alex; не назвал — спроси одним вопросом (или возьми из PROJECT_STATE, если там указана целевая).

## Как вызывать
1. В корне проекта есть `tools/smoke.py` и `package.json` со скриптами `smoke`/`moderate`? Нет → «Настройка» ниже.
2. Запускай из корня игры последовательно через `/Users/mac/Downloads/WebAIGames/Rules/GameFactory/scripts/qa-brief.sh`. Пример для только что собранного билда:

   ```bash
   bash /Users/mac/Downloads/WebAIGames/Rules/GameFactory/scripts/qa-brief.sh smoke -- npm run smoke -- --no-build
   ```

   Для модератора передай `moderator -- npm run moderate -- --platform X`. На Mac с `~/.local/bin/resource-run` запускай через него весь пакет команд один раз; Python — `/usr/local/bin/python3` (в homebrew-python нет playwright), exit 75 = слоты заняты, жди. Тестовый Chrome всегда с `--mute-audio`. Полный вывод сохраняется в `tools/out/qa/`. Из него читай только итог и нужный фрагмент ошибки. Для модератора читай «Вердикт» и «Замечания» из `docs/moderation/REPORT.md`.
3. Флаги: `--no-build` если сборка только что делалась; `--dev` — vite dev вместо prod; `--url` — уже запущенная игра. Порт/сервер скрипт поднимает и гасит сам; браузер Chrome headless=False.
4. Отчёт Alex по-русски, кратко: вердикт; список ✗ «правило → причина → файл для исправления» (поле `fix`); что только «вручную» (👀) — одной строкой. Если ✗ — предложи исправление, чини в рамках согласованного (для смоука — сразу, для модератора — после «ок», если правка меняет вид/геймплей), затем перезапусти ровно проваленное (smoke целиком, модератор целиком).
5. Не заявляй «прошло», если не запускал или упала сама проба (⏳ = не проверено, а не ✓).
6. Каждый ✗ подтверди до отчёта: открой кадр пробы или повтори её. Причина в самой пробе (упёрлась в стену, стартовала не там, игра ещё грузилась) — чини пробу и перезапусти, Alex такой ✗ не показывай. Пример: проба «игра продолжается после рекламы» жала W у забора лобби и дала ложный ✗.

## Настройка в проекте без автопроверок
1. Убедись, что у игры есть прод-сборка (`npm run build` → `dist/`, vite) и dev-хэндл `window.__game` (доступен и в проде) с игроком/состоянием; нет — добавь минимальный (читаемое состояние + несколько команд: телепорт/старт/сброс).
2. Скопируй из шаблона: `lib/` → `tools/lib/`, `moderator/` → `tools/moderator/`, `examples/smoke.spiderarm.py` → `tools/smoke.py` (как заготовку), `first_minute.py` → `tools/first_minute.py`, `perf_phone.py` → `tools/perf_phone.py`, `templates/funnel/funnel.ts` → `src/funnel.ts` (`funnel.mark` на шагах, `funnel.beat` на каждом решении игрока), `examples/mechanics.example.py` → `tools/mechanics.py`. Сценарий новичка — `tools/first_minute.actions.json` (клики/клавиши по секундам, без dev-команд). `pip install playwright` + `playwright install chromium` при отсутствии.
3. Перепиши под проект: `STATE`/`prep`/`tp`/`fall`/`click_hud` в `harness.py`, шаги в `smoke.py` (загрузка → ключевой путь цикла игры → смерть/рестарт → звук → консоль чистая), пробы/проверки в `probes.py`/`checks.py`, которые завязаны на `window.__game`. Правила площадок (`rules/*.json`) переносятся как есть; новую площадку — новым JSON по официальным требованиям (номера не выдумывать; источник в поле `source`).
4. `package.json`: `"smoke": "python3 tools/smoke.py"`, `"moderate": "python3 tools/moderator/run.py"`, `"mechanics": "python3 tools/mechanics.py"`, `"first-minute": "python3 tools/first_minute.py"`, `"perf": "python3 tools/perf_phone.py"`. `tools/out/` и `docs/moderation/` — в `.gitignore` по желанию (отчёт можно коммитить).
5. В `CLAUDE.md` проекта одна строка: `точечная проверка на правку · smoke в конце этапа · модератор по просьбе: npm run moderate -- --platform X → docs/moderation/REPORT.md`. Запусти, добейся PASS, покажи Alex результат.

## Поддержка
Новая механика → тест в `tools/mechanics.py` (всегда), шаг в `smoke.py` — только если это ключевой путь. Ложный ✗ пробы или нетривиальная причина ✗ → урок в `GameFactory/LESSONS/testing.md`. В ключевой путь входят **комбинации ввода** с главным действием: прыжок, бег, пауза, второй палец или клик в момент старта действия; проверка — камера, игрок и фаза в норме после комбинации (так ловится «прыжок при броске уводит камеру вверх»). Пробы модератора стартуют с безопасной точки: телепорт на открытое место перед движением. Смоук держать ≤ ~100 строк и ≤ ~1 мин. Изменились требования площадки → обновить `rules/*.json`. Улучшил шаблон в проекте → перенеси и в GameFactory `templates/autotest/` (скрипты универсальных частей).
