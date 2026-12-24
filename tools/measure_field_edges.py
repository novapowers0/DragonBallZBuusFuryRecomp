"""Measure field edge coverage from matching old/new 240, 288, 320 and 480 captures."""
import argparse
from pathlib import Path
from PIL import Image, ImageChops


def frame(path, width):
    with Image.open(path) as src:
        if src.size != (width, 160):
            raise ValueError(f"{path}: wrong size")
        return src.convert("RGB")


def largest_gap(image, right=False, backdrop=(48, 48, 48)):
    """Largest solid edge rectangle. A match is a review candidate, not proof."""
    width, height = image.size
    margin = (width - 240) // 2
    best = (0, 0, 0, 0)
    stack = []
    for y in range(height + 1):
        depth = 0
        if y < height:
            for i in range(margin):
                x = width - 1 - i if right else i
                if image.getpixel((x, y)) != backdrop:
                    break
                depth += 1
        start = y
        while stack and stack[-1][1] > depth:
            start, span = stack.pop()
            best = max(best, (span * (y - start), span, y - start, start))
        if depth and (not stack or stack[-1][1] < depth):
            stack.append((start, depth))
    return best


def scan(folder, width, minimum):
    names = sorted(folder.glob("frame_*.png"))
    if not names:
        raise ValueError("No captures")
    for path in names:
        image = frame(path, width)
        for right in (False, True):
            area, w, h, top = largest_gap(image, right)
            if area >= minimum:
                side = "right" if right else "left"
                print(f"{path.name} {side} {w}x{h} y={top}..{top+h-1} area={area}")


def inspect(before, after, width, backdrop=(48, 48, 48)):
    diff = ImageChops.difference(before, after)
    margin = (width - 240) // 2
    if diff.crop((margin, 0, margin + 240, 160)).getbbox():
        raise ValueError("Native viewport changed")
    changed = 0
    holes = [0, 0]
    for y in range(160):
        for start, direction in ((0, 1), (width-1, -1)):
            runs = [True, True]
            for i in range(margin):
                x = start + i * direction
                colors = before.getpixel((x, y)), after.getpixel((x, y))
                if colors[0] != colors[1]:
                    if colors[0] != backdrop:
                        raise ValueError(f"Existing detail changed at {x},{y}: {colors}")
                    changed += 1
                for j, color in enumerate(colors):
                    runs[j] &= color == backdrop
                    holes[j] += int(runs[j])
    return changed, *holes


def audit(before, after, width):
    names = sorted(p.name for p in before.glob("frame_*.png"))
    if not names or names != sorted(p.name for p in after.glob("frame_*.png")):
        raise ValueError("Missing or unpaired captures")
    totals = [0, 0, 0]
    for name in names:
        try:
            values = inspect(frame(before/name, width), frame(after/name, width), width)
        except ValueError as exc:
            raise ValueError(f"{name}: {exc}") from exc
        totals = [a + b for a, b in zip(totals, values)]
    return len(names), *totals


def audit_pair(before, after):
    """Compare two complete captures with only the scenery option changed."""
    import json
    from hashlib import sha256

    inputs = []
    for folder, enabled in ((before, False), (after, True)):
        meta = json.loads((folder/"inputs.json").read_text(encoding="utf-8"))
        if meta.pop("scenery", None) is not enabled:
            raise ValueError(f"{folder}: expected scenery={enabled}")
        if not {"exe", "rom", "bios"} <= meta.keys():
            raise ValueError("Incomplete recording metadata")
        inputs.append(meta)
    if inputs[0] != inputs[1]:
        raise ValueError("Different capture inputs")
    results = {}
    expected = None
    for width in (240, 320, 480):
        left, right = (root/f"run-{width}" for root in (before, after))
        names = sorted(p.name for p in left.glob("frame_*.png"))
        if expected is not None and names != expected:
            raise ValueError("Different capture times across widths")
        expected = names
        count, changed, old, new = audit(left, right, width)
        results[str(width)] = dict(frames=count, changed=changed, before=old, after=new)
        for folder in (before, after):
            report = json.loads((folder/"report.json").read_text(encoding="utf-8"))
            hashes = {f"frame_{row['frame']:06}.png": row["rgb_sha256"][str(width)]
                      for row in report["frames"]}
            if names != sorted(hashes) or len(names) != len(report["frames"]):
                raise ValueError("Incomplete frame set")
            for name in names:
                rgb = frame(folder/f"run-{width}"/name, width).tobytes()
                if sha256(rgb).hexdigest() != hashes[name]:
                    raise ValueError(f"{name}: captured image does not match report")
    return results


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("before", type=Path)
    cli.add_argument("after", type=Path, nargs="?", help="Omit to scan a single folder")
    cli.add_argument("--min-area", type=int, default=64, help="Report solid edge gaps at least this large")
    cli.add_argument("--width", type=int, choices=(240, 288, 320, 480), default=480)
    cli.add_argument("--pair", action="store_true", help="Audit matching original and extended checkpoint folders")
    args = cli.parse_args()
    if args.pair:
        import json
        if not args.after:
            cli.error("--pair needs both capture folders")
        print(json.dumps(audit_pair(args.before, args.after), indent=2))
        raise SystemExit(0)
    if args.after is None:
        scan(args.before, args.width, args.min_area)
        raise SystemExit(0)
    n, changed, old, new = audit(args.before, args.after, args.width)
    print(f"{n} frames: {changed} backdrop pixels changed, edge runs {old} -> {new}")
