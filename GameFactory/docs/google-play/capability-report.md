# Что доступно на этом Mac · 2026-12-01

| Возможность | Статус | Что нужно от Alex |
|---|---|---|
| Android SDK 36, JDK 21, Gradle | есть | — |
| Capacitor 8 | ставится в проект (`scaffold_android.py`) | — |
| Сборка AAB | проверена на копии Idea Island с одноразовым ключом | создать и хранить свой upload key |
| bundletool, эмулятор, телефон по USB | **нет** | подключить телефон с отладкой; bundletool ставится одной командой |
| Unity Editor | **нет** | для Unity-игр поставить Editor с Android-модулем |
| ffmpeg, Playwright, Pillow, Blender 5.2 | есть | — |
| Google Play Console, API | **нет доступа** | аккаунт, создать приложение, первый AAB руками, сервис-аккаунт вне репозитория (`GOOGLE_PLAY_SA_JSON`) |
| Google Ads, Unity Ads, AppLovin | **нет доступа** | кабинеты и платёжные данные — только Alex |
| Официальные валидаторы playable | **не пройдены** | h5validator (Google), Unity Ads Testing app, AppLovin Playable Preview |
| SocialPeta | публичные страницы | вход Alex: страны, языки, playable, остальные 29 пакетов H2T / Blox |
| Диск | ~3 ГБ свободно | освободить место до сборок Unity и эмулятора |

Правила площадок: 21 официальная страница под наблюдением `rules_watch.py` (сверено 2026-12-01).
