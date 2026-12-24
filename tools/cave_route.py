"""Chapter 1 progression from the mansion save. Stop at any unverified destination."""
import argparse
import hashlib
import json
from pathlib import Path

from check_release import ROOT, ROMS, png, require
from first_save import ROUTES, TRAINING, STATS, run as first_save
from replay_route import digest, run as replay

# Each branch uses its own private copy of the preceding state. Times are
# relative to that state. The original save remains at the mansion.
ROUTE = [
    ("training", None, "chapter1-training", 6255, TRAINING["training"][2]),
    ("level61", "training", "training-stats-accept", 2705, STATS["accept"]),
    ("level62", "level61", "stats-to-third-group", 2677, {
        "ES": "ec4ad0921fe6985a17fb6a98514bf4a59a15ed18d8a2913c7b16b568086dbc0e",
        "USA": "4ccdb59d6afe48a8d7efcfe724a3fb5e2516c93b763ca05abb069eec631c6005"}),
    ("olibu", "level62", "third-group-to-olibu", 1613, {
        "USA": "fe591a3432958cc943870d32867ceb8d563f8a2c53bab71aae00cbb23dbcb064",
        "ES": "03c0fa79b370e65005f722b17c44094a12405da0b703c37fdcb04e84bbe2bf6d"}),
    ("locked", "olibu", "gate-level62", 662, {
        "USA": "5cc4faddbf1daec5a9afa4e9221810c70e229592d17acb449e030623a437d120",
        "ES": "0d4244e116c34d34550af7abfe87b32387ea77b67a118d63633cbe1cdcdfd6c1"}),
    ("cave", "olibu", "gate-level65", 8650, {
        "USA": "3fbf3c806d467715426abf96a6475f1ed285f525a3d47b182845e5728766cfeb",
        "ES": "a322eaf989e49733988b714cef808fd55bacc08928d7fa136143a7375eb9361c"}),
    ("chest", "cave", "cave-to-chest", 2499, {
        "ES": "ede2dce947957314786bb6490c16722bab110ab74291a89b4573244bf5961e01",
        "USA": "77f2e85f3c11e7dc5ee1c953c4d2df370e0d06ae30c0102869754b404a2851c5"}),
    ("second-save", "chest", "chest-to-save", 5665, {
        "ES": "2ac043c4d0585faf75f764491b3238eecdbd8b697ef51ccfda29d5adaaeed662",
        "USA": "c9a2ff264e9dbd755e83e6e7f1086c64f73a5940b5183a0a1b5b6680578d8df4"}),
    ("restart", None, "load-slot-one", 1050, {
        "ES": "2caf99a94785bc2609166e707c6a13d2c472b0b8b550aefa13adf44ac3efd70b",
        "USA": "60da9a30c2e6cbf453966c2d81251e0dd948f26198530d31e6c04ece3f053623"}),
    ("equipment", "restart", "equip-cotton", 375, {
        "ES": "0c8fee4610820a36d44a19f9f089d8e4f140e6e3a2f785ad6023ee63f0dae98c",
        "USA": "fb157d0ddbfbd1685b09df93eba8c55769e60f5499ad6602fa9fe73304bdde31"}),
    ("journal", "equipment", "cotton-to-journal", 195, {
        "ES": "432246a9a638b6deed9d9f17a38caf5441d650af1c202d2c658c7d9e578e0058",
        "USA": "a723ecbd0bbcbe4f802d6e880197a1204e5e02114b23ba1c2e166dc7c7109c78"}),
]


USA_LENGTHS = {"olibu":1618, "locked":784, "cave":12422}


def stages(language):
    for step, parent, route, duration, references in ROUTE:
        if language == "USA" and step in USA_LENGTHS:
            route += "-usa"
            duration = USA_LENGTHS[step]
        yield step, parent, route, duration, references[language]


def run(args):
    rom = digest(args.rom,"sha1")
    require(rom in ROMS, "Unknown image")
    language = "ES" if rom == "ee667f656f6c3a128b9d59c657b3686e58b23eb5" else "USA"
    out = args.output.resolve()
    require(not out.is_relative_to(ROOT), "Keep recordings outside source")
    out.mkdir(parents=True,exist_ok=False)
    if args.save:
        require(not args.package, "Use a fresh campaign to test the package reload")
        source_save = args.save
    else:
        first_save(argparse.Namespace(exe=args.exe, config=args.config, rom=args.rom,
                   bios=args.bios, output=out/"opening", audit_pair=None, training=False,
                   stats=False, package=args.package, audit_package=None,
                   strict_audio=bool(args.package)))
        source_save = out/"opening/save/run.sav"
    initial = digest(source_save)
    evidence = {}
    for step, parent, route, duration, reference in stages(language):
        folder = out/step
        save = out/"second-save/run.sav" if step == "restart" else source_save
        replay(argparse.Namespace(exe=args.exe, config=args.config, rom=args.rom, bios=args.bios,
               output=folder, inputs=ROUTES/(route+".txt"), frames=duration, reference=None,
               save=save if parent is None else None, resume=out/parent if parent else None,
               shortcuts=False, expect_save=step == "second-save"))
        info = json.loads((folder/"report.json").read_text())
        if not parent:
            require(info["initial_save"] == digest(save) == info["final_save"], "Save changed")
        else:
            require(info["initial_state"] == evidence[parent]["state"], "Wrong source")
        if step == "second-save":
            require(info["final_save"] != initial, "No new progress saved")
        actual = hashlib.sha256(png(folder/"last.png",240)).hexdigest()
        require(actual == reference, f"Review {step} in {folder}")
        evidence[step] = dict(parent=parent, end=info["end_frame"], rgb=actual, state=info["state"])
        print("PASS",language,step,info["end_frame"],flush=True)
    require(digest(source_save) == initial, "Source save changed")
    result = dict(language=language, source="sequence", exe=digest(args.exe), save=initial,
                  second_save=digest(out/"second-save/run.sav"),
                  config=digest(args.config), stages=evidence)
    (out/"summary.json").write_text(json.dumps(result,indent=2))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ("exe","config","rom","bios","output"):
        cli.add_argument("--"+key,type=Path,required=True)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--save",type=Path,help="Start from the verified first mansion save")
    mode.add_argument("--package",type=Path,help="Include the strict three-width GPU reload check")
    run(cli.parse_args())
