"""Data-free regression checks for local campaign tools."""
from datetime import datetime, timezone
import unittest
import tempfile
import json
from pathlib import Path

from cave_route import stages
from west_route import joined as west_inputs, EXPECTED as WEST, MISSION, RETURN
from forest_route import STAGES as FOREST, stages as forest_stages
from tournament_route import STAGES, VICTORY
from verify_cave_save import joined, verify_sequence
from audit_spanish import validate_text, glyph, word_wrap
from language_pack import decompress, reference
from first_save import ROUTES, title_mask, palette_match, ending_frame
from compare_audio import offsets
from playtest_report import FIELDS, summarize
from replay_route import trace, verified_start, digest


class CampaignTests(unittest.TestCase):
    def test_reject_reused_save_and_wrong_source(self):
        for kind, second in (("sequence", "first"), ("humano", "second")):
            source = dict(language="ES", source=kind, save="first", second_save=second)
            with self.assertRaisesRegex(ValueError, "Wrong campaign"):
                verify_sequence(None, "ES", "rom", source)

    def test_tournament_sequence(self):
        for language in ("ES", "USA"):
            intro, _ = joined(language)
            end = 0
            for name, route, duration, es, usa in STAGES:
                data = (ROUTES/route).read_text() if route else (
                    intro + (ROUTES/"journal-to-stadium.txt").read_text())
                events = list(trace(data.splitlines()))
                self.assertLess(int(events[-1].split(",")[0]), duration)
                self.assertRegex(es, r"^[0-9a-f]{64}$")
                self.assertRegex(usa, r"^[0-9a-f]{64}$")
                end += duration
                if name == "exchange":
                    self.assertEqual(end, 9045)
            self.assertEqual(end, 13025)
            for _, route, duration, es, usa in VICTORY:
                events = list(trace((ROUTES/route).read_text().splitlines()))
                self.assertLess(int(events[-1].split(",")[0]), duration)
                self.assertRegex(es, r"^[0-9a-f]{64}$")
                self.assertRegex(usa, r"^[0-9a-f]{64}$")
            self.assertEqual(end + sum(row[2] for row in VICTORY), 24880)
            index = 3 if language == "ES" else 4
            refs = {step[0]: step[index] for step in STAGES}
            self.assertEqual(refs["stadium"], refs["retry"])
            self.assertEqual(refs["journal"], list(stages(language))[-1][-1])

    def test_victory_branch(self):
        self.assertEqual([s[0] for s in VICTORY], ["home", "journal-home", "completed", "school",
                                                   "district", "third-save", "third-reload"])
        for index in (3, 4):
            self.assertEqual(len({s[index] for s in VICTORY}), len(VICTORY))
            self.assertNotEqual(VICTORY[2][index], next(s[index] for s in STAGES if s[0] == "journal"))

    def test_forest_route(self):
        self.assertEqual([r[0] for r in FOREST],
                         ["bridge", "forest", "path", "north", "fourth-save", "fourth-reload"])
        self.assertEqual(sum(r[2] for r in FOREST), 7635)
        for step, route, frames, es, usa in FOREST:
            events = list(trace((ROUTES/route).read_text().splitlines()))
            self.assertLess(int(events[-1].split(",")[0]), frames)
            self.assertRegex(es, r"^[0-9a-f]{64}$")
            self.assertRegex(usa, r"^[0-9a-f]{64}$")
        self.assertEqual(FOREST[-1][1:3], ("load-slot-one.txt", 1050))

    def test_school_route(self):
        for language, total in (("ES", 16516), ("USA", 16696)):
            route = list(forest_stages(language, classroom=False))
            self.assertEqual(sum(r[2] for r in route), total)
            self.assertEqual([r[0] for r in route[len(FOREST):]],
                             ["nimbus", "bank", "videl", "school", "campus-save", "campus-reload"])
            for step, filename, duration, es, usa in route[len(FOREST):]:
                events = list(trace((ROUTES/filename).read_text().splitlines()))
                self.assertLess(int(events[-1].split(",")[0]), duration)
                self.assertRegex(es, r"^[0-9a-f]{64}$")
                self.assertRegex(usa, r"^[0-9a-f]{64}$")
            self.assertEqual(route[-1][1:3], FOREST[-1][1:3])

    def test_classroom(self):
        for language in ("ES", "USA"):
            play = list(forest_stages(language))
            self.assertEqual(play[:-4], list(forest_stages(language, classroom=False)))
            self.assertEqual([row[0] for row in play[-5:]],
                             ["campus-reload", "class", "lesson", "exit", "west"])
            for name, path, frames, es, usa in play[-4:]:
                events = list(trace((ROUTES/path).read_text().splitlines()))
                self.assertLess(int(events[-1].split(",")[0]), frames)
            self.assertNotEqual(play[-4][3], play[-4][4])
            # Damage before the campus differs between playthroughs.
            self.assertNotEqual(play[-3][3], play[-3][4])
            self.assertNotEqual(play[-1][3], play[-1][4])
            self.assertEqual(sum(r[2] for r in play[-4:]), 8998)

    def test_west_city(self):
        sequence, frames = west_inputs()
        self.assertEqual(frames, 11713)
        self.assertEqual(len(list(trace(sequence.splitlines()))), 320)
        self.assertIn("10048 B\n", sequence)
        self.assertIn("11263 A\n11408 -\n", sequence)
        self.assertEqual(set(WEST), {"ES", "USA"})
        for value in WEST.values():
            self.assertRegex(value, r"^[0-9a-f]{64}$")

    def test_capsule_mission(self):
        self.assertEqual(sum(r[1] for r in MISSION), 9551)
        self.assertEqual([r[0] for r in MISSION],
                         ["bulma-house", "bulma-request", "capsule-2402", "saiyaman-watch", "crime-goal"])
        for name, duration, es, usa in MISSION:
            events = list(trace((ROUTES/(name+".txt")).read_text().splitlines()))
            self.assertLess(int(events[-1].split(",")[0]), duration)
            self.assertRegex(es, r"^[0-9a-f]{64}$")
            self.assertRegex(usa, r"^[0-9a-f]{64}$")

    def test_title_endpoint(self):
        log = "ppu_frames=1129 frames_presented=751"
        self.assertEqual(ending_frame(log), 1129)
        for wrong in ("", log + "\n" + log, log[:-1]+"2", log.replace("1129", "0")):
            with self.assertRaises(ValueError):
                ending_frame(wrong)

    def test_return_city(self):
        for language, duration in (("ES", 6715), ("USA", 6531)):
            route = RETURN[language]
            self.assertEqual(sum(r[2] for r in route), duration)
            self.assertEqual(route[-1][1:3], ("load-slot-one.txt", 1050))
            for step, filename, frames, ref in route:
                events = list(trace((ROUTES/filename).read_text().splitlines()))
                self.assertLess(int(events[-1].split(",")[0]), frames)
                self.assertRegex(ref, r"^[0-9a-f]{64}$")

    def test_title_to_journal(self):
        for language in ("ES", "USA"):
            events, expected = joined(language)
            self.assertEqual([time for time, _ in expected.values()], [1050, 1425, 1620])
            self.assertIn("1050 START\n", events)
            self.assertIn("1425 B\n", events)
            times = [int(line.split()[0]) for line in events.splitlines()]
            self.assertEqual(times, sorted(set(times)))
            self.assertLess(times[-1], 1620)

    def setUp(self):
        self.row = dict.fromkeys(FIELDS, "example")
        self.row.update(inicio="2026-01-01T10:00:00+01:00", fin="2026-01-01T11:00:00+01:00",
                        tipo="humano", rom="ES", perfil="Mejorado", zip_sha256="a"*64,
                        resultado="ok", audio="ok", guardado_recargado="ok")
        self.now = datetime(2026, 2, 1, tzinfo=timezone.utc)

    def report(self, *rows):
        return summarize(rows, "a"*64, self.now)

    def test_only_humans_count(self):
        rows = [dict(self.row, tipo=t, jugador=t, equipo=t, fin="2026-01-30T11:00:00+01:00")
                for t in ("bot", "secuencia")]
        summary = self.report(self.row, *rows)
        self.assertEqual((summary["jugadores"], summary["equipos"], summary["dias_transcurridos"]),
                         (1, 1, 0))

    def test_dates_and_build(self):
        for changes in (dict(zip_sha256="0"*64), dict(fin=self.row["inicio"]),
                        dict(fin="2026-02-02T11:00:00+01:00"), dict(tipo="unknown")):
            with self.assertRaises(ValueError):
                self.report(dict(self.row, **changes))

    def test_issues(self):
        row = dict(self.row, jugador="J2", equipo="PC2", fin="2026-01-15T10:00:00+01:00",
                   guardado_recargado="fallo")
        summary = self.report(self.row, row)
        self.assertEqual(summary["dias_transcurridos"], 14)
        self.assertEqual(summary["filas_para_revisar"], [3])

    def test_resume_identity(self):
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            state = folder/"last.state"
            state.write_bytes(b"fixture")
            identity = dict(rom="game", exe="release", config="cfg", shortcuts=False)
            data = dict(identity, state=digest(state), frames=25, end_frame=160)
            (folder/"report.json").write_text(json.dumps(data))
            self.assertEqual(verified_start(folder, identity), 160)
            self.assertEqual(list(trace(["0 A","4 -"],160)), ["160,0x3fe\n","164,0x3ff\n"])
            for field in identity:
                with self.assertRaises(ValueError):
                    verified_start(folder, {**identity, field: "other"})
            state.write_bytes(b"changed")
            with self.assertRaises(ValueError):
                verified_start(folder, identity)

    def test_stereo_lag(self):
        samples = [i*i % 1997 for i in range(5000)]
        delayed = [0]*6 + samples[:-6]
        for a,b,lag in ((samples, delayed, 3), (delayed, samples, -3), (samples, samples, 0)):
            self.assertEqual(offsets(a,b), [{"sample": 16, "offset": lag}])
        self.assertEqual(offsets([0]*5000, samples), [])
        self.assertEqual(offsets(samples, [0]*5000), [])

    def test_portrait_line_breaks(self):
        self.assertEqual(word_wrap("aa bb\vcc\ndd", 5, len),
                         {"lines": [1, 2], "oversized": False})
        self.assertEqual(word_wrap("#aa \x08\x07bb\x08\x02", 4, len)["lines"], [2])
        self.assertTrue(word_wrap("abcde", 4, len)["oversized"])
        self.assertEqual(word_wrap("abcde", 4, len)["lines"], [1])

    def test_translation_controls(self):
        validate_text("Gohan", "Son Gohan")
        validate_text("!%s\v%d", "!%s\v%d")
        for a,b in (("Gohan","Son Gohanda"), ("Kamehameha","Onda Vital"),
                    ("Kamehameha","Ataque"), ("Gohan","Gohan"),
                    ("#Hola","#"), ("!%s","%s"), ("%s%d","%d%s"),
                    ("a\vb","ab"), ("a","a\u0301"), ("a","")):
            with self.subTest(target=b), self.assertRaises(ValueError):
                validate_text(a,b)

    def test_font_columns(self):
        import struct
        font = bytearray(518)
        struct.pack_into("<H",font,ord("A")*2,256)
        struct.pack_into("<3H",font,512,2,127,81)
        self.assertEqual(glyph(font,0,"A"),(127,81,0))
        for char in ("B","\n","\u20ac"):
            with self.assertRaises(ValueError):
                glyph(font,0,char)

    def test_language_resources(self):
        import struct
        word = (42 << 21) | (426 << 5) | 6
        self.assertEqual(reference(struct.pack("<I", word),0), (6,426,84))
        # One literal 1 followed by the twelve zero bits of the end marker.
        self.assertEqual(decompress(struct.pack("<III",1,1,0xc0000000),0),bytes([1]))
        for data in ((1,1,0), (1,2,0xc0000000), (9,1,0), (1,65537,0)):
            with self.assertRaises(ValueError):
                decompress(struct.pack("<III",*data),0)

    def test_status_pixels(self):
        ref = bytes([0,1,2,3,4,5])*19200
        other = bytes([6,7,8,9,10,11])*19200
        self.assertEqual(palette_match(ref, other), 2)
        for invalid in (bytes(len(other)), other[:-3], bytes(3)+other[3:]):
            with self.assertRaises(ValueError):
                palette_match(ref, invalid)

    def test_title_mask(self):
        frame = bytearray(240*160*3)
        for invalid in (frame, frame[:200], bytes([255])*len(frame)):
            with self.assertRaises(ValueError):
                title_mask(invalid)
        i = 3*240*131
        frame[i:i+6] = bytes([250,200,215,255,255,199])
        self.assertEqual(title_mask(frame), b"\x01"+bytes(8*240-1))

    def test_chapter_routes(self):
        def read(name, duration, base=0):
            events = list(trace((ROUTES/(name+".txt")).read_text().splitlines(), base))
            self.assertLess(int(events[-1].split(",")[0]), base+duration)
            return events
        self.assertEqual(read("chapter1-first-save",16649),
                         read("chapter1-guard",12625)+read("guard-to-save",4024,12625))
        attack = read("chapter1-training",6255)
        control = read("chapter1-no-finisher",6255)
        for route, duration in (("load-slot-one",1050), ("chapter1-arena",5244)):
            prefix = read(route,duration)
            self.assertEqual(attack[:len(prefix)], prefix)
            self.assertEqual(control[:len(prefix)], prefix)
        self.assertEqual(attack, read("chapter1-arena",5244)+read("arena-to-status",1011,5244))

        def movement(events):
            result = []
            for line in events:
                frame, keys = line.split(",")
                mask = int(keys,16) | 1
                if not result or result[-1][1] != mask:
                    result.append((frame,mask))
            return result
        self.assertNotEqual(attack, control)
        self.assertEqual(movement(attack), movement(control))
        read("chapter1-journal",3239)

    def test_gate_branches(self):
        for language, end in (("ES",21900),("USA",25677)):
            ends = {None:0}
            for step,parent,route,duration,reference in stages(language):
                events = list(trace((ROUTES/(route+".txt")).read_text().splitlines()))
                self.assertLess(int(events[-1].split(",")[0]),duration)
                self.assertRegex(reference,r"^[0-9a-f]{64}$")
                self.assertNotIn(step,ends)
                if step in ("locked","cave"):
                    self.assertEqual(parent,"olibu")
                ends[step] = ends[parent]+duration
            self.assertEqual(ends["level62"],11637)
            self.assertEqual(ends["cave"],end)
            self.assertLess(ends["locked"],end)
            self.assertEqual(ends["chest"],end+2499)
            self.assertEqual(ends["second-save"],end+8164)
            self.assertEqual(ends["journal"],1620)

    def test_stat_decision(self):
        def read(case):
            route = ROUTES/f"training-stats-{case}.txt"
            return list(trace(route.read_text().splitlines(),6255))
        accept, cancel = read("accept"), read("cancel")
        self.assertEqual(len(accept),len(cancel))
        self.assertEqual([(a.strip(),b.strip()) for a,b in zip(accept,cancel) if a != b],
                         [("8760,0x3fe","8760,0x3fd")])
        self.assertEqual(accept[-1].strip(),"8895,0x3ff")

    def test_active_low_buttons(self):
        self.assertEqual(list(trace(["# test", "0 LEFT+L", "20 -", "45 SELECT"])),
                         ["0,0x1df\n", "20,0x3ff\n", "45,0x3fb\n"])
        for events in (["4 A", "4 B"], ["3 B", "1 A"], ["0 unknown"]):
            with self.assertRaises(ValueError):
                list(trace(events))


if __name__ == "__main__":
    unittest.main()

