import tempfile
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from types import SimpleNamespace
import gamebot_hill as hill
import satan_route as route


class HillTests(unittest.TestCase):
    def test_only_accept_the_clear_eastern_exit(self):
        p = SimpleNamespace(actor=33807372, x=40, y=268)
        self.assertTrue(hill.safe(p,32,0))
        self.assertFalse(hill.safe(None,32,0))
        self.assertFalse(hill.safe(p,10,0))
        self.assertFalse(hill.safe(p,32,1))
        p.actor = 33741836
        self.assertFalse(hill.safe(p,32,0))

    def test_assault_is_bounded_and_releases_buttons(self):
        steps = hill.assault(60,12)
        self.assertEqual(steps[-1],('-',36))
        self.assertEqual(hill.script(steps)[1],503)

    def test_gate_requires_persistent_ship_objective(self):
        self.assertNotIn('ship_gate',route.routes_for(route.V7))
        modes = route.routes_for(route.V8)
        scenes,start,battery = modes['ship_gate']
        self.assertEqual(start,modes['ship'][2])
        self.assertIsNone(battery)
        self.assertEqual(scenes[0][3],modes['ship'][0][-2][3])
        self.assertEqual(sum(r[2] for r in scenes),2888)

    def test_training_restarts_from_new_battery(self):
        modes = route.routes_for(route.V8)
        scenes,start,battery = modes['gohan70']
        self.assertEqual(start,modes['ship'][2])
        self.assertNotEqual(start,battery)
        self.assertNotIn('gohan70',route.routes_for(route.V7))
        self.assertEqual(scenes[-1][0],'status')
        self.assertEqual(sum(r[2] for r in scenes),11873)

    def test_delayed_level_message_requires_another_retreat(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            args = SimpleNamespace(start=root, output=root/'result', rounds=1,
                                   bot=None, exe=None, rom=None, bios=None, config=None, overlay=None)
            east = SimpleNamespace(actor=33807372, x=40, y=268)
            fight = SimpleNamespace(actor=33741836, x=172, y=80)
            with patch.object(hill,'load_bot'), patch.object(hill,'replay') as run, \
                    patch.object(hill,'position',side_effect=[east,fight,fight,east]), \
                    patch.object(hill,'health',return_value=41), \
                    patch.object(hill,'enemies',side_effect=[[],[1,2,3],[1,2,3],[]]), \
                    patch.object(hill,'level_window',side_effect=[False,True,False]):
                hill.run(args)
            self.assertEqual(run.call_count,3)
            proof = json.loads((args.output/'training.json').read_text())
            self.assertTrue(proof[0]['accepted']['level'])
            self.assertEqual(proof[0]['accepted']['path'],'r00-0-dismiss0')

    def test_follow_up_north_then_steer_round_the_cliff(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            args = SimpleNamespace(start=root, output=root/'result', rounds=1,
                                   bot=None, exe=None, rom=None, bios=None, config=None, overlay=None)
            def actor(x,y):
                return SimpleNamespace(actor=33741836,x=x,y=y)
            east = SimpleNamespace(actor=33807372, x=40, y=268)
            points = [east,actor(163,49),actor(163,142),actor(188,51),actor(328,66),east]
            targets = [(280,185),(178,107)]
            foes = [[],[1,2,3,4],targets,targets,[1],[1],[]]
            with patch.object(hill,'load_bot'), patch.object(hill,'replay') as run, \
                    patch.object(hill,'position',side_effect=points), \
                    patch.object(hill,'health',return_value=34), \
                    patch.object(hill,'enemies',side_effect=foes), \
                    patch.object(hill,'level_window',return_value=False):
                hill.run(args)
            self.assertEqual(run.call_count,5)
            proof = json.loads((args.output/'training.json').read_text())
            self.assertEqual(proof[0]['accepted']['path'],'r00-0-turn0')

    def test_from_district_to_second_gohan_training_save(self):
        routes = route.routes_for(route.V8)
        save = route.EAST70_SAVE
        frames = 0
        for mode in ('summit','ship','gohan70','gohan77'):
            stages,start,end = routes[mode]
            self.assertEqual(start,save)
            self.assertIsNotNone(end)
            self.assertNotEqual(start,end)
            frames += sum(stage[2] for stage in stages)
            save = end
        self.assertEqual(frames,65656)
        self.assertEqual(save,route.GOHAN77_SAVE)

    def test_ship_level_requirement_is_reached_through_battery_saves(self):
        v8 = route.routes_for(route.V8)
        scenes,start,battery = v8['gohan85']
        self.assertEqual(start,v8['gohan77'][2])
        self.assertNotEqual(start,battery)
        self.assertEqual(scenes[0][3],v8['gohan77'][0][-2][3])
        self.assertEqual(scenes[-1][0],'status')
        self.assertTrue(all(0<s[2]<=30000 for s in scenes))
        self.assertEqual(sum(s[2] for s in scenes),51252)

    def test_first_interior_save_follows_the_level_85_gate(self):
        routes = route.routes_for(route.V8)
        scenes,start,battery = routes['inside']
        self.assertEqual(start,routes['gohan85'][2])
        self.assertEqual(scenes[0][3],routes['gohan85'][0][-2][3])
        self.assertEqual(battery,route.INSIDE_SAVE)
        self.assertNotEqual(start,battery)
        self.assertEqual(scenes[-1][0],'journal')
        self.assertEqual(sum(r[2] for r in scenes),5185)

    def test_interior_checks_are_independent_and_read_only(self):
        routes = route.routes_for(route.V8)
        scenes = set()
        for key in ('inventory','crystal','corridor'):
            stages,start,end = routes[key]
            self.assertEqual(start,route.INSIDE_SAVE)
            self.assertIsNone(end)
            self.assertEqual(stages[0][3],route.INSIDE[-2][3])
            self.assertNotIn(key,route.routes_for(route.V7))
            scenes.add(stages[-1][3])
        self.assertEqual(len(scenes),3)
