# Веб-игра → Android

## Выбор пути
| Игра | Путь | Почему |
|---|---|---|
| Three.js, Phaser, Pixi, PlayCanvas, HTML5 | **Capacitor** (WebView, ассеты внутри AAB) | один код, обновление веб-сборкой |
| Unity | **нативная сборка Unity** (IL2CPP, arm64, AAB) | WebGL в WebView медленнее и тяжелее |
| Тяжёлая веб-сцена <30 FPS на слабом телефоне | остановись: сначала бюджет графики (`threejs-debug-profiler`) | оболочка скорость не добавит |

TWA и URL-обёртка не годятся: офлайн-старта нет, риск политики «minimum functionality».

## Шаги (Capacitor)
Образец — рабочий проект `Survive Your Ideas` (`vite build --mode android`, `android/`, MainActivity).
1. Отдельный режим сборки `android`: без SDK площадок (CrazyGames/Playgama), язык устройства, локальные шрифты, `base: './'`.
2. `scaffold_android.py --project … --app-id … --name …` → план; после «да» Alex на package — `--execute`. Package постоянный навсегда.
3. Проверь код по таблице:

| Что | Как должно быть |
|---|---|
| Назад | закрывает окно/меню, в корне сворачивает игру; прогресс не теряет |
| Сворачивание, звонок | пауза цикла и звука (`visibilitychange`), возврат без рывка dt |
| Вырезы, жесты | `env(safe-area-inset-*)`; кнопки вне краёв 24 dp |
| Экран | 16:9–21:9 и планшет 4:3; pixelRatio ≤1.75–2 |
| Звук | разблокировка первым касанием, стоп при паузе |
| Сохранение | localStorage в WebView живёт между обновлениями; критичное дублируй `@capacitor/preferences`; проверь обновление поверх |
| WebGL-контекст | `webglcontextlost` → восстановление или перезапуск сцены |
| Сеть | старт без интернета; внешних хостов нет |
| Память | текстуры KTX2/сжатые, сборка ≤150 МБ; больше — Play Asset Delivery |

4. Иконка: адаптивная (foreground/background/monochrome), сплеш из игры.
5. `prepare_release.py build` → AAB → `validate_android.py --project … --aab … --release`.

## Подпись
Upload key создаёт Alex (`keytool -genkeypair`), хранит вне репозитория и в менеджере паролей. Скрипты берут `UPLOAD_KEYSTORE*` из окружения, значения в чат и файлы не попадают. Play App Signing принимает Alex в консоли.

## Проверка без телефона
Веб-ассеты **из самого пакета** (`unzip` AAB → `base/assets/public`) запусти через `game-autotest`/Playwright в мобильной эмуляции: тач, размеры, 0 ошибок, 0 внешних запросов. Это не заменяет телефон: FPS, WebView, Назад, вырезы → `BLOCKED: physical device` до прогона Alex.

## События
`first_open, session_start, tutorial_complete, level_start, level_complete, rewarded_show, rewarded_complete, purchase`. Один модуль `analytics.ts` с буфером офлайн; провайдер (Firebase / GameAnalytics) выбирает Alex: новая облачная служба = подтверждение. Без провайдера пиши в локальный лог и отметь `BLOCKED: provider`.
