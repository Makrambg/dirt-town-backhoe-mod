"""Build the sideshift package and optional test carriers."""

import argparse
from decimal import Decimal
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import tomllib

from rear_attachment import CARRIER, TOOL, carrier_config, tool_config
import front_shovel

from sideshift_geometry import (
    CARRIAGE_BOX, CARRIAGE_ORIGIN, HOUSING_CENTER_Y, HOUSING_HALF, LEG_CENTER_Y,
    LEG_HALF, LEG_ORIGIN_Y, LEG_STROKE, LEG_X, LEG_Z, PAD_CENTER_Y, PAD_HALF,
    RAIL_BOXES, REAR_OFFSET, TRAVEL,
)


SCRIPTS = Path(__file__).resolve().parent
REPO = SCRIPTS.parents[1]
ITEM = "jcb_3cx_sideshift"
TITLE = "3CX Sideshift Backhoe Loader"
VERSION = 37
REAR_ATTACHMENT_VERSION = 38
CLAMSHELL_TEST_VERSION = 39
INPUT_VERSIONS = (30, 32)
REAR_BODIES = ("swing_post", "backhoe_boom", "backhoe_stick", "dipper_slide",
               "backhoe_bucket", "bucket_teeth")
REAR_JOINTS = ("backhoe_swing", "backhoe_pitch", "backhoe_stick_j",
               "dipper_extension", "backhoe_bucket_j", "tooth_mount")


def read(path):
    return tomllib.loads(path.read_text(encoding="utf-8"))


def replace_once(source, old, new):
    if source.count(old) != 1:
        raise ValueError(f"Expected one v30 source match for {old[:80]!r}")
    return source.replace(old, new, 1)


def vector(values):
    return "[" + ", ".join(str(value) for value in values) + "]"


def box(center, half):
    return f"  {{ box = {vector(half)}, at = {vector(center)} }},\n"


def change_block(source, kind, name, change):
    header = f'[[{kind}]]\nname = "{name}"\n'
    start = source.index(header) + len(header)
    end = re.search(r"(?m)^\[", source[start:])
    end = start + end.start() if end else len(source)
    return source[:start] + change(source[start:end]) + source[end:]


def set_field(block, key, value):
    result, count = re.subn(rf"(?m)^{key} = .+$", f"{key} = {value}", block)
    if count != 1:
        raise ValueError(f"Expected one v30 {key!r} field in {block[:80]!r}")
    return result


def move_rear(block):
    def translate(match):
        values = [Decimal(value.strip()) for value in match[2].split(",")]
        moved = [value + Decimal(str(delta)) for value, delta in zip(values, REAR_OFFSET, strict=True)]
        return match[1] + vector(moved)

    return re.sub(r"(\b(?:at|origin) = )\[([^\[\]]+)\]", translate, block)


def add_rear_frame(block):
    # Account for the fixed rails and stabilizer housings separately from the carriage.
    added_mass = 125
    chassis_mass = 6200
    rail_center = (0, 0.89, -1.835)
    old_center = (0, 0.68, 0.38)
    mass = chassis_mass + added_mass
    center = [(old * chassis_mass + added * added_mass) / mass for old, added in zip(old_center, rail_center)]
    # Calibrate the sideshift chassis balance to the v30 folded transport axle load.
    center[2] += 0.15
    block = set_field(block, "mass", mass)
    block = set_field(block, "center_of_mass", vector(round(value, 6) for value in center))
    new_boxes = list(RAIL_BOXES)
    new_boxes.extend(((x, HOUSING_CENTER_Y, LEG_Z), HOUSING_HALF) for x in (-LEG_X, LEG_X))
    return replace_once(block, "\n]\n", "\n" + "".join(box(*entry) for entry in new_boxes) + "]\n")


def machine_config(source):
    result = replace_once(source, 'name = "3CX Backhoe Loader"', f'name = "{TITLE}"')
    result = replace_once(result, 'step = "loader_level.luau"', 'step = "sideshift_step.luau"')
    result = replace_once(result, 'file = "jcb_3cx.mesh"', f'file = "{ITEM}.mesh"')
    result = replace_once(result, 'rig = "jcb_3cx_rig.toml"', f'rig = "{ITEM}_rig.toml"')
    result = change_block(result, "body", "chassis", add_rear_frame)
    for name in REAR_BODIES:
        result = change_block(result, "body", name, move_rear)
    for name in REAR_JOINTS:
        result = change_block(result, "joint", name, move_rear)
    result = change_block(result, "joint", "backhoe_swing", lambda row: replace_once(
        row, 'parent = "chassis"', 'parent = "sideshift_carriage"'))
    result = change_block(result, "plane", "backhoe_stick_plane", move_rear)

    for side, sign in (("l", 1), ("r", -1)):
        name = f"stabilizer_{side}"
        x = sign * LEG_X
        origin = vector((x, LEG_ORIGIN_Y, LEG_Z))
        shapes = box((x, LEG_CENTER_Y, LEG_Z), LEG_HALF) + box((x, PAD_CENTER_Y, LEG_Z), PAD_HALF)
        result = change_block(result, "body", name, lambda row: re.sub(
            r"(?ms)^shape = \[.*?^\]", f"shape = [\n{shapes}]",
            set_field(row, "origin", origin)))

        def vertical_leg(row):
            row = set_field(row, "at", origin)
            row = set_field(row, "axis", "[0, 1, 0]")
            return set_field(row, "min", -LEG_STROKE)

        result = change_block(result, "joint", name + "_j", vertical_leg)

    carriage = f'''[[body]]
name = "sideshift_carriage"
part = "sideshift_carriage"
origin = {vector(CARRIAGE_ORIGIN)}
mass = 210
drawn = "joint"
shape = [
{box(*CARRIAGE_BOX)}]

'''
    slide = f'''[[joint]]
name = "sideshift_slide"
kind = "slider"
parent = "chassis"
child = "sideshift_carriage"
at = {vector(CARRIAGE_ORIGIN)}
axis = [1, 0, 0]
min = {-TRAVEL}
max = {TRAVEL}

'''
    control = '''[[control]]
name = "sideshift_ctl"
label = "Sideshift"
kind = "axis"
ends = ["shift right", "shift left"]
key = "Keypad 1 / Keypad 2"

'''
    ram = '''[[ram]]
name = "ram_sideshift"
joint = "sideshift_slide"
pump = "hydraulics"
rate = 0.22
rise_s = 0.15
relief = 110000

'''
    for text, table, name in ((carriage, "body", "swing_post"), (slide, "joint", "backhoe_swing"),
                              (control, "control", "boom_swing_ctl"), (ram, "ram", "ram_backhoe_swing")):
        anchor = f'[[{table}]]\nname = "{name}"\n'
        result = replace_once(result, anchor, text + anchor)
    return result


def validate(baseline, output, rear_attachment=False, clamshell_test=False):
    expected_additions = {ITEM + suffix for suffix in (".toml", ".mesh", "_rig.toml")} | {"sideshift_step.luau"}
    items = (ITEM,) + ((CARRIER,TOOL) if rear_attachment else ()) + (front_shovel.TOOL,)
    expected_additions |= {front_shovel.TOOL + suffix for suffix in ('.toml', '.mesh')}
    if clamshell_test:
        items += (front_shovel.CARRIER,)
        expected_additions |= {front_shovel.CARRIER + suffix for suffix in ('.toml','.mesh','_rig.toml')}
    if rear_attachment:
        expected_additions |= {stem + suffix for stem in (CARRIER, TOOL) for suffix in (".toml", ".mesh")}
    baseline_names = {path.name for path in baseline.iterdir()}
    assert {path.name for path in output.iterdir()} == baseline_names | expected_additions
    for name in baseline_names - {"mod.toml"}:
        assert (baseline / name).read_bytes() == (output / name).read_bytes(), name

    old_manifest, manifest = (read(folder / "mod.toml") for folder in (baseline, output))
    assert old_manifest["version"] in INPUT_VERSIONS
    assert manifest["version"] == package_version(rear_attachment, clamshell_test)
    assert manifest["id"] == old_manifest["id"]
    assert manifest["item"] == old_manifest["item"] + [
        {"id": stem, "file": f"{stem}.toml"} for stem in items
    ]
    for path in output.glob("*.toml"):
        read(path)
        for name in re.findall(r'"([\w.-]+\.(?:mesh|toml|luau|wav))"', path.read_text(encoding="utf-8")):
            assert (output / name).is_file(), (path, name)

    stock, sideshift = (read(output / f"{name}.toml") for name in ("jcb_3cx", ITEM))
    for name in ("bracket", "engine", "engine_voice", "road_drive", "axle", "pump", "pump_voice", "klonk"):
        assert stock[name] == sideshift[name], name
    assert stock["scripts"]["render"] == sideshift["scripts"]["render"]
    bodies = {body["name"] for body in sideshift["body"]}
    rooted = {sideshift["body"][0]["name"]}
    for joint in sideshift["joint"]:
        assert joint["parent"] in rooted and joint["child"] not in rooted, joint
        rooted.add(joint["child"])
    assert bodies == rooted
    if rear_attachment:
        from check_rear_attachment import check_attachment
        check_attachment(output)
    from check_front_shovel import check_front
    check_front(output, clamshell_test)
    print(f"Validated {len(baseline_names) - 1} unchanged source files, {len(manifest['item'])} items and references.")


def package_version(rear, front):
    return CLAMSHELL_TEST_VERSION if front else REAR_ATTACHMENT_VERSION if rear else VERSION


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path, help="directory of a verified v30 backup or the checked-in v32 package")
    parser.add_argument("output", type=Path, help="new output directory")
    parser.add_argument("--repo", type=Path, default=REPO)
    parser.add_argument("--blender", type=Path, default=Path(r"C:\Program Files\Blender Foundation\Blender 3.6\blender.exe"))
    test = parser.add_mutually_exclusive_group()
    test.add_argument("--rear-attachment", action="store_true", help="include the experimental rear S70 carrier and bucket")
    test.add_argument("--clamshell-test", action="store_true", help="include a separate 3CX with a native powered front jaw")
    args = parser.parse_args()
    baseline, output, repo = (path.resolve() for path in (args.baseline, args.output, args.repo))
    if output.exists():
        parser.error(f"Output already exists: {output}")
    manifest_path = baseline / "mod.toml"
    manifest = read(manifest_path)
    if manifest.get("id") != "jcb_3cx_loader" or manifest.get("version") not in INPUT_VERSIONS:
        parser.error("The baseline must be a v30 or v32 3CX Backhoe Loader package.")

    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="sideshift-", dir=output.parent) as temp:
        stage = Path(temp) / "jcb_3cx_loader"
        shutil.copytree(baseline, stage)
        command = [
            str(args.blender), "-b", "--factory-startup", "--python-exit-code", "1", "-P",
            str(SCRIPTS / "build_3cx.py"), "--", str(repo / "jcb_backhoe_loader_3cx_tractor.glb"),
            str(stage), str(repo / "scripts"), "--sideshift", str(baseline / "jcb_3cx.mesh"),
        ]
        if args.rear_attachment:
            command.append("--rear-attachment")
        if args.clamshell_test:
            command.append("--clamshell-test")
        subprocess.run(command, check=True)
        source = (baseline / "jcb_3cx.toml").read_text(encoding="utf-8")
        sideshift = machine_config(source)
        (stage / f"{ITEM}.toml").write_text(sideshift, encoding="utf-8")
        extras = ()
        version = package_version(args.rear_attachment, args.clamshell_test)
        shovel = (baseline / "jcb_3cx_shovel.toml").read_text(encoding="utf-8")
        if args.rear_attachment:
            (stage / f"{CARRIER}.toml").write_text(carrier_config(sideshift, shovel), encoding="utf-8")
            (stage / f"{TOOL}.toml").write_text(tool_config(), encoding="utf-8")
            extras = (CARRIER,TOOL)
        front_shovel.write_configs(stage, sideshift, shovel, args.clamshell_test)
        extras += (front_shovel.TOOL,)
        if args.clamshell_test:
            extras += (front_shovel.CARRIER,)
        source = (baseline / "loader_level.luau").read_text(encoding="utf-8")
        fragment = (SCRIPTS / "sideshift_controls.luau").read_text(encoding="utf-8").rstrip()
        entry = "function step(dt: number)\n    routeTools()"
        (stage / "sideshift_step.luau").write_text(replace_once(
            source, entry, f"{fragment}\n\n{entry}\n    routeSideshift()"), encoding="utf-8")
        source = replace_once(manifest_path.read_text(encoding="utf-8"),
                              f'version = {manifest["version"]}', f"version = {version}")
        for stem in (ITEM,*extras):
            source += f'\n[[item]]\nid = "{stem}"\nfile = "{stem}.toml"\n'
        (stage / "mod.toml").write_text(source, encoding="utf-8")
        validate(baseline, stage, args.rear_attachment, args.clamshell_test)
        stage.rename(output)
    print(f"Package: {output}")


if __name__ == "__main__":
    main()
