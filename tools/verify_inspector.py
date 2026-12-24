"""Synthetic positive and negative controls for the engine release inspector."""
import argparse
from pathlib import Path
import random
import sys

from check_release import ROOT, require


def run(tools):
    require((tools/"check_release_artifact.py").is_file(), "Pass the distribution engine tools folder")
    sys.path.insert(0, str(tools.resolve()))
    import check_release_artifact as inspector

    rng = random.Random(20261220)
    source = rng.randbytes(256)
    windows = {hash(source[i:i+inspector.WINDOW]) for i in range(len(source)-inspector.WINDOW+1)}
    for marked in (0, 1):
        part = dict(name="fixture", data=source, sha1="synthetic", code=bytes([marked])*len(source))
        for sample, expected in ((rng.randbytes(128), False), (bytes(128), False),
                                 (source[:15], False), (source[:16], True), (source[-32:], True)):
            blob = b"fixture-prefix"+sample+b"fixture-suffix"
            row, = inspector.classify_binary(blob, [part], None, windows)
            require(inspector.unexplained_data(blob, row) == expected, "Unexpected data decision")
    path = Path("fixture_root")/"private-build"
    for codec in ("utf-8", "utf-16-le"):
        require(inspector.path_hits(str(path).upper().encode(codec), [path]), "Missed build path")
        require(not inspector.path_hits(b"portable-path", [path]), "Rejected clean path")
    print("PASS 10 binary controls and 4 build path controls")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--tools", type=Path, default=ROOT/"gbarecomp/tools")
    run(cli.parse_args().tools)

