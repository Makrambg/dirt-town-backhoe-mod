"""Rebuild the Dirt Town loaders from the checked-in CC0 backhoe OBJ."""

import argparse
from collections import defaultdict
from dataclasses import dataclass, field
from math import cos, sin, tau, sqrt
from pathlib import Path
import struct


PAINT, TRIM, RUBBER, STEEL, DARK, GLASS, LAMP, BEACON, BAKED = 0, 1, 2, 3, 4, 5, 6, 7, 10
WHITE = (255, 255, 255, 255)
YELLOW = (242, 173, 28, 255)
BLACK = (42, 44, 43, 255)
IRON = (96, 100, 99, 255)
SILVER = (181, 185, 184, 255)


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def scale(vector, factor):
    return tuple(x * factor for x in vector)


def cross(a, b):
    return (a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2], a[0]*b[1] - a[1]*b[0])


def unit(v):
    return scale(v, 1 / sqrt(sum(x*x for x in v)))


def frame(a, b):
    z = unit(sub(b, a))
    up = (0, 1, 0) if abs(z[1]) < 0.96 else (0, 0, 1)
    x = unit(cross(up, z))
    return x, cross(z, x), z


@dataclass
class Part:
    name: str
    origin: tuple
    parent: str | None = None
    faces: dict = field(default_factory=lambda: defaultdict(list))

    def triangle(self, material, points, color=WHITE, normals=None):
        if normals is None:
            n = cross(sub(points[1], points[0]), sub(points[2], points[0]))
            if sum(x*x for x in n) < 1e-14:
                return
            normals = (unit(n),) * 3
        self.faces[material].append(tuple((*sub(p, self.origin), *n, *color) for p, n in zip(points, normals)))

    def quad(self, material, points, color=WHITE):
        a, b, c, d = points
        self.triangle(material, (a, b, c), color)
        self.triangle(material, (a, c, d), color)

    def box(self, at, half, material, color=WHITE, axes=((1, 0, 0), (0, 1, 0), (0, 0, 1))):
        points = []
        for signs in ((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)):
            point = at
            for axis, extent, sign in zip(axes, half, signs):
                point = add(point, scale(axis, extent * sign))
            points.append(point)
        for face in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
            self.quad(material, tuple(points[i] for i in face), color)

    def beam(self, a, b, half_x, half_y, material, color=WHITE):
        delta = sub(b, a)
        length = sqrt(sum(x*x for x in delta))
        self.box(scale(add(a, b), 0.5), (half_x, half_y, length/2), material, color, frame(a, b))

    def profile(self, a, b, outline, material, color=WHITE):
        """Extrude a convex, counterclockwise outline in the end plane."""
        x,y,_ = frame(a,b)
        rings = [[add(base,add(scale(x,u),scale(y,v))) for u,v in outline] for base in (a,b)]
        start,end = rings
        for i in range(len(outline)):
            j = (i+1) % len(outline)
            self.quad(material,(start[i],start[j],end[j],end[i]),color)
        for i in range(1,len(outline)-1):
            self.triangle(material,(start[0],start[i+1],start[i]),color)
            self.triangle(material,(end[0],end[i],end[i+1]),color)

    def tube(self, a, b, radius, material, color=WHITE, sides=16, tip_radius=None):
        x, y, _ = frame(a, b)
        for i in range(sides):
            angle, next_angle = (tau*k/sides for k in (i, i+1))
            d, e = (add(scale(x,cos(k)),scale(y,sin(k))) for k in (angle,next_angle))
            p, q = (add(a, scale(k, radius)) for k in (d, e))
            r, s = (add(b, scale(k, tip_radius or radius)) for k in (d, e))
            self.quad(material, (p, q, s, r), color)
            self.triangle(material, (a, q, p), color)
            self.triangle(material, (b, r, s), color)


def source_obj(path):
    positions, normals = [], []
    groups = defaultdict(list)
    for line in path.read_text().splitlines():
        fields = line.split()
        if not fields:
            continue
        kind, *args = fields
        if kind == 'o':
            group = args[0]
        elif kind == 'v':
            positions.append(tuple(map(float, args[:3])))
        elif kind == 'vn':
            normals.append(tuple(map(float, args)))
        elif kind == 'f':
            indices = [corner.split('/') for corner in args]
            groups[group].append((tuple(positions[int(i[0])-1] for i in indices),
                                  tuple(normals[int(i[2])-1] for i in indices)))
    return groups


def cab(part, source):
    for points, normals in source:
        if all(y < 1.0 and abs(x) < .68 for x,y,_ in points):
            part.triangle(BAKED,points,BLACK,normals)

    hood = [(-.43,-.26),(.43,-.26),(.48,-.17),(.46,.19),(.36,.26),
            (-.36,.26),(-.46,.19),(-.48,-.17)]
    part.profile((0,1.31,.16),(0,1.20,1.39),hood,PAINT)
    part.box((0,.91,.74),(.43,.11,.68),DARK)
    part.box((0,1.04,-.73),(.65,.19,.52),DARK)

    part.box((0,1.35,-0.43),(.68,.09,.63), DARK)
    part.box((0,2.67,-0.45),(.70,.075,.68), BAKED,YELLOW)
    part.box((0,2.75,-0.45),(.59,.025,.59), DARK)
    part.box((0,1.47,-0.46),(.66,.09,.60), BAKED,YELLOW)
    part.box((0,1.38,1.44),(.38,.17,.055), DARK)
    for y in (1.29,1.34,1.39,1.44,1.49):
        part.box((0,y,1.501),(.32,.009,.012), BAKED,IRON)
    part.box((0,1.57,0.12),(.45,.095,.15), DARK)
    part.box((0,1.68,-0.58),(.21,.08,.23), DARK)
    part.beam((0,1.71,-0.77),(0,2.08,-0.72),.21,.055, DARK)
    for sign in (-1,1):
        x = sign*.63
        part.box((sign*.421,1.41,.84),(.025,.073,.40),DARK)
        part.box((sign*.462,1.44,.68),(.012,.017,.19),BAKED,YELLOW)
        for y in (1.365,1.39,1.415):
            part.box((sign*.45,y,.99),(.013,.005,.14),BAKED,IRON)
        for i in range(6):
            a,b = (tau*k/24 for k in (3+i,4+i))
            p,q = ((sign*.795,.639+.684*sin(t),-.629+.684*cos(t)) for t in (a,b))
            part.beam(p,q,.32,.052,PAINT)
        part.box((sign*.76,1.10,-1.19),(.30,.055,.17),DARK)
        part.beam((x,1.49,.20),(x,2.62,.12),.036,.042, DARK)
        part.beam((x,1.49,-1.05),(x,2.62,-1.02),.038,.042, DARK)
        part.box((x,2.06,-.48),(.03,.54,.028), DARK)
        part.box((x,1.57,-.46),(.03,.032,.60), DARK)
        part.box((x,2.60,-.46),(.03,.027,.60), DARK)
        part.box((sign*.65,2.10,-.18),(.007,.47,.25), GLASS)
        part.box((sign*.65,2.10,-.75),(.007,.47,.242), GLASS)
        part.box((sign*.675,1.77,-.27),(.02,.018,.075), BAKED,SILVER)
        part.box((sign*.89,.64,-.10),(.19,.035,.23), DARK)
        part.box((sign*.83,.87,-.10),(.15,.032,.22), DARK)
        part.box((sign*.75,1.10,-.10),(.10,.033,.20), DARK)
        part.box((sign*.46,1.40,1.39),(.09,.07,.07), DARK)
        part.box((sign*.46,1.40,1.466),(.065,.049,.008), LAMP)
        part.box((sign*.55,2.61,-1.12),(.09,.055,.04), DARK)
        part.box((sign*.55,2.61,-1.158),(.066,.032,.008), BAKED,(208,52,32,255))
        part.beam((sign*.62,2.38,.10),(sign*.91,2.43,.20),.018,.018, DARK)
        part.box((sign*.92,2.43,.20),(.067,.10,.03), DARK)
        part.box((sign*.92,2.43,.168),(.055,.078,.005), BAKED,SILVER)
        part.box((sign*.54,1.40,-1.70),(.17,.18,.15), BAKED,YELLOW)
    part.beam((0,1.57,.196),(0,2.61,.12),.596,.011, GLASS)
    part.beam((0,1.57,-1.048),(0,2.61,-1.02),.595,.011, GLASS)
    part.tube((.44,1.50,.49),(.44,2.29,.49),.047, DARK)
    part.tube((.44,2.29,.49),(.44,2.29,.56),.047, DARK)
    part.tube((-.44,2.73,-.84),(-.44,2.87,-.84),.073, BEACON)


def make_wheel(name, origin, source):
    part = Part(name, origin)
    sign = 1 if origin[0] > 0 else -1
    rear = origin[2] < 0
    old_radius, new_radius = (.70,.55) if rear else (.58,.55)
    for points, normals in source:
        moved = []
        for point in points:
            dx, dy, dz = sub(point, origin)
            moved.append(add(origin, (dx*(.85 if rear else .74),dy*new_radius/old_radius,dz*new_radius/old_radius)))
        part.triangle(RUBBER, moved, normals=normals)
    for i in range(24):
        angle = tau*i/24
        for side in (-1,1):
            a = angle + side*.095
            radial = (0,cos(a),sin(a))
            along = (0,-sin(a),cos(a))
            at = add(add(origin,scale(radial,.575)),(side*.115,0,0))
            ax = unit(add((1,0,0),scale(along,side*.54)))
            part.box(at,(.120,.045,.023),RUBBER,axes=(ax,cross(radial,ax),radial))
    outer = add(origin,(sign*(.295 if rear else .266),0,0))
    part.tube(add(outer,(-sign*.10,0,0)),outer,.28 if rear else .247,BAKED,YELLOW,sides=28)
    part.tube(outer,add(outer,(sign*.026,0,0)),.143,DARK)
    for i in range(8):
        a = tau*i/8
        p = add(outer,(sign*.02,.104*cos(a),.104*sin(a)))
        part.tube(p,add(p,(sign*.023,0,0)),.019,STEEL,sides=6)
    return part


def shovel(part, width, floor_y, lip_z, back_z, height, digging=False):
    floor = floor_y-.035
    top = floor_y+height
    part.box((0,floor,(lip_z+back_z)/2),(width,.035,(lip_z-back_z)/2), BAKED,IRON)
    part.box((0,(floor_y+top)/2,back_z),(width,height/2,.045), DARK)
    for side in (-1,1):
        x = side*width
        part.box((x,(floor_y+top)/2,(lip_z+back_z)/2),(.038,height/2,(lip_z-back_z)/2), BAKED,IRON)
        part.beam((x+side*.025,top,back_z+.04),(x+side*.025,floor_y+.10,lip_z-.04),.028,.04, DARK)
    part.box((0,floor_y-.013,lip_z),(width+.023,.028,.052), STEEL)
    for i in range(5 if digging else 8):
        count = 4 if digging else 7
        x = width*.84*(2*i/count-1)
        part.box((x,floor_y-.019,lip_z+.07),(.045 if digging else .059,.028,.086),STEEL)


def cylinders(clamshell):
    pivot_z = 2.12 if clamshell else 2.42
    rows = [
        ('loader_l', 'body', 'loader_arm', (.47,.94,.98), (.51,1.10,1.67), .40, .061),
        ('loader_r', 'body', 'loader_arm', (-.47,.94,.98), (-.51,1.10,1.67), .40, .061),
        ('curl', 'loader_arm', 'front_blade' if clamshell else 'bracket',
         (0,1.35,1.37), (0,.71,pivot_z-.04), .53, .063),
        ('boom', 'body', 'backhoe_boom', (0,1.12,-1.47), (0,2.14,-1.99), .57, .086),
        ('stick', 'backhoe_boom', 'backhoe_stick', (0,2.05,-1.99), (0,2.62,-2.36), .37, .064),
    ]
    if clamshell:
        rows.extend([
            ('jaw_l', 'front_blade', 'front_jaw', (.94,.37,2.19), (.94,.67,2.67), .29, .039),
            ('jaw_r', 'front_blade', 'front_jaw', (-.94,.37,2.19), (-.94,.67,2.67), .29, .039),
        ])
    return rows


def cylinder_parts(parts, clamshell):
    for name,parent,child,base,end,length,radius in cylinders(clamshell):
        base_node = Part(name+'_base',base,parent)
        end_node = Part(name+'_end',end,child)
        barrel = Part(name+'_barrel',base)
        shaft = Part(name+'_shaft',end)
        barrel.tube(base,add(base,(0,0,length)),radius,DARK)
        barrel.tube(add(base,(0,0,length-.063)),add(base,(0,0,length)),radius*1.14,BAKED,IRON)
        shaft.tube(end,add(end,(0,0,1)),radius*.47,STEEL)
        parts += [base_node,end_node,barrel,shaft]


def write_rig(path, clamshell):
    rows = ['# Road wheels and working hydraulic cylinders. Generated by build_loader_graphics.py.']
    for index,name in enumerate(('fr','fl','rr','rl')):
        rows += ['', '[[road_wheel]]', f'part = "wheel_{name}"', f'wheel = {index}']
    for name,_,_,_,_,length,_ in cylinders(clamshell):
        rows += ['', '[[cylinder]]', f'base = "{name}_base"', f'end = "{name}_end"',
                 f'barrel = "{name}_barrel"', f'shaft = "{name}_shaft"',
                 f'barrel_length_m = {length}', 'pin_axis = [1.0, 0.0, 0.0]']
    path.write_text('\n'.join(rows)+'\n',encoding='utf-8')


def build_vehicle(source, clamshell):
    root = Part('body',(0,0,0))
    cab(root, source['body'])
    parts = [root]
    for n, x, y, z in (('fl',.765,.562,1.15),('fr',-.765,.562,1.15),('rl',.765,.639,-.629),('rr',-.765,.639,-.629)):
        parts.append(make_wheel('wheel_'+n,(x,y,z),source['wheel_'+n]))
    arm = Part('loader_arm',(0,1.65,1.08),'body')
    boom = Part('backhoe_boom',(0,.92,-1.58),'body')
    stick = Part('backhoe_stick',(0,2.86,-2.12),'backhoe_boom')
    parts += [arm,boom,stick]
    pivot_z = 2.12 if clamshell else 2.42
    for s in (-1,1):
        x = s*.63
        arm.beam((x,1.65,1.08),(x,1.03,1.62),.095,.126,PAINT)
        arm.beam((x,1.03,1.62),(x,.58,pivot_z),.09,.095,PAINT)
        arm.tube((x-s*.10,.58,pivot_z),(x+s*.11,.58,pivot_z),.105,DARK)
    arm.tube((-.66,1.06,1.60),(.66,1.06,1.60),.097,PAINT)
    boom.beam((0,.93,-1.58),(0,1.91,-1.75),.19,.175,PAINT)
    boom.beam((0,1.88,-1.75),(0,2.86,-2.12),.146,.155,PAINT)
    boom.tube((-.21,2.86,-2.12),(.21,2.86,-2.12),.153,DARK)
    stick.beam((0,2.86,-2.12),(0,1.32,-2.55),.125,.141,PAINT)
    stick.tube((-.162,1.32,-2.55),(.162,1.32,-2.55),.101,DARK)

    for side,x in (('l',.55),('r',-.55)):
        root.box((x,1.36,-1.70),(.133,.217,.132),PAINT)
        foot = Part('stabilizer_'+side,(x,1.15,-1.70),'body')
        foot.box((x,1.10,-1.70),(.074,.455,.072),STEEL)
        foot.box((x,.68,-1.70),(.10,.245,.102),DARK)
        foot.box((x,.413,-1.70),(.14,.045,.145),DARK)
        parts.append(foot)

    if clamshell:
        blade = Part('front_blade',(0,.58,2.12),'loader_arm')
        jaw = Part('front_jaw',(0,.78,2.38),'front_blade')
        blade.box((0,.34,2.25),(1.25,.44,.10),DARK)
        blade.box((0,-.074,2.363),(1.26,.028,.066),STEEL)
        blade.tube((-1.24,.78,2.38),(1.24,.78,2.38),.053,STEEL)
        jaw.box((0,.012,2.66),(1.25,.057,.32),BAKED,IRON)
        jaw.box((0,-.013,2.979),(1.265,.032,.055),STEEL)
        for s in (-1,1):
            x = s*1.21
            jaw.box((x,.32,2.66),(.04,.31,.32),DARK)
            jaw.beam((x,.75,2.38),(x,.11,2.93),.055,.084,BAKED,IRON)
        for i in range(8):
            jaw.box(((i-3.5)*.303,-.014,3.015),(.064,.029,.077),STEEL)
        parts += [blade,jaw]
    else:
        bracket = Part('bracket',(0,.58,pivot_z),'loader_arm')
        bracket.box((0,.61,pivot_z),(.54,.20,.092),DARK)
        bracket.tube((-.61,.85,pivot_z+.03),(.61,.85,pivot_z+.03),.049,STEEL)
        bucket = Part('backhoe_bucket',(0,1.32,-2.55),'backhoe_stick')
        # Rear fixed bucket. Rotate its tool-space geometry half a turn around y.
        tool = Part('tool',(0,0,0))
        shovel(tool,.42,-.42,.42,-.10,.48,digging=True)
        for material, triangles in tool.faces.items():
            for tri in triangles:
                pos = [add(bucket.origin,(-v[0],v[1],-v[2])) for v in tri]
                normals = [(-v[3],v[4],-v[5]) for v in tri]
                bucket.triangle(material,pos,tri[0][6:],normals)
        parts += [bracket,bucket]
    cylinder_parts(parts,clamshell)
    return parts


def pack(path, parts):
    """Write DIGM v4 indexed parts, including its material-area table."""
    nodes, primitives, vertices, indices, areas = [], [], [], [], []
    by_name = {part.name: number for number,part in enumerate(parts)}
    for part in parts:
        parent = by_name.get(part.parent, -1)
        origin = part.origin if parent < 0 else sub(part.origin, parts[parent].origin)
        nodes.append(struct.pack('<32si7f',part.name.encode(),parent,*origin,0,0,0,1))
        for material, faces in sorted(part.faces.items()):
            base = len(vertices)
            lookup = {}
            first = len(indices)
            for face in faces:
                for vert in face:
                    if vert not in lookup:
                        lookup[vert] = len(lookup)
                        vertices.append(struct.pack('<6f4B',*vert))
                    indices.append(lookup[vert])
            primitives.append(struct.pack('<5I',by_name[part.name],material,first,len(indices)-first,base))
            areas.append(0 if material == PAINT else -1)
    header = struct.pack('<4s5I',b'DIGM',4,len(nodes),len(primitives),len(vertices),len(indices))
    # DIGM v4 requires an area table even for baked-only meshes.
    footer = struct.pack('<I32s',1,b'body') + struct.pack(f'<{len(areas)}i',*areas)
    payload = b''.join([header,*nodes,*primitives,*vertices,struct.pack(f'<{len(indices)}I',*indices),footer])
    assert len(parts) <= 1024 and len(primitives) <= 2048 and len(payload) <= 16*1024**2
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(payload)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repository',type=Path,nargs='?',default=Path(__file__).resolve().parents[1])
    parser.add_argument('--output',type=Path,help='Build into a staging directory')
    args = parser.parse_args()
    root = args.output or args.repository
    obj = source_obj(args.repository / 'source_obj/backhoe_loader.obj')
    for clamshell,suffix in ((True,''),(False,'_qc')):
        pack(root / f'cc0_backhoe_mod/backhoe_loader{suffix}.mesh',build_vehicle(obj,clamshell))
        write_rig(root / f'cc0_backhoe_mod/backhoe_rig{suffix}.toml',clamshell)
    attachments = root / 'attachments/cc0_backhoe_attachments'
    for rear,name in ((True,'backhoe_bucket_att'),(False,'front_bucket_att')):
        tool = Part('body',(0,0,0))
        if rear:
            shovel(tool,.42,-.42,.42,-.10,.48,digging=True)
            for z in (-.339,.339):
                tool.tube((-.29,0,z),(.29,0,z),.052,STEEL)
        else:
            shovel(tool,1.24,-.61,.86,.02,.84)
            for x in (-.42,.42):
                tool.box((x,.16,-.05),(.12,.22,.115),DARK)
        pack(attachments/f'{name}.mesh',[tool])


if __name__ == '__main__':
    main()
