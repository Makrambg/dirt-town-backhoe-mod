# CC0 Backhoe Loader Mod for Dirt Town

A ready-to-install **Format 2** native vehicle mod for **Dirt Town** (Public Steam Build), built from an open-source CC0 1.0 wheeled backhoe loader 3D model.

## What's Included

- `cc0_backhoe_mod/` — Ready-to-install Dirt Town native mod folder:
  - `mod.toml` — Format 2 mod manifest
  - `backhoe_loader.toml` — Machine spec (chassis, 2 axles with road drive, 6 rigid bodies, 5 joints, 6 hydraulic rams)
  - `backhoe_loader.mesh` — DIGM v2 packed 3D mesh (10 articulated parts, 18,746 triangles, baked vertex colors, scaled to real-world metres)
  - `cc0_backhoe.jpg` — 640×480 station thumbnail
- `source_obj/` — Segmented Wavefront OBJ + MTL for optional Blender or pivot tweaks
- `scripts/build_mod.py` — Segmentation, vertex-color baking, DIGM mesh packing, and thumbnail rendering script

## How to Install

1. Open **Dirt Town**, click **MODS** on the title screen, and note the directory shown under **FOLDER** (usually `%APPDATA%\Dirt Town\<your Steam ID>\mods\`).
2. Copy the `cc0_backhoe_mod` folder directly into that `mods` directory so that `mods\cc0_backhoe_mod\mod.toml` exists.
3. Click **Reload** on the MODS page (or restart the game), then spawn the machine at the station.

## Troubleshooting

Dirt Town's format 2 loader is fail-closed on exact per-build TOML field names. If the game refuses the mod, open your profile's `log\run.*.log` and check lines starting with `mod:` for the exact key or range it expects.

## License

- 3D model based on the CC0 1.0 Public Domain Backhoe Loader model from [Mint](https://mint.gg/free-3d-models/backhoe-loader).
- Free to use, modify, and redistribute with no attribution required.
