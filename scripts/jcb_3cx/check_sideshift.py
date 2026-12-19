"""Verify the sideshift vehicle's packed frames and sampled rear clearances."""

import argparse
from itertools import product
from math import atan2, cos, dist, hypot, radians, sin
from pathlib import Path
import struct
import tomllib

from sideshift_geometry import (CARRIAGE_ORIGIN, HOUSING_CENTER_Y, HOUSING_HALF, LEG_X, LEG_Z,
                                RAIL_BOXES, SIDESHIFT_SWING_LENGTH,
                                SIDESHIFT_SWING_RAMS, TRAVEL)


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def subtract(a, b):
    return tuple(x - y for x, y in zip(a, b))


def cross(a, b):
    return (a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2], a[0]*b[1] - a[1]*b[0])


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def rotate(point, yaw, pitch):
    x, y, z = point
    y, z = y*cos(pitch) - z*sin(pitch), y*sin(pitch) + z*cos(pitch)
    return x*cos(yaw) + z*sin(yaw), y, z*cos(yaw) - x*sin(yaw)


def box(center, half, yaw=0, pitch=0):
    axes = tuple(rotate(axis, yaw, pitch) for axis in ((1, 0, 0), (0, 1, 0), (0, 0, 1)))
    bounds = tuple(sum(h * abs(axis[i]) for h, axis in zip(half, axes)) for i in range(3))
    return center, half, axes, bounds


def intersects(a, b):
    center_a, half_a, axes_a, bounds_a = a
    center_b, half_b, axes_b, bounds_b = b
    delta = subtract(center_a, center_b)
    if any(abs(x) > a + b for x, a, b in zip(delta, bounds_a, bounds_b)):
        return False
    for axis in (*axes_a, *axes_b, *(cross(a, b) for a in axes_a for b in axes_b)):
        reach = sum(h * abs(dot(other, axis)) for h, other in zip((*half_a, *half_b), (*axes_a, *axes_b)))
        if abs(dot(delta, axis)) > reach:
            return False
    return True


def frames_from(path):
    data = path.read_bytes()
    magic, version, count = struct.unpack_from("<4s2I", data)
    assert (magic, version) == (b"DIGM", 4), path
    names = []
    parents, positions = {}, {}
    for index in range(count):
        raw, parent, x, y, z, *rotation = struct.unpack_from("<32si7f", data, 24 + 64 * index)
        name = raw.partition(b"\0")[0].decode()
        assert name not in parents and -1 <= parent < index and rotation == [0, 0, 0, 1]
        previous = names[parent] if parent >= 0 else None
        names.append(name)
        parents[name] = previous
        positions[name] = add(positions.get(previous, (0, 0, 0)), (x, y, z))
    return parents, positions


def axial_extents(path, parts):
    """Measure the actual packed tubes along their local positive Z axes."""
    data = path.read_bytes()
    magic, version, nodes, prims, verts, _ = struct.unpack_from("<4s5I", data)
    assert (magic, version) == (b"DIGM", 4)
    names = [data[24+64*i:56+64*i].split(b"\0",1)[0].decode() for i in range(nodes)]
    prim_start = 24 + 64 * nodes
    vert_start = prim_start + 20 * prims
    index_start = vert_start + 28 * verts
    bounds = {name: [float("inf"), -float("inf")] for name in parts}
    for i in range(prims):
        node, _, first, count, base = struct.unpack_from("<5I",data,prim_start+20*i)
        if names[node] not in bounds:
            continue
        indices = set(struct.unpack_from(f"<{count}I",data,index_start+4*first))
        values = [struct.unpack_from("<f",data,vert_start+28*(base+j)+8)[0] for j in indices]
        extent = bounds[names[node]]
        extent[0] = min(extent[0], min(values))
        extent[1] = max(extent[1], max(values))
    assert all(lo < hi for lo,hi in bounds.values()), bounds
    return bounds


def shift_sleeve_overlap(mesh, positions, ram, joint):
    barrel, rod, sleeve = (ram[key] for key in ("barrel","rod","sleeve"))
    lengths = axial_extents(mesh,(barrel,rod,sleeve))
    b_lo,b_hi = lengths[barrel]
    r_lo,r_hi = lengths[rod]
    s_lo,s_hi = lengths[sleeve]
    min_overlap = float("inf")
    for mm in range(round(joint["min"]*1000),round(joint["max"]*1000)+1):
        translation = tuple(mm/1000*value for value in joint["axis"])
        span = dist(positions[barrel],add(positions[rod],translation))
        # The barrel starts at zero, the rod starts at span pointing back,
        # and the free sleeve is centred halfway between the two pins.
        middle = span/2
        sleeve_interval = (middle+s_lo,middle+s_hi)
        overlaps = [min(hi,sleeve_interval[1])-max(lo,sleeve_interval[0])
                    for lo,hi in ((b_lo,b_hi),(span-r_hi,span-r_lo))]
        assert min(overlaps) >= .02, (mm, overlaps)
        assert 0 < sleeve_interval[0] < sleeve_interval[1] < span, (mm,sleeve_interval)
        min_overlap = min(min_overlap,*overlaps)
    print(f"Packed sideshift sleeve overlaps both the casing and rod by at least {min_overlap*1000:.0f} mm.")


def sweep_pins(rig, parents, positions, swing):
    shift_ram = next(row for row in rig["pinned_ram"] if row["barrel"] == "shift_barrel")
    assert shift_ram["sleeve"] == "shift_sleeve" and shift_ram["across"] == "y"
    assert parents["shift_barrel"] == "body" and parents["shift_shaft"] == "sideshift_carriage"
    for side in "lr":
        assert parents[f"swing_{side}_barrel"] == "sideshift_carriage"
        assert parents[f"swing_{side}_shaft"] == "swing_post"
    pivot = positions["swing_post"]
    fixed = [box(at, (half[0], half[1], half[2]+.011)) for at, half in RAIL_BOXES]
    fixed += [box((sign*LEG_X, HOUSING_CENTER_Y, LEG_Z), HOUSING_HALF) for sign in (-1, 1)]
    radius = max(ram[-1] for ram in SIDESHIFT_SWING_RAMS) * 1.14  # Barrel collar.
    min_span, max_span = float("inf"), 0.0
    for shift, yaw in product(range(-55, 56, 5), range(swing["min_deg"], swing["max_deg"]+1)):
        translation = (shift/100, 0, 0)
        for side in "lr":
            shaft = subtract(positions[f"swing_{side}_shaft"], pivot)
            shaft = add(add(pivot, translation), rotate(shaft, radians(yaw), 0))
            barrel = add(positions[f"swing_{side}_barrel"], translation)
            span = dist(shaft, barrel)
            length = SIDESHIFT_SWING_LENGTH
            assert length + .02 < span < 2*length - .02, (side, shift, yaw, span)
            min_span, max_span = min(min_span, span), max(max_span, span)
            angle = atan2(shaft[0]-barrel[0], shaft[2]-barrel[2])
            center = tuple((a+b)/2 for a, b in zip(barrel, shaft))
            bounds = box(center, (radius, radius, span/2), yaw=angle)
            assert all(not intersects(bounds, fixed_box) for fixed_box in fixed), (side, shift, yaw)
    print(f"Swing pin spans {min_span:.3f}–{max_span:.3f} m with fixed rail and tower clearance.")


def local_boxes(body):
    for shape in body["shape"]:
        origin = subtract(shape["at"], body["origin"])
        if "box" in shape:
            yield origin, shape["box"], radians(shape.get("rot_deg", [0])[0])
        elif "profile" in shape:
            radius = shape["thickness"] / 2
            for (y, z), (end_y, end_z) in zip(shape["profile"], shape["profile"][1:]):
                delta_y, delta_z = end_y-y, end_z-z
                center = add(origin, (0, (y+end_y)/2, (z+end_z)/2))
                half = (shape["width"]/2, radius, hypot(delta_y, delta_z)/2 + radius)
                yield center, half, atan2(-delta_y, delta_z)


def rear_pose(chain, angles):
    frames = {"sideshift_carriage": (CARRIAGE_ORIGIN, 0, 0)}
    for joint, offset in chain:
        parent_origin, parent_yaw, parent_pitch = frames[joint["parent"]]
        position = angles.get(joint["name"], 0)
        axis_x, axis_y, axis_z = joint["axis"]
        yaw, pitch = parent_yaw, parent_pitch
        if joint["kind"] == "hinge":
            yaw += radians(position) * axis_y
            pitch += radians(position) * axis_x
        else:
            offset = add(offset, (position*axis_x, position*axis_y, position*axis_z))
        origin = add(parent_origin, rotate(offset, parent_yaw, parent_pitch))
        frames[joint["child"]] = origin, yaw, pitch
    return frames


def sweep_clearance(item, bodies, joints):
    chain = []
    moving = {"sideshift_carriage"}
    for joint in item["joint"]:
        if joint["parent"] in moving:
            moving.add(joint["child"])
            parent = bodies[joint["parent"]]["origin"]
            chain.append((joint, subtract(joint["at"], parent)))
    boxes = {name: tuple(local_boxes(bodies[name])) for name in sorted(moving - {"sideshift_carriage"})}
    fixed = {f"rail {i}": box(*spec) for i, spec in enumerate(RAIL_BOXES, 1)}
    for side, sign in (("l", 1), ("r", -1)):
        leg = bodies[f"stabilizer_{side}"]
        joint = joints[f"stabilizer_{side}_j"]
        for shape in leg["shape"]:
            for stroke in (joint["min"], joint["max"]):
                position = add(shape["at"], (0, stroke, 0))
                fixed[f"{side} leg {stroke}/{shape['at'][1]}"] = box(position, shape["box"])
        for shape in bodies["chassis"]["shape"]:
            x, _, z = shape["at"]
            if abs(x - leg["origin"][0]) < .02 and abs(z - leg["origin"][2]) < .02:
                fixed[f"{side} housing"] = box(shape["at"], shape["box"])
        fixed[f"{side} rear tire"] = box((sign*.888, .55, -.761), (.33, .615, .615))

    swing_angles = (-85,-82,-78,-72,-65,-45,-20,0,20,45,65,72,78,82,85)
    shifts = (-TRAVEL, -TRAVEL/2, 0, TRAVEL/2, TRAVEL)
    extension = joints["dipper_extension"]["max"]
    tested = 0
    for swing, pitch, stick, dipper, curl in product(
        swing_angles, (-90,-80,-65,-50,-30,-15,0), (10,30,60,95,128), (0,extension/2,extension),
        (-10,20,55,80,115,145,175),
    ):
        args = dict(backhoe_swing=swing, backhoe_pitch=pitch, backhoe_stick_j=stick,
                    dipper_extension=dipper, backhoe_bucket_j=curl)
        frames = rear_pose(chain, args)
        for name, shapes in boxes.items():
            origin, yaw, angle = frames[name]
            for at, half, local_pitch in shapes:
                center = add(origin, rotate(at, yaw, angle))
                _, half, axes, bounds = box(center, half, yaw, angle+local_pitch)
                for shift in shifts:
                    sampled = (add(center, (shift, 0, 0)), half, axes, bounds)
                    for target, obstacle in fixed.items():
                        assert not intersects(sampled, obstacle), (name, target, shift, args)
        tested += len(shifts)
    print(f"Checked {tested:,} rear poses for rail, stabilizer and tire clearance.")


def main(path):
    item = tomllib.loads(path.read_text(encoding="utf-8"))
    rig = tomllib.loads((path.parent / item["model"]["rig"]).read_text(encoding="utf-8"))
    mesh = path.parent / item["model"]["file"]
    parents, positions = frames_from(mesh)
    bodies = {body["name"]: body for body in item["body"]}
    joints = {joint["name"]: joint for joint in item["joint"]}
    by_child = {joint["child"]: joint for joint in item["joint"]}
    for child, joint in by_child.items():
        part = bodies[child]["part"]
        assert parents[part] == bodies[joint["parent"]]["part"]
        assert dist(joint["at"], positions[part]) < 1e-6
    shift = by_child["sideshift_carriage"]
    assert shift["kind"] == "slider" and shift["axis"] == [1, 0, 0]
    assert (shift["min"], shift["max"], shift.get("start", 0)) == (-TRAVEL, TRAVEL, 0)
    assert dist(shift["at"], CARRIAGE_ORIGIN) < 1e-6
    assert by_child["swing_post"]["parent"] == "sideshift_carriage"
    assert all(by_child[f"stabilizer_{side}"]["axis"] == [0, 1, 0] for side in "lr")
    shift_ram = next(row for row in rig["pinned_ram"] if row["barrel"] == "shift_barrel")
    shift_sleeve_overlap(mesh, positions, shift_ram, shift)
    sweep_pins(rig, parents, positions, joints["backhoe_swing"])
    sweep_clearance(item, bodies, joints)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("item", type=Path, help="path to the staged sideshift machine TOML")
    main(parser.parse_args().item)

