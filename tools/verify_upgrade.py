"""Verify migration and diagnostic playback on private copies of two trusted Windows ZIPs."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import tomllib
import zipfile

from capture_checkpoint import digest
from check_release import ADAPTIVE, ROOT, ROMS, require, manifests

EXE = "DragonBallZBuusFuryRecomp.exe"


def unpack(archive, target):
    expected = Path(str(archive)+".sha256").read_text(encoding="utf-8-sig").split()[0]
    require(digest(archive) == expected.lower(), "Archive checksum mismatch")
    with zipfile.ZipFile(archive) as z:
        require(sum(i.file_size for i in z.infolist()) < 512*1024**2, "Unexpected package size")
        for entry in z.infolist():
            path = Path(entry.filename)
            require(not path.anchor and ".." not in path.parts and ":" not in entry.filename
                    and path.suffix.lower() not in {".sav", ".gba", ".replay", ".pending"}
                    and not path.suffix.lower().startswith(".state"), "Unexpected archive member")
        z.extractall(target)
    exes = list(target.rglob(EXE))
    require(len(exes) == 1, "Expected one Windows game")
    game = exes[0].parent
    manifests(game/"mods/packages")
    return game


def run(args):
    out = args.output.resolve()
    require(not out.is_relative_to(ROOT), "Keep test data outside source control")
    require(digest(args.rom, "sha1") in ROMS and args.save.stat().st_size == 8192, "Check game and EEPROM")
    require(digest(args.bios, "sha1") == "300c20df6731a33952ded8c436f7f186d25d3492", "Check BIOS")
    out.mkdir(parents=True, exist_ok=False)
    require(shutil.disk_usage(out).free > 2*1024**3, "Insufficient free space")
    env = {k: v for k,v in os.environ.items() if not k.upper().startswith("GBARECOMP_")}
    env.update(SDL_JOYSTICK_HIDAPI="0", SDL_XINPUT_ENABLED="0", SDL_JOYSTICK_RAWINPUT="0",
               SDL_DIRECTINPUT_ENABLED="0", SDL_AUDIODRIVER="dummy")
    report = {key: digest(getattr(args, key)) for key in ("previous","candidate","rom","save")}
    with tempfile.TemporaryDirectory(dir=out, prefix="migration-") as temp:
        old = unpack(args.previous, Path(temp)/"old")
        new = unpack(args.candidate, Path(temp)/"clean install")
        for source, name in [(args.rom,"test.gba"),(args.bios,"bios.bin"),(args.save,"test.sav")]:
            shutil.copyfile(source, old/name)
        version, = (old/"mods/packages"/ADAPTIVE).iterdir()
        state = ('format_version = 1\n[[package]]\n'
                 f'id = "{ADAPTIVE}"\nversion = "{version.name}"\n'
                 f'[[feature]]\npackage_id = "{ADAPTIVE}"\nid = "adaptive-view"\nenabled = false\n')
        (old/"mods/state.toml").write_text(state, encoding="utf-8")

        def launch(folder, name, mode, route=None, replay=None):
            directory = out/name
            directory.mkdir()
            env.update(GBARECOMP_DIAGNOSTICS=str(mode), GBARECOMP_DIAGNOSTICS_DIR=str(directory))
            cmd = [folder/EXE, "--rom", folder/"test.gba", "--bios", folder/"bios.bin",
                   "--save-path", folder/"test.sav", "--volume", "0", "--view-width", "240"]
            if replay:
                cmd.extend(["--replay-diagnostic", replay])
            else:
                cmd.extend(["--input-script", ROOT/"tools/routes"/route, "--capture-out", directory,
                            "--capture-size", "240x160", "--capture-from", "600", "--capture-to", "960",
                            "--capture-every", "30", "--exit-at-frame", "962"])
            with (directory/"run.log").open("wb") as stream:
                subprocess.run(cmd, env=env, cwd=folder, stdout=stream, stderr=subprocess.STDOUT,
                               check=True, timeout=300)
            log = (directory/"run.log").read_text(errors="replace")
            if folder == new:
                require("self_heal_coverage=FULLY_STATIC dispatch_misses=0" in log, "Check dispatch coverage")
            if not replay:
                require("view_width=240 " in log and len(list(directory.glob("frame_*.png"))) == 13,
                        "Check viewport and capture count")
                require("diagnostic_replay="+("recording" if mode else "off") in log,
                        "Recording mode mismatch")
                require(bool(list(directory.glob("*.replay"))) == bool(mode), "Unexpected recording files")
            print(name, "OK", flush=True)
            return log

        launch(old, "old-save", 0, "west-city-save.txt")
        profile = tomllib.loads((old/"mods/state.toml").read_text(encoding="utf-8-sig"))
        require(any(f.get("package_id") == ADAPTIVE and f.get("id") == "adaptive-view"
                    and f.get("enabled") is False for f in profile["feature"]), "Expected classic mode")
        saved = digest(old/"test.sav")
        require(saved != report["save"] and (old/"test.sav").stat().st_size == 8192, "Save not updated")
        report["updated_save"] = saved
        for name in ("test.gba","bios.bin","test.sav","mods/state.toml"):
            shutil.copyfile(old/name, new/name)
        env["GBARECOMP_BF_SHORTCUTS"] = "0"
        launch(new, "off", 0, "west-city-walk.txt")
        recording = launch(new, "on", 1, "west-city-walk.txt")
        require("gaps=0" in recording, "Incomplete recording")
        for image in (out/"off").glob("frame_*.png"):
            require(digest(image) == digest(out/"on"/image.name), f"Recording changed {image.name}")
        segments = sorted((out/"on").glob("*.replay"))
        require(segments and segments[0].name.endswith("-000001.replay"), "Missing first segment")
        replay = segments[0]
        report["segments"] = len(segments)
        log = launch(new, "playback", 0, replay=replay)
        match = re.search(r"replay MATCHED: all (\d+) recorded frames", log)
        require(match and int(match[1]) >= 900, "Replay not fully verified")
        require(digest(new/"test.sav") == saved == digest(old/"test.sav"), "EEPROM changed")
        require(tomllib.loads((new/"mods/state.toml").read_text(encoding="utf-8-sig")) == profile, "Profile changed")
        report["matched"] = int(match[1])
        report["exe"] = digest(new/EXE)
        (out/"report.json").write_text(json.dumps(report, indent=2))
        print("PASS", report["matched"], "frames reproduced")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ("previous","candidate","rom","bios","save","output"):
        cli.add_argument("--"+key, type=Path, required=True)
    run(cli.parse_args())

