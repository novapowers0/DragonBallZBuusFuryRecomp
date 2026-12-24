"""Local and CI checks without game data. Python 3.11+. PNG mode requires Pillow."""
import argparse
import re
from pathlib import Path
import subprocess
import tomllib

ROOT = Path(__file__).resolve().parents[1]
ADAPTIVE = "dragon-ball-z-buus-fury.enhancement.adaptive-view"
ROMS = {"f1c4b07554d2a3b1ad2f325307051e775ce68087",
        "e65738e9d67688309f09811a54f495523ec9aada",
        "ee667f656f6c3a128b9d59c657b3686e58b23eb5"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def manifests(folder):
    found = set()
    paths = list(folder.rglob("manifest.toml"))
    packages = {p.name for p in folder.iterdir() if p.is_dir()}
    for path in paths:
        require(path.parent.parent.parent == folder, f"Wrong manifest path: {path}")
        doc = tomllib.loads(path.read_text(encoding="utf-8-sig"))
        package = path.parent.parent.name
        require(doc["id"] == package and doc["version"] == path.parent.name,
                f"Wrong package id or version: {path}")
        ids = [f["id"] for f in doc["feature"]]
        require(len(ids) == len(set(ids)) and ids, f"Invalid features: {path}")
        if package == ADAPTIVE:
            require(ids == ["adaptive-view"] and len(doc["target"]) == 1
                    and set(doc["target"][0]["rom_sha1"]) == ROMS, str(path))
        found.add(package)
    require(found == packages, f"Missing manifests: {packages - found}")
    require(ADAPTIVE in found, "Missing adaptive-view")
    return found


def tracked():
    names = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
    for name in names.decode().lower().split("\0"):
        p = Path(name)
        if name == "generated/readme.md":
            continue
        require(not (p.suffix in {".gba", ".sav", ".srm", ".replay", ".bios"}
                     or p.suffix.startswith(".state") or p.name.endswith("bios.bin")
                     or p.name.startswith("recomp_coverage_")
                     or {"recomp_cache", "generated", "screenshots"} & set(p.parts)),
                f"Local artifact in index: {name}")


def compare(native, wide, width, reference=None, moved=False):
    """RGB bytes, exact geometry. A reviewed wide frame covers both margins and HUD."""
    require(width > 240 and width % 2 == 0, "Invalid wide width")
    require(len(native) == 240*160*3 and len(wide) == width*160*3, "Wrong RGB size")
    if reference is not None:
        require(len(reference) == len(wide), "Wrong reference size")
    offset = (width-240)//2
    errors = {}
    for y in range(160):
        for x in range(width):
            j = 3*(width*y+x)
            pixel = wide[j:j+3]
            cx = x-offset
            if 0 <= cx < 240 and not (moved and cx < 96 and y < 32):
                i = 3*(240*y+cx)
                if pixel != native[i:i+3]:
                    errors.setdefault("center", (x, y))
            if reference is not None and pixel != reference[j:j+3]:
                zone = "left" if cx < 0 else "right" if cx >= 240 else "reference"
                if moved and y < 32 and (x < 96 or 0 <= cx < 96):
                    zone = "HUD"
                errors.setdefault(zone, (x, y))
    return errors


def synthetic():
    for width in (320, 480):
        offset = (width-240)//2
        ref = bytearray((x % 251)+1 for x in range(3*width*160))
        ref[-3:] = bytes(3)  # genuine dark detail
        native = b"".join(ref[i:i+720] for i in
                          range(offset*3, len(ref), width*3))
        require(not compare(native, ref, width, ref, True), "Clean frame rejected")
        for zone, x, y in (("left", 1, 80), ("right", width-2, 80),
                           ("HUD", 5, 5), ("center", offset+110, 80)):
            bad = ref.copy()
            i = 3*(width*y+x)
            bad[i:i+3] = bytes(3)
            require(compare(native, bad, width, ref, True).get(zone) == (x, y), zone)
        bad = ref.copy()
        bad[:offset*3] = ref[offset*3:offset*6]
        require(compare(native, bad, width, ref), "Repeated strip accepted")
        bad = ref.copy()
        bad[offset*3] ^= 1
        require("center" in compare(native, bad, width), "Masked static HUD")


def png(path, width):
    from PIL import Image
    with Image.open(path) as image:
        require(image.size == (width, 160), f"{path}: {image.size}")
        return image.convert("RGB").tobytes()


def entries(path):
    config = tomllib.loads(path.read_text(encoding="utf-8-sig"))
    result = {(e["addr"],e["mode"]) for e in config["extra_func"]}
    require(result and all(mode in ("arm","thumb") for _,mode in result),"Invalid game entries")
    return result


def check_dispatch(config, table):
    """Confirm configured PCs can be dispatched in the requested CPU mode."""
    pattern = re.compile(r"\{0x([a-fA-F0-9]+)u,\s*([01])u,\s*[01]u,")
    missing = entries(config)
    count = len(missing)
    with table.open(encoding="utf8") as lines:
        for line in lines:
            match = pattern.search(line)
            if match:
                missing.discard((int(match[1],16),"thumb" if match[2]=="1" else "arm"))
    examples = ", ".join(f"{addr:#010x}/{mode}" for addr,mode in sorted(missing)[:5])
    require(not missing, f"Missing dispatch entries ({len(missing)}): {examples}")
    return count


def compare_entries(local, peer):
    """Compare game entry points only. BIOS and dispatcher formats differ by runtime."""
    require(not local.samefile(peer), "Use the other runtime configuration")
    a,b = entries(local),entries(peer)
    delta = sorted(a ^ b)
    examples = ", ".join(f"{addr:#010x}/{mode}" for addr,mode in delta[:5])
    require(a and not delta, f"Different game entries ({len(delta)}): {examples}")
    return len(a)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--frames", nargs=2, type=Path, metavar=("NATIVE", "WIDE"))
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--width", type=int, default=480)
    parser.add_argument("--moved-hud", action="store_true")
    parser.add_argument("--peer-config", type=Path, help="Check game entry points against another game.toml")
    parser.add_argument("--dispatch-table", type=Path, help="Check generated dispatch_table.cpp")
    args = parser.parse_args()
    if args.dispatch_table:
        print("PASS dispatch entries",check_dispatch(ROOT/"game.toml",args.dispatch_table))
    if args.peer_config:
        print("PASS matching game entries",compare_entries(ROOT/"game.toml",args.peer_config))
    if args.frames:
        native, wide = args.frames
        if args.reference:
            require(not wide.samefile(args.reference), "Use a separate reviewed reference")
        ref = png(args.reference, args.width) if args.reference else None
        errors = compare(png(native, 240), png(wide, args.width), args.width, ref, args.moved_hud)
        require(not errors, f"First mismatches: {errors}")
        print("PASS center + reviewed frame" if ref else "PASS center only; margins and HUD unverified")
    else:
        require(not args.reference, "--reference requires --frames")
        tracked()
        packages = manifests(ROOT / "mods/preloaded/packages")
        synthetic()
        print(f"PASS index, {len(packages)} packages, synthetic frames 320/480")


if __name__ == "__main__":
    main()
