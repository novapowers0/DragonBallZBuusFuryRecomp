"""Verify two paths from the bridge to the forest and Orange Star High School."""
import argparse
import hashlib
import json
from pathlib import Path

from check_release import ROOT, ROMS, png, require
from first_save import ROUTES, verify_battery
from replay_route import digest, run as replay

# The bridge includes the title-screen restart. All other input times are
# relative to the preceding checkpoint, except the cold restarts.
STAGES = [
    ("bridge", "school-bridge.txt", 3253,
     "6585be95a61b58fcab2a9bc35c6b08aff26967f01ccf6673ebf49d2c0f8163cb",
     "6585be95a61b58fcab2a9bc35c6b08aff26967f01ccf6673ebf49d2c0f8163cb"),
    ("forest", "bridge-run.txt", 544,
     "cd33f13563949ad38f7d6a2a61b7c946c4d4ebfb636192f04f4194c591cdf37f",
     "cd33f13563949ad38f7d6a2a61b7c946c4d4ebfb636192f04f4194c591cdf37f"),
    ("path", "forest-path.txt", 358,
     "f0ec3f551b712ac6b277a25abb031e6cf4feb7cb389bc177dd5f2f12bd7f5be9",
     "f0ec3f551b712ac6b277a25abb031e6cf4feb7cb389bc177dd5f2f12bd7f5be9"),
    ("north", "school-north.txt", 1755,
     "f485b35ba4b7be55632799a08b52684df2d94ff2e996aa9228ce38c8c420a24a",
     "f485b35ba4b7be55632799a08b52684df2d94ff2e996aa9228ce38c8c420a24a"),
    ("fourth-save", "forest-save.txt", 675,
     "4f630e433889a6b4b9cb064451990be36901217d1fc15e6d1f0c92f392c6406a",
     "014c0a852611e565e93e893aef267d24a47995f9a5618934005d949fa366d473"),
    ("fourth-reload", "load-slot-one.txt", 1050,
     "ffc0cc73a9eb8d188692ab50b05a64b32874abbd94bbf1e91366cdc3e2c9840a",
     "948acddd48188e565a4a41855da5c2da2b7de5bafcca433c9031700020ad5589"),
]


SCHOOL = [
    ("nimbus", "way-nimbus.txt", 1027,
     "4b1d6bc5b25cff652e2ff3919e2e11b1a4040fc3c2f819418803233ba9ed1794",
     "581d0ce98401e63d57f1dfdf0ec913909b2f346632cae6e7ad4d7163a9000111"),
    ("bank", "way-bank.txt", 1891,
     "5c06160229f9702880afce26e21547bbbeb758470820dfbf74a1b0a5fc6fb8d4",
     "d4c68b6df83f7d89255957cd280fba8eb5b20de01c013e8099c0e87f9a85b0dd"),
    ("videl", "way-videl.txt", 2726,
     "0766777b790afa95b81145ec819a33641ef1a4820f2913d496131230ae95797f",
     "957217b8487700d81b9135f881969a4e7fd0556db40cd7134d1a6e95a7c11715"),
    ("school", "way-campus.txt", 1587,
     "8aaf798b0b14df180df831e20833aa520e9bc4a190a6164802ebffbf651812bc",
     "1aecae4dfc0af01ba7059a4eef7d64bf130ba0f791cc4b3874a99fd2e879e36f"),
    ("campus-save", "campus-save.txt", 600,
     "b3d7e64c1241a5796e367ba69b75610c9b045976ce129914003aca833846ae59",
     "9981b2537d1deb7dbd18f9dccff3e4ce94f9b18705c319ec65bc33f5553c51b0"),
    ("campus-reload", "load-slot-one.txt", 1050,
     "61e936ee6bda5de0a1009455d35dcb515ec4a19b67e2abea144f39a245b07b5f",
     "b2addbedd7883579d9355a0a28668ee6d80e46dcb1d26b029cb95d89a2ead0f9"),
]


CLASSROOM = [
    ("class", "campus-class.txt", 963,
     "11f9ff0bf4b346fbd09a9d25ec37f30ecf6917293fb33d3a78265bb68edb7c9d",
     "f80b135dcdf41d2a55fbd6f458d01782d004acbf90e887cbae11d55e06c8f8b1"),
    ("lesson", "campus-lesson.txt", 4704,
     "ae87220d731a2f7cfa8662d006677cd624f3bfb28689c83b10df73f239df842b",
     "bc63004359fb55249592ec3af902af8e42c50465fb127b1011060a63ce00b720"),
    ("exit", "campus-exit.txt", 1697,
     "f661396461bfb354d40794b7556a0a3a4aa4b4ec9295d34358d6eb9b141e882f",
     "831a725668179e26bad639b7249b8085ca7de3cb4ccb0f274cf166b7a05c522b"),
    ("west", "campus-west.txt", 1634,
     "3fb65168ce91def854e509d4691bb9ed7a7e173897b82cf20bfaae9fb85c23a1",
     "193190d9deb06ecdc5fa5446c1dd6fa70e06348bfb06bbca7461e15d5d6b42fc"),
]


def stages(language, classroom=True):
    for step, route, frames, es, usa in STAGES + SCHOOL + (CLASSROOM if classroom else []):
        # The USA cutscene releases control later. The final input is neutral.
        if step == "videl" and language == "USA":
            frames += 180
        yield step, route, frames, es, usa


def run(args):
    out = args.output.resolve()
    require(not out.is_relative_to(ROOT), "Keep recordings outside source")
    sha = digest(args.rom, "sha1")
    require(sha in ROMS, "Unknown image")
    language = "ES" if sha == "ee667f656f6c3a128b9d59c657b3686e58b23eb5" else "USA"
    source = json.loads((args.campaign/"summary.json").read_text())
    save = args.campaign/"third-save/run.sav"
    require(source["language"] == language and source["source"] == "sequence" and
            digest(save) == source["third_save"] != source["save"] and
            save.stat().st_size == 8192, "Wrong third save")
    if args.audit_only:
        require(out.is_dir(), "Existing campaign folder required")
        require(bool(args.package) == bool(args.package_output),
                "Specify both --package and --package-output to test a new package")
    else:
        require(not args.package_output, "--package-output requires --audit-only")
        out.mkdir(parents=True, exist_ok=False)
    identity = {k: digest(getattr(args, k)) for k in ("exe", "config", "rom")}
    evidence = {}
    parent = None
    for step, route, frames, es, usa in stages(language, not args.stop_at_save):
        target = out/step
        # These are independent routes from the same crossing.
        if step == "nimbus":
            parent = "bridge"
        saving = step in ("fourth-save", "campus-save")
        if step in ("fourth-reload", "campus-reload"):
            parent = None
        battery = save if step == "bridge" else out/"fourth-save/run.sav"
        if step == "campus-reload":
            battery = out/"campus-save/run.sav"
        if not args.audit_only:
            replay(argparse.Namespace(exe=args.exe, config=args.config, rom=args.rom,
                   bios=args.bios, inputs=ROUTES/route, output=target, frames=frames,
                   reference=None, shortcuts=False, save=None if parent else battery,
                   resume=out/parent if parent else None, expect_save=saving))
        info = json.loads((target/"report.json").read_text())
        log = (target/"run.log").read_text(errors="replace")
        start = evidence[parent]["end"] if parent else 0
        require(all(info[k] == v for k, v in identity.items()) and not info["shortcuts"]
                and info["inputs"] == digest(ROUTES/route)
                and (info["start_frame"], info["frames"], info["end_frame"]) ==
                    (start, frames, start + frames)
                and info["last_png"] == digest(target/"last.png")
                and info["state"] == digest(target/"last.state")
                and "dispatch_misses=0 interpreted_insns=0" in log,
                f"Changed trace or execution at {step}")
        flushed = "save_flushed " in log
        require(flushed == saving, f"Unexpected EEPROM behavior during {step}")
        if saving:
            require((target/"run.sav").stat().st_size == 8192 and
                    info["final_save"] == digest(target/"run.sav") != source["third_save"],
                    "No progress saved")
        if parent:
            require(info["initial_state"] == evidence[parent]["state"], "Wrong source")
        else:
            require(info["initial_save"] == info["final_save"] == digest(battery)
                    == digest(target/"run.sav"), "Save changed")
        rgb = hashlib.sha256(png(target/"last.png", 240)).hexdigest()
        require(rgb == (es if language == "ES" else usa), f"Review {step} in {target}")
        evidence[step] = dict(parent=parent, end=info["end_frame"], rgb=rgb, state=info["state"])
        parent = step
        print("PASS", language, step, info["end_frame"], flush=True)
    require(digest(save) == source["third_save"], "Original save changed")
    result = dict(language=language, source="sequence", exe=digest(args.exe),
                  third_save=digest(save), fourth_save=digest(out/"fourth-save/run.sav"),
                  campus_save=digest(out/"campus-save/run.sav"),
                  config=digest(args.config), stages=evidence)
    if args.audit_only and not args.package:
        print(json.dumps(result, indent=2))
        return
    root = out
    if args.package_output:
        root = args.package_output.resolve()
        require(not root.is_relative_to(ROOT), "Keep recordings outside source")
        root.mkdir(parents=True, exist_ok=False)
    summary = root/"summary.json"
    summary.write_text(json.dumps(result, indent=2))
    if args.package:
        failures = {}
        for step, key, folder in (("fourth", "package", "package"),
                                  ("campus", "campus_package", "campus-package")):
            try:
                result[key] = verify_battery(out/f"{step}-save/run.sav", out/f"{step}-reload",
                                             root/folder, args.package, args.rom, args.bios,
                                             native=(args.exe, args.config))
            except ValueError as exc:
                failures[step] = str(exc)
            result["package_errors"] = failures
            summary.write_text(json.dumps(result, indent=2))
        require(not failures, f"Package checks failed: {failures}")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ("exe", "config", "rom", "bios", "campaign", "output"):
        cli.add_argument("--"+key, type=Path, required=True)
    cli.add_argument("--package", type=Path, help="Restart both saves on the clean Windows package")
    cli.add_argument("--stop-at-save", action="store_true", help="End at the campus restart for earlier builds")
    cli.add_argument("--package-output", type=Path, help="Fresh folder for a package audit of an existing route")
    cli.add_argument("--audit-only", action="store_true", help="Check existing CPU traces without replaying")
    run(cli.parse_args())
