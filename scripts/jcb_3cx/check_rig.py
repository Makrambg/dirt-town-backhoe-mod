"""Check the packed DIGM tree and sweep the 3CX linkages without launching Dirt Town."""
from cmath import phase, rect
from math import acos, copysign, cos, dist, radians, sin
from pathlib import Path
import json
import re
import struct
import sys
import tomllib

from rig_geometry import BUCKET_ZERO, EXTENSION, PIVOTS, PARENTS, GROUPS, CYLINDERS, LINKS

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / 'jcb_3cx_loader'


def read(name):
    return tomllib.loads((MOD / name).read_text(encoding='utf-8'))


def mesh(name):
    data = (MOD / name).read_bytes()
    magic, version, nodes, prims, verts, indices = struct.unpack_from('<4s5I', data)
    assert magic == b'DIGM' and version == 4
    parents, offsets, rest = {}, {}, {}
    names = []
    for i in range(nodes):
        raw, parent, x,y,z, *q = struct.unpack_from('<32si7f', data, 24+64*i)
        key = raw.rstrip(b'\0').decode()
        assert key not in parents and -1 <= parent < i and q == [0,0,0,1]
        parents[key] = names[parent] if parent >= 0 else None
        offsets[key] = (x,y,z)
        rest[key] = tuple(a+b for a,b in zip(rest.get(parents[key], (0,0,0)), offsets[key]))
        names.append(key)
    start = 24+64*nodes
    assert len(data) == start + 20*prims + 28*verts + 4*indices + 36 + 4*prims
    drawn = set()
    for i in range(prims):
        node, slot, first, count, base = struct.unpack_from('<5I',data,start+20*i)
        assert count and count%3 == 0 and first+count <= indices
        buf = start+20*prims+28*verts+4*first
        assert base+max(struct.unpack_from(f'<{count}I',data,buf)) < verts
        drawn.add(names[node])
    return parents, offsets, rest, drawn


item = read('jcb_3cx.toml')
rig = read(item['model']['rig'])
shovel = read('jcb_3cx_shovel.toml')
parents, offsets, rest, drawn = mesh(item['model']['file'])
joints = {j['name']:j for j in item['joint']}
level_axis, tilt_axis = joints['loader_tilt']['axes']
bodies = {b['name']:b for b in item['body']}
parts = {b['name']:b['part'] for b in item['body']}
lengths = {name+'_barrel':length for name,_,_,_,_,length,_ in CYLINDERS}
_,_,_,pivot,free,lug = next(row for row in LINKS if row[0]=='rear')
rear = dict(rocker='rear_rocker',link='rear_link',carrier='backhoe_bucket',
            lug=[v-o for v,o in zip(lug[1:],PIVOTS['backhoe_bucket'][1:])],length=dist(lug,free))
linkages = [*rig['rocker_link'],rear]


def check_tree():
    by_child = {j['child']:j for j in joints.values()}
    for plane in item['plane']:
        child = plane['child']
        while child!=plane['parent']:
            joint = by_child[child]
            assert joint['kind']=='hinge' and joint['axis']==plane['normal']
            child = joint['parent']
    for body in bodies.values():
        if body.get('bears'):
            assert not {'solver','damping','cut'} & body.keys()
    assert mesh(shovel['model']['file'])[3] == {'body'}
    assert set(parts.values()) <= drawn
    for name,p in PIVOTS.items():
        assert dist(p,rest[name]) < 1e-6 and parents[name] == PARENTS.get(name)
    assert {127,128} <= GROUPS['loader_arm']
    assert not any(72 in ids for ids in GROUPS.values())
    ram_joints = set(joints) - {'tooth_mount', 'loader_tilt'}
    assert {r['joint'] for r in item['ram']} == ram_joints | {'loader_tilt.curl'}
    assert joints['loader_tilt']['kind'] == 'gimbal'
    assert (MOD / item['scripts']['step']).read_text(encoding='utf-8').strip()
    assert level_axis['set'] and level_axis['reads'] == 'loader_lift'
    assert level_axis['axis'] == [-value for value in joints['loader_lift']['axis']]
    assert tilt_axis['name'] == 'curl' and tilt_axis['axis'] == [1, 0, 0]
    for j in joints.values():
        b = bodies[j['child']]
        assert parents[b['part']] == parts[j['parent']]
        assert dist(j['at'],rest[b['part']]) < 1e-6 and j['at'] == b['origin']
        if j['kind'] == 'hinge':
            assert b['drawn'] == 'joint'
            assert j['min_deg'] <= j['start_deg'] <= j['max_deg']
    bar = [a+b for a,b in zip(rest['bracket'],shovel['hooks']['bar'])]
    assert dist(bar,item['bracket']['bar']) < 1e-6
    assert len({r['rocker'] for r in linkages}) == len(linkages) == 3
    for row in linkages:
        rocker, link, carrier = (row[k] for k in ('rocker','link','carrier'))
        assert {rocker,link,carrier} <= drawn
        assert parents[link] == rocker
        assert parents[rocker] == parents[carrier] or parents[parents[rocker]] == carrier
    for key in ('rear_rocker','rear_link'):
        assert parents[key+'_axis']==key and offsets[key+'_axis']==(1,0,0)
    assert parents['rear_curl_barrel']==parents['backhoe_bucket']==parents['rear_rocker']=='dipper_slide'
    assert abs(sum(v*v for v in joints['dipper_extension']['axis'])-1)<1e-6
    assert joints['dipper_extension']['max']==EXTENSION
    assert {r['wheel'] for r in rig['road_wheel']} == set(range(4))
    assert all(r['part'] in drawn for r in rig['road_wheel'])
    assert len(rig['pinned_ram']) == len(CYLINDERS)
    for row,(name,parent,child,base,end,_,_) in zip(rig['pinned_ram'],CYLINDERS):
        barrel,rod = row['barrel'],row['rod']
        assert row['across']==('y' if child=='swing_post' else 'x') and {barrel,rod} <= drawn
        assert (barrel,rod) == (name+'_barrel',name+'_shaft')
        assert parents[barrel]==parent and parents[rod]==child
        assert dist(rest[barrel],base)<1e-6 and dist(rest[rod],end)<1e-6


def solve(row, turn):
    # Intersect the two pin circles, taking the branch of the rest geometry.
    rocker, link, carrier = (row[k] for k in ('rocker','link','carrier'))
    arm = complex(*offsets[link][1:])
    anchor = complex(*offsets[rocker][1:])
    parent = parents[rocker]
    lug = complex(*row['lug'])
    if parents[carrier] == parent:
        separation = complex(*offsets[carrier][1:]) - anchor
        tilt = turn[carrier]
    else:
        # The levelling tie runs back to the chassis from the moving lift arm.
        lug -= complex(*offsets[parent][1:])
        separation = -anchor
        tilt = -turn[parent]
    delta = separation + lug*rect(1,tilt)
    a, b, d = abs(arm), row['length'], abs(delta)
    original = separation + lug - arm
    assert abs(abs(original)-b) < 1e-6 and abs(a-b) < d < a+b
    branch = ((separation + lug).conjugate()*arm).imag
    angle = phase(delta) + copysign(acos((a*a+d*d-b*b)/(2*a*d)), branch)
    free = rect(a,angle)
    assert abs(abs(delta-free)-b) < 1e-6
    return phase(free/arm), phase((delta-free)/original)


def rotate(point, yaw, pitch):
    x,y,z = point
    y,z = y*cos(pitch)-z*sin(pitch), y*sin(pitch)+z*cos(pitch)
    return (x*cos(yaw)+z*sin(yaw), y, z*cos(yaw)-x*sin(yaw))


def pose(**angles):
    turn, swing, slide = {}, {}, {}
    for key,j in joints.items():
        if j['kind'] == 'hinge':
            value = radians(angles.get(key,j['start_deg']))
            part = parts[j['child']]
            turn[part], swing[part] = value*j['axis'][0], value*j['axis'][1]
        elif j['kind']=='slider':
            slide[parts[j['child']]] = [angles.get(key,0)*v for v in j['axis']]
        elif key == 'loader_tilt':
            lift = joints[level_axis['reads']]
            level = radians(angles.get(level_axis['reads'], lift['start_deg'])) * level_axis['axis'][0]
            tilt = radians(angles.get(key, tilt_axis.get('start_deg', 0))) * tilt_axis['axis'][0]
            turn[parts[j['child']]] = level + tilt
    # The rocker measurements are relative to the original folded GLB.
    linkage_turn = dict(turn,backhoe_bucket=turn['backhoe_bucket']+radians(BUCKET_ZERO))
    for row in linkages:
        rocker,link = row['rocker'],row['link']
        turn[rocker],absolute = solve(row,linkage_turn)
        turn[link] = absolute - turn[rocker]
    frames = {None: ((0,0,0),0,0)}
    for part,parent in parents.items():
        origin, yaw, pitch = frames[parent]
        local = [a+b for a,b in zip(offsets[part],slide.get(part,(0,0,0)))]
        position = tuple(a+b for a,b in zip(origin,rotate(local,yaw,pitch)))
        frames[part] = position, yaw+swing.get(part,0), pitch+turn.get(part,0)
    del frames[None]
    return frames


def samples():
    for key,j in joints.items():
        if j['kind']=='slider':
            for cm in range(round(100*j['min']),round(100*j['max'])+1):
                yield {key:cm/100}
        if j['kind'] != 'hinge':
            continue
        if key == 'tooth_mount':
            yield {key:j['min_deg']}
            yield {key:j['max_deg']}
            continue
        low = item['bracket']['release']['min_deg'] if key=='loader_lift' else j['min_deg']
        for angle in range(low,j['max_deg']+1):
            if key == 'loader_lift':
                for t in range(tilt_axis['min_deg'],tilt_axis['max_deg']+1):
                    yield {key:angle,'loader_tilt':t}
            else:
                yield {key:angle}


def check_motion():
    check_tree()
    check_rear()
    ranges = {name:[] for name in lengths}
    cases = 0
    for angles in samples():
        frames = pose(**angles)
        if 'loader_lift' in angles:
            assert abs(frames['bracket'][2] - radians(angles['loader_tilt'])) < 1e-6
        for row in rig['pinned_ram']:
            span = dist(frames[row['barrel']][0], frames[row['rod']][0])
            # The fixed-length rod must stay inside the barrel without
            # poking out the far end, even at the travel stops.
            length = lengths[row['barrel']]
            assert length+.025 < span < 2*length-.025, (row,angles,span)
            ranges[row['barrel']].append(span)
        cases += 1
    print('Front shovel angle holds through lift, including rollback, dump and empty release.')
    print(cases,'poses including release. Pin distances in metres:')
    for name, spans in ranges.items():
        print(name,round(min(spans),3),round(max(spans),3))


def check_rear():
    # Compare the render script's projected pin with the independent
    # angle-based reference solution. Also vary all ancestor joints.
    script = (MOD/item['scripts']['render']).read_text()
    def vector(name):
        pair = re.search(rf'local {name}y, {name}z = ([-.\d]+), ([-.\d]+)',script)
        return complex(*map(float,pair.groups()))
    a,b,l = map(vector,'abl')
    d = b+l-a
    assert abs(a-complex(*offsets['rear_link'][1:])) < 1e-6
    joint = joints['backhoe_bucket_j']
    lo,hi = joint['min_deg'],joint['max_deg']
    assert hi-lo==185 and f', {lo}, {hi}) + {BUCKET_ZERO}' in script
    last_span = 2
    for rotation in range(lo,hi+1):
        curl = rotation+BUCKET_ZERO
        delta = b+l*rect(1,radians(curl))
        along = (abs(a)**2+abs(delta)**2-abs(d)**2)/(2*abs(delta)**2)
        across = (abs(a/delta)**2-along**2)**.5
        pin = delta*complex(along,across)
        rocker,link = solve(rear,{'backhoe_bucket':radians(curl)})
        assert abs(phase(pin/a)-rocker) < 1e-6
        assert abs(phase((delta-pin)/d)-link) < 1e-6
        for swing in (-85,0,85):
            args = dict(backhoe_swing=swing,backhoe_pitch=-55,backhoe_stick_j=128,backhoe_bucket_j=rotation)
            folded = pose(**args)
            def span(f):
                return dist(f['rear_curl_barrel'][0],f['rear_curl_shaft'][0])
            for extension in (0,EXTENSION/2,EXTENSION):
                f = pose(dipper_extension=extension,**args)
                center,yaw,pitch = f['backhoe_bucket']
                target = [u+v for u,v in zip(center,rotate((0,*rear['lug']),yaw,pitch+radians(BUCKET_ZERO)))]
                assert abs(dist(target,f['rear_link'][0])-abs(d)) < 1e-6
                assert abs(span(f)-span(folded))<1e-6
                for part in ('backhoe_bucket','rear_rocker','rear_link','rear_curl_barrel','bucket_teeth'):
                    assert abs(dist(f[part][0],folded[part][0])-extension)<1e-6
        assert span(folded)<last_span
        last_span=span(folded)
    for angle in range(86):
        f = pose(backhoe_swing=angle)
        left,right = [dist(f['swing_'+side+'_barrel'][0],f['swing_'+side+'_shaft'][0]) for side in 'lr']
        if angle:
            assert left > last_left and right < last_right
        last_left,last_right = left,right
    print('Rear linkage closure and opposing swing cylinder strokes passed')


def motion():
    # 24 fps. Interpolate joint strokes, then solve the links again per frame.
    controls = ['loader_lift','loader_tilt','backhoe_swing','backhoe_pitch',
                'backhoe_stick_j','dipper_extension','backhoe_bucket_j']
    keys = [
        (0, (2,2,0,0,10,0,-10)),
        (78, (25,24,0,-28,76,0,42)),
        (138, (25,24,0,-55,128,0,75)),
        (230, (25,24,0,-55,128,EXTENSION,75)),
        (294, (25,24,0,-55,128,EXTENSION,175)),
        (406, (25,24,0,-55,128,EXTENSION,-10)),
        (480, (25,24,32,-40,98,.55,36)),
        (556, (16,12,0,-18,54,0,12)),
        (608, (2,2,0,0,10,0,-10)),
    ]
    for (f0,a),(f1,b) in zip(keys,keys[1:]):
        for frame in range(f0,f1):
            t=(frame-f0)/(f1-f0)
            t=t*t*(3-2*t)
            yield pose(**dict(zip(controls,(x+(y-x)*t for x,y in zip(a,b)))))


if __name__ == '__main__':
    check_motion()
    if len(sys.argv)>1:
        views = {
            'carry':pose(),
            'dump':pose(loader_lift=58,loader_tilt=tilt_axis['max_deg'],backhoe_pitch=-43,
                        backhoe_stick_j=68,backhoe_bucket_j=74),
            'reach':pose(loader_lift=4,loader_tilt=4,backhoe_pitch=-55,
                         backhoe_stick_j=128,backhoe_bucket_j=55,dipper_extension=EXTENSION),
            'base':pose(backhoe_pitch=-35,backhoe_stick_j=70),
            'swing':pose(loader_lift=34,loader_tilt=18,backhoe_swing=-48,
                         backhoe_pitch=-39,backhoe_stick_j=78,backhoe_bucket_j=65),
        }
        data=dict(rams=rig['pinned_ram'],views=views)
        if '--movie' in sys.argv:
            data['motion']=list(motion())
        Path(sys.argv[1]).write_text(json.dumps(data))
