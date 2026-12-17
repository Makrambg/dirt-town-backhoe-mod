from pathlib import Path
import re
import sys
import tomllib

from rig_geometry import BAR, PARENTS, PIVOTS, relative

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
        raw,count=re.subn(regex,f'{key} = {value}',raw,count=1,flags=re.M|re.S)
        if not count:
            raw=f'{key} = {value}\n'+raw
    base=base[:match.start(2)]+raw+base[match.end(2):]


def shape(*boxes):
    return '[\n  '+',\n  '.join(boxes)+',\n]'


base=base.replace('name = "CC0 Backhoe Loader (Front Quick-Coupler)"','name = "3CX Backhoe Loader"')
base=base.replace('backhoe_loader_qc.mesh','jcb_3cx.mesh').replace('backhoe_rig_qc.toml','jcb_3cx_rig.toml')
base=re.sub(r'(?ms)^\[\[control\]\]\nname = "slew"\n.*?(?=^\[\[control\]\])','',base,count=1)
base=re.sub(r'(?m)^slew = "slew.value"\n','',base,count=1)
base=re.sub(r'(?m)^takes = .*\nstart = .*','takes = ["large_bucket"]\nstart = "large_bucket"',base,count=1)
base=re.sub(r'(?m)^bar = .*',f'bar = {list(BAR)}',base,count=1)
base=re.sub(r'(?m)^release = .*','release = { joint = "loader_lift", min_deg = -17 }',base,count=1)
base=re.sub(r'(?m)^radius = .*','radius = 0.55',base,count=1)
base=re.sub(r'(?m)^width = .*','width = 0.36',base,count=1)
base=base.replace('# Front loader quick-coupler bracket (takes stock forks/buckets/plow + [hooks] mod attachments)',
                  '# Retain the native stock bucket as the default. The matching shovel is also available.')

block('body','chassis',{'shape':shape(
    '{ box = [0.64, 0.38, 1.65], at = [0.0, 0.81, -0.10] }',
    '{ box = [0.69, 0.67, 0.75], at = [0.0, 1.96, -0.61] }',
    '{ box = [0.41, 0.32, 0.73], at = [0.0, 1.15, 0.85] }')})
# All item positions are absolute in the rest pose. Share them with the
# packer and draw the bodies on their axes even when physics yields under load.
def moving_body(part, *boxes):
    block('body',part,{'origin':list(PIVOTS[part]),'drawn':'"joint"','shape':shape(*boxes)})


moving_body('loader_arm', *(
    f'{{ box = [0.07, 0.13, 1.28], at = [{x}, 0.95, 1.53], rot_deg = [33.0, 0.0, 0.0], ground = false }}'
    for x in (.46,-.46)))
moving_body('bracket',
    '{ box = [0.54, 0.16, 0.06], at = [0.0, 0.348, 2.66], rot_deg = [21.0, 0.0, 0.0], ground = false }')
base=base.replace('[[body]]\nname = "backhoe_boom"', f'''[[body]]
name = "swing_post"
part = "swing_post"
mass = 125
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
moving_body('backhoe_stick',
    '{ box = [0.12, 1.13, 0.13], at = [0.0, 2.22, -2.94], rot_deg = [14.0, 0.0, 0.0] }')
moving_body('backhoe_bucket',
    '{ box = [0.34, 0.045, 0.28], at = [0.0, 1.04, -2.87], grains = true, mouth = true }',
    '{ box = [0.34, 0.31, 0.044], at = [0.0, 1.34, -3.10], grains = true }',
    '{ box = [0.035, 0.28, 0.27], at = [0.34, 1.31, -2.87], grains = true }',
    '{ box = [0.035, 0.28, 0.27], at = [-0.34, 1.31, -2.87], grains = true }')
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
# bucket and allow the shovel to tip forward even with the arms at 58 deg.
base=(base[:front]
      + hinge('loader_lift','loader_arm',(-2,58),'[-1.0, 0.0, 0.0]',10)
      + hinge('loader_tilt','bracket',(-43,105))
      + hinge('backhoe_swing','swing_post',(-85,85),'[0.0, 1.0, 0.0]')
      + hinge('backhoe_pitch','backhoe_boom',(-90,0))
      + hinge('backhoe_stick_j','backhoe_stick',(10,128),start=10)
      + hinge('backhoe_bucket_j','backhoe_bucket',(0,120))
      + base[legs:])
block('ram','ram_backhoe_swing',{'joint':'"backhoe_swing"'})
block('ram','ram_backhoe_boom',{'joint':'"backhoe_pitch"'})
block('seat','cab',{'eye':'[0.0, 2.13, -0.57]'})
block('axle','front_axle',{'y':'0.55','z':'1.240','track':'1.884'})
block('axle','rear_axle',{'y':'0.55','z':'-0.761','track':'1.776'})
block('ram','ram_loader_lift',{'hung_reach':'2.35'})
block('control','boom_swing_ctl',{'ends':'["left", "right"]','key':'"Keypad 6 / Keypad 4"'})
block('control','bucket_ctl',{'ends':'["curl", "dump"]','key':'"Keypad 3 / Keypad 9"'})
(stage/'jcb_3cx.toml').write_text(base,encoding='utf-8')

manifest=(stage/'mod.toml').read_text(encoding='utf-8')
manifest=re.sub(r'(?m)^version = [0-9]+','version = 3',manifest)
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
  { box = [1.12, 0.03, 0.37], at = [0.0, -0.168, 0.469], grains = true, mouth = true },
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
lip_z = 0.839
guard_back = [0.169, 0.431]
guard_front = [0.294, 0.426]
strike_lip = [0.839, -0.138]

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
