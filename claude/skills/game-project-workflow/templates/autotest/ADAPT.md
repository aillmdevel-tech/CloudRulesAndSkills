# Автопроверки: как адаптировать под новый проект

Универсально без правок: `lib/spy.js` (перехват Playgama Bridge, эмуляция рекламы), `moderator/run.py`, `moderator/rules/*.json`, серверная/браузерная часть `lib/harness.py` (build, Server, Session).
Править под игру: `lib/harness.py` → `Session.STATE/prep/tp/fall/click_hud/callouts` (всё через `window.__game`); `smoke.py` (шаги сценария); `moderator/probes.py` и `checks.py` — места с `window.__game.*` (sfx.context, econ.level, player.pos).

## Контракт игры (минимум)
`window.__game` (есть и в проде): `player` (pos, state), прогресс (уровень/XP), `sfx.context()` (AudioContext), способ телепорта и вызова смерти. Без него сначала добавить.
Playgama Bridge в игре — для проб модератора про рекламу/паузу/сохранение; если площадка другая — править `spy.js` и пробы `ads/pause/persist`.

## Приёмка (`moderator/quality.py`)
Универсально. Игра отдаёт: `[data-hint=controls]`, `[data-goal]`, `__game.hero` (или `player.avatar.root`), `__game.camera`, `__game.ready`. `game.example.json` → `tools/moderator/game.json`.

## Тесты механик и первая минута
`lib/mechanics.py` (универсально) + `examples/mechanics.example.py` → `tools/mechanics.py` (тесты на `window.__game`). `first_minute.py` → `tools/first_minute.py` + `tools/first_minute.actions.json`; требует `window.__game.funnel` (`templates/funnel/funnel.ts`: `mark` на шагах `FIRST_MINUTE.md`, `beat(kind)` на каждом решении игрока и значимом отклике — из них считается мёртвое время). Пороги ужесточаются в `tools/first_minute.gates.json` (раундовые/экшен: `{"dead_time": 6}`); exit 1 при FAIL. `perf_phone.py` → `tools/perf_phone.py`: телефонная эмуляция + CPU×4, ждёт `window.__game.ready` (или `__GAME__.ready`, или `funnel first_frame`), `renderer.info` берёт из `window.__game.renderer` — выстави его; бюджет переопределяется в `tools/perf.budget.json`; сцены — `--label` + `--start "<JS>"`.

## Установка
cp -r lib moderator → `<проект>/tools/`; `examples/smoke.spiderarm.py` → `tools/smoke.py` (эталон шагов); `pip install playwright && playwright install chromium`; скрипты в package.json (см. SKILL game-autotest).

## Эталон
SpiderArm: `examples/TESTING.spiderarm.md` (описание), `examples/smoke.spiderarm.py`. Площадки: playgama.json (номера из официальных Game Requirements), crazygames.json; Яндекс — добавить `yandex.json` того же формата.
