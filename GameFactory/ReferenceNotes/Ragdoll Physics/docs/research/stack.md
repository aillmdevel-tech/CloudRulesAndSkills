# Стек: физика рэгдоллов, рендер, Android

Дата исследования: **2026-11-13**. Версии взяты из npm registry, размеры измерены по tarball (gzip -9). Утверждения без ссылки помечены «[практика]» (общий опыт, не проверено в этом исследовании).

## 1. Rapier 3D (JS)

**Версия:** `@dimforge/rapier3d*` **0.21.0** от 2026-09-25, внутри Rapier 0.36. Репозиторий `dimforge/rapier.js` архивирован 12.07.2026, биндинги переехали в `dimforge/rapier/bindings/typescript`.
Источники: https://raw.githubusercontent.com/dimforge/rapier/master/bindings/typescript/CHANGELOG.md, https://github.com/dimforge/rapier/blob/master/CHANGELOG.md, https://rapier.rs/docs/user_guides/javascript/joints

**Варианты пакета** (README пакета):
- `rapier3d` основной. Детерминирован только локально, на одной машине.
- `-simd` требует wasm simd128.
- `-deterministic` медленнее, но даёт кроссплатформенный детерминизм.
- `-compat` встраивает wasm в JS через base64: проще с бандлером, но файл больше.

**Размер (измерено):** `rapier_wasm3d_bg.wasm` весит 3.08 МБ, после gzip ≈1.17 МБ. SIMD-вариант 3.29 МБ, после gzip ≈1.15 МБ. JS-обвязка ≈0.1 МБ gzip. В 0.21 добавились мягкие тела (FEM включён в npm-сборки), поэтому wasm вырос.

**Джоинты (JS API, по d.ts 0.21):**
- fixed, spherical, revolute (+revoluteWithAxes), prismatic, rope, spring, **generic** (6-DoF с маской заблокированных осей). Все impulse-джоинты.
- Есть **multibody-джоинты** (`world.createMultibodyJoint`): шарниры в редуцированных координатах, не «растягиваются» при сильных импульсах [практика].
- **Лимиты:** у revolute и prismatic есть `setLimits(min,max)`. У spherical в высокоуровневом классе метода лимитов нет. В raw-API есть per-axis `jointSetLimits(handle, JointAxis.AngX|AngY|AngZ, min, max)`. Значит, лимиты задаются **по осям (box-лимиты), а не конусом swing-twist**, как в Jolt или PhysX.
- **Моторы:** PD-модель (`configureMotorPosition(target, stiffness, damping)`, `configureMotorVelocity`, `configureMotor`, `setMotorMaxForce`, `configureMotorModel`). Моторы spherical-джоинта появились в 0.20 и задаются по осям (`JointAxis`).
- `joint.setContactsEnabled(false)` отключает коллизии между соединёнными телами.

**Солвер, CCD, сон:**
- `world.numSolverIterations`, `numInternalPgsIterations`.
- **Новое в 0.21:** `RigidBody.setAdditionalPgsIterations()` даёт дополнительные итерации только острову конкретного тела. Идеально для рэгдоллов.
- `setAdditionalSolverIterations`, `IntegrationParameters.contact_natural_frequency` и `contact_erp`, `lengthUnit`.
- CCD: `RigidBodyDesc.setCcdEnabled` (жёсткий) и `setSoftCcdPrediction` (мягкий, предиктивный), `maxCcdSubsteps`. С 0.20 (Rapier 0.35) CCD по свипу **включён по умолчанию против статических коллайдеров**.
- Сон переписан в 0.20 (persistent islands), `minIslandSize` удалён, часть дефолтов контактов и сна изменилась.
- Collision и solver groups (`setCollisionGroups`, `setSolverGroups`), `setActiveCollisionTypes`, dominance groups, `Collider.setContactSkin`.
- Профайлер `world.profilerEnabled` + `timing*` (с 0.18).

**Ломающие изменения в каждом минорном релизе** (0.19, 0.20, 0.21: сигнатуры `step`, `remove`, пути `-compat` в `dist/`). Версию фиксировать точно.

**Производительность рэгдоллов в браузере:** официальных цифр нет. Единственное сравнение ([godot.rapier.rs/blog/v0-35-0](https://godot.rapier.rs/blog/v0-35-0)) нативное, его сделал сам автор Rapier, так что оно пристрастно. Нужен собственный бенчмарк (раздел 8).

**Советы по стабильности рэгдолла** [практика + API выше]:
- Соотношение масс соседних сегментов не больше 1:10, лучше 1:3. Плотность у сегментов одинаковая, торс тяжелее конечностей. Конечности из капсул, торс из капсулы или кубоида.
- Коллизии соседей выключать через `setContactsEnabled(false)` или collision groups (свой бит на каждого рэгдолла).
- Фиксированный шаг 1/60 с аккумулятором и не больше 2–3 шагов за кадр. Это заодно закрывает требование CrazyGames про 144/165 Гц.
- Итерации солвера 4–8 глобально. Для рэгдоллов `setAdditionalPgsIterations(2–4)`.
- Угловое демпфирование 0.5–2 против «дрожи». Ограничивать максимальную угловую скорость вручную после взрывов.
- Пули и быстрые снаряды: CCD или рейкаст, а не физическое тело. Сегменты рэгдолла: soft-CCD с небольшим prediction.
- Лимиты суставов заданы всегда. Колени и локти через revolute с лимитом, плечи и бёдра через spherical + per-axis лимиты (или generic).
- Взрыв: импульс с затуханием по расстоянию и ограничением по максимуму на сегмент, иначе джоинты разносит.
- При «растяжении» под нагрузкой попробовать multibody-джоинты или снизить импульсы. Тела рэгдолла должны быть awake одновременно.

## 2. Альтернативы физики

| Движок | Версия / свежесть | Рэгдолл | Размер (gzip) | Мобильная перф. | Замечания |
|---|---|---|---|---|---|
| **Rapier** | 0.21.0, 09.2026, активен | Ручная сборка, box-лимиты, PD-моторы, multibody | wasm ≈1.17 МБ | Хорошая, однопоток [практика] | Удобный TS API, частые breaking changes |
| **Jolt** (`jolt-physics`) | 1.1.1, 23.10.2026, активен | **Встроенный**: `RagdollSettings`, `Skeleton`, `SkeletonPose`, `SwingTwist` (конус + твист), `DriveToPoseUsingMotors`/`Kinematics`, приоритеты констрейнтов | wasm ≈0.75 МБ + JS ≈0.14 МБ; `wasm-compat` ≈0.91 МБ | Очень хорошая (движок Horizon Forbidden West) [практика] | API через Emscripten/WebIDL: ручной `destroy()`, утечки памяти. Многопоточной сборке нужен SharedArrayBuffer (COOP/COEP), в iframe порталов обычно недоступен, так что только однопоток |
| **PhysX** (`physx-js-webidl`) | 2.9.1, 10.2026 | Articulations (лучшие рэгдоллы), D6 с конусами | ~10 МБ unpacked, wasm тяжелее | Средняя | Сложный API, мало веб-примеров |
| **ammo.js** (Bullet) | npm 0.0.10 (2016), репо почти стоит | ConeTwist, Generic6Dof | ~1+ МБ | Средняя | Устарел, утечки памяти, неудобно |
| **cannon-es** | 0.20.0 (08.2022), не развивается | ConeTwist нестабилен | ~0.1 МБ JS | Слабая на многих телах | Только для прототипа |

Источники: npm registry, https://github.com/jrouwe/JoltPhysics.js/releases (в 1.0.0 добавлен `RagdollSettings::CalculateConstraintPriorities`, в 0.36.0 драйв hinge-моторов в `DriveToPoseUsingMotors`), d.ts пакета jolt-physics 1.1.1, https://developer.playcanvas.com/user-manual/physics/ammo-alternatives/

**Итог по физике:** **Jolt даёт лучшие готовые инструменты для рэгдоллов** (swing-twist-лимиты, позы, моторы к позе) и меньший wasm. **У Rapier удобнее JS/TS-эргономика**, нет ручного управления памятью, а ваш стек уже задан. Разница в качестве рэгдолла заметна в основном в плечах и бёдрах (конусные лимиты против box-лимитов) и в активных рэгдоллах.

## 3. Three.js r187 и рендер

- **three 0.187.0** вышел 30.10.2026 ([releases](https://github.com/mrdoob/three.js/releases)). В r187: параллельная компиляция пайплайнов WebGPU в `compileAsync()`, фиксы `BatchedMesh` (сортировка, утечка) и `InstancedMesh`. В r185 появились полная поддержка InstancedMesh в render bundles и WebXR на WebGPU. В r186 удалён `PCFSoftShadowMap` (теперь предупреждение), убран устаревший код.
- **WebGPURenderer** с TSL активно развивается и имеет WebGL2-fallback. Но **`postprocessing` 6.39.6 (peer three <0.188) и N8AO 2.0.2 (peer postprocessing ≥6.30) работают только с WebGLRenderer.** Решение: **WebGLRenderer** для портальных сборок.
- `three.quarks` 0.17.1 (peer three ≥0.182) подходит для искр, дыма, щепок и мультяшных брызг. Батчит эмиттеры.
- **Сегментные манекены** (каждая часть отдельный жёсткий меш, без скиннинга): одна часть = один `InstancedMesh` на все рэгдоллы сцены, и 50 манекенов дают около 10–15 draw calls. Альтернатива: `BatchedMesh` для разных форм [практика].
- **Декали:** `DecalGeometry` (addons) строит геометрию на CPU под каждую декаль, а на скиннинговом меше декаль не двигается вместе с ним. Для сегментных манекенов декаль можно сделать дочерней к сегменту. Пул на 64–128 декалей с FIFO-удалением. Для пола и стен дешевле instanced-квады с атласом [практика].
- **Мобильная производительность** [практика]: DPR ≤1.5 (на слабых 1). Один направленный свет с картой теней 1024 или блоб-тени. N8AO выключать или включать в half-res только на десктопе. Draw calls <150. KTX2 + meshopt/Draco. Пулы объектов вместо создания и удаления. `renderer.info` для контроля. Пауза при `visibilitychange`.

## 4. Android

- **Capacitor 8.6.2** (12.11.2026). Требования 8.x: minSdk 24, compile и target SDK 36, Node 22+, Android Studio Otter 2025.2.1+, AGP 8.13. Источник: https://capacitorjs.com/docs/updating/8-0, https://capacitorjs.com/docs/android
- Google Play с 31.08.2026 требует target API 36, Capacitor 8 этому соответствует (https://developer.android.com/google/play/requirements/target-sdk).
- WebView на Android 10+ это обновляемый Android System WebView (Chromium), поэтому WebGL2 и WASM (включая SIMD) доступны как в Chrome. Производительность близка к мобильному Chrome, но на слабых устройствах нестабильна [практика].
- **Реклама:** `@capacitor-community/admob` 8.3.0 (29.10.2026), нативный AdMob (interstitial, rewarded, banner). Нужен UMP-consent для EEA.
- **Покупки:** нативный плагин Play Billing (например, `cordova-plugin-purchase` / RevenueCat) [практика, не проверено].
- **Размер:** обёртка Capacitor добавляет несколько МБ, плюс веб-ассеты. AAB с бандлом 20–50 МБ укладывается в лимиты Play (лимиты не перепроверялись).
- **TWA** (Bubblewrap) [практика]: крошечный APK, но игра хостится на своём домене (нужен Digital Asset Links) и запускается через установленный Chrome. Нативный AdMob недоступен, только веб-реклама. Billing через Digital Goods API. Офлайн только через service worker. Для игры с AdMob **Capacitor предпочтительнее**.

## 5. Unity 6 / Godot 4 / PlayCanvas

- **Unity 6 Web:**
  - Unity 6.6 (09.2026) вывел WebGPU в production, но по умолчанию остаётся WebGL2 (вторичные источники: alternativeto.net, cinevva).
  - Пустой URP-билд по форумам 3–11 МБ. Память в браузере ~200 МБ и больше.
  - Рэгдолл-тулинг лучший: Ragdoll Wizard, ConfigurableJoint, PhysX articulations.
  - Минусы для порталов: долгая загрузка, **CrazyGames по умолчанию отключает Unity-игры на iOS** из-за падений по памяти (docs.crazygames.com/requirements/technical). Трудно уложиться в 20 МБ для мобильной главной. Смена всего стека с TS.
- **Godot 4:**
  - Однопоточный web-экспорт есть с 4.3. Многопоточный требует SharedArrayBuffer и COOP/COEP, на порталах это проблема.
  - Есть жалобы на звук в однопоточном режиме.
  - Рэгдоллы через PhysicalBone3D, Jolt встроен как опция [практика].
  - C#-экспорт в веб исторически не поддерживался [практика, перепроверить].
  - Wasm-шаблон тяжёлый. Это третий вариант.
- **PlayCanvas:** редактор в облаке и хороший мобильный WebGL/WebGPU, но физика по умолчанию на ammo.js, а Jolt и Rapier подключаются вручную. Готового рэгдолла нет. Смысл есть только при работе в их редакторе. По правилам Alex PlayCanvas-скиллы выключены.

## 6. Активный рэгдолл (Rapier / Jolt)

Техники [практика]:
1. **PD к целевой позе:**
   - Для каждого сустава считается ошибка ориентации `q_err = q_target * inverse(q_current)`. Из неё получают ось и угол, затем `τ = kp·axis·angle − kd·ω_rel`. Момент прикладывается парой (к ребёнку +τ, к родителю −τ) через `applyTorqueImpulse`. Работает в любом движке и обходит box-лимиты Rapier.
   - Встроенные варианты: в Rapier per-axis `configureMotorPosition` (spherical) и revolute-моторы, в Jolt `Ragdoll.DriveToPoseUsingMotors(pose)` с моторами SwingTwist.
2. **Баланс:**
   - Корректирующий момент держит торс и таз вертикально («invisible hand»): ограниченный по силе, только пока ступни на земле.
   - Проекция центра масс на опору. Поддерживающая сила на таз, гасится при сильном ударе.
3. **Состояния:** Active → Hit (kp падает до 0–20 %) → Ragdoll (моторы выключены) → GetUp (kp плавно растёт, поза из анимации вставания, выбор лицом вверх или вниз).
4. **Анимационный драйв:** целевые позы берутся из анимационного скелета Three.js (AnimationMixer), а физика тянется к ним. В Jolt есть `Skeleton`, `SkeletonPose.Sample` и `DriveToPoseUsingKinematics`.
5. **Что реально:** «пьяный» стояк, шатание, падение и вставание выполнимы в обоих движках. Устойчивая ходьба на моторах сложна, нужна большая настройка. Для песочницы достаточно стояния, реакции на удары и вставания.

## 7. Рекомендация

**TypeScript + Vite + Three.js r187 (WebGLRenderer) + `postprocessing` 6.39 + N8AO (только десктоп) + three.quarks + Rapier 3D 0.21.0 (точная версия) + Blender 5.2 → GLB. Android: Capacitor 8 + AdMob.**

Почему:
- Совпадает с `THREEJS_STACK.md` и с выбором Alex.
- Удобный TS API без ручного `destroy()`. Вес физики ≈1.2 МБ gzip, начальная загрузка ≤20 МБ достижима.
- Однопоток подходит для iframe порталов. Фиксированный шаг закрывает требование CrazyGames.
- Multibody-джоинты и per-island итерации полезны для стабильности.
- Сегментные манекены дают дешёвый инстансинг и простые декали. Capacitor соответствует требованию API 36.

Риски и как их снять:
- **Нет конусных swing-twist-лимитов в Rapier:** использовать per-axis лимиты через raw API или generic-джоинт, подобрать оси в bind-позе. Если плечи выглядят плохо, это повод уйти на Jolt.
- **Ломающие изменения Rapier:** вся физика за интерфейсом `PhysicsAdapter` (bodies, joints, motors, raycast, impulse). Тогда Jolt можно подключить без переписывания игры.
- **Производительность на слабых Android неизвестна:** **спайк на 1 день до вертикального среза**. Одна сцена (20 и 50 рэгдоллов по ~11 тел, взрыв, коллизии с кучей ящиков) на Rapier и Jolt. Мерить время шага на среднем Android-телефоне и в Chrome на десктопе. Критерий: ≤4 мс на шаг при 20 рэгдоллах на мобильном.
- **postprocessing и N8AO привязаны к WebGLRenderer:** WebGPU не планировать до перехода этих библиотек.
- **Утечки при спавне и удалении:** пулы тел и мешей, лимит активных рэгдоллов (например, 30) с удалением самых старых.

## 8. Источники (доступ 2026-11-13)
- npm registry: @dimforge/rapier3d 0.21.0, jolt-physics 1.1.1, three 0.187.0, @capacitor/core 8.6.2, @capacitor-community/admob 8.3.0, postprocessing 6.39.6, n8ao 2.0.2, three.quarks 0.17.1, physx-js-webidl 2.9.1, cannon-es 0.20.0, ammo.js 0.0.10
- https://github.com/dimforge/rapier (CHANGELOG, bindings/typescript/CHANGELOG.md), https://rapier.rs/docs/user_guides/javascript/joints
- https://github.com/jrouwe/JoltPhysics.js/releases
- https://github.com/mrdoob/three.js/releases
- https://capacitorjs.com/docs/android, https://capacitorjs.com/docs/updating/8-0, https://developer.android.com/google/play/requirements/target-sdk
- https://docs.crazygames.com/requirements/technical/ (Unity/iOS)
- https://godot.rapier.rs/blog/v0-35-0 (нативный бенчмарк, пристрастный)
