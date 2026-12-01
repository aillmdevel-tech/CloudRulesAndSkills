# Комплект иконок Ragdoll Lab (D2, 2026-11-29)

Игровые файлы: `public/assets/icons/glyphs.webp` (72 глифа, ячейка 96 px, 9 колонок) и `public/assets/icons/objects.webp` (72 предмета, ячейка 160 px, 10 колонок); карта «ID → ячейка» — `data/icons.json`.
Код: `src/ui/icons.ts` — `icon(id)` (глиф из атласа, нет в атласе — свой SVG) и `art(id, запасной глиф)` (предмет, нет — глиф). Атлас не загрузился → SVG.
Полный лист с тремя состояниями: `tools/out/icons/sheet.png`. Сборка: `~/.local/bin/resource-run python3 tools/icons/build.py` (numpy + PIL).

## Происхождение

| Источник | Что | Где исходник |
|---|---|---|
| ChatGPT (открытый браузер Alex, по ТЗ 29.11) | 6 листов 6 × 4. Промпты — только текстовые описания своих предметов и палитры; чужие кадры, персонажи, игры не упоминались; файлы туда не загружались | `assets-src/icons/chatgpt/{G1,G2,G4,O1,O2,O3}.png` (1536 × 1024) |
| Свои 3D-модели | 22 рендера инструментов из игровых GLB (`tools/blender/render_tool_icons.py`) | `assets-src/icons/tools/*.png` |
| Свои SVG | оружейные глифы, мышь/клавиши и служебные знаки | `src/ui/icons.ts` |

Лист оружейных глифов (G3) ChatGPT делать отказался: вместо него свои SVG-глифы и рендеры своих моделей.

## Правила

- Глиф: сплошной силуэт, один цвет (`currentColor` через маску), читается при 20–24 px. Масштаб единый на лист.
- Предмет: три четверти, матовая краска, прозрачный фон. Палитра: слоновая кость, графит, янтарь, зелёный, кирпич.
- Состояния задаёт CSS: active — янтарная плашка; locked — обесцвечен + замок в углу; disabled — 40 % непрозрачности.
- Люди: кожа в исходнике янтарная, `build.py` (`vinyl()`) перекрашивает её в белый винил, как в игре.
- Слот «руки» в хотбаре — глиф: белая варежка на светлом слоте не читается.

## Листы и ID (слева направо, сверху вниз, 6 × 4; «-» — не используется)

| Лист | ID |
|---|---|
| G1 меню | tools sandbox shop menu map settings · log gift events sticker scan revive · eye xray clock slow freeze keys · close back lock check more trash |
| G2 действия | rotate spawn restore play stop pause · hand jump throw kick fall person · crowd box car paw world target · home star question shirt glove chart |
| G4 инструменты, станции | medkit defib splint syringe cpr bandage · talk spray horn magnet wind bolt · snow tornado gravity balloon ball rock · brick firework drop wave button lever |
| O1 Sandbox | dummy passerby tourist jogger granny busker · janitor police guard paramedic barrel gas · crate box block bin cone sedan · ambulance patrol gift star - - |
| O2 инструменты | взяты defib, cpr, talk, rock, fists |
| O3 звери, награды, наряды | bear croc anaconda bull elephant ostrich · rhino kangaroo shark beaver trophy ticket · d_mint d_hazard d_graphite d_brick d_night d_factory · g_cloth g_graphite g_signal g_mint g_brick - |
| рендеры | axe bandage bat bow charge firework grenade harpoon medkit mine molotov pistol revolver rifle rpg shotgun siren sledge sniper spikes spray tnt |

Псевдонимы глифов: cart → shop, sliders → settings, clipboard → log, wheel → events, view → eye, icebeam → freeze.

Старые `public/assets/icons/{bat,fists,grab,pistol,shotgun}.webp` удалены; их упоминания в `render_mitten_icons.py` и `build_viewmodel_v2.py` — история.

## Проверка

`tools/icons/build.py` печатает `problems` (пустая ячейка, обрезанный край, разброс масштаба); 29.11 — none. В игре: `tools/ui/capture.py`, `tools/audit/ui.py`.
