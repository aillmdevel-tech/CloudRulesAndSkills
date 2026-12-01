# Видео-дайджест: 2026-11-14_gameplay-c.mp4

Файл: `docs/reference/hyper-realistic-ragdoll/2026-11-14_gameplay-c.mp4`  
Длительность 0:51.3 · 2560×1372 · 60 fps · h264 · аудио: aac · 109 МБ  
Разбор: 103 мини-кадров (2/с), выбрано 12 ключевых (порог изменения 54.9, макс. разрыв 9 с), 7 с.

## Как читать (экономно)
1. Сначала этот файл: таймлайн, текст UI, горячие моменты, звук.
2. Затем листы `sheet_NN.jpg` (1 шт., по 16 кадров, номер #N и таймкод на каждом).
3. Детали — точечно: `at` (точный кадр в полном разрешении) и `burst` (серия на отрезке). Команды внизу.

## Активность по минутам
`█`

## Звук
- Медиана RMS -33.5 dBFS, пик -13.6 dBFS
- Громкие события (≥ медиана+10 дБ): 0:11.8 (-21), 0:22.5 (-17), 0:27.5 (-14), 0:30.6 (-14), 0:40.2 (-14), 0:44.1 (-14), 0:48.6 (-14)

## Горячие моменты (максимум движения — кандидаты для burst)
0:00.0, 0:07.0, 0:16.0, 0:22.0, 0:29.0, 0:37.0, 0:43.0, 0:49.0

## Постоянный текст интерфейса (виден на ≥40% кадров)
Events; Gifts; Next Disco Party event; Revive; Scan; Shop; Spawn; Tools

## Таймлайн ключевых кадров
| # | Время | Лист | Новый текст на экране (OCR) |
|---|---|---|---|
| 1 | 0:00.0 | sheet_01 | Next Disco Party; Right foot cut off right shin cut off right thigh cut off; Anton Dead; blood |
| 2 | 0:01.0 | sheet_01 | Press; bird |
| 3 | 0:03.5 | sheet_01 | 35/45; Fall; Distance; Throw; Grab; Anton Held full blood |
| 4 | 0:10.5 | sheet_01 |  |
| 5 | 0:16.0 | sheet_01 | Push; Anton! coming!; Anton Falling full blood; Blood 100%; Awake |
| 6 | 0:18.5 | sheet_01 |  |
| 7 | 0:27.5 | sheet_01 | 36/4; Anton Dead brain damage 87% blood |
| 8 | 0:35.5 | sheet_01 | 36/45 |
| 9 | 0:36.5 | sheet_01 |  |
| 10 | 0:37.0 | sheet_01 |  |
| 11 | 0:37.5 | sheet_01 |  |
| 12 | 0:46.5 | sheet_01 | light anything else!; Long |

## Дальше (точечно)
- Кадр в полном размере: `tools/video/digest.sh at "docs/reference/hyper-realistic-ragdoll/2026-11-14_gameplay-c.mp4" 0:27.5`
- Серия 4 к/с: `tools/video/digest.sh burst "docs/reference/hyper-realistic-ragdoll/2026-11-14_gameplay-c.mp4" 0:00.0-0:04.0`
- Ключевые кадры 1280px уже лежат в `frames/` (имена с таймкодом) — можно открыть нужный без перерасчёта.
