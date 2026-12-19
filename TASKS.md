# Dirt Town mod backlog

## Current project

The workspace contains the 3CX Backhoe Loader v32 and its matching shovel. The [3CX runbook](scripts/jcb_3cx/README.md) records the release behavior and the rebuild and game-check procedures.

## Active

- **3CX build command** Run `python scripts/jcb_3cx/build_package.py` from the repository root. Verified configuration generation, rig sweep and static physics on the current v32 package.

### 3CX v30 sideshift backhoe

- **Front 6-in-1 shovel** Added a 2.30 m Denison/JCB-style shovel as a separate station item, keeping the stock shovel and quick-couplers unchanged. Format 2 allows only one body on a hooked attachment, so the detachable version works as a closed bucket. The opt-in `--clamshell-test` build adds a second sideshift loader with the same model, a powered 77° jaw and F open / R close. See `scripts/jcb_3cx/README.md` for install and smoke-test instructions.

- Finish all nine sideshift cylinder casings in satin black, with darker gland collars and the same finish on the rear bucket cylinder shoulder. Match the contrast between painted steel and bare rods in the [JCB 3DX detail photos](https://www.truckscout24.com/tsp/ts-228-73-595). The rods, pivots, and concealed PowerSlide stay unchanged.

- **Concealed PowerSlide** Removed the visible barrel, sleeve, rod and pin mounts from the rear of the H-frame. The powered slider still travels 1.10 m; its ram, controls, collision bodies, swing cylinders and original bucket are unchanged. Offline build and clearance checks passed; Dirt Town play test still pending.

- **Sideshift preview cylinder** The demo left the middle sleeve at its unposed origin, making the casing and rod look disconnected at full travel. The preview now places the sleeve halfway between the two pins just like Dirt Town's native `pinned_ram`. The packed mesh and travel are unchanged. The clearance checker measures the actual packed axial extents at every millimetre of travel: at least 130 mm of sleeve overlap with both members, including at the stops. The corrected preview was checked at both extremes; no live game verification.

- **Optional v36 rear quick-coupler** The 3CX rear bucket is a separate native S70 item with its own rolled shell, sidecutters, four wear teeth, collision shapes and load volume. References: [JCB excavator bucket catalog](https://www.jcb.co.nz/media/tkallewy/backhoe-loader-attachments.pdf#page=3) and [Rhinox's 750 mm 3CX bucket photos](https://rhinox-group.com/products/jcb-3cx-digging-bucket-4b-30-750mm). The additional S70 carrier uses the rear lock and a fixed front shovel because Dirt Town allows one lock per machine. Existing vehicle IDs, meshes, controls and configuration stay unchanged when opting into v36.
- **Offline / live pending** The optional build was generated from the checked-in v32 inputs. Package references, separate meshes, exact pin pitch, standard linkage/physics and 55,125 unchanged side-shift poses passed. The tool shell clearance passed 7,056 poses in the approximate S70 preview frame. Lock alignment, digging, front shovel contact and saved/multiplayer attachment state are still untested in Dirt Town. See the [rear S70 runbook](scripts/jcb_3cx/README.md#rear-s70-test-variant).

- **Open rear-mount visual pass** Rebuilt the side-shift carriage and swing post around the existing pins, following the [JCB 3DX gallery close-up](https://www.truckscout24.com/tsp/ts-228-73-595). The cast decks wrap around a recessed hose bay and a separate lower bay with dark swing barrels and exposed rods. A red transport handle and flush pin caps distinguish the lock and pivots. Carriage hoses terminate on the carriage; no rigid mesh crosses a moving seam.
- **Offline** The rebuilt mesh preserves hierarchy, pin positions, the item and rig TOMLs, and all geometry outside the carriage, swing post and swing cylinders. Standard 7,242-pose linkage, static physics and 55,125-pose side-shift checks passed. A packed visual sweep found no surface intersections outside the seated pin areas in 171 swing and 181 boom positions. Verify the castings in-game through full swing and boom travel, including at the two side-shift stops.

- **Kingpost casting visual pass** Reshaped the two original swing-post cheeks with tapered relief bays and a lower, sloping crown instead of the straight rectangular upright. Used the [JCB kingpost service drawing](https://s6dc2dc82dd3d959c.jimcontent.com/download/version/1549525052/module/8252039315/name/JCB%203CX_4CX_214_214e_215_217%20PDF%20Service%20Manual.pdf#page=142) and [128/E5582 replacement casting photos](https://serwis-kop.pl/en/slew-swing-components/1425-kingpost-suitable-for-jcb-3cx-4cx-1997-skx864670a) for the appearance. Retained the existing pins, cylinder mount, lower casting seats and rail assembly.
- **Offline** Rebuilt and rendered the packed side-shift model. Only the original kingpost casting changed. The new profile stays inside the original bounds, with no added cast-to-boom or cast-to-carriage contacts in 181 boom positions and 171 slew positions. Pin geometry, packed hierarchy and item/rig TOMLs match the previous build.
- **Live pending for the kingpost** Through the full boom and swing travel, check the kingpost from both rear quarters for clearance and a clean transition between the two pins.

- **Boom heel visual pass** Tapered the rear outline of the moving boom into its existing hinge pin and replaced the square lift-ram support on the kingpost with a bevelled, rounded saddle. Pin centers, hardware and joint limits are unchanged.
- **Offline** Rebuilt the side-shift mesh with the checked-in carrier mesh as donor. Only the boom and swing-post geometry changed. Packed hierarchy, pin hardware, rig and generated item TOML matched; the altered heel did not add boom-to-post contacts outside the intended pin areas in 181 sampled boom positions. Blender close-ups, the standard linkage and physics checks and the side-shift clearance sweep passed.
- **Live pending for the heel** In Backhoe mode, view the heel from the rear quarter and raise and lower the boom through its range. Check that the cylinder saddle and lower hinge pin read as separate connections.

- **Photo-matched Extradig finish and pin shoulder** Reference: [extended 3CX in side profile](https://www.fymasauctions.dk/en/listing/details/10106377) and [close view of the bucket cylinder and slide](https://www.truck1.co.in/construction-machinery/backhoe-loaders/jcb-3cx-telescopic-arm-plus-four-in-one-bucket-a10816471.html). Keep the moving box yellow but replace its pale highlights and bright rails with muted ochre and narrow oiled wear faces. The bucket-cylinder pin now sits in a bevelled, swept mount with a welded foot and flush keeper. Keep the existing pin and all travel.
- **Offline** The packed geometry changes are limited to the sliding beam and rear curl barrel. Node frames, item TOML and rig TOML are identical. The visual clearance sweep found no slide-to-guide or mount-to-barrel intersections outside the seated pin area in 116 extension and 186 curl positions. Test both extension stops in Dirt Town before release.

- **Extradig bucket-ram base** Replaced the source saddle with tapered yellow ears, a steel cross-pin and a keeper, and formed the barrel eye and neck to fit between them. The mount remains on the sliding dipper at the original pin center. Visual reference: [JCB 3CX/4CX ECO, inner-box Extradig](https://www.jcb.co.nz/media/qwobn5qq/3cx-eco-brochure.pdf#page=9) and [3CX/4CX Extradig assembly detail photos](https://jcbpro.com.tr/backhoe-arm_en/extending-dipper-assembly-333-p7728-jcb-3cx-4cx-aftermarket_en/).
- **Offline** Rebuilt from the checked-in carrier mesh in Blender 4.3.2 and compared matching close-ups. The only changed packed mesh parts are the sliding dipper and rear bucket barrel; node hierarchy, origins, generated rig and machine configuration are identical. Packed mesh checks found no new bracket overlap with the fixed dipper in 116 sampled extension positions, or with the barrel at the ears in 186 sampled curl positions. The 7,242-pose rig check, static physics and 55,125-pose side-shift sweep passed.
- **Live pending for the mount** In staging3 Backhoe mode, curl and dump at full retraction, half travel and full extension; inspect from both sides to verify the pin stays seated, the eye pivots inside the ears, and the saddle clears the fixed guide.

- **v35 visual refinement** Lowered and integrated the rear road lamps into the stabilizer towers, detailed the foot pivots and wear plates, narrowed the polished rail faces, rounded the carriage web, and added clipped hydraulic runs to the boom and dipper. The hoses are separate per member so no static hose bridges a moving joint.
- **Offline** Rebuilt the side-shift mesh with Blender 4.3.2 and the checked-in carrier mesh as the donor. The packed part hierarchy and pivot bytes, generated item configuration, and rig matched the base. Rig (7,242 poses), static physics, cylinder span and side-shift clearance (55,125 poses) checks passed. Reviewed renders at both shift stops and a close side view of the hoses. Native cab glass is unchanged; the Blender preview uses an opaque glass material.
- **Live pending for this pass** On staging3, lower the stabilizers and inspect the low lamps and foot pads. Sweep to both side-shift stops, swing both ways and cycle the boom and dipper; check the hose clips, carriage and tower clearances from both sides. Inspect the cab from outside before deciding whether to build a separate interior.

- **v35 in progress** Include whole-machine sideshift paint, trim, tire and bucket finishes, and [Moscow JCB photo](https://commons.wikimedia.org/wiki/File:Moscow_JCB_3CX_goes_to_Berlin.jpg) for the exposed swing cylinders. Fit the center-mount base and pipes to the moving carriage, preserve existing motions, check rendered clearance at swing and slide limits and compare with [3CX ECO rear photo](https://commons.wikimedia.org/wiki/File:JCB_3CX_ECO_Backhoe_Loader_Rear.jpg).

- **v34 installed** Rebuilt the sideshift rear frame, clamp carriage, vertical towers, guarded lamps and feet. Removed the original swing-out beams and associated fittings. Build output is at `work/sideshift-v34/jcb_3cx_loader`. Backed up v33 to `jcb_3cx_loader-v33-before-rear-rebuild` beside mods and verified all 29 backup and installed files by SHA-256.
- **v34 offline** Only the variant mesh and manifest version changed from v33. Packed hierarchy and pivots match. Package validation, 7,242 v30 linkage poses, static physics, both swing pin spans, shift ram and 55,125 sideshift clearance poses passed.
- **v34 preview** Reviewed five Blender views from the packed mesh with raised and lowered stabilizers, centered and both stops. No old swing leg hardware visible. Live check below remains pending. Also verify the columns stay seated at full extension and the old angled legs are absent.

- **Visual research, 2026-12-19** Use the [3CX ECO brochure](https://www.jcb.co.nz/media/qwobn5qq/3cx-eco-brochure.pdf) Powerslide photo 5, kingpost hose guide photo 1 and excavator dimension H, [carriage photos](https://serwis-kop.pl/en/slew-swing-components/874-carriage-kingpost-sideshift-suitable-for-jcb-3cx-4cx-1997-skx864720a) and [service drawings B 26-1/2](https://manuals-free.com/uploads/files/2021-04/1619069260_3cx-4cx.pdf#page=127). For a future visual pass in sideshift_geometry.py, show four clamp locations and wear pads gripping the two rails, shape the transition to the swing pivot, integrate the vertical leg towers and add protected hose routing. Keep v33 travel (1.10 m) and pivots for the first comparison. Review rear and oblique views at centre and both stops with swing applied. Research only, no build changes.

- **Implemented** The original v33 test package added the 3CX Sideshift Backhoe Loader to the verified v30 carrier and Standard Shovel. The rear kingpost has 1.10 m of powered travel, carriage-mounted swing cylinders, and vertical stabilizers. Numpad 1 and 2 operate the carriage in Backhoe mode while stationary and the engine is running.
- **Build** Run `python scripts/jcb_3cx/build_sideshift.py work/install-backups/jcb_3cx_loader-v30 work/sideshift-rebuild/jcb_3cx_loader` into a fresh output directory. The v33 comparison package is at `work/sideshift-v33/jcb_3cx_loader`.
- **Offline** Blender export, package validation, Luau compilation and control mocks passed. The v30 linkage and static physics checks passed, and the variant passed mesh-to-native pivot, cylinder span and 55,125 sampled rear clearance poses. Estimated front-axle load at full launch torque was 18.6% bare and 26.9% with the Standard Shovel.
- **Previous installation** Verified all 29 installed v33 files by SHA-256. The 25 previous v30 files were verified and backed up to `jcb_3cx_loader-v30-before-sideshift` beside the profile's `mods` directory.
- **Live pending** The user will reload Mods on staging3 build 6b14b4017d86, confirm both carriers at the Forward Station, then park the sideshift carrier and lower the stabilizers. In Backhoe mode, shift to both stops, swing, dig, dump, and verify the carriage holds under load. Save off-center and reopen the save. On a copy of an existing v30 save, confirm the original carrier loads. Swap the Standard Shovel onto both machines and check lift and curl.

### Local game install reverted to v30

- **Installed** Restored v30 from its install backup. Verified all 25 installed files and all 25 files in the v32 backup by SHA-256. The v32 backup is beside the profile mods directory at jcb_3cx_loader-v32-backup.
- **Follow-up** The v33 sideshift package carries forward the v30 engine and audio.

### 3CX v32 audible idle

- **Status** Running audio load rises from a floor of 0.48 (+8.64 dB on the parked recorded layer) to the unchanged v31 response at 0.60. No changes to recordings, road gearing or steering.
- **Offline** Staging3 build 6b14b4017d86. Regenerated with fit_config.py. Package checks, Luau compile, travel stops, 7,242-pose rig sweep and static physics passed. Mock at 30, 60 and 144 Hz confirmed idle, light response, exact v31 full-drive push levels, shutdown and one hydraulic release. The initial test counted a preceding hydraulic release as a parked event. Isolating it confirmed no recurring idle hits.
- **Installed** Verified all 25 files by SHA-256. Prior v31 backed up and verified at work/install-backups/jcb_3cx_loader-v31/.
- **Live pending** Reload v32. Listen parked for five seconds, push into dirt in range 1 and release to idle. Confirm sufficient idle volume and distinct loaded sound.

### 3CX v31 working diesel loop

- **Status** The low RPM sample is a softened CC0 JCB working recording that rises with load. The synthesized engine carries idle with a quiet working loop underneath. Midrange EQ and reduced fan target forward whir. Road steering and physics unchanged.
- **Offline** Staging3 build 6b14b4017d86. Ran build_work_loops.py and fit_config.py. Source audition and spectrum check showed the midrange peak near 1,087 Hz down 12 dB. Luau compile and 30/60/144 Hz mocks passed. At 850 RPM and full drive with missing pedal, 2.4, 11.5 and 20 kN selected 72%, 81% and 89% load. Steady push, brake, reverse cut, coasting, release, travel stops, work/v31-audio/check.py, check_rig.py (7,242 poses) and check_physics.py passed.
- **Installed** All 25 files verified by SHA-256. Prior local package backed up and verified at work/install-backups/jcb_3cx_loader-v30/.
- **Live** User confirmed an improved push sound but reported a nearly silent parked engine.

### 3CX v30 continuous push audio

- **Status** v30 uses the native diesel continuously. Removed shovel and traction repeats, volume dips, climb whistle, synthetic turbo and pump whine. Preserved steering, RPM, hydraulic lift sounds and relief. F9 reads raw pedal in step only. Render uses the drive pedal or an estimate from sustained load when pedal reads zero.
- **Offline** Target staging3 build 6b14b4017d86. Ran fit_config.py, Luau compile and mocks, check_rig.py (7,242 poses), check_physics.py and work/v30-audio/check.py successfully. At 850 RPM with missing drive pedal and full drivetrain load, heard load at 0, 11.5, 18.1, 25.7 and 32.3 kN was 50%, 68%, 78%, 90% and 100%. Eight seconds under steady load with pump demand produced no extra hits at 30, 60 or 144 Hz. Brake, residual cut, lift, reverse fallback, hydraulic demand, engine off and travel stops passed.
- **Installed** All 25 local files matched the package by SHA-256. Verified prior v29 at work/install-backups/jcb_3cx_loader-v29/.
- **Live** User confirmed whistle and whine gone but still heard idle during pushes and a high whir in forward drive. Played Flower Hill Take 5 in Clip Tool and captured 11.55 s of replay output. Strong 76–78 Hz and 102 Hz components matched the idle loop. F9 reported 850 RPM, full load and pedal and 2.4 kN cut during recording, with 18.8–20 kN in nearby stationary pushes.

### 3CX v29 recorded working revs during a push

- **Goal** Make a high-load standstill push sound like the existing 1,700+ RPM driving mix, with a deeper growl as cutting force increases.

- **Status** v29 uses high-dominant mixes of the same JCB medium and high recordings at modeled pitches of 1,700 and 1,850 RPM. A weighted combination of pedal demand, drivetrain load, and cutting force selects the cue. The native low-RPM voice drops to its no-load floor while the working recording is audible. When the drive does not report pedal, sustained drivetrain load supplies the request estimate.
- **Offline** The 850 RPM mock selected the 1,700-RPM cue at 18.1 kN and the 1,850-RPM cue at 25.7 through 32.3 kN. The native voice faded down during the playing clip, partly recovered at 1,500 real RPM and took over at 1,700 real RPM. Release, light pedal and travel-stop checks passed. Package, PCM levels, script compilation, 7,242-pose rig sweep and static physics passed.
- **Installed** Local v29 installed and all 29 files verified by SHA-256. Prior v28 backed up and verified in the pre-migration workspace at `work/install-backups/jcb_3cx_loader-v28/`.
- **Feedback** Whine and a high-pitched pulse were distracting during pushes. Superseded by v30.

### 3CX v28 loaded midrange and shovel growl

- **Goal** Hear the 1,200 RPM engine tone under load even when the displayed RPM stays at idle. Increase the growl with cutting force.

- **Drive investigation** Staging3 build 6b14b4017d86 uses driven-wheel speed for road-drive RPM. The alternative wheel-drive converter has stall_rpm but lacks steerable front road wheels. F9 logged zero reported drive pedal in 16 nonzero-pedal snapshots, including at 6.0 km/h and 1,825 RPM. With the shovel pushing, the log recorded 850 RPM, 100% input pedal and drivetrain load, and cuts up to 37.7 kN.
- **Status** v28 retains the road drive and mixes the existing JCB midrange recording at a 1,200 RPM pitch during low-RPM work. Drivetrain load stands in for missing drive pedal in the render script. Cutting force adds headroom to the heard load and selects a deeper recording on heavy cuts. F9 reports the verified signed pedal input and measured load.
- **Offline** At 850 RPM, missing drive pedal and full drivetrain load, continuous heard load rose from 0.40, 0.57 and 0.62 to 0.97 and 1.00 at 0, 6.8, 10.0, 35.4 and 37.7 kN cutting force. The heavy recording played on the two strongest cuts and was 3.6 dB louder by RMS than the moderate cue. Brake, reverse, coast and 1,200 RPM handoff checks passed. Luau compile, F9, travel stops, TOML and payload checks, 7,242-pose rig sweep and static physics passed.
- **Installed** Local v28 installed and all 29 files verified by SHA-256. Prior v27 backed up and verified in the pre-migration workspace at `work/install-backups/jcb_3cx_loader-v27/`.
- **Live** With v28 loaded, the user heard the volume rise but described the dominant tone as slow idle. F9 recorded 99% pedal, 100% drivetrain load, 850 RPM, and 18.1 to 32.3 kN of cutting force during the test.

### 3CX v27 loaded engine audio and rear digging

- **Goal** Sustain engine strain during a blocked push, reduce rear digging force and improve loose-soil entry at the rear bucket.

- **Status** v27 sustains the engine audio when the drive reports zero pedal while both drivetrain load and cutting force are high. On the integrated rear bucket, stick relief drops from 56 to 45 kN m and curl from 42 to 32 kN m. The existing tooth shanks now collide with loose soil across the 88 mm gap between the scoop floor and tooth tips.
- **Replay evidence** Played Flower Hill Take 4 in the Clip Tool and saw the loader push with little travel. The nearby F9 reading logged 94% raw pedal, 0% reported drive input, 100% drivetrain load, 850 RPM, 0.2 km/h and 11.5 kN cutting force. The review session could not hear the recorded audio.
- **Offline** The Take 4 signal mock raised engine sound load to full. Throttle release, brake, lift-out and no cutting cases stayed quiet. Luau compile, travel stops, package comparison, 7,242-pose rig sweep and static physics passed, including rear grain-contact continuity.
- **Installed** Local v27 installed and all 29 files verified by SHA-256. Prior v26 backed up and verified in the pre-migration workspace at `work/install-backups/jcb_3cx_loader-v26/`.
- **Live pending** Reload v27. Repeat the Take 4 loaded push and listen for sustained engine strain. Switch to Backhoe, lower the stabilizers and make a shallow bite with the dipper extended. Pull and curl, then check whether clods pass the tooth roots, lift a partial bucket, and dump. See the [rear digging game check](scripts/jcb_3cx/README.md#rear-digging-game-check).

### 3CX v26 sustained engine strain

- **Goal** Make the whole engine sound load up under throttle against the shovel and on climbs. Keep a distinct free-running and idle sound.

- **Status** v26 tunes the continuous engine voice for stronger four-cylinder combustion and induction under pedal and resistance. The smoothed load works at idle RPM. The climb whistle plays once at onset, and the v25 drivetrain and recordings carry forward.
- **Replay evidence** Opened and played the user's Flower Hill F9 Take in the Clip Tool. The visuals show the loader working slowly at the dirt bank. The game log recorded 12.6 kN of cutting force at idle with the pedal released. Replay sound was unavailable to the review session.
- **Offline** At the same simulated 25% drive pedal and 850 RPM, final Luau mock load was 0.29 on flat ground, 0.71 on a climb, and 1.00 with 12.6 kN at the shovel. Braking and pedal release cleared traction load. Luau compile, payload comparison, 7,242-pose rig sweep and static physics passed.
- **Installed** Local v26 installed and all 29 files verified by SHA-256. Prior v25 backed up and verified in the pre-migration workspace at `work/install-backups/jcb_3cx_loader-v25/`.
- **Live** The user reported a near-idle sound during Take 4. F9 shortly after the Take recorded 94% raw pedal, 0% reported drive input, 100% drivetrain load, 11.5 kN cutting force and 850 RPM at 0.2 km/h.

### 3CX v25 forward climb and pedal-driven turbo

- **Goal** Improve forward pull on small grades and give the turbo an audible response to pedal input against the shovel or a slope.

- **Status** v25 shortens forward gearing from 1.50:1 to 1.95:1 for 30% more wheel torque at the same engine torque. Reverse and the four configured speed limits carry forward. The standalone turbo cue responds to forward throttle on a grade of about two degrees or more and to the first bite into a pile. It shares a cooldown with the loaded shovel recordings. F9 reports pedal, drive, load and cut readings.
- **Offline** Luau compile and mocks passed for stationary range-1 climb, first bite, no pedal, level ground, reverse and brakes. Transitions between climb and shovel cues respect the shared cooldown. Both speed and reverse gear settings were verified by package comparison. Rig sweep and physics passed, with 18.8% estimated front load under full forward acceleration without the shovel and 27.4% with it.
- **Installed** Local v25 installed and all 29 files verified by SHA-256. Prior v24 backed up and verified in the pre-migration workspace at `work/install-backups/jcb_3cx_loader-v24/`.
- **Live pending** Reload v25 and start in range 1 at the foot of the same climb. Apply forward throttle with the shovel clear, then repeat against the pile. See the [forward climb game check](scripts/jcb_3cx/README.md#forward-climb-game-check).

### 3CX v24 earlier shovel-load turbo

- **Goal** Make the turbo audible as the loaded diesel rev starts against the pile.
- **Scope** Shovel-push cue selection and recordings on staging3 build `6b14b4017d86` (Steam `27489676`).
- **Status** v24 adds a stronger rising turbo whistle to both shovel-push recordings, lowers the minimum measured bite from 1,200 to 600 N and brings in the stronger take at lower load. Short force dropouts hold the most recently measured resistance while the drivetrain remains loaded.
- **Offline** Both cue levels and envelopes passed PCM checks, with no clipping. Luau compile and mocks passed for moderate and hard pushes at lower measured force, brief contact loss, rapid re-entry, throttle release, lift-out, reverse and brake. All 840 no-cut audio frames matched v23 on hills. Payload, rig and static physics passed.
- **Installed** Local v24 installed and all 28 files verified by SHA-256. Prior v23 backed up and verified in the pre-migration workspace at `work/install-backups/jcb_3cx_loader-v23/`.
- **Live** The user reported the whistle was still too dependent on travel speed and that forward climb felt weak.

### 3CX v23 load-driven shovel audio

- **Goal** Hear a sustained loaded diesel tone and turbo as high throttle meets shovel resistance, including at a crawl or standstill. Preserve the v22 sound on hills.
- **Scope** 3CX render audio and recording cues on staging3 build `6b14b4017d86` (Steam `27489676`).
- **Status** v23 adds two 1.12-second loaded engine cues, with a midrange take for steady pushes and a turbo take for heavier resistance. Forward throttle and measured cutting force drive the blend. The new cues only arm while the shovel is at working height and the brake is off. A 0.20-second hold bridges a brief loss of force after a bite while the drivetrain is loaded.
- **Offline** Luau compilation and mocks passed for moderate and hard pushing, brief contact loss, rapid re-entry, throttle release, lift-out, reverse, brake and all 14 travel stops. An 840-frame no-cut test matched the v22 load and cue outputs on hills in both directions. Payload, WAV format, rig sweep and static physics passed.
- **Installed** Local v23 installed and all 28 files verified by SHA-256. The prior 26-file v22 install was backed up and verified in the pre-migration workspace at `work/install-backups/jcb_3cx_loader-v22/`.
- **Live** The user heard the improvement in engine revs but reported that the turbo whistle was inaudible while pushing into the pile.

### 3CX v22 uphill reverse pull

- **Goal** Improve reverse pull from a stop on uphill roads and retain the four native speed-range limits.
- **Scope** Native road-drive reverse ratio on staging3 build `6b14b4017d86` (Steam `27489676`).
- **Status** v22 changes the reverse ratio from 1.5:1 to 2.4:1. This multiplies reverse wheel torque by 1.6 at equal engine torque while retaining the four configured speed limits.
- **Offline** Regeneration, TOML and payload comparison, 7,242-pose rig sweep and static physics passed. Calculated engine speed at each reverse range limit is 2,000 RPM against the 2,400 RPM rating.
- **Installed** Local v22 installed and all 26 files verified by SHA-256. The prior v21 install was backed up and verified in the pre-migration workspace at `work/install-backups/jcb_3cx_loader-v21/`.
- **Live** The user confirmed that v22 works and sounds good reversing uphill and driving forward in range 1.

### 3CX v21 Loader / Backhoe joystick selector

- **Goal** Use one two-axis joystick for front lift and curl or rear boom and swing. Block hydraulic input on the selected end until the stick returns to center after a switch.
- **Scope** Native controls and 3CX step script on staging3 build `6b14b4017d86` (Steam `27489676`).
- **Status** v21 adds a Loader / Backhoe selector on B or Right joystick button 4. Right Y drives front lift or rear boom. Right X drives shovel curl or rear swing. The selected end waits for both axes to center within 8% and for its dedicated controls to be released. Rear stick, extension and curl use their dedicated bindings in Backhoe mode. Stabilizers work in both modes.
- **Offline** Regeneration and package comparison passed. The Luau mock passed routing in both directions, held stick and held keys, engine restart, seat re-entry, shovel leveling, and F9. Luau compilation, the 7,242-pose rig sweep and static physics passed.
- **Installed** Local v21 installed and all 26 files verified by SHA-256. The prior v19 install was backed up and verified in the pre-migration workspace at `work/install-backups/jcb_3cx_loader-v19/`.
- **Live** The game log recorded v21 loading and the user confirmed the joystick selector works well.

### 3CX v20 speed ranges and control feasibility

- **Goal** Set four road-drive ranges to 1.5, 3.0, 4.5 and 6.0 m/s. Check whether a direction selector and a shared front/rear joystick are possible.
- **Scope** 3CX configuration and matching native guide on staging3 build `6b14b4017d86` (Steam `27489676`).
- **Status** v20 sets the native road-drive limit to 6.0 m/s and selects 25%, 50%, 75%, or 100% in either direction. Engine peak torque is 344.5 Nm to preserve first-range wheel torque after the gearing change.
- **Offline** Regeneration, TOML and payload comparison, 7,242-pose rig sweep and physics checks passed. Estimated front-axle load under first-range acceleration is 23.4% without the shovel and 31.7% with it.
- **Control feasibility** The native road drive takes signed throttle and exposes no documented script setter or direction input. A native latched shuttle would need game support. A hydraulic step script can read a loader/backhoe toggle and send shared joystick axes only to the selected set of rams. Require the stick to return to center after mode changes before enabling movement.
- **Live pending** Reload v20 in Mods and check all four ranges with F9 on flat ground in forward and reverse. See the [audio game check](scripts/jcb_3cx/README.md#audio-game-check).

### 3CX v19 earlier turbo whistle

- **Goal** — Hear the engine's turbo whistle sooner on throttle.
- **Scope** — Native engine voice on staging3 build `6b14b4017d86` (Steam `27489676`).
- **Status** — v19 sets native turbo spool time to 0.30 seconds from the 1.0-second default and turbo level to 1.1 from 0.8.
- **Offline** — Regeneration and package comparison passed. Only turbo level and spool time differ in the item configuration. Rig sweep and physics checks passed.
- **Installed** — All 26 installed v19 files matched by SHA-256. All 26 v18 files were verified in `work/install-backups/jcb_3cx_loader-v18/`.
- **Live pending** — Reload in Mods and listen during initial throttle application and pull-away using the [audio game check](scripts/jcb_3cx/README.md#audio-game-check).

## Previous

### 3CX v18 manual gears, speed readout and immediate pedal sound

- **Goal** — Let the driver select and hold each of four gears, expose speed and pedal readings, and make the engine respond before the machine moves.
- **Scope** — Manual native road-drive range box, speed readout, and throttle audio on staging3 build `6b14b4017d86` (Steam `27489676`).
- **Status** — v18 has four manually selected native ranges using one base gear. Effective forward ratios are 3.90, 2.85, 2.07 and 1.50. Reverse follows the chosen range. Rev cues respond once pedal exceeds 6%, including at zero speed, and the supplemental audio load fades as speed or RPM builds. F9 reports speed, RPM, raw input and drive pedal on screen. Optional Extended Luau enables a live overlay with F9.
- **Offline** — Luau mocks passed for stationary pedal response, light and heavy input, reverse, roll-away fade, hydraulic and cutting cues, 14 travel stops, and the native and optional HUD paths. TOML and payload checks, 7,242-pose rig sweep and physics checks passed. The axle-load check accounts for the selected first range.
- **Installed** — All 26 installed v18 files matched by SHA-256. All 26 v17 files were verified in `work/install-backups/jcb_3cx_loader-v17/`.
- **Live pending** — Reload in Mods, try gears 1–4 via the Speed range bindings, compare the stationary pedal cue with rolling sound, and press F9 while moving. See the [audio game check](scripts/jcb_3cx/README.md#audio-game-check).

### 3CX v17 throttle pull-away and four forward gears

- **Goal** — Hear the JCB working tone as soon as the machine pulls away, with a stronger response from a deeper pedal press. Add a fourth forward gear.
- **Scope** — Pull-away audio and automatic road-drive gearing on staging3 build `6b14b4017d86` (Steam `27489676`).
- **Status** — v17 centers the midrange loop at 1,050 RPM. At the start of motion, pedal input selects a light or heavy cue and adds proportional engine load that fades as the native midrange takes over. Forward automatic ratios are 3.90, 2.85, 2.07 and 1.50.
- **Offline** — Luau mocks passed for both pull-away grades, reverse, brake, coasting, existing work cues and all travel stops. The 7,242-pose rig sweep and physics checks passed. Calculated post-shift RPM is 1,565–1,578, above the 1,275 RPM downshift threshold on all three upshifts.
- **Installed** — All 26 v17 files matched by SHA-256. All 24 v16 files were verified in `work/install-backups/jcb_3cx_loader-v16/`.
- **Live load** — The game log recorded the loader loading as v17. The user asked for manual selection and an earlier pedal response.

### 3CX v16 working rev cues

- **Goal** — Hear a modest rev lift with stationary hydraulics, a loaded pitch response during shovel resistance, and a return to idle when the work stops.
- **Scope** — Native sound and render on staging3 build `6b14b4017d86` (Steam `27489676`). Game RPM remains tied to driven-wheel speed and gear.
- **Status** — v16 uses JCB recording overlays for stationary hydraulics, resisted cutting and return to idle. Sustained slow drive load with the shovel low covers loose piles. Travel-stop impacts take priority.
- **Offline** — Luau mocks passed for stationary hydraulics, release, cutting at a standstill, sustained loose-pile push, free travel, braking and high RPM. The existing travel-stop mock, rig sweep and physics checks passed. Verified the voice list, PCM files, unchanged physical configuration and package hashes.
- **Installed** — All 24 v16 files matched by SHA-256. All 21 v15 files were verified in `work/install-backups/jcb_3cx_loader-v15/`.
- **Live load** — The game log recorded the loader loading as v16. The user requested an earlier midrange and four forward gears.

### 3CX v15 engine strain while pushing soil

- **Goal** — Hear a stronger diesel under drivetrain and cutting load, including when a pile nearly stops the machine.
- **Scope** — Render audio load on staging3 build `6b14b4017d86` (Steam `27489676`). The simulated RPM range, gearing, hydraulics and recording bank carry forward.
- **Status** — v15 mixes drivetrain load and throttle-weighted soil cutting force into the engine sound. The cutting contribution can rise even at low speed, and it fades after the shovel leaves the pile or the throttle is released.
- **Offline** — Luau mocks passed for forward and reverse cutting, coasting, free driving, pump load, all nine hydraulic joints, engine-off and all 14 travel stops. Rig sweep and physics checks passed. The sound bank and RPM mapping matched v14.
- **Installed** — All 21 v15 files matched by SHA-256. All 21 prior v14 files were verified in `work/install-backups/jcb_3cx_loader-v14/`.
- **Live** — User reported the pitch stayed the same while working and requested stationary rev-up and a more audible response under soil resistance.

### 3CX v14 earlier rev blend and hydraulic audio

- **Goal** — Blend into the higher JCB rev recordings sooner when pulling away. Hear the hydraulics on all working rams, with more strain under pressure and less when unloading.
- **Scope** — Engine crossfade, common pump, front lift recordings and render load response on staging3 build `6b14b4017d86` (Steam `27489676`).
- **Status** — v14 blends the existing JCB midrange and high recordings in at 1,200 and 1,800 RPM. All nine rams share the native pump whine and relief hiss. The front lift has stock raise and lower loops, plus the shared render load response to valve command and joint effort.
- **Offline** — Verified the three new WAVs against their stock sources. The nine-joint Luau load and release mock, all 14 travel stops, the 7,242-pose rig sweep and physics checks passed.
- **Installed** — All 21 v14 files matched by SHA-256. All 18 prior v13 files were verified in `work/install-backups/jcb_3cx_loader-v13/`.
- **Live pending** — Reload in Mods and follow the [audio game check](scripts/jcb_3cx/README.md#audio-game-check) to compare pull-away, unloaded motion, and hydraulic strain.

### 3CX v13 JCB loops and front lift engine load

- **Goal** — Use recorded JCB engine sounds and make a stationary front lift sound loaded, with more strain for a loaded shovel.
- **Scope** — Engine voice, render callback and audio assets on staging3 build `6b14b4017d86` (Steam `27489676`).
- **Status** — v13 uses three mono crossfaded loops from mickyman5000's CC0 JCB recordings. The engine mixer takes the higher of the normal engine load and the smoothed front lift demand. The lift contribution depends on the raise command and ram load.
- **Offline** — Luau mocks passed for stationary light and heavy lifts, lowering, release, normal drive load and engine-off. All 14 travel stops still passed. WAV references, the rig sweep of 7,242 poses and physics checks passed.
- **Installed** — All 18 v13 files matched by SHA-256. All 19 prior v12 files were verified in `work/install-backups/jcb_3cx_loader-v12/`.
- **Live** — User confirmed the JCB recording sounds good and asked for an earlier rev blend and hydraulic sounds across the machine.

### 3CX stock machinery audio revision

- **Goal** — Use a variation of the stock wheel loader engine and a deeper stock machinery clank for the travel stops.
- **Scope** — Engine and klonk voice assets and mix on staging3 build `6b14b4017d86` (Steam `27489676`).
- **Acceptance** — Verify sample provenance and packaging, preserve one hit per approach, then compare the sounds in-game.
- **Status** — Built v12 using the supplied Skyturns example pack. The 3CX mix uses the wheel loader's four engine loops and starter, mapped to 850–2250 RPM, plus five short, bass-heavy excavator arm-pin takes.
- **Offline** — Verified all ten 48 kHz mono PCM recordings against their sources. The travel-stop callback matches v11 byte-for-byte, and the 7,242-pose rig sweep and physics checks passed.
- **Installed** — All 19 installed v12 files matched by SHA-256. All 12 prior v11 files were verified in `work/install-backups/jcb_3cx_loader-v11/`.
- **Live** — User confirmed the v12 mix was better and asked for JCB audio and more engine strain during a stationary lift.

### 3CX v11 engine and travel-stop audio

- **Goal** — Hear the backhoe diesel at idle and under throttle, and a short metal clank when the front shovel or a rear linkage reaches either travel stop.
- **Scope** — 3CX voices, render script, audio assets and package generation on staging3 build `6b14b4017d86` (Steam `27489676`).
- **Acceptance** — The shovel curl, front lift, rear swing, boom, stick, extension and bucket curl clank once per approach to either stop. Holding a control at the stop and spawning at a stop are quiet. Confirm packaging, existing rig and physics checks, and record live game status separately.
- **Status** — Built v11 in `jcb_3cx_loader/` with a four-cylinder diesel voice and three original steel impact sounds shared across seven joints.
- **Offline** — Package and PCM verification, Luau stop simulation, the 7,242-pose rig sweep and physics checks passed.
- **Installed** — All 12 installed v11 files matched by SHA-256. All nine prior v10 files were verified in `work/install-backups/jcb_3cx_loader-v10/`.
- **Live** — User confirmed the sounds played and requested the stock audio revision.

### 3CX v10 leveling script load fix

- **Goal** — Resolve the native v9 load refusal and keep front shovel self-leveling.
- **Scope** — 3CX simulation step, generator, and generated package on staging3 build `6b14b4017d86` (Steam `27489676`). The canonical checkout is `F:/repos/dirt-town-backhoe-mod`.
- **Acceptance** — The step script is referenced and packaged, the existing rig and physics checks pass, and the game log records the mod loading.
- **Status** — Fixed the v9 refusal by packaging the required simulation step. The callback drives `loader_tilt.level` from the lift ram command. All nine installed files matched the canonical package by hash.
- **Offline** — The rig sweep passed 7,242 poses, and the physics checks passed.
- **Live load** — Reloaded in Dirt Town's Mods menu. The log recorded `mod: loaded 'jcb_3cx_loader' 10` and listed the loader at the station. Drive and shovel behavior still need the [game check](scripts/jcb_3cx/README.md#game-check).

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
