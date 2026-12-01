---
name: google-play-publisher
description: Use when Alex takes a game to Google Play or runs its growth there — "/google-play-publisher <папка игры>", "выложи / подготовь игру в Google Play", "собери AAB", "перенеси веб-игру на Android", "страница Google Play, ASO", "закрытый тест, 12 тестеров", "предрегистрация", "медиаплан / закупка трафика / CPI", "разбери отчёт Google Ads, Unity, AppLovin", "роллаут, откат". Full cycle: project audit → Capacitor or native Unity build → policy and package validation → ASO and real screenshots → testing tracks and preregistration decision → dry-run publishing with per-action approval → media plan → campaign evaluation with confidence intervals. Ad creatives come from ad-creative-factory, the trailer from game-promo-kit, web portals from playgama-crazy-publisher.
argument-hint: <папка игры> [release | listing | prereg | campaign | report]
---

# Google Play Publisher

От веб-игры до роста в Google Play. По умолчанию всё — **dry-run**: публикация и траты только после «да» Alex на точные параметры ([campaign-approval](references/campaign-approval.md)).

Скрипты: `resource-run /usr/local/bin/python3 ${CLAUDE_SKILL_DIR}/scripts/<имя>.py` (`--help` у каждого; код 75 — слоты заняты). Статусы: 0 READY, 1 FAIL, 2 BLOCKED, 3 APPROVAL_REQUIRED. Выход: `WebAIGames/publish-output/<slug>/`.

## Границы
- Секреты вне Git, в окружении; скрипты их не печатают. Вход, 2FA, капча, платежи, юридические декларации — Alex.
- Скриншоты и тексты — только реальная игра. CPI, выручка и позиции — диапазоны с источником, а не обещания.
- Нет инструмента или доступа → `BLOCKED` и точный ручной шаг.
- Сборку и код игры меняй по согласованному объёму; package согласуй до первой загрузки.

## Алгоритм
1. **Аудит.** Прочитай `docs/PROJECT_STATE.md`; `rules_watch.py check`; `audit_project.py --project …`; `prepare_release.py init`. *Готово:* `project-audit.md`, путь (Capacitor / Unity) назван, пробелы показаны Alex.
2. **Android.** [android-porting](references/android-porting.md): `scaffold_android.py` → правки → `prepare_release.py build` → `validate_android.py --release`. *Готово:* READY; прогон на телефоне `done` или `BLOCKED`.
3. **Политики.** [google-play-policy](references/google-play-policy.md): вид, Data Safety, CMP, аудитория, политика. *Готово:* каждая строка [checklist](assets/checklist.md) отмечена или `BLOCKED`.
4. **Страница.** [store-listing-aso](references/store-listing-aso.md); трейлер и скриншоты → `game-promo-kit`. *Готово:* `validate_listing.py` READY.
5. **Тест и предрегистрация.** [preregistration-and-testing](references/preregistration-and-testing.md). *Готово:* решение да/нет с причиной в манифесте, календарь теста.
6. **Публикация.** [publishing-api](references/publishing-api.md): `prepare_release.py collect` → `validate_release.py` → dry-run → «да» → `--execute`. *Готово:* `status` подтверждает, журнал записан.
7. **Реклама.** Креативы: скилл `ad-creative-factory` (передай папку игры и фазу). План: [ua-playbook](references/ua-playbook.md), студии: [competitor-studio-strategies](references/competitor-studio-strategies.md). *Готово:* `plan_campaigns.py` → PLAN_ONLY или APPROVED.
8. **Разбор.** [analytics-economics](references/analytics-economics.md): `evaluate_campaigns.py` по реальной выгрузке. *Готово:* решение по каждой ячейке с интервалом.

Аргумент `release|listing|prereg|campaign|report` ведёт сразу к шагам 6 | 4 | 5 | 7 | 8; шаг 1 выполняется, если аудит старше 7 дней.

## Отчёт
Таблица `файл/действие — DONE | BLOCKED | NEEDS_APPROVAL — чем проверено`; SHA-256 AAB и манифест; что делает Alex руками; следующий шаг. Обнови `docs/STATUS.md` и `docs/PROJECT_STATE.md` игры.

Примеры: «/google-play-publisher ThrowSeed»; «… Ragdoll Physics campaign — тест на 300 USD»; «… Survive Your Ideas prereg»; «… report отчёт.csv».
Тесты скилла: `resource-run /usr/local/bin/python3 -m unittest discover -s ${CLAUDE_SKILL_DIR}/tests`.
