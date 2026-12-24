"""Private bilingual catalogue and exact Spanish import. Never write a ROM to the project."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import struct
import zlib

from check_release import ROOT, require

USA = "f1c4b07554d2a3b1ad2f325307051e775ce68087"
LATAM = "ee667f656f6c3a128b9d59c657b3686e58b23eb5"
SIZE = 10514228
MAGIC = b"BF-LATAM-1\0"



def decompress(data, offset):
    """Read one bounded resource using the field renderer's bit order."""
    kind, size = struct.unpack_from("<II", data, offset)
    if kind not in (1, 2) or not 0 < size <= 65536:
        raise ValueError("Invalid resource")
    pos = offset + 8
    word = left = 0

    def bits(n):
        nonlocal pos, word, left
        if not 0 <= n <= 24:
            raise ValueError("Invalid width")
        while left < n:
            word = (word << 32) | struct.unpack_from("<I", data, pos)[0]
            left += 32
            pos += 4
        left -= n
        value = word >> left
        word &= (1 << left) - 1
        return value

    def gamma():
        value = 1
        for _ in range(24):
            value = (value << 1) | bits(1)
            if not bits(1):
                return value
        raise ValueError("Invalid length")

    out = bytearray()

    def copy(distance, count):
        if not 0 < distance <= len(out) or len(out) + count > size:
            raise ValueError("Invalid back-reference")
        for _ in range(count):
            out.append(out[-distance])

    width, literal, base, last = 8, kind, 0, 1
    for _ in range(131072):
        if len(out) > size:
            break
        if bits(1):
            out.append((bits(literal) + base) & 255)
        elif bits(1):
            code = gamma()
            if code == 2:
                copy(last, gamma())
            else:
                last = bits(width) + ((code - 3) << width)
                extra = (3 if last >= 65536 else 2 if last >= 0x37ff else
                         1 if last >= 0x27f else 4 if last <= 127 else 0)
                copy(last, gamma()+extra)
        elif not bits(1):
            distance = bits(7)
            if distance:
                last = distance
                copy(last, bits(2)+2)
            else:
                code = bits(2)
                if not code:
                    if len(out) == size:
                        return bytes(out)
                    break
                width = bits(code+3)
        else:
            short = bits(4)
            if short == 1:
                out.append(0)
            elif short:
                copy(short-1, 1)
            elif bits(1):
                while len(out)+256 <= size:
                    out.extend(bits(8) for _ in range(256))
                    if not bits(1):
                        break
                else:
                    raise ValueError("Overlong literal")
            else:
                literal = 7+bits(1)
                base = bits(8) if literal == 7 else 0
    raise ValueError("Incomplete resource")

def integer(data, offset):
    return struct.unpack_from("<I", data, offset)[0]


def validate(data, expected):
    require(hashlib.sha1(data).hexdigest() == expected, "Unexpected input image")
    return data


def import_pack(usa, spanish):
    validate(usa, USA)
    validate(spanish, LATAM)
    # Both input files remain untouched. Unchanged bytes are zero in the delta.
    delta = bytes(x ^ y for x,y in zip(usa,spanish)) + spanish[len(usa):]
    return MAGIC + zlib.compress(delta, 9)


def restore(usa, pack):
    validate(usa, USA)
    require(pack.startswith(MAGIC) and len(pack) <= SIZE, "Unknown pack")
    decoder = zlib.decompressobj()
    raw = decoder.decompress(pack[len(MAGIC):], SIZE+1)
    require(decoder.eof and not decoder.unused_data and len(raw) == SIZE, "Invalid pack size")
    return validate(bytes(x ^ y for x,y in zip(usa,raw)) + raw[len(usa):], LATAM)


def labels(data):
    result = {}
    for i in range(0x6bce8, 0x6d4e0, 4):
        pos = integer(data,i)-0x8000000
        require(0 <= pos < len(data) and pos%2 == 0, "Invalid label pointer")
        for end in range(pos, min(pos+2048,len(data)-1), 2):
            if data[end:end+2] == b"\0\0":
                result[i] = data[pos:end].decode("utf-16le")
                break
        else:
            raise ValueError("Unterminated label")
    return result


def blocks(data):
    return [decompress(data,integer(data,i)-0x8000000) for i in range(0x7b5b64,0x7b5b80,4)]


def reference(data, i):
    word = integer(data,i)
    return word & 31, (word >> 5) & 65535, (word >> 21)*2


def dialogue_ids(usa, chunks):
    # The English descriptors cover each bank consecutively. Reuse their
    # script addresses in Spanish, where two descriptors point backwards.
    bank = pos = 0
    keys = []
    for i in range(0x77c544, 0x79b6c4, 4):
        idx, start, size = reference(usa,i)
        if not size or idx != bank or start != pos:
            continue
        keys.append(i)
        pos += size
        if pos == len(chunks[bank]):
            bank += 1
            pos = 0
            if bank == len(chunks):
                break
    require(bank == 7 and len(keys) == 2666, "Incomplete dialogue index")
    return keys


def catalogue(usa, spanish):
    en, es = labels(usa), labels(spanish)
    original, translated = blocks(usa), blocks(spanish)
    review = {}
    for i in dialogue_ids(usa,original):
        for data, texts, chunks in ((usa,en,original),(spanish,es,translated)):
            bank, pos, size = reference(data,i)
            require(bank < 7 and pos%2 == 0 and pos+size <= len(chunks[bank]), "Invalid dialogue")
            texts[i] = chunks[bank][pos:pos+size].decode("utf-16le")
    for i,text in es.items():
        flags = []
        if i in (0x78864c,0x7924c0):
            flags.append("nonsequential_reference")
        if re.findall(r"%[sd]", en[i]) != re.findall(r"%[sd]", text):
            flags.append("format")
        if re.search(r"\b(ustedes|vosotros|vosotras)\b",text,re.I):
            flags.append("register")
        if re.search(r"\b(Gohan|Piccoro|Kamehameha|Gokú|Saiyajin)\b",text,re.I):
            flags.append("glossary")
        if re.search(r"\b(Onda Vital|(?:Son )?Gohanda)\b",text,re.I):
            flags.append("obsolete_name")
        if flags:
            review[i] = flags
    return [dict(id=f"{i:06x}", kind="dialogue" if i>=0x77c544 else "label",
                 en=en[i], es_419=text, review=review.get(i,[])) for i,text in es.items()]


def run(args):
    out = args.output.resolve()
    require(not out.is_relative_to(ROOT), "Keep translations outside the repository")
    usa = validate(args.usa.read_bytes(), USA)
    pack = import_pack(usa,args.spanish.read_bytes()) if args.spanish else args.pack.read_bytes()
    spanish = restore(usa,pack)
    rows = catalogue(usa,spanish)
    out.mkdir(parents=True, exist_ok=False)
    if args.spanish:
        (out/"es-419.bflang").write_bytes(pack)
    with (out/"catalogue.jsonl").open("w",encoding="utf-8") as file:
        for row in rows:
            print(json.dumps(row,ensure_ascii=False),file=file)
    summary = dict(entries=Counter(r["kind"] for r in rows),
                   flags=Counter(flag for row in rows for flag in row["review"]),
                   pack_sha256=hashlib.sha256(pack).hexdigest(), bytes=len(pack),
                   reconstructed_sha1=hashlib.sha1(spanish).hexdigest())
    (out/"summary.json").write_text(json.dumps(summary,indent=2))
    print(json.dumps(summary))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--usa",type=Path,required=True)
    source = cli.add_mutually_exclusive_group(required=True)
    source.add_argument("--spanish",type=Path)
    source.add_argument("--pack",type=Path)
    cli.add_argument("--output",type=Path,required=True)
    run(cli.parse_args())
