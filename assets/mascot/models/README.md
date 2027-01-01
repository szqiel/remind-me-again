# Dawgs: real-time 3D models (`01` – `08`)

glTF 2.0 binary models for Android SceneView / Google Filament. Each one is knitted from real yarn geometry in Blender, then baked onto a light mesh. Source: [`scripts/dawgs/`](../../../scripts/dawgs).

| Slot | File | Look |
| :--- | :--- | :--- |
| `01` | `01_ucup.glb` | Cream, droopy ram horns, pill eyes |
| `02` | `02_bambang.glb` | Grass green, 5 red fins in one centre line, oval eyes |
| `03` | `03_jaka.glb` | Red / black / teal blocks, cream cuff, black + teal horns, flat squint |
| `04` | `04_cici.glb` | Mauve, white horns, white side fins with a slate panel, `^ ^` eyes |
| `05` | `05_lala.glb` | Baby pink, white star cones, pill eyes |
| `06` | `06_dodo.glb` | Mustard, green-tipped crown knobs, saw-tooth green cuff, round eyes |
| `07` | `07_raka.glb` | Navy, 4 lime spikes in one centre line, angled glare |
| `08` | `08_banaspati.glb` | Obsidian, 23 uneven red-tipped spikes, red-glow eyes |

## Lighting (shared by all eight)

- `studio_ibl.ktx`: reflections for the visor glass. Load as the indirect light's reflections.
- `studio_light.json`: `sh`, 9 RGB values for `IndirectLight.irradiance(3, …)`, intensity `1`, camera exposure `1`.
- Linear tone mapping. No other light and no shadow map. Keep the light fixed to the camera and turn the model.

## Nodes

`dawg_root` is about 1 unit in radius, centred at the origin, Y up, facing `+Z`.

- `hood_mesh`: wool, cuff and horns. `fuzz_mesh`: alpha-blended fuzz, drawn on top of it.
- `visor_cavity`, `visor_gasket`, `visor_glass`: black socket, rim and glossy dome.
- `eye_gaze`: pivot for looking around. **Rotate it, never translate it** (about ±2° sideways, ±1.6° up and down), so the eyes follow the curve of the glass.
  - `eye_left`, `eye_right`, `eye_halo_left`, `eye_halo_right`: scale in Y to blink.

## Rebuild

```bash
scripts/dawgs/make.sh bambang OUT_DIR
```

Writes the full-quality renders, the `.glb` and the two light files. Names: `ucup bambang jaka cici lala dodo raka banaspati`. Build one at a time: each bake needs several GB of RAM.
