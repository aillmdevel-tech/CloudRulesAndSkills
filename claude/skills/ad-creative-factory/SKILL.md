---
name: ad-creative-factory
description: Use when Alex needs paid-UA ad creatives for a game or research of competitors' ads — "/ad-creative-factory <папка игры>", "сделай рекламные креативы / серию UA-роликов", "playable / плейбл для Google Ads, Unity, AppLovin", "разбери рекламу конкурентов", "SocialPeta", "найди хуки в рекламе", "проверь плейбл", "тест креативов" — and when google-play-publisher requests ads. Researches 50–100 really viewed competitor ads, turns them into 3+ concepts with different meaning, renders 9:16 / 16:9 / 1:1 videos from real gameplay, builds playables as three separate network packages, validates and scores them. A trailer, catalog preview, store screenshots or a single promo video belong to game-promo-kit.
argument-hint: <папка игры>
---

# Ad Creative Factory

Реклама из **настоящего геймплея** под каждую сеть. Скилл самостоятельный: публикацию, бюджеты и запуск кампаний ведёт `google-play-publisher`, он же может вызвать этот скилл. Обратных вызовов нет.

Скрипты: `resource-run /usr/local/bin/python3 ${CLAUDE_SKILL_DIR}/scripts/<имя>.py` (код 75 — слоты заняты, жди). Коды отчётов: 0 PASS, 1 FAIL, 2 BLOCKED. База исследований одна на все игры: `GameFactory/marketing-intel/`. Выход: `WebAIGames/publish-output/<slug>/{videos,images,playables,reports}`.

## Границы
- Чужая реклама — для анализа структуры. Чужие модели, звук, логотипы, кадры остаются за пределами наших файлов.
- В кадре только то, что есть в текущей сборке игры.
- Вход в аккаунты, капча и платный доступ — за Alex; без них пункт получает `BLOCKED` с точным следующим шагом.
- Загрузка в рекламные кабинеты и траты — через `google-play-publisher` (campaign-approval).

## Алгоритм
1. **Игра.** Прочитай `docs/PROJECT_STATE.md`, `docs/ART_SPEC.md`, прежнее промо; запусти игру или её тесты. Выпиши 5–10 сильнейших моментов с местом в игре. *Готово:* для каждого момента назван экран и способ воспроизвести.
2. **Исследование.** [socialpeta-research](references/socialpeta-research.md) + [reference-analysis](references/reference-analysis.md). База свежее 30 дней по жанру — переиспользуй и добери недостающее. *Готово:* `benchmark_research.py check` = 0 либо `BLOCKED N/50`.
3. **Концепции.** [creative-playbook](references/creative-playbook.md): ≥3 разных смысла и ≥2 playable, у каждой гипотеза, одна переменная, референсы, место в игре. Покажи Alex сводку одной таблицей и продолжай производство; *готово:* `brief.json` заполнен.
4. **Видео.** [video-ad-production](references/video-ad-production.md). *Готово:* каждый смысл в 9:16, 16:9, 1:1; 10–15 с у всех, 20–30 с хотя бы у одного.
5. **Графика** (если просили): спрайты и end card — [blender-workflow](references/blender-workflow.md); ИИ-арт — [chatgpt-browser-art](references/chatgpt-browser-art.md).
6. **Playable.** [playable-networks](references/playable-networks.md): отдельный пакет на Google Ads, Unity Ads, AppLovin.
7. **QA.** [creative-qa](references/creative-qa.md): автопроверки, просмотр каждого листа, оценки 0–5, манифест с SHA-256. *Готово:* 0 ✗, все оценки выше порога.
8. **Отчёт Alex:** таблица файлов со статусом `DONE / BLOCKED / NEEDS_APPROVAL`, что проверено и чем, план первой волны теста, следующий шаг.

Примеры вызова: «/ad-creative-factory ThrowSeed — 3 смысла про бросок и почти-провал»; «… Ragdoll Physics — playable с падением»; «… Survive Your Ideas — реклама под предрегистрацию» (без playable: Google их там не принимает).
Тесты скилла: `resource-run /usr/local/bin/python3 -m unittest discover -s ${CLAUDE_SKILL_DIR}/tests`.
