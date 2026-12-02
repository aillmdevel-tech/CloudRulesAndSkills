# Источники бенчмарка

Снимок 2026-12-02. Уникальных URL в `raw/`: 349 (`feel-ux-perf.md` 84, `mobile.md` 93, `platforms.md` 25, `roblox-survival.md` 118, `web-portals.md` 39). Полные ссылки — в raw-файлах рядом с каждой цифрой.

## Метки достоверности
- `[офиц]` — документация площадки, политика, издатель о своих KPI (CrazyGames, Playgama, Яндекс, YouTube, Google Play, Roblox Creator Hub, Unity, Voodoo).
- `[практика]` — кейсы и выступления разработчиков (GDC, Poki/Playgama кейсы, DevForum, PocketGamer.biz, Naavik, Deconstructor of Fun).
- `[оценка]` — наш расчёт или порог, выведенный из нескольких источников.
- `[гипотеза]` / «нет данных» — не проверено; в правила попадает только с пометкой.
- Retention (D1/D7) отдельных игр публично почти нигде не раскрыт — в базе его нет, и додумывать его нельзя.

## Официальные страницы для обновления
| Площадка | Где | Что смотреть |
|---|---|---|
| CrazyGames | docs.crazygames.com/requirements/*, /resources/basic-launch-metrics/, /sdk/ | пороги загрузки, реклама, метрики Basic Launch |
| Playgama | wiki.playgama.com/playgama/game-requirements/*, bridge-sdk changelog | 1.x–4.x требования, версия Bridge |
| Яндекс Игры | yandex.ru/dev/games/doc/ru/concepts/requirements, /release-notes | пункты 1.x–8.x, дата изменения |
| YouTube Playables | developers.google.com/youtube/gaming/playables/certification/* | stability, integration, monetization |
| Google Play | support.google.com/googleplay/android-developer (policy), developer.android.com/games/optimize/vitals | target API, vitals, реклама, Families |
| Roblox | create.roblox.com/docs (onboarding, monetization, season pass), about.roblox.com (стандарты) | аудитории, рейтинги, реклама |

## Чаще всего цитируемые домены
rolimons.com (18), appgoblin.info (15), roblox.com (15), pocketgamer.biz (13), docs.crazygames.com (12), wiki.playgama.com (10), support.google.com (10), yandex.ru (9), create.roblox.com (9), poki.com (9), threejs.org (9), developer.mozilla.org (6), doors-game.fandom.com (6), robloxrivals.fandom.com (5), naturaldisastersurvival.fandom.com (5), gdcvault.com (5), 99-nights-in-the-forest.fandom.com (5), flee-the-facility.fandom.com (5), gamedeveloper.com (5), unity.com (5), murder-mystery-2.fandom.com (5), developer.apple.com (4), mobilegamer.biz (4), robloxbedwars.fandom.com (4), naavik.co (4)

## Как обновлять
1. Снимку `raw/platforms.md` > 60 дней или площадка прислала отказ → перепроверить официальные страницы, вписать дату изменения и URL, расхождения — в `DESIGN/PLATFORMS.md` и справочники `playgama-crazy-publisher`.
2. Новая игра в базу — с доказательством успеха (публичные цифры + URL) и id в `GAMES.md`.
3. Страница не открылась (403/404) — записать, какой заменой воспользовались.

## Известные пробелы
FTUE по секундам с собственной записи нет (видео и билды не запускались, Poki — cookie-баннер без согласия Alex); GDC о раундах Fall Guys не найден; пороги рекомендаций Яндекса и метрики продвижения YouTube и Playgama официально не опубликованы; en.help.roblox.com — 403.
