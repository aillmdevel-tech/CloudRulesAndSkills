# REFERENCES — «Енот-банда»

Пути от корня проекта `/Users/mac/Downloads/WebAIGames/RaccoonGang` или абсолютные. GF = `/Users/mac/Downloads/WebAIGames/Rules/GameFactory`. Чужие кадры и видео используются только как референс и в игру не попадают.

## 1. Правила и методика
| Источник | Путь | Что используем |
|---|---|---|
| Конституция GameFactory | `GF/DESIGN/CONSTITUTION.md` | формула 5 шагов, первая минута, цели на 3 горизонта, 20 запретов — проверка каждого этапа и критерии GAME_SPEC §16–17 |
| Roblox-правила фабрики | `GF/DESIGN/ROBLOX.md` | ворота идеи и производства для Roblox |
| Единый алгоритм | `GF/WORKFLOW.md` | проверки A / B / C, порядок этапов |
| Уроки (bug shield) | `GF/LESSONS/*.md` (gameplay, physics, ui-audio, testing, assets) | читать перед пакетом правок, дописывать после нетривиального фикса |
| Механики с тестами | `GF/MECHANICS/` | принятые тяжёлые механики (переноска, шум) записывать сюда с тестом |
| **Разборы видео авторов Roblox-игр** (скилл `roblox-game-builder`) | `~/.claude/skills/roblox-game-builder/SKILL.md` + `references/design.md`, `cases.md`, `liveops-money-thumbs.md`, `algorithm-ads.md`, `similar-channels.md`, `sources.md` | **обучение:** первые 90 с, одна механика за раз, сцена-обещание в начале, без магазина в онбординге, контекстные подсказки по триггерам, 7–9 версий туториала (`design.md` §«Первые секунды», `cases.md` — Build a Base and Steal). **Магазин:** consumables важнее passes, бесплатная версия облегчения раньше платной, предложение в момент выгоды и у места трафика, 3 ступени пассов (`liveops-money-thumbs.md` — кейс zoz3PSMqets). **Метрики:** 95 / 87 / 65 %, обучение ≈ 77 %, темп первой сессии (SKILL.md) |
| RobloxLibrary | `GF/RobloxLibrary/STYLE.md`, `REFS.md`, `notes/`, `refs/` | HUD, VFX, темп первой сессии и экономика 41 топ-игры |
| UIFX | `GF/UIFX/` (пресет Roblox Cartoon, 32 эффекта) | анимации UI и их тайминги; звуки UI делаем в Suno, не из UIFX |
| StyleLibrary | `GF/StyleLibrary/TASTE.md`, `genres/` | вкус Alex и жанровые шаблоны стиля |
| DesignLibrary | `GF/DesignLibrary/PATTERNS.md`, `HOOKS.md`, `BUNDLES.md`, `games/run-a-motel.md` | паттерны первой минуты, хуки |
| Проверка идеи | `GF/DesignLibrary/scout/2026-11-27-check-raccoon-asteroid.md` | 16/24; слабые вопросы 7 и 13 → логово; первое действие ≤ 10 с → обучение до лобби; урок Gnomes — нужна долгая цель |

## 2. Документы проекта
| Файл | Роль |
|---|---|
| `docs/handoff/GAME_SPEC.md` | **главное ТЗ первой сборки** |
| `docs/TZ.md` (v0.2) | развёрнутый фон: районы 3–6, еноты 4–7, полные таблицы UI и монетизации, разборы видео — приложения А и Б |
| `docs/archive/TZ_v0.1.md` | старая модель с открытым сервером и тайкуном — не использовать |
| `docs/NEW_CHAT_BRIEF.md` | исходный бриф Alex |
| `docs/DECISIONS.md` | журнал решений |
| `docs/PROJECT_STATE.md`, `.claude/memory-bank/*` | состояние и память |
| `docs/ART_SPEC.md` | стиль, актуален · `docs/IDEA.md`, `docs/GAME_SKELETON.md` — устарели |

## 3. Игры-референсы
| Игра | Ссылка / путь | Что берём |
|---|---|---|
| **Dumpster Gang** (Steam) — главный референс настроения, графики и пластики | https://store.steampowered.com/app/2870790/Dumpster_Gang/ · демо https://www.youtube.com/watch?v=8kbTOeR1O5k · видео `references/videos/8kbTOeR1O5k/` · кадры каждые 20 с `references/frames/dumpster-gang/f_###.jpg` (кадр n = (n−1)×20 с), листы `sheet_01..06.jpg`, ключевые кадры `references/frames/dumpster-gang/key/dg_<секунда>.jpg`, общий лист `references/frames/dumpster-gang/key_sheet.jpg` | лунная синяя ночь и тёплые лампы, мягкий low-poly, пушистые четвероногие еноты со стойкой на задних лапах с грузом, лазанье, переноска вдвоём (`dg_0880` «VERY HEAVY»), поимка и клетка со спасением (`dg_0640`, `dg_1420`), лагерь-хаб с NPC и стойкой косметики (`dg_0120`, `dg_0200`), вход в нору (`dg_0240`), «Get to the burrow» и итог с титулами (`dg_1660`, `dg_1680`), ферма как второй уровень (~15:40). **Не берём:** персонажей, названия, раскладку UI, шапки со способностями |
| **Clash of Clans** (Supercell) | https://supercell.com/en/games/clashofclans/ | **только структура лобби:** база, где у каждого здания одна функция, иконки и бейджи «!», крупные кнопки «Атака» и «Магазин» по углам. Арт и UI не берём |
| Animal Hospital (Roblox) | https://www.youtube.com/watch?v=i9lK9OfLgEY · `references/videos/i9lK9OfLgEY/` · кадры `references/frames/hospital/` (шаг 17 с), меню `references/frames/hospital/menu/` · тексты: https://allthings.how/every-animal-hospital-class-in-roblox-and-what-it-costs/, https://allthings.how/animal-hospital-skins-how-to-get-every-one/, https://beebom.com/roblox-animal-hospital-classes-guide/ | площадки запуска в лобби до 4 игроков; класс = шкалы + перк с уровнями за опыт (наш енот + мастерство); скины только косметика; класс не меняется в забеге |
| Catch 1 Billion Ducks (Roblox) | https://www.youtube.com/watch?v=84vo5-MggBo · `references/videos/84vo5-MggBo/` · кадры `references/frames/ducks/` (шаг 11 с) · https://allthings.how/catch-1-billion-ducks-beginner-s-guide-to-hunting-and-upgrades/ | разделение «в забеге / навсегда», «Create a Game» (выбор карты и числа игроков), голосование «пропустить», бесплатный бонус за лайк и группу. **Не берём:** две валюты, гачу, классы за Robux |
| R.E.P.O. (Steam), Lethal Company (Steam), E.R.P.O. (Roblox) | Steam / Roblox | физическая переноска вдвоём, точка сдачи, квота-норма с мягким провалом |
| Doors, Dead Rails, 99 Nights in the Forest (Roblox) | Roblox | лобби с площадками и отсчётом, классы за внутриигровую валюту, сбрасываемые усиления |
| Gnomes! [Steal & Escape] (Roblox) | https://www.roblox.com/games/103331563595376 | прямой конкурент: украсть и сбежать. Урок спада — нужна долгая цель |
| Steal an Egg / Break and Steal an Egg | `GF/RobloxLibrary/notes/BachaBlox.md` §7, `GF/RobloxLibrary/refs/break-and-steal-an-egg/` | баннер «RUN!» → наш «БЕГИ!», вещь над головой, кнопка Drop |
| Build a Base and Steal (кейс в разборах авторов) | `~/.claude/skills/roblox-game-builder/references/cases.md` | обучение начинается с самой вовлекающей механики; угроза показывается действием, а не текстом |
| Robot Fighter | `GF/RobloxLibrary/notes/Valtric1.md` | «Double your money?» → «×2 за ночь» в газете |
| Destroy the Sun | `GF/RobloxLibrary/notes/FoltynFamily.md` | окно настройки забега на 1–4 игроков → панель «НА ДЕЛО» |
| Run a Motel | `GF/DesignLibrary/games/run-a-motel.md` | первая минута = весь цикл |

Субтитры видео: `references/videos/<id>/subs.txt` — сжатый текст для поиска по таймкодам.

## 4. Скиллы по этапам
| Этап | Скилл |
|---|---|
| Ведение проекта, проверки A / B / C | `game-project-workflow`, `roblox-game-builder` |
| Стиль-кадр, ассеты в Blender | `game-art-first` (+ Blender MCP) |
| Сверка «референс / игра» | `game-visual-comparison` |
| Риги и анимации | `character-animation`, afk-rig MCP |
| UI-анимации | `game-ui-motion-sound` |
| Смоук, первая минута холодным взглядом | `game-autotest` |
| Трудные баги | `diagnosing-bugs` |
| GitHub | `github-account-router` |
| Промо после сборки | `game-promo-kit` |

## 5. Сервисы
| Сервис | Для чего | Подключение |
|---|---|---|
| OpenAI Images | стиль-кадры, листы персонажей, концепты вещей и скинов | `OPENAI_API_KEY`, `OPENAI_IMAGE_MODEL` в `.env` |
| Tripo | детальные модели: еноты, люди, животные, скины, ключевые вещи, фасады; при необходимости риг и анимация | `TRIPO_API_KEY` в `.env` |
| afk-rig (MCP) | риги fox и human и анимации | уже подключён, нужны кредиты |
| Blender 5.2 + Blender MCP | кит, лагерь, декор, чистка Tripo, рендер иконок, экспорт FBX | установлено |
| Suno | **вся** музыка и SFX | официального API нет [сверить]: промпты в `docs/audio/SUNO_PROMPTS.md`, файлы от Alex → `assets/audio/inbox/`; при стороннем API — `SUNO_API_KEY` |
| Roblox Studio + Studio MCP, Rojo | сборка, плейтест | вход Alex, MCP включён в Studio |
| Roblox Open Cloud | загрузка мешей, звуков и картинок, публикация в тест-плейс | `ROBLOX_OPEN_CLOUD_API_KEY`, `ROBLOX_CREATOR_*`, `ROBLOX_UNIVERSE_ID`, `ROBLOX_*_PLACE_ID` |
