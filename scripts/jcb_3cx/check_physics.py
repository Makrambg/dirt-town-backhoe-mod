"""Static checks on the 3CX item. Does not run the Dirt Town solver."""
from math import cos, dist, prod, radians, sin

from check_rig import bodies, item, joints, parts, pose, rest, rotate, shovel, tilt_axis
from rig_geometry import BOOM_EYE, BOOM_WEB, BUCKET_ZERO, CYLINDERS, PIVOTS, bucket_frame


def centroid(body):
    if 'center_of_mass' in body:
        return body['center_of_mass']
    # Approximate the profile panels by their midpoints with uniform density.
    elements = []
    for s in body['shape']:
        if 'box' in s:
            elements.append((8*prod(s['box']), s['at']))
        else:
            x,y,z = s['at']
            for a,b in zip(s['profile'],s['profile'][1:]):
                elements.append((dist(a,b)*s['width']*s['thickness'],
                                 (x,y+(a[0]+b[0])/2,z+(a[1]+b[1])/2)))
    volume = sum(v for v,_ in elements)
    return [sum(v*p[i] for v,p in elements)/volume for i in range(3)]


def axle_loads(attached):
    # Level ground, folded boom. Ignore wheel mass and drivetrain losses
    # to estimate load transfer at full first-gear torque.
    frames = pose()
    def positioned(body,part,origin):
        location,yaw,pitch = frames[part]
        local = [a-b for a,b in zip(centroid(body),origin)]
        return body['mass'], [a+b for a,b in zip(location,rotate(local,yaw,pitch))]
    masses = [positioned(b,parts[k],rest[parts[k]]) for k,b in bodies.items()]
    if attached:
        masses.append(positioned(shovel['body'][0],'bracket',(0,0,0)))
    mass = sum(m for m,_ in masses)
    y,z = [sum(m*p[i] for m,p in masses)/mass for i in (1,2)]
    drive = item['road_drive'][0]
    first_gear = drive['gear_ratios'][0]
    if drive.get('range_box'):
        ranges, = (control for control in item['control'] if control['kind'] == 'select')
        first_gear /= min(ranges['positions'])
    force = drive['engine_torque']*first_gear*drive['differential_ratio']/item['wheels']['radius']
    rear,front = sorted(a['z'] for a in item['axle'])
    static = (z-rear)/(front-rear)
    launch = static-force*y/(mass*9.81*(front-rear))
    print('Shovel', 'on' if attached else 'off', f'front load estimate {static:.1%} parked, {launch:.1%} accelerating')
    assert .35 < static < .55 and launch > .18


def lowest(shape,angle):
    _,y,z = shape['at']
    def height(y,z):
        return y*cos(angle)-z*sin(angle)
    if 'profile' in shape:
        return min(height(y+dy,z+dz) for dy,dz in shape['profile'])-shape['thickness']/2
    turn = angle+radians(shape.get('rot_deg',[0])[0])
    return height(y,z)-abs(cos(turn))*shape['box'][1]-abs(sin(turn))*shape['box'][2]


def contact():
    shell,teeth = bodies['backhoe_bucket'],bodies['bucket_teeth']
    assert {k for k,b in bodies.items() if 'cut' in b} == {'bucket_teeth'}
    assert shell['bears'] and not any(s.get('mouth') for s in shell['shape'])
    assert len(teeth['shape']) == 4 and all(s['mouth'] for s in teeth['shape'])
    assert shell['mass']+teeth['mass'] == 220
    assert max(abs(joints['tooth_mount'][k]) for k in ('min_deg','max_deg')) <= .05
    for s in teeth['shape']:
        # Tip centres measured from component 54 of the source model.
        _,dy,dz = rotate((0,0,s['box'][2]),0,radians(s['rot_deg'][0]))
        assert dist((s['at'][1]+dy,s['at'][2]+dz),bucket_frame((0,1.869,-2.75))[1:]) < .006
    shell_profile, = [s for s in shell['shape'] if 'profile' in s]
    shanks = [s for s in shell['shape'] if s.get('rot_deg') == teeth['shape'][0]['rot_deg']]
    assert len(shanks) == len(teeth['shape'])
    lip_y, lip_z = [at + end for at,end in zip(shell_profile['at'][1:],shell_profile['profile'][-1])]
    for shank,tip in zip(shanks,teeth['shape']):
        assert shank['grains'] and tip['grains']
        assert shank['at'][0] == tip['at'][0] and shank['rot_deg'] == tip['rot_deg']
        angle = radians(shank['rot_deg'][0])
        base_y,base_z = shank['at'][1:]
        lip_along = -(lip_y-base_y)*sin(angle)+(lip_z-base_z)*cos(angle)
        lip_across = (lip_y-base_y)*cos(angle)+(lip_z-base_z)*sin(angle)
        assert abs(lip_along) < shank['box'][2] and abs(lip_across) < shank['box'][1]
        assert dist(shank['at'],tip['at']) < shank['box'][2]+tip['box'][2]
    for angle in range(10,196):
        heel,edge = [min(lowest(s,radians(angle-BUCKET_ZERO)) for s in b['shape']) for b in (shell,teeth)]
        assert heel - edge <= .052  # Includes clearance at the passive tooth hinge.
        if angle < 75:
            continue
        if angle <= 100:
            assert edge-heel > .08
        if 125 <= angle <= 170:
            assert heel-edge > .015
    mouth, = [s for s in shovel['body'][0]['shape'] if s.get('mouth')]
    assert abs(mouth['at'][2]+mouth['box'][2]-shovel['bucket']['lip_z']) < 1e-6
    assert lowest(mouth,0) > min(lowest(s,0) for s in shovel['body'][0]['shape'])
    print('Bucket heel first at 75-100 degrees, tips first at 125-170 degrees')
    print('Cutting tips lead the bearing surfaces by at most 52 mm through the full curl')


def loader_contact():
    def clearance(lift,tilt):
        f = pose(loader_lift=lift,loader_tilt=tilt)
        for key in ('loader_arm','bracket'):
            b = bodies[key]
            assert b['bears'] and all(s['ground'] for s in b['shape'])
            at,_,angle = f[key]
            offset = at[1]-rotate(rest[key],0,angle)[1]
            yield offset+min(lowest(s,angle) for s in b['shape'])
    limit = item['bracket']['release']['min_deg']
    for tilt in range(tilt_axis['min_deg'], tilt_axis['max_deg'] + 1):
        assert min(clearance(10,tilt))>0
        assert max(clearance(limit,tilt))<0
    assert min(clearance(0,0))>.10
    print('Empty loader contacts level ground before release stop at all tilts')


def travel_clearance():
    frames = pose()
    tire_plane = min(axle['y'] for axle in item['axle']) - item['wheels']['radius']
    for name in ('chassis', 'stabilizer_l', 'stabilizer_r', 'backhoe_boom', 'backhoe_bucket'):
        body = bodies[name]
        at, _, pitch = frames[body['part']]
        offset = at[1] - rotate(rest[body['part']], 0, pitch)[1]
        bottom = offset + min(lowest(s, pitch) for s in body['shape'])
        assert bottom - tire_plane >= .31, (name, bottom)
    chassis = bodies['chassis']['shape']
    shoulder = [s for s in chassis if abs(.55 - s['at'][0]) <= s['box'][0]
                and abs(s['at'][2]) <= s['box'][2]]
    assert min(lowest(s, 0) for s in shoulder) - tire_plane >= .74
    print('Folded travel clearance: at least 31 cm at the chassis and rear working bodies')
    print('Chassis clears a 74 cm ridge at 55 cm off center between the axles')


def recess():
    # Project the cylinder into the rotating boom's side plane. Check the
    # inner web under the full barrel diameter including its end collar.
    radius = next(r for label,*_,r in CYLINDERS if label=='boom')*1.14
    assert dist(rest['boom_shaft'],BOOM_EYE) < 1e-6
    assert BOOM_EYE[1] > rest['dipper_barrel'][1]+.35
    origin = PIVOTS['backhoe_boom']
    for angle in range(joints['backhoe_pitch']['min_deg'],1):
        frames = pose(backhoe_pitch=angle)
        delta = [v-o for v,o in zip(frames['boom_barrel'][0],origin)]
        _,y,z = rotate(delta,0,-radians(angle))
        y,z = y+origin[1],z+origin[2]
        dy,dz = BOOM_EYE[1]-y,BOOM_EYE[2]-z
        for (height,_),depth in BOOM_WEB.items():
            clearance = ((height*.001-y)*dz-(depth-z)*dy)/dist((0,0),(dy,dz))
            assert clearance > radius, (angle,height,clearance)
    print('Boom channel clears the ram through the full pitch sweep')


if __name__ == '__main__':
    axle_loads(False)
    axle_loads(True)
    contact()
    loader_contact()
    travel_clearance()
    recess()
