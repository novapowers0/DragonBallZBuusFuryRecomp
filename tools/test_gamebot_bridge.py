import unittest

from types import SimpleNamespace
from gamebot_bridge import pattern, script, finish, align
from replay_route import trace


class TrainingTests(unittest.TestCase):
    def test_return_and_attack(self):
        for x in (340,370,420):
            moves = pattern(x,48,10)
            inputs,frames = script(moves)
            events = list(trace(inputs.splitlines()))
            self.assertEqual(len(events),45)
            self.assertEqual(events[-1],f'{frames-25},0x3ff\n')
            self.assertEqual(moves.count(('LEFT+A',4)),20)
        self.assertGreater(pattern(350,48,10)[0][1],pattern(390,48,10)[0][1])

    def test_reject_overlapping_inputs(self):
        with self.assertRaises(ValueError):
            script([('A',0),('LEFT',8)])

    def test_face_survivor_without_chasing(self):
        player = SimpleNamespace(x=390,y=220)
        self.assertEqual(finish(player,(360,219))[0],('LEFT',4))
        self.assertEqual(finish(player,(413,215))[0],('RIGHT',4))
        vertical = finish(player,(391,195))
        self.assertEqual((vertical[0],vertical[-2]),(('UP',4),('DOWN',4)))
        self.assertEqual(len([s for s in vertical if s[0]=='A']),7)

    def test_strike_before_the_nearby_bandit_moves(self):
        moves = finish(SimpleNamespace(x=372,y=220),(371,202))
        self.assertEqual(moves[0],('UP+A',4))
        self.assertNotIn(('DOWN',4),moves)

    def test_return_to_bridge_after_knockback(self):
        self.assertEqual(align(SimpleNamespace(x=375,y=254.5)),[('UP',26),('-',10)])
        self.assertEqual(align(SimpleNamespace(x=375,y=220.125)),[])
        self.assertEqual(align(SimpleNamespace(x=431,y=220)),[('LEFT',41),('-',10)])
