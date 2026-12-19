"""Generate the native S70 test carrier and its independent 3CX digging tool."""
from math import atan2, cos, degrees, hypot, pi, radians, sin

CARRIER = "jcb_3cx_rear_coupler"
TOOL = "jcb_3cx_digging_bucket"
# In the tool frame: +Z along the floor toward the teeth and +Y out of the mouth.
WIDTH = .74
TOOTH_X = (-.279, -.093, .093, .279)
# The seat-to-wedge vector follows the proportions of the stock S70 example.
# Measured approximation for preview only; the engine owns the actual seats.
PREVIEW_OFFSET = (0, .24, .50)
PREVIEW_ANGLE = radians(-32)
SEAT = (0, -.067, .400)
WEDGE = (0, SEAT[1] + .66771, SEAT[2] + .11768)
def tool_frame(seat):
    x, y, z = (a-b for a,b in zip(seat,PREVIEW_OFFSET))
    c, s = cos(PREVIEW_ANGLE), sin(PREVIEW_ANGLE)
    return x, c*y+s*z, c*z-s*y


PINS = tuple(map(tool_frame,(SEAT,WEDGE)))
# Rolled lip-to-heel section, (z, y). The collider follows the same section.
SECTION = ((-.301, .035), (-.301, -.053), (-.284, -.129), (-.247, -.188),
           (-.188, -.226), (-.113, -.243), (-.012, -.239), (.092, -.218),
           (.196, -.195), (.306, -.174))
THICKNESS = .019
TOOTH_BASE = (.276, -.158)
TOOTH_TIP = (.455, -.190)
SHELL = (86, 89, 84, 255)
INNER = (99, 95, 86, 255)
CUTTER = (100, 103, 99, 255)
TIP = (162, 163, 153, 255)
BRACKET = (74, 77, 74, 255)


def contour():
    normals = []
    for (z, y), (nz, ny) in zip(SECTION, SECTION[1:]):
        length = hypot(nz-z, ny-y)
        normals.append((-(ny-y)/length, (nz-z)/length))
    inner = []
    for i, (z, y) in enumerate(SECTION):
        a, b = normals[max(i-1, 0)], normals[min(i, len(normals)-1)]
        factor = THICKNESS/(1 + a[0]*b[0]+a[1]*b[1])
        inner.append((z+factor*(a[0]+b[0]), y+factor*(a[1]+b[1])))
    return inner


def profile(part, lo, hi, points, slot, color):
    # Part.profile uses (-Z,+Y) across a positive X extrusion.
    outline = [(-z, y) for z, y in points]
    signed = sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(outline, outline[1:]+outline[:1]))
    part.profile((lo,0,0), (hi,0,0), outline if signed > 0 else outline[::-1], slot, color)


def bucket_mesh(part, slot):
    half = WIDTH/2
    inside = contour()
    normals = []
    for (z,y),(nz,ny) in zip(SECTION,inside):
        length = hypot(nz-z,ny-y)
        normals.append((0,(ny-y)/length,(nz-z)/length))
    for points, color, inner in ((SECTION, SHELL, False), (inside, INNER, True)):
        span = half-.022 if inner else half
        for i, ((z,y), (nz,ny)) in enumerate(zip(points, points[1:])):
            shade = round(5*sin(i*.69)) + (max(0,i-5)*4 if inner else 0)
            rgba = tuple(channel+shade for channel in color[:3])+(255,)
            quad = ((-span,y,z), (span,y,z), (span,ny,nz), (-span,ny,nz))
            ns = (normals[i],normals[i],normals[i+1],normals[i+1])
            if inner:
                quad, ns = quad[::-1], ns[::-1]
            else:
                ns = tuple(tuple(-v for v in vertex) for vertex in ns)
            for a,b,c in ((0,1,2),(0,2,3)):
                part.triangle(slot,(quad[a],quad[b],quad[c]),rgba,(ns[a],ns[b],ns[c]))
    for i in (0,-1):
        z,y = SECTION[i]
        nz,ny = inside[i]
        quad = ((-half,y,z),(half,y,z),(half,ny,nz),(-half,ny,nz))
        part.quad(slot, quad if i==0 else quad[::-1], CUTTER)
    for sign in (-1,1):
        side = sorted((sign*half,sign*(half-.023)))
        profile(part,*side,SECTION+((.252,-.078),(.165,.032),(-.249,.055)),slot,SHELL)
        side = sorted((sign*(half+.014),sign*(half-.001)))
        profile(part,*side,((.160,.037),(.194,.018),(.325,-.173),(.278,-.199),(.246,-.143)),slot,CUTTER)
        for z,y in ((.202,-.026),(.252,-.108)):
            part.tube((sign*(half+.013),y,z),(sign*(half+.022),y,z),.014,slot,BRACKET,sides=8)
    # Three longitudinal ribs read from the underside, not inside the load area.
    for x in (-.248,0,.248):
        for (z,y),(nz,ny) in zip(SECTION[1:7],SECTION[2:8]):
            part.beam((x,y-.008,z),(x,ny-.008,nz),.022,.013,slot,BRACKET)
    part.beam((-half,-.171,.283),(half,-.171,.283),.032,.029,slot,CUTTER)
    for x in TOOTH_X:
        root_z,root_y = TOOTH_BASE
        tip_z,tip_y = TOOTH_TIP
        stations = ((root_z,root_y,.032,.031),(.354,-.170,.036,.027),(.422,-.183,.025,.014),
                    (tip_z,tip_y,.016,.005))
        rings = [((x-w,y-h,z),(x+w,y-h,z),(x+w,y+h,z),(x-w,y+h,z)) for z,y,w,h in stations]
        part.quad(slot,rings[0][::-1],BRACKET)
        for i,(a,b) in enumerate(zip(rings,rings[1:])):
            for edge in range(4):
                j=(edge+1)%4
                part.quad(slot,(a[edge],a[j],b[j],b[edge]),(BRACKET,CUTTER,TIP)[i])
        part.quad(slot,rings[-1],TIP)
        part.tube((x-.037,-.169,.349),(x+.037,-.169,.349),.012,slot,BRACKET,sides=10)
    # The pins (not the welded box underneath) are at the two native S70 centres.
    for x in (-.223,.223):
        lo,hi=x-.033,x+.033
        _, y0, z0 = PINS[0]
        _, y1, z1 = PINS[1]
        profile(part, lo, hi, ((z0-.060,y0-.026),(z0-.036,y0-.058),
                                (z0+.036,y0-.058),(-.222,-.140),(-.173,.019),
                                (-.233,.039),(z1+.055,y1+.025),(z1+.028,y1+.050),
                                (z1-.027,y1+.047),(z1-.051,y1+.023)), slot, BRACKET)
        # Pad outboard of the curved back ties the adapter into the rolled shell.
        part.beam((x,-.169,-.261),(x,.044,-.299),.041,.018,slot,CUTTER)
    for _,y,z in PINS:
        part.tube((-.268,y,z),(.268,y,z),.048,slot,CUTTER,sides=24)
        for sign in (-1,1):
            part.tube((sign*.26,y,z),(sign*.279,y,z),.052,slot,BRACKET,sides=18)


def vec(values):
    def number(x):
        return f"{x:.6f}".rstrip("0").rstrip(".") if abs(x) > 5e-7 else "0"
    return "[" + ", ".join(map(number,values)) + "]"


def tool_config():
    shapes = []
    def box(at, half, angle=0, flags="grains = true"):
        rot = f", rot_deg = {vec((angle,0,0))}" if angle else ""
        shapes.append(f"  {{ box = {vec(half)}, at = {vec(at)}{rot}, {flags} }},")
    for i, ((z,y),(nz,ny)) in enumerate(zip(SECTION, SECTION[1:])):
        box((0,(y+ny)/2,(z+nz)/2), (WIDTH/2,.014,hypot(nz-z,ny-y)/2+.008),
            -degrees(atan2(ny-y,nz-z)), "grains = true"+(", mouth = true" if i>=6 else ""))
    for x in (-.355,.355):
        for z,y,half in ((-.188,-.065,(.018,.107,.079)),(-.034,-.090,(.018,.138,.08)),
                         (.110,-.087,(.018,.115,.071)),(.226,-.104,(.018,.074,.056))):
            box((x,y,z),half)
    box((0,-.171,.283),(WIDTH/2,.029,.038), flags="grains = true, mouth = true, bevel = 0.035")
    for x in TOOTH_X:
        z,y = TOOTH_BASE
        nz,ny = TOOTH_TIP
        box((x,(y+ny)/2,(z+nz)/2),(.031,.020,hypot(nz-z,ny-y)/2),
            -degrees(atan2(ny-y,nz-z)), "grains = true, sharpness = 0.012, bevel = 0.070, cut_margin = 0.075")
    return f'''name = "3CX S70 Digging Bucket"

[model]
file = "{TOOL}.mesh"

[[body]]
name = "shell"
part = "body"
mass = 220
cut = {{ sharpness = 0.02 }}
shape = [
{chr(10).join(shapes)}
]

[s_pins]
pins = [{", ".join(map(vec, PINS))}]

[bucket]
half_width = 0.33
depth = 0.63
wall_height = 0.25
heap = 0.14
load_half_width = 0.344
floor_y = -0.216
back_z = -0.27
lip_z = 0.35
guard_back = [-0.27, 0.034]
guard_front = [-0.16, 0.036]
strike_lip = [0.35, -0.147]
'''


def carrier_config(source, shovel):
    """Keep the original vehicle intact; only the additional variant has a rear lock."""
    import re
    import tomllib
    def remove(table,name):
        nonlocal source
        pat=rf'(?ms)^\[\[{table}\]\]\nname = "{name}"\n.*?(?=^\[|\Z)'
        source, n = re.subn(pat,"",source)
        if n != 1:
            raise ValueError(f"Expected one {table} named {name}")
    origin = next(b["origin"] for b in tomllib.loads(source)["body"] if b["name"]=="backhoe_bucket")
    remove("body","backhoe_bucket")
    remove("body","bucket_teeth")
    remove("joint","tooth_mount")
    coupler = f'''[[body]]
name = "rear_coupler"
part = "rear_coupler"
origin = {vec(origin)}
mass = 102
bears = true
drawn = "joint"

'''
    anchor = '[[body]]\nname = "stabilizer_l"'
    source = source.replace(anchor, coupler+anchor,1)
    source = source.replace('child = "backhoe_bucket"', 'child = "rear_coupler"')
    source = re.sub(r'(?ms)^\[bracket\]\n.*?(?=^\[|\Z)', '''[coupler]
body = "rear_coupler"
ram = "ram_backhoe_bucket"
lock = "lock.value"
meets = ["backhoe_boom", "chassis"]
wedge = "rear_coupler_wedge"

''', source)
    source = source.replace('name = "3CX Sideshift Backhoe Loader"', 'name = "3CX Sideshift (Rear S70)"',1)
    source = source.replace('file = "jcb_3cx_sideshift.mesh"',f'file = "{CARRIER}.mesh"',1)
    source = re.sub(r'(?m)^hung_reach = .+\n','',source)
    for label, reach in (("swing",3.3),("boom",3.0),("stick",2.0)):
        anchor = f'name = "ram_backhoe_{label}"\n'
        source = source.replace(anchor,anchor+f'hung_reach = {reach}\n',1)

    # Convert the matching front shovel to fixed loose-soil geometry on the
    # existing tilt body. The loader keeps its normal lift and curl controls.
    def fixed_shovel(match):
        block=match.group(0)
        data=tomllib.loads(block)["body"][0]
        shell=tomllib.loads(shovel)["body"][0]
        lines=[]
        for shape in shell["shape"]:
            at=vec(tuple(a+b for a,b in zip(data["origin"],shape["at"])))
            flags = [f'{k} = {str(v).lower()}' for k,v in shape.items() if k not in ("at","box")]
            lines.append(f'  {{ box = {vec(shape["box"])}, at = {at}, '+", ".join(flags)+" },")
        block=block.replace("bears = true\n", "",1)
        block=block.replace("ground = true", "ground = false")
        block=block.replace(f'mass = {data["mass"]}',f'mass = {data["mass"]+shell["mass"]}\ncut = {{ sharpness = 0.02 }}',1)
        return block.replace('\n]\n','\n'+'\n'.join(lines)+'\n]\n',1)
    source,n = re.subn(r'(?ms)^\[\[body\]\]\nname = "bracket"\n.*?(?=^\[|\Z)',fixed_shovel,source)
    if n != 1:
        raise ValueError("Missing front tilt body")
    return source


def carrier_mesh(parts, front, Part, slot):
    from build_loader_graphics import add
    carrier = [part for part in parts if part.name not in ("backhoe_bucket","bucket_teeth")]
    pivot = next(part.origin for part in parts if part.name=="backhoe_bucket")
    jaw = Part("rear_coupler",pivot,"dipper_slide")
    wedge = Part("rear_coupler_wedge",pivot,jaw.name)
    # The existing curl linkage still ends at its original lug on the coupler.
    lug = (0,-.188,.252)
    for x in (-.099,.099):
        # Two welded beams form the compact dogleg between hinge, lug and jaw.
        for a,b,w in (((x,0,0),(x,-.188,.252),.046),((x,-.188,.252),(x,-.067,.399),.042),
                      ((x,-.067,.399),(x,.59,.518),.047)):
            jaw.beam(add(pivot,a),add(pivot,b),.031,w,slot,BRACKET)
    jaw.tube(add(pivot,(-.137,*lug[1:])),add(pivot,(.137,*lug[1:])),.039,slot,CUTTER)
    for x in (-.140,.140):
        for _,y,z in (SEAT,WEDGE):
            # Leave the mouth of the jaw open around the transverse tool pin.
            for i in range(8):
                a=(i/8)*pi*1.38-.12
                b=((i+1)/8)*pi*1.38-.12
                ends=[(x,y+.074*cos(t),z+.074*sin(t)) for t in (a,b)]
                jaw.beam(*(add(pivot,end) for end in ends),.037,.018,slot,BRACKET)
    wedge.beam(add(pivot,(0,.393,.547)),add(pivot,(0,.568,.542)),.053,.035,slot,CUTTER)
    return carrier+[Part("front_shovel",next(p.origin for p in parts if p.name=="bracket"),"bracket",front.faces),
                    jaw,wedge]
