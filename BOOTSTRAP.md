# BOOTSTRAP — инструкция для Claude на новом устройстве

> Claude: Alex дал тебе этот репозиторий, чтобы ты развернул его настройку у себя. Выполни шаги по порядку,
> отвечай по-русски и кратко. Не выдумывай результаты: что не получилось — так и скажи.

## 0. Что это
Сначала прочитай `docs/SYSTEM_MAP.md` — там полная схема того, что настроено и как работает.

Полная настройка Claude Code для разработки браузерных игр (GameFactory): глобальные правила
(`claude/CLAUDE.md`), собственные скиллы (`claude/skills/`), хуки контроля контекста (`claude/hooks/`,
`claude/settings.json`), список сторонних скиллов (`third-party/`), утилиты (`tools/bin/`), MCP и аддон Blender (`mcp/`),
алгоритм, шаблоны, StyleLibrary и UIFX (`GameFactory/`).
Видео и кадры референсов лежат во втором приватном репо `aillmdevel-tech/GameFactoryMedia` (~0,6 ГБ, только для анализа).
Где код каждой игры и что есть только на исходном Mac: `docs/GAMES.md`.

**Порядок чтения, чтобы работать как на исходной машине:** `docs/SYSTEM_MAP.md` → `claude/CLAUDE.md` → `GameFactory/WORKFLOW.md` →
`GameFactory/KNOWLEDGE.md` (какое знание где: вкус Alex, референсы, раскадровки, трейлеры, Roblox).
**Игры с собственным репо не клонируй сам**, только по просьбе Alex (`docs/GAMES.md`). Диск владельца (игры без репо, `Characters/Hero`, `CharacterKit`, все `references/` с исходными видео) — флаг `--with-archive`, см. шаг 3.

## 1. Клонировать
Если репо ещё не на диске — склонируй (он приватный, нужен аккаунт **aillmdevel-tech** в `gh`):
```bash
gh auth status            # нет aillmdevel-tech → gh auth login --web (Alex подтверждает код в браузере)
gh repo clone aillmdevel-tech/CloudRulesAndSkills ~/WebAIGames/Rules/CloudRulesAndSkills
```
Спроси Alex один раз, где держать игры (по умолчанию `~/WebAIGames`). Клон лучше положить в `<игры>/Rules/`.

## 2. Проверить и доставить инструменты
Проверь: `node`, `npm`, `git`, `gh`, `python3`, `ffmpeg`/`ffprobe`, `yt-dlp`, `uv`; опционально `blender`.
Отсутствующие ставь официальным способом для ОС (macOS: Homebrew — `brew install node gh python ffmpeg yt-dlp uv`,
`brew install --cask blender`; Blender 5.2). Права администратора — только с согласия Alex.

## 3. Развернуть
```bash
bash <клон>/scripts/install.sh --games-dir <папка игр> --with-mcp --with-media
```
Скрипт: ставит `~/.claude/CLAUDE.md` с путями этой машины (старый → `.bak`), сливает `settings.json`
(хуки + outputStyle, чужие настройки не трогает), копирует хуки и свои скиллы, ставит сторонние скиллы
официальным `npx skills` (PlayCanvas сразу убирает в `~/.claude/spares`), утилиты в `~/.local/bin`
(`resource-run` — заглушка, если своей политики нет), Python Playwright + Chromium, зависимости UIFX.
`--with-media`: видео и кадры референсов в PromoLibrary и RobloxLibrary, раскадровки в ReferenceNotes. cosprite (пиксель-арт) клонируется в `<игры>/Rules/cosprite`.
`--with-archive`: диск владельца из приватных `GameFactoryGames` (DO NOT STOP, RaccoonGang, NoAsteroid, ThrowSeed, Enot, Characters, CharacterKit; ~3 ГБ) и `GameFactoryRefs` (`references/` всех игр; ~6 ГБ). Нужно ~2× места на время распаковки; уже существующие локальные файлы не перезаписываются. Отдельно: `python3 <клон>/scripts/archive_sync.py pull`.
`--with-mcp`: MCP blender, afk-rig и Roblox Studio (если Studio установлена) + аддон в Blender. Playgama MCP — вручную по `mcp/MCP.md`, когда понадобится.
Если что-то упало — исправь причину и перезапусти (скрипт идемпотентный).
Ежедневная разведка идей (по желанию Alex): `sed "s#/Users/mac#$HOME#g" ~/.claude/skills/game-idea-scout/scripts/com.gamefactory.scout.plist > ~/Library/LaunchAgents/com.gamefactory.scout.plist && launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.gamefactory.scout.plist` (снимки Steam/Roblox/YouTube в 10:00).

## 4. Проверить
- В `~/.claude/skills` есть каждая папка из `claude/skills/` плюс frontend-design, webapp-testing, grilling, frontend-visual-qa. `playcanvas-skills status` → 0 / 16. `roblox-skills status` → 0 / 34 (хук включит в Roblox-чате).
- `ls <папка игр>/PromoLibrary` → батчи с `.md`-разбивками и видео (без `--with-media` только текст).
- Понимание: без подсказок, открывая файлы, ответь Alex в 6 строках: какие игры он любит и почему; как делать трейлер (камера, финал, подписи); порядок разработки Roblox-игры; где раскадровки; как разбирать видео-референс; что нельзя копировать. Не можешь — назови, какого файла нет.
- `claude mcp list` → blender, afk-rig, Roblox_Studio (если установлена Studio). В Blender: N-панель «BlenderMCP» → Connect.
- `echo '{"cwd":"/tmp"}' | python3 ~/.claude/hooks/context_guard.py start` — без ошибок.
- `python3 -c "from playwright.sync_api import sync_playwright"`.
- Скажи Alex: открыть **новый чат** (правила, скиллы и хуки загружаются при старте сессии) и спросить
  «какие у тебя правила?» — ответ по-русски с описанием GameFactory = всё работает.

## 5. Дальше (обновления)
- Изменения пришли из репо: `git -C <клон> pull && bash <клон>/scripts/install.sh --skip-playwright`.
- Изменились видео и кадры: `bash <клон>/scripts/media_sync.sh push` (на другой машине `pull`).
- Изменились игры без репо, герой или `references/`: `python3 <клон>/scripts/archive_sync.py push` (только новое и изменённое; на другой машине `pull`).
- Изменили правила/скиллы на этой машине: `bash <клон>/scripts/sync.sh --commit "что изменилось" && git -C <клон> push`
  (правило уже есть в CLAUDE.md — Claude делает это сам).

## Чего нет в репо (и не должно быть)
Исходники `references/`, игры без репо, `Characters/Hero`, `CharacterKit` — не здесь, а в `GameFactoryGames` / `GameFactoryRefs` (`--with-archive`).
Токены, пароли, ключи API, логины `gh` / afk.ai / Playgama (входишь сам при первом вызове), история чатов, `node_modules`, код игр с собственным репо (`gh repo clone`). LevelCopier — отдельный приватный репо
`aillmdevel-tech/LevelCopier`, ставится по запросу.
