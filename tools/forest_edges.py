"""Audit authored pixels, both margins and audio in East District 439 and at school."""
import argparse
from PIL import Image
import json
from pathlib import Path

from audit_checkpoint import audit
from capture_checkpoint import audio_report, digest, run as capture
from check_release import ROOT, ROMS, require
from measure_field_edges import audit_pair

CHECKPOINTS = ("bridge", "forest", "path", "north", "fourth-reload")


def check_wall(original, extended, wall, expected):
    # A black outline in the authored brickwork becomes RGB 48 on the LCD.
    # Check the whole added masonry against a native view with the title gone.
    meta = json.loads((wall/"inputs.json").read_text())
    require(all(meta[k] == expected[k] for k in ("exe", "rom", "bios"))
            and meta["state"] != expected["state"], "Wrong wall reference")
    audit(wall, "run", True, 5, 15, 5)
    for n in (5, 10, 15):
        name = f"frame_{n:06}.png"
        native = Image.open(wall/"run-240"/name).convert("RGB")
        require(native.crop((0, 112, 16, 160)).tobytes() ==
                native.crop((16, 112, 32, 160)).tobytes(), "Missing brick pattern")
        for width in (320, 480):
            margin = (width - 240) // 2
            old = Image.open(original/f"run-{width}"/name).convert("RGB")
            new = Image.open(extended/f"run-{width}"/name).convert("RGB")
            for x in (*range(margin), *range(width-margin, width)):
                # The left-facing control has scrolled 45 pixels from the pad.
                donor = (x - margin + 45) % 16
                require(new.getpixel((x, 128)) == native.getpixel((donor, 128))
                        == (48, 48, 48), "School wall outline changed")
                if old.getpixel((x, 129)) == (48, 48, 48):
                    require(all(new.getpixel((x, y)) == native.getpixel((donor, y))
                                for y in range(112, 160)), "School masonry mismatch")


def compare_pair(original, extended, expected, wall=None):
    for folder in (original, extended):
        metadata = json.loads((folder/"inputs.json").read_text())
        require(all(metadata.get(k) == v for k, v in expected.items()), "Incorrect capture source")
        result = audit(folder, "run", True, 5, 15, 5)
        require(result.get("state_sha256") == expected["state"] and not result["input.txt"],
                "Unexpected state or input script")
    measurements = audit_pair(original, extended)
    require(measurements["480"]["before"] > 0, "Control no longer exposes the original gap")
    if wall:
        check_wall(original, extended, wall, expected)
    for width in ("320", "480"):
        outline = (int(width)-240)*3 if wall else 0
        require(measurements[width]["after"] == outline, f"Unfilled {width}px margin")
        measurements[width]["verified_outline"] = outline
    audio = audio_report(extended)
    require(audio == audio_report(original), "Scenery changed mixer output")
    return dict(widths=measurements, audio=audio)


def run(args):
    out = args.output.resolve()
    require(not out.is_relative_to(ROOT), "Keep recordings outside source")
    campaign = json.loads((args.campaign/"summary.json").read_text())
    sha = digest(args.rom, "sha1")
    require(sha in ROMS, "Unknown image")
    language = "ES" if sha == "ee667f656f6c3a128b9d59c657b3686e58b23eb5" else "USA"
    require(campaign["language"] == language and campaign["source"] == "sequence", "Wrong campaign")
    out.mkdir(parents=True, exist_ok=False)
    identity = dict(exe=digest(args.package/"DragonBallZBuusFuryRecomp.exe"),
                    rom=digest(args.rom), bios=digest(args.bios))
    results = {}
    steps = args.checkpoints or CHECKPOINTS
    require(len(set(steps)) == len(steps), "Repeated capture point")
    require("campus-reload" not in steps or args.wall, "Provide a native wall reference")
    for step in steps:
        state = args.campaign/step/"last.state"
        reference = campaign["stages"][step]["state"]
        require(digest(state) == reference, f"Changed state at {step}")
        base = (args.reuse or out)/step
        if not args.reuse:
            for name in ("original", "extended"):
                capture(argparse.Namespace(package=args.package, rom=args.rom, bios=args.bios,
                        save=None, state=state, inputs=None, output=base/name,
                        original_edges=name == "original", moved_hud=True, audio=True,
                        first=5, last=15, step=5))
        results[step] = compare_pair(base/"original", base/"extended", dict(identity, state=reference),
                                     args.wall if step == "campus-reload" else None)
        print("PASS", step, results[step]["widths"]["480"], flush=True)
    (out/"summary.json").write_text(json.dumps(dict(language=language, inputs=identity,
                                    checkpoints=results), indent=2))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ("package", "rom", "bios", "campaign", "output"):
        cli.add_argument("--"+key, type=Path, required=True)
    cli.add_argument("--wall", type=Path, help="Native school wall control after walking left")
    cli.add_argument("--checkpoints", nargs="+", choices=CHECKPOINTS+("campus-reload",),
                     help="Select specific scenes, including the school if recorded")
    cli.add_argument("--reuse", type=Path, help="Recheck the original capture folders")
    run(cli.parse_args())
