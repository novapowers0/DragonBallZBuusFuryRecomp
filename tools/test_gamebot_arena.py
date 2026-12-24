import unittest
from unittest.mock import patch
from pathlib import Path
from gamebot_arena import attack, score, rival_bar
from replay_route import trace


class ArenaTests(unittest.TestCase):
    def test_attack_releases_for_all_paces(self):
        for pace in (6,8,12,16,24):
            frames = pace*(108//pace)
            events = list(trace(attack('LEFT',pace,frames).splitlines()))
            self.assertEqual(len(events),2*(frames//pace))
            self.assertLess(int(events[-1].split(',')[0]),frames)
            self.assertTrue(events[-1].endswith('0x3df\n'))

    def test_trade_and_loss(self):
        self.assertGreater(score((40,50),(40,47),10,10),score((40,50),(36,46),10,10))
        self.assertLess(score((4,5),(0,0),10,10),score((4,5),(4,5),10,10))

    def test_bar_reads_only_the_opponent(self):
        frame = bytearray(240*160*3)
        with patch('gamebot_arena.png',return_value=frame):
            self.assertIsNone(rival_bar(Path()))
        for y,colors in ((8,(198,198,198)),(15,(165,165,148))):
            for x,gray in zip((175,185,195),colors):
                offset = 3*(y*240+x)
                frame[offset:offset+3] = bytes([gray]*3)
        with patch('gamebot_arena.png',return_value=frame):
            self.assertEqual(rival_bar(Path()),0)
        for x in (*range(38,84),*range(164,193)):
            frame[(12*240+x)*3] = 220
        with patch('gamebot_arena.png',return_value=frame):
            self.assertEqual(rival_bar(Path()),29)
