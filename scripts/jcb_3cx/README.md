# 3CX Backhoe Loader v3

The carrier and 3CX Standard Shovel share one mod folder. Keep the existing item IDs. The game still selects the stock large bucket by default. Choose the 3CX Standard Shovel at the station to match the preview. Changing the joint layout can reset a saved machine to its starting pose.

## Rebuild and preview

Run from the project root with Python 3.11+ and Blender 3.6. The mesh exporter checks the original GLB by SHA-256. The item generator uses the CC0 quick-coupler item as a template. Keep the manifest and credits in the output folder.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 3.6\blender.exe'
New-Item -ItemType Directory -Force -Path work,dist
& $blender -b --factory-startup --python-exit-code 1 -P scripts/jcb_3cx/build_3cx.py -- jcb_backhoe_loader_3cx_tractor.glb jcb_3cx_loader scripts
python scripts/jcb_3cx/fit_config.py . jcb_3cx_loader
python scripts/jcb_3cx/check_rig.py work/poses.json --movie
& $blender -b --factory-startup --python-exit-code 1 -P scripts/jcb_3cx/preview.py -- jcb_3cx_loader work/poses.json work
python -m zipfile -c dist/jcb-3cx-v3-dirttown.zip jcb_3cx_loader
```

The test reads the exported parts, checks joint centres and attachment alignment, and checks pinned ram overlap and linkage closure at one-degree intervals, including all lift and tilt combinations. The Blender preview uses those poses and the packed meshes. It does not simulate ground contact, hydraulic loads or the game renderer.

## Game check

Open Mods and reload. Check that the carrier and shovel are listed. With the matching shovel fitted, lift and tip it using the arrows. Watch the bonnet, loader towers and curl rods. Swing the rear assembly with keypad 4/6, lower the boom with 2, extend with 7 and work the bucket with 3/9. The post should swing with the boom but stay upright while the boom pitches. Check the rear elbow and bucket pins from both sides under load.
