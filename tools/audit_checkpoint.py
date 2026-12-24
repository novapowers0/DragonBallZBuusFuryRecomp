"""Audit one campaign checkpoint captured at three widths. Local data stays local."""
import argparse
import hashlib
import json
from pathlib import Path
import re
from check_release import compare, png, require


def audit(folder, case, moved, first, last, step=1):
    require(step > 0 and 0 <= first <= last, "Invalid frame range")
    report = {"case": case, "moved_hud": moved, "frames": [], "coverage": {},
              "limits": "Outer 80 pixels on each side and HUD require visual review"}
    for width in (240, 320, 480):
        directory = folder / f"{case}-{width}"
        log = (directory / "run.log").read_text(errors="replace")
        require(f"view_width={width} " in log, f"{directory}: wrong logical width")
        require("self_heal_coverage=FULLY_STATIC dispatch_misses=0 interpreted_insns=0 healed_native=0" in log,
                f"{directory}: inspect CPU coverage")
        for name in ("input.txt", "run.sav"):
            file = directory / name
            digest = hashlib.sha256(file.read_bytes()).hexdigest() if file.exists() else None
            require(report.setdefault(name, digest) == digest, f"Different {name} across widths")
        state = directory / "input.state"
        if state.exists():
            require("savestate_loaded " in log, "Snapshot not loaded")
            digest = hashlib.sha256(state.read_bytes()).hexdigest()
            require(report.setdefault("state_sha256", digest) == digest, "Different states")
        require(state.exists() == ("state_sha256" in report) and
                (width == 240 or state.exists() == (folder / f"{case}-240/input.state").exists()),
                "Inconsistent starting point")
        report["coverage"][width] = "FULLY_STATIC"
    from PIL import Image
    from measure_field_edges import largest_gap
    report["edge_review"] = []
    for frame in range(first, last+1, step):
        data = {w: png(folder / f"{case}-{w}/frame_{frame:06}.png", w) for w in (240, 320, 480)}
        entry = {"frame": frame, "rgb_sha256": {w: hashlib.sha256(b).hexdigest() for w, b in data.items()}}
        for width in (320, 480):
            errors = compare(data[240], data[width], width, moved=moved)
            require(not errors, f"{case} {frame} {width}: {errors}")
            # A flat backdrop is a candidate for review. Cutscenes intentionally
            # have side bars, and transparent artwork can use the same color.
            image = Image.frombytes("RGB", (width, 160), data[width])
            for right in (False, True):
                area, span, height, y = largest_gap(image, right)
                if area >= 64:
                    report["edge_review"].append({
                        "frame": frame, "width": width, "side": "right" if right else "left",
                        "depth": span, "y": y, "height": height,
                        "full_margin": height == 160 and span == (width - 240) // 2,
                    })
        # Compare the 40 new pixels on both sides of the 320 frame with
        # the same world coordinates in 480. Only mask the relocated HUD.
        for y in range(160):
            for x in (0, 280):
                if moved and x == 0 and y < 32:
                    continue
                i, j = (320*y+x)*3, (480*y+x+80)*3
                require(data[320][i:i+120] == data[480][j:j+120],
                        f"{case} {frame}: side x={x}, y={y}")
        report["frames"].append(entry)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("case")
    parser.add_argument("--moved-hud", action="store_true")
    parser.add_argument("--first", type=int, default=90)
    parser.add_argument("--last", type=int, default=94)
    parser.add_argument("--step", type=int, default=1)
    args = parser.parse_args()
    require(re.fullmatch(r"[a-zA-Z0-9_-]+", args.case), "Invalid case identifier")
    result = audit(args.folder, args.case, args.moved_hud, args.first, args.last, args.step)
    print(json.dumps(result, indent=2))
