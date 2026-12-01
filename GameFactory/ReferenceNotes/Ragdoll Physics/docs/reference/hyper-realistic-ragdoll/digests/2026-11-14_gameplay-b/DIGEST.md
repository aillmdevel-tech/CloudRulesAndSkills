# Видео-дайджест: 2026-11-14_gameplay-b.mp4

Файл: `docs/reference/hyper-realistic-ragdoll/2026-11-14_gameplay-b.mp4`  
Длительность 0:53.2 · 2560×1372 · 60 fps · h264 · аудио: aac · 112 МБ  
Разбор: 106 мини-кадров (2/с), выбрано 10 ключевых (порог изменения 64.6, макс. разрыв 9 с), 6 с.

## Как читать (экономно)
1. Сначала этот файл: таймлайн, текст UI, горячие моменты, звук.
2. Затем листы `sheet_NN.jpg` (1 шт., по 16 кадров, номер #N и таймкод на каждом).
3. Детали — точечно: `at` (точный кадр в полном разрешении) и `burst` (серия на отрезке). Команды внизу.

## Активность по минутам
`█`

## Звук
- Медиана RMS -37.1 dBFS, пик -16.5 dBFS
- Громкие события (≥ медиана+10 дБ): 0:05.7 (-23), 0:09.0 (-18), 0:12.7 (-21), 0:16.7 (-27), 0:20.2 (-27), 0:24.5 (-25), 0:33.9 (-17), 0:38.7 (-24), 0:42.5 (-21)

## Горячие моменты (максимум движения — кандидаты для burst)
0:04.5, 0:13.5, 0:20.5, 0:26.5, 0:37.0, 0:44.5, 0:52.5

## Постоянный текст интерфейса (виден на ≥40% кадров)
32/35; Blood; Distance; Events; Fall; Gifts; Grab; Next Bow; Push; Revive; Scan; Shop; Spawn; Tools

## Таймлайн ключевых кадров
| # | Время | Лист | Новый текст на экране (OCR) |
|---|---|---|---|
| 1 | 0:00.0 | sheet_01 | 30/35; Got back up; Injured upright 77% blood |
| 2 | 0:09.0 | sheet_01 | Ella No heartbeat 99% blood; Awake |
| 3 | 0:18.0 | sheet_01 |  |
| 4 | 0:21.0 | sheet_01 | Throw |
| 5 | 0:27.0 | sheet_01 | Distanc |
| 6 | 0:36.0 | sheet_01 | Bruised right leg stamped flat on the line broken bones; Tomas Out cold 59% blood; Out cold |
| 7 | 0:37.0 | sheet_01 | Dan! coming!; Nobody; Right foot cut off sawn on the line cut in half; Tomas Dead cut in half 52% blood; Revive Spawn |
| 8 | 0:38.0 | sheet_01 | Tomas Dead cut in half 50% blood |
| 9 | 0:40.0 | sheet_01 | Sawn on the line cut in half tipped in the bin; Tomas Dead cut in half 46% blood |
| 10 | 0:44.0 | sheet_01 | Just scratch Dan big on; Liam Dead bled out blood |

## Дальше (точечно)
- Кадр в полном размере: `tools/video/digest.sh at "docs/reference/hyper-realistic-ragdoll/2026-11-14_gameplay-b.mp4" 0:36.0`
- Серия 4 к/с: `tools/video/digest.sh burst "docs/reference/hyper-realistic-ragdoll/2026-11-14_gameplay-b.mp4" 0:04.5-0:08.5`
- Ключевые кадры 1280px уже лежат в `frames/` (имена с таймкодом) — можно открыть нужный без перерасчёта.
