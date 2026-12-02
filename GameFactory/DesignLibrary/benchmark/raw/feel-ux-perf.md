# Feel · UX · Perf — проверяемая база для браузерных 3D-игр (Three.js, WebGL2, мобильный веб)

Собрано: 2026-12-02. Формат пунктов: **правило → число/формулировка → URL**.

Метки:
- **[офиц]** — официальный стандарт или документация (Apple, Google, W3C, Microsoft, MDN, three.js, Khronos, площадка).
- **[исслед]** — научная работа или замер.
- **[практика]** — практика индустрии, доклад, блог или форум. Это не стандарт.
- **[расчёт]** — посчитано из официальных чисел.
- **[гипотеза]** — мой вывод, проверяй плейтестом.
- **(не открыт)** — URL найден поиском, но страницу целиком я не открывал. Число взято из выдачи поиска.

---

## 1. Game feel и читаемость

### 1.1 Сок (juice) и обратная связь

| # | Правило | Число / формулировка | URL | Метка |
|---|---|---|---|---|
| 1.1 | Сок — это мелкие реакции на каждое действие игрока: покачивание, частицы, отскок, звук. В докладе скучную игру «прокачивают» вживую. | GDC Europe 2012, Independent Games Summit. В докладе нет числовых порогов. | https://gdcvault.com/play/1016487/Juice-It-or-Lose | [практика] |
| 1.2 | Набор из примерно 30 мелких правок шутера. Пример: тряска экрана в сторону, противоположную выстрелу. | 30 правок; враг взрывается при смерти с шансом 33 % | https://gamedeveloper.com/design/vlambeer-co-founder-shares-advice-on-building-better-action-games | [практика] |
| 1.3 | Видео «The Art of Screenshake» (Jan Willem Nijman, Vlambeer, 2013) | около 40–45 мин; ссылку на YouTube я не проверял, считать официальной нельзя | https://www.youtube.com/watch?v=AJdEqssNZ-U | [практика] |
| 1.4 | Обзор game feel по литературе: freeze frames длятся «несколько кадров», белая вспышка врага — «кадр-два», отдача — «несколько пикселей». | вспышка 1–2 кадра; hit-stop «несколько кадров» | https://arxiv.org/abs/2011.09201 (Pichlmair & Johansen, «Designing Game Feel: A Survey», 2020) | [исслед] (обзор) |
| 1.5 | Swink, «Game Feel»: управление ощущается как реальное время, если компьютерная часть цикла коррекции (ввод → отклик) укладывается в 100 мс. | **≤ 100 мс** | https://lizengland.com/blog/review-game-feel-by-steve-swink/ (рецензия на книгу) | [практика] (книга, вторичный пересказ) |
| 1.6 | Полный цикл человека «восприятие → решение → моторика» | около **240 мс** (вторичный источник; в тексте Swink это число не найдено) | https://www.pocketgamer.biz/best-of-british-stephen-morris-considers-the-split-second-timings-needed-for-intuitive-controls | [практика] |

### 1.2 Задержка ввода (input latency)

| # | Правило | Число | URL | Метка |
|---|---|---|---|---|
| 1.7 | Часть игроков замечает задержку моторика → картинка ниже 40 мс. По медиане задержки ниже ~40 мс чаще остаются незамеченными. | **~40 мс** | https://web-backend.simula.no/sites/default/files/publications/files/paper_5.pdf (Raaen et al.) (не открыт) | [исслед] |
| 1.8 | В самых чувствительных играх результат игрока падает уже при 60 мс | **60 мс** | https://www.uni-marburg.de/en/irtg1901/study-program/seminars/eg-et-al-2018-2.pdf (Eg, Raaen, Claypool) (не открыт) | [исслед] |
| 1.9 | Опрос игроков: в среднем задержку замечают с ~85 мс. Самый чувствительный жанр — FPS. | **~85 мс** | https://ftp.cs.wpi.edu/pub/techreports/pdf/20-02.pdf (WPI) (не открыт) | [исслед] |
| 1.10 | Прямой тач: перетаскивание страдает уже от 25 мс (Jota et al.). У стилуса порог 30–105 мс в зависимости от задачи. | **25 мс** drag | https://arxiv.org/pdf/2105.10498 (обзор, цитирует Jota и Annett) (не открыт) | [исслед] |
| 1.11 | RAIL: обработать ввод за 50 мс, видимый отклик — за 100 мс | **50 / 100 мс** | https://web.dev/articles/rail | [офиц] (Google) |

### 1.3 Прощающая механика: coyote time, jump buffering

| # | Правило | Число | URL | Метка |
|---|---|---|---|---|
| 1.12 | Celeste: coyote time (прыжок вскоре после схода с края), jump buffer (нажатие до приземления срабатывает в кадр касания), половинная гравитация на вершине прыжка при удержании кнопки, corner correction, сохранение импульса платформы на «несколько кадров» | точных кадров нет. Окно wall-jump — **2 px**, у super wall-jump **~5 px** («I think») | https://maddymakesgames.com/articles/celeste_and_forgiveness/index.html | [практика] (автор игры) |
| 1.13 | Coyote time в Celeste | **5 кадров** (~83 мс при 60 fps) — фан-вики, не автор | https://gamerant.com/celeste-coyote-time-mechanic-platforming-impact-hidden-mechanics/ | [практика] |
| 1.14 | Буфер прыжка: Mario хранит нажатие 1–2 кадра, Braid — 0,23 с. Disc Room включает смертельные хитбоксы с задержкой до 50 мс. | **1–2 кадра; 230 мс; 50 мс** | https://arxiv.org/abs/2011.09201 | [исслед] (обзор) |
| 1.15 | Параметры прыжка выводят из ограничений уровня (высота, длина прыжка, время). После вершины прыжка гравитацию увеличивают. | Mario: гравитация ×3 после вершины (пересказ Swink через блог) | https://gdcvault.com/play/1023148/ (Kyle Pittman, GDC 2016 «Building a Better Jump», бесплатно) | [практика] |

### 1.4 Hit-stop (стоп-кадр при ударе)

| # | Правило | Число | URL | Метка |
|---|---|---|---|---|
| 1.16 | Sakurai: hit-stop растёт с уроном и ограничен сверху. Переход от первого кадра вздрагивания к позе боли занимает 4 кадра hit-stop. | **4 кадра** интерполяции; верхний предел есть, величина не названа | https://sourcegaming.info/2015/11/11/thoughts-on-hitstop-sakurais-famitsu-column-vol-490-1/ | [практика] (автор Smash) |
| 1.17 | Sakurai, 2022: способы настройки — величина hit-stop, интерполяция в позу урона, атакующий слегка продолжает движение, сила дрожи зависит от дистанции камеры | без чисел | https://nintendowire.com/news/2022/12/12/this-week-in-sakurai-12-5-12-11-fine-tuning-hit-stop-and-cheating-the-system/ | [практика] |
| 1.18 | Hit pause в SFV по силе удара: лёгкий / средний / тяжёлый. Ровные ступени дают игроку обратную связь по таймингу. | **8 / 12 / 15 кадров** (133 / 200 / 250 мс) | https://threadreaderapp.com/thread/1385104062157254660 (Jason de Heras, экс-God of War) | [практика] |
| 1.19 | Freeze как наказание: Hollow Knight замирает на каждый полученный удар. Slow-mo как награда: Witch Time в Bayonetta длится ~0,25 с после точного уклонения. | ~0,25 с | там же | [практика] |
| 1.20 | Ориентир для казуальной мобильной 3D-игры: hit-stop 3–8 кадров (50–133 мс) на обычный удар, до ~15 кадров на финальный/критический. Шкалировать по урону, ставить потолок. | 50–133 мс / ≤ 250 мс | выведено из 1.16 и 1.18 | [гипотеза] |

### 1.5 Телеграфирование атак и опасностей

| # | Правило | Число | URL | Метка |
|---|---|---|---|---|
| 1.21 | Перед атакой нужна короткая задержка-предупреждение. Каналы: анимация замаха, частицы зарядки + вспышка, звук зарядки, реплика, вибрация. Их сочетают. Урон честен, если игрок до удара знает, что от него требуется. | без чисел | https://gamedeveloper.com/design/enemy-attacks-and-telegraphing | [практика] |
| 1.22 | Читаемость = телеграф (что до) + ожидания (что после). Визуальный сигнал всегда значит одно и то же. Урон соответствует видимой угрозе. Паттерны должны быть «чанкуемыми». Ускорять только после того, как игрок их выучил. | без чисел (Death's Gambit, после доклада GDC) | https://www.gamedeveloper.com/game-platforms/designing-for-difficulty-readability-in-arpgs | [практика] |
| 1.23 | Фазы атаки: anticipation → attack → recovery. Поза начала атаки и есть телеграф. | — | https://www.gamedeveloper.com/game-platforms/anatomy-of-an-enemy-attack-in-dark-souls-3 | [практика] |
| 1.24 | Sekiro: символ 危 + звук = атака, требующая особого ответа | «костыль» для сложных паттернов | https://www.gamedeveloper.com/game-platforms/designing-for-difficulty-readability-in-arpgs | [практика] |
| 1.25 | Длина телеграфа на мобиле: не меньше цикла реакции (~240 мс, п. 1.6) плюс задержка тача и рендера (~100 мс). Рабочий старт — **400–600 мс** у обычного врага, короче у элитного. Подбирать плейтестом. | 400–600 мс | выведено из 1.6 и 1.11 | [гипотеза] |

### 1.6 Цвет, силуэт, звук

| # | Правило | Число | URL | Метка |
|---|---|---|---|---|
| 1.26 | Цвет — только дублирующий канал. Важную информацию передавать ещё формой, символом, текстом или паттерном. | обязательное правило GAG | https://gameaccessibilityguidelines.com/ensure-no-essential-information-is-conveyed-by-a-colour-alone/ | [офиц] (Game Accessibility Guidelines) |
| 1.27 | Важное не передавать только звуком. Если без звука игрок застрянет, нужен визуальный дубль. | — | https://gameaccessibilityguidelines.com/ensure-no-essential-information-is-conveyed-by-sounds-alone/ | [офиц] (GAG) |
| 1.28 | Красный и зелёный в прицелах и важных значках проблемны для дальтоников. Обводка (белая + чёрная) держит контраст на любом фоне. | — | https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/102 | [офиц] (XAG 102) |
| 1.29 | Силуэт: персонажей узнают даже залитыми плоским цветом. Пропорции и оружие дают уникальный контур. Rim-свет вместо чёрной обводки. Читаемость при любом освещении. | — | https://www.cs.princeton.edu/courses/archive/fall07/cos597B/papers/mitchell-team-fortress.pdf (Valve, NPAR 2007, TF2) | [исслед] |
| 1.30 | Мобильная геометрия: треугольники вкладывать в силуэт, а не в мелкие детали. Преувеличивать формы (например, крупные руки), потому что экран маленький. | — | https://developer.android.com/games/optimize/geometry | [офиц] (Android) |

### 1.7 Обучение: показать → развить → проверить

| # | Правило | Число | URL | Метка |
|---|---|---|---|---|
| 1.31 | Уровни Nintendo строятся в 4 шага: введение → развитие → поворот → завершение. Brown связывает это с кисётэнкэцу, Hayashida — с 4 панелями манги. | 4 шага | https://www.engadget.com/2015/03/17/super-mario-3d-world-design/ (видео GMTK: https://youtu.be/dBmIkEvEBtA) | [практика] |
| 1.32 | Учить ядро цикла первым, по одному шагу, короткими туториалами в нужный момент. Clash Royale использует 5 коротких туториалов. Сначала вести, потом проверять. Не ставить сплэши и меню на старте. Дать пропуск. Оценки, пуши и лидерборды откладывать. Покупку показывать после обычной игры: Two Dots — с 10 уровня. | 5 туториалов; уровень 10 | https://developer.apple.com/app-store/onboarding-for-games/ | [офиц] (Apple) |
| 1.33 | Сразу дать сделать что-то весёлое: без paywall, рекламы и обязательного аккаунта. Ценность игры понятна за 2–3 минуты. Каждый шаг туториала — событие воронки. | **2–3 мин** | https://gameanalytics.com/blog/tips-for-a-great-first-time-user-experience-ftue-in-f2p-games | [практика] (GameAnalytics, 2015) |
| 1.34 | Больше 70 % игроков F2P не проходят первые минуты | **> 70 %** | https://gdcvault.com/play/1019769/The-Sticky-Science-of-New (описание доклада) | [практика] (GDC) |
| 1.35 | Онбординг по принципам работы мозга: внимание и память ограничены, учить через действие | без чисел | https://gdcvault.com/play/1022951/ (Celia Hodent, GDC 2016, «The Gamer's Brain Part 2») (не открыт) | [практика] |
| 1.36 | Новичок попадает в геймплей сразу, максимум через 1 клик | **≤ 1 клик** | https://docs.crazygames.com/requirements/gameplay/ | [офиц] (площадка) |
| 1.37 | Кто в первый день играл > 30 мин, возвращается в 3 раза чаще, чем кто играл < 5 мин | ×3 | https://developers.meta.com/horizon/blog/build-faster-earn-more-how-to-get-started-with-in-game-analytics/ (не открыт) | [практика] |
| 1.38 | Цель, достижимая за одну сессию. Первую покупку предлагать в конце первой сессии. Подсказки — на экранах загрузки. | — | https://unity.com/how-to/10-first-time-user-experience-tips-games (текст страницы не загрузился; формулировки из выдачи поиска) | [практика] |

---

## 2. UI/UX на мобильных

### 2.1 Тач-цели и досягаемость

| # | Правило | Число | URL | Метка |
|---|---|---|---|---|
| 2.1 | Размер контрола в iOS/iPadOS: по умолчанию и минимум | **44×44 pt** по умолчанию, **28×28 pt** минимум | https://developer.apple.com/design/human-interface-guidelines/accessibility | [офиц] (Apple HIG) |
| 2.2 | Android: тач-цель не меньше 48×48 dp (≈ 9 мм на любом экране), зазор от 8 dp | **48 dp / 9 мм / зазор 8 dp** | https://support.google.com/accessibility/android/answer/7101858 | [офиц] (Google) |
| 2.3 | WCAG 2.2 SC 2.5.8 (AA): цель ≥ 24×24 CSS px (есть исключения по зазору). SC 2.5.5 (Enhanced): 44×44 CSS px. | **24 / 44 CSS px** | https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html | [офиц] (W3C) |
| 2.4 | Абсолютный минимум надёжной цели — 6 мм, 8 мм если игрок в движении; больше 15 мм не нужно. Точность у краёв экрана хуже. Ниже 8 мм ошибок больше 40 % (Henze 2011). Кнопки 10 мм дают 98–99,4 % точности. | **6 / 8 / 15 мм** | https://www.uxmatters.com/mt/archives/2013/03/common-misconceptions-about-touch.php (Hoober) | [исслед] |
| 2.5 | Хват телефона: одной рукой 49 %, «в колыбели» (держат двумя, тапают одной) 36 %. Выборка 1 333 человека. | **49 % / 36 %** | https://uxmatters.com/mt/archives/2013/02/how-do-users-really-hold-mobile-devices.php | [исслед] |
| 2.6 | Вывод для HUD: основные игровые кнопки — в нижних углах под большими пальцами, ≥ 48 dp (лучше 56–64 для главной атаки/прыжка). Пауза и настройки — в верхнем углу, подальше от случайных нажатий. | — | выведено из 2.2, 2.4, 2.5 | [гипотеза] |

### 2.2 Текст и контраст

| # | Правило | Число | URL | Метка |
|---|---|---|---|---|
| 2.7 | XAG 101, минимальный размер текста при запуске (высота от нижнего выносного элемента до верхнего). Консоль: 26 px @1080p. ПК: 18 px @1080p. Мобила и стриминг: **18 px @100 DPI, 36 px @200 DPI, 72 px @400 DPI**, дальше линейно (5,5" 1080p ≈ 400 DPI). Текст внутри иконок — те же минимумы. Масштаб до 200 %. | см. слева | https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/101 | [офиц] (Microsoft) |
| 2.8 | Пересчёт XAG-мобилы: 18 px @100 DPI = 0,18" ≈ **4,6 мм** высоты текста. На телефоне это примерно 27–29 CSS px высоты от низа до верха букв. Шрифт с font-size 16 CSS px обычно ниже этой нормы. | ≈ 4,6 мм | из 2.7 | [расчёт] |
| 2.9 | iOS: текст по умолчанию 17 pt, минимум 11 pt | **17 / 11 pt** | https://developer.apple.com/design/human-interface-guidelines/accessibility | [офиц] (Apple) |
| 2.10 | GAG: читаемый размер по умолчанию; для ТВ — от 28 px на 1080p | **28 px @1080p (ТВ)** | https://gameaccessibilityguidelines.com/?p=3285 | [офиц] (GAG) |
| 2.11 | Межстрочный интервал ≥ 1,5; абзацный ≥ 2× межстрочного; межбуквенный ≥ 0,12 размера шрифта; межсловный ≥ 0,16; строка ≤ 80 знаков (CJK ≤ 40); выравнивание по краю, не по центру | см. слева | https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/101 | [офиц] |
| 2.12 | Контраст: обычный текст и важные элементы **4,5:1**; крупный текст и крупные элементы **3:1**; неактивные **3:1**; режим высокого контраста **7:1**. На неоднородном фоне мерить по самому светлому/контрастному участку. | 4,5 / 3 / 7 | https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/102 | [офиц] (XAG 102) |
| 2.13 | WCAG 1.4.3: текст 4,5:1, крупный (≥ 18 pt или ≥ 14 pt жирный) 3:1. WCAG 1.4.11: нетекстовые элементы UI 3:1. | 4,5 / 3 | https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html · https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html (не открыты, числа хорошо известны) | [офиц] (W3C) |
| 2.14 | Текст и картинки должны читаться при `devicePixelRatio: 1` в адаптивном iframe 16:9. Размеры iframe: мобильный **800×450**, планшет **1080×607**, десктоп 821×462 / 907×510 / 1077×606 / 1216×684, полный экран 1280×720…1920×1080. Своя кнопка fullscreen запрещена. | 800×450 | https://docs.crazygames.com/requirements/gameplay/ | [офиц] (площадка) |

### 2.3 Safe area, портрет, iframe

| # | Правило | Число | URL | Метка |
|---|---|---|---|---|
| 2.15 | `env(safe-area-inset-top/right/bottom/left)` — отступы от выреза и скруглений; `safe-area-max-inset-*` — максимум при скрытых панелях | 0 на прямоугольном экране, иначе > 0 px | https://developer.mozilla.org/en-US/docs/Web/CSS/env | [офиц] (MDN) |
| 2.16 | `viewport-fit=cover` растягивает страницу на весь экран. После этого HUD нужно самому отодвинуть: `padding: max(12px, env(safe-area-inset-left))` | — | https://webkit.org/blog/7929/designing-websites-for-iphone-x/ | [офиц] (WebKit) |
| 2.17 | Ориентации указываются при отправке игры. Подсказку «поверните экран» показывает площадка. | — | https://docs.crazygames.com/requirements/technical/ | [офиц] (площадка) |
| 2.18 | Портрет и альбом: опорная сторона HUD — короткая сторона экрана. Одна раскладка для 800×450 (альбом) и примерно 390×844 (портрет), проверять обе. Ничего важного в верхних ~50 px (вырез) и нижних ~34 px (home indicator). | — | выведено из 2.14–2.16 | [гипотеза] |

### 2.4 Визуальный шум HUD

| # | Правило | Число | URL | Метка |
|---|---|---|---|---|
| 2.19 | Объём рабочей памяти и внимания ограничен. Новые элементы вводить по одному, когда они нужны (см. 1.32, 1.35). | — | https://developer.apple.com/app-store/onboarding-for-games/ · https://gdcvault.com/play/1022951/ | [практика] |
| 2.20 | Рабочий лимит: на экране геймплея ≤ 5–7 постоянных групп HUD (здоровье, валюта, цель, 1–3 кнопки действий, пауза). Всё остальное — по событию и с автоскрытием. | 5–7 групп | — (официального числа нет) | [гипотеза] |
| 2.21 | Текст не впекать в картинки, потому что тогда нельзя настроить контраст. Под текстом на игровом фоне — подложка или обводка. | — | https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/102 | [офиц] |

### 2.5 DPR и чёткость

| # | Правило | Число | URL | Метка |
|---|---|---|---|---|
| 2.22 | При DPR 3 пикселей в **9 раз** больше. Для тяжёлого three.js-приложения разумно рендерить 1×, а масштабирует браузер. Размер буфера считать самому (`clientWidth*dpr`), не через `setPixelRatio` («strongly NOT RECOMMENDED» — потому что потом неизвестен реальный размер буфера). Пример ограничивает максимум пикселей (по умолчанию 3840×2160). | ×9 при DPR 3 | https://threejs.org/manual/#en/responsive (текст: https://threejs.org/manual/pages/responsive.html) | [офиц] (three.js) |
| 2.23 | Точный размер в device pixels — через `ResizeObserver` с `device-pixel-content-box`. Изменение DPR ловить через `matchMedia`. Быстрый способ сэкономить — уменьшить `canvas.width/height`, оставив прежний CSS-размер. | — | https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API/WebGL_best_practices | [офиц] (MDN) |
| 2.24 | CrazyGames для Unity-игр на iOS и Android с малой памятью ставит DPR = 1 | DPR 1 | https://docs.crazygames.com/requirements/technical/ | [офиц] (площадка) |
| 2.25 | R3F PerformanceMonitor: старт с DPR 1,5, при падении fps — 1, при запасе — 2 | 1 / 1,5 / 2 | https://r3f.docs.pmnd.rs/advanced/scaling-performance | [практика] (pmndrs) |

---

## 3. Performance WebGL

### 3.1 Бюджет кадра и главный поток

| # | Правило | Число | URL | Метка |
|---|---|---|---|---|
| 3.1 | Кадр при 60 fps — 16 мс, но браузеру нужно ~6 мс, поэтому своя работа ≤ 10 мс. Фоновая работа — кусками ≤ 50 мс. Первая загрузка — интерактив ≤ 5 с на среднем телефоне по медленному 3G, повторная ≤ 2 с. | **16,6 / 10 / 50 мс; 5 с / 2 с** | https://web.dev/articles/rail | [офиц] (Google) |
| 3.2 | 30 fps = 33,3 мс на кадр (свой бюджет ≈ 27 мс) | 33,3 мс | из 3.1 | [расчёт] |
| 3.3 | Long task — задача > 50 мс. DevTools отмечает её красным треугольником. | > 50 мс | https://developer.chrome.com/docs/devtools/performance/reference | [офиц] (Chrome) |
| 3.4 | INP (отклик DOM-UI, меню): хорошо ≤ 200 мс, плохо > 500 мс, по p75 | 200 / 500 мс | https://web.dev/articles/inp | [офиц] (Google) |
| 3.5 | Эталон бюджета: 300–350 KiB сжатого JS, вся страница ~400–450 KiB. Эталонное устройство — Moto G4 / E6, сеть 4G 9 Мбит/с, RTT 170 мс. | **300–350 KiB JS gz** | https://infrequently.org/2021/03/the-performance-inequality-gap/ (Alex Russell) | [практика] |
| 3.6 | GC-паузы: если в Performance (флажок Memory) heap ходит «пилой», сборка мусора частая. Если heap после принудительного GC выше стартового — утечка. Allocation sampling показывает, какая функция выделяет память. | — | https://developer.chrome.com/docs/devtools/memory-problems | [офиц] (Chrome) |
| 3.7 | Не выделять объекты в цикле кадра: пулы для Vector3/Matrix4/частиц/событий. Цель — пила heap почти не видна за 60 с игры. | — | вывод из 3.6 | [практика] |

### 3.2 Draw calls, треугольники, батчинг

| # | Правило | Число | URL | Метка |
|---|---|---|---|---|
| 3.8 | PlayCanvas: «100–200 draw calls — грубая цель для слабых мобил». Десктоп тянет тысячи. Omni-свет с тенью рендерит сцену 6 раз. | **100–200 DC** | https://developer.playcanvas.com/user-manual/optimization/guidelines/ | [офиц] (движок) |
| 3.9 | R3F: draw calls «не больше 1000 как абсолютный максимум, оптимально несколько сотен или меньше». Инстансинг кладёт сотни тысяч объектов в 1 вызов. | **≤ 1000, лучше ≤ 300** | https://r3f.docs.pmnd.rs/advanced/scaling-performance | [практика] |
| 3.10 | Arm (2014): высококлассный мобильный 3D-контент — около 100 DC на render target, 2D — 20–30. Форум Arm: ~500 DC/кадр, больше — на флагманах. | ~100 / ~500 | https://developer.arm.com/community/arm-community-blogs/b/mobile-graphics-and-gaming-blog/posts/mali-performance-4-principles-of-high-performance-rendering | [практика] (2014) |
| 3.11 | Meta Quest (мобильный Adreno, нативно): 500–1000 DC и 1–2 млн треугольников на кадр. Для WebGL на телефоне это верхняя граница, не цель. | 500–1000 / 1–2 млн | https://developers.meta.com/horizon/documentation/unity/unity-perf/ (не открыт) | [офиц] (для Quest) |
| 3.12 | three.js: ~19 000 мешей = ~19 000 DC и < 20 fps; после слияния 1 DC и ~60 fps. Слияние: `BufferGeometryUtils.mergeGeometries`, цвета — вершинные. Минус: части не двигаются по отдельности. | 19 000 → 1 DC | https://threejs.org/manual/pages/optimize-lots-of-objects.html | [офиц] (three.js) |
| 3.13 | `BatchedMesh` — для множества объектов с одним материалом, но **разной** геометрией (multi-draw). `InstancedMesh` — для одной геометрии во многих экземплярах. Без `WEBGL_multi_draw` работает более медленный запасной путь. | — | https://threejs.org/docs/pages/BatchedMesh.html · https://threejs.org/docs/pages/InstancedMesh.html · https://developer.mozilla.org/docs/Web/API/WEBGL_multi_draw | [офиц] |
| 3.14 | Android Armies demo: ~210 000 треугольников/кадр при стабильных ~30 fps. Персонаж толпы — 360 tris, крупный объект — 3000, герой — 11 000. | **~210k @30fps** | https://developer.android.com/games/optimize/geometry | [офиц] (пример, не лимит) |
| 3.15 | Один меш ≤ 65 535 вершин (16-битные индексы гарантированы везде). Треугольник в кадре > 10 px по площади, микротреугольники (1–10 px) убирать через LOD. Каждый уровень LOD ≈ −50 % треугольников. | **65 535; > 10 px; −50 %/LOD** | https://developer.android.com/games/optimize/geometry | [офиц] (Android/Arm) |
| 3.16 | Ориентир для среднего Android в WebGL: ≤ 150–300k треугольников и ≤ 150 DC на кадр при 60 fps. Выше — только после замера на устройстве. | 150–300k / ≤ 150 DC | выведено из 3.8, 3.9, 3.14 | [гипотеза] |

### 3.3 Память, текстуры, сжатие

| # | Правило | Число | URL | Метка |
|---|---|---|---|---|
| 3.17 | В WebGL нет API для запроса VRAM. Оценивать расход самому, обрабатывать `webglcontextlost`, дать пресеты качества. Объекты удалять сразу, не надеяться на GC. Stencil не запрашивать без нужды. DEPTH16 может занимать столько же, сколько DEPTH24. Mip-уровни добавляют ~33 %. | +33 % на mip | https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API/WebGL_best_practices | [офиц] (MDN) |
| 3.18 | Гарантированный минимум WebGL: `MAX_TEXTURE_SIZE` 4096, `MAX_TEXTURE_IMAGE_UNITS` 8, `MAX_VERTEX_UNIFORM_VECTORS` 128, `MAX_FRAGMENT_UNIFORM_VECTORS` 64, `MAX_VARYING_VECTORS` 8 | 4096 и др. | там же | [офиц] |
| 3.19 | Сжатые текстуры для цвета (не для нормалей): ETC (Android), PVRTC/ASTC (iOS), S3TC (десктоп). Basis Universal даёт все форматы из одного файла. `invalidateFramebuffer` важен на тайловых мобильных GPU. | — | там же | [офиц] |
| 3.20 | `KTX2Loader` перекодирует Basis Universal в формат GPU. `detectSupport(renderer)` вызывать до загрузки. Транскодер (WASM) — `examples/jsm/libs/basis`. | — | https://threejs.org/docs/pages/KTX2Loader.html | [офиц] (three.js) |
| 3.21 | Память GPU: 1024² RGBA8 = 4 МиБ (+33 % mip ≈ 5,3). Тот же размер в ETC2 RGBA или ASTC 4×4 = 1 МиБ (≈ 1,3 с mip), то есть в 4 раза меньше. | ×4 | из спецификаций форматов (8 бит/пикс у ETC2 RGBA и ASTC 4×4) | [расчёт] |
| 3.22 | gltfpack: `-c`/`-cc` — сжатие meshopt (EXT_meshopt_compression, отдавать с gzip); `-tc` — KTX2/BasisU; квантизация включена по умолчанию; `-si R` — упрощение. Draco gltfpack не поддерживает. three.js: `GLTFLoader.setMeshoptDecoder` (r122+). | — | https://meshoptimizer.org/gltf/ | [офиц] (инструмент) |
| 3.23 | Освобождение ресурсов three.js: `geometry/material/texture/renderTarget/skeleton.dispose()`, `ImageBitmap.close()`. Удаление меша из сцены ничего не освобождает. Утечку видно, если `renderer.info.memory` и `renderer.info.programs` растут после выгрузки уровня. | — | https://threejs.org/manual/pages/how-to-dispose-of-objects.html · https://threejs.org/manual/pages/cleanup.html | [офиц] (three.js) |
| 3.24 | iOS Safari: «Total canvas memory use exceeds the maximum limit». Встречались лимиты 224 / 256 / 384 / 576 МБ. Лимит зависит от iOS и устройства, при превышении `getContext` возвращает null. | 224–576 МБ | https://developer.apple.com/forums/thread/112218 · https://www.pqina.nl/blog/total-canvas-memory-use-exceeds-the-maximum-limit/ | [практика] (баг-репорты) |
| 3.25 | Фиксированного лимита памяти у WKWebView нет: он зависит от RAM и нагрузки. По слухам, iOS убивает вкладку при > ~500 МБ (форум, не подтверждено). | ~500 МБ (?) | https://developer.apple.com/forums/thread/741624 (не открыт) · https://discussions.unity.com/t/webgl-oom-errors-during-startup/1732131 | [практика] |
| 3.26 | Unity Web на мобиле: Initial Memory Size ставить по типичному heap игры. Авторост heap может уронить игру, если браузер не выделит непрерывный блок. Heap держать как можно меньше. | — | https://docs.unity3d.com/Manual/webgl-memory.html | [офиц] (Unity) |
| 3.27 | CrazyGames: игру отключат на ChromeOS, если она тормозит на устройстве с 4 ГБ RAM | 4 ГБ | https://docs.crazygames.com/requirements/technical/ | [офиц] (площадка) |

### 3.4 Потеря контекста, Android WebView, iOS

| # | Правило | Число | URL | Метка |
|---|---|---|---|---|
| 3.28 | `webglcontextlost` / `webglcontextrestored`. Для восстановления вызвать `preventDefault()` в lost и пересоздать ресурсы в restored. Тест: `WEBGL_lose_context.loseContext()`. | — | https://developer.mozilla.org/en-US/docs/Web/API/HTMLCanvasElement/webglcontextlost_event | [офиц] (MDN) |
| 3.29 | Android: ОС убивает GPU-процесс Chrome в фоне (OOM). Это ожидаемое поведение, и игра обязана пережить возврат из фона. | — | https://codereview.chromium.org/1749263003 · https://bugzilla.mozilla.org/show_bug.cgi?id=1907135 | [офиц] (баг-трекеры) |
| 3.30 | Без `getError`, `readPixels` и `get*Parameter` в цикле кадра: каждый вызов — синхронный проход до GPU и обратно. Компилировать шейдеры параллельно, использовать `KHR_parallel_shader_compile`. Не ставить `alpha:false` (может быть дорого). | — | https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API/WebGL_best_practices | [офиц] |

### 3.5 Постобработка на мобиле

| # | Правило | Число | URL | Метка |
|---|---|---|---|---|
| 3.31 | N8AO `halfRes = true` считает AO в половинном разрешении: в целом **в 2–4 раза** быстрее. Режим «Performance» (8 сэмплов AO / 4 сэмпла denoise) — для мобил и слабых iGPU, «Low» (16/4) — для топовых мобил. Depth-aware апскейл стоит ~0,1 мс @1080p на M5 Max. | ×2–4; 8/4 | https://github.com/N8python/n8ao | [офиц] (автор либы) |
| 3.32 | pmndrs/postprocessing: `EffectPass` сам сливает эффекты в один проход; полноэкранные проходы рисуются одним треугольником. Все эффекты — в один `EffectPass`. | — | https://github.com/pmndrs/postprocessing | [офиц] (либа) |
| 3.33 | Мобильный пресет: AO в half-res и только на средних устройствах и выше; bloom с mipmapBlur и низким разрешением; MSAA выключен (на мобиле — FXAA/SMAA или без AA при DPR ≥ 2); стоимость каждого прохода мерить timer query (3.36). Цель — весь пост ≤ 3–4 мс GPU на среднем Android. | ≤ 3–4 мс | выведено из 3.31–3.32 | [гипотеза] |

### 3.6 Загрузка и размер

| # | Правило | Число | URL | Метка |
|---|---|---|---|---|
| 3.34 | CrazyGames: начальная загрузка ≤ 50 МБ, для мобильной главной ≤ **20 МБ**; всего ≤ 250 МБ; ≤ 1500 файлов; до геймплея ≤ 20 с (при внешней загрузке) | 20 / 50 / 250 МБ; 20 с | https://docs.crazygames.com/requirements/technical/ | [офиц] (площадка) |
| 3.35 | Загрузка по ступеням: индикатор → лёгкие ассеты → тяжёлые | — | https://r3f.docs.pmnd.rs/advanced/scaling-performance | [практика] |

### 3.7 Как профилировать (найти причину, а не гадать)

| # | Инструмент | Что даёт / как | URL | Метка |
|---|---|---|---|---|
| 3.36 | `EXT_disjoint_timer_query_webgl2` | Время GPU на участок: `beginQuery(ext.TIME_ELAPSED_EXT)` … `endQuery`. Результат опрашивать в следующих кадрах через `QUERY_RESULT_AVAILABLE_EXT`. При `GPU_DISJOINT_EXT` замер выбросить. Не Baseline: на iOS Safari и части Android может не быть, тогда считать по CPU. | https://developer.mozilla.org/en-US/docs/Web/API/EXT_disjoint_timer_query | [офиц] |
| 3.37 | `renderer.info` | `render.calls`, `render.triangles`, `render.points`, `render.lines`, `memory.geometries`, `memory.textures`, `programs`. С постобработкой: `info.autoReset = false` и `info.reset()` раз в кадр, иначе видно только последний проход. | https://threejs.org/docs/pages/WebGLRenderer.html | [офиц] |
| 3.38 | Chrome DevTools → Performance | Ставить CPU throttling и **Calibrate** под слабые и средние мобилы. В треке Frames: зелёные / жёлтые (частично) / красные (пропущенные) кадры. Long tasks с красным треугольником. Флажок Memory показывает JS heap. FPS вживую — Rendering → Frame rendering stats. | https://developer.chrome.com/docs/devtools/performance/reference | [офиц] |
| 3.39 | Реальный Android | `chrome://inspect` → remote DevTools на телефоне по USB. Там тот же Performance. `chrome://gpu` на телефоне — статус WebGL и драйвера. | https://developer.chrome.com/docs/devtools/remote-debugging/ (не открыт) | [офиц] |
| 3.40 | Chrome DevTools → Memory | Heap snapshot (фильтр `Detached`), Allocation timeline, Allocation sampling | https://developer.chrome.com/docs/devtools/memory-problems | [офиц] |
| 3.41 | Spector.js | Захват одного кадра: все GL-команды с состоянием на каждый вызов, текстуры и расход памяти (`spyCanvases`). Расширение или встраивание `new SPECTOR.Spector().captureCanvas(canvas)`. Ищет лишние переключения состояния, дубли текстур, overdraw. | https://github.com/BabylonJS/Spector.js | [офиц] |
| 3.42 | `performance.measureUserAgentSpecificMemory()` | Только в secure context с cross-origin isolation (COOP+COEP, `crossOriginIsolated === true`). Экспериментальный API, не Baseline. Замерять периодически и сравнивать тренд, а не одно значение. | https://developer.mozilla.org/en-US/docs/Web/API/Performance/measureUserAgentSpecificMemory | [офиц] |
| 3.43 | Playwright + Chromium trace | `await browser.startTracing(page, {path:'trace.json', screenshots:true, categories:[...]})` … `await browser.stopTracing()`. Только Chromium. Открывать в DevTools Performance или https://ui.perfetto.dev (бывший `about:tracing`). | https://playwright.dev/docs/api/class-browser | [офиц] |
| 3.44 | Playwright + CDP `Performance.getMetrics` | `const c = await page.context().newCDPSession(page); await c.send('Performance.enable'); const m = await c.send('Performance.getMetrics');` Метрики (имена по памяти, сверить с протоколом): `JSHeapUsedSize`, `JSHeapTotalSize`, `TaskDuration`, `ScriptDuration`, `LayoutCount`, `RecalcStyleCount`, `Nodes`, `JSEventListeners`. Брать разницу между двумя снимками, например за 10 с геймплея. | https://playwright.dev/docs/api/class-cdpsession · https://chromedevtools.github.io/devtools-protocol/tot/Performance/ | [офиц] |
| 3.45 | Порядок поиска причины | (1) fps/frame time p50/p95 за 30–60 с; (2) CPU или GPU: `TaskDuration`/Performance trace против timer query; если CPU — смотреть DC/`ScriptDuration`/GC в trace; если GPU — уменьшить DPR в 2 раза: fps вырос — упираемся в fill/пост, не вырос — в вершины/DC; (3) Spector — на подозрительный кадр; (4) память — `renderer.info.memory` + heap до и после смены уровня. | — | сборка из 3.36–3.44 | [практика] |

---

## 4. Рекомендуемые измеримые пороги для мобильного веба

| Метрика | Порог | Обоснование (URL) | Как измерить |
|---|---|---|---|
| Время кадра, средний Android | p95 ≤ **33,3 мс** (пол 30 fps), цель p50 ≤ 16,6 мс | RAIL 16/10 мс https://web.dev/articles/rail; 30 fps у Android Armies https://developer.android.com/games/optimize/geometry [расчёт] | rAF-дельты за 60 с → p50/p95; Playwright `page.evaluate` со сбором дельт; DevTools Frames |
| Своя работа JS за кадр | ≤ **10 мс** при 60 fps | https://web.dev/articles/rail [офиц] | Performance trace: длительность `Animation Frame Fired` и скриптов; CDP `ScriptDuration` / кадры |
| Long tasks в геймплее | **0** задач > 50 мс за 60 с (кроме загрузки) | https://developer.chrome.com/docs/devtools/performance/reference [офиц] | `PerformanceObserver({type:'longtask'})`; красные треугольники в trace |
| Ввод → видимая реакция | ≤ **100 мс**, цель ≤ 50 мс в обработчике | Swink https://lizengland.com/blog/review-game-feel-by-steve-swink/ ; RAIL https://web.dev/articles/rail ; порог ~40–85 мс (п. 1.7–1.9) | `performance.now() - event.timeStamp` в обработчике + число кадров до смены состояния; съёмка экрана 240 fps [практика] |
| INP меню/DOM-UI | ≤ **200 мс** (p75) | https://web.dev/articles/inp [офиц] | библиотека `web-vitals` `onINP`; Event Timing API |
| Draw calls | ≤ **150** (слабая мобила: 100–200), жёсткий потолок 300 | PlayCanvas https://developer.playcanvas.com/user-manual/optimization/guidelines/ ; R3F https://r3f.docs.pmnd.rs/advanced/scaling-performance [офиц/практика] | `renderer.info.render.calls` (autoReset=false + reset раз в кадр); Spector |
| Треугольники в кадре | ≤ **150–300k** при 60 fps; меш ≤ 65 535 вершин; tri > 10 px | https://developer.android.com/games/optimize/geometry (210k @30fps) [офиц пример + гипотеза] | `renderer.info.render.triangles`; проверка вершин при импорте GLB (скрипт) |
| Пиксели рендера | DPR ≤ **2**; на iOS и слабом Android старт 1–1,5, адаптивно вниз; буфер ≤ 3840×2160 | three.js https://threejs.org/manual/pages/responsive.html ; CrazyGames DPR 1 https://docs.crazygames.com/requirements/technical/ ; R3F 1–2 | `canvas.width*canvas.height` против `innerWidth*innerHeight*dpr`; тест «DPR ÷2 → fps» |
| GPU-время постобработки | ≤ **3–4 мс** на среднем Android; AO только half-res | N8AO ×2–4 https://github.com/N8python/n8ao [гипотеза по порогу] | `EXT_disjoint_timer_query_webgl2` вокруг composer.render; A/B с выключенным проходом |
| Текстуры | цвет в KTX2 (ETC1S/UASTC); max сторона ≤ 2048 на мобиле; все 3D-текстуры с mip | MDN https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API/WebGL_best_practices ; KTX2 https://threejs.org/docs/pages/KTX2Loader.html ; 2048 — [практика] | скрипт по GLB (`gltf-transform inspect`); `renderer.info.memory.textures`; Spector → вкладка текстур |
| Память (JS heap + GPU, оценка) | ≤ **~300 МБ** суммарно на iOS; heap после смены уровня возвращается к базе ±10 % | лимиты canvas 224–576 МБ https://www.pqina.nl/blog/total-canvas-memory-use-exceeds-the-maximum-limit/ ; ~500 МБ kill (форум) [практика/гипотеза] | CDP `JSHeapUsedSize`; `measureUserAgentSpecificMemory` (COOP/COEP); `renderer.info.memory` до и после; оценка VRAM = Σ текстур × bpp × 1,33 |
| Пила GC | нет Major GC в геймплее чаще 1 раза в 10 с [гипотеза] | https://developer.chrome.com/docs/devtools/memory-problems [офиц метод] | Performance trace с Memory: события GC, форма графика heap |
| Потеря контекста | игра восстанавливается после `loseContext()` и возврата из фона за ≤ 3 с [гипотеза] | MDN https://developer.mozilla.org/en-US/docs/Web/API/HTMLCanvasElement/webglcontextlost_event | автотест: `WEBGL_lose_context.loseContext()` → `restoreContext()` → проверить кадр/HUD |
| Начальная загрузка | ≤ **20 МБ** (мобильная главная CrazyGames), ≤ 50 МБ всего начального | https://docs.crazygames.com/requirements/technical/ [офиц] | Playwright: сумма `response.body().length` до события «game ready»; DevTools Network |
| Время до геймплея | ≤ **5 с** на среднем телефоне [цель RAIL]; жёстко ≤ 20 с; ≤ 1 клик | RAIL https://web.dev/articles/rail ; CrazyGames https://docs.crazygames.com/requirements/gameplay/ | метка `performance.mark('gameplay')`; Playwright с CPU throttle 4× и сетью Fast 4G |
| JS-бандл | ≤ **300–350 KiB** gzip для main (без three, ассетов и WASM ≤ ~150 KiB) [практика] | https://infrequently.org/2021/03/the-performance-inequality-gap/ | `vite build` + `gzip -c dist/assets/*.js \| wc -c`; rollup-plugin-visualizer |
| Тач-цели | ≥ **48 dp / 44 pt** (≈ 9 мм), зазор ≥ 8 dp; главные игровые кнопки ≥ 56–64 dp [гипотеза] | Google https://support.google.com/accessibility/android/answer/7101858 ; Apple https://developer.apple.com/design/human-interface-guidelines/accessibility ; WCAG 24/44 px | скрипт Playwright: `getBoundingClientRect` всех интерактивных элементов на 800×450 и 390×844 |
| Размер текста | важное ≥ **4,6 мм** высоты (XAG мобила 18 px @100 DPI); минимум 11 pt (Apple); читаемо при DPR 1 на 800×450 | XAG 101 https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/101 ; CrazyGames https://docs.crazygames.com/requirements/gameplay/ | скриншот Playwright при DPR 1 → высота глифов в px (метод XAG через выделение); computed font-size DOM-HUD |
| Контраст | текст **4,5:1**, крупный текст и элементы UI **3:1**, высокий контраст 7:1 | XAG 102 https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/102 ; WCAG | axe-core для DOM-HUD; для canvas — пиксели текста против самого светлого участка фона на скриншоте (скрипт) |
| Safe area | 0 важных элементов вне `env(safe-area-inset-*)` | MDN https://developer.mozilla.org/en-US/docs/Web/CSS/env ; WebKit https://webkit.org/blog/7929/designing-websites-for-iphone-x/ | Playwright, эмуляция iPhone в портрете и альбоме + скриншот; проверка `getComputedStyle` у padding |
| Hit-stop | обычный удар 3–8 кадров (50–133 мс), тяжёлый ≤ 15 кадров (250 мс); растёт с уроном, есть потолок | Sakurai https://sourcegaming.info/2015/11/11/thoughts-on-hitstop-sakurais-famitsu-column-vol-490-1/ ; SFV 8/12/15 https://threadreaderapp.com/thread/1385104062157254660 [практика] | лог событий игры: `hitstopMs` на каждый удар; запись видео 60 fps → покадрово |
| Coyote / jump buffer | coyote ~80–100 мс (≈ 5–6 кадров), buffer 100–150 мс (Braid 230 мс — верх) | Celeste https://maddymakesgames.com/articles/celeste_and_forgiveness/index.html ; Pichlmair https://arxiv.org/abs/2011.09201 [практика] | юнит-тест механики (`npm run mechanics`): прыжок через N мс после схода с края / за N мс до касания |
| Телеграф атаки | ≥ **400–600 мс** у обычного врага; ≥ 2 канала (поза/цвет + звук), цвет не единственный | Game Developer https://gamedeveloper.com/design/enemy-attacks-and-telegraphing ; GAG https://gameaccessibilityguidelines.com/ensure-no-essential-information-is-conveyed-by-a-colour-alone/ [гипотеза по мс] | лог: время от `telegraphStart` до `hitActive`; холодный плейтест: доля уклонений с первой встречи |
| FTUE | в геймплее ≤ 1 клик; первое действие игрока ≤ 10 с [гипотеза]; ядро цикла понятно ≤ 2–3 мин | CrazyGames gameplay ; GameAnalytics https://gameanalytics.com/blog/tips-for-a-great-first-time-user-experience-ftue-in-f2p-games ; Apple https://developer.apple.com/app-store/onboarding-for-games/ | события воронки по каждому шагу туториала; автотест «первая минута» с таймкодами |
| HUD-шум | ≤ 5–7 постоянных групп HUD в геймплее [гипотеза] | принцип постепенного ввода — Apple onboarding, Hodent GDC 2016 | подсчёт видимых HUD-элементов в DOM / по скриншоту в autotest |

### Что проверять в первую очередь
1. Нет официального стандарта по числу треугольников, длине hit-stop и телеграфа, числу элементов HUD. Эти пороги помечены [гипотеза] или [практика]. Их нужно откалибровать на 1–2 реальных средних Android (Mali/Adreno) и одном iPhone через протокол из 3.45.
2. Открыть в первоисточнике или сверить с протоколом: Swink 240 мс, точные кадры coyote в Celeste, URL статей про задержку (Raaen, Eg et al., WPI), лимит памяти iOS (~500 МБ), список метрик `Performance.getMetrics`.
