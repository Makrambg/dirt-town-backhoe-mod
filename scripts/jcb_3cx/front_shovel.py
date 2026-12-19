"""Denison-style 6-in-1 front shovel, plus an opt-in powered-jaw test carrier.

Dirt Town format 2 hooked tools can have only one body. The station tool
therefore ships closed. The test carrier uses the same geometry split at
the jaw pin, as a joint on the loader, with no quick-coupler on that variant.
"""
from copy import deepcopy
from math import atan2, cos, degrees, hypot, radians, sin, tau
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from build_loader_graphics import BAKED, Part, add, frame, pack

TOOL = "jcb_3cx_shovel_6in1"
CARRIER = "jcb_3cx_sideshift_clamshell"
JAW = "shovel_jaw"
HINGE = (0, .468, .268)
OPEN = -77
WORK_WIDTH = 2.30
EDGE_WIDTH = 2.335
THICK = .020
# Y/Z in the stock quick-coupler frame, with its original hook shaft.
BACK = ((-.159,.300),(-.116,.270),(-.061,.233),(.008,.205),
        (.090,.192),(.202,.200),(.341,.226),(.493,.261),(.618,.282))
FLOOR = ((-.157,.314),(-.164,.430),(-.164,.879),(-.160,.962))
SHELL = (44,48,53,255)
INNER = (54,58,63,255)
EDGE = (82,87,91,255)
RIB = (34,37,42,255)
HOSE = (25,27,29,255)
CHROME = (171,179,187,255)
RAM_LENGTH = .470
ROD_LENGTH = .450


def v(values):
    return "[" + ", ".join(str(round(x, 6)) for x in values) + "]"


def sweep(p, angle):
    x, y, z = (a-b for a,b in zip(p,HINGE))
    c, s = cos(radians(angle)), sin(radians(angle))
    return add(HINGE, (x, y*c-z*s, y*s+z*c))


def ram_eyes(sign):
    return ((sign*1.082,-.110,.085), (sign*1.082,.635,.219))


def panel(part, width, contour, back=False):
    """Continuous bands on both faces of the rolled 20 mm shell."""
    half=width/2
    outer=[]
    for i,(y,z) in enumerate(contour):
        py,pz=contour[max(0,i-1)]
        qy,qz=contour[min(len(contour)-1,i+1)]
        factor=(-1 if back else 1)*THICK/hypot(qy-py,qz-pz)
        outer.append((y-factor*(qz-pz),z+factor*(qy-py)))
    def face(points,reverse,color):
        part.quad(BAKED,points[::-1] if reverse else points,color)
    for (y,z),(yy,zz),(oy,oz),(oyy,ozz) in zip(contour,contour[1:],outer,outer[1:]):
        face(((-half,y,z),(-half,yy,zz),(half,yy,zz),(half,y,z)),back,INNER)
        face(((half,oy,oz),(half,oyy,ozz),(-half,oyy,ozz),(-half,oy,oz)),back,SHELL)
        for x in (-half,half):
            face(((x,y,z),(x,oy,oz),(x,oyy,ozz),(x,yy,zz)),(x>0)^back,RIB)
    for i in (0,-1):
        y,z=contour[i]
        oy,oz=outer[i]
        face(((-half,y,z),(half,y,z),(half,oy,oz),(-half,oy,oz)),(i!=0)^back,SHELL)


def cheek(part, x, half, outline, color=SHELL):
    # Positive X extrusion uses (-Z,+Y) in its end plane.
    points = [(-z,y) for y,z in outline]
    area = sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(points,points[1:]+points[:1]))
    part.profile((x-half,0,0),(x+half,0,0),points if area>0 else points[::-1],BAKED,color)


def side_pin(part,x,y,z,r,half=.027,color=EDGE):
    part.tube((x-half,y,z),(x+half,y,z),r,BAKED,color,sides=24)


def make_shell(fixed, jaw, offset=(0,0,0)):
    # Build once in the tool frame, then position on the carrier if requested.
    a,b = Part("body",(0,0,0)), Part(JAW,(0,0,0))
    panel(a,2.218,BACK,back=True)
    panel(b,2.248,FLOOR)
    a.box((0,.611,.273),(1.095,.032,.041),BAKED,RIB)
    a.box((0,-.157,.279),(1.151,.010,.020),BAKED,EDGE)
    # First jaw strip is the weld-in lip; the front strip is the replaceable edge.
    b.box((0,-.169,.923),(1.148,.015,.045),BAKED,RIB)
    b.profile((-EDGE_WIDTH/2,0,0),(EDGE_WIDTH/2,0,0),
              ((-.985,-.180),(-.950,-.159),(-.906,-.159),(-.906,-.179),(-.949,-.184)),BAKED,EDGE)
    for i in range(-9,10):
        x=i*.116
        b.tube((x,-.159,.931),(x,-.156,.931),.009,BAKED,RIB,sides=8)
    for sign in (-1,1):
        # Sculpted outer cheek, inner moving sidewall and the hinge boss.
        cheek(a,sign*1.133,.015,((-.170,.275),(-.157,.195),(-.058,.132),
              (.087,.155),(.594,.221),(.629,.260),(.618,.325),(.491,.332),(.035,.289)))
        cheek(b,sign*1.103,.013,((-.178,.326),(-.175,.931),(-.150,.950),
              (.298,.507),(.512,.328),(.537,.260),(.508,.207),(.428,.217),(-.032,.267)))
        # The jaw cheeks are inset of the fixed plates; only the pin crosses both.
        _,y,z=HINGE
        side_pin(a,sign*1.146,y,z,.056,.017)
        side_pin(a,sign*1.161,y,z,.036,.006,RIB)
        side_pin(b,sign*1.100,y,z,.050,.020,RIB)
        base,end=ram_eyes(sign)
        for part,p in ((a,base),(b,end)):
            x,y,z=p
            cheek(part,x,.045,((y-.056,z-.028),(y-.023,z-.063),
                  (y+.030,z-.065),(y+.060,z-.010),(y+.051,z+.067),(y-.047,z+.086)),RIB)
            side_pin(part,x,y,z,.036,.048)
        # Operating hoses across the rolled back; hose saddles interrupt the run.
        for h in (0,.039):
            line=[(0,.388+h,.172),(sign*.35,.375+h,.171),(sign*.72,.387+h,.174),
                  (sign*.91,.363+h,.174),(sign*1.006,.303+h,.155),(sign*1.036,.257+h,.126)]
            for p,q in zip(line,line[1:]):
                a.tube(p,q,.009,BAKED,HOSE,sides=10)
            a.tube(line[-2],line[-1],.012,BAKED,EDGE,sides=10)
        a.box((sign*.73,.404,.173),(.016,.039,.013),BAKED,EDGE)
        # The Denison photos show three ears along the top; the loose forks
        # are not permanently carried, so model the mounts, not fake tines.
        for x in (sign*.735,):
            cheek(a,x,.018,((.596,.216),(.596,.361),(.651,.365),
                  (.695,.312),(.702,.269),(.666,.223)),RIB)
            side_pin(a,x,.663,.276,.016,.018,color=RIB)
        # Quick-attach seats at the exact 3CX shaft; no shaft on the attachment.
        for x in (sign*.46-.032,sign*.46+.032):
            for i in range(12):
                angles=[tau*(k/16 - .375) for k in (i,i+1)]
                pts=[(.289+r*cos(angle),.109+r*sin(angle)) for r,aa in ((.058,angles),(.078,angles[::-1])) for angle in aa]
                cheek(a,x,.016,pts,RIB)
            cheek(a,x,.016,((.215,.170),(.342,.167),(.333,.204),(.244,.237),(.206,.194)),RIB)
            cheek(a,x,.018,((-.074,.154),(-.054,.085),(.013,.072),
                  (.064,.114),(.029,.207),(-.047,.240)),RIB)
    cheek(a,0,.014,((.606,.235),(.600,.338),(.657,.332),(.683,.272),(.659,.234)),RIB)

    def transfer(src,dst):
        for slot, faces in src.faces.items():
            dst.faces[slot].extend(tuple((*[p+s-o for p,s,o in zip(vertex,offset,dst.origin)],*vertex[3:])
                                         for vertex in face) for face in faces)
    transfer(a,fixed)
    transfer(b,jaw)


def rams(fixed, jaw, offset=(0,0,0), animated=False):
    for sign, side in ((-1,"l"),(1,"r")):
        base,end=(add(p,offset) for p in ram_eyes(sign))
        if animated:
            barrel=Part(f"shovel_{side}_barrel",base,fixed.name)
            rod=Part(f"shovel_{side}_shaft",end,jaw.name)
            a,b=(0,0,1),(0,0,1)
        else:
            barrel,rod=fixed,fixed
            a,b=frame(base,end)[2],frame(end,base)[2]
        def tip(p,d,length):
            return add(p,tuple(k*length for k in d))
        barrel.tube(base,tip(base,a,RAM_LENGTH),.035,BAKED,SHELL,sides=24)
        barrel.tube(tip(base,a,RAM_LENGTH-.039),tip(base,a,RAM_LENGTH),.042,BAKED,RIB,sides=24)
        rod.tube(end,tip(end,b,ROD_LENGTH),.019,BAKED,CHROME,sides=24)
        if animated:
            yield barrel
            yield rod


def write_meshes(stage, vehicle, animated=False):
    tool=Part("body",(0,0,0))
    make_shell(tool,tool)
    list(rams(tool,tool))
    pack(stage/f"{TOOL}.mesh",[tool])
    if not animated:
        return
    parts=list(vehicle)
    index=next(i for i,p in enumerate(parts) if p.name=="bracket")
    fixed=parts[index]=deepcopy(parts[index])
    jaw=Part(JAW,add(fixed.origin,HINGE),fixed.name)
    make_shell(fixed,jaw,fixed.origin)
    pack(stage/f"{CARRIER}.mesh",[*parts,jaw,*rams(fixed,jaw,fixed.origin,True)])


def shape(half, at, offset, extra=""):
    return f"  {{ box = {v(half)}, at = {v(add(at, offset))}{extra} }},\n"


def bands(contour,width,offset):
    out=""
    for (y,z),(yy,zz) in zip(contour,contour[1:]):
        rot=degrees(atan2(y-yy,zz-z))
        # Half thickness and a small setback keep grade contact on the wear strips.
        out+=shape((width/2,.010,hypot(yy-y,zz-z)/2), (0,(y+yy)/2-.007,(z+zz)/2),offset,
                   f", rot_deg = {v((rot,0,0))}, grains = true")
    return out


def blade_shapes(offset):
    return bands(BACK,2.214,offset)+shape((1.149,.010,.020),(0,-.157,.279),offset,", grains = true")


def jaw_shapes(offset):
    result=bands(FLOOR,2.248,offset)
    result+=shape((EDGE_WIDTH/2,.010,.037),(0,-.174,.948),offset,
                  ", grains = true, mouth = true, sharpness = 0.02, bevel = 0.02")
    for x in (-1.103,1.103):
        result+=shape((.016,.134,.228),(x,-.018,.620),offset,", grains = true")
        result+=shape((.016,.175,.070),(x,.219,.384),offset,
                      ", rot_deg = [-18, 0, 0], grains = true")
    return result


def tool_config(stock):
    hooks=re.search(r"(?ms)^\[hooks\]\n.*?(?=^\[)",stock)[0]
    return f'''name = "3CX 6-in-1 Shovel (Fixed Jaw)"

[model]
file = "{TOOL}.mesh"

[[body]]
name = "shell"
part = "body"
mass = 525
cut = {{ sharpness = 0.02 }}
shape = [
{blade_shapes((0,0,0))}{jaw_shapes((0,0,0))}]

{hooks}[bucket]
half_width = 1.10
depth = 0.75
wall_height = 0.65
heap = 0.27
load_half_width = 1.08
floor_y = -0.164
back_z = 0.213
lip_z = 0.985
guard_back = [0.282, 0.618]
guard_front = [0.322, 0.608]
strike_lip = [0.985, -0.164]

[[recovery]]
body = "shell"
side = "front"
at = [0.0, 0.658, 0.275]
name = "hook"
drawn = false
'''


def carrier_config(source, offset):
    """Clone the sideshift loader with fixed blade and a powered second body."""
    def remove(text, header):
        pat=rf"(?ms)^{re.escape(header)}\n.*?(?=^\[|\Z)"
        text,n=re.subn(pat,"",text)
        if n!=1:
            raise ValueError(f"Missing/unexpected {header}")
        return text
    source=remove(source,"[bracket]")
    source=remove(source,'[[control]]\nname = "lock"')
    source=source.replace('name = "3CX Sideshift Backhoe Loader"','name = "3CX Sideshift (Powered Clamshell Test)"',1)
    source=source.replace('file = "jcb_3cx_sideshift.mesh"',f'file = "{CARRIER}.mesh"',1)
    source=source.replace('rig = "jcb_3cx_sideshift_rig.toml"',f'rig = "{CARRIER}_rig.toml"',1)
    start=source.index('[[body]]\nname = "bracket"')
    end=source.index('[[body]]',start+1)
    base=source[start:end].replace('mass = 160','mass = 485',1).replace("bears = true\n","",1)
    at=add(offset,(0,.166,.233))
    cut=f'cut = {{ sharpness = 0.02, face = {{ width = 2.30, height = 0.70, thickness = 0.02, at = {v(at)} }} }}\n'
    base=base.replace("shape = [",cut+"shape = [",1).replace("\n]",f"\n{blade_shapes(offset)}]",1)
    origin=v(add(offset,HINGE))
    source=source[:start]+base+f'''[[body]]
name = "{JAW}"
part = "{JAW}"
drawn = "joint"
origin = {origin}
mass = 200
cut = {{ sharpness = 0.02 }}
shape = [
{jaw_shapes(offset)}]

'''+source[end:]
    anchor='[[joint]]\nname = "backhoe_swing"'
    source=source.replace(anchor,f'''[[joint]]
name = "clamshell_j"
kind = "hinge"
parent = "bracket"
child = "{JAW}"
at = {origin}
axis = [1, 0, 0]
min_deg = {OPEN}
max_deg = 0
start_deg = 0

'''+anchor,1)
    anchor='[[ram]]\nname = "ram_loader_lift"'
    source=source.replace(anchor,'''[[control]]
name = "clamshell_ctl"
label = "Clamshell jaw"
kind = "axis"
ends = ["open", "close"]
key = "R / F"

[[ram]]
name = "ram_clamshell"
joint = "clamshell_j"
pump = "hydraulics"
ask = "clamshell_ctl.value"
rate_deg = 45
relief = 55000

'''+anchor,1)
    return source


def write_configs(stage, source, stock, animated):
    (stage/f"{TOOL}.toml").write_text(tool_config(stock),encoding="utf-8")
    if animated:
        from rig_geometry import PIVOTS
        (stage/f"{CARRIER}.toml").write_text(carrier_config(source,PIVOTS["bracket"]),encoding="utf-8")
        rig=(stage/"jcb_3cx_sideshift_rig.toml").read_text(encoding="utf-8")
        for side in ("l","r"):
            rig+=f'\n[[pinned_ram]]\nbarrel = "shovel_{side}_barrel"\nrod = "shovel_{side}_shaft"\nacross = "x"\n'
        (stage/f"{CARRIER}_rig.toml").write_text(rig,encoding="utf-8")
