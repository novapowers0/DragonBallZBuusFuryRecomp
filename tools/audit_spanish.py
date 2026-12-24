"""Audit local Spanish proposals without modifying either game image."""
import argparse
import json
from pathlib import Path
import re
from struct import unpack_from
import unicodedata

from check_release import ROOT, require, png
from language_pack import restore, catalogue

FONTS = {"area": 0x6d4e0, "dialogue": 0x6e05c, "menu": 0x6f500}
TOKENS = re.compile(r"[\x00-\x1f]|%[0-9]*[ds]|^[!#@^]+")
OBSOLETE = re.compile(r"\b(?:onda\s+vital|(?:son\s+)?gohanda)\b", re.I)


def glyph(data, base, char, *, reference=False):
    index = ord(char)
    require(32 <= index < 256, f"Unsupported character {char!r}")
    start = unpack_from("<H", data, base+2*index)[0]
    require(start >= 256, f"Missing glyph {char!r}")
    addr = base + start*2
    width = unpack_from("<H", data, addr)[0]
    require(0 < width <= 32, f"Bad glyph width {char!r}")
    bits = unpack_from(f"<{width}H", data, addr+2)
    require((reference and char in "#\xa0") or char == " " or any(bits), f"Empty glyph {char!r}")
    return bits + (0,)


def columns(data, font, text):
    return [v for char in text for v in glyph(data, FONTS[font], char)]


def check_pixels(data, image, font, text, x, y):
    pixels = png(image, 240)
    masks = columns(data, font, text)
    require(x+len(masks) <= 240 and y+16 <= 160, "Sample outside image")
    for col, expected in enumerate(masks, x):
        actual = 0
        for bit in range(16):
            p = 3*((y+bit)*240+col)
            if min(pixels[p:p+3]) >= 200:
                actual |= 1 << bit
        require(actual == expected, f"{font} glyph mismatch at column {col}")
    return len(masks)


def word_wrap(text, width, measure):
    """Estimate lines per dialogue page. Keep explicit breaks and flag long words."""
    pages = []
    longest = 0
    for page in text.split("\v"):
        lines = 0
        for line in page.split("\n"):
            lines += 1
            used = 0
            for word in TOKENS.sub("", line).split():
                size = measure(word)
                longest = max(longest, size)
                advance = size + (measure(" ") if used else 0)
                if used and used + advance > width:
                    lines += 1
                    used = size
                else:
                    used += advance
        pages.append(lines)
    return dict(lines=pages, oversized=longest > width)


def validate_text(source, target):
    require(isinstance(target, str) and target.strip(), "Empty proposal")
    require(unicodedata.normalize("NFC",target) == target, "Use composed accents")
    require(not OBSOLETE.search(target), "Obsolete name")
    require(TOKENS.findall(source) == TOKENS.findall(target), "Changed format or control codes")
    require(TOKENS.sub("",target).strip() or not TOKENS.sub("",source).strip(),
            "Dropped visible text")
    if "Kamehameha" in source:
        require("Kamehameha" in target, "Technique renamed")
    if source == "Gohan":
        require(target == "Son Gohan", "Check character name")


def run(args):
    require(not args.output.resolve().is_relative_to(ROOT), "Keep local results outside source")
    usa = args.usa.read_bytes()
    data = restore(usa,args.pack.read_bytes())
    original = {r["id"]:r for r in catalogue(usa,data)}
    rows = [json.loads(line) for line in args.review.read_text(encoding="utf-8").splitlines()]
    require(len(rows) == len(original) and {r["id"] for r in rows} == original.keys(),
            "Duplicate, missing or unexpected text ID")
    report = {"entries":len(rows), "drafts":{}, "errors":{}, "references":{},
              "portrait":{}, "dynamic":[],
              "limits":"Portrait estimates use 144 and 148 px, single spaces and no dynamic arguments."}
    if args.restart:
        report["references"]["area"] = check_pixels(data,args.restart,"area",
            original["06c584"]["es_419"].upper(),55,127)
    if args.battle:
        report["references"]["dialogue"] = check_pixels(data,args.battle,"dialogue",
            original["781d28"]["es_419"].rsplit(" ",1)[0],16,91)
    if args.equipment:
        report["references"]["equipment"] = check_pixels(data,args.equipment,"menu",
            original["06c000"]["es_419"],34,28)
    if args.journal:
        report["references"]["journal"] = check_pixels(data,args.journal,"menu",
            original["06c688"]["es_419"],32,48)
    for label, key in (("school_goal", "06c68c"), ("west_goal", "06c690")):
        image = getattr(args, label, None)
        if image:
            lines = original[key]["es_419"].rsplit(" ", 1)
            require(len(lines) == 2, "Unexpected journal reference")
            report["references"][label] = [
                check_pixels(data, image, "menu", line, 32, y)
                for line, y in zip(lines, (41, 55))
            ]
    for row in rows:
        key = row["id"]
        ref = original[key]
        require(all(row[k] == ref[k] for k in ("kind","en","es_419")), f"Edited source {key}")
        target = row["es_ES"]
        if target is None:
            continue
        source = ref["es_419"]
        if target == source:
            continue
        try:
            validate_text(source,target)
            widths = {}
            for font in FONTS:
                def measure(text, *, reference=False):
                    return max(sum(len(glyph(data, FONTS[font], c, reference=reference))
                                   for c in TOKENS.sub("",part)) for part in text.split("\v"))
                widths[font] = [measure(source,reference=True),measure(target)]
            report["drafts"][key] = widths
            if row["kind"] == "dialogue":
                if re.search(r"%[0-9]*[ds]", source):
                    report["dynamic"].append(key)
                    continue
                def advance(word):
                    return len(columns(data, "dialogue", word))
                report["portrait"][key] = {
                    str(limit): [word_wrap(text, limit, advance) for text in (source, target)]
                    for limit in (144, 148)
                }
        except ValueError as exc:
            report["errors"][key] = str(exc)
    with args.output.open("x", encoding="utf-8") as file:
        json.dump(report,file,indent=2,ensure_ascii=False)
    print("Measured",len(report["drafts"]),"references",report["references"])
    require(not report["errors"], f"Check proposals: {report['errors']}")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ("usa","pack","review","output","restart","battle","equipment","journal"):
        cli.add_argument("--"+key,type=Path,required=key not in ("restart","battle","equipment","journal"))
    cli.add_argument("--school-goal", type=Path)
    cli.add_argument("--west-goal", type=Path)
    run(cli.parse_args())
