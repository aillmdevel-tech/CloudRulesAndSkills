# Viewmodel v2 — first-person arms + weapons (V5)

Source: `tools/blender/build_viewmodel_v2.py` (+ `tools/blender/viewmodel_v2_post.py` for Pillow post-processing).
Rebuild: `/opt/homebrew/bin/blender -b -P tools/blender/build_viewmodel_v2.py -- "$PWD"` (about 40 s; flags `--no-render`, `--no-preview`, `--no-icons`, `--closeups`).

- `public/models/viewmodel_v2.glb` — about 470 KB, **13 898 triangles** (limit 25k), 15 materials, 2 embedded JPEG wood textures (256×512, generated procedurally by the script).
- Icons: `public/assets/icons/{pistol,shotgun,bat,fists,grab}.webp`, 256×256, transparent background. One ortho camera and one key/fill/rim light rig, AgX. PNGs are in `tools/out/viewmodel_v2/icons/`.
- Previews (committed): `docs/spec/visual/viewmodel_v2/preview.jpg` (6 poses), `pose_*.jpg`, `icons_sheet.png`, `poses.json`.

Units are metres and radians. Axes are Three.js: forward = −Z, up = +Y, right = +X. All rigid nodes. No skinning. Every node rests at identity rotation (except the thumb and the magazine, see below), so the GLB's local transforms are exactly the ones listed here.

## Node tree

```
vm_arm_S            origin = shoulder; sleeve along −Z, 0.30 long (r ≈ 5.5 cm)      [S = L | R]
└ vm_forearm_S      pos (0,0,−0.30) = elbow; sleeve 0.27 + knit cuff (vm_cuff) at the end
  └ vm_hand_S       pos (0,0,−0.27) = wrist; glove palm, fingers along −Z, palm faces −Y (down), back +Y
    ├ vm_f1a_S … vm_f4a_S   origin = knuckle (MCP); f1 index … f4 little
    │ └ vm_fNb_S            origin = PIP joint (middle + distal phalanx in one piece)
    └ vm_thumb_S            origin = thumb base (CMC); REST rotation non-zero (see below)
      └ vm_thumbb_S         pos (0,0,−0.046)
w_pistol            origin = grip point (centre of the grip, mid-finger height); barrel −Z
  pistol_slide (mesh)   pos (0, 0.058, 0.045) — bore axis, rear of slide. Recoil = +Z (≈0.03)
  pistol_mag (mesh)     pos (0, 0.033, −0.012), rot (−0.349, 0, 0) — tilted with the 20° grip; drop = local −Y
  pistol_trigger (mesh) pos (0, 0.020, −0.031) = pivot; pull = rot X ≈ +0.3
  pistol_muzzle  (0, 0.058, −0.144)    pistol_eject (0.013, 0.068, −0.020) — throw casings to +X/+Y
  pistol_hand_R  wrist target for the right hand (pos + orientation of vm_hand_R in weapon space)
  pistol_offhand wrist target for the left hand (two-handed grip)
w_shotgun           origin = grip point on the stock wrist; barrel −Z, bore y = 0.040
  shotgun_stock (mesh, walnut + rubber butt pad)
  shotgun_pump (mesh)   pos (0, 0.012, −0.425); pump stroke = +Z ≈ 0.09
    shotgun_offhand     left-hand wrist target — a child of the pump, so the hand follows the stroke
  shotgun_trigger (mesh) pos (0, −0.001, −0.056)
  shotgun_muzzle (0, 0.040, −0.671)  shotgun_eject (0.017, 0.045, −0.115)  shotgun_shell_port (0, −0.001, −0.160)
  shotgun_hand_R
w_shell             12 ga, 70 mm, axis Z, brass head at +Z, origin at the centre
w_casing_9mm        19.15 mm, axis Z, base at +Z, origin at the centre
w_bat               origin = grip 10 cm from the knob; bat along +Y (knob y = −0.10, tip y = +0.74)
  bat_hand_R, bat_offhand
```

**Names:** the child nodes have a weapon prefix (`pistol_muzzle`, `shotgun_muzzle` …), not a bare `muzzle`. Blender needs unique names, and Three's GLTFLoader would rename duplicates to `muzzle_1` anyway. Each prefixed child also has `userData.role` = `muzzle | eject | slide | mag | trigger | pump | stock | shell_port | hand_R | offhand`, so `weapon.getObjectsByProperty('role', 'muzzle')` works too.

## Sizes

| Item | Real size |
|---|---|
| Upper arm / forearm | 0.30 / 0.27 (sleeve Ø ≈ 11 → 9 cm, cuff Ø 8.8 cm) |
| Glove | palm 8.7 cm wide (knuckles), wrist → middle fingertip 19.4 cm; fingers Ø 1.8–2.1 cm |
| Pistol | 0.186 long (slide), 0.139 high, slide width 2.55 cm, 20° grip angle |
| Shotgun | 0.98 overall, barrel 0.47 from the breech (0.41 visible), Ø 2.4 cm, walnut furniture |
| Bat | 0.84 long, barrel Ø 6.7 cm, handle Ø 2.5 cm, knob Ø 4.6 cm, black grip tape |
| Shell / 9 mm casing | 70 × Ø 22.6 (rim) mm / 19.15 × Ø 9.9 mm |

Materials: `vm_sleeve` dark navy fabric (rough 0.92), `vm_cuff` darker knit, `vm_glove` white (rough 0.62); `w_polymer`, `w_steel_dark` (slide), `w_steel_blued`, `w_steel`, `w_bore`, `w_sight_dot`, `w_walnut` (texture), `w_rubber`, `w_bat_wood` (ash texture), `w_bat_tape`, `w_brass`, `w_shell_hull`.
Metalness is kept at ≤ 0.7 on purpose: the game has no environment map (hemisphere light + sun only), and with full metalness the steel goes black. If a PMREM/RoomEnvironment is added, metal can be raised to 0.9.

## Conventions for animating

- **Finger curl:** rotate `vm_fNa_S` / `vm_fNb_S` about local **X, negative = toward the palm**. Fist ≈ a −1.5, b −1.95; wrap a grip ≈ a −1.4, b −1.5. Spread = local Y (right hand: + moves toward the thumb).
- **Thumb rest** (right) = `[-0.267, 0.587, 0.64]`; left = `(x, −y, −z)`. A thumb Euler is the full local rotation, not an offset from rest. `vm_thumbb_S` curls about X (negative).
- **Mirror R → L:** position `(−x, y, z)`, Euler `(x, −y, −z)`. All poses below were solved for both sides.
- **Arm IK used by the script** (repeat it in code to attach to any target): the hand target = the weapon's `*_hand_R` / `*_offhand` world matrix. The forearm direction = 40 % (shotgun R: 60 %) of the hand's +Z axis + 60 % "down-back" `(0.15·s, −1, 0.25)`. Elbow = wrist + forearmDir·0.27. Shoulder = elbow + `(0.3·s, −0.85, 0.45)`·0.30. This keeps the wrist bend at 15–70° and the elbow low, so the forearm does not cover the hand from the camera. The shoulder therefore differs per pose (it is off-screen). It is the `pos` of `vm_arm_S`.
- **Everything is in camera space:** parent `vm_arm_S` and `w_*` to the camera (as `ViewModel.root` does now). Render FOV 72° vertical, like `main.ts`.

## Hold poses (camera space; verified — `pose_*.jpg` are rendered with exactly these rounded numbers)

Fingers that are not listed stay at 0. `pos` is given only for top-level nodes. The rest use the rest offsets from the tree above.

### pistol_1h
```ts
{
  w_pistol: { pos: [0.13, -0.135, -0.34], rot: [0, 0.08, 0] },
  vm_arm_R: { pos: [0.297, -0.544, 0.057], rot: [1.084, 0.302, -2.846] },
  vm_forearm_R: { rot: [0.393, 0, 1.133] },
  vm_hand_R: { rot: [0.108, -1.043, 0] },
  vm_f1a_R: { rot: [-0.7, 0, 0] },
  vm_f1b_R: { rot: [-1.2, 0, 0] },
  vm_f2a_R: { rot: [-1.45, 0, 0] },
  vm_f2b_R: { rot: [-1.45, 0, 0] },
  vm_f3a_R: { rot: [-1.5, 0, 0] },
  vm_f3b_R: { rot: [-1.45, 0, 0] },
  vm_f4a_R: { rot: [-1.5, 0, 0] },
  vm_f4b_R: { rot: [-1.4, 0, 0] },
  vm_thumb_R: { rot: [-0.532, 0.101, 1.401] },
  vm_thumbb_R: { rot: [-0.1, 0, 0] },
}
```

### pistol_2h
```ts
{
  w_pistol: { pos: [0.045, -0.13, -0.36], rot: [0, 0.03, 0] },
  vm_arm_R: { pos: [0.202, -0.54, 0.04], rot: [1.084, 0.302, -2.783] },
  vm_forearm_R: { rot: [0.405, 0, 1.108] },
  vm_hand_R: { rot: [0.12, -1.047, 0] },
  vm_f1a_R: { rot: [-0.7, 0, 0] },
  vm_f1b_R: { rot: [-1.2, 0, 0] },
  vm_f2a_R: { rot: [-1.45, 0, 0] },
  vm_f2b_R: { rot: [-1.45, 0, 0] },
  vm_f3a_R: { rot: [-1.5, 0, 0] },
  vm_f3b_R: { rot: [-1.45, 0, 0] },
  vm_f4a_R: { rot: [-1.5, 0, 0] },
  vm_f4b_R: { rot: [-1.4, 0, 0] },
  vm_thumb_R: { rot: [-0.532, 0.101, 1.401] },
  vm_thumbb_R: { rot: [-0.1, 0, 0] },
  vm_arm_L: { pos: [-0.164, -0.522, 0.027], rot: [1.084, -0.302, 3.035] },
  vm_forearm_L: { rot: [0.433, 0, -1.195] },
  vm_hand_L: { rot: [0.257, 1.21, 0] },
  vm_f1a_L: { rot: [-1.25, 0, 0] },
  vm_f1b_L: { rot: [-1.2, 0, 0] },
  vm_f2a_L: { rot: [-1.3, 0, 0] },
  vm_f2b_L: { rot: [-1.25, 0, 0] },
  vm_f3a_L: { rot: [-1.35, 0, 0] },
  vm_f3b_L: { rot: [-1.3, 0, 0] },
  vm_f4a_L: { rot: [-1.4, 0, 0] },
  vm_f4b_L: { rot: [-1.3, 0, 0] },
  vm_thumb_L: { rot: [-0.315, -0.253, -1.291] },
  vm_thumbb_L: { rot: [-0.05, 0, 0] },
}
```

### shotgun
```ts
{
  w_shotgun: { pos: [0.12, -0.17, -0.33], rot: [0.03, 0.07, 0] },
  vm_arm_R: { pos: [0.481, -0.314, -0.001], rot: [1.084, 0.302, 2.3] },
  vm_forearm_R: { rot: [1.24, 0, 0.928] },
  vm_hand_R: { rot: [0.532, -0.524, 0] },
  vm_f1a_R: { rot: [-0.5, 0, 0] },
  vm_f1b_R: { rot: [-0.8, 0, 0] },
  vm_f2a_R: { rot: [-1.4, 0, 0] },
  vm_f2b_R: { rot: [-1.5, 0, 0] },
  vm_f3a_R: { rot: [-1.45, 0, 0] },
  vm_f3b_R: { rot: [-1.5, 0, 0] },
  vm_f4a_R: { rot: [-1.45, 0, 0] },
  vm_f4b_R: { rot: [-1.45, 0, 0] },
  vm_thumb_R: { rot: [-0.857, 0, 1.571] },
  vm_thumbb_R: { rot: [-0.3, 0, 0] },
  vm_arm_L: { pos: [-0.211, -0.673, -0.534], rot: [1.084, -0.302, -1.013] },
  vm_forearm_L: { rot: [0.298, 0, -1.187] },
  vm_hand_L: { rot: [0.599, 0.238, 0] },
  vm_f1a_L: { rot: [-1.1, 0, 0] },
  vm_f1b_L: { rot: [-1.2, 0, 0] },
  vm_f2a_L: { rot: [-1.15, 0, 0] },
  vm_f2b_L: { rot: [-1.25, 0, 0] },
  vm_f3a_L: { rot: [-1.2, 0, 0] },
  vm_f3b_L: { rot: [-1.25, 0, 0] },
  vm_f4a_L: { rot: [-1.25, 0, 0] },
  vm_f4b_L: { rot: [-1.25, 0, 0] },
  vm_thumb_L: { rot: [-0.719, -1.012, 0.177] },
  vm_thumbb_L: { rot: [-0.05, 0, 0] },
}
```

### bat_ready
```ts
{
  w_bat: { pos: [0.15, -0.18, -0.38], rot: [0.35, 0, -0.45] },
  vm_arm_R: { pos: [0.285, -0.687, -0.015], rot: [1.084, 0.302, -2.187] },
  vm_forearm_R: { rot: [0.248, 0, 0.195] },
  vm_hand_R: { rot: [0.335, -0.505, 0] },
  vm_f1a_R: { rot: [-1.4, 0, 0] },
  vm_f1b_R: { rot: [-1.5, 0, 0] },
  vm_f2a_R: { rot: [-1.45, 0, 0] },
  vm_f2b_R: { rot: [-1.5, 0, 0] },
  vm_f3a_R: { rot: [-1.5, 0, 0] },
  vm_f3b_R: { rot: [-1.5, 0, 0] },
  vm_f4a_R: { rot: [-1.5, 0, 0] },
  vm_f4b_R: { rot: [-1.45, 0, 0] },
  vm_thumb_R: { rot: [-0.785, -0.15, 1.571] },
  vm_thumbb_R: { rot: [-0.35, 0, 0] },
  vm_arm_L: { pos: [-0.022, -0.741, -0.035], rot: [1.084, -0.302, 2.187] },
  vm_forearm_L: { rot: [0.248, 0, -0.961] },
  vm_hand_L: { rot: [-0.154, 0.58, 0] },
  vm_f1a_L: { rot: [-1.4, 0, 0] },
  vm_f1b_L: { rot: [-1.5, 0, 0] },
  vm_f2a_L: { rot: [-1.45, 0, 0] },
  vm_f2b_L: { rot: [-1.5, 0, 0] },
  vm_f3a_L: { rot: [-1.5, 0, 0] },
  vm_f3b_L: { rot: [-1.5, 0, 0] },
  vm_f4a_L: { rot: [-1.5, 0, 0] },
  vm_f4b_L: { rot: [-1.45, 0, 0] },
  vm_thumb_L: { rot: [-0.785, 0.15, -1.571] },
  vm_thumbb_L: { rot: [-0.35, 0, 0] },
}
```

### fist
```ts
{
  vm_arm_R: { pos: [0.272, -0.696, -0.114], rot: [1.084, 0.302, -1.278] },
  vm_forearm_R: { rot: [0.188, 0, 0.842] },
  vm_hand_R: { rot: [-0.239, -0.154, 0] },
  vm_f1a_R: { rot: [-1.5, 0, 0] },
  vm_f1b_R: { rot: [-1.95, 0, 0] },
  vm_f2a_R: { rot: [-1.55, 0, 0] },
  vm_f2b_R: { rot: [-1.95, 0, 0] },
  vm_f3a_R: { rot: [-1.55, 0, 0] },
  vm_f3b_R: { rot: [-1.95, 0, 0] },
  vm_f4a_R: { rot: [-1.5, 0, 0] },
  vm_f4b_R: { rot: [-1.9, 0, 0] },
  vm_thumb_R: { rot: [-0.829, -0.594, 0.754] },
  vm_thumbb_R: { rot: [-0.35, 0, 0] },
  vm_arm_L: { pos: [-0.272, -0.696, -0.114], rot: [1.084, -0.302, 1.278] },
  vm_forearm_L: { rot: [0.188, 0, -0.842] },
  vm_hand_L: { rot: [-0.239, 0.154, 0] },
  vm_f1a_L: { rot: [-1.5, 0, 0] },
  vm_f1b_L: { rot: [-1.95, 0, 0] },
  vm_f2a_L: { rot: [-1.55, 0, 0] },
  vm_f2b_L: { rot: [-1.95, 0, 0] },
  vm_f3a_L: { rot: [-1.55, 0, 0] },
  vm_f3b_L: { rot: [-1.95, 0, 0] },
  vm_f4a_L: { rot: [-1.5, 0, 0] },
  vm_f4b_L: { rot: [-1.9, 0, 0] },
  vm_thumb_L: { rot: [-0.829, 0.594, -0.754] },
  vm_thumbb_L: { rot: [-0.35, 0, 0] },
}
```

### grab_open
```ts
{
  vm_arm_R: { pos: [0.311, -0.716, -0.099], rot: [1.084, 0.302, -0.988] },
  vm_forearm_R: { rot: [0.131, 0, 0.833] },
  vm_hand_R: { rot: [-0.261, 0.024, 0] },
  vm_f1a_R: { rot: [-0.18, 0.06, 0] },
  vm_f1b_R: { rot: [-0.25, 0, 0] },
  vm_f2a_R: { rot: [-0.22, 0.015, 0] },
  vm_f2b_R: { rot: [-0.3, 0, 0] },
  vm_f3a_R: { rot: [-0.25, -0.027, 0] },
  vm_f3b_R: { rot: [-0.32, 0, 0] },
  vm_f4a_R: { rot: [-0.28, -0.06, 0] },
  vm_f4b_R: { rot: [-0.35, 0, 0] },
  vm_thumb_R: { rot: [-0.412, 0.52, 0.748] },
  vm_thumbb_R: { rot: [-0.15, 0, 0] },
  vm_arm_L: { pos: [-0.311, -0.716, -0.099], rot: [1.084, -0.302, 0.988] },
  vm_forearm_L: { rot: [0.131, 0, -0.833] },
  vm_hand_L: { rot: [-0.261, -0.024, 0] },
  vm_f1a_L: { rot: [-0.18, -0.06, 0] },
  vm_f1b_L: { rot: [-0.25, 0, 0] },
  vm_f2a_L: { rot: [-0.22, -0.015, 0] },
  vm_f2b_L: { rot: [-0.3, 0, 0] },
  vm_f3a_L: { rot: [-0.25, 0.027, 0] },
  vm_f3b_L: { rot: [-0.32, 0, 0] },
  vm_f4a_L: { rot: [-0.28, 0.06, 0] },
  vm_f4b_L: { rot: [-0.35, 0, 0] },
  vm_thumb_L: { rot: [-0.412, -0.52, -0.748] },
  vm_thumbb_L: { rot: [-0.15, 0, 0] },
}
```

## Known limits

- The finger b-segment is one rigid piece (middle + distal phalanx). Curl reads correctly in the first-person view and the icons. In close-ups the fingertip is straighter than a real one.
- Rigid elbow/wrist: rounded caps at each segment end hide the gap up to about 70° of bend. At bigger bends a crease shows at the elbow.
- Shotgun pose: the right elbow is raised (a shoulder-stance look) and the left shoulder solves in front of the camera, below the frame. If the camera looks down, tilt the viewmodel with it.
- Nothing here has been checked in the game yet: `src/` is untouched. The current `ViewModel` still loads `viewmodel.glb` (`arm_R` / `arm_L` / `pistol`).
