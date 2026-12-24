"""Reproduce the flight from an earlier campus save with no state restores."""
import argparse
import hashlib
import json
from pathlib import Path

from check_release import ROOT, ROMS, png, require
from first_save import ROUTES, verify_battery
from forest_route import SCHOOL, CLASSROOM
from replay_route import digest, run as replay, trace


EXPECTED = {'ES': 'd74ae1a3ff3cfbfc9488b1856ce39762aadd64730727f958d572b2559966e131',
            'USA': '8dd54554adcff300859698bf14e225b85d502faeb198e1e142366b5d49aed710'}


MISSION = [
    ("bulma-house", 1346,
     "318e77827c19e945fb8522ccf143a74971e90207eacfd7ec165c3f232defd3d4",
     "fb1562a2d0375cdff3e77357c6ef1e4a4c62f6cf09426b31129b90047dc69bf3"),
    ("bulma-request", 1047,
     "c4744dffb988e6b83ad9229a4caea5417c9e98547bbf288e3c5c6b93708f9d78",
     "d0e549ceb8c68a90ec671677c70b02b6d4159e9740b5a6afe3da0ffa319cc031"),
    ("capsule-2402", 1988,
     "26126f539bb1a2657d620f771a24be767263ea9a9187bc15094fe61dcf36c53a",
     "67ff7c62a69f56e808ddc35a4d5e11b821f30fa1cbedd4a7d290911f5f61d5b6"),
    ("saiyaman-watch", 3588,
     "19b1898479628324e3c96010af4934dd8e53d2d2e9cb5782c37825fe9af0e269",
     "92ea0a0a33ea297818f007015a72340ddda29a2c0ae035131499f35d69fd8bfa"),
    ("crime-goal", 1582,
     "998aba40fbeeb00ee6cf6f9388fb07b8e81b56f1d47940a447f092e10df3707b",
     "05236b9bb0d735100d7a14af45810784f0f871d16ce94488b38f5d904a62f091"),
]


RETURN = {
    "ES": [
        ("return-map", "return-map.txt", 1791,
         "910f6734166c090376808548c93e3ae09c5f5f42aadc54c1ce8930dbf1866ba8"),
        ("return-city", "return-city.txt", 1072,
         "7b57aa0eab6c822f69cc4b21e37c839388a99d94ddf943ee29337e7d88af30c6"),
        ("saiyaman", "saiyaman.txt", 1096,
         "9b093e488d3e452e4df10c64d39ed491595f88ea71dc2b77c9581df8e7a73ed6"),
        ("rescue", "rescue.txt", 1370,
         "932ae937b95fa53b3654763ccfa680aaa808bb9ac02dc3fca3cd3befbcbeb069"),
        ("hero-save", "hero-save.txt", 336,
         "6a956e3847f9ed80e6c9a2a162f4bfe648e13c569230966f8fd8764a26ac3d28"),
        ("hero-reload", "load-slot-one.txt", 1050,
         "76aac59cd5808fbafbb30f31c6fc94b68eb1adfc2a6278760ac608927f0d9082"),
    ],
    "USA": [
        ("return-map", "return-map.txt", 1791,
         "0c2a832cd42dda4dea384f160f806854fcd5df3e699cddd1b44b3ab9d0a47e72"),
        ("return-city", "return-city.txt", 1072,
         "0c346834dd5a9024597c334687b8c6627a636f9dcc48719d4ffb7aff05fdb8bd"),
        ("saiyaman", "saiyaman.txt", 1096,
         "0e258c4dded8ec5f3bafad02ff83d2c7aab1f840e8fb01ab4cb63befea86b07f"),
        ("rescue-usa", "rescue-usa.txt", 1115,
         "9423c526c599b57989016818371f1bbd86d44fdc97739932ddac2ce01e41e166"),
        ("hero-save-usa", "hero-save-usa.txt", 407,
         "9f29d9796e16f8429587f290ca82271b142c8be367e9445626201b693f7faa9c"),
        ("hero-reload", "load-slot-one.txt", 1050,
         "84850936e57e2916fdbf3dccd2edc191343ec23523f18c060e3c22f6436803af"),
    ],
}


def joined():
    lines = []
    offset = 0
    for _, name, duration, *_ in [SCHOOL[-1], *CLASSROOM, ("flight", "west-city.txt", 1665)]:
        script = (ROUTES/name).read_text().splitlines()
        for line in script:
            event = line.partition("#")[0].strip()
            if event:
                t, keys = event.split()
                require(0 <= int(t) < duration, f"Bad input at {name}")
                lines.append(f"{offset+int(t)} {keys}")
        offset += duration
    list(trace(lines))
    return "\n".join(lines)+"\n", offset


def mission(base, out, language, initial, *, audit=False):
    previous = out/"flight"
    state = initial
    frame = json.loads((previous/"report.json").read_text())["end_frame"]
    results = {}
    for step, duration, es, usa in MISSION:
        target = out/step
        script = ROUTES/(step+".txt")
        if not audit:
            replay(argparse.Namespace(**base, inputs=script, output=target, frames=duration,
                   reference=None, shortcuts=False, save=None, resume=previous, expect_save=False))
        info = json.loads((target/"report.json").read_text())
        log = (target/"run.log").read_text(errors="replace")
        require(all(info[k] == digest(base[k]) for k in ("exe", "config", "rom"))
                and info["initial_state"] == state == digest(previous/"last.state")
                and info["state"] == digest(target/"last.state")
                and info["inputs"] == digest(script) and not info["shortcuts"]
                and info["start_frame"] == frame and info["end_frame"] == frame+duration
                and "dispatch_misses=0 interpreted_insns=0" in log
                and "save_flushed " not in log, f"Unexpected transition to {step}")
        rgb = hashlib.sha256(png(target/"last.png", 240)).hexdigest()
        require(rgb == (es if language == "ES" else usa), f"Review {step} in {target}")
        previous, state, frame = target, info["state"], info["end_frame"]
        results[step] = dict(end=frame, state=state, rgb=rgb)
        print("PASS", language, step, frame, flush=True)
    return results


def return_trip(base, out, language, original, *, audit=False):
    previous = out/"crime-goal"
    results = {}
    saved = None
    for step, route, duration, ref in RETURN[language]:
        target = out/step
        saving = step in ("hero-save", "hero-save-usa")
        restart = step == "hero-reload"
        script = ROUTES/route
        if not audit:
            replay(argparse.Namespace(**base, inputs=script, output=target, frames=duration,
                   reference=None, shortcuts=False, save=saved if restart else None,
                   resume=None if restart else previous, expect_save=saving))
        info = json.loads((target/"report.json").read_text())
        log = (target/"run.log").read_text(errors="replace")
        require(all(info[k] == digest(base[k]) for k in ("exe", "config", "rom"))
                and info["inputs"] == digest(script) and not info["shortcuts"]
                and info["state"] == digest(target/"last.state")
                and info["frames"] == duration and "dispatch_misses=0 interpreted_insns=0" in log
                and ("save_flushed " in log) == saving, f"Invalid {step}")
        if restart:
            require(info["start_frame"] == 0 and info["initial_save"] == info["final_save"]
                    == digest(saved) == digest(target/"run.sav"), "Wrong hero restart")
        else:
            parent = json.loads((previous/"report.json").read_text())
            require(info["initial_state"] == parent["state"] == digest(previous/"last.state")
                    and info["start_frame"] == parent["end_frame"], "Wrong source")
        if saving:
            saved = target/"run.sav"
            require(saved.stat().st_size == 8192 and original != digest(saved) == info["final_save"],
                    "No new hero save")
        rgb = hashlib.sha256(png(target/"last.png", 240)).hexdigest()
        require(rgb == ref, f"Review {step} in {target}")
        results[step] = dict(end=info["end_frame"], state=info["state"], rgb=rgb)
        previous = target
        print("PASS", language, step, info["end_frame"], flush=True)
    return results, saved


def run(args):
    require(not (args.flight_only and args.package), "A hero save is required for --package")
    out = args.output.resolve()
    require(not out.is_relative_to(ROOT), "Keep recordings outside source")
    sha = digest(args.rom, "sha1")
    require(sha in ROMS, "Unknown image")
    language = "ES" if sha == "ee667f656f6c3a128b9d59c657b3686e58b23eb5" else "USA"
    source = json.loads((args.campaign/"summary.json").read_text())
    save = args.campaign/"campus-save/run.sav"
    require(source["language"] == language and source["source"] == "sequence" and
            digest(save) == source["campus_save"] and save.stat().st_size == 8192,
            "Wrong campus save")
    inputs, duration = joined()
    out.mkdir(parents=True, exist_ok=False)
    path = out/"input.txt"
    path.write_text(inputs, encoding="ascii", newline="\n")
    target = out/"flight"
    replay(argparse.Namespace(exe=args.exe, config=args.config, rom=args.rom, bios=args.bios,
           inputs=path, output=target, frames=duration, reference=None, shortcuts=False,
           save=save, resume=None, expect_save=False))
    info = json.loads((target/"report.json").read_text())
    require(info["initial_save"] == info["final_save"] == source["campus_save"] == digest(save)
            and "save_flushed " not in (target/"run.log").read_text(errors="replace"),
            "Unexpected EEPROM write")
    rgb = hashlib.sha256(png(target/"last.png", 240)).hexdigest()
    require(rgb == EXPECTED[language], f"Review landing in {target}")
    result = dict(language=language, source="sequence", exe=digest(args.exe),
                  config=digest(args.config), campus_save=digest(save), frames=duration,
                  rgb=rgb, state=info["state"])
    (out/"summary.json").write_text(json.dumps(result, indent=2))
    print("PASS", language, "flight", duration, flush=True)
    if not args.flight_only:
        base = {key: getattr(args, key) for key in ("exe", "config", "rom", "bios")}
        result["mission"] = mission(base, out, language, info["state"])
        result["return"], hero = return_trip(base, out, language, source["campus_save"])
        result["hero_save"] = digest(hero)
        result["hero_path"] = hero.relative_to(out).as_posix()
        (out/"summary.json").write_text(json.dumps(result, indent=2))
        if args.package:
            result["package"] = verify_battery(hero, out/"hero-reload", out/"hero-package",
                                               args.package, args.rom, args.bios,
                                               native=(args.exe, args.config))
        require(digest(save) == source["campus_save"], "Original save changed")
        (out/"summary.json").write_text(json.dumps(result, indent=2))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ("exe", "config", "rom", "bios", "campaign", "output"):
        cli.add_argument("--"+key, type=Path, required=True)
    cli.add_argument("--package", type=Path, help="Restart the new hero save in the Windows build")
    cli.add_argument("--flight-only", action="store_true", help="Stop at West City for earlier builds")
    run(cli.parse_args())
