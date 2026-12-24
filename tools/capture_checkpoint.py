"""Run a short, muted three-width check in a private copy of a clean Windows package."""
import argparse
from compare_audio import compare_audio
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import tomllib

from audit_checkpoint import audit
from check_release import ADAPTIVE, ROMS, ROOT, manifests, require


def digest(path, algorithm="sha256"):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, algorithm).hexdigest()


def prepare_package(args, capture_count=0):
    base = args.package.resolve(strict=True)
    output = args.output.resolve()
    require(not output.is_relative_to(base) and not output.is_relative_to(ROOT),
            "Use a fresh output folder outside the package and repository")
    require(digest(args.rom, "sha1") in ROMS, "Unknown game image")
    require(digest(args.bios, "sha1") == "300c20df6731a33952ded8c436f7f186d25d3492",
            "Wrong BIOS")
    if args.save:
        require(args.save.stat().st_size == 8192, "Expected 8192-byte EEPROM")
    exe_name = "DragonBallZBuusFuryRecomp.exe"
    require((base/exe_name).is_file() and (base/"SDL3.dll").is_file(), "Expected the GPU package")
    require(not (base/"mods/state.toml").exists(), "Use a fresh extraction, not a player folder")
    files = list(base.rglob("*"))
    for item in files:
        require(not item.is_symlink() and not getattr(item, "is_junction", lambda: False)()
                and item.suffix.lower() not in (".gba", ".sav", ".replay", ".pending")
                and not item.suffix.lower().startswith(".state"), "Unclean package")
    packages = base/"mods/packages"
    manifests(packages)
    versions = list((packages/ADAPTIVE).glob("*/manifest.toml"))
    require(len(versions) == 1, "Expected one adaptive package")
    version = tomllib.loads(versions[0].read_text(encoding="utf-8-sig"))["version"]
    output.mkdir(parents=True, exist_ok=False)
    budget = sum(p.stat().st_size for p in files if p.is_file()) + 3*capture_count*300000 + 512*1024**2
    require(shutil.disk_usage(output).free > budget, "Insufficient free space")
    env = os.environ.copy()
    for key in list(env):
        if key.upper().startswith("GBARECOMP_"):
            del env[key]
    env.update(SDL_JOYSTICK_HIDAPI="0", SDL_XINPUT_ENABLED="0", SDL_JOYSTICK_RAWINPUT="0",
               SDL_DIRECTINPUT_ENABLED="0", SDL_AUDIODRIVER="dummy")
    return base, output, exe_name, version, env


def audio_report(output):
    """Compare the game mixer before the host output volume, not the speakers."""
    comparison = compare_audio(output, measure=False)
    require(comparison["exact"], "Audio differs between widths")
    native = comparison["widths"]["240"]
    return {"pcm_sha256": native["sha256"], "samples_per_channel": native["samples_per_channel"],
            "peaks": native["peaks"]}


def run(args):
    import PIL.Image  # check prerequisite before launching
    require(0 <= args.first <= args.last <= 10000 and args.step > 0 and
            (args.last-args.first)//args.step < 500, "Use shorter checkpoints")
    count = 1+(args.last-args.first)//args.step
    base, output, exe_name, version, env = prepare_package(args, count)
    metadata = {k: digest(v) for k, v in vars(args).items()
                if k in {"rom", "bios", "state", "save", "inputs"} and v}
    metadata["scenery"] = not args.original_edges
    metadata["exe"] = digest(base/exe_name)
    (output/"inputs.json").write_text(json.dumps(metadata, indent=2))
    if args.original_edges:
        env["GBARECOMP_BF_SCENERY"] = "0"
    with tempfile.TemporaryDirectory(dir=output, prefix="game-") as temp:
        game = Path(temp)
        shutil.copytree(base, game, dirs_exist_ok=True)
        shutil.copyfile(args.rom, game/"test.gba")
        shutil.copyfile(args.bios, game/"bios.bin")
        for width in (240, 320, 480):
            case = output/f"run-{width}"
            case.mkdir()
            config = ('format_version = 1\n[[package]]\n'
                      f'id = "{ADAPTIVE}"\nversion = "{version}"\n'
                      f'[[feature]]\npackage_id = "{ADAPTIVE}"\nid = "adaptive-view"\n'
                      f'enabled = {str(width != 240).lower()}\n')
            (game/"mods/state.toml").write_text(config, encoding="utf-8")
            cmd = [game/exe_name, "--bios", game/"bios.bin", "--rom", game/"test.gba",
                   "--save-path", case/"run.sav", "--state-dir", case,
                   "--volume", "0", "--view-width", str(width), "--capture-out", case,
                   "--capture-size", f"{width}x160", "--capture-from", str(args.first),
                   "--capture-to", str(args.last), "--capture-every", str(args.step),
                   "--exit-at-frame", str(args.last+2)]
            if args.audio or getattr(args, "record_audio", False):
                cmd.extend(["--capture-wav", case/"sound.wav"])
            if args.save:
                shutil.copyfile(args.save, case/"run.sav")
            if args.state:
                shutil.copyfile(args.state, case/"input.state")
                cmd.extend(["--load-state", case/"input.state"])
            if args.inputs:
                shutil.copyfile(args.inputs, case/"input.txt")
                cmd.extend(["--input-script", case/"input.txt"])
            with (case/"run.log").open("wb") as stream:
                subprocess.run(cmd, cwd=game, env=env, stdout=stream, stderr=subprocess.STDOUT,
                               timeout=300, check=True)
    report = audit(output, "run", args.moved_hud, args.first, args.last, args.step)
    if args.audio:
        report["audio"] = audio_report(output)
    (output/"report.json").write_text(json.dumps(report, indent=2))
    print(f"Edge rectangles for review: {len(report['edge_review'])} (see report.json)")
    print(f"PASS {count} frames at each width. {report['limits']}")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ("package", "rom", "bios", "output", "save", "state", "inputs"):
        cli.add_argument("--"+key, type=Path, required=key in ("package", "rom", "bios", "output"))
    cli.add_argument("--first", type=int, default=90)
    cli.add_argument("--last", type=int, default=94)
    cli.add_argument("--step", type=int, default=1)
    cli.add_argument("--audio", action="store_true", help="Require non-silent, matching PCM at all widths")
    cli.add_argument("--moved-hud", action="store_true")
    cli.add_argument("--original-edges", action="store_true", help="Disable decorative field extensions")
    run(cli.parse_args())
