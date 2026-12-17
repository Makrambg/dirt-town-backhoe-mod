# CC0 Backhoe Loader Mod & Attachments for Dirt Town

A ready-to-install **Format 2** native vehicle mod and quick-coupler attachments pack for **Dirt Town** (Public Steam Build), built from an open-source CC0 1.0 wheeled backhoe loader 3D model.

## Backhoe Carrier Features (`cc0_backhoe_mod/` — v3)

Because Dirt Town Format 2 allows one `[bracket]` quick-coupler per carrier item, the mod includes two carrier variants:

1. **CC0 Backhoe Loader (4-in-1 + Rear Coupler)** (`cc0_backhoe`)
   - **4-in-1 Opening Clamshell Shovel:** Split into a rear dozer blade (`front_blade`) and a hinged front clamshell jaw (`front_jaw`) on `clamshell_j` / `ram_clamshell` so it opens up ~85° for dozer/grading mode.
   - **Rear Quick-Coupler (`[bracket]`):** Mounted at the rear stick tip so you can swap between the digging bucket and the hydraulic rock breaker (jackhammer).
2. **CC0 Backhoe Loader (Front Quick-Coupler)** (`cc0_backhoe_qc`)
   - **Front Quick-Coupler (`[bracket]`):** Mounted on the front loader arm so you can swap between the front loader bucket and heavy-duty forklift pallet forks.
   - **Full Rear Backhoe Digger:** 4-axis rear digger with bucket.

Both variants include **4-Wheel Drive (4WD)** on both axles and **independent left/right vertical hydraulic stabilizer legs** (`stabilizer_l`, `stabilizer_r`, 0.50 m downward travel).

## Attachments Pack (`attachments/cc0_backhoe_attachments/`)

Declares a native dependency on `cc0_backhoe_mod` (`min_version = 3`) and provides 4 quick-coupler (`[hooks]`) attachments:

- **Backhoe Digging Bucket** (`backhoe_dig_bucket`) — Detached rear digging bucket with `[bucket]` interior volume.
- **Front Loader Bucket** (`loader_front_bucket`) — Detached front loader bucket with `[bucket]` interior volume.
- **Backhoe Pallet Forks** (`pallet_forks_att`) — Heavy-duty 1.50 m forklift carriage with twin 1.25 m tapered steel tines and load backrest guard.
- **Hydraulic Rock Breaker** (`hydraulic_breaker_att`) — Silenced hydraulic jackhammer/breaker housing with quick-coupler top ears and hardened steel moil-point chisel.

## How to Install

1. Open **Dirt Town**, click **MODS** on the title screen, and note the directory shown under **FOLDER** (usually `%APPDATA%\Dirt Town\<your Steam ID>\mods\`).
2. Copy **both** `cc0_backhoe_mod/` and `attachments/cc0_backhoe_attachments/` directly into that `mods` directory so that:
   - `mods\cc0_backhoe_mod\mod.toml`
   - `mods\cc0_backhoe_attachments\mod.toml`
   both exist.
3. Click **Reload** on the MODS page (or restart Dirt Town), then spawn the backhoe and attachments at the station.

## License

- Backhoe 3D model based on the CC0 1.0 Public Domain model from [Mint](https://mint.gg/free-3d-models/backhoe-loader).
- Procedural pallet forks, hydraulic breaker, and build scripts are released under CC0 1.0 Public Domain.
