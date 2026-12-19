"""Check the hooked shovel and the optional native powered jaw offline."""
import argparse
from math import dist
from pathlib import Path
import struct
import tomllib

from front_shovel import (CARRIER, EDGE_WIDTH, FLOOR, HINGE, JAW, OPEN, RAM_LENGTH,
                          ROD_LENGTH, TOOL, ram_eyes, sweep)


def read(path):
    return tomllib.loads(path.read_text(encoding="utf-8"))


def mesh(path):
    d=path.read_bytes()
    magic,version,n,p,v,i=struct.unpack_from("<4s5I",d)
    assert (magic,version)==(b"DIGM",4)
    start=24+64*n
    verts=start+20*p
    ind=verts+28*v
    assert len(d)==ind+4*i+36+4*p
    names,world,parents,points=[],{None:(0,0,0)},{},{}
    for k in range(n):
        raw,parent,x,y,z,*q=struct.unpack_from("<32si7f",d,24+64*k)
        name=raw.partition(b"\0")[0].decode()
        assert name not in world and -1<=parent<k and q==[0,0,0,1]
        par=names[parent] if parent>=0 else None
        world[name]=tuple(a+b for a,b in zip(world[par],(x,y,z)))
        parents[name]=par
        points[name]=[]
        names.append(name)
    for k in range(p):
        node,_,first,count,base=struct.unpack_from("<5I",d,start+20*k)
        assert count and count%3==0 and first+count<=i
        indices=set(struct.unpack_from(f"<{count}I",d,ind+4*first))
        assert base+max(indices)<v
        points[names[node]].extend(struct.unpack_from("<3f",d,verts+28*(base+idx)) for idx in indices)
    return world,parents,points


def check_front(stage, powered):
    tool=read(stage/f"{TOOL}.toml")
    stock=read(stage/"jcb_3cx_shovel.toml")
    normal=read(stage/"jcb_3cx_sideshift.toml")
    assert set(tool)=={"name","model","body","hooks","bucket","recovery"}
    assert tool["hooks"]==stock["hooks"]
    assert len(tool["body"])==1 and tool["body"][0]["part"]=="body"
    assert normal["bracket"]["start"]=="large_bucket"
    assert any(box.get("mouth") for box in tool["body"][0]["shape"])
    world,parents,points=mesh(stage/tool["model"]["file"])
    assert parents=={"body":None} and world["body"]==(0,0,0)
    x=[pt[0] for pt in points["body"] if pt[2]>.90]
    assert abs(max(x)-min(x)-EDGE_WIDTH)<1e-5
    assert normal["bracket"]["bar"]==[round(a+b,6) for a,b in zip(
        next(body["origin"] for body in normal["body"] if body["name"]=="bracket"),tool["hooks"]["bar"])]
    if not powered:
        return
    config=read(stage/f"{CARRIER}.toml")
    assert "bracket" not in config and "coupler" not in config
    assert config["scripts"]==normal["scripts"]
    for k in ("road_drive","axle","pump","engine","engine_voice","ram_voice","klonk"):
        assert config[k]==normal[k]
    bodies={b["name"]:b for b in config["body"]}
    joints={j["name"]:j for j in config["joint"]}
    assert len(bodies)==len(normal["body"])+1 and len(joints)==len(normal["joint"])+1
    rooted={config["body"][0]["name"]}
    parents={config["body"][0]["name"]:None}
    for j in config["joint"]:
        assert j["parent"] in rooted and j["child"] not in rooted
        rooted.add(j["child"])
        parents[j["child"]]=j["parent"]
    assert rooted==bodies.keys()
    hinge=joints["clamshell_j"]
    assert (hinge["parent"],hinge["child"],hinge["min_deg"],hinge["max_deg"])==("bracket",JAW,OPEN,0)
    assert hinge["axis"]==[1,0,0] and hinge["at"]==bodies[JAW]["origin"]
    assert not bodies["bracket"].get("bears") and "cut" in bodies["bracket"]
    ram=next(r for r in config["ram"] if r["name"]=="ram_clamshell")
    assert ram["joint"]==hinge["name"] and ram["pump"]=="hydraulics" and ram["ask"]=="clamshell_ctl.value"
    control=next(c for c in config["control"] if c["name"]=="clamshell_ctl")
    assert control["ends"]==["open","close"] and control["key"]=="R / F"
    world,parents,points=mesh(stage/config["model"]["file"])
    assert parents[JAW]=="bracket" and dist(world[JAW],hinge["at"])<1e-5
    for b in bodies.values():
        assert points[b["part"]]
    rig=read(stage/config["model"]["rig"])
    assert rig["pinned_ram"][:-2]==read(stage/normal["model"]["rig"])["pinned_ram"]
    overlaps=[]
    for sign, side in ((-1,"l"),(1,"r")):
        base,end=ram_eyes(sign)
        row=next(row for row in rig["pinned_ram"] if row["barrel"]==f"shovel_{side}_barrel")
        assert parents[row["barrel"]]=="bracket" and parents[row["rod"]]==JAW and row["across"]=="x"
        for name,eye,length in ((row["barrel"],base,RAM_LENGTH),(row["rod"],end,ROD_LENGTH)):
            assert dist(world[name],tuple(a+b for a,b in zip(world["bracket"],eye)))<1e-5
            assert abs(max(p[2] for p in points[name])-length)<1e-5
        for step in range(0, -OPEN*10+1):
            angle=-step/10
            span=dist(base,sweep(end,angle))
            assert max(RAM_LENGTH,ROD_LENGTH)+.035<span
            overlaps.append(RAM_LENGTH+ROD_LENGTH-span)
            # Mouth rises as it opens and the jaw heel clears the fixed blade.
            lip=sweep((0,*FLOOR[-1]),angle)
            heel=sweep((0,*FLOOR[0]),angle)
            assert heel[2]>.302 and lip[1]>=FLOOR[-1][0]-1e-7
    assert min(overlaps)>.075
    print(f"Checked 771 jaw positions from 0 to {OPEN}°: minimum visible ram overlap {min(overlaps):.3f} m.")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage",type=Path)
    p.add_argument("--clamshell-test",action="store_true")
    args=p.parse_args()
    check_front(args.stage,args.clamshell_test)
