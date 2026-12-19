# 3CX Backhoe Loader v32

The carrier and 3CX Standard Shovel share one mod folder and keep their existing IDs. The game selects the stock large bucket by default. Choose the 3CX Standard Shovel at the station to match the preview. Install the entire folder, including `loader_level.luau` and `bucket_render.luau`. The loader tilt joint changed in v9. Before reloading a v8 save, park on level ground with the shovel empty and both tools clear. Check the first reload on a copy of the save because the front tool pose may reset.

## Changes in v32

- The running engine now has a minimum audible load of 0.48. This raises the recorded layer by 8.64 dB at rest. The mix blends back into the v31 response at 0.60. All recordings and the loaded push settings carry forward.
- After reloading, listen at rest for five seconds, push into a bank in range 1, then release the pedal and wait for idle. Confirm the idle stays audible and slower sounding than the push.

## Changes in v31

- The low RPM recording is now a softened working diesel loop. The synthesized engine supplies the idle rhythm, with a quiet recorded layer that rises by up to 18 dB under load. This changes parked idle too. With full drive at low speed, even a shallow cut brings up the working recording. Real RPM still drives the mixer and the dashboard.
- The midrange recording has a 12 dB cut near 1.1 kHz. Fan level is lower. The road mix keeps some recorded engine sound on overrun. Reverse pedal no longer adds shovel cut to engine load.
- To regenerate the two new recordings, run `python scripts/jcb_3cx/audio/build_work_loops.py` before fit_config.py. Keep the original CC0 sources in scripts/jcb_3cx/audio/.

## Changes in v30

- The engine now stays continuous through a push. Forward pedal and drivetrain load set the base effort. A low shovel adds resistance up to 32 kN. When the road drive reports zero pedal, sustained load of at least 70% provides an estimate. F9 can show the raw pedal in the step script, while the separate render script only sees the drive reading.
- The mix emphasizes exhaust under load and reduces the volume increase of the RPM-driven recordings. Real RPM still sets pitch. The repeating shovel and traction recordings, periodic volume dips, climb whistle, synthetic turbo and pump whine are gone. The hydraulic lift loops, relief valve and travel stops remain.

## Changes in v29

- A loaded push uses the recorded JCB mid and high loops at the pitches used around 1,700 RPM and above. Pedal demand, drivetrain load, and cutting force select the working sound. A harder cut adds more high recording and diesel growl.
- While the working recording is audible, the native low-RPM voice drops back. The normal RPM-driven engine mix returns as the pedal lifts or the real engine reaches the working range. When the drive's pedal reading is unavailable, the audio script infers demand from sustained drivetrain load.

## Changes in v28

- Sustained driving load brings in the JCB working midrange near 1,200 RPM even when the simulated engine is still at idle. Increasing shovel cutting force makes the added diesel growl stronger. The mix returns to the native engine recordings as actual RPM rises.
- F9 shows the signed input pedal, drivetrain load, and cutting force beside the actual speed and RPM. The road-drive pedal output reported zero while the machine drove, so the readout uses the original pedal control.

## Changes in v27

- Shovel cutting force and drivetrain load keep the diesel under strain if the road drive reports zero pedal during a push. Once the drive unloads, the sound settles even if the shovel is still pressed into dirt.

- Rear stick and bucket curl reach hydraulic relief at 45 and 32 kN m. The existing tooth shanks now meet loose dirt between the tips and the scoop floor.
- The rear bucket is part of the carrier and carries loose clods through physics contact. Native collected soil volume is available to separate bucket attachments. The game supports either the existing front bracket or an excavator quick coupler on a carrier, and the mod has no grain size setting.

## Changes in v26

- The continuous engine voice gives more weight to the four-cylinder diesel and adds low induction roar. Forward pedal, cutting force, drive load, and uphill pitch build the heard load even at idle RPM. The engine settles after the pedal is released, even if the shovel is still pressed into dirt.
- The turbo whistle plays at the onset of a climb. The existing JCB recordings remain mapped to the native RPM, and the supplemental shovel cues still play when pushing through dirt.

## Changes in v25

- The forward base gear is 1.95:1 instead of 1.50:1, giving 30% more wheel torque at the same engine torque. The four configured speed limits and reverse gear carry forward.
- A separate turbo whistle responds to forward throttle on a grade or against the shovel, including at a crawl. F9 reports the raw pedal, drive pedal, drivetrain load, and cutting force.

## Changes in v24

- Both loaded shovel recordings spool up with the diesel rev. The first bite brings in a clearer whistle and the stronger take comes in at lower combined throttle and resistance. The higher take still rises in pitch and intensity as the shovel digs harder.

## Changes in v23

- Forward throttle and measured shovel resistance blend in a sustained loaded diesel midrange. A harder push brings in more turbo whistle and some higher engine tone, even when the backhoe slows to a crawl. A short hold bridges brief drops in recorded cutting force after a bite.
- The normal v22 driving mix still handles hill driving and reverse. The loaded push sounds are timed cues on top of the native engine voice.

## Changes in v22

- Reverse gearing is shorter for hill starts and slow backing. The reverse ratio is 2.4:1, up from 1.5:1, for 60% more wheel torque at the same engine torque. The four range speed limits and forward ratio carry forward.

## Changes in v21

- Press **B** or **button 4 on the right joystick** to select Loader or Backhoe mode. The shared axes default to the joystick assigned the Right role. In Loader mode the two axes work the front lift and shovel curl. In Backhoe mode they work the rear boom and swing. The selected end waits until both axes return within 8% of center and any held controls for that end are released. Move the stick again after centering to operate the selected end.
- The active end also accepts its dedicated controls. Rear stick, extension and bucket curl still have separate bindings in Backhoe mode. The stabilizers are available in either mode.

## Changes in v20

- Speed ranges 1 through 4 have nominal limits of 1.5, 3.0, 4.5 and 6.0 m/s (5.4, 10.8, 16.2 and 21.6 km/h). The same limits apply in forward and reverse. The lower first range multiplies torque more, so peak engine torque is set to 344.5 Nm to preserve first-range wheel torque at the v19 setting.

## Changes in v19

- The engine's synthesized turbo whistle uses a 0.30-second spool time instead of the native 1.0-second default. The turbo level is 1.1 so the quicker whistle can be heard against the JCB recordings.

## Changes in v18

- Select gears 1 through 4 with the game's **Speed range 1?4** bindings. The 3CX starts in first. Each selected range acts as a fixed gear and is shown on the seat card. Reverse uses the selected range, so first gear gives the slowest reverse and strongest pull.
- The pull-away cue responds to pedal input while the chassis is still stationary. Its contribution fades with speed and RPM as the normal engine recording takes over. The throttle triggers a light or heavy cue when it crosses the corresponding threshold.
- **F9** shows speed in km/h, engine RPM, input pedal and the drive's reported pedal. The two percentages help check whether the input reaches the drivetrain. With DirtTownModLoader's optional Extended Luau enabled, F9 toggles a live readout while driving. The standard mod uses the game's on-screen notification for a single reading. [Extended Luau HUD API](https://github.com/veilednet/DirtTownModLoader/blob/main/docs/LUAU.md#the-loader-table)

## Changes in v17

- The JCB midrange loop is centered at 1,050 RPM. A short pull-away cue brings in the working tone as the backhoe starts to roll with throttle. A partial pedal gives a lighter cue and a deeper press gives a stronger one. The native engine loop crossfades by simulated RPM.
- The road drive uses four automatic forward ratios, 3.90, 2.85, 2.07 and 1.50. First gear, top gear, reverse and the configured speed limit carry forward from v16. The two middle gears narrow the RPM drops on upshifts.

## Changes in v16

Dirt Town's road drive derives RPM from wheel speed and gear. The 3CX plays short pitch-changing overlays from the JCB recording bank to represent engine response when the wheels are slow. This preserves the road drive's steering and torque model.

| Working situation | 3CX audio response |
| --- | --- |
| Parked, with the controls neutral | The normal idle recording plays. |
| Lifting or curling while parked | The diesel picks up slightly with active hydraulic input. An empty tool sounds lighter than a loaded lift. |
| Driving the front shovel into a pile | Throttle and cutting force bring in a more forceful rev that deepens as it loads. It also responds to a slow, sustained push under drive load with the shovel low, which covers loose material. |
| Rear digging or stabilizers taking weight | The working hydraulics bring the diesel above idle. Higher hydraulic load adds strain, with the relief hiss present at the limit. |
| Letting go, backing clear, or travelling freely | The extra working sound falls away and the engine follows its normal driving RPM, settling to idle when parked. |

JCB describes automatic return to working throttle and idle on equipped 3CX and 4CX models. Its loader operating guidance describes the engine slowing under resistance as the shovel enters the pile. [JCB Automate](https://www.youtube.com/watch?v=gOa5M8xCecw) and [JCB loading guidance](https://www.notice-facile.com/en/manual/2593894/jcb%2B3cturbo)

## Changes in v15

- The diesel sounds more loaded while the backhoe is driving against resistance. The audio mixes in measured cutting force while the driver applies throttle, so the engine can sound strained even when a pile slows the bucket and the machine nearly stops.
- Dirt Town models engine RPM separately from load. The 3CX road drive derives RPM from driven-wheel speed and the selected gear, and the engine mixer uses RPM to blend the JCB loops. Cutting resistance affects the load mix.

## Changes in v14

- The JCB midrange and high-rev recordings blend in earlier as engine revs rise when pulling away.
- The shared pump gives the front loader, rear linkage and both stabilizers a hydraulic whine. The front lift also uses the stock wheel loader's separate raise and lower sounds. Engine strain follows the commanded hydraulic effort and the relief valve hisses at high pressure.

## Changes in v13

- Three loops cut from mickyman5000's CC0 JCB recordings cover idle, midrange and high revs. The stock wheel loader starter and crawler excavator impacts carry forward from v12.
- The engine sounds more loaded while lifting the front arm, including at a standstill. A loaded shovel should produce more strain than an empty one, and the extra sound fades after the lift control is released.

## Changes in v12

- Four stock wheel loader engine loops and its starter recording give the 3CX a loader diesel sound. The loops are remapped to the 3CX's RPM range and mixed with a quiet four-cylinder layer.
- Five of the stock crawler excavator's deeper arm-pin impacts play at the existing front and rear travel stops.

## Changes in v11

- Dirt Town's engine mixer synthesizes a four-cylinder diesel sound from the backhoe's RPM and load.
- Short steel clanks play at the ends of front lift and shovel curl, plus rear swing, boom, stick, dipper extension and bucket curl. Each joint can clank again after it moves clear of its stop. The stock large bucket and 3CX Standard Shovel use the same front linkage sounds.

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

Extract Skyturns' `dirt-town-mods.zip` at the project root so `dirt-town-mods/examples/` is available. The generator copies the starter, hydraulic loops and excavator impacts from the example pack and the JCB loops and working rev cues from `scripts/jcb_3cx/audio/`.

For hydraulic or audio tuning, run `python scripts/jcb_3cx/fit_config.py . jcb_3cx_loader` and both offline checks. The workspace package uses the installed v7 meshes. The exporter currently produces different vertex counts, so the mesh rebuild below is for geometry work.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 3.6\blender.exe'
New-Item -ItemType Directory -Force -Path work,dist
& $blender -b --factory-startup --python-exit-code 1 -P scripts/jcb_3cx/build_3cx.py -- jcb_backhoe_loader_3cx_tractor.glb jcb_3cx_loader scripts
python scripts/jcb_3cx/fit_config.py . jcb_3cx_loader
python scripts/jcb_3cx/check_rig.py work/poses.json --movie
python scripts/jcb_3cx/check_physics.py
& $blender -b --factory-startup --python-exit-code 1 -P scripts/jcb_3cx/preview.py -- jcb_3cx_loader work/poses.json work
python -m zipfile -c dist/jcb-3cx-v19-dirttown.zip jcb_3cx_loader
```

The rig test reads the exported parts, checks joint centres and attachment alignment, and checks pinned ram overlap and linkage closure at one-degree intervals, including all lift and tilt combinations. The physics checks compare contact heights, check ram clearance and estimate front axle load on level ground with the boom folded. The estimates use the body masses and first-gear torque, omitting wheel mass, suspension dynamics, slip and drivetrain losses. The Blender preview uses the exported poses and packed meshes. Live ground contact and handling need a game check.

## Rear digging game check

1. Reload v27. Park on level ground with the stabilizers down and switch to Backhoe mode. Dig into the same bank with the dipper partly extended.
2. Start with a shallow bite. Pull the stick and curl together and check that the arm slows under a deep bite, still lifts a partial bucket, and releases soil when tipped.
3. Pull loose clods across the tooth shanks into the bucket and watch the joint between the teeth and floor. Compare a shallow bite with a deep bite that can create a clod wider than the opening.

## Forward climb game check

Reload v25. In range 1, stop at the foot of the same small uphill slope with the shovel clear. Release the brake and apply steady forward throttle. Listen for the whistle as the loader pulls and press F9 to read pedal and drivetrain load. Repeat on level ground with the same pedal position, then with the shovel biting into a pile and compare the cutting-force reading.

## Loaded shovel audio game check

1. Reload v32 in Mods. Turn on F9. Listen at parked idle, then drive in range 1 with the shovel clear around 1,300–1,600 RPM. Check for whirring and smooth transitions as you coast. Keep the same camera for the push.
2. Push into a bank for eight seconds near 850 RPM with almost full pedal and drive load. Compare a light bite around 2–10 kN to a deeper cut around 25–32 kN. Listen for steady diesel strain without a whistle or repeating surge.
3. Lift slightly while pushing. Release the pedal with the shovel still in dirt. Check that the sound settles as drive load drops, even with residual cut. Reverse out and accelerate clear of the pile to check the normal RPM rise.
4. Cycle the loader at a standstill and check lift sounds and relief. Repeat with the stock large bucket and the 3CX Standard Shovel.

## Uphill reverse game check

Reload version 22 in Mods. On the road where v21 struggled, point the nose downhill and stop with the shovel clear of the surface, the boom folded and the stabilizers raised. Select range 1, release the service brake, and apply reverse throttle from a full stop. Confirm that the machine pulls uphill without needing a running start. Try range 2 on the same road, then check reverse speeds on level ground with F9.

## Joystick game check

1. Reload Mods and confirm version 22. In the 3CX Controls page, assign the physical joystick to the **Right** role or rebind the shared axes to your preferred stick. Start the engine with both tools clear of the ground and the machine parked.
2. In Loader mode, move the joystick on each axis. Confirm that the front arms lift and lower and that the shovel curls and dumps.
3. Hold the joystick off center and press **Loader / Backhoe**. The rear boom and swing should wait. With one axis still held, center the other and confirm the rear still waits. Center both axes, then move the joystick again and confirm that it operates the rear boom and swing.
4. Repeat while switching back to Loader. Confirm that the keypad still works the rear tool in Backhoe mode, the arrows work the front in Loader mode, and both stabilizers work in either mode. Raise the front arms and check that shovel leveling still works.

## Audio game check

On staging3 build `6b14b4017d86`, reload Mods and confirm version 29 lists both the carrier and shovel. Start the engine, listen at idle, drive under throttle, let it settle back to idle, and shut it down. Check the diesel in the cab and from outside the machine.

In first gear on a level straight, press the throttle lightly while stationary, then repeat with a deeper press. Listen for the turbo whistle to come in during the initial throttle press and for the engine to ease into the driving loop as the backhoe rolls. Release and coast, then repeat in reverse. While moving, press F9 and compare the input pedal with drivetrain load as speed changes.

On flat ground with both tools clear and the stabilizers raised, select each range with the game's Speed range bindings and apply full throttle along a straight. Check that the seat card holds the selected range and use F9 to compare the settled speed with the corresponding nominal limit above. Repeat in reverse. Shift down before a slow push into a pile.

Drive forward on level ground with the shovel clear of dirt and note the engine sound. Approach a shallow pile at the same throttle with the shovel lip set to take a bite. Listen for an audible rise in pitch as the shovel takes a bite, followed by a deeper working tone if forward motion nearly stops. Lift out or release the throttle and listen for the strain to ease. Compare with the stock large bucket and with the 3CX Standard Shovel.

With the backhoe parked, move the front lift and tilt, rear linkage and bucket, and each stabilizer (Home/End and PageUp/PageDown). Listen for the pump on each control and the front lift's different raise and lower loops. Compare moving a stabilizer in free air with lowering it until it begins to support the chassis. The engine effort and relief hiss should be stronger under load and ease when you let the control go.

Park at idle and lift the empty front shovel using Up/Down. Listen for an audible rise in pitch during the raise and a return to idle when you release the control. Repeat with a loaded shovel and compare the amount of strain.

Fit the 3CX Standard Shovel, park with the working end clear of terrain and obstacles, and check one control at a time. Use Up/Down for front lift and Left/Right for shovel tilt. Work the rear swing with Numpad 4/6, boom with 2/8, stick with 1/7, dipper extension with 0/5, and rear bucket with 3/9. Set the other joints to give the moving part clearance so it reaches the actual stop. Expect one clank at each end. Hold the control for two more seconds, move away from the stop, and return. Check that the clank plays again only on return. Repeat the front tilt with the stock large bucket, and reload a test machine parked at a stop to verify it stays quiet until moved.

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

### Rear S70 test variant

Dirt Town's native format allows one attachment lock per vehicle. The stock
3CX and the existing sideshift item keep their front quick-lock and original
rear setup. The separate **3CX Sideshift (Rear S70)** assigns the lock to the
rear, keeps lift and curl with a fixed front shovel (loose-soil contact, not a
native fill-volume bucket), and preserves the rear hinge and control names.
**3CX S70 Digging Bucket** is its own S70 tool with a separate mesh, one cutting
body, four wear teeth and a native load volume. Additional bucket tools can
provide their own mesh, body and load table on the same S70 pin standard without
rebuilding the carrier. This does not add hydraulic tool circuits.

Build the optional package from the checked-in v32 baseline, or use a verified
v30 backup instead of `jcb_3cx_loader`:

```sh
python scripts/jcb_3cx/build_sideshift.py jcb_3cx_loader work/sideshift-s70/jcb_3cx_loader --blender /path/to/blender --rear-attachment
python scripts/jcb_3cx/check_rear_attachment.py work/sideshift-s70/jcb_3cx_loader
```

With a backup and a disposable save, reload Mods on a game build supporting
the native crawler excavator example. Order **3CX Sideshift (Rear S70)** empty
and **3CX S70 Digging Bucket** separately at the Forward Station. Park,
lower the stabilizers, select Backhoe mode, line up the rear coupler with the
tool's pins and press the game's **Attachment lock** (default **Y**). Check both
seats, curl at full retraction and extension, dig and dump, then set the teeth
on level ground and unlock. Save/reload once with the tool attached and once
with it detached. Verify the front shovel still lifts and tilts, and the original
sideshift item still swaps front attachments. Do not use the test variant as
a replacement for saved vehicles; the two are separate items. Offline preview
placement is measured from the bundled S70 example and is not an engine fit test.

## 6-in-1 front shovel

The [Denison JCB 3CX/4CX reference](https://www.denison.com.pl/en/osprzet/shovels/szufla-przednia-wielofunkcyjna-6w1-jcb-3cx-4cx/) shows a 2.30 m shell with a 2.335 m edge, a rolled back, bolt-on wear steel, and outboard hydraulic cylinders. The model uses the stock 3CX hook spacing. Fork ears are modeled; separate pallet forks are not included.

Build and stage the normal sideshift package, including **3CX 6-in-1 Shovel (Fixed Jaw)**:

```sh
python scripts/jcb_3cx/build_sideshift.py jcb_3cx_loader out/jcb_3cx_loader --blender /path/to/blender
```

Add `--clamshell-test` to include **3CX Sideshift (Powered Clamshell Test)** as a separate station vehicle. **F opens** the jaw and **R closes** it, with the original lift, tilt and rear backhoe controls still on the same keys. This experimental vehicle has a fixed front tool; it does not accept a second front attachment. It uses native jaw/soil collision and a cutting blade, not the detachable bucket's native carried-load model.

The two options are distinct because the current native format 2 guide (“What an attachment cannot be yet”) forbids joints, rams and additional bodies on a `[hooks]` item. The detachable closed shovel still uses a normal `[bucket]` load and the standard quick-coupler, like **3CX Standard Shovel**. There is no dependency or loader plug-in. Do not select the optional rear S70 carrier if testing the powered front jaw; these build flags are mutually exclusive.

Copy the staged `jcb_3cx_loader` folder into the Mods folder shown in Dirt Town and reload. Back up any existing package with that ID first. At the station, select the fixed-jaw attachment on the regular 3CX, then swap back to the standard shovel. On the separate powered test vehicle, raise the loader before opening the jaw, cycle both stops, and test the blade and jaw against loose material. The build checks manifest references, hook alignment, unchanged standard assets and ram overlap at 771 angles. A live Dirt Town fit, hydraulic and soil test is still required.
