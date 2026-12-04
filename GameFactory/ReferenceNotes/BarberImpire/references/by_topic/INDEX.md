# Референсы по темам

Кадры из двух видео, разложенные по темам. Имя файла: `A` — запись Alex 2026-12-04 (`videos/2026-12-04_2026-12-04-10-07-49.mp4`, главный референс механики), `Y` — ролик Quaaacks (`videos/2026-12-02_quaaacks_barber_empire_qds1nsmc4do.mp4`); дальше ммсс таймкода и суть. Пересмотреть момент: `ffmpeg -ss <сек> -i <видео> -frames:v 1 out.jpg`.

## Покадровая механика стрижки (`01_mechanic_haircut/`)

Разбор и что сверяем — `01_mechanic_haircut/README.md`. В каждой папке `seq_*` кадр раз в секунду (`s_<сек>.jpg`) и листы `_sheet_N.jpg` с таймкодами; ролики 30 fps без звука — `clips/`.

| Папка | Видео | Отрезок | Что |
|---|---|---|---|
| `seq_A1_buzzcut_tutorial` | Alex | 0:10–0:58 | 1-й заказ: Buzz Cut, обучение — насадка, светящиеся волосы, поворот, живые ★, DONE, FRESH |
| `seq_A2_crewcut_beard_hurry` | Alex | 3:06–4:52 | Crew Cut + Short Beard: бока коротко/верх длиннее, борода, таймер HURRY → TOO SLOW → DECENT |
| `seq_A3_buzz_cleanshave_razor` | Alex | 5:08–6:20 | Buzz Cut + Clean Shave: машинка, потом бритва до кожи, камера снизу |
| `seq_A4_sponge_twists_shave` | Alex | 6:34–7:36 | Sponge Twists + Clean Shave: губка, бритва, ножницы, YIKES |
| `seq_A5_shapeup_trimmer` | Alex | 7:58–9:02 | Shape-Up: триммер по линии лба, машинка по затылку, ROUGH |
| `seq_Y1_first_client_quaaacks` | Quaaacks | 0:09–0:50 | Первый клиент у автора ролика — для сравнения темпа |

## Ключевые моменты стрижки (главный референс механики) (`01_mechanic_haircut/key_moments/`, 34)

| Файл | Видео | Время | Что |
|---|---|---|---|
| `A0016_order_card_target.jpg` | Alex 2026-12-04 | 0:16 | карточка заказа: имя, тип, картинка-цель, реплика, DONE |
| `A0018_guard_panel_press_q.jpg` | Alex 2026-12-04 | 0:18 | панель LEAVE N MM, Q/E меняют насадку, подсказка Сала |
| `A0020_guard3_perfect.jpg` | Alex 2026-12-04 | 0:20 | насадка 3 выбрана — «perfect», волосы светятся |
| `A0022_glow_hair_first_cut.jpg` | Alex 2026-12-04 | 0:22 | первые проходы: срезанное темнеет, остальное светится жёлтым |
| `A0024_rotate_hint_rmb_ad.jpg` | Alex 2026-12-04 | 0:24 | подсказка поворота: ПКМ+тянуть, A/D |
| `A0026_live_stars_pays.jpg` | Alex 2026-12-04 | 0:26 | живые ★2 и PAYS $14 справа сверху |
| `A0028_stars3_back.jpg` | Alex 2026-12-04 | 0:28 | затылок, ★3 |
| `A0030_stars5_pays_tip.jpg` | Alex 2026-12-04 | 0:30 | ★5, PAYS + TIP |
| `A0034_last_glowing_bits.jpg` | Alex 2026-12-04 | 0:34 | «добей последние светящиеся кусочки» |
| `A0038_top_view_cape.jpg` | Alex 2026-12-04 | 0:38 | вид сверху на макушку и накидку |
| `A0042_done_arrow.jpg` | Alex 2026-12-04 | 0:42 | стрелка на DONE после ★5 |
| `A0050_after_front_wide.jpg` | Alex 2026-12-04 | 0:50 | после DONE — общий план, клиент в кресле |
| `A0052_stars_pop_in.jpg` | Alex 2026-12-04 | 0:52 | звёзды выпрыгивают по одной |
| `A0054_fresh_result_card.jpg` | Alex 2026-12-04 | 0:54 | FRESH ★5 + Paid $ + tip in jar |
| `A0310_hurry_timer_autocut.jpg` | Alex 2026-12-04 | 3:10 | HURRY 1:16, кнопка AUTO CUT FREE TRY |
| `A0316_clipper_sides_top_longer.jpg` | Alex 2026-12-04 | 3:16 | бока коротко, верх длиннее — машинка |
| `A0324_beard_shorter_clipper.jpg` | Alex 2026-12-04 | 3:24 | бороду короче машинкой |
| `A0404_below_chin_camera.jpg` | Alex 2026-12-04 | 4:04 | камера снизу под подбородок |
| `A0416_hotkeys_row.jpg` | Alex 2026-12-04 | 4:16 | строка клавиш: LMB cut | RMB/WASD turn | wheel zoom | Q E guard | Z C size | F blend | U undo | Enter done |
| `A0418_leave3mm_beard_front.jpg` | Alex 2026-12-04 | 4:18 | анфас, борода машинкой, клиент недоволен |
| `A0428_too_slow.jpg` | Alex 2026-12-04 | 4:28 | таймер вышел — TOO SLOW |
| `A0446_stars_after_done_2.jpg` | Alex 2026-12-04 | 4:46 | результат: звёзды по одной |
| `A0449_decent_reasons.jpg` | Alex 2026-12-04 | 4:49 | DECENT ★3 + причины + множители (rusty tools, shop x1.4, cash boost) |
| `Y0009_call_to_chair.jpg` | Quaaacks YT | 0:09 | call to chair |
| `Y0013_rec_before.jpg` | Quaaacks YT | 0:13 | rec before |
| `Y0017_order_card_guard10.jpg` | Quaaacks YT | 0:17 | order card guard10 |
| `Y0021_sal_press_q_guard3.jpg` | Quaaacks YT | 0:21 | sal press q guard3 |
| `Y0029_first_clipper_contact.jpg` | Quaaacks YT | 0:29 | first clipper contact |
| `Y0033_live_star_preview.jpg` | Quaaacks YT | 0:33 | live star preview |
| `Y0041_result_fresh_5stars.jpg` | Quaaacks YT | 0:41 | result fresh 5stars |
| `Y0140_hair_on_floor.jpg` | Quaaacks YT | 1:40 | hair on floor |
| `Y0830_mirror_view.jpg` | Quaaacks YT | 8:30 | mirror view |
| `Y1000_hurry_too_slow.jpg` | Quaaacks YT | 10:00 | hurry too slow |
| `Y5440_autocut_poof.jpg` | Quaaacks YT | 54:40 | autocut poof |

## Инструменты: машинка+насадки, триммер, бритва, ножницы, губка, краска, продукты, автострижка (`02_tools/`, 36)

| Файл | Видео | Время | Что |
|---|---|---|---|
| `A0018_guard_panel.jpg` | Alex 2026-12-04 | 0:18 | панель насадки LEAVE 3 MM, Q-/+E, BRUSH SIZE Z/C, MIRROR (замок), Undo, BLEND |
| `A0025_clippers_ring.jpg` | Alex 2026-12-04 | 0:25 | машинка: кольцо кисти на поверхности, модель машинки за курсором |
| `A0310_autocut_button.jpg` | Alex 2026-12-04 | 3:10 | AUTO CUT — платный автостриг, бесплатная проба |
| `A0438_scissors_cut5mm.jpg` | Alex 2026-12-04 | 4:38 | ножницы: панель CUT 5 MM |
| `A0518_razor_tooltip.jpg` | Alex 2026-12-04 | 5:18 | бритва: «до кожи, и под подбородком» |
| `A0526_razor_shave_beard.jpg` | Alex 2026-12-04 | 5:26 | бритва сбривает бороду |
| `A0544_trimmer_lines.jpg` | Alex 2026-12-04 | 5:44 | триммер по бороде |
| `A0642_rusty_sponge_card.jpg` | Alex 2026-12-04 | 6:42 | карточка нового инструмента RUSTY SPONGE |
| `A0645_sponge_twists.jpg` | Alex 2026-12-04 | 6:45 | губка: «трёт и скручивает верх» |
| `A0650_razor_on_head.jpg` | Alex 2026-12-04 | 6:50 | бритва по голове |
| `A0700_razor_top_view.jpg` | Alex 2026-12-04 | 7:00 | бритва, вид сверху |
| `A0722_scissors_side.jpg` | Alex 2026-12-04 | 7:22 | ножницы сбоку |
| `A0806_trimmer_fine_line.jpg` | Alex 2026-12-04 | 8:06 | триммер: FINE LINE (F), Shift — прямая линия |
| `A0822_clipper_back_leave15.jpg` | Alex 2026-12-04 | 8:22 | машинка, затылок, LEAVE 1.5 MM |
| `Y0315_trimmer_sharp_edge.jpg` | Quaaacks YT | 3:15 | trimmer sharp edge |
| `Y0345_beard_no_guard.jpg` | Quaaacks YT | 3:45 | beard no guard |
| `Y0412_eyebrow_cut_lineup.jpg` | Quaaacks YT | 4:12 | eyebrow cut lineup |
| `Y0745_sponge_twist.jpg` | Quaaacks YT | 7:45 | sponge twist |
| `Y0900_razor_smooth_head.jpg` | Quaaacks YT | 9:00 | razor smooth head |
| `Y0920_razor_eyebrows_gone.jpg` | Quaaacks YT | 9:20 | razor eyebrows gone |
| `Y1130_product_spray.jpg` | Quaaacks YT | 11:30 | product spray |
| `Y1300_scissors_trim.jpg` | Quaaacks YT | 13:00 | scissors trim |
| `Y1320_razor_top.jpg` | Quaaacks YT | 13:20 | razor top |
| `Y1945_big_brush_sponge.jpg` | Quaaacks YT | 19:45 | big brush sponge |
| `Y2500_design_trimmer.jpg` | Quaaacks YT | 25:00 | design trimmer |
| `Y3000_scissors_top_view.jpg` | Quaaacks YT | 30:00 | scissors top view |
| `Y3640_rub_it_in_product.jpg` | Quaaacks YT | 36:40 | rub it in product |
| `Y3900_hot_towel_press.jpg` | Quaaacks YT | 39:00 | hot towel press |
| `Y4040_mint_dye.jpg` | Quaaacks YT | 40:40 | mint dye |
| `Y4400_press_it_on_towel.jpg` | Quaaacks YT | 44:00 | press it on towel |
| `Y4600_pat_it_on_aftershave.jpg` | Quaaacks YT | 46:00 | pat it on aftershave |
| `Y5000_add_a_product_bar.jpg` | Quaaacks YT | 50:00 | add a product bar |
| `Y7230_razor_clean_head.jpg` | Quaaacks YT | 72:30 | razor clean head |
| `Y7640_design_swag_fineline.jpg` | Quaaacks YT | 76:40 | design swag fineline |
| `Y8300_scissors_top.jpg` | Quaaacks YT | 83:00 | scissors top |
| `Y8400_platinum_dye.jpg` | Quaaacks YT | 84:00 | platinum dye |

## Клиенты: приход, очередь, посадка (`03_clients/arrival_queue/`, 9)

| Файл | Видео | Время | Что |
|---|---|---|---|
| `A0002_client_walks_in.jpg` | Alex 2026-12-04 | 0:02 | клиент сам заходит, Сал знакомит |
| `A0012_rec_before_in_chair.jpg` | Alex 2026-12-04 | 0:12 | клиент в кресле, REC • BEFORE |
| `A0304_queue_my_turn.jpg` | Alex 2026-12-04 | 3:04 | очередь в салоне, «My turn!» |
| `A0308_client2_sits.jpg` | Alex 2026-12-04 | 3:08 | клиент 2 садится |
| `A0412_queue_waiting_bench.jpg` | Alex 2026-12-04 | 4:12 | очередь на скамейке видна во время стрижки |
| `A0510_client3_milo.jpg` | Alex 2026-12-04 | 5:10 | клиент 3 Milo |
| `A0636_client4_tyrone.jpg` | Alex 2026-12-04 | 6:36 | клиент 4 Tyrone |
| `A0756_client5_late_larry.jpg` | Alex 2026-12-04 | 7:56 | клиент 5 Late Larry идёт к креслу |
| `A0800_client5_rec_before.jpg` | Alex 2026-12-04 | 8:00 | Larry — REC BEFORE |

## Клиенты: эмоции лица во время стрижки (`03_clients/emotions/`, 20)

| Файл | Видео | Время | Что |
|---|---|---|---|
| `A0026_grimace_teeth.jpg` | Alex 2026-12-04 | 0:26 | оскал во время стрижки |
| `A0034_teeth_front.jpg` | Alex 2026-12-04 | 0:34 | зубы, напряжение |
| `A0048_smile_done.jpg` | Alex 2026-12-04 | 0:48 | довольная улыбка в конце |
| `A0318_worried_eyes.jpg` | Alex 2026-12-04 | 3:18 | взгляд в сторону, тревога |
| `A0408_eyes_up.jpg` | Alex 2026-12-04 | 4:08 | смотрит вверх |
| `A0418_annoyed_flat.jpg` | Alex 2026-12-04 | 4:18 | недовольный прищур |
| `A0420_teeth_clench.jpg` | Alex 2026-12-04 | 4:20 | стиснутые зубы |
| `A0426_grimace_low_angle.jpg` | Alex 2026-12-04 | 4:26 | оскал снизу |
| `A0518_open_mouth_fear.jpg` | Alex 2026-12-04 | 5:18 | открытый рот, испуг (бритва) |
| `A0524_grimace_razor.jpg` | Alex 2026-12-04 | 5:24 | гримаса под бритвой |
| `A0538_pain_teeth.jpg` | Alex 2026-12-04 | 5:38 | зубы, боль |
| `A0602_angry_brows.jpg` | Alex 2026-12-04 | 6:02 | злые брови |
| `A0644_white_eyes_shock.jpg` | Alex 2026-12-04 | 6:44 | белые глаза — шок |
| `A0712_teeth_beard_gone.jpg` | Alex 2026-12-04 | 7:12 | зубы, борода сбрита |
| `A0718_white_eyes_after.jpg` | Alex 2026-12-04 | 7:18 | белые глаза после бритья |
| `A0730_take_your_time.jpg` | Alex 2026-12-04 | 7:30 | «Take your time!» — нетерпение |
| `A0732_yikes_angry_red.jpg` | Alex 2026-12-04 | 7:32 | YIKES — злой, красный значок |
| `A0848_teeth_shapeup.jpg` | Alex 2026-12-04 | 8:48 | оскал на shape-up |
| `A0850_calm_beard.jpg` | Alex 2026-12-04 | 8:50 | спокойный |
| `Y6800_grimace_taper.jpg` | Quaaacks YT | 68:00 | grimace taper |

## Клиенты: VIP, знаменитости, толпа (`03_clients/vip_celebrity/`, 6)

| Файл | Видео | Время | Что |
|---|---|---|---|
| `Y2404_crowded_call_to_chair.jpg` | Quaaacks YT | 24:04 | crowded call to chair |
| `Y5240_vip_entrance.jpg` | Quaaacks YT | 52:40 | vip entrance |
| `Y5603_vip_gold_chains_queue.jpg` | Quaaacks YT | 56:03 | vip gold chains queue |
| `Y6600_celebrities_on_the_way.jpg` | Quaaacks YT | 66:00 | celebrities on the way |
| `Y6731_celebrity_crowd.jpg` | Quaaacks YT | 67:31 | celebrity crowd |
| `Y8600_empire_boss_crowd.jpg` | Quaaacks YT | 86:00 | empire boss crowd |

## Типы стрижек и карточки заказов (`04_haircut_types/`, 22)

| Файл | Видео | Время | Что |
|---|---|---|---|
| `A0016_buzz_cut_rico.jpg` | Alex 2026-12-04 | 0:16 | Buzz Cut — «number 3 buzz cut» |
| `A0256_index_haircuts.jpg` | Alex 2026-12-04 | 2:56 | INDEX: список стрижек |
| `A0258_index_haircuts_2.jpg` | Alex 2026-12-04 | 2:58 | INDEX: стрижки, медали |
| `A0312_crew_cut_short_beard.jpg` | Alex 2026-12-04 | 3:12 | Crew Cut + Short Beard |
| `A0514_buzz_cut_clean_shave.jpg` | Alex 2026-12-04 | 5:14 | Buzz Cut + Clean Shave |
| `A0640_sponge_twists_clean_shave.jpg` | Alex 2026-12-04 | 6:40 | Sponge Twists + Clean Shave |
| `A0804_shape_up_trimmer.jpg` | Alex 2026-12-04 | 8:04 | Shape-Up — триммером, остальное не трогать |
| `Y0152_crew_cut_hint.jpg` | Quaaacks YT | 1:52 | crew cut hint |
| `Y0515_index_haircuts.jpg` | Quaaacks YT | 5:15 | index haircuts |
| `Y0745_sponge_twist.jpg` | Quaaacks YT | 7:45 | sponge twist |
| `Y1300_scissor_trim_clean_shave.jpg` | Quaaacks YT | 13:00 | scissor trim clean shave |
| `Y2415_blue_hair_order.jpg` | Quaaacks YT | 24:15 | blue hair order |
| `Y2500_low_fade_lineup.jpg` | Quaaacks YT | 25:00 | low fade lineup |
| `Y2520_low_fade_guard19.jpg` | Quaaacks YT | 25:20 | low fade guard19 |
| `Y2920_you_pick_difficulty.jpg` | Quaaacks YT | 29:20 | you pick difficulty |
| `Y5920_buzz_lineup_stubble.jpg` | Quaaacks YT | 59:20 | buzz lineup stubble |
| `Y6800_taper_lineup_shave.jpg` | Quaaacks YT | 68:00 | taper lineup shave |
| `Y7030_low_fade_beard_dye.jpg` | Quaaacks YT | 70:30 | low fade beard dye |
| `Y7230_clean_head_shave.jpg` | Quaaacks YT | 72:30 | clean head shave |
| `Y7640_design_swag.jpg` | Quaaacks YT | 76:40 | design swag |
| `Y8300_scissor_trim.jpg` | Quaaacks YT | 83:00 | scissor trim |
| `Y8400_platinum_dye.jpg` | Quaaacks YT | 84:00 | platinum dye |

## Оценка: FRESH/DECENT/ROUGH/YIKES, звёзды, причины, оплата, чаевые (`05_result_rating/`, 22)

| Файл | Видео | Время | Что |
|---|---|---|---|
| `A0054_fresh_5stars.jpg` | Alex 2026-12-04 | 0:54 | FRESH ★5 |
| `A0446_stars_counting.jpg` | Alex 2026-12-04 | 4:46 | звёзды считаются |
| `A0449_decent_reasons.jpg` | Alex 2026-12-04 | 4:49 | DECENT ★3 + причины и множители |
| `A0450_decent_rec_after.jpg` | Alex 2026-12-04 | 4:50 | DECENT — REC AFTER |
| `A0612_stars_5_pop.jpg` | Alex 2026-12-04 | 6:12 | ★5 выпрыгивают |
| `A0614_fresh_rec_after.jpg` | Alex 2026-12-04 | 6:14 | FRESH, Paid $94 + tip |
| `A0732_yikes_angry.jpg` | Alex 2026-12-04 | 7:32 | YIKES — злой клиент, деньги летят |
| `A0734_yikes_card.jpg` | Alex 2026-12-04 | 7:34 | YIKES, причины |
| `A0856_stars_empty.jpg` | Alex 2026-12-04 | 8:56 | пустые звёзды перед оценкой |
| `A0858_rough_59.jpg` | Alex 2026-12-04 | 8:58 | ROUGH +$59 |
| `A0900_rough_reasons.jpg` | Alex 2026-12-04 | 9:00 | ROUGH — причины |
| `Y0041_result_fresh_5stars.jpg` | Quaaacks YT | 0:41 | result fresh 5stars |
| `Y0230_result_decent_3stars.jpg` | Quaaacks YT | 2:30 | result decent 3stars |
| `Y0445_result_clean_4stars.jpg` | Quaaacks YT | 4:45 | result clean 4stars |
| `Y0848_result_5stars_1000.jpg` | Quaaacks YT | 8:48 | result 5stars 1000 |
| `Y2548_result_1star.jpg` | Quaaacks YT | 25:48 | result 1star |
| `Y3120_fresh_big_tip.jpg` | Quaaacks YT | 31:20 | fresh big tip |
| `Y5900_decent_100b_tip.jpg` | Quaaacks YT | 59:00 | decent 100b tip |
| `Y6840_result_rough.jpg` | Quaaacks YT | 68:40 | result rough |
| `Y7400_result_fresh_celebrity.jpg` | Quaaacks YT | 74:00 | result fresh celebrity |
| `Y8630_decent_shape_me_up.jpg` | Quaaacks YT | 86:30 | decent shape me up |
| `Y9040_final_fresh.jpg` | Quaaacks YT | 90:40 | final fresh |

## Видео «до/после», POST IT, колесо просмотров (у нас — стена портфолио) (`06_social_video/`, 16)

| Файл | Видео | Время | Что |
|---|---|---|---|
| `A0058_your_video_editing.jpg` | Alex 2026-12-04 | 0:58 | монтаж видео «до/после» |
| `A0100_before_post_it.jpg` | Alex 2026-12-04 | 1:00 | BEFORE + POST IT |
| `A0104_before_caption.jpg` | Alex 2026-12-04 | 1:04 | подпись к «до» |
| `A0106_after_card.jpg` | Alex 2026-12-04 | 1:06 | AFTER |
| `A0108_posted_views.jpg` | Alex 2026-12-04 | 1:08 | POSTED: просмотры, лайки |
| `A0112_viral_more_customers.jpg` | Alex 2026-12-04 | 1:12 | VIRAL — больше клиентов на 20 минут |
| `A0454_spin_wheel.jpg` | Alex 2026-12-04 | 4:54 | колесо просмотров |
| `A0500_speedrun_before.jpg` | Alex 2026-12-04 | 5:00 | HAIRCUT SPEEDRUN — время |
| `A0504_posted_personal_best.jpg` | Alex 2026-12-04 | 5:04 | личный рекорд |
| `A0618_wheel_2x_cash.jpg` | Alex 2026-12-04 | 6:18 | колесо + 2X CASH |
| `A0622_wheel_x13_views.jpg` | Alex 2026-12-04 | 6:22 | колесо x1.3 просмотров |
| `Y0049_video_post_it.jpg` | Quaaacks YT | 0:49 | video post it |
| `Y0057_first_post_viral.jpg` | Quaaacks YT | 0:57 | first post viral |
| `Y0245_video_wheel.jpg` | Quaaacks YT | 2:45 | video wheel |
| `Y0500_gift_ready_post.jpg` | Quaaacks YT | 5:00 | gift ready post |
| `Y6930_spin_wheel_video.jpg` | Quaaacks YT | 69:30 | spin wheel video |

## HUD, наставник, подсказки, клавиши, ранги, квесты (`07_hud_tutorial/`, 17)

| Файл | Видео | Время | Что |
|---|---|---|---|
| `A0000_sal_intro_bubble.jpg` | Alex 2026-12-04 | 0:00 | Сал: «это твой барбершоп» |
| `A0008_press_e_call.jpg` | Alex 2026-12-04 | 0:08 | «нажми E, чтобы позвать» |
| `A0010_hud_left_buttons.jpg` | Alex 2026-12-04 | 0:10 | HUD: левая колонка кнопок, $0, рейтинг |
| `A0116_money_gift_500.jpg` | Alex 2026-12-04 | 1:16 | «вот тебе деньги» +$500 |
| `A0118_click_build_hint.jpg` | Alex 2026-12-04 | 1:18 | «нажми BUILD» |
| `A0302_call_to_chair.jpg` | Alex 2026-12-04 | 3:02 | кнопка Call to chair над клиентом |
| `A0416_hotkeys_row.jpg` | Alex 2026-12-04 | 4:16 | строка клавиш |
| `A0624_rank_up_rookie.jpg` | Alex 2026-12-04 | 6:24 | RANK UP: Rookie Barber |
| `A0754_quest_use_product.jpg` | Alex 2026-12-04 | 7:54 | квест сверху: use a finishing product |
| `A0904_next_goal.jpg` | Alex 2026-12-04 | 9:04 | следующая цель |
| `Y0001_sal_intro.jpg` | Quaaacks YT | 0:01 | sal intro |
| `Y0021_sal_press_q_guard3.jpg` | Quaaacks YT | 0:21 | sal press q guard3 |
| `Y0103_sal_click_build.jpg` | Quaaacks YT | 1:03 | sal click build |
| `Y2153_quests_menu.jpg` | Quaaacks YT | 21:53 | quests menu |
| `Y2810_on_fire_rank_hud.jpg` | Quaaacks YT | 28:10 | on fire rank hud |
| `Y3720_on_fire_rank.jpg` | Quaaacks YT | 37:20 | on fire rank |
| `Y5800_head_barber_rank.jpg` | Quaaacks YT | 58:00 | head barber rank |

## Магазин инструментов и продуктов (`08_shop_tools/`, 12)

| Файл | Видео | Время | Что |
|---|---|---|---|
| `A0150_tool_shop_clippers.jpg` | Alex 2026-12-04 | 1:50 | TOOL SHOP: машинки |
| `A0152_tool_shop_trimmer.jpg` | Alex 2026-12-04 | 1:52 | TOOL SHOP: триммеры |
| `A0154_tool_shop_razor.jpg` | Alex 2026-12-04 | 1:54 | TOOL SHOP: бритвы |
| `A0156_tool_shop_sponge.jpg` | Alex 2026-12-04 | 1:56 | TOOL SHOP: губки |
| `A0158_tool_shop_products.jpg` | Alex 2026-12-04 | 1:58 | TOOL SHOP: продукты |
| `A0202_robux_shop.jpg` | Alex 2026-12-04 | 2:02 | магазин за донат |
| `A0742_tool_shop_trimmer_equip.jpg` | Alex 2026-12-04 | 7:42 | триммеры: EQUIP |
| `A0744_tool_shop_trimmer_2.jpg` | Alex 2026-12-04 | 7:44 | триммеры 2 |
| `A0910_products_list.jpg` | Alex 2026-12-04 | 9:10 | продукты |
| `Y0530_tool_shop.jpg` | Quaaacks YT | 5:30 | tool shop |
| `Y0600_build_menu_products.jpg` | Quaaacks YT | 6:00 | build menu products |
| `Y1530_starter_pack_offer.jpg` | Quaaacks YT | 15:30 | starter pack offer |

## Стройка, декор, покраска, skill tree, уровни салона (`09_build_decor/`, 25)

| Файл | Видео | Время | Что |
|---|---|---|---|
| `A0124_build_roof.jpg` | Alex 2026-12-04 | 1:24 | стройка: вид на крышу |
| `A0126_exterior_sign.jpg` | Alex 2026-12-04 | 1:26 | фасад с вывеской |
| `A0128_built_sign.jpg` | Alex 2026-12-04 | 1:28 | BUILT! вывеска |
| `A0206_build_your_shop.jpg` | Alex 2026-12-04 | 2:06 | BUILD YOUR SHOP: Level 1 Corner Shop |
| `A0210_potted_plants_built.jpg` | Alex 2026-12-04 | 2:10 | растения BUILT +10% cash |
| `A0214_build_menu_awnings.jpg` | Alex 2026-12-04 | 2:14 | меню: навесы |
| `A0218_exterior_built.jpg` | Alex 2026-12-04 | 2:18 | фасад BUILT |
| `A0224_skill_tree.jpg` | Alex 2026-12-04 | 2:24 | SKILL TREE |
| `A0226_paint_shop.jpg` | Alex 2026-12-04 | 2:26 | PAINT YOUR SHOP |
| `A0232_paint_red.jpg` | Alex 2026-12-04 | 2:32 | покраска фасада |
| `A0244_paint_interior.jpg` | Alex 2026-12-04 | 2:44 | покраска интерьера |
| `A0628_exterior_street.jpg` | Alex 2026-12-04 | 6:28 | улица и фасад |
| `Y0103_sal_click_build.jpg` | Quaaacks YT | 1:03 | sal click build |
| `Y0113_build_level1_sign80.jpg` | Quaaacks YT | 1:13 | build level1 sign80 |
| `Y0706_level_complete_x3.jpg` | Quaaacks YT | 7:06 | level complete x3 |
| `Y0715_skill_tree.jpg` | Quaaacks YT | 7:15 | skill tree |
| `Y1430_shop_exterior.jpg` | Quaaacks YT | 14:30 | shop exterior |
| `Y2115_your_chair_upgrade.jpg` | Quaaacks YT | 21:15 | your chair upgrade |
| `Y2200_back_room_build.jpg` | Quaaacks YT | 22:00 | back room build |
| `Y3030_vip_lounge_build.jpg` | Quaaacks YT | 30:30 | vip lounge build |
| `Y4130_street_patio_build.jpg` | Quaaacks YT | 41:30 | street patio build |
| `Y4320_skill_tree_mid.jpg` | Quaaacks YT | 43:20 | skill tree mid |
| `Y5520_level_complete_red_carpet.jpg` | Quaaacks YT | 55:20 | level complete red carpet |
| `Y8120_sky_salon.jpg` | Quaaacks YT | 81:20 | sky salon |
| `Y8600_full_shop_empire_boss.jpg` | Quaaacks YT | 86:00 | full shop empire boss |

## Найм барберов, уборка волос (`10_staff_cleaning/`, 13)

| Файл | Видео | Время | Что |
|---|---|---|---|
| `A0114_sweeping_broom.jpg` | Alex 2026-12-04 | 1:14 | уборка метлой |
| `A0120_staff_menu.jpg` | Alex 2026-12-04 | 1:20 | YOUR STAFF |
| `A0140_sweeping_hint.jpg` | Alex 2026-12-04 | 1:40 | «Sweeping — walk over the hair» |
| `A0144_spotless.jpg` | Alex 2026-12-04 | 1:44 | «Spotless!» |
| `A0252_staff_hire_250.jpg` | Alex 2026-12-04 | 2:52 | найм $250 |
| `A0748_staff_hire.jpg` | Alex 2026-12-04 | 7:48 | найм |
| `A0750_staff_joined.jpg` | Alex 2026-12-04 | 7:50 | Bosa joined — trait |
| `A0752_build_bigger.jpg` | Alex 2026-12-04 | 7:52 | нет места — build bigger |
| `A0754_barber_working.jpg` | Alex 2026-12-04 | 7:54 | нанятый барбер работает |
| `Y0125_hire_barber_250.jpg` | Quaaacks YT | 1:25 | hire barber 250 |
| `Y0140_hair_on_floor.jpg` | Quaaacks YT | 1:40 | hair on floor |
| `Y1215_staff_menu.jpg` | Quaaacks YT | 12:15 | staff menu |
| `Y1445_sweepers_tab.jpg` | Quaaacks YT | 14:45 | sweepers tab |

## Ежедневные/игровые награды, донат, автострижка (`11_rewards_monetization/`, 8)

| Файл | Видео | Время | Что |
|---|---|---|---|
| `A0202_robux_shop.jpg` | Alex 2026-12-04 | 2:02 | донат-магазин |
| `A0248_daily_rewards.jpg` | Alex 2026-12-04 | 2:48 | DAILY REWARDS 7 дней |
| `A0310_autocut_free_try.jpg` | Alex 2026-12-04 | 3:10 | AUTO CUT FREE TRY |
| `A0914_playtime_rewards.jpg` | Alex 2026-12-04 | 9:14 | PLAYTIME REWARDS |
| `Y1530_starter_pack_offer.jpg` | Quaaacks YT | 15:30 | starter pack offer |
| `Y1745_clipper_dash_arcade.jpg` | Quaaacks YT | 17:45 | clipper dash arcade |
| `Y2153_quests_menu.jpg` | Quaaacks YT | 21:53 | quests menu |
| `Y2345_spin_wheel.jpg` | Quaaacks YT | 23:45 | spin wheel |

## Салон и улица: общие планы (`12_salon_location/`, 15)

| Файл | Видео | Время | Что |
|---|---|---|---|
| `A0002_salon_entrance.jpg` | Alex 2026-12-04 | 0:02 | вход, витрина |
| `A0116_salon_wide_hair_floor.jpg` | Alex 2026-12-04 | 1:16 | общий план, волосы на полу |
| `A0204_salon_top.jpg` | Alex 2026-12-04 | 2:04 | салон сверху |
| `A0212_salon_plants.jpg` | Alex 2026-12-04 | 2:12 | салон с растениями |
| `A0304_salon_queue.jpg` | Alex 2026-12-04 | 3:04 | салон с очередью |
| `A0628_exterior.jpg` | Alex 2026-12-04 | 6:28 | фасад и улица |
| `A0754_salon_2_chairs.jpg` | Alex 2026-12-04 | 7:54 | 2 кресла |
| `A0916_salon_late.jpg` | Alex 2026-12-04 | 9:16 | салон позже |
| `Y0001_sal_intro.jpg` | Quaaacks YT | 0:01 | sal intro |
| `Y1430_shop_exterior.jpg` | Quaaacks YT | 14:30 | shop exterior |
| `Y2200_back_room_build.jpg` | Quaaacks YT | 22:00 | back room build |
| `Y2404_crowded_salon.jpg` | Quaaacks YT | 24:04 | crowded salon |
| `Y2810_salon_on_fire.jpg` | Quaaacks YT | 28:10 | salon on fire |
| `Y8120_sky_salon.jpg` | Quaaacks YT | 81:20 | sky salon |
| `Y8600_full_shop_empire_boss.jpg` | Quaaacks YT | 86:00 | full shop empire boss |
