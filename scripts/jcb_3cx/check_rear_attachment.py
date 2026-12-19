"""Offline cross-file checks for the native rear bucket and carrier variant."""
from itertools import product
from math import dist, radians
from pathlib import Path
import sys
import tomllib

from check_sideshift import (RAIL_BOXES, TRAVEL, add, box, frames_from, intersects, local_boxes,
                             rear_pose, rotate, subtract)
from rear_attachment import CARRIER, PREVIEW_ANGLE, PREVIEW_OFFSET, TOOL


def check_attachment(folder):
    def item(stem):
        return tomllib.loads((folder / f"{stem}.toml").read_text(encoding="utf-8"))

    old = item("jcb_3cx_sideshift")
    carrier = item(CARRIER)
    tool = item(TOOL)
    assert "bracket" in old and "coupler" not in old
    assert "bracket" not in carrier and "hitch" not in carrier
    assert set(tool) == {"name","model","body","s_pins","bucket"}
    assert len(tool["body"]) == 1
    assert tool["body"][0]["cut"]
    pins = tool["s_pins"]["pins"]
    assert len(pins) == 2 and all(len(pin) == 3 and pin[0] == 0 for pin in pins)
    assert abs(dist(*pins) - .678) < .005
    assert tool["bucket"]["back_z"] < tool["bucket"]["lip_z"]
    assert sum(shape.get("bevel") == .070 for shape in tool["body"][0]["shape"]) == 4

    parents, origins = frames_from(folder / carrier["model"]["file"])
    assert "backhoe_bucket" not in parents and "bucket_teeth" not in parents
    assert parents["front_shovel"] == "bracket"
    assert parents["rear_coupler_wedge"] == "rear_coupler"
    assert parents["rear_coupler"] == "dipper_slide"
    bodies = {body["name"]: body for body in carrier["body"]}
    root = carrier["body"][0]["name"]
    linked = {root}
    for joint in carrier["joint"]:
        assert joint["parent"] in linked and joint["child"] not in linked, joint
        linked.add(joint["child"])
        assert dist(origins[bodies[joint["child"]]["part"]],joint["at"]) < 1e-5, joint
    assert linked == bodies.keys()
    assert "shape" not in bodies["rear_coupler"]
    assert "cut" in bodies["bracket"] and not bodies["bracket"].get("bears")
    curl = next(joint for joint in carrier["joint"] if joint["child"]=="rear_coupler")
    assert curl["axis"] == [1,0,0]
    assert curl == {**next(j for j in old["joint"] if j["name"]==curl["name"]), "child": "rear_coupler"}
    coupler = carrier["coupler"]
    assert "start" not in coupler  # Don't auto-fit a large stock excavator bucket.
    assert coupler["body"] == "rear_coupler"
    assert coupler["lock"] == "lock.value"
    assert "lock" in {control["name"] for control in carrier["control"]}
    assert coupler["wedge"] in parents
    assert all(body in bodies for body in coupler["meets"])
    rams = {ram["name"]: ram for ram in carrier["ram"]}
    ram = rams[coupler["ram"]]
    assert ram["joint"] == curl["name"] and "hung_reach" not in ram
    assert all("hung_reach" not in rams[f"ram_loader_{kind}"] for kind in ("lift","tilt"))
    assert all("hung_reach" in rams[f"ram_backhoe_{kind}"] for kind in ("swing","boom","stick"))
    assert carrier["scripts"] == old["scripts"]
    tool_parts, tool_origins = frames_from(folder / tool["model"]["file"])
    assert tool_parts == {tool["body"][0]["part"]: None}
    assert dist(tool_origins["body"],(0,0,0)) < 1e-6
    print("Native S70 bucket and carrier metadata, split meshes, pins and unchanged linkage passed.")


def sweep(folder):
    """Sample bucket shell/tool shapes; actual native pin/seat fit needs the game."""
    carrier, tool = (tomllib.loads((folder / f"{stem}.toml").read_text(encoding="utf-8"))
                     for stem in (CARRIER, TOOL))
    bodies = {b["name"]: b for b in carrier["body"]}
    joints = {j["name"]: j for j in carrier["joint"]}
    moving = {"sideshift_carriage"}
    chain = []
    for joint in carrier["joint"]:
        if joint["parent"] in moving:
            moving.add(joint["child"])
            chain.append((joint, subtract(joint["at"],bodies[joint["parent"]]["origin"])))
    fixed = {f"rail {i}": box(center,half) for i,(center,half) in enumerate(RAIL_BOXES)}
    for side, sign in (("l",1),("r",-1)):
        leg = bodies[f"stabilizer_{side}"]
        travel = joints[f"stabilizer_{side}_j"]["min"]
        for i, shape in enumerate(leg["shape"]):
            for stroke in (0,travel):
                center = add(shape["at"],(0,stroke,0))
                fixed[f"{side} stabilizer {i} at {stroke}"] = box(center,shape["box"])
        fixed[f"{side} tire"] = box((sign*.888,.55,-.761),(.33,.615,.615))
    arm = {name: tuple(local_boxes(bodies[name]))
           for name in ("dipper_slide","backhoe_stick","backhoe_boom")}
    bucket = tuple((sh["at"],sh["box"],radians(sh.get("rot_deg",[0])[0]))
                   for sh in tool["body"][0]["shape"])

    def placed(frame,shape):
        origin,yaw,angle = frame
        at,half,local = shape
        return box(add(origin,rotate(at,yaw,angle)),half,yaw,angle+local)

    count = 0
    extension = joints["dipper_extension"]["max"]
    for swing, shift, pitch, stick, dipper, curl in product(
        (-85,-65,-40,0,40,65,85),(-TRAVEL,0,TRAVEL),(-90,-65,-30,0),(10,45,95,128),
        (0,extension/2,extension),(-10,20,55,80,115,145,175)
    ):
        pose=dict(backhoe_swing=swing,sideshift_slide=shift,backhoe_pitch=pitch,
                  backhoe_stick_j=stick,dipper_extension=dipper,backhoe_bucket_j=curl)
        frames = rear_pose(chain,pose)
        origin,yaw,angle = frames["rear_coupler"]
        tool_frame = (add(origin,rotate(PREVIEW_OFFSET,yaw,angle)),yaw,angle+PREVIEW_ANGLE)
        obstacles = dict(fixed)
        for name,shapes in arm.items():
            for i,sh in enumerate(shapes):
                obstacles[(name,i)] = placed(frames[name],sh)
        for shape in bucket:
            test = placed(tool_frame,shape)
            for name,obstacle in obstacles.items():
                assert not intersects(test,obstacle), (name,pose)
        count += 1
    print(f"Checked {count:,} poses of the bucket's collision boxes in the approximate S70 frame.")


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    check_attachment(folder)
    sweep(folder)
