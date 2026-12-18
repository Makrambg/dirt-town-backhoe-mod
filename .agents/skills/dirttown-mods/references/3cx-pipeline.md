# 3CX Backhoe Loader workflow

The [3CX runbook](../../../../scripts/jcb_3cx/README.md#rebuild-and-preview) has the Windows build commands and the [game checklist](../../../../scripts/jcb_3cx/README.md#game-check). Run from the repository root with Python 3.11+ and Blender 3.6 when exporting meshes or rendering a preview.

The v9 package carries forward the installed v7 meshes. The current exporter produces different vertex counts. For TOML or Luau work, regenerate configuration against the packaged meshes. For geometry work, export into a separate copy first and compare the resulting geometry before replacing the packaged assets.

| Change | Source to inspect | Rebuild and check |
| --- | --- | --- |
| Controls, body shapes, masses, contact, coupler, or item metadata | `scripts/jcb_3cx/fit_config.py` and its `cc0_backhoe_mod/backhoe_loader_qc.toml` input | Run `fit_config.py`, then the applicable static checks. |
| Pivots, travel, hierarchy, ram pins, or model geometry | `scripts/jcb_3cx/rig_geometry.py` and `scripts/jcb_3cx/build_3cx.py` | Export both meshes and the rig, regenerate item TOMLs, then run both checks. |
| Rear bucket visual motion | `scripts/jcb_3cx/bucket_render.luau` and its shared assumptions in `rig_geometry.py` | Run `fit_config.py` to copy the script. Run the rig sweep and confirm the actual callback in game when changed. |

- `jcb_3cx_loader/` is the package. `build_3cx.py` generates the two meshes and rig TOML. `fit_config.py` updates the existing `mod.toml`, writes the item TOMLs, and copies the Luau script. Seed a fresh staging folder with the current `mod.toml` and `CREDITS.txt` before rebuilding. The original GLB is checked by SHA-256 and component counts. A different model needs its own component mapping and export path.
- `python scripts/jcb_3cx/check_rig.py` checks the current packed files and sweeps the linkage. Adding a poses output path generates the preview inputs. `python scripts/jcb_3cx/check_physics.py` checks contact geometry, ram clearance, and the static axle-load estimate. Both read `jcb_3cx_loader/` relative to the script tree, so use a separate copy of the relevant repository files if checking an isolated rebuild.
- When changing the rear curl, test at zero, half, and full extension and at both swing stops. The rocker and link solve in the dipper's plane. Check pin closure at the curl limits and cylinder overlap through the stroke. When changing the front coupler, check bare-arm contact as well as the attachment. The stock large bucket is the release's default; select **3CX Standard Shovel** at the station to verify the matching attachment.
- When packaging, include the whole generated mod folder and keep the carrier and shovel IDs stable. For older saves with a joint topology change, follow the runbook's reload procedure and record the result on a disposable copy.
