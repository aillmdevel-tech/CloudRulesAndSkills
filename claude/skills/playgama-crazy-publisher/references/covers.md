# Обложка и иконка через ChatGPT (этап 0б)

Готово: файлы всех размеров в `publish/covers_final/<игра>/`, исходники в `src/`, `tools/moderator/game.json` → `covers` обеих площадок указывает туда, `accept.cover` без ✗, Alex видел лист `src/sheet.jpg`.

## Что делает обложку принятой
- Один герой, одно действие, одна эмоция. Композицию Alex сохраняй: меняется только лишнее.
- Текста нет, или только название игры. Без чисел, «1 in …», NEW, FREE, стрелок, рамок, чужих логотипов, «Roblox».
- Герой, предмет и мир — из текущей сборки; студы и клетчатая подложка убраны.
- Читается при 120 px: кто что делает.
- Сделай бриф `docs/COVER_BRIEF.md`, если обложки от Alex нет: одна мысль, композиция, безопасные зоны (16:9 — центр 80 %, низ 12 % под подписью карточки; 2:3 и 1:1 — своя композиция, а не обрезка).

## Разрешения
Обложка, отданная вместе с вызовом скилла, разрешает отправить в ChatGPT обложку, иконку и кадр героя и скачать результаты. Любой другой файл — спроси. Генерация новой картинки с нуля — только по просьбе Alex (Playgama 4.3: игра не целиком из ИИ).

## Порядок
1. **Источники** в `publish/covers_final/<игра>/src/`: `cover`, `icon`, `hero_ref.png` — крупный кадр героя из игры (≈ 1000 px, лицо видно).
2. **Chrome** (`chrome-browser`): новая вкладка `chatgpt.com`, новый чат. Не залогинен или нет места — скажи Alex.
3. **Черновик Alex.** До ввода прочти поле сообщения. Не пусто — сохрани текст в scratchpad, в конце верни и сверь длину.
4. Файлы — через `find` (input фото) + `file_upload`, подожди 7–8 с до появления превью. Текст ставь одним вызовом `execCommand('insertText')` и перед Enter прочти поле.
5. **Промпты**, по одному в одном чате, следующий после проверки картинки глазами:
   - 16:9: `Edit image 1 (game cover). Keep the same composition: <что где>. Changes: 1) remove ALL text and fill the place with <фон>; 2) replace the character with the one from image 2 (<приметы>), same pose, happy face, about 1.6 times bigger; 3) <убрать студы/клетку>. No text, no logos, crisp and sharp, highest resolution, 16:9.`
   - 2:3: `Now make the same scene as a vertical 2:3 version: same <объекты>, same style. Recompose for vertical: <где что>. All objects fully inside the frame with margins. No text, no logos.`
   - Иконка: загрузи иконку + hero_ref → `Now edit the new image. Keep exactly the same composition, pose, <объекты>. Replace the character with the one from the second photo. No text. Square 1:1.`
6. Готово, когда нет `[data-testid=stop-button]`. Скачай полные картинки (`fetch(img.src)` → blob → `a.download`, пауза 2–3 с), скопируй из Downloads в `src/`.
7. Верни черновик Alex, убери за собой ключи localStorage, закрой свою вкладку.
8. **Размеры и проверка:**
   ```bash
   ~/.local/bin/resource-run /usr/local/bin/python3 ~/.claude/skills/playgama-crazy-publisher/scripts/covers.py --landscape src/a.png --portrait src/b.png --icon src/c.png --out publish/covers_final/<игра>
   ```
   Открой `src/sheet.jpg` сам: пальцы, глаза, лишние буквы, обрезанные объекты, 9:16 без полос. `pub media-check` на все файлы, кроме `icon_512x512` (иконка, не обложка).

## Ограничения
- ChatGPT отдаёт около 1672×941, 1024×1536, 1254×1254: 1920×1080 — растяжение ≈ ×1,15, 9:16 ≈ ×1,05. Скрипт печатает коэффициент; больше ×1,25 — попроси крупнее.
- Порог резкости 1,0 (принятые обложки CG 1,4–2,0) поднимается фильтром, поэтому скрипт меряет и **до** фильтра. Число не заменяет взгляд на 100 %.
- Картинка не вышла с 3 попыток — покажи Alex лучшую и что не так.
