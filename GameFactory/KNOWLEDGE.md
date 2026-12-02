# KNOWLEDGE: где лежит знание и как его применять

Указатель для Claude. Найди строку под задачу, открой указанное, потом работай. Всё ниже не зависит от проектов игр.
`GF` = эта папка, `PL` = `<папка игр>/PromoLibrary`, `SK` = `~/.claude/skills`.

## Задача → что открыть
| Задача | Сначала | Потом |
|---|---|---|
| Вкус Alex: какие игры нравятся и почему | `GF/StyleLibrary/TASTE.md` (14 игр Steam) | `StyleLibrary/games/<игра>/CARD.md` + `img/`, `genres/` |
| Что Alex нравится в игре своими словами | `GF/ReferenceNotes/Ragdoll Physics/docs/reference/hyper-realistic-ragdoll/2026-11-27_alex-voice-likes.md` | `GF/DesignLibrary/games/` (записи с голосом, строки «Alex сказал») |
| Придумать или проверить идею | `GF/DESIGN/CONSTITUTION.md`, `IDEA_FILTER.md` | `GF/DesignLibrary/` (PATTERNS, HOOKS, BUNDLES, `scout/`), скилл `game-idea-scout` |
| Правила жанра, площадки, ворота качества | `GF/DESIGN/GENRES.md`, `PLATFORMS.md`, `GATES.md` | `GF/DESIGN/PERFORMANCE.md`, `META.md`, `FIRST_MINUTE.md` |
| Как устроены успешные игры порталов, мобилок, Roblox (FTUE, ядро, мета, монетизация, перф) | `GF/DesignLibrary/benchmark/PATTERNS.md` | `benchmark/GAMES.md` (таблица игр), `SOURCES.md`, `raw/` |
| Игра тормозит или мыльная | `GF/DESIGN/PERFORMANCE.md` (бюджет, алгоритм) + `templates/autotest/perf_phone.py` | скилл `threejs-debug-profiler`, `GF/LESSONS/threejs.md` |
| Вести игру от идеи до релиза | `GF/WORKFLOW.md` | скилл `game-project-workflow` |
| Игра в Roblox | скилл `roblox-game-builder` + `SK/roblox-game-builder/references/` (советы авторов, реклама, live ops, кейсы) | `GF/DESIGN/ROBLOX.md`, затем 34 скилла `roblox-*` по этапу |
| Как выглядят, затягивают и зарабатывают топ-игры Roblox | `GF/RobloxLibrary/STYLE.md` | `REFS.md` → кадры `refs/`, `notes/` (разборы каналов), `transcripts/` |
| Трейлер, реклама, превью, обложка | `GF/LESSONS/promo.md` (правила Alex) + скилл `game-promo-kit` | `PL/2026-11-24 Roblox промо по жанрам/<жанр>/Паттерны жанра.md` → `<игра>.md` (по секундам) → видео и кадры |
| Продвижение веб и Google Play | `PL/…/Как продвигать игру — веб и Google Play.md` | `PL/…/Разбор превью и рекламы.md` |
| Разобрать видео-референс, сделать раскадровку | скилл `game-reference-analysis`, `GF/tools/media_intake.py` | образец: `GF/ReferenceNotes/README.md` и `ReferenceNotes/<игра>/storyboard/` |
| Геймфил в числах (удары, падения, захват, NPC) | `GF/ReferenceNotes/Ragdoll Physics/docs/spec/FEEL_TARGETS.md` | `…/references/library/*/NOTES.md`, `GF/MECHANICS/` |
| Кадр стиля, локация, Blender | скилл `game-art-first`, `GF/DESIGN/DISTINCT.md` | `GF/StyleLibrary`, `GF/RobloxLibrary/STYLE.md` |
| UI, анимации, звуки | скилл `game-ui-motion-sound` | `GF/UIFX` |
| Перед правками и после бага | `GF/LESSONS/<тема>.md` | допиши урок |
| Публикация на площадках | скилл `playgama-crazy-publisher` | `GF/LESSONS/platforms.md` |
| Google Play, ASO, предрегистрация, закупка | скилл `google-play-publisher` | `GF/docs/google-play/` (доступы, карта скиллов) → `WebAIGames/publish-output/<slug>` |
| UA-реклама, playable, реклама конкурентов | скилл `ad-creative-factory` | `GF/marketing-intel/` (57 просмотренных роликов, `studies/`, `competitors.csv`) |

## Как Alex любит работать (из прошлых проектов)
- Кадры для согласования быстрые и простые (вьюпорт или EEVEE, 800 px, камера игрока) плюс план сверху с подписями. Финальный рендер только по просьбе.
- Картинки ChatGPT, модели Tripo и музыка Suno делаются через его залогиненный Chrome, а не через API-ключи. Chrome включать, когда он об этом просит.
- Стиль близко к выбранному референсу: не упрощать до плоского low-poly, если выбран стилизованный реализм. Явные слова Alex в ТЗ главнее StyleLibrary.
- Референс повторять по механикам, таймингам и VFX; имена, модели, карта, HUD и тексты свои.
- Сверять с референсом по кадрам, один пункт за раз, хороший пакет сразу коммитить.
- Камера в трейлере: от третьего лица выше героя, облёт 3/4, сбоку, сверху; снизу вверх нельзя. Подпись не закрывает объект. Финал самый эпичный. Рекламный геймплей без музыки и подписей. Подробно `LESSONS/promo.md`.

## Главные референсы прошлых игр
| Тема | Референс | Разбор |
|---|---|---|
| Ragdoll-песочница, физика NPC | Hyper Realistic Ragdoll, Ragdoll Physics (Roblox) | `ReferenceNotes/Ragdoll Physics` |
| Раскопка огромного объекта | No Asteroids (Steam), Clean the Moon (Roblox) | `ReferenceNotes/NoAsteroid` |
| Кооп-воришки, мех и мягкий свет | Dumpster Gang | `ReferenceNotes/RaccoonGang` |
| Процедурные ноги, лазание | +1 Spider Arm (Roblox) | `ReferenceNotes/SpiderArm` |
| Бросок, редкости, темп с нуля | Throw a Seed (Roblox) | `ReferenceNotes/ThrowSeed` |
| Бедствия по словам игроков | Survive Your Ideas (Roblox) | `ReferenceNotes/Survive Your Ideas` |
| Хоррор на смене, проверка гостей | Animal Hospital (Roblox; механики, гайды thespike.gg, bloxguidesgg.com), Shift At Midnight (стиль) | `StyleLibrary/games/shift-at-midnight` |

## Чего здесь нет
Код и планы игр, исходные видео из `references/` отдельных игр. Они в приватных `GameFactoryGames` / `GameFactoryRefs`: `python3 <CloudRulesAndSkills>/scripts/archive_sync.py pull` (~9 ГБ). Если их нет на диске, работай по тексту и раскадровке.
Записи в `ReferenceNotes` датированы: это факты о референсах, а не текущие правила. Правила — `~/.claude/CLAUDE.md` и `WORKFLOW.md`.
