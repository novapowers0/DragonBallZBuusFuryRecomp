"""Synthetic test of the edge scanner. No game files required."""
import unittest
from PIL import Image
from measure_field_edges import inspect, largest_gap, audit_pair


class EdgeTest(unittest.TestCase):
    def setUp(self):
        self.base = Image.new("RGB", (480, 160), (10, 20, 30))
        self.base.paste((48, 48, 48), (0, 0, 23, 12))
        self.base.paste((48, 48, 48), (459, 137, 480, 160))
        self.base.paste((48, 48, 48), (410, 40, 440, 90))

    def test_corner_and_interior(self):
        self.assertEqual(largest_gap(self.base), (276, 23, 12, 0))
        self.assertEqual(largest_gap(self.base, True), (483, 21, 23, 137))
        filled = self.base.copy()
        filled.paste((20, 30, 40), (459, 137, 480, 160))
        self.assertEqual(inspect(self.base, filled, 480), (483, 759, 276))

    def test_staircase(self):
        self.base.paste((48, 48, 48), (0, 12, 17, 26))
        self.assertEqual(largest_gap(self.base), (442, 17, 26, 0))

    def test_protect_native_and_detail(self):
        for x in (0, 119, 120, 359, 360, 479):
            damaged = self.base.copy()
            damaged.putpixel((x, 76), (0, 0, 0))
            with self.assertRaises(ValueError):
                inspect(self.base, damaged, 480)


    def test_paired_recordings(self):
        import hashlib
        import json
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp)/"original", Path(tmp)/"extended"
            for folder in (a, b):
                folder.mkdir()
                meta = dict(rom="r", exe="e", bios="b", state="s", scenery=folder == b)
                (folder/"inputs.json").write_text(json.dumps(meta))
                hashes = {}
                for width in (240, 320, 480):
                    dest = folder/f"run-{width}"
                    dest.mkdir()
                    shot = self.base.crop(((480-width)//2, 0, (480+width)//2, 160))
                    if folder == b and width == 480:
                        shot.putpixel((0, 0), (1, 2, 3))
                    shot.save(dest/"frame_000005.png")
                    hashes[str(width)] = hashlib.sha256(shot.tobytes()).hexdigest()
                report = dict(frames=[dict(frame=5, rgb_sha256=hashes)])
                (folder/"report.json").write_text(json.dumps(report))
            self.assertEqual(audit_pair(a, b)["480"]["changed"], 1)
            with self.assertRaises(ValueError):
                audit_pair(b, a)
            meta["state"] = "other"
            (b/"inputs.json").write_text(json.dumps(meta))
            with self.assertRaisesRegex(ValueError, "Different capture inputs"):
                audit_pair(a, b)
            meta["state"] = "s"
            (b/"inputs.json").write_text(json.dumps(meta))
            self.base.save(b/"run-480/frame_000005.png")
            with self.assertRaisesRegex(ValueError, "does not match report"):
                audit_pair(a, b)


if __name__ == "__main__":
    unittest.main()
