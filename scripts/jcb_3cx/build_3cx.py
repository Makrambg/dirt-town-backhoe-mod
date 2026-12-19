"""Convert Kyle Burton's Sketchfab 3CX GLB into Dirt Town vehicle and bucket meshes.

Run with Blender in background mode. The pivots and component selections below
are measured against the original GLB, before its Sketchfab display transform.
"""

import argparse
from collections import Counter
from hashlib import sha256
from math import hypot, sqrt
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).parent))
from inspect_glb import connected
from model_textures import source_images

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('source',type=Path)
parser.add_argument('output',type=Path)
parser.add_argument('packer',type=Path)
parser.add_argument('--sideshift',type=Path,metavar='V30_MESH',
                    help='export a sideshift variant retaining v30 front loader and wheel geometry')
parser.add_argument('--rear-attachment', action='store_true', help='also export the rear S70 test carrier and bucket')
parser.add_argument('--clamshell-test', action='store_true', help='also export the powered front clamshell carrier')
arguments = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
source, output, packer = arguments.source, arguments.output, arguments.packer
sideshift = arguments.sideshift
if (arguments.rear_attachment or arguments.clamshell_test) and not sideshift:
    parser.error('test carriers need --sideshift')
sys.path.insert(0,str(packer))
from build_loader_graphics import BAKED, DARK, GLASS, PAINT, STEEL, Part, add, pack


from rig_geometry import (BAR, BOOM_BASE, BOOM_EYE, BOOM_WEB, COMPONENTS, CYLINDERS, LEVEL_PIN,
                          PARENTS, PIVOTS, REAR_BASE, SWING_RAMS, add_linkages, bucket_frame)

if sideshift:
    from sideshift_boom_heel import SOURCE_BOOM_SHELL, add_boom_ram_saddle, reshape_heel
    from sideshift_bucket_mount import (EYE_NECK_LENGTH, SOURCE_SADDLE, SOURCE_SLIDE_BEAM,
                                        add_barrel_eye, add_bucket_mount, add_slide_tracks,
                                        slide_color)
    from sideshift_kingpost import SOURCE_KINGPOST_CASTING, add_post
    from sideshift_geometry import (CARRIAGE_COMPONENTS, REMOVED_COMPONENTS, SIDESHIFT_SWING_RAMS,
                                    build_rear_frame, reuse_v30_parts)

WHEELS = {
    'wheel_fr': ((-.942,.55,1.240),(.49,1.24),.474,.525),
    'wheel_fl': (( .942,.55,1.240),(.49,1.24),.474,.525),
    'wheel_rr': ((-.888,.55,-.761),(.673,-.761),.652,.615),
    'wheel_rl': (( .888,.55,-.761),(.673,-.761),.652,.615),
}
SOURCE_SHA256 = 'b7cc933487428241e797e0dfac70919782ef15961224827adb917d7ea53319c6'

# Satin black painted steel, distinct from the grey trim and bare chrome rods.
CYLINDER_CASING = (36, 37, 38, 255)
CYLINDER_COLLAR = (29, 30, 31, 255)


def point_bounds(face_list, positions):
    axes=tuple(zip(*(positions[i] for i in {v for f in face_list for v in f})))
    return tuple(map(min,axes)),tuple(map(max,axes))


def component_part(index, lo, hi):
    x,y,z=((a+b)/2 for a,b in zip(lo,hi))
    if abs(x)>65 and hi[1]<137 and lo[1]<85:
        front=z>45
        yc,zc,rad=(49,124,52) if front else (67,-76,69)
        if hypot(y-yc,z-zc)<rad:
            return 'wheel_'+('f' if front else 'r')+('l' if x>0 else 'r')
    if index in COMPONENTS:
        return COMPONENTS[index]
    if lo[2]>245 and hi[1]<102:
        return 'front_bucket'
    return 'body'


def transform_point(point, name, component):
    p=tuple(v*.01 for v in point)
    if name in ('backhoe_bucket','bucket_teeth'):
        return bucket_frame(p)
    if component == 346 and p[1]<1.2:
        # Taper the bottom of the dipper into the pivot boss. The square
        # end of the static model intersects the bucket in the dump stroke.
        _,y,z=PIVOTS['backhoe_bucket']
        return (p[0],y+.36*(p[1]-y),z+.36*(p[2]-z))
    if component == 346:
        # Clearance at the closed head and along the inside guide face.
        return (p[0],p[1]-.041,p[2]-.021)
    if component in (76,150,151,387,511):
        # Narrow the pin and its retainers to pass between the wear pads.
        return add(REAR_BASE,(.73*p[0],p[1]-2.777,p[2]+3.022))
    if component == 37:
        x,y,z=p
        return (x,y,BOOM_WEB.get((round(y*1000),round(z*1000)),z))
    if component in (127,128):
        # Relieve the square ends of the arms inside the shovel ears so
        # their bottom corners clear the back plate at full dump.
        _,y,z=PIVOTS['bracket']
        if hypot(p[1]-y,p[2]-z)<.12:
            return (p[0],y+.73*(p[1]-y),z+.73*(p[2]-z))
    if name not in WHEELS:
        return p
    origin,(y,z),radius,drawn=WHEELS[name]
    factor=drawn/radius
    return (p[0],origin[1]+(p[1]-y)*factor,origin[2]+(p[2]-z)*factor)


def add_cylinders(parts):
    rows=[]
    cylinders = (*CYLINDERS[:-len(SWING_RAMS)], *SIDESHIFT_SWING_RAMS) if sideshift else CYLINDERS
    for label,parent,child,base,end,length,radius in cylinders:
        # A pinned ram reads its own parent transforms after rocker_link.
        # Both meshes point down local +Z, with their origins at the eyes.
        barrel=Part(label+'_barrel',base,parent)
        rod=Part(label+'_shaft',end,child)
        sideshift_swing = sideshift and child == 'swing_post'
        sideshift_bucket = sideshift and label == 'rear_curl'
        start = add(base, (0, 0, EYE_NECK_LENGTH)) if sideshift_bucket else base
        tube_end = add(base, (0, 0, length))
        collar_start = add(base, (0, 0, length-.055))
        sections = 24 if sideshift_swing else 16
        if sideshift:
            barrel.tube(start, tube_end, radius, BAKED, CYLINDER_CASING, sides=sections)
            barrel.tube(collar_start, tube_end, radius*1.14, BAKED, CYLINDER_COLLAR, sides=sections)
        else:
            barrel.tube(start, tube_end, radius, DARK)
            barrel.tube(collar_start, tube_end, radius*1.14, STEEL)
        rod.tube(end,add(end,(0,0,length)),radius*.50,STEEL,sides=24 if sideshift_swing else 16)
        if sideshift_swing:
            # across='y' aligns the pinned mesh's local X with vertical.
            rod.tube(add(end,(-.041,0,0)),add(end,(.041,0,0)),radius*.78,DARK)
        else:
            rod.tube(add(end,(-radius,0,0)),add(end,(radius,0,0)),radius*.88,DARK)
        if sideshift_bucket:
            add_barrel_eye(barrel, CYLINDER_CASING)
        parts.extend((barrel,rod))
        across='y' if child=='swing_post' else 'x'
        rows.append(f'[[pinned_ram]]\nbarrel = "{barrel.name}"\nrod = "{rod.name}"\nacross = "{across}"')
    return rows


def swing_mounts(frame,post):
    # The two barrels run under the fixed bottom plate. Their vertical
    # rod pins ride on a double-sided crank below the rotating kingpost.
    post.box((0,.456,-2.052),(.062,.04,.055),DARK)
    for _,_,_,base,end,_,_ in SWING_RAMS:
        frame.box(add(base,(0,.084,0)),(.05,.047,.052),DARK)
        for at,part in ((base,frame),(end,post)):
            part.tube(add(at,(0,-.065,0)),add(at,(0,.065,0)),.019,STEEL)
            for h in (-.045,.045):
                eye=add(at,(0,h,0))
                part.tube(add(eye,(0,-.009,0)),add(eye,(0,.009,0)),.041,DARK)
        for h in (-.045,.045):
            post.box(add(end,(-end[0]/2,h,0)),(abs(end[0])/2,.009,.041),DARK)
        frame.box(add(base,(0,-.007,.048)),(.035,.047,.012),DARK)


def main():
    digest=sha256(source.read_bytes()).hexdigest()
    if digest!=SOURCE_SHA256:
        raise ValueError('This component map requires the Sketchfab GLB used for this release.')
    vertices,normals,uv,components=connected(source)
    if len(components)!=671 or sum(map(len,components))!=152604:
        raise ValueError('This component map requires the original 152,604 triangle Sketchfab model.')
    color_map,glass_map=source_images(source)
    rgba=[color_map.sample(*coords) for coords in uv]
    if max(c[0] for c in rgba)<.01:
        raise ValueError('The GLB base color could not be read.')
    parts={name:Part(name,pos,PARENTS.get(name)) for name,pos in PIVOTS.items()}
    carriage = Part('sideshift_carriage', PIVOTS['swing_post'], 'body') if sideshift else None
    link_rows=list(add_linkages(parts,Part))
    parts.update({name:Part(name,v[0]) for name,v in WHEELS.items()})
    # Keep the source shovel as a separate single-body native bucket.
    bucket=Part('body',(0,0,0))
    count=Counter()
    for i,faces in enumerate(components):
        lo,hi=point_bounds(faces,vertices)
        part=component_part(i,lo,hi)
        if part is None:
            continue
        if sideshift and (i in REMOVED_COMPONENTS or i in SOURCE_SADDLE
                          or i == SOURCE_KINGPOST_CASTING
                          or part in ('stabilizer_l', 'stabilizer_r')):
            continue
        on_carriage = sideshift and i in CARRIAGE_COMPONENTS
        if on_carriage:
            part, target = carriage.name, carriage
        else:
            target = bucket if part=='front_bucket' else parts[part]
        is_window=False
        if part=='body' and lo[1]>145 and hi[1]>205 and hi[1]<278 and lo[2]>-146 and hi[2]<30:
            samples={v for t in faces for v in t}
            values=[max(glass_map.sample(*uv[v])[0],1-rgba[v][3]) for v in samples]
            is_window=sum(v>.4 for v in values)>len(values)*.62
        material=GLASS if is_window else BAKED
        count[(part,material)]+=len(faces)
        for face in faces:
            triangle=[]
            if i == 37 and any((round(vertices[j][1]*10),round(vertices[j][2]*10)) in BOOM_WEB for j in face):
                # The recessed web and inner cheeks now have different normals.
                coords=[transform_point(vertices[j],part,i) for j in face]
                color=tuple(round(255*sum(rgba[j][k] for j in face)/3) for k in range(3))
                target.triangle(BAKED,coords,(*color,255))
                continue
            for index in face:
                pos=transform_point(vertices[index],part,i)
                if part=='front_bucket':
                    pos=tuple(v-o for v,o in zip(pos,PIVOTS['bracket']))
                n=normals[index]
                if sideshift and i == SOURCE_BOOM_SHELL:
                    pos, n = reshape_heel(pos, n)
                if part in ('backhoe_bucket','bucket_teeth'):
                    n=bucket_frame(n,(0,0,0))
                length=sqrt(sum(v*v for v in n))
                n=tuple(v/length for v in n) if length>.001 else (0,1,0)
                rgb=(255,255,255) if is_window else tuple(max(0,min(255,round(v*255))) for v in rgba[index][:3])
                if sideshift and i == SOURCE_SLIDE_BEAM:
                    rgb = slide_color(rgb, n)
                triangle.append((*[v-o for v,o in zip(pos,target.origin)],*n,*rgb,255))
            target.faces[material].append(tuple(triangle))
    if len(bucket.faces[BAKED])<700 or not all(parts[n].faces for n in WHEELS):
        raise ValueError('Required wheel or shovel geometry is missing.')
    if count[('body',GLASS)]==0:
        raise ValueError('Cab glazing was not identified.')
    # Keep both attachment pins on the carrier when the shovel is removed.
    at=PIVOTS['bracket']
    carrier=parts['bracket']
    carrier.tube(add(at,(-.53,0,0)),add(at,(.53,0,0)),.033,STEEL)
    carrier.tube(add(BAR,(-.59,0,0)),add(BAR,(.59,0,0)),.045,STEEL)
    for x in (-.35,.35):
        carrier.beam(add(at,(x,0,0)),add(BAR,(x,0,0)),.035,.058,DARK)
    post=parts['swing_post']
    if not sideshift:
        swing_mounts(parts['body'],post)
    if sideshift:
        add_boom_ram_saddle(post)
        add_post(post)
    else:
        post.tube(add(BOOM_BASE,(-.10,0,0)),add(BOOM_BASE,(.10,0,0)),.046,STEEL)
        post.box(add(BOOM_BASE,(0,0,.045)),(.07,.08,.07),DARK)
    boom=parts['backhoe_boom']
    at=PIVOTS['backhoe_bucket']
    slide=parts['dipper_slide']
    slide.tube(add(at,(-.072,0,0)),add(at,(.072,0,0)),.049,DARK)
    if sideshift:
        add_bucket_mount(slide)
        add_slide_tracks(slide)
    boom.tube(add(BOOM_EYE,(-.138,0,0)),add(BOOM_EYE,(.138,0,0)),.033,STEEL)
    for side in (-1,1):
        boom.tube(add(BOOM_EYE,(side*.095,0,0)),add(BOOM_EYE,(side*.125,0,0)),.057,DARK)
        parts['loader_arm'].tube(add(LEVEL_PIN,(side*.38,0,0)),
                                 add(LEVEL_PIN,(side*.55,0,0)),.032,STEEL)
        # The ram saddle travels down the open back of the fixed channel.
        if not sideshift:
            x=side*.057
            slide.beam(add(REAR_BASE,(x,0,0)),(x,2.45,-2.997),.011,.038,DARK)
        if not sideshift:
            x=side*.067
            slide.beam((x,1.23,-3.216),(x,2.68,-2.893),.008,.055,STEEL)
        # Fixed wear pads flank the slide without blocking the saddle.
        x=side*.093
        parts['backhoe_stick'].beam((x,1.80,-3.088),(x,1.89,-3.068),.013,.09,DARK)
    vehicle=list(parts.values())
    rig=[f'[[road_wheel]]\npart = "wheel_{wheel}"\nwheel = {i}' for i,wheel in enumerate(('fr','fl','rr','rl'))]
    rig.extend(link_rows)
    rig.extend(add_cylinders(vehicle))
    if sideshift:
        reuse_v30_parts(vehicle, sideshift)
        expected = sum(len(components[i]) for i in CARRIAGE_COMPONENTS)
        if len(carriage.faces[BAKED]) != expected:
            raise ValueError('The source kingpost base was not fully transferred.')
        build_rear_frame(vehicle, carriage)
        from sideshift_finish import finish_sideshift
        from sideshift_hoses import add_sideshift_hoses
        add_sideshift_hoses(vehicle)
        finish_sideshift(vehicle)
        stem = 'jcb_3cx_sideshift'
    else:
        stem = 'jcb_3cx'
        pack(output/'jcb_3cx_shovel.mesh',[bucket])
    pack(output/f'{stem}.mesh',vehicle)
    if sideshift:
        from front_shovel import write_meshes
        write_meshes(output, vehicle, arguments.clamshell_test)
    if arguments.rear_attachment:
        from rear_attachment import CARRIER, TOOL, bucket_mesh, carrier_mesh
        pack(output/f'{CARRIER}.mesh',carrier_mesh(vehicle,bucket,Part,BAKED))
        rear = Part('body',(0,0,0))
        bucket_mesh(rear,BAKED)
        pack(output/f'{TOOL}.mesh',[rear])
    (output/f'{stem}_rig.toml').write_text('\n\n'.join(rig)+'\n',encoding='utf-8')
    print('GLB SHA-256:',digest)
    for key,n in count.items():
        print(*key,n)


if __name__=='__main__':
    main()
