# BarberImpire · требования площадок (CrazyGames, YouTube Playables, Playgama)

Проверено 2026-12-02 по живым официальным страницам (ссылки у каждого блока). Только факты из документации; наши выводы помечены «→ вывод». MUST/SHOULD у YouTube — по их RFC 2119: MUST = отказ в публикации, SHOULD = рекомендация.

Источники:
- CrazyGames: [Technical](https://docs.crazygames.com/requirements/technical/), [Gameplay](https://docs.crazygames.com/requirements/gameplay/), [Ads](https://docs.crazygames.com/requirements/ads/), [Quality guidelines](https://docs.crazygames.com/requirements/quality/), [SDK intro HTML5 v3](https://docs.crazygames.com/sdk/intro/), [Game module](https://docs.crazygames.com/sdk/game/), [Data module](https://docs.crazygames.com/sdk/data/).
- YouTube Playables: [обзор требований](https://developers.google.com/youtube/gaming/playables/certification/requirements), [Stability](https://developers.google.com/youtube/gaming/playables/certification/requirements_stability), [Integration](https://developers.google.com/youtube/gaming/playables/certification/requirements_integration), [Design](https://developers.google.com/youtube/gaming/playables/certification/requirements_design), [i18n/L10n](https://developers.google.com/youtube/gaming/playables/certification/requirements_i18n_l10n), [Monetization](https://developers.google.com/youtube/gaming/playables/certification/requirements_monetization), [Privacy & Data](https://developers.google.com/youtube/gaming/playables/certification/requirements_privacydata), [Trust & Safety](https://developers.google.com/youtube/gaming/playables/certification/requirements_trustsafety), [Accessibility](https://developers.google.com/youtube/gaming/playables/certification/requirements_accessibility), [SDK reference](https://developers.google.com/youtube/gaming/playables/reference/sdk), [Getting started](https://developers.google.com/youtube/gaming/playables/reference/getting_started), [FAQ](https://developers.google.com/youtube/gaming/playables/support/faq), [Developer Portal](https://developers.google.com/youtube/gaming/playables/developer_portal), [Revision history](https://developers.google.com/youtube/gaming/playables/certification/revisionhistory) (последняя правка 2026-10-16, монетизация).
- Playgama: [Game Requirements](https://wiki.playgama.com/playgama/game-requirements) → [Technical](https://wiki.playgama.com/playgama/game-requirements/technical-requirements), [Ads & Payments](https://wiki.playgama.com/playgama/game-requirements/advertising-requirements), [UX](https://wiki.playgama.com/playgama/game-requirements/user-experience-requirements), [Content](https://wiki.playgama.com/playgama/game-requirements/content-requirements), [Platform-specific](https://wiki.playgama.com/playgama/game-requirements/platform-specific-requirements); Bridge: [API, Required steps](https://wiki.playgama.com/playgama/bridge-sdk/api), [Platform](https://wiki.playgama.com/playgama/bridge-sdk/api/platform), [Storage](https://wiki.playgama.com/playgama/bridge-sdk/api/storage), [Changelog](https://wiki.playgama.com/playgama/bridge-sdk/changelog) (актуальная версия v2.5.0 от 2026-12-01); гайды [Performance](https://wiki.playgama.com/playgama/guides/performance-and-optimization), [First session](https://wiki.playgama.com/playgama/guides/game-development/first-session), [Responsive layout](https://wiki.playgama.com/playgama/guides/game-development/responsive-layout), [Controls](https://wiki.playgama.com/playgama/guides/game-development/controls).

---

## 1. CrazyGames

**Оригинальность / контент**
- Названия, ассеты и контент оригинальны. Контент — PEGI 12, аудитория 13+ (детский сайт без монетизации).
- Quality guidelines: избегать общих названий («Chess»), не менять жанр/имя/картинки после подачи; один стиль на всю игру; высокое разрешение без артефактов. Это best practices, а не чек-лист отказа, но фабрика уже получала отказ «overall quality» (урок Hungry Zoo, `GameFactory/LESSONS/platforms.md`).
- Повторные несоответствующие подачи могут ограничить будущие подачи.

**Загрузка**
- Начальная загрузка ≤ 50 MB (≤ 20 MB для попадания на мобильную главную); всего ≤ 250 MB; файлов ≤ 1500.
- С SDK начальная загрузка считается до первого `gameplayStart` (меню и доп. загрузки не входят); без SDK — весь размер.
- Внешне хостящиеся файлы: время до геймплея ≤ 20 с. Только относительные пути.
- Должна работать в Chrome и Edge; плохо в Safari — отключат там; Chromebook 4 GB RAM — отключат, если не плавно.
- «Only compressed builds (Brotli or Gzip)» и «development builds won't run» — в SDK intro, по контексту про Unity → для нас не блокер [вывод].

**SDK** — HTML5 SDK v3: `<script src="https://sdk.crazygames.com/crazygames-sdk-v3.js">` в `<head>` до кода игры, затем `await window.CrazyGames.SDK.init()` (на экране загрузки). `SDK.environment`: `local` (localhost, реклама — оверлей), `crazygames`, `disabled` (на чужих доменах вызовы бросают ошибку).
- Basic launch: SDK необязателен, реклама запрещена; если SDK есть — `gameplayStart` при выходе в играбельное состояние.
- Full launch: обязательны `game.gameplayStart()` / `game.gameplayStop()`; Data module для прогресса и User module — «если применимо»; `loadingStart()/loadingStop()` — опциональны.
- `gameplayStart` — при старте/возврате в игру (после паузы, revive, след. уровня). Первый вызов фиксирует начальный размер загрузки. `gameplayStop` — на каждой паузе (меню, конец уровня); при уходе фокуса не вызывать, это делает площадка.
- `happytime()` — только на крупных достижениях (рекорд, босс), не на каждом уровне и подборе.
- `reportGameCompletedPercentage(0..100)`, `setGameContext()` — опциональны.
- Звук: `game.settings.muteAudio` (перекрывает внутренние тумблеры) + `addSettingsChangeListener`. Локально: `?muteAudio=true`.
- Язык: `user.systemInfo.locale`, fallback English. Тип устройства — из systemInfo, не по тач-детекту.
- Реклама только через SDK (`ad.requestAd('midgame'|'rewarded', callbacks)`), баннеры — модуль `banner`.

**Сохранения** — Data module (`SDK.data.getItem/setItem/removeItem/clear`, как localStorage):
- ≤ 1 048 576 байт (1 MB) в JSON; при превышении `dataLimitExcedeed` и данные больше не бэкапятся.
- Залогиненные — облако аккаунта, гости — localStorage SDK; при входе SDK сам мигрирует гостевые данные.
- Запись дебаунсится 1 с (иногда до 30 с). Нужен тумблер «Progress Save» в заявке, иначе `dataModuleDisabled`.
- Не полагаться на свой localStorage; сначала читать, потом писать.

**Управление**
- Мышь и клавиатура обязательны; тач — если игра заявлена мобильной.
- Десктоп — ландшафт; портрет допустим с полосами/фоном по бокам. На мобильных ориентации указываются в заявке, поворот просит сайт — свою блокировку не делать.
- Мобильные: `user-select:none` на body, safe-area в приложении CrazyGames, iOS — `AudioContext.resume()` внутри жеста.
- Quality: раскладки (AZERTY → ZQSD), не использовать Esc (выход из fullscreen) и Ctrl/Cmd+W.
- Физика одинакова на 60/144/165 Гц.

**Звук** — отдельного раздела нет; требования: глушить только когда реклама реально стартовала (`adStarted`) и включать после; уважать `muteAudio`; ровная громкость (quality).

**Запрещено**
- Своя кнопка fullscreen (CG даёт её сам).
- Кросс-промо внешних/внутренних игр и платформ; App Store-ссылки в игре — никогда. Разрешены (не главным CTA): Discord/сайт студии (не на играбельную веб-версию), десктопные store-ссылки в меню/в конце демо, ссылки на игры той же серии, Privacy/Terms.
- Реклама не через SDK; midgame на навигационных кнопках (меню, настройки, магазин) и во время активной игры.
- Rewarded: обязательный для прохождения, цепочки из нескольких роликов, кнопка во время активной игры, спрятанный/задержанный отказ (отказ равен кнопке по размеру, шрифту, цвету), награда при `adError`, revive после каждой смерти, сочетание midgame между уровнями + «смотри rewarded, чтобы продолжить».
- Баннеры: во время игры, на экранах < 5 с в среднем, перекрывающие UI, > 2 на экран.
- AdBlock: нельзя блокировать или штрафовать; неработающие rewarded-кнопки не должны быть кликабельны; без попапов.
- Full launch: «direct to gameplay» — сразу в игру, максимум 1 клик.
- Частоту midgame ограничивает SDK (не чаще 1 раза в 3 мин), лишние запросы игнорирует.

**iframe / размер окна** — текст и картинки читаемы при DPR 1 в 16:9-iframe: десктоп 907×510, 1216×684, 1077×606, 821×462; fullscreen 1366×768, 1920×1080, 1536×864, 1280×720; мобильный 800×450; планшет 1080×607. Sitelock — разрешить все домены CG и приложения.

**Локализация** — английский обязателен; переводы качественные; язык из SDK `locale`, fallback English.

**Данные** — если собираются персональные данные помимо событий SDK, нужно ненавязчивое уведомление Terms/Privacy.

---

## 2. YouTube Playables

**Доступ** — публикация через Playables Developer Portal; нужен канал, уже подключённый к Playables (onboarded), и права менеджера канала; до 10 игр в ревью одновременно, до 200 игр на канал; релиз — через Partner Manager. Playgama тоже возит игры на YouTube, но только отобранные лучшие тайтлы ([Platform-specific](https://wiki.playgama.com/playgama/game-requirements/platform-specific-requirements)). → вывод: прямой выход на YT — только при наличии onboarded-канала; иначе через отбор Playgama.

**Оригинальность / контент**
- MUST: соблюдать Community Guidelines; аудитория 13+, нельзя «made for kids»; нельзя вводящие в заблуждение title/thumbnail/description.
- MUST: права на IP, товарные знаки, музыку, personality rights; не дубликат и не «substantially identical» другой Playable (правило от 2026-08-25). FAQ: шаблоны из ассет-сторов нужно «significantly modify» — геймплей, UI-раскладка и основные ассеты; смены героя и названия мало.
- MUST: в thumbnails, описании и названии — без брендинга и логотипов.
- MUST: игра сообщает, что контент закончился (после последнего уровня).
- При включённой монетизации — advertiser-friendly контент.

**Загрузка (Stability)**
- Начальный бандл (от начала загрузки до `gameReady`) MUST < 30 MiB, SHOULD < 15 MiB.
- Весь бандл MUST < 250 MiB; SHOULD грузить минимум и лениво догружать остальное.
- Каждый файл MUST < 30 MiB, SHOULD < 512 KiB.
- Файлов MUST ≤ 8000; имена — только буквы, цифры, `_ - .`; только относительные пути.
- Загрузка до интерактива SHOULD < 5 с.
- Пиковая JS-куча MUST ≤ 512 MB (иначе iOS Safari падает); MUST не крашиться и не ронять YouTube.
- MUST: стандартные Web API (JS, Canvas, WebGL); все поддерживаемые YouTube браузеры + приложения Android и iOS.

**SDK** — `<script src="https://www.youtube.com/game_api/v1"></script>` MUST загружаться до любого кода игры; локально SDK — no-op, проверка через Test Suite. Глобальный `ytgame` переопределять нельзя; `ytgame.IN_PLAYABLES_ENV` — признак среды.
- MUST `ytgame.game.firstFrameReady()` — когда показан экран загрузки/сплэш, явно сообщающий о загрузке; без него игру не покажут; вызывать до `gameReady`.
- MUST `ytgame.game.gameReady()` — только когда можно взаимодействовать (меню или игра); нельзя при видимом экране загрузки. До этого YouTube не убирает свой спиннер.
- MUST звук: `ytgame.system.isAudioEnabled()` (SHOULD для начального состояния) + `onAudioEnabledChange` (MUST). Уважать системный звук и громкость устройства; звук не играет неожиданно; при YouTube-mute игровые регуляторы не влияют на вывод.
- MUST пауза: после `ytgame.system.onPause` остановить всё (цикл, музыку, ввод, сеть, рендер), продолжать только по `onResume`. MUST NOT использовать Page Visibility API и похожие web API — только onPause/onResume. SHOULD сохраняться на onPause.
- Реклама (MAY): `ytgame.ads.requestInterstitialAd()`, `requestRewardedAd(rewardId)` (промис → true, если награда положена; rewardId уникален на тип награды, без данных пользователя). Включается в Portal (Interstitial/Rewarded), pre-roll YouTube делает сам. FAQ: запрашивать interstitial на каждой естественной паузе — частоту решает система.
- Рекомендовано: `ytgame.system.getLanguage()`, `ytgame.engagement.sendScore({value})` (лучший счёт = лучший счёт в сейве), `ytgame.health.logError/logWarning`. Есть TS-типы (`index.d.ts`) и Test Suite.
- Аналогов `happytime`, `gameplayStart/Stop` нет.

**Сохранения**
- MUST `ytgame.game.saveData(string)` при материальном прогрессе (смена уровня), если игрок ожидает сохранения; MUST NOT любой другой механизм сохранения прогресса.
- MUST дождаться `loadData()` до первого `saveData()` (иначе запрос отклоняется).
- Строка — валидная UTF-16 (`String.isWellFormed()`), сейв MUST < 3 MiB, SHOULD < 500 KiB. Финальный сейв при выходе — best effort, до 64 KiB.
- MUST читать сейвы прошлых версий без ошибок; SHOULD автосейв на вехах.

**Управление (Design)**
- MUST тач для всех взаимодействий; MUST мышь для всех взаимодействий (и меню, и геймплей); SHOULD клавиатура для направлений/текста.
- MUST адаптивность ко всем соотношениям (9:32, 9:21, 9:16, 3:4, 1:1, 4:3, 16:9, 21:9, 32:9) и смене окна без потери состояния; SHOULD заполнять окно, иначе по центру с pillarbox/letterbox. MUST NOT блокировать ориентацию.
- SHOULD закрывать модалки по Esc; MUST NOT `preventDefault()` на Esc.
- MUST не терять и не задерживать ввод; чёткий рендер текста и графики на всех DPI. Хаптика — только с тумблером.

**Звук** — см. SDK. SHOULD NOT общая кнопка mute в игре (её даёт YouTube); MAY раздельные регуляторы музыки/эффектов.

**Запрещено**
- Внутриигровые призывы «поделиться»; кликабельные внешние ссылки (кроме `openYTContent` на YouTube-контент); доп. пользовательские соглашения; иконки, похожие на кнопки Playables (close, mute, menu) рядом с ними; кнопка выхода/quit.
- Любые внешние запросы, кроме API Google/YouTube; обход блокировки; QR-подобная графика; доступ к буферу без явного paste; сбор персональных данных (имя, возраст, ник, пароль) и экраны логина/регистрации.
- Обфускация (минификация и транспиляция TS разрешены). Игра — SPA. YouTube может отклонить игру, которую не может проверить из-за **WASM, eval(), Web Workers**; лимит размера/сложности кода не опубликован.
- Монетизация, реклама, покупки через внешние сервисы; награды с реальной ценностью; rewarded без явного opt-in, автозапуск, принуждение к клику, блокировка прогресса до просмотра; interstitial во время игры или между экранами одного содержания.
- Раздавать dev/staging-ссылки сертификации наружу.

**iframe / размер окна** — любые соотношения (см. выше); без чёрных/размытых полос на десктопе — это уже требование Playgama к YT-кандидатам.

**Локализация** — MUST английский; язык только из `getLanguage()`, MUST NOT `navigator.language(s)`; язык не хранить в сейве.

**Доступность** — SHOULD WCAG AA; SHOULD AGI-теги, ложные теги запрещены.

---

## 3. Playgama (Bridge)

**Оригинальность / контент** (раздел 4)
- 4.2.1–4.2.5: все материалы свои/разрешённые; не копия игры каталога и не дубль своей игры; без чужих названий, логотипов, музыки, персонажей (пример: Brawl Stars, Sprunki, Squid Game); не выдаёт себя за официальный бренд.
- 4.3.1 ИИ-ассеты можно, но не игра целиком из генерации; 4.3.2 интерфейс сделан под игру, без emoji вместо иконок и шаблонного вида.
- 4.1.x: без реалистичного насилия, политики, религии, эротики, мата, азартных игр и биржевых симуляций; 4.1.12 фильтр мата в нике/чате.
- 3.1.x: есть прогресс или механика вовлечения; растущая сложность; обучение через туториал, не стеной текста. 3.5.1 название в игре = название в заявке.

**Загрузка / сборка**
- 1.3.1 весь архив ≤ 300 MB; 1.3.2 `index.html` в корне, имена файлов и папок латиницей; 1.3.3 пик памяти при старте < 2 GB (автопроверка отклоняет).
- 1.2.5 никаких внешних ресурсов — всё внутри архива; 1.2.4 без внешней аналитики (GA4 и т.п.).
- Гайд Performance (цели, не правило): начальная загрузка < 5 MB, максимум 20 MB; первый играбельный кадр < 5 с, не больше 10 с; память < 300–500 MB на мобильных; текстуры ≤ 2048 px на мобильных, KTX2/Basis.
- Для YT-кандидатов: начальный билд ≤ 30 MB, ≤ 8000 файлов, без внешних вызовов, портрет + адаптированный ландшафт без полос, средний playtime желательно > 8 мин. Для CG-партнёрства (пометка: Playgama сейчас не публикует на CrazyGames) — загрузка ≤ 5 с, 20+ мин вовлечения.

**SDK** — Playgama Bridge (npm `@playgama/bridge`, текущая v2.5.0). Required steps (обязательны все 8):
1. `playgama-bridge-config.json` в архиве рядом с `index.html` (без него автопроверка падает).
2. Скрипт Bridge — первый `<script>` в `<head>`, без `async`; `await bridge.initialize()` до загрузки движка и ассетов. Для JS/TS порядок обязательный: Bridge → загрузка игры с `bridge.setGameLoadingProgress(0..100)` → `game_ready`. До initialize ничего не рисовать (ни canvas, ни своего лоадера).
3. Язык из `bridge.platform.language` — один раз после init.
4. Сохранения только через `bridge.storage` (см. ниже).
5. Пауза и звук: на старте `platform.isAudioEnabled` (если false — стартовать без звука), события `PAUSE_STATE_CHANGED` и `AUDIO_STATE_CHANGED` (вкладка, сворачивание, реклама).
6. `bridge.platform.sendMessage('game_ready')` — когда первый играбельный кадр на экране; никогда при видимом лоадере.
7. Interstitial на естественных паузах (переход уровня, game over, возврат в меню); частоту решает Bridge (`minimumDelayBetweenInterstitial` в конфиге) — свои таймеры не добавлять.
8. Прятать неподдерживаемое: rewarded при `!isRewardedSupported`, магазин при `!payments.isSupported`, лидерборд при `not_available`, вход при `!player.isAuthorizationSupported`, внешние ссылки при `!platform.isExternalLinksAllowed`.
- Сообщения платформе: `game_ready` (playgama, youtube, poki, yandex…), `in_game_loading_started/stopped`, `level_started/completed/failed/paused/resumed` (в т.ч. crazy_games). Аналогов `happytime` нет (ThrowSeed: no-op).
- Bridge поддерживает платформы `playgama`, `crazy_games`, `youtube` и ещё ~20 — один и тот же API.

**Сохранения** — 3.2.1 только `bridge.storage` (никаких localStorage, sessionStorage, IndexedDB, cookies). На старте все ключи одним `storage.get([...])` до показа геймплея; запись на значимых изменениях, не каждый кадр. 3.2.3 прогресс переживает перезагрузку, поворот и рекламу. Bridge сам выбирает облако/локально; с v2.5.0 облачные записи троттлятся, после входа выигрывает облако.

**Управление**
- Десктоп обязателен: 1.5.1 полностью мышь и/или клавиатура; 1.5.2 Esc не использовать; 1.5.4 на десктопе нет экранного джойстика и тач-кнопок — схема по `device.type`, не по ширине; 1.5.5 pointer lock отпускать в паузе/меню/рекламе.
- Если заявлены мобильные: 1.4.1 fullscreen; 1.4.3 заглушка поворота при одной ориентации (её показывает площадка); 1.4.4 полностью жестами; 1.4.5 долгое нажатие без выделения/меню/лупы; 1.4.6 без WebGL-предупреждений; 1.4.7 без подсказок клавиш и мыши; 1.6.6 одной рукой. Гайд: тач-цели ≥ 44×44 CSS px.

**Звук** — 3.3.1 музыка + звуки действий и UI; 3.3.2 сжатые ogg/mp3, **синтез в коде (процедурный Web Audio) не принимается**; 3.3.3 кнопка mute в игре обязательна; 3.3.4 `isAudioEnabled` + события; mute переживает перезагрузку; 3.3.5 при скрытии вкладки звук стоп, при возврате игра продолжается.

**Реклама и покупки** (раздел 2) — только Bridge; 2.1.2 interstitial обязателен; на логических паузах; не появляться под курсором/пальцем; на полноэкранной рекламе пауза звука и игры; при ошибке игра продолжается. Rewarded: opt-in, кнопка называет рекламу и награду, отказ всегда возможен, награда — бонус, revive/доп. время ≤ 1 раза за попытку, награда только после досмотра (`rewarded` state). Баннеры только Bridge (sticky/advanced), не перекрывают интерактив. Покупки только через Bridge payments, цены в валюте платформы, выдача после успеха, consumable потреблять сразу, при старте проверять неоформленные, permanent восстанавливать.

**Запрещено** — внешняя регистрация, автопредложение входа на старте, внешняя аналитика, внешние ресурсы, ссылки без `isExternalLinksAllowed`, sitelock по URL, системный видеоплеер и YouTube-видео, сторонняя реклама, реальные деньги/призы, магазин/лотерея.

**iframe / размер окна** — 1.6.1 заполнять область на любом размере и пропорции без деформаций; 1.6.2 ничего не обрезано; 1.6.3 без прокрутки страницы; 1.6.4 без перекрытий (включая самые маленькие телефоны); 1.6.5 у попапов есть крестик; 1.6.7 текст читаем; 1.6.8 в квадрате 1:1 — без полос и обрезки. Матрица из гайда: 360×640, 390×844, 430×932, 844×390, 915×412, 768×1024, 1024×768, 640×640, 800×450, 1280×720, 1366×768, 1920×1080, 2560×1440. `100dvh`, `overflow:hidden`.

**Локализация** — 3.4.1 английский по умолчанию и fallback; 3.4.2 язык только из `platform.language` (не из браузера/ОС/гео); 3.4.3 все тексты на все языки из заявки; 3.4.4 выбор языка находится без знания языка (флаги/самоназвания, шестерёнка/глобус).

**Стабильность** — 1.7.1 без ошибок и зависаний (поворот, сворачивание, реклама, история); 1.7.2 проходима; 1.7.3 Chrome, Firefox, Opera, Safari, Edge на Windows, macOS, Android, iOS.

---

## 4. Что уже известно фабрике (локальные факты)

- `GameFactory/LESSONS/platforms.md`: (1) SpiderArm — модератор ругал старый Bridge, title по умолчанию и CrazyGames не через Bridge → актуальный Bridge, свой `<title>`; (2) DO NOT STOP — звук в фоновой вкладке → `visibilitychange` = пауза + mute (для YouTube это противоречит требованию, см. конфликты); (3) Survive Your Ideas — для веба и мобилок без Roblox/Minecraft-вида персонажей и UI; (4) Hungry Zoo — отказ CG «overall quality»: слабая первая минута, обложка, вид копии → стандарт приёмки читать до MVP.
- `GameFactory/templates/autotest/moderator/rules/crazygames.json` и `playgama.json` (сверены 2026-12-01) — машинные правила модератора: ворота `accept.*` (герой виден, табличка ≤ 12% экрана, подсказка управления, постоянная цель, первая минута, непохожесть, title, двойники в каталогах, обложки CG 1920×1080 / 800×1200 / 800×800 без текста, PG 1920×1080 / 1080×1920 / 800×800, не «для детей», 3–5 новичков, слабое устройство ≥ 30 FPS и загрузка ≤ 10 с, refresh-rate) + пункты площадок. **Правил для YouTube Playables в фабрике нет** — их нужно добавить по разделу 2.
- `GameFactory/docs/google-play/integration-map.md`, `docs/2026-11-30-retro-all-games.md` — упоминания площадок, новых жёстких фактов для BarberImpire не дают.

## 5. ThrowSeed: что переиспользуем

Проект `/Users/mac/Downloads/WebAIGames/ThrowSeed` (Three.js 0.187, Vite 8, `@playgama/bridge` ^2.5.0 — актуальная версия).

| Что | Где | Как берём |
|---|---|---|
| Сборка под площадку через Vite mode: `VITE_PLATFORM` = web / playgama / crazygames как compile-time константа, в каждой сборке ровно один адаптер | `vite.config.ts`, `package.json` (`dev:playgama`, `build:playgama`, `build:crazygames`, `pack:*`) | Копируем схему, добавляем `youtube` mode |
| Плагин `@playgama/bridge/vite` в режиме `local` — кладёт `playgama-bridge.js` первым скриптом в `<head>` и внутрь dist (без CDN) | `vite.config.ts` | Как есть |
| `bootAfterBridge`: в playgama-сборке экран загрузки спрятан в `<template id="boot-tpl">` и показывается только после `bridge.initialize()` (требование «ничего не рисовать до init») | `vite.config.ts` + `src/entry.ts` | Как есть; для YT — аналогичный плагин, вставляющий `<script src="https://www.youtube.com/game_api/v1">` первым |
| Интерфейс платформы `Platform` (init, loadingStart/Stop, gameplayStart/Stop, happytime, storage get/set, ads interstitial/rewarded/banner, onPause, onAudio, language, audioEnabled) | `src/platform/types.ts`, `index.ts` (init с таймаутом 10 с, игра не блокируется) | Берём, расширяем: `firstFrameReady()`, `gameReady()` отдельно от loadingStop, `rewardedAvailable` по площадке, `masterMuteAllowed`, `escAllowed` |
| Адаптер Playgama: storage через Bridge, `setGameLoadingProgress`, `game_ready` на первый loadingStop, PAUSE/AUDIO события, реклама с паузой на `opened` и наградой только на `rewarded`, защита от двойной рекламы, таймаут 90 с | `src/platform/playgama.ts` | Как есть |
| Адаптер CrazyGames: SDK v3 грузится из JS, `SDK.data` для сейвов, `muteAudio` + listener, пауза только на `adStarted`, награда только на `adFinished`, флаг Basic/Full | `src/platform/crazygames.ts` | Как есть (проверить: CG-доки советуют тег в `<head>`; динамическая загрузка работает, но лучше тег) |
| Dev-платформа с localStorage и `?fakeads=1` (серый оверлей рекламы) — вне `src/platform`, чтобы grep модератора не находил localStorage | `src/dev/webPlatform.ts` | Как есть |
| Флаги монетизации по площадкам генерируются `pub sdk-config` из `publish/STATE.json` | `src/platform/config.ts` | Как есть, добавить `youtube` |
| Конфиг Bridge с placement-ами и `minimumDelayBetweenInterstitial: 60` | `public/playgama-bridge-config.json` | Как шаблон, свои placement id |
| Упаковка zip: проверка, что Bridge — первый script, валидный JSON конфига, латиница в именах | `tools/pack.py` | Расширить для YT: ≤ 8000 файлов, каждый < 30 MiB (SHOULD < 512 KiB), начальный бандл < 15/30 MiB, символы `[A-Za-z0-9_.-]` |
| Модератор и его правила CG/PG; smoke, first_minute, loadtime (4G 10 Мбит + CPU×4), weakdevice, i18n_audit, reloadtest (сейв переживает перезагрузку), mobileshots (тач через CDP), soundlog, storeshots | `tools/` | Берём через `game-autotest` из шаблонов фабрики; добавить `rules/youtube.json` |

Что **не** переносим или переделываем:
- `packedRapier` + `vite-plugin-wasm` + Rapier: YouTube может отклонить игру с WASM / Web Workers → в барбершопе физику делаем без WASM (стрижка — свой код на JS) [вывод].
- `packTwins` (gzip-двойники .glb/.wasm) — нужен только если площадка не сжимает; YT считает размер при передаче со сжатием — оставить опцией [вывод].
- `visibilitychange` в ThrowSeed стоит вне платформенного слоя (`src/main.ts:380`, `src/game/session.ts:39`, `src/audio/gameAudio.ts:63`, `src/engine/contextGuard.ts:21`). Для YouTube это нарушение (MUST NOT Page Visibility API) → в BarberImpire пауза и сейв по скрытию идут только через `platform.onPause`: web/CG/PG адаптер слушает visibilitychange + события SDK, YT адаптер — только `ytgame.system.onPause/onResume`.

## 6. Конфликты между площадками

| Конфликт | CG | YT | PG | Решение |
|---|---|---|---|---|
| Кнопка mute | нет требования | SHOULD NOT общий mute (только музыка/эффекты) | MUST кнопка mute (3.3.3) | Флаг платформы: в YT — только раздельные ползунки музыки/SFX, в остальных — общий mute |
| Esc | избегать | SHOULD закрывать модалки по Esc, MUST NOT preventDefault | MUST NOT использовать Esc | Esc закрывает модалку только в YT-сборке, без preventDefault; в CG/PG не обрабатываем |
| Пауза при скрытии вкладки | площадка сама, gameplayStop не вызывать на смене фокуса | MUST NOT Page Visibility API, только onPause/onResume | звук стоп при скрытии (Bridge шлёт PAUSE_STATE) | Пауза только через `platform.onPause`; источник событий — в адаптере |
| Ориентация / пропорции | десктоп ландшафт, портрет с полосами допустим | все пропорции 9:32…32:9, без блокировки, SHOULD без полос | заполнять любую область, 1:1 без полос; для YT-кандидатов — без полос | Один адаптивный layout портрет + ландшафт + квадрат без полос; камера кресла подстраивает FOV/кадр |
| Сохранения | Data module 1 MB | saveData < 3 MiB (SHOULD < 500 KiB), await loadData, flush ≤ 64 KiB | только Bridge storage | Единый сейв JSON < 64 KiB, одна точка записи, сначала загрузка |
| Язык | SDK locale | `getLanguage()`, не navigator | `platform.language` | `platform.language` из адаптера; navigator только в dev |
| Внешние запросы | SDK с sdk.crazygames.com | только Google/YouTube API | ничего внешнего, всё в архиве | Все ассеты/шрифты в бандле, никаких CDN и аналитики; SDK — только своей площадки |
| Тач | если игра мобильная | MUST тач и мышь везде | при мобильной заявке: только жесты, без подсказок клавиш; на десктопе без тач-кнопок (`device.type`) | Pointer Events для всего, подсказки по типу устройства из SDK |
| Fullscreen | своя кнопка запрещена | — | мобильные: fullscreen во время игры (1.4.1) | Своей кнопки нет нигде; PG — fullscreen по первому жесту на мобильных [проверить в QA Tool] |
| Обязательная реклама | Basic: реклама запрещена; Full: только через SDK, midgame ≤ 1/3 мин (SDK) | MAY, включается в Portal | MUST interstitial (2.1.2) | `FEATURES` по площадкам; точки interstitial — только между заказами |
| Счёт прогресса | `happytime`, gameplayStart/Stop | `sendScore`, firstFrameReady/gameReady | `game_ready`, `level_*` сообщения | Методы адаптера; где нет аналога — no-op |
| Размер начальной загрузки | ≤ 50 MB (≤ 20 MB моб. главная) | MUST < 30 MiB, SHOULD < 15 MiB | цель < 5 MB, ≤ 20 MB | Цель проекта: ≤ 15 MiB до `gameReady`, лучше ≤ 5 MB; остальное лениво |
| Число файлов | ≤ 1500 | ≤ 8000 | — | ≤ 1500 |
| WASM / Workers | можно | может быть причиной отказа | можно | Не используем |

## 7. Сводная таблица

| Требование | CG | YT | PG | Как закрываем в общем проекте |
|---|---|---|---|---|
| Оригинальность | имена, ассеты, контент свои; PEGI 12 | права на IP, не дубль, шаблоны значительно изменить; без логотипов в метаданных | не копия, без чужих брендов; не целиком ИИ; UI без emoji | Свой герой, салон, HUD, название; проверка 0 `DISTINCT.md`; правило `accept.twins` по каталогам |
| Аудитория | 13+ | 13+, не made for kids | — | Не розово-детский стиль, без «для детей» в метаданных |
| Начальная загрузка | ≤ 50 MB / ≤ 20 MB | < 30 MiB MUST, < 15 MiB SHOULD | < 5 MB цель, ≤ 20 MB | ≤ 15 MiB до gameReady; Draco/meshopt + KTX2; первая сцена = кресло + клиент |
| Всего / файлов | 250 MB / 1500 | 250 MiB / 8000; файл < 30 MiB | 300 MB; латиница | ≤ 100 MB, ≤ 1500 файлов, файл < 512 KiB где можно |
| Время загрузки | ≤ 20 с до геймплея | SHOULD < 5 с | < 5 с, не > 10 с | ≤ 5 с на 4G + CPU×4 (`tools/loadtime.py`) |
| Память | Chromebook 4 GB плавно | JS-куча ≤ 512 MB | < 2 GB на старте, цель 300–500 MB моб. | ≤ 300 MB куча, проверка weakdevice |
| SDK-скрипт | v3 в head, `await SDK.init()` | `game_api/v1` до любого кода | Bridge первым в head, init до всего | Vite mode кладёт ровно один SDK; `src/entry.ts` ждёт init |
| Загрузка: сигналы | loadingStart/Stop (опц.), gameplayStart (обяз. Full) | firstFrameReady (лоадер), gameReady (интерактив) | setGameLoadingProgress, `game_ready` | Адаптер: `firstFrameReady()` на первом кадре лоадера, `gameReady()` когда клиент в кресле и инструмент можно взять |
| Геймплей: сигналы | gameplayStart/Stop на каждую паузу | — | gameplay_started/stopped, level_* | gameplayStart при начале заказа, Stop на экране оценки/меню |
| Праздник | happytime на редких вехах | sendScore лучшего | — | happytime на 3 звезды за сложный заказ/новый ранг салона |
| Реклама | только SDK; Basic — нет | только ytgame, включить в Portal | только Bridge, interstitial обязателен | Interstitial только между заказами (после экрана оценки); rewarded — ×2 чаевые, равная кнопка отказа |
| Пауза рекламы | глушить на adStarted | onPause/onResume | пауза на `opened` | Общий `pause.emit(true/false)` из адаптера |
| Сохранения | Data 1 MB | saveData < 3 MiB, после loadData | Bridge storage | `platform.storage`, JSON < 64 KiB, запись после каждого заказа и на onPause |
| Свой localStorage | нельзя полагаться | запрещён | запрещён | Только в `src/dev/` |
| Мышь | обязательна | обязательна для всего | обязательна | Pointer Events: перетаскивание инструмента, клики по UI |
| Тач | если мобильная | обязателен для всего | если заявлены мобильные | Тач с первого дня (YT требует), цели ≥ 44 px |
| Клавиатура | раскладки, без Esc / Ctrl+W | SHOULD для направлений; Esc закрывает модалки | без Esc | ←/→ поворот кресла, 1–4 инструменты, Q/E насадка; Esc только YT |
| Ориентация | ландшафт десктоп | все пропорции, без блокировки | все, 1:1 без полос | Адаптивный кадр кресла под портрет и ландшафт |
| Читаемость | DPR 1 на 10 размерах 16:9 | чётко на всех DPI | матрица 13 размеров | `mobileshots`/`sizes` по объединённой матрице |
| Звук | muteAudio, iOS resume в жесте | isAudioEnabled + onAudioEnabledChange; без общего mute | mute-кнопка, ogg/mp3, без синтеза, стоп при скрытии | Файлы ogg/mp3 (без процедурного звука); mute по флагу площадки |
| Fullscreen | своя кнопка запрещена | — | мобильные — fullscreen | Нет своей кнопки |
| Внешние ссылки | только разрешённые типы, без App Store | запрещены | только при isExternalLinksAllowed | Ссылок нет |
| Внешние запросы / аналитика | — | только Google/YouTube | запрещены | Без аналитики и CDN |
| Шаринг / вход / соглашения | — | запрещены | вход не обязателен и не навязывается | Нет |
| Кнопка выхода | — | запрещена | — | Нет |
| Локализация | EN обязателен, locale SDK | EN обязателен, getLanguage | EN по умолчанию, platform.language, все заявленные языки | EN + RU/ES/PT-BR/TR (как в `playgama-crazy-publisher`), язык из адаптера |
| Конец контента | — | MUST сообщить | — | Экран «все заказы пройдены / свободный режим» |
| Технологии | Chrome, Edge (Safari желательно) | стандартные Web API; без WASM/Workers/eval желательно | 5 браузеров × 4 ОС | Чистый JS/WebGL, без WASM |
