"""Regenerate and check the existing 3CX package without rebuilding meshes."""

from pathlib import Path
import subprocess
import sys
import tomllib


def main():
    scripts = Path(__file__).resolve().parent
    repo = scripts.parents[1]
    package = repo / "jcb_3cx_loader"

    commands = (
        (scripts / "fit_config.py", repo, package),
        (scripts / "check_rig.py",),
        (scripts / "check_physics.py",),
    )
    for command in commands:
        print(f"Running {command[0].name}...", flush=True)
        result = subprocess.run([sys.executable, *command], cwd=repo)
        if result.returncode:
            return result.returncode

    with (package / "mod.toml").open("rb") as manifest:
        version = tomllib.load(manifest)["version"]
    with (package / "jcb_3cx.toml").open("rb") as machine:
        drive = next(drive for drive in tomllib.load(machine)["road_drive"]
                     if drive["name"] == "drive")

    print(f"Built v{version} with {drive['engine_torque']:g} N*m engine torque")
    print(f"Package: {package}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
