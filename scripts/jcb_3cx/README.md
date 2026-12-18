# 3CX Backhoe Loader v10

The carrier and 3CX Standard Shovel share one mod folder and keep their existing IDs. The game selects the stock large bucket by default. Choose the 3CX Standard Shovel at the station to match the preview. Install the entire folder, including `loader_level.luau` and `bucket_render.luau`. The loader tilt joint changed in v9. Before reloading a v8 save, park on level ground with the shovel empty and both tools clear. Check the first reload on a copy of the save because the front tool pose may reset.

## Changes in v10

- The simulation step now drives the loader's leveling axis from the lift ram command on every tick. Dirt Town requires this callback for an axis declared with `set = true`.

## Changes in v9

- The front coupler follows the loader lift with an opposing rotation so the shovel holds its selected angle relative to the chassis. Manual tilt still gives up to 43° of rollback and 55° of forward dump at full height. JCB describes parallel lift on both the up and down strokes. [JCB 3CX Sitemaster specifications](https://orbitalequipment.co.uk/wp-content/uploads/2015/12/3cx.pdf#page=4)
- The lower chassis collision follows the narrower frame between the wheels. In the static model, the box at 55 cm off center between the axles starts 75 cm above the tire plane, up from 43 cm. Fully raised stabilizer pads still sit about 32 cm above that plane.
- The rear teeth have short beveled cutting tips backed by soil-bearing shanks. The cutting shapes project at most 52 mm ahead of the bearing geometry over the curl sweep. This is a geometry measurement. How far an actual cut travels depends on soil contact and tool motion in game.

## Changes in v8

- The front lift and tilt and the rear boom, stick and curl have 16–30% lower hydraulic relief torque. This reduces the torque the tools can apply when pressed into the ground. The rear bucket still has a soil-bearing shell and separate cutting teeth.
- This update carries forward the installed v7 meshes, revised camera and rear cheek collision shapes. The ground-contact work targets Dirt Town 0.2.0 staging3, build `6b14b4017d86` (Steam `27489676`).

## Changes in v6

- Hold **Numpad 5** to extend the dipper and **Numpad 0** to retract it. Numpad 7 and 1 still pivot the stick. The bucket cylinder base sits 31 cm lower and travels with the sliding beam, hinge and rocker. The main boom cylinder stays in its recessed mount.
- The rocker and link rotate in the bucket's vertical plane. The bucket closes 10° less tightly and has 185° of total travel. The [JCB 3CX specification sheet](https://www.tphplant.co.uk/wp-content/uploads/2020/03/JCB-3CX-Spec.pdf#page=1) gives 185° of powered bucket rotation and ground reach of 5.37 m and 6.52 m from the swing centre. The model uses the 1.15 m difference as an estimate for slider travel. The pin positions and cylinder lengths fit this mesh.
- The front arm ends and quick coupler can bear on the terrain with the attachment removed. The empty loader has a lower travel stop at −6°.

## Changes in v5

- Two horizontal cylinders connect the chassis to the swing post. The rods move in opposite directions through the full 85° of swing on either side. The recessed main boom ram retains its v4 mounting points.
- The stick and bucket stay in the swing post's vertical plane. The post has more inertia and damping, and the hydraulics build pressure more gradually. Swing speed drops from 40°/s to 30°/s.
- The bucket cylinder sits 80 mm farther from the stick. The render script uses the bucket angle relative to the stick to position the rocker and connecting link, so reaching out or swinging cannot change the linkage angle by itself.

## Changes in v4

- The chassis mass stays at 6,200 kg. Its centre sits 0.68 m above the ground and 0.38 m forward of the model origin. Lower starting torque and more suspension damping reduce pitch on takeoff. The speed cap stays at 12 m/s.
- The curved rear shell and cheeks bear on soil. Four cutting boxes match the tooth tips. A passive hinge with stops at ±0.05° joins the cutting edge to the shell because Dirt Town separates bearing and cutting bodies. The split preserves the 220 kg bucket mass and requires no new control.
- The matching front shovel has a separate bevelled lip on its existing single body. Only that lip is marked as the mouth. The stock attachment is unchanged.
- The main ram runs inside a channel between the boom plates. Its rod connects to a new cross-pin about 65% of the way from the lower hinge to the stick pivot. The dipper cylinder retains its own pin.

## Rebuild and preview

Run from the project root with Python 3.11+ and Blender 3.6. The mesh exporter checks the original GLB by SHA-256. The item generator uses the CC0 quick-coupler item as a template. Keep the manifest and credits in the output folder.

For hydraulic tuning, run `python scripts/jcb_3cx/fit_config.py . jcb_3cx_loader` and both offline checks. The workspace package uses the installed v7 meshes. The exporter currently produces different vertex counts, so the mesh rebuild below is for geometry work.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 3.6\blender.exe'
New-Item -ItemType Directory -Force -Path work,dist
& $blender -b --factory-startup --python-exit-code 1 -P scripts/jcb_3cx/build_3cx.py -- jcb_backhoe_loader_3cx_tractor.glb jcb_3cx_loader scripts
python scripts/jcb_3cx/fit_config.py . jcb_3cx_loader
python scripts/jcb_3cx/check_rig.py work/poses.json --movie
python scripts/jcb_3cx/check_physics.py
& $blender -b --factory-startup --python-exit-code 1 -P scripts/jcb_3cx/preview.py -- jcb_3cx_loader work/poses.json work
python -m zipfile -c dist/jcb-3cx-v10-dirttown.zip jcb_3cx_loader
```

The rig test reads the exported parts, checks joint centres and attachment alignment, and checks pinned ram overlap and linkage closure at one-degree intervals, including all lift and tilt combinations. The physics checks compare contact heights, check ram clearance and estimate front axle load on level ground with the boom folded. The estimates use the body masses and first-gear torque, omitting wheel mass, suspension dynamics, slip and drivetrain losses. The Blender preview uses the exported poses and packed meshes. Live ground contact and handling need a game check.

## Game check

On staging3, drive over the same dirt crest with the rear boom folded, both stabilizers fully raised, and the front shovel raised clear. Check between the wheels and under the pads if the chassis catches.

Fill the front shovel, curl it back slightly, then raise and lower it without moving the tilt control. Watch the shovel floor from the side and check for spillage toward the bonnet. At full lift, tilt forward and confirm it dumps over the lip. Repeat with the stock large bucket and with the 3CX Standard Shovel.

With the stabilizers down, point the rear teeth steeply into undisturbed soil and lower the boom without curling. Watch for the bucket to take a short bite and load up. Then pull the stick in and curl through a shallow cut, lift and dump. Compare against v8 on a fresh patch of the same soil.

On level undisturbed soil, level the front bucket, hold Down for two seconds after touchdown, and watch how far the tool sinks and whether the chassis reacts. Repeat with the 3CX Standard Shovel fitted. Then tip the lip slightly down, drive forward at low speed and curl up. Verify that soil enters and dumps.

Park, lower both stabilizers and set the rear bucket with its rounded heel down and teeth clear. Hold Numpad 2 for two seconds after contact. Check that the heel takes weight without scooping. Tip the teeth down, pull in with Numpad 1 and curl with Numpad 9. Try a shallow bite and a deeper bite, watching whether the deeper bite slows the controls. Lift and dump with Numpad 3.

Raise the boom with keypad 8 and swing the stick out with keypad 7. Keep the bucket clear of the ground. Extend the dipper with keypad 5 and retract with keypad 0. Check from the side that the cylinder base slides with the beam. At zero, half and full extension, dump with keypad 3 and curl with keypad 9. Watch the rocker and link from above for sideways rotation. Check that both pins stay connected. At full reach, release the controls for at least 15 seconds and watch for side-to-side movement of the bucket and cab. Swing both ways with keypad 4/6, stopping at several angles. Check the opposing strokes below the post and watch for continued oscillation after each stop.

With the front tool removed, lower the arms on level ground with the down arrow. Check the arm ends and lower bar from the side at first contact. Raise the loader, change the tilt and repeat at both tilt limits. The bare coupler should rest on the ground without cutting soil.

On level ground with the stabilizers raised and the boom folded, start from rest at full throttle. Check steering and front wheel contact, then repeat with the front shovel removed. Lower the rear bucket until its rounded bottom rests with the teeth clear. Check that the soil stays intact. Tip the teeth down, pull the stick in and curl to dig. Check that soil enters and dumps from the bucket.

Open Mods and reload. Check that the carrier and shovel are listed. With the matching shovel fitted, lift and tip it using the arrows. Watch the bonnet, loader towers and curl rods. Swing the rear assembly with keypad 4/6, lower the boom with 2, extend with 7 and work the bucket with 3/9. The post should swing with the boom but stay upright while the boom pitches. Check the rear elbow and bucket pins from both sides under load.
