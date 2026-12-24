"""Compare normal movement and held L on a walkable courtyard snapshot."""
import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile

from capture_checkpoint import prepare_package
from check_release import ADAPTIVE, require


def run(args):
    base, out, exe, version, env = prepare_package(args, 7)
    with tempfile.TemporaryDirectory(dir=out) as name:
        game = Path(name)
        shutil.copytree(base, game, dirs_exist_ok=True)
        for src, dst in ((args.rom,"test.gba"), (args.bios,"bios.bin"), (args.state,"input.state")):
            shutil.copyfile(src, game/dst)
        (game/"mods/state.toml").write_text(
            f'format_version = 1\n[[package]]\nid = "{ADAPTIVE}"\nversion = "{version}"\n'
            f'[[feature]]\npackage_id = "{ADAPTIVE}"\nid = "adaptive-view"\nenabled = false\n')
        for label, flag, keys in [("classic","0","LEFT"), ("faithful","0","LEFT+L"), ("enhanced","1","LEFT+L")]:
            case = out/label
            case.mkdir()
            script = case/"input.txt"
            script.write_text("0 "+keys+"\n48 -\n")
            env.update(GBARECOMP_DIAGNOSTICS="0", GBARECOMP_BF_SHORTCUTS=flag)
            cmd = [game/exe, "--rom", game/"test.gba", "--bios", game/"bios.bin",
                   "--load-state", game/"input.state", "--state-dir", case, "--volume", "0",
                   "--view-width", "240", "--input-script", script, "--capture-size", "240x160",
                   "--capture-out", case, "--capture-from", "0", "--capture-to", "60",
                   "--capture-every", "10", "--exit-at-frame", "62"]
            with (case/"run.log").open("wb") as stream:
                subprocess.run(cmd, cwd=game, env=env, stdout=stream, stderr=subprocess.STDOUT,
                               timeout=150, check=True)
            log = (case/"run.log").read_text(errors="replace")
            require("savestate_loaded " in log and "view_width=240 " in log and
                    "gameplay_shortcuts="+("on" if flag=="1" else "off") in log, "Check profile")
    check(out)


def check(out):
    from PIL import Image, ImageChops
    changes = 0
    for i in range(0, 61, 10):
        images = []
        for label in ("classic", "faithful", "enhanced"):
            with Image.open(out/label/f"frame_{i:06}.png") as im:
                require(im.size == (240,160), "Unexpected viewport")
                images.append(im.convert("RGB"))
        normal, held, fast = images
        # The original game changes the equipped item icon while holding L.
        delta = ImageChops.difference(normal, held).getbbox()
        if delta:
            x, y, x2, y2 = delta
            require(12 <= x < x2 <= 27 and 11 <= y < y2 <= 18, f"Unexpected movement at {i}")
        changes += bool(ImageChops.difference(held, fast).crop((0,32,240,160)).getbbox())
    require(changes >= 3, "No clear difference with turbo enabled")
    print("PASS 7 frames per mode, turbo differs at", changes)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ("package", "rom", "bios", "state", "output"):
        cli.add_argument("--"+key, type=Path, required=True)
    cli.set_defaults(save=None)
    run(cli.parse_args())

