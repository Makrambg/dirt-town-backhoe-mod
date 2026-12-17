"""Convert Kyle Burton's Sketchfab 3CX GLB into Dirt Town vehicle and bucket meshes.

Run with Blender in background mode. The pivots and component selections below
are measured against the original GLB, before its Sketchfab display transform.
"""

from collections import Counter
from hashlib import sha256
from math import hypot, sqrt
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).parent))
from inspect_glb import connected
from model_textures import source_images

source, output, packer = map(Path,sys.argv[sys.argv.index('--')+1:])
sys.path.insert(0,str(packer))
from build_loader_graphics import BAKED, DARK, GLASS, STEEL, Part, add, pack


from rig_geometry import (BAR, BOOM_BASE, COMPONENTS, CYLINDERS, LEVEL_PIN,
                          PARENTS, PIVOTS, add_linkages)

WHEELS = {
    'wheel_fr': ((-.942,.55,1.240),(.49,1.24),.474,.525),
    'wheel_fl': (( .942,.55,1.240),(.49,1.24),.474,.525),
    'wheel_rr': ((-.888,.55,-.761),(.673,-.761),.652,.615),
    'wheel_rl': (( .888,.55,-.761),(.673,-.761),.652,.615),
}
SOURCE_SHA256 = 'b7cc933487428241e797e0dfac70919782ef15961224827adb917d7ea53319c6'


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
    for label,parent,child,base,end,length,radius in CYLINDERS:
        # A pinned ram reads its own parent transforms after rocker_link.
        # Both meshes point down local +Z, with their origins at the eyes.
        barrel=Part(label+'_barrel',base,parent)
        rod=Part(label+'_shaft',end,child)
        barrel.tube(base,add(base,(0,0,length)),radius,DARK)
        barrel.tube(add(base,(0,0,length-.055)),add(base,(0,0,length)),radius*1.14,STEEL)
        rod.tube(end,add(end,(0,0,length)),radius*.50,STEEL)
        rod.tube(add(end,(-radius,0,0)),add(end,(radius,0,0)),radius*.88,DARK)
        parts.extend((barrel,rod))
        rows.append(f'[[pinned_ram]]\nbarrel = "{barrel.name}"\nrod = "{rod.name}"\nacross = "x"')
    return rows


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
        target=bucket if part=='front_bucket' else parts[part]
        is_window=False
        if part=='body' and lo[1]>145 and hi[1]>205 and hi[1]<278 and lo[2]>-146 and hi[2]<30:
            samples={v for t in faces for v in t}
            values=[max(glass_map.sample(*uv[v])[0],1-rgba[v][3]) for v in samples]
            is_window=sum(v>.4 for v in values)>len(values)*.62
        material=GLASS if is_window else BAKED
        count[(part,material)]+=len(faces)
        for face in faces:
            triangle=[]
            for index in face:
                pos=transform_point(vertices[index],part,i)
                if part=='front_bucket':
                    pos=tuple(v-o for v,o in zip(pos,PIVOTS['bracket']))
                n=normals[index]
                length=sqrt(sum(v*v for v in n))
                n=tuple(v/length for v in n) if length>.001 else (0,1,0)
                rgb=(255,255,255) if is_window else tuple(max(0,min(255,round(v*255))) for v in rgba[index][:3])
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
    post.tube(add(BOOM_BASE,(-.10,0,0)),add(BOOM_BASE,(.10,0,0)),.046,STEEL)
    post.box(add(BOOM_BASE,(0,0,.045)),(.07,.08,.07),DARK)
    for side in (-1,1):
        parts['loader_arm'].tube(add(LEVEL_PIN,(side*.38,0,0)),
                                 add(LEVEL_PIN,(side*.55,0,0)),.032,STEEL)
        # Bridge the original clearance between the rear ram eye and stick.
        x=side*.067
        parts['backhoe_stick'].beam((x,2.777,-3.022),(x,2.74,-2.85),.014,.042,DARK)
    vehicle=list(parts.values())
    rig=[f'[[road_wheel]]\npart = "wheel_{wheel}"\nwheel = {i}' for i,wheel in enumerate(('fr','fl','rr','rl'))]
    rig.extend(link_rows)
    rig.extend(add_cylinders(vehicle))
    pack(output/'jcb_3cx.mesh',vehicle)
    pack(output/'jcb_3cx_shovel.mesh',[bucket])
    (output/'jcb_3cx_rig.toml').write_text('\n\n'.join(rig)+'\n',encoding='utf-8')
    print('GLB SHA-256:',digest)
    for key,n in count.items():
        print(*key,n)


if __name__=='__main__':
    main()
