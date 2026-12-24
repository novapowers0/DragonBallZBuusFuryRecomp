"""Build a local Castilian text resource from an authenticated user import."""
import argparse
from pathlib import Path
import json
import re
import struct
import hashlib
from language_pack import restore, catalogue, decompress, SIZE
from audit_spanish import validate_text, TOKENS, glyph, FONTS
from check_release import require, ROOT


def literal_bank(raw):
    require(0 < len(raw) <= 65534 and len(raw)%2 == 0, "Invalid text bank")
    # Literal runs in the original resource stream, MSB first in LE words.
    bits = []
    pos = 0
    while pos+256 <= len(raw):
        bits.append("00100001")
        bits.append(f"{int.from_bytes(raw[pos:pos+256], 'big'):02048b}")
        bits.append("0")
        pos += 256
    if pos < len(raw):
        bits.append("001000001")
        bits.extend(f"1{v:08b}" for v in raw[pos:])
    bits.append("0"*12)
    stream = "".join(bits)
    stream += "0"*((-len(stream))%32)
    blob = struct.pack("<II", 1, len(raw)) + b"".join(
        struct.pack("<I",int(stream[i:i+32],2)) for i in range(0,len(stream),32))
    require(decompress(blob,0) == raw, "Resource round trip failed")
    return blob


def dialogue_aliases(usa, original, offsets, start=0x77c544, stop=0x79b6c4):
    # The sequential index only includes the first use of each string.
    # Require the same reuse in both verified scripts. Some unrelated
    # English strings share one translated descriptor in the base pack.
    def key(offset):
        return usa[offset:offset+4], original[offset:offset+4]

    sources = {key(i): i for i in offsets}
    require(len(sources) == len(offsets), "Ambiguous dialogue descriptor")
    return {i: sources[key(i)] for i in range(start,stop,4)
            if i not in offsets and key(i) in sources}


def compile_text(usa, original, rows):
    refs = catalogue(usa, original)
    require(len(rows) == len(refs) == 4200, "Incomplete catalogue")
    extra = bytearray()
    patches = []
    banks = [bytearray()]
    glyphs = set()
    changed = 0

    def append(blob):
        extra.extend(bytes((-len(extra))%4))
        ptr = 0x08000000 + SIZE + len(extra)
        extra.extend(blob)
        return ptr

    for source, row in zip(refs, rows):
        require(all(source[k] == row[k] for k in ("id","kind","en","es_419")), "Changed source")
        text = row["es_ES"]
        require(isinstance(text,str) and "\0" not in text, "Missing translation")
        require(re.findall(r"%[0-9]*[ds]", text) == re.findall(r"%[0-9]*[ds]", source["en"]),
                f"Format differs from original at {row['id']}")
        addr = int(row["id"],16)
        raw = text.encode("utf-16le")
        if text != source["es_419"]:
            validate_text(source["es_419"],text)
            changed += 1
        glyphs.update(TOKENS.sub("",text))
        if row["kind"] == "label":
            value = append(raw+b"\0\0")
        else:
            require(0 < len(raw) <= 4094, "Dialogue size")
            if len(banks[-1])+len(raw)>65534:
                banks.append(bytearray())
            value = (len(raw)//2 << 21) | (len(banks[-1]) << 5) | (len(banks)-1)
            banks[-1].extend(raw)
        patches.append((addr,value))
    require(len(banks) <= 7, "Text no longer fits the seven dialogue banks")
    for c in glyphs:
        glyph(original,FONTS["dialogue"],c)
    for i,raw in enumerate(banks):
        patches.append((0x7b5b64+4*i,append(literal_bank(raw))))
    copies = dialogue_aliases(usa, original, {int(r["id"],16) for r in refs if r["kind"]=="dialogue"})
    require(len(copies) == 98, "Unexpected repeated dialogue count")
    replacements = dict(patches)
    patches.extend((i,replacements[source]) for i,source in copies.items())
    table = b"".join(struct.pack("<II",*item) for item in patches)
    payload = struct.pack("<4sI",b"BFE1",len(patches))+table+extra
    # Decode the entire relocated catalogue again, including aliases from
    # the Latin American script. Never persist the temporary image.
    verify = bytearray(original)
    verify.extend(extra)
    for offset, value in patches:
        struct.pack_into("<I", verify, offset, value)
    require(all(verify[i:i+4] == verify[source:source+4] for i,source in copies.items()),
            "Repeated dialogue not relocated")
    recovered = catalogue(usa, bytes(verify))
    require(all(a["id"] == b["id"] and a["es_ES"] == b["es_419"]
                for a,b in zip(rows,recovered)), "Text pointer round trip failed")
    return payload, dict(entries=len(refs), aliases=len(copies), changed=changed, banks=list(map(len,banks)),
                         sha1=hashlib.sha1(payload).hexdigest())


def run(args):
    usa = args.usa.read_bytes()
    base = restore(usa,args.pack.read_bytes())
    rows = [json.loads(line) for line in args.catalogue.read_text(encoding="utf-8").splitlines()]
    payload,report = compile_text(usa,base,rows)
    require(not args.output.resolve().is_relative_to(ROOT),"Private user data only")
    with args.output.open("xb") as file:
        file.write(payload)
    print(json.dumps(report))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ("usa","pack","catalogue","output"):
        cli.add_argument("--"+name,type=Path,required=True)
    run(cli.parse_args())
