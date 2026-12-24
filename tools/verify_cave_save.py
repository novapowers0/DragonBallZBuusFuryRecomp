"""Check the cave save on the packaged engine, starting at its title screen."""
import argparse
import hashlib
import json
from pathlib import Path

from audit_checkpoint import audit
from capture_checkpoint import audio_report, digest, run as capture
from cave_route import stages
from check_release import ROOT, ROMS, png, require
from first_save import ROUTES, palette_match, title_mask


def joined(language):
    events = []
    end = 0
    checks = {}
    for step, _, route, duration, reference in stages(language):
        if step not in ("restart", "equipment", "journal"):
            continue
        previous = -1
        for line in (ROUTES/(route+".txt")).read_text().splitlines():
            frame, key = line.split()
            index = int(frame)
            require(previous < index < duration, "Invalid input time")
            events.append(f"{end+index} {key}")
            previous = index
        require(events[-1].endswith(" -"), "Button held at segment boundary")
        end += duration
        checks[step] = end, reference
    return "\n".join(events)+"\n", checks


def verify_sequence(folder, language, rom, source):
    """Recheck the recorded branch and both save identities before package playback."""
    require(source["language"] == language and source["source"] == "sequence"
            and source["save"] != source["second_save"], "Wrong campaign")
    verified = {}
    for step, parent, route, duration, reference in stages(language):
        case = folder/step
        info = json.loads((case/"report.json").read_text())
        record = source["stages"][step]
        start = verified[parent]["end"] if parent else 0
        require(info["rom"] == rom and info["exe"] == source["exe"] and
                info["config"] == source["config"] and not info["shortcuts"]
                and info["inputs"] == digest(ROUTES/(route+".txt")), f"Wrong inputs in {step}")
        require(record["parent"] == parent and info["start_frame"] == start
                and info["frames"] == duration
                and record["end"] == info["end_frame"] == start + duration,
                f"Wrong timing in {step}")
        if parent:
            require(info["initial_state"] == verified[parent]["state"], f"Wrong parent in {step}")
        else:
            saved = source["second_save" if step == "restart" else "save"]
            require(info["initial_save"] == info["final_save"] == digest(case/"run.sav") == saved,
                    f"Wrong save in {step}")
        if step == "second-save":
            require(info["final_save"] == source["second_save"], "Unexpected new save")
        require(record["state"] == info["state"] == digest(case/"last.state")
                and record["rgb"] == reference == hashlib.sha256(png(case/"last.png", 240)).hexdigest(),
                f"Changed outcome in {step}")
        log = (case/"run.log").read_text(errors="replace")
        require("self_heal_coverage=FULLY_STATIC dispatch_misses=0 interpreted_insns=0 healed_native=0"
                in log, f"Check execution in {step}")
        verified[step] = record


def run(args):
    folder = args.campaign
    out = args.output.resolve()
    require(not out.is_relative_to(ROOT), "Keep recordings outside source")
    rom = digest(args.rom, "sha1")
    require(rom in ROMS, "Unknown image")
    language = "ES" if rom == "ee667f656f6c3a128b9d59c657b3686e58b23eb5" else "USA"
    source = json.loads((folder/"summary.json").read_text())
    verify_sequence(folder, language, digest(args.rom), source)
    save = folder/"second-save/run.sav"
    require(source["language"] == language and source["second_save"] == digest(save)
            and save.stat().st_size == 8192, "Unexpected cave save")
    events, checks = joined(language)
    out.mkdir(parents=True, exist_ok=False)
    if args.reuse:
        dest = args.reuse
        meta = json.loads((dest/"inputs.json").read_text())
        require(meta == dict(exe=digest(args.package/"DragonBallZBuusFuryRecomp.exe"),
                             rom=digest(args.rom), bios=digest(args.bios),
                             save=digest(save), scenery=True,
                             inputs=digest(dest/"run-240/input.txt")), "Different capture")
        require((dest/"run-240/input.txt").read_text(encoding="ascii") == events, "Wrong route")
        report = audit(dest, "run", True, 660, 1260, 15)
        require(report["input.txt"] == meta["inputs"] and "state_sha256" not in report,
                "Unexpected input or state")
        report["audio"] = audio_report(dest)
    else:
        inputs = out/"route.txt"
        inputs.write_text(events, encoding="ascii")
        dest = out/"package"
        capture(argparse.Namespace(package=args.package, rom=args.rom, bios=args.bios,
                save=save, state=None, inputs=inputs, output=dest, original_edges=False,
                moved_hud=True, audio=True, first=660, last=1260, step=15))
        report = json.loads((dest/"report.json").read_text())
    require(report["run.sav"] == digest(save) == source["second_save"], "Save changed")
    colors = {}
    # Input events use emulated frames. The packaged renderer counts presented
    # frames, skipping the initial boot. Match the animated cursor phase
    # of each localized reference without excluding any menu pixels.
    presented = dict(restart=660, equipment=1020 if language == "ES" else 1005, journal=1245)
    for step, (_, reference) in checks.items():
        frame = presented[step]
        expected = png(folder/step/"last.png", 240)
        require(hashlib.sha256(expected).hexdigest() == reference, "Unverified reference")
        colors[step] = {}
        for width in (240, 320, 480):
            pixels = png(dest/f"run-{width}/frame_{frame:06}.png", width)
            x = (width-240)//2
            center = b"".join(pixels[(y*width+x)*3:(y*width+x+240)*3] for y in range(160))
            if step == "restart":
                require(title_mask(expected) == title_mask(center), "Wrong destination")
                colors[step][width] = "title"
            else:
                colors[step][width] = palette_match(expected, center)
    summary = dict(language=language, colors=colors, save=digest(save),
                   exe=digest(args.package/"DragonBallZBuusFuryRecomp.exe"),
                   frames=len(report["frames"])*3, audio=report["audio"])
    (out/"summary.json").write_text(json.dumps(summary, indent=2))
    print("PASS", language, "cave save, equipment, journal and audio")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ("package", "rom", "bios", "campaign", "output"):
        cli.add_argument("--"+key, type=Path, required=True)
    cli.add_argument("--reuse", type=Path, help="Audit a prior package capture")
    run(cli.parse_args())
