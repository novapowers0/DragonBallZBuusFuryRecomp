"""Replay a frame-indexed route in the original Windows SDL2 build on private copies."""
import argparse
from pathlib import Path
import json
import os
import shutil
import subprocess
import tempfile
import tomllib

from capture_checkpoint import digest
from check_release import ADAPTIVE, ROOT, ROMS, require, manifests

BUTTONS = "A B SELECT START RIGHT LEFT UP DOWN R L".split()


def trace(lines, base=0):
    last = -1
    for line in lines:
        text = line.partition("#")[0].strip()
        if not text:
            continue
        frame, keys = text.split()
        frame = int(frame)
        require(frame > last, "Frames must increase")
        last = frame
        mask = 1023
        if keys != "-":
            for key in keys.split("+"):
                mask &= ~(1 << BUTTONS.index(key))
        yield f"{base + frame},0x{mask:x}\n"


def verified_start(folder, identity):
    data = json.loads((folder/"report.json").read_text(encoding="utf-8"))
    for name in ("rom", "exe", "config", "shortcuts"):
        require(data[name] == identity[name], f"Starting checkpoint differs in {name}")
    require(data["state"] == digest(folder/"last.state"), "Checkpoint was modified")
    require(identity.get("overlay") == data.get("overlay"), "Different language resource")
    start = data.get("end_frame", data["frames"])
    require(type(start) is int and start > 0, "Invalid checkpoint frame")
    return start


def run(args):
    out = args.output.resolve()
    require(not out.is_relative_to(ROOT), "Keep test data outside source control")
    require(digest(args.rom, "sha1") in ROMS, "Unknown game image")
    require(digest(args.bios, "sha1") == "300c20df6731a33952ded8c436f7f186d25d3492", "Wrong BIOS")
    require(0 < args.frames <= 30000, "Use a bounded route")
    if args.save:
        require(args.save.stat().st_size == 8192, "Expected 8192-byte EEPROM")
    report = {key: digest(getattr(args, key)) for key in ("inputs","rom","exe","config")}
    report["shortcuts"] = args.shortcuts
    overlay = getattr(args, "overlay", None)
    if overlay:
        report["overlay"] = digest(overlay)
    first = verified_start(args.resume, report) if args.resume else 0
    events = list(trace(args.inputs.read_text(encoding="utf-8-sig").splitlines(), first))
    require(events and int(events[-1].split(",")[0]) < first + args.frames, "Missing or late events")
    folder = args.exe.resolve(strict=True).parent
    require((folder/"SDL2.dll").is_file() and not (folder/"SDL3.dll").exists(), "Expected the SDL2 build")
    packages = folder/"mods/packages"
    manifests(packages)
    manifest, = (packages/ADAPTIVE).glob("*/manifest.toml")
    version = tomllib.loads(manifest.read_text(encoding="utf-8-sig"))["version"]
    out.mkdir(parents=True, exist_ok=False)
    require(shutil.disk_usage(out).free > 512*1024**2, "Insufficient free space")
    (out/"input.csv").write_text("".join(events), encoding="ascii")
    env = {k:v for k,v in os.environ.items() if not k.upper().startswith("GBARECOMP_")}
    env.pop("BF_SPAIN_TEXT", None)
    if overlay:
        env["BF_SPAIN_TEXT"] = str(overlay.resolve(strict=True))
    env.update(SDL_AUDIODRIVER="dummy", GBARECOMP_DIAGNOSTICS="0",
               GBARECOMP_BF_SHORTCUTS="1" if args.shortcuts else "0",
               GBARECOMP_INPUT_REPLAY=str(out/"input.csv"))
    filmstrip = args.filmstrip
    if filmstrip:
        require(0 < filmstrip <= args.frames, "Unusable filmstrip stride")
        start = ((first // filmstrip) + 1) * filmstrip
        count = (first + args.frames - start) // filmstrip + 1
        require(count > 0, "Filmstrip starts after the route")
        (out/"frames").mkdir()
        env.update(GBARECOMP_FRAMEDUMP_DIR=str(out/"frames"),
                   GBARECOMP_FRAMEDUMP_START=str(start),
                   GBARECOMP_FRAMEDUMP_COUNT=str(count),
                   GBARECOMP_FRAMEDUMP_EVERY=str(filmstrip))
    with tempfile.TemporaryDirectory(dir=out) as name:
        game = Path(name)
        for file in folder.glob("*.dll"):
            shutil.copyfile(file, game/file.name)
        for src, dst in ((args.exe,"game.exe"), (args.rom,"test.gba"), (args.bios,"bios.bin"),
                         (args.config,"game.toml")):
            shutil.copyfile(src,game/dst)
        target = game/"mods/packages"/ADAPTIVE/version
        target.mkdir(parents=True)
        shutil.copyfile(manifest, target/"manifest.toml")
        (game/"mods/state.toml").write_text(
            f'format_version = 1\n[[package]]\nid = "{ADAPTIVE}"\nversion = "{version}"\n'
            f'[[feature]]\npackage_id = "{ADAPTIVE}"\nid = "adaptive-view"\nenabled = false\n')
        if args.save:
            shutil.copyfile(args.save, out/"run.sav")
        cmd = [game/"game.exe", "--rom", game/"test.gba", "--bios", game/"bios.bin",
               "--save-path", out/"run.sav", "--state-dir", out, "--volume", "0", "--view-width", "240", "--frames", str(args.frames),
               "--no-window", "--dump-png", out/"last.png", "--dump-state", out/"last.state"]
        if args.resume:
            shutil.copyfile(args.resume/"last.state", game/"initial.state")
            report["initial_state"] = digest(game/"initial.state")
            cmd.extend(["--load-state", game/"initial.state"])
        with (out/"run.log").open("wb") as stream:
            subprocess.run(cmd, cwd=game, env=env, stdout=stream, stderr=subprocess.STDOUT,
                           check=True, timeout=600)
    log = (out/"run.log").read_text(errors="replace")
    if overlay:
        require("locale=es-ES entries=4200" in log, "Spanish resources not loaded")
    if args.resume:
        require("savestate_loaded " in log and f"start_frame={first} " in log, "Wrong start frame")
    require(f"ppu_frames={first+args.frames} " in log and "input_replay=ENABLED" in log and
            "self_heal_coverage=FULLY_STATIC dispatch_misses=0 interpreted_insns=0 healed_native=0" in log, "Inspect execution log")
    if args.save:
        report["initial_save"] = digest(args.save)
    if (out/"run.sav").exists():
        require((out/"run.sav").stat().st_size == 8192, "Incomplete output save")
        report["final_save"] = digest(out/"run.sav")
    if args.expect_save:
        require("save_flushed " in log and "final_save" in report and
                report.get("initial_save") != report["final_save"], "No new battery save")
    report.update(frames=args.frames, start_frame=first, end_frame=first+args.frames,
                  last_png=digest(out/"last.png"), state=digest(out/"last.state"))
    if filmstrip:
        shots = sorted((out/"frames").glob("f_*.png"))
        require(len(shots) == count, "Incomplete filmstrip")
        report["filmstrip"] = dict(every=filmstrip, start=start, count=count,
                                   frames=[int(p.stem[2:]) for p in shots])
    if args.reference:
        require(report["last_png"] == digest(args.reference), "Destination differs from reference PNG")
    report["review"] = "Exact reference PNG" if args.reference else "Confirm destination visually"
    (out/"report.json").write_text(json.dumps(report,indent=2))
    print("PASS route execution. Review last.png to confirm destination.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ("exe", "config", "rom", "bios", "output", "inputs"):
        cli.add_argument("--"+key, type=Path, required=True)
    cli.add_argument("--overlay", type=Path, help="Local Spanish text resource")
    source = cli.add_mutually_exclusive_group()
    source.add_argument("--resume", type=Path, help="Verified route output, with local input frame zero")
    cli.add_argument("--reference", type=Path, help="Expected last PNG from a reviewed run")
    source.add_argument("--save", type=Path, help="Copy an existing EEPROM into the private run")
    cli.add_argument("--expect-save", action="store_true", help="Require a new EEPROM write")
    cli.add_argument("--shortcuts", action="store_true")
    cli.add_argument("--filmstrip", type=int, default=0, metavar="EVERY",
                     help="Dump every EVERY-th guest frame into output/frames")
    cli.add_argument("--frames", type=int, required=True)
    run(cli.parse_args())

