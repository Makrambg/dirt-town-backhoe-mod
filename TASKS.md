# Dirt Town mod backlog

## Current project

The workspace contains the 3CX Backhoe Loader v10 and its matching shovel. The [3CX runbook](scripts/jcb_3cx/README.md) records the release behavior and the rebuild and game-check procedures.

## Active

### 3CX v10 leveling script load fix

- **Goal** — Resolve the native v9 load refusal and keep front shovel self-leveling.
- **Scope** — 3CX simulation step, generator, and generated package on staging3 build `6b14b4017d86` (Steam `27489676`). The canonical checkout is `F:/repos/dirt-town-backhoe-mod`.
- **Acceptance** — The step script is referenced and packaged, the existing rig and physics checks pass, and the game log records the mod loading.
- **Status** — Fixed the v9 refusal by packaging the required simulation step. The callback drives `loader_tilt.level` from the lift ram command. All nine installed files matched the canonical package by hash.
- **Offline** — The rig sweep passed 7,242 poses, and the physics checks passed.
- **Live load** — Reloaded in Dirt Town's Mods menu. The log recorded `mod: loaded 'jcb_3cx_loader' 10` and listed the loader at the station. Drive and shovel behavior still need the [game check](scripts/jcb_3cx/README.md#game-check).

## Previous

### 3CX v9 shovel leveling and ground contact

- **Goal** — Keep the front shovel near its selected attitude through the lift, find premature ground contact in travel, and limit straight-down penetration by the rear teeth.
- **Scope** — 3CX native configuration and rig checks. Target staging3 build `6b14b4017d86` (Steam `27489676`).
- **Acceptance** — Sweep the front lift and tilt with manual dump available, check folded travel clearance against the tire plane, and check rear heel and tooth contact through working angles. Verify loaded shovel carry, driving over dirt, and shallow rear digging in game.
- **Status** — Local v9 build complete. A native leveling axis offsets front lift rotation, with manual tilt from 43° rollback to 55° dump. The lower chassis box is narrower, and the rear bucket's short cutting tips have soil-bearing shanks behind them.
- **Offline** — `python scripts/jcb_3cx/check_rig.py` passed 7,242 poses. `python scripts/jcb_3cx/check_physics.py` passed the travel envelope, tool contact and axle-load checks. The cutting tips project at most 52 mm ahead of bearing geometry in the static model. Comparison with installed v8 confirmed the same IDs and mesh assets.
- **Installed** — Local v9 installed on December 18, 2026. All eight installed files matched the workspace package by hash. Verified v8 backup in `work/install-backups/jcb_3cx_loader-v8/`.
- **Live check pending** — Follow the [game check](scripts/jcb_3cx/README.md#game-check) for loaded front lift and dumping, travel over the same dirt crest, a steep rear bite followed by pull and curl, and v8 save reload on a disposable copy. The front tilt hinge changed to a gimbal.

### 3CX ground resistance

- **Goal** — Give the front shovel and rear bucket a solid ground reaction under downward pressure while preserving intentional digging.
- **Scope** — 3CX configuration and generated native package. Local target is Dirt Town 0.2.0 staging3, build `6b14b4017d86` (Steam `27489676`).
- **Acceptance** — Both tools can bear against level ground and still load and dump soil when worked into a cut. Run the existing rig and physics checks and record the live test separately.
- **Status** — Local v8 build complete in `jcb_3cx_loader/`. The five working rams reach relief at 16–30% less torque than installed v7. The package carries forward the installed v7 meshes, soil contact geometry, control mapping and item IDs.
- **Offline** — `python scripts/jcb_3cx/check_rig.py` passed 10,641 poses. `python scripts/jcb_3cx/check_physics.py` passed the ground-contact geometry, ram clearance and axle load checks. A parsed comparison to installed v7 confirmed the five relief values are the only item configuration changes.
- **Installed** — Local v8 installed into the Dirt Town mods folder on December 18, 2026. All eight installed files matched the workspace package by hash. Verified v7 backup in `work/install-backups/jcb_3cx_loader-v7/`.
- **Live check pending** — Follow the [ground-resistance game check](scripts/jcb_3cx/README.md#game-check) on the stock front bucket, 3CX Standard Shovel and rear bucket. Confirm the tools slow under load and can still fill, lift and dump.

## Next

Add the next requested mod or change here. Capture the target game build or branch when it affects compatibility.

## Task format

- **Goal** — what should change for the player.
- **Scope** — mod, source paths, target game build, and any compatibility constraints.
- **Acceptance** — expected result and the specific offline or in-game checks.
- **Status** — owner, evidence, and the next action or blocker.
