"""Replay the first normal save and restart from the title, or audit a prior pair."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import re

from check_release import ROOT, ROMS, png, require
from capture_checkpoint import digest, run as capture
from replay_route import run as replay, trace

ROUTES = ROOT/"tools/routes"
SAVE_IMAGE = "e9cf6bb475d3b59d8c7535dcf40bd86adb13759825fe655d57be00f5e474e476"
LOAD_IMAGE = {
    "ES": "529abe410367a77b0cc5996994084312b3e9343be2df3595d09421dc9c9c248e",
    "USA": "0181a8fa8a875b1b431afaa7cf726ba27b9deaff3d0b0c60fc70b9e6d425f693",
}


# Reviewed 240x160 RGB status screens after matched movement with and without
# the last attack sequence. These checks cover the whole screen, including HP.
TRAINING = {
    "training": (2650, 25, {
        "ES": "ecf2dc4b58adf108f6b721492b5d1b09585b37d482bbedb8aa2a2536043e3dae",
        "USA": "0fcf4544f316b5a4afe21fe63da54b5c807829bca7f7787eba6b7a07c52ae9ea",
    }),
    "no-finisher": (2200, 0, {
        "ES": "f0657c0ea267f6e3941974c45d936038b0ff8a124bcd52d08d1f68200d8701fe",
        "USA": "61ce30381f39469b413e187eff34c1fb8e687c518059e521fc9aa84fa892a84e",
    }),
}


# Reopen the status screen after spending or cancelling the same three points.
STATS = {
    "accept": {"ES": "a9a345561ce6f1a3ab43a9ce1688387ecca9602466bc9f41b63363c786f922d9",
               "USA": "5311a196f4e55b201ca014b4869e6648eb34c145ea09f5ed4c93889d4c091549"},
    "cancel": {"ES": "c68d8fdf9d321bf212e6dfbaa3fac43746bc04a75695b3f07467d0fe56b5d2e0",
               "USA": "55f29a7df016437154107b8516d66fc7a317e0a09c2fddf912164898568cef49"},
}


def verify_stats(folder, start, case, language):
    before = json.loads((start/"report.json").read_text())
    info = json.loads((folder/"report.json").read_text())
    route = ROUTES/f"training-stats-{case}.txt"
    require(all(before[k] == info[k] for k in ("exe","config","rom","shortcuts")) and
            not info["shortcuts"] and before["inputs"] == digest(ROUTES/"chapter1-training.txt")
            and before["start_frame"] == 0 and before["end_frame"] == info["start_frame"] == 6255
            and info["initial_state"] == before["state"] == digest(start/"last.state"),
            "Unexpected training checkpoint")
    require(info["inputs"] == digest(route) and info["frames"] == 2705 and info["end_frame"] == 8960
            and (folder/"input.csv").read_text() == "".join(trace(route.read_text().splitlines(),6255)),
            "Incorrect stat allocation route")
    require(info["state"] == digest(folder/"last.state") and info["last_png"] == digest(folder/"last.png")
            and hashlib.sha256(png(folder/"last.png",240)).hexdigest() == STATS[case][language],
            "Review level 61 status")
    log = (folder/"run.log").read_text(errors="replace")
    require("savestate_loaded " in log and "start_frame=6255 " in log and "ppu_frames=8960 " in log
            and "self_heal_coverage=FULLY_STATIC dispatch_misses=0 interpreted_insns=0 healed_native=0" in log,
            "Check level 61 execution")
    return {"rgb": STATS[case][language], "level": 61, "unspent": 0 if case == "accept" else 3}


def verify(folder, identity, route, frames, expected):
    info = json.loads((folder/"report.json").read_text())
    for key, value in identity.items():
        require(info[key] == value, f"Unexpected {key} in {folder}")
    require(info["inputs"] == digest(ROUTES/route) and info["frames"] == frames,
            "Route or duration changed")
    require(info["start_frame"] == 0 and not info["shortcuts"] and "initial_state" not in info,
            "Expected an unassisted clean start")
    require(info["last_png"] == digest(folder/"last.png") and
            hashlib.sha256(png(folder/"last.png", 240)).hexdigest() == expected,
            f"Review destination in {folder}")
    events = trace((ROUTES/route).read_text().splitlines())
    require((folder/"input.csv").read_text() == "".join(events), "Recorded inputs differ")
    require(info["state"] == digest(folder/"last.state"), "State changed after recording")
    save = folder/"run.sav"
    require(save.stat().st_size == 8192 and digest(save) == info["final_save"], "EEPROM mismatch")
    log = (folder/"run.log").read_text(errors="replace")
    require("self_heal_coverage=FULLY_STATIC dispatch_misses=0 interpreted_insns=0 healed_native=0" in log
            and "gameplay_shortcuts=off" in log, "Check engine log")
    if route not in ("chapter1-first-save.txt", "chapter1-spain.txt"):
        require("save_loaded " in log and "size=8192/8192" in log and
                info["initial_save"] == info["final_save"], "Restart changed or failed to load EEPROM")
    else:
        require("save_flushed " in log and "initial_save" not in info, "No new save")
    return info["final_save"]


def palette_match(reference, actual):
    """Require a one-to-one global color substitution with no geometry changes."""
    require(len(reference) == len(actual) == 240*160*3, "Wrong status image size")
    mapping = {}
    for i in range(0,len(reference),3):
        src, dst = reference[i:i+3], actual[i:i+3]
        require(mapping.setdefault(src,dst) == dst, f"Changed status pixel at {i//3%240},{i//720}")
    require(len(set(mapping.values())) == len(mapping), "Merged status colors")
    return len(mapping)


def title_mask(pixels):
    # The two engines use different LCD palettes. The localized place name
    # is white text on a dark stripe, fully within these eight rows.
    strip = pixels[131*240*3:139*240*3]
    require(len(strip) == 8*240*3, "Missing title strip")
    bits = bytes(min(strip[i:i+3]) >= 200 for i in range(0, len(strip), 3))
    require(0 < sum(bits) < len(bits), "No readable area title")
    return bits


def ending_frame(log):
    # The window can present fewer frames than the GBA produces. Only the
    # last screenshot has an exact PPU counter in the shutdown statistics.
    rows = re.findall(r"\bppu_frames=(\d+) frames_presented=(\d+)\b", log)
    require(len(rows) == 1 and rows[0][1] == "751", "Missing capture endpoint")
    frame = int(rows[0][0])
    require(751 <= frame <= 30000, "Invalid PPU counter")
    return frame


def audit_package(gpu, restart, saved, rom, package, final_title=None):
    from audit_checkpoint import audit
    from compare_audio import compare_audio
    metadata = json.loads((gpu/"inputs.json").read_text())
    require(metadata["rom"] == rom and metadata["save"] == saved and
            metadata["inputs"] == digest(ROUTES/"load-slot-one.txt") and
            metadata["exe"] == digest(package/"DragonBallZBuusFuryRecomp.exe"),
            "Wrong package or inputs")
    results = audit(gpu, "run", True, 630, 750, 30)
    require(results["run.sav"] == saved, "Packaged restart changed the save")
    for width in (240, 320, 480):
        require(digest(gpu/f"run-{width}/input.txt") == metadata["inputs"], "Changed package inputs")
    audio = compare_audio(gpu)
    title = title_mask(png(restart/"last.png", 240))
    mismatches = []
    for frame in range(630, 751, 30):
        for width in (240, 320, 480):
            pixels = png(gpu/f"run-{width}"/f"frame_{frame:06}.png", width)
            margin = (width-240)//2
            center = b"".join(pixels[(y*width+margin)*3:(y*width+margin+240)*3] for y in range(160))
            actual = title_mask(center)
            expected = final_title if frame == 750 and final_title is not None else title
            if actual != expected:
                mismatches.append((frame, width, sum(x != y for x, y in zip(actual, expected))))
    require(not mismatches, f"Area title differs (frame, width, pixels): {mismatches}")
    return {"package_exe": metadata["exe"], "audio": audio, "title_frames": 15}


def verify_battery(save, restart, folder, package, rom, bios, reuse=False, native=None):
    """Restart from an EEPROM on the packaged engine at all three widths."""
    from capture_checkpoint import run as capture

    original = digest(save)
    if not reuse:
        capture(argparse.Namespace(package=package, rom=rom, bios=bios,
                save=save, state=None, inputs=ROUTES/"load-slot-one.txt",
                output=folder, original_edges=False, moved_hud=True, audio=True,
                first=630, last=750, step=30))
    meta = json.loads((folder/"inputs.json").read_text())
    require(meta["bios"] == digest(bios) and meta["scenery"] and "state" not in meta,
            "Unexpected BIOS, scenery mode or savestate")
    final_title = None
    if native:
        # Keep the four stable samples. Match the fifth against a cold boot
        # of the same EEPROM at the same emulated frame, including animation.
        exe, config = native
        ticks = {ending_frame((folder/f"run-{w}/run.log").read_text(errors="replace"))
                 for w in (240, 320, 480)}
        require(len(ticks) == 1, "Different PPU counters across widths")
        tick = ticks.pop()
        ref = folder/"native-final"
        if not ref.exists():
            replay(argparse.Namespace(exe=exe, config=config, rom=rom, bios=bios,
                   inputs=ROUTES/"load-slot-one.txt", output=ref, frames=tick,
                   reference=None, shortcuts=False, save=save, resume=None, expect_save=False))
        info = json.loads((ref/"report.json").read_text())
        require(info["rom"] == digest(rom) and info["exe"] == digest(exe) and
                info["config"] == digest(config) and info["inputs"] == meta["inputs"] and
                info["start_frame"] == 0 and info["end_frame"] == tick and not info["shortcuts"]
                and info["initial_save"] == info["final_save"] == original == digest(ref/"run.sav")
                and info["last_png"] == digest(ref/"last.png"), "Wrong native endpoint")
        final_title = title_mask(png(ref/"last.png", 240))
    report = audit_package(folder, restart, original, digest(rom), package, final_title)
    if native:
        report.update(final_ppu_frame=tick, final_title_pixels=sum(final_title),
                      final_native_png=info["last_png"])
    require(report["audio"]["exact"] and digest(save) == original,
            "Packaged restart changed the audio or save")
    return report


def run(args):
    import PIL.Image  # require PNG support before starting the game
    rom = digest(args.rom, "sha1")
    require(rom in ROMS, "Unknown game image")
    language = "ES" if rom == "ee667f656f6c3a128b9d59c657b3686e58b23eb5" else "USA"
    identity = {key: digest(getattr(args, key)) for key in ("exe", "config", "rom")}
    out = args.output.resolve()
    require(not out.is_relative_to(ROOT), "Keep test data outside source control")
    out.mkdir(parents=True, exist_ok=False)
    require(shutil.disk_usage(out).free > 1024**3, "Insufficient free space")
    overlay = getattr(args, "overlay", None)
    if overlay:
        require(language == "ES" and not (args.training or args.stats or args.package),
                "Spain route covers the first save and restart on the Spanish base only")
        identity["overlay"] = digest(overlay)
    first, restart = args.audit_pair or (out/"save", out/"restart")
    for folder, route, frames, image, saving in (
        (first, "chapter1-spain.txt" if overlay else "chapter1-first-save.txt",
         17280 if overlay else 16649, SAVE_IMAGE, True),
        (restart, "load-slot-one.txt", 1050, LOAD_IMAGE[language], False),
    ):
        if not args.audit_pair:
            replay(argparse.Namespace(exe=args.exe, config=args.config, rom=args.rom, bios=args.bios,
                   save=None if saving else first/"run.sav", inputs=ROUTES/route,
                   resume=None, shortcuts=False, frames=frames, output=folder, reference=None,
                   expect_save=saving, overlay=overlay))
        result = verify(folder, identity, route, frames, image)
        if saving:
            saved = result
        else:
            require(result == saved, "Restart used a different save")
    report = dict(identity, language="es-ES" if overlay else language, save=saved,
                  source="sequence", frames=17280 if overlay else 16649)
    print("PASS first save and title restart", language, flush=True)
    if args.training or args.stats:
        report["training"] = {}
        for case, (xp, zeni, images) in TRAINING.items():
            folder = out/case
            route = f"chapter1-{case}.txt"
            replay(argparse.Namespace(exe=args.exe, config=args.config, rom=args.rom, bios=args.bios,
                   save=first/"run.sav", inputs=ROUTES/route, resume=None, shortcuts=False,
                   frames=6255, output=folder, reference=None, expect_save=False))
            require(verify(folder, identity, route, 6255, images[language]) == saved,
                    "Training changed the original save")
            report["training"][case] = dict(frames=6255, rgb=images[language], xp=xp, zeni=zeni)
            print(f"PASS {case} status screen {xp} XP, {zeni} Zeni", flush=True)
    if args.stats:
        report["stats"] = {}
        for case in STATS:
            folder = out/f"stats-{case}"
            replay(argparse.Namespace(exe=args.exe, config=args.config, rom=args.rom, bios=args.bios,
                   save=None, inputs=ROUTES/f"training-stats-{case}.txt", resume=out/"training",
                   shortcuts=False, frames=2705, output=folder, reference=None, expect_save=False))
            report["stats"][case] = verify_stats(folder,out/"training",case,language)
            print(f"PASS level 61 {case}", flush=True)
    if args.package:
        gpu = args.audit_package or out/"package"
        if not args.audit_package:
            capture(argparse.Namespace(package=args.package, rom=args.rom, bios=args.bios,
                    save=first/"run.sav", state=None, inputs=ROUTES/"load-slot-one.txt",
                    output=gpu, original_edges=False, moved_hud=True, audio=False, record_audio=True,
                    first=630, last=750, step=30))
        report.update(audit_package(gpu, restart, saved, identity["rom"], args.package))
        print("PASS 15 localized titles and preserved EEPROM")
        print("Audio exact" if report["audio"]["exact"] else "REVIEW audio differs, see summary.json")
    (out/"summary.json").write_text(json.dumps(report, indent=2))
    if args.strict_audio:
        require(report["audio"]["exact"], "Audio differs between widths")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ("exe", "config", "rom", "bios", "output"):
        cli.add_argument("--"+key, type=Path, required=True)
    cli.add_argument("--overlay", type=Path, help="Local Spanish (Spain) text pack")
    cli.add_argument("--stats", action="store_true", help="Include training and level 61 stat decisions")
    cli.add_argument("--training", action="store_true", help="Also compare both training outcomes")
    cli.add_argument("--audit-pair", nargs=2, type=Path, metavar=("SAVE", "RESTART"))
    cli.add_argument("--package", type=Path, help="Also restart the new save on the clean SDL3 package")
    cli.add_argument("--audit-package", type=Path, help="Reuse a previous package capture folder")
    cli.add_argument("--strict-audio", action="store_true", help="Fail on any PCM difference")
    args = cli.parse_args()
    require(not args.strict_audio or args.package, "Strict audio needs --package")
    require(not args.audit_package or args.package, "Specify the package to verify")
    run(args)

