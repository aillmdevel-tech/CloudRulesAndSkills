# Playable: три сети — три пакета

Один исходник ([playable-starter](../assets/playable-starter)) → `build_playable.py` → раздельные сборки. Механика и вид обязаны совпадать с игрой: положи настоящие спрайты (`config.assets`: `hero`, `hazard`, `bg`), стартовые фигуры — заглушка и на выпуск не годятся.

| | Google Ads | Unity Ads | AppLovin |
|---|---|---|---|
| Пакет | ZIP ≤5 МБ, ≤512 файлов | один HTML <5 МБ | один HTML ≤5 МБ |
| CTA | `ExitApi.exit()` | `mraid.open(url)` MRAID 3 | `mraid.open(url)` MRAID 2 |
| Старт | сразу | после `ready` + `isViewable` | после `ready` |
| Ориентация | `<meta name="ad.orientation">` | обе | обе |
| Сеть | только exitapi.js | запросов нет | запросов нет |
| Магазин | по нажатию CTA | после игры и нажатия CTA | первый тап в магазин не ведёт |
| Звук | до жеста тишина | WebAudio | до жеста тишина, стоп при скрытии |
| Не подходит | предрегистрация, engagement | — | — |

## Шаги
1. Две концепции минимум, смысл каждой совпадает с роликом, который её ведёт. Новая механика — файл `src/concept_<имя>.ts` по типу `Concept` (копия starter в проекте игры, `--src`).
2. `build_playable.py --config playable.json --out publish-output/<slug>/playables` (сборщик rolldown берётся из игр на Vite). Повторная сборка даёт тот же SHA-256.
3. `validate_google_playable.py …/google-ads/*.zip`, `validate_unity_playable.py …`, `validate_applovin_playable.py …` с `--shots`. Открой кадры портрета и ландшафта.
4. Официальная проверка (нужен аккаунт Alex): Google h5validator, Unity Ads Testing app, AppLovin Playable Preview. Результат передай `--official <ссылка или скрин>`; без него статус сети — `BLOCKED: official validator`.

Критерий: 0 ✗ во всех трёх валидаторах, кадры просмотрены, официальные проверки либо пройдены, либо названы как `BLOCKED`.

Сыграй сам: правило понятно за 3 с без текста, проигрыш возможен, победа достижима за 15–30 с, CTA не мешает игре.
