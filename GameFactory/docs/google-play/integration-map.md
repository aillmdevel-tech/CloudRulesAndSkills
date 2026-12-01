# Кто что делает

```
Alex ─► google-play-publisher ──(креативы)──► ad-creative-factory ──(съёмка дублей)──► game-promo-kit
              ├──(трейлер, скриншоты)───────────────────────────────────────────────► game-promo-kit
              ├──(смоук, модератор)─────────► game-autotest
              └──(GitHub)───────────────────► github-account-router
```
Обратных вызовов нет: `ad-creative-factory` и `game-promo-kit` не вызывают издателя. Оба новых скилла работают и по отдельности.

| Существующее | Как используется | Изменено |
|---|---|---|
| `playgama-crazy-publisher` | веб-площадки остаются за ним; SDK-режимы порталов в Android-сборку не попадают | нет |
| `game-promo-kit` + `PromoLibrary` | единственный захватчик геймплея, трейлеры, скриншоты, обложки | нет |
| `game-autotest` | проверка игры до релиза | нет |
| `threejs-debug-profiler` | слабые телефоны | нет |
| `game-art-first/DISTINCT.md`, `LESSONS/platforms.md` | проверка «своё» до загрузки | нет |
| `github-account-router` | любой Git | нет |

Данные: исследования рекламы `GameFactory/marketing-intel/`, выпуск `WebAIGames/publish-output/<slug>/`.
