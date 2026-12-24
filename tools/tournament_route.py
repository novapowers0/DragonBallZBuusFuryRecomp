"""Resume the verified second save and check both localized tournament routes."""
import argparse
import hashlib
import json
from pathlib import Path

from check_release import ROOT, ROMS, png, require
from first_save import ROUTES
from replay_route import digest, run as replay
from verify_cave_save import joined

STAGES = [
    ("stadium", None, 2040,
     "294470a61b3940d5f1ab609c2b053e193b81d26ef505f2fd3bab85e69da9b7cd",
     "379a843bdb93c61bcec75b0cd414c50ddd8d1362215869212360c45f63f3fb72"),
    ("announcement", 'stadium-to-announcement.txt', 3485,
     "180bdf9c149e35c97b6cd0af37e0c37d7f83d2ceea39a21e38883657e86a4119",
     "748180d706808617e58807831e5f051b6a299eb2013c570cbbaf04e9dad9c0dc"),
    ("final", 'announcement-to-final.txt', 1640,
     "0b2209eda41b867903d22ae7544b882ed894d89d398aeb1c89e739e1a5d579ae",
     "886cb88895c47655e1a256535cc75f8f83a5f59f34bea249c153d5c6c25a47ad"),
    ("exchange", 'final-first-exchange.txt', 1880,
     "f1f9095af4e1d6d9a366f73a35b1e9e44525eca9f05a7968335044fd9bc9c775",
     "d4ed1edaebea5ac69dba5486e297d79eaf0bb5085b3b7d736eb56ca852d9a45b"),
    ("knockdown", "final-knockdown.txt", 1620,
     "641a3b384f80ca7b59b2c303ec4e3d2f91adbc52893e2040a90abf7c0a82fc03",
     "02ed0aea3e5d863c2d79470821309eca3a3266765c5e1f1cd68d9d80942a90d5"),
    ("defeat", "final-defeat.txt", 590,
     "434f93f730c4ecb8ee064b5dfcf33e4ded0101b9763dca2ddf3d337b2298fd00",
     "283498ac70b393ba4de30d51c90470d4139823b9f0d67cdd0b82f47f8ed77698"),
    ("title", "defeat-to-title.txt", 480,
     "0c0162f2fd40a3e4f7051af614f8b67fac2deceac958378e4d11ea04140aa3c5",
     "a3320e1e4f329a29707a56694dceb4ae7ba0ef517376e49ed47999c3d142cc57"),
    ("journal", "defeat-reload.txt", 870,
     "432246a9a638b6deed9d9f17a38caf5441d650af1c202d2c658c7d9e578e0058",
     "a723ecbd0bbcbe4f802d6e880197a1204e5e02114b23ba1c2e166dc7c7109c78"),
    ("retry", "defeat-retry.txt", 420,
     "294470a61b3940d5f1ab609c2b053e193b81d26ef505f2fd3bab85e69da9b7cd",
     "379a843bdb93c61bcec75b0cd414c50ddd8d1362215869212360c45f63f3fb72"),
]


VICTORY = [
    ("home", "final-to-home.txt", 8060,
     "9fb393a3574a02811d8e313307203683e93cea25cd501e09b09b1d2923efd3ab",
     "30aa338413a751765bb7b3887c3aa6eedae9c19594c2bb37beb767bedb105b4d"),
    ("journal-home", "home-to-journal.txt", 195,
     "351fdce9c83b0344d0bdef3ba0fdb8724a3f12819a1c36d911f7c20578ad8a9e",
     "9bdbfb3066052bd844f4098457546f565c78a5e012930394cc2dc16279376120"),
    ("completed", "home-completed-goals.txt", 75,
     "5b2bad151e40f494574c111a4bf3e3a9041b9b99adc071045da2c9c418ba0185",
     "3eaed0b8f3a4aac885f57601bb9d6c9fa0a1220b121a95f882ff2b974fb6fa00"),
    ("school", "completed-to-school.txt", 330,
     "91523bf2d8394344b92e423eb0a0e296e52e7e075734166803aa6852de192e42",
     "296b698878d2a08554ffdac8d51148c255f43c7f7101d5a0d9db02b69c89dfdf"),
    ("district", "to-east.txt", 1435,
     "22a61f09773fde6dfbf57981e8b74f69393dca60dcad94ff75666d07beb3b3d5",
     "aba68f4a40e454d97ae103f29c4256f9e07bc90b55860ac41db2b8cea6cd7f0a"),
    ("third-save", "east-save.txt", 710,
     "f1fc770dbe4c0c6e86a07c78b42b1bf00935545de7ff8f9d1d3ee9e6e6518452",
     "f94a4caf2e2247338a5c2b5aed63a9ddfa5d323e943825ccb20ddf3fd36f3186"),
    ("third-reload", "load-slot-one.txt", 1050,
     "5b30060dc90148c81e63ca9bef458fb01ee9e5069e1ac7f5ca503cde47f13f70",
     "b4d56e05d3cf3b2decbf0dc3fc1aff1a5f6722e5d829e77e1026813efa62615c"),
]


def verify_third_package(out, package, rom, bios, existing=None):
    from first_save import verify_battery
    return verify_battery(out/"third-save/run.sav", out/"third-reload",
                          existing or out/"third-package", package, rom, bios,
                          reuse=existing is not None)


def run(args):
    out = args.output.resolve()
    require(not out.is_relative_to(ROOT), "Keep recordings outside source")
    sha = digest(args.rom, "sha1")
    require(sha in ROMS, "Unknown image")
    language = "ES" if sha == "ee667f656f6c3a128b9d59c657b3686e58b23eb5" else "USA"
    source = json.loads((args.campaign/"summary.json").read_text())
    save = args.campaign/"second-save/run.sav"
    require(source["language"] == language and source["source"] == "sequence" and
            digest(save) == source["second_save"] != source["save"] and
            save.stat().st_size == 8192, "Wrong second save")
    out.mkdir(parents=True, exist_ok=False)
    opening, _ = joined(language)
    combined = out/"title-to-stadium.txt"
    combined.write_text(opening + (ROUTES/"journal-to-stadium.txt").read_text(), encoding="ascii")
    parent = None
    evidence = {}
    for step, route, duration, es, usa in STAGES + VICTORY:
        if step == "home":
            parent = "final"
        if step == "third-reload":
            parent = None
        battery = out/"third-save/run.sav" if step == "third-reload" else save
        saving = step == "third-save"
        target = out/step
        replay(argparse.Namespace(exe=args.exe, config=args.config, rom=args.rom,
               bios=args.bios, inputs=ROUTES/route if route else combined,
               output=target, frames=duration, reference=None, shortcuts=False,
               save=battery if not parent else None, resume=out/parent if parent else None,
               expect_save=saving))
        info = json.loads((target/"report.json").read_text())
        flushed = "save_flushed " in (target/"run.log").read_text(errors="replace")
        require(flushed == saving, f"Unexpected EEPROM behavior during {step}")
        if saving:
            require(info["final_save"] == digest(target/"run.sav") != source["second_save"],
                    "No new progress")
        if parent:
            require(info["initial_state"] == evidence[parent]["state"], "Wrong source")
        else:
            require(info["initial_save"] == info["final_save"] == digest(battery),
                    "Changed save")
        rgb = hashlib.sha256(png(target/"last.png", 240)).hexdigest()
        require(rgb == (es if language == "ES" else usa), f"Review {step} in {target}")
        if step == "retry":
            require(rgb == evidence["stadium"]["rgb"], "Different stadium on retry")
        if step == "journal":
            require(rgb == source["stages"]["journal"]["rgb"], "Quest changed on reload")
        evidence[step] = dict(parent=parent, end=info["end_frame"], rgb=rgb, state=info["state"])
        parent = step
        print("PASS", language, step, info["end_frame"], flush=True)
    require(digest(save) == source["second_save"], "Original save changed")
    result = dict(language=language, source="sequence", exe=digest(args.exe),
                  save=digest(save), third_save=digest(out/"third-save/run.sav"),
                  config=digest(args.config), stages=evidence)
    if args.package:
        result["package"] = verify_third_package(out, args.package, args.rom, args.bios)
    (out/"summary.json").write_text(json.dumps(result, indent=2))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ("exe", "config", "rom", "bios", "campaign", "output"):
        cli.add_argument("--"+key, type=Path, required=True)
    cli.add_argument("--package", type=Path, help="Verify the third save on the clean Windows package")
    run(cli.parse_args())
