"""Audit chapter 1 arena captures against the reviewed SDL2 outcome."""
import argparse
import hashlib
import json
from pathlib import Path

from audit_checkpoint import audit
from capture_checkpoint import digest, audio_report
from check_release import ROOT, ROMS, png, require
from first_save import ROUTES, TRAINING, palette_match


def run(args):
    folder = args.capture
    meta = json.loads((folder/"inputs.json").read_text())
    start = json.loads((args.arena/"report.json").read_text())
    rom = digest(args.rom, "sha1")
    require(rom in ROMS and digest(args.rom) == start["rom"] == meta["rom"], "Wrong ROM")
    language = "ES" if rom == "ee667f656f6c3a128b9d59c657b3686e58b23eb5" else "USA"
    require(start["state"] == digest(args.arena/"last.state") == meta["state"] and
            start["inputs"] == digest(ROUTES/"chapter1-arena.txt") and
            start["frames"] == start["end_frame"] == 5244 and not start["shortcuts"] and
            start["initial_save"] == start["final_save"] == digest(args.arena/"run.sav"),
            "Unexpected arena checkpoint")
    require(meta["exe"] == digest(args.package/"DragonBallZBuusFuryRecomp.exe") and
            meta["inputs"] == digest(ROUTES/"arena-to-status.txt") and meta["scenery"],
            "Unexpected package, scenery mode or route")
    expected = png(args.status, 240)
    require(hashlib.sha256(expected).hexdigest() == TRAINING["training"][2][language],
            "Unverified reference status")
    result = audit(folder, "run", True, 0, 1020, 20)
    require(result["state_sha256"] == meta["state"] and result["input.txt"] == meta["inputs"],
            "Local copies differ from the route")
    # Skip the initial blank frame and the transition to the status screen
    # only when counting field gaps. All frames still undergo RGB comparison.
    gaps = [e for e in result["edge_review"] if 20 <= e["frame"] <= 940]
    require(not gaps, f"Check arena margins: {gaps[:3]}")
    colors = {}
    for w in (240,320,480):
        pixels = png(folder/f"run-{w}/frame_001020.png", w)
        x = (w-240)//2
        center = b"".join(pixels[(y*w+x)*3:(y*w+x+240)*3] for y in range(160))
        colors[w] = palette_match(expected, center)
    summary = dict(language=language, inputs=meta, captures=len(result["frames"])*3,
                   field_gaps=gaps, status_colors=colors, audio=audio_report(folder))
    require(not args.output.resolve().is_relative_to(ROOT), "Keep local results outside source")
    with args.output.open("x") as stream:
        json.dump(summary, stream, indent=2)
    print("PASS",language,"arena margins, status and PCM")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ("capture", "arena", "rom", "package", "status", "output"):
        cli.add_argument("--"+key, type=Path, required=True)
    run(cli.parse_args())
