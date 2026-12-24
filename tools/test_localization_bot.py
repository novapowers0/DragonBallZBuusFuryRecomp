import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from audit_spanish import validate_text
from gamebot_fight import sequence, enemies, level_window
from gamebot_trace import collect
from gamebot_training import cycles
from language_pack import decompress
from replay_route import trace, verified_start, digest
from spain_text import literal_bank


class LocalTests(unittest.TestCase):
    def test_literal_boundaries(self):
        for size in (2,254,256,258,512,514):
            data = bytes(i%256 for i in range(size))
            self.assertEqual(decompress(literal_bank(data),0), data)

    def test_invalid_bank(self):
        for data in (b'',b'a',bytes(65536)):
            with self.assertRaises(ValueError):
                literal_bank(data)

    def test_clock_format(self):
        validate_text('%d:%02d','Tiempo %d:%02d')
        with self.assertRaises(ValueError):
            validate_text('%d:%02d','Tiempo %d:%d')

    def test_markers(self):
        validate_text('!a %s\vb','!z %s\vc')
        for s in ('z %s\vc','!z %d\vc','!z %s','!Onda Vital %s\vc','!Son Gohanda %s\vc'):
            with self.assertRaises(ValueError):
                validate_text('!a %s\vb',s)

    def test_reject_other_language(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            (path/'last.state').write_bytes(b'test')
            identity = dict(exe='a',rom='b',config='c',shortcuts=False)
            report = dict(identity,overlay='Spain',frames=100,state=digest(path/'last.state'))
            (path/'report.json').write_text(json.dumps(report))
            with self.assertRaisesRegex(ValueError,'language'):
                verified_start(path,identity)
            self.assertEqual(verified_start(path,dict(identity,overlay='Spain')),100)

    def test_routes(self):
        for name,frames,first in [('chapter1-spain',17280,430),('satan-street',2315,0),
                                  ('satan-school-spain',8432,0),('satan-journal',130,0),
                                  ('red-shark-start',3993,0),('red-shark-combat',4201,0),
                                  ('red-shark-rescue',11106,0),('musaka-tank',19258,0),
                                  ('musaka-complete',26793,0),
                                  ('musaka-flight',3643,0),('tournament-world',8152,0),
                                  ('chapter3-save',9650,0)]:
            file = Path(__file__).parent/'routes'/(name+'.txt')
            events = list(trace(file.read_text().splitlines()))
            self.assertTrue(events[0].startswith(f'{first},'))
            self.assertLess(int(events[-1].split(',')[0]),frames)

    def test_combat_actions_release(self):
        from types import SimpleNamespace
        bot = SimpleNamespace(acercar=lambda *_:'LEFT')
        for action in ('ki','line','punch','rush','guard','stand'):
            keys = sequence(bot,SimpleNamespace(x=20,y=20),(3,3),action)
            self.assertEqual(list(trace(keys.splitlines()))[-1],'48,0x3ff\n')

    def test_trace_chain(self):
        with tempfile.TemporaryDirectory() as temp:
            dirs = [Path(temp)/str(i) for i in range(3)]
            prev = None
            for i, folder in enumerate(dirs):
                folder.mkdir()
                (folder/'last.state').write_bytes(bytes([i]))
                info = dict(exe='a',rom='b',config='c',shortcuts=False,
                            state=digest(folder/'last.state'),initial_state=prev,
                            start_frame=20*i,end_frame=20*(i+1),frames=20)
                prev = info['state']
                (folder/'report.json').write_text(json.dumps(info))
                (folder/'input.csv').write_text(''.join(trace(['0 LEFT','8 -'],20*i)))
            self.assertEqual(collect(dirs[0],dirs[2],[Path(temp)]),
                             (['0 LEFT','8 -','20 LEFT','28 -'],40))
            (dirs[1]/'last.state').write_bytes(b'changed')
            with self.assertRaises(ValueError):
                collect(dirs[0],dirs[2],[Path(temp)])

    def test_gang_excludes_companion(self):
        import struct
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            bus = bytearray(0x48000)
            for offset,stats in [(0x2cd0c,(14,18,18)),(0x2b088,(21,20,20))]:
                struct.pack_into('<I',bus,offset,0x0804c484)
                struct.pack_into('<ii',bus,offset+0x1a0,2560,5120)
                struct.pack_into('<HHH',bus,offset+0x1b2,*stats)
            struct.pack_into('<ii',bus,0x2cd0c+0x1a0,120*256,160*256)
            struct.pack_into('<I',bus,0x41b94,33734468)
            header = struct.pack('<4sI40sI4sI',b'GBAS',6,b'0'*40,1,b'BUS0',len(bus))
            (folder/'last.state').write_bytes(header+bus)
            self.assertEqual(enemies(folder),[(10,20)])
            struct.pack_into('<I',bus,0x41b94,33751144)
            (folder/'last.state').write_bytes(header+bus)
            self.assertEqual(enemies(folder),[(10,20),(120,160)])

    def test_beam_holds_then_releases(self):
        from types import SimpleNamespace
        bot = SimpleNamespace(acercar=lambda *_:'RIGHT')
        script = sequence(bot,SimpleNamespace(x=20,y=20),(80,20),'beam')
        self.assertEqual(list(trace(script.splitlines())),
                         ['0,0x3ef\n','4,0x3fd\n','124,0x3ff\n'])

    @patch("gamebot_fight.png")
    def test_level_message(self, picture):
        frame = bytearray(240*160*3)
        picture.return_value = frame
        self.assertFalse(level_window(Path()))
        for y, rgb in enumerate(((255,214,0),(0,74,0),(0,115,0)),91):
            for x in range(52,186):
                i = 3*(y*240+x)
                frame[i:i+3] = bytes(rgb)
        self.assertTrue(level_window(Path()))
        frame[3*(91*240+185)] = 0
        self.assertFalse(level_window(Path()))

        for y, rgb in ((113,(0,74,0)),(127,(255,214,0))):
            for x in range(108,133):
                i = 3*(y*240+x)
                frame[i:i+3] = bytes(rgb)
        self.assertTrue(level_window(Path()))
        frame[3*(126*240+120)] = 100
        self.assertFalse(level_window(Path()))

    def test_training_cycles(self):
        for count in (1,3,12):
            script,frames = cycles(count,6)
            values = list(trace(script.splitlines()))
            self.assertEqual(frames,288+434*count)
            self.assertEqual(len(values),12+23*count)
            self.assertEqual(values[-1],f'{frames-64},0x3ff\n')
            self.assertEqual(script.count('LEFT+A'),8*count)

    def test_training_budget(self):
        for count,dismiss in ((0,0),(13,0),(1,-1),(1,13)):
            with self.assertRaises(ValueError):
                cycles(count,dismiss)
