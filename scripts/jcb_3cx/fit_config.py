from pathlib import Path
from math import cos, radians, sin
import re
import sys
import tomllib

from rig_geometry import (BAR, BUCKET_LIMITS, BUCKET_ZERO, EXTENSION, PARENTS,
                          PIVOTS, SLIDE_AXIS, bucket_frame, relative)

repo, stage=map(Path,sys.argv[1:])
base=(repo/'cc0_backhoe_mod/backhoe_loader_qc.toml').read_text(encoding='utf-8')


def block(kind, name, edits):
    global base
    pattern=rf'(\[\[{kind}\]\]\nname = "{name}"\n)(.*?)(?=\n\[|\Z)'
    match=re.search(pattern,base,re.S)
    if not match:
        raise ValueError(f'Cannot find {kind} {name}')
    raw=match[2]
    for key,value in edits.items():
        regex=rf'^{key} = (?:\[\n.*?\n\]|[^\n]*)'
        if value is None:
            raw=re.sub(regex+'\n','',raw,count=1,flags=re.M|re.S)
            continue
        raw,count=re.subn(regex,f'{key} = {value}',raw,count=1,flags=re.M|re.S)
        if not count:
            raw=f'{key} = {value}\n'+raw
    base=base[:match.start(2)]+raw+base[match.end(2):]


def shape(*boxes):
    return '[\n  '+',\n  '.join(boxes)+',\n]'


base=base.replace('name = "CC0 Backhoe Loader (Front Quick-Coupler)"','name = "3CX Backhoe Loader"')
base=base.replace('[model]','[scripts]\nstep = "loader_level.luau"\nrender = "bucket_render.luau"\n\n[model]',1)
(stage/'bucket_render.luau').write_bytes(Path(__file__).with_name('bucket_render.luau').read_bytes())
(stage/'loader_level.luau').write_bytes(Path(__file__).with_name('loader_level.luau').read_bytes())
base=base.replace('backhoe_loader_qc.mesh','jcb_3cx.mesh').replace('backhoe_rig_qc.toml','jcb_3cx_rig.toml')
base=re.sub(r'(?ms)^\[\[control\]\]\nname = "slew"\n.*?(?=^\[\[control\]\])','',base,count=1)
base=re.sub(r'(?m)^slew = "slew.value"\n','',base,count=1)
base=re.sub(r'(?m)^takes = .*\nstart = .*','takes = ["large_bucket"]\nstart = "large_bucket"',base,count=1)
base=re.sub(r'(?m)^bar = .*',f'bar = {list(BAR)}',base,count=1)
base=re.sub(r'(?m)^release = .*','release = { joint = "loader_lift", min_deg = -6 }',base,count=1)
base=re.sub(r'(?m)^radius = .*','radius = 0.55',base,count=1)
base=re.sub(r'(?m)^width = .*','width = 0.36',base,count=1)
base=re.sub(r'(?m)^suspension_freq = .*','suspension_freq = 2.6',base,count=1)
base=re.sub(r'(?m)^suspension_damping = .*','suspension_damping = 0.85',base,count=1)
# The native range box scales both the top speed and the effective ratio.
range_speeds = (1.5, 3.0, 4.5, 6.0)
max_speed = max(range_speeds)
range_shares = [speed / max_speed for speed in range_speeds]
base_gear = 1.95
# Shorter reverse gearing improves uphill pull with revs below rated at the speed limit.
reverse_gear = -2.4
# Keep first-range wheel torque at the v19 setting (530 Nm x 3.9).
engine_torque = 344.5
block('road_drive', 'drive', {'max_speed': max_speed,
                              'engine_torque': engine_torque, 'gear_ratios': str([base_gear]),
                              'reverse_ratios': str([reverse_gear]), 'range_box': 'true'})
base=base.replace('# Front loader quick-coupler bracket (takes stock forks/buckets/plow + [hooks] mod attachments)',
                  '# Retain the native stock bucket as the default. The matching shovel is also available.')

# Keep the low frame narrow between the wheels. The full-width upper
# frame clears dirt ridges that can pass beside the transmission.
block('body','chassis',{'center_of_mass':'[0.0, 0.68, 0.38]',
                        'inertia_box':'[0.84, 0.65, 1.68]', 'shape':shape(
    '{ box = [0.64, 0.22, 1.65], at = [0.0, 0.97, -0.10] }',
    '{ box = [0.43, 0.16, 1.38], at = [0.0, 0.61, -0.08] }',
    '{ box = [0.31, 0.16, 0.16], at = [0.0, 0.58, -1.60] }',
    '{ box = [0.36, 0.15, 0.27], at = [0.0, 0.64, 1.46] }',
    '{ box = [0.69, 0.67, 0.75], at = [0.0, 1.96, -0.61] }',
    '{ box = [0.41, 0.32, 0.73], at = [0.0, 1.15, 0.85] }')})
# All item positions are absolute in the rest pose. Share them with the
# packer and draw the bodies on their axes even when physics yields under load.
def moving_body(part, *boxes):
    block('body',part,{'origin':list(PIVOTS[part]),'drawn':'"joint"','shape':shape(*boxes)})


# The bare arms rest on the pin bosses. At full dump the upper bar can
# touch down first. Both bodies support weight without cutting soil.
for name in ('loader_arm','bracket'):
    block('body',name,{'bears':'true'})
moving_body('loader_arm', *(
    f'{{ box = [0.055, {h}, {d}], at = [{x}, {y}, {z}], rot_deg = [{a}, 0.0, 0.0], ground = true }}'
    for x in (.46,-.46) for h,d,y,z,a in
    ((.109,1.22,.943,1.469,33.0),(.078,.066,.204,2.606,0.0))))
moving_body('bracket',
    '{ box = [0.535, 0.034, 0.034], at = [0.0, 0.204, 2.606], ground = true }',
    '{ box = [0.59, 0.042, 0.042], at = [0.0, 0.493, 2.715], ground = true }',
    *(f'{{ box = [0.035, 0.155, 0.058], at = [{x}, 0.3485, 2.6605], rot_deg = [20.7, 0.0, 0.0], ground = true }}'
      for x in (-.35,.35)))
base=base.replace('[[body]]\nname = "backhoe_boom"', f'''[[body]]
name = "swing_post"
part = "swing_post"
mass = 125
inertia = [28.0, 25.0, 24.0]
damping = {{ linear = 0.05, angular = 1.15 }}
solver = {{ velocity_steps = 80, position_steps = 20 }}
origin = {list(PIVOTS["swing_post"])}
drawn = "joint"
shape = [
  {{ box = [0.08, 0.37, 0.10], at = [0.0, 0.83, -2.01], ground = false }},
  {{ box = [0.08, 0.06, 0.16], at = [0.0, 0.52, -2.16], ground = false }},
]

[[body]]
name = "backhoe_boom"''',1)
moving_body('backhoe_boom',
    '{ box = [0.125, 0.52, 0.18], at = [0.0, 1.05, -2.27] }',
    '{ box = [0.125, 0.70, 0.16], at = [0.0, 2.15, -2.38], rot_deg = [-15.0, 0.0, 0.0] }')
# Split the existing stick's 340 kg between the guide and sliding beam.
block('body','backhoe_stick',{'mass':210})
moving_body('backhoe_stick',
    '{ box = [0.12, 0.995, 0.13], at = [0.0, 2.45, -2.806], rot_deg = [17.0, 0.0, 0.0] }')
base=base.replace('[[body]]\nname = "backhoe_bucket"',f'''[[body]]
name = "dipper_slide"
part = "dipper_slide"
origin = {list(PIVOTS["dipper_slide"])}
drawn = "joint"
mass = 130
bears = true
shape = [
  {{ box = [0.075, 1.09, 0.070], at = [0.0, 2.17, -3.007], rot_deg = [12.55, 0.0, 0.0] }},
]

[[body]]
name = "backhoe_bucket"''',1)
# In the folded GLB the teeth point up. Trace the shell from the hinge
# around the heel to the lip in [height, depth] relative to (1, -3).
# Separate soil bodies keep cutting off every surface except the four tips.
def bucket_point(x,y,z):
    return [round(v,7) for v in bucket_frame((x,y,z))]


# Split each tooth along its original axis. The shell carries the steel
# behind the cutting tip so the whole tooth cannot pass through uncut soil.
# Let grains hit the shanks too so the teeth have no gap at the shell lip.
tooth_angle = BUCKET_ZERO - 103
tooth_x = (-.282, -.09, .09, .282)


def tooth_section(x, offset, half_length, contact):
    x,y,z = bucket_point(x, 1.788, -2.729)
    y = round(y - offset * sin(radians(tooth_angle)), 7)
    z = round(z + offset * cos(radians(tooth_angle)), 7)
    return (f'{{ box = [0.034, 0.025, {half_length}], at = [{x}, {y}, {z}], '
            f'rot_deg = [{tooth_angle}, 0.0, 0.0], {contact} }}')


profile = [[.24,-.08],[.11,-.095],[.015,.07],[-.01,.17],[.025,.31],
           [.11,.41],[.25,.465],[.40,.44],[.55,.35],[.725,.278]]
profile = [[round(v,7) for v in bucket_frame((0,y,z),(0,0,0))[1:]] for y,z in profile]
# Cheek cross-sections fitted to the v7 mesh in the transformed bucket frame.
cheek_panels = [
    (.361159, .044, 1.2919125, -2.8279234),
    (.342685, .0595, 1.2129558, -2.7977011),
    (.307297, .0495, 1.1252085, -2.7689704),
    (.286175, .0485, 1.0535148, -2.7359414),
    (.256562, .0415, .9938365, -2.6992743),
    (.20333, .033, .9463424, -2.672279),
    (.153167, .0245, .9181802, -2.6468968),
]
block('body','backhoe_bucket',{'mass':180,'cut':None,'bears':'true'})
moving_body('backhoe_bucket',
    f'{{ profile = {profile}, width = 0.70, thickness = 0.064, at = {bucket_point(0,1,-3)}, grains = true }}',
    *(f'{{ box = [0.029, {hy}, {hz}], at = [{x}, {y}, {z}], rot_deg = [56.432679,0,0], grains = true }}'
      for x in (-.323,.323) for hy,hz,y,z in cheek_panels),
    *(tooth_section(x, -.025, .055, 'grains = true') for x in tooth_x))
teeth = shape(*(tooth_section(
    x, .0525, .0275, 'grains = true, mouth = true, sharpness = 0.02, bevel = 0.025'
) for x in tooth_x))
base=base.replace('[[body]]\nname = "stabilizer_l"',f'''[[body]]
name = "bucket_teeth"
origin = {list(PIVOTS["bucket_teeth"])}
part = "bucket_teeth"
drawn = "joint"
mass = 40
cut = {{ sharpness = 0.02 }}
shape = {teeth}

[[body]]
name = "stabilizer_l"''',1)
for side,x in (('l',.52),('r',-.52)):
    block('body',f'stabilizer_{side}',{'origin':f'[{x}, 1.20, -1.69]','shape':shape(
        f'{{ box = [0.12, 0.35, 0.10], at = [{x}, 0.72, -1.71], rot_deg = [12.6, 0.0, 0.0] }}',
        f'{{ box = [0.17, 0.05, 0.14], at = [{x}, 0.37, -1.74] }}')})
    block('joint',f'stabilizer_{side}_j',{'at':f'[{x}, 1.20, -1.69]','axis':'[0.0, 0.976, 0.218]', 'min':'-0.60'})

# Yaw and pitch have different centres. The kingpost slews but does
# not pitch. Keep the two ram controls and their existing directions.
def hinge(name, child, limits, axis='[1.0, 0.0, 0.0]', start=0):
    parent=PARENTS[child]
    if parent=='body':
        parent='chassis'
    return f'''[[joint]]
name = "{name}"
kind = "hinge"
parent = "{parent}"
child = "{child}"
at = {list(PIVOTS[child])}
axis = {axis}
min_deg = {limits[0]}
max_deg = {limits[1]}
start_deg = {start}

'''


front=base.index('[[joint]]\nname = "loader_lift"')
legs=base.index('[[joint]]\nname = "stabilizer_l_j"',front)
# The GLB is folded for transport. Stop the dipper clear of the swept
# bucket. The bracket's level axis cancels the arm's rotation so its
# powered axis sets the shovel angle relative to the chassis.
base=(base[:front]
      + hinge('loader_lift','loader_arm',(-2,58),'[-1.0, 0.0, 0.0]',10)
      + f'''[[joint]]
name = "loader_tilt"
kind = "gimbal"
parent = "loader_arm"
child = "bracket"
at = {list(PIVOTS["bracket"])}
axes = [
  {{ name = "level", axis = [1.0, 0.0, 0.0], set = true, reads = "loader_lift", rod = "set" }},
  {{ name = "curl", axis = [1.0, 0.0, 0.0], min_deg = -43, max_deg = 55, hard_stops = true }},
]

'''
      + hinge('backhoe_swing','swing_post',(-85,85),'[0.0, 1.0, 0.0]')
      + hinge('backhoe_pitch','backhoe_boom',(-90,0))
      + hinge('backhoe_stick_j','backhoe_stick',(10,128),start=10)
      + f'''[[joint]]
name = "dipper_extension"
kind = "slider"
parent = "backhoe_stick"
child = "dipper_slide"
at = {list(PIVOTS['dipper_slide'])}
axis = {list(SLIDE_AXIS)}
min = 0.0
max = {EXTENSION}

'''
      + hinge('backhoe_bucket_j','backhoe_bucket',BUCKET_LIMITS,start=BUCKET_LIMITS[0])
      # Passive stops keep the edge within 0.15 mm of the shell at the tips.
      + hinge('tooth_mount','bucket_teeth',(-.05,.05))
      + base[legs:])
# Stop the plane brace at the fixed guide. A plane spanning a slider
# would lock the telescopic joint. The slide itself constrains side play.
planes=f'''[[plane]]
name = "backhoe_stick_plane"
parent = "swing_post"
child = "backhoe_stick"
at = {list(PIVOTS['backhoe_stick'])}
normal = [1.0, 0.0, 0.0]

'''
base=base.replace('[bracket]\n',planes+'[bracket]\n',1)
base=base.replace('[[control]]\nname = "bucket_ctl"', '''[[control]]
name = "extension_ctl"
label = "Dipper extension"
kind = "axis"
ends = ["retract", "extend"]
key = "Keypad 5 / Keypad 0"

[[control]]
name = "bucket_ctl"''',1)
base=base.replace('[[ram]]\nname = "ram_backhoe_bucket"', '''[[ram]]
name = "ram_dipper_extension"
joint = "dipper_extension"
pump = "hydraulics"
ask = "extension_ctl.value"
rate = 0.42
rise_s = 0.24
relief = 45000

[[ram]]
name = "ram_backhoe_bucket"''',1)
block('ram','ram_backhoe_swing',{'joint':'"backhoe_swing"','inertia':4800,
                                'rate_deg':30,'relief':22000,'rise_s':.32})
# Apply relief earlier when the working joints are driven into a load.
block('ram','ram_backhoe_boom',{'joint':'"backhoe_pitch"','inertia':5800,'rise_s':.20,'relief':72000})
block('ram','ram_backhoe_stick',{'inertia':1200,'rise_s':.20,'relief':45000})
block('ram','ram_backhoe_bucket',{'inertia':80,'rise_s':.14,'relief':32000})
block('seat','cab',{'eye':'[0.0, 2.22, -0.70]', 'fov_deg':84})
block('axle','front_axle',{'y':'0.55','z':'1.240','track':'1.884'})
block('axle','rear_axle',{'y':'0.55','z':'-0.761','track':'1.776'})
block('ram','ram_loader_lift',{'hung_reach':'2.35', 'relief':80000})
block('ram','ram_loader_tilt',{'joint':'"loader_tilt.curl"', 'relief':55000})
block('control','boom_swing_ctl',{'ends':'["left", "right"]','key':'"Keypad 6 / Keypad 4"'})
block('control','bucket_ctl',{'ends':'["curl", "dump"]','key':'"Keypad 3 / Keypad 9"'})

base += f"""
[[control]]
name = "range"
kind = "select"
positions = {range_shares}
start = 0

[[control]]
name = "speed_readout"
label = "Speed readout"
kind = "press"
key = "F9"
"""
audio_config = """
[[control]]
name = "backhoe_mode"
label = "Loader / Backhoe"
kind = "toggle"
key = "B"
stick = "right button 4"

[[control]]
name = "tool_vertical"
label = "Shared joystick up / down"
kind = "axis"
ends = ["lower", "raise"]
stick = "right y"

[[control]]
name = "tool_horizontal"
label = "Shared joystick left / right"
kind = "axis"
ends = ["curl / swing left", "dump / swing right"]
stick = "right x"

[[engine_voice]]
name = "diesel_sound"
engine = "diesel"
gain = 0.242
load_lift = 0.45
cylinders = 4
strokes = 4
ignition = "compression"
turbo = 0
spool_s = 0.30
fan = 0.45
intake = 1.8
intake_hz = 115
samples = [
  { file = "jcb_work.wav", rpm = 850 },
  { file = "jcb_mid_soft.wav", rpm = 1500, at_rpm = 1400 },
  { file = "jcb_high.wav", rpm = 2250, at_rpm = 1800 },
]
sample_gain = 0.24
sample_load_db = 18
sample_model = 0.65
sample_stretch = 1.15
start = { file = "loader_start.wav", gain = 1.0 }

[[pump_voice]]
pump = "hydraulics"
whine = false
relief = { file = "relief_valve_hiss.wav", gain = 1.0 }

[[ram_voice]]
ram = "ram_loader_lift"
hydraulic_raise = "hydraulic_raise.wav"
hydraulic_lower = "hydraulic_lower.wav"
hydraulic_gain = 0.065

[[klonk]]
name = "steel_stops"
files = [
  "jcb_rev_release.wav", "jcb_rev_release.wav",
  "jcb_launch_light.wav", "jcb_launch_light.wav",
  "jcb_hydraulic_rev.wav", "jcb_hydraulic_rev.wav",
  "jcb_hydraulic_rev.wav", "jcb_launch_heavy.wav",
  "jcb_launch_heavy.wav", "jcb_launch_heavy.wav",
  "excavator_klonk_8.wav", "excavator_klonk_8.wav", "excavator_klonk_7.wav",
  "excavator_klonk_1.wav", "excavator_klonk_2.wav", "excavator_klonk_4.wav",
]
gain = 0.45
pitch = 0.0
spread = 0.0
"""
voices = tomllib.loads(audio_config)
engine_voice = voices["engine_voice"][0]
example_audio = repo / "dirt-town-mods/examples"
klonk_files = voices["klonk"][0]["files"]
for source_dir, files in (
    (Path(__file__).with_name("audio"), [sample["file"] for sample in engine_voice["samples"]]
        + [filename for filename in klonk_files if filename.startswith("jcb_")]),
    (example_audio / "wheel_loader", [engine_voice["start"]["file"],
        voices["pump_voice"][0]["relief"]["file"], voices["ram_voice"][0]["hydraulic_raise"],
        voices["ram_voice"][0]["hydraulic_lower"]]),
    (example_audio / "crawler_excavator", [filename for filename in klonk_files if not filename.startswith("jcb_")]),
):
    for filename in dict.fromkeys(files):
        (stage / filename).write_bytes((source_dir / filename).read_bytes())
base += audio_config
(stage/'jcb_3cx.toml').write_text(base,encoding='utf-8')

manifest=(stage/'mod.toml').read_text(encoding='utf-8')
manifest=re.sub(r'(?m)^version = [0-9]+','version = 32',manifest)
if 'id = "jcb_3cx_shovel"' not in manifest:
    manifest+='\n[[item]]\nid = "jcb_3cx_shovel"\nfile = "jcb_3cx_shovel.toml"\n'
(stage/'mod.toml').write_text(manifest,encoding='utf-8')

shovel='''name = "3CX Standard Shovel"

[model]
file = "jcb_3cx_shovel.mesh"

[[body]]
name = "shell"
part = "body"
mass = 425
cut = { sharpness = 0.02 }
shape = [
  { box = [1.12, 0.03, 0.33], at = [0.0, -0.168, 0.429], grains = true },
  { box = [1.12, 0.025, 0.05], at = [0.0, -0.163, 0.809], grains = true, mouth = true, sharpness = 0.02, bevel = 0.04 },
  { box = [1.12, 0.29, 0.045], at = [0.0, 0.141, 0.124], grains = true },
  { box = [0.038, 0.29, 0.37], at = [1.10, 0.141, 0.469], grains = true },
  { box = [0.038, 0.29, 0.37], at = [-1.10, 0.141, 0.469], grains = true },
]

[hooks]
offset = [0.0, 0.0, 0.0]
bar = @BAR@
ear_x = 0.46
seat_radius = 0.058

[bucket]
half_width = 1.07
depth = 0.74
wall_height = 0.58
heap = 0.29
load_half_width = 1.06
floor_y = -0.138
back_z = 0.169
lip_z = 0.859
guard_back = [0.169, 0.431]
guard_front = [0.294, 0.426]
strike_lip = [0.859, -0.138]

[[recovery]]
body = "shell"
side = "front"
at = [0.0, 0.266, 0.204]
name = "hook"
drawn = false
'''
shovel=shovel.replace('@BAR@',str(relative(BAR,PIVOTS['bracket'])))
(stage/'jcb_3cx_shovel.toml').write_text(shovel,encoding='utf-8')
for path in stage.glob('*.toml'):
    tomllib.loads(path.read_text(encoding='utf-8'))
