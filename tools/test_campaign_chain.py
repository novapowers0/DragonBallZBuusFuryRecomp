import argparse
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import campaign_chain as chain


class ChainTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.args = argparse.Namespace(save=self.root/'start.sav',output=self.root/'out',
                                       rom=None,exe=None,bios=None,config=None,overlay=None)
        self.args.save.write_bytes(b'1')
        hashes = []
        for n in range(3):
            sample = self.root/str(n)
            sample.write_bytes(str(n).encode())
            hashes.append(chain.digest(sample))
        self.segments = (('mission',hashes[0],hashes[1]),('circus',hashes[1],hashes[2]))

    def fake_run(self,args):
        stage = args.output/'restart'
        stage.mkdir(parents=True)
        (stage/'run.sav').write_bytes(str(int(args.save.read_bytes())+1).encode())
        (args.output/'summary.json').write_text('{"restart":{"frames":1050}}')

    def test_skip_only_prefix_and_verify_reload(self):
        with patch.object(chain,'SEGMENTS',self.segments), patch.object(
                chain,'verify_segment',side_effect=self.fake_run) as mock:
            chain.run(self.args)
        self.assertEqual(mock.call_count,1)
        self.assertTrue(mock.call_args.args[0].circus)
        self.assertEqual(self.args.save.read_bytes(),b'1')

    def test_failed_second_segment_keeps_first(self):
        self.args.save.write_bytes(b'0')
        def corrupt(args):
            self.fake_run(args)
            if args.circus:
                self.assertEqual(args.save,self.args.output/'mission/restart/run.sav')
                (args.output/'restart/run.sav').write_bytes(b'bad')
        with patch.object(chain,'SEGMENTS',self.segments), patch.object(
                chain,'verify_segment',side_effect=corrupt), self.assertRaisesRegex(ValueError,'Reload'):
            chain.run(self.args)
        proof = json.loads((self.args.output/'progress.json').read_text())
        self.assertEqual([entry['segment'] for entry in proof],['mission'])

    def test_unknown_save_stops_before_output(self):
        with self.assertRaisesRegex(ValueError,'No route'):
            chain.run(self.args)
        self.assertFalse(self.args.output.exists())

    def test_campaign_routes_match_frame_budget(self):
        import satan_route as route
        from replay_route import trace
        variants = (route.ROUTES_BY_MODE,route.routes_for(route.V6),route.routes_for(route.V7))
        for stages in {stages for version in variants for stages,_,_ in version.values()}:
            self.assertEqual(len({stage[0] for stage in stages}),len(stages))
            for _,name,frames,_ in stages:
                script = route.ROUTES/(name+'.txt')
                events = list(trace(script.read_text().splitlines()))
                self.assertEqual(int(events[0].split(',')[0]),430 if name=='load-slot-one' else 0)
                self.assertLess(int(events[-1].split(',')[0]),frames)
        self.assertEqual(route.FOREST[2][3],route.GOTEN[0][3])
        self.assertEqual(chain.SEGMENTS[-1][1:],(route.FOREST_SAVE,route.PARK_SAVE))
        short = list(trace((route.ROUTES/'goten-spar.txt').read_text().splitlines()))
        long = list(trace((route.ROUTES/'gravity-park.txt').read_text().splitlines()))
        self.assertEqual(short,long[:len(short)])
        self.assertEqual(int(long[len(short)].split(',')[0]),route.GOTEN[1][2])

    def test_scene_audit_rejects_missing_checkpoint(self):
        import satan_route as route
        self.args.gravity = False
        self.args.goten = True
        self.args.audit = [self.root]
        with patch.dict(route.ROUTES_BY_MODE,goten=(route.GOTEN,chain.digest(self.args.save),None)):
            with self.assertRaisesRegex(ValueError,'checkpoint folders'):
                route.run(self.args)
        self.assertFalse(self.args.output.exists())

    def test_pursuit_can_run_diagonally_and_close_in(self):
        from gamebot_gravity import pursuit
        from replay_route import trace
        bot = argparse.Namespace(acercar=lambda *_:'RIGHT')
        player = argparse.Namespace(x=70,y=77)
        keys,n = pursuit(bot,player,(152,177),(155,150))
        self.assertIn('RIGHT+DOWN',keys)
        self.assertLess(int(list(trace(keys.splitlines()))[-1].split(',')[0]),n)
        keys,n = pursuit(bot,player,(86,77))
        self.assertEqual(n,12)
        self.assertIn('RIGHT+A',keys)
        self.assertNotIn('DOWN',keys)

    def test_registered_save_chain_is_continuous(self):
        for left,right in zip(chain.SEGMENTS,chain.SEGMENTS[1:]):
            self.assertIsNotNone(left[2])
            self.assertEqual(left[2],right[1])
        self.assertEqual(chain.SEGMENTS[-1][2],chain.ROUTES_BY_MODE['venue'][1])

    def test_peer_detects_missing_or_changed_entry(self):
        from check_release import compare_entries
        local,peer = self.root/'a',self.root/'b'
        entry = '[[extra_func]]\naddr = 1\nmode = "thumb"\n'
        local.write_text(entry,encoding='utf-8-sig')
        peer.write_text(entry+'note = "different"\n')
        self.assertEqual(compare_entries(local,peer),1)
        for other in (entry.replace('thumb','arm'),entry+entry.replace('1','2')):
            peer.write_text(other)
            with self.assertRaisesRegex(ValueError,'Different game entries'):
                compare_entries(local,peer)

    def test_prelims_include_the_same_flight(self):
        import satan_route as route
        from replay_route import trace
        short = list(trace((route.ROUTES/'world-flight.txt').read_text().splitlines()))
        long = list(trace((route.ROUTES/'world-prelims.txt').read_text().splitlines()))
        self.assertEqual(short,long[:len(short)])
        self.assertEqual(int(long[len(short)].split(',')[0]),route.VENUE[1][2])

    def test_last_scene_does_not_invent_a_save(self):
        self.args.through_prelims = True
        start = chain.digest(self.args.save)
        def scene(args):
            self.assertTrue(args.prelims)
            args.output.mkdir()
            (args.output/'summary.json').write_text('{"prelims":{"frames":14304}}')
        with patch.dict(chain.ROUTES_BY_MODE,prelims=((),start,None)), patch.object(
                chain,'verify_segment',side_effect=scene):
            chain.run(self.args)
        report = json.loads((self.args.output/'progress.json').read_text())
        self.assertIsNone(report[0]['result'])
        self.assertEqual(report[0]['frames'],14304)
        self.assertEqual(chain.digest(self.args.save),start)

    def test_dispatch_requires_correct_cpu_mode(self):
        from check_release import check_dispatch
        config,table = self.root/'game.toml',self.root/'dispatch_table.cpp'
        config.write_text('[[extra_func]]\naddr = 0x08030A4C\nmode = "thumb"\n')
        table.write_text('    {0x08030A4Cu, 0u, 0u, test},')
        with self.assertRaisesRegex(ValueError,'Missing dispatch'):
            check_dispatch(config,table)
        table.write_text('    {0x08030A4Cu, 1u, 0u, test},')
        self.assertEqual(check_dispatch(config,table),1)

    def test_junior_uses_short_presses_and_releases(self):
        from gamebot_junior import combo
        from replay_route import trace
        keys,frames = combo('DOWN',52)
        events = list(trace(keys.splitlines()))
        self.assertEqual(len(events),105)
        self.assertEqual(events[-1],f'{frames-80},0x3ff\n')
        for d,n in [('A',10),('UP',0),('LEFT',56)]:
            with self.assertRaises(ValueError):
                combo(d,n)

    def test_videl_branches_share_only_the_knockdown(self):
        import satan_route as route
        self.assertEqual(route.LOOKOUT[:2],route.VIDEL_LOSS[:2])
        self.assertEqual(route.LOOKOUT[0][3],route.JUNIOR[-2][3])
        self.assertIsNone(route.ROUTES_BY_MODE['videl_loss'][2])
        self.assertEqual(route.ROUTES_BY_MODE['lookout'][1:],(route.ADULT_SAVE,route.LOOKOUT_SAVE))

    def test_tournament_saves_and_scenes_connect(self):
        previous = chain.SEGMENTS[-1][2]
        picture = chain.ROUTES_BY_MODE['gravity'][0][-2][3]
        for name in chain.TOURNAMENT:
            stages,start,end = chain.ROUTES_BY_MODE[name]
            self.assertEqual((start,stages[0][3]),(previous,picture))
            self.assertIsNotNone(end)
            self.assertNotEqual(start,end)
            previous,picture = end,stages[-2][3]

    def test_tournament_text_revisions_keep_separate_saves(self):
        import satan_route as route
        v6 = route.routes_for(route.V6)
        start = route.ADULT_SAVE
        for name in ('lookout','karin','gohan_loss'):
            stages,source,result = v6[name]
            self.assertEqual(source,start)
            self.assertNotEqual(result,route.ROUTES_BY_MODE[name][2])
            start = result
        self.assertEqual(start,route.GOHAN_LOSS_V6_SAVE)
        self.assertEqual(v6['lookout'][0][0],route.VIDEL[0])
        self.assertNotEqual(v6['lookout'][0][1][3],route.VIDEL[1][3])
        self.assertEqual(route.ROUTES_BY_MODE['lookout'][2],route.LOOKOUT_SAVE)

    def test_loss_cannot_substitute_for_the_babidi_pursuit(self):
        import satan_route as route
        v6 = route.routes_for(route.V6)
        success,start,end = v6['babidi']
        loss,other_start,other_end = v6['gohan_loss']
        self.assertEqual(start,other_start)
        self.assertEqual(start,v6['karin'][2])
        self.assertEqual(success[0],loss[0])
        self.assertNotEqual(end,other_end)
        # A changed save alone can mean a later timestamp after a defeat.
        self.assertNotEqual(success[-2][3],loss[-2][3])
        self.assertNotEqual(success[-1][3],loss[-1][3])
        self.assertNotIn('gohan_loss',chain.TOURNAMENT)
        self.assertNotIn('babidi',route.ROUTES_BY_MODE)

    def test_gate_requires_correct_character_and_level(self):
        import satan_route as route
        v7 = route.routes_for(route.V7)
        a,b = (v7[k] for k in ('gate_gohan','gate_goku'))
        self.assertEqual(a[1:],(route.BABIDI_SAVE,None))
        self.assertEqual(b[1:],a[1:])
        self.assertEqual(a[0][0][3],route.BABIDI[-2][3])
        self.assertEqual(b[0][0],a[0][0])
        self.assertNotEqual(a[0][-1][3],b[0][-1][3])
        self.assertNotIn('gate_gohan',route.routes_for(route.V6))

    def test_training_ends_with_the_level_and_a_new_battery(self):
        import satan_route as route
        v7 = route.routes_for(route.V7)
        training,first,battery = v7['training70']
        opening,next_save,last = v7['open_forest']
        self.assertEqual(first,route.BABIDI_SAVE)
        self.assertNotEqual(first,battery)
        self.assertEqual(battery,next_save)
        self.assertIsNone(last)
        self.assertEqual(training[:3],route.GOKU_EAST)
        self.assertEqual(training[-1][0],'status')
        self.assertEqual(training[-2][3],opening[0][3])
        self.assertEqual(sum(r[2] for r in training+opening),59354)
        self.assertNotIn('open_forest',route.routes_for(route.V6))

    def test_ship_starts_from_the_reloaded_mountain_save(self):
        import satan_route as route
        v7 = route.routes_for(route.V7)
        summit,start,battery = v7['summit']
        ship,source,end = v7['ship']
        self.assertEqual(start,v7['training70'][2])
        self.assertEqual(source,battery)
        self.assertNotEqual(start,battery)
        self.assertIsNone(end)
        self.assertEqual(summit[-2][3],ship[0][3])
        self.assertEqual(sum(r[2] for r in summit),17248)
        self.assertEqual(sum(r[2] for r in ship),8927)
        self.assertNotIn('ship',route.routes_for(route.V6))

    def test_ship_rejects_a_wrong_language_before_game_launch(self):
        self.args.through_ship = True
        self.args.overlay = self.args.save
        with self.assertRaisesRegex(ValueError,'requires es-ES v7'):
            chain.run(self.args)
        self.assertFalse(self.args.output.exists())

    def test_ship_v8_persists_the_new_objective(self):
        import satan_route as route
        v8 = route.routes_for(route.V8)
        scenes,start,battery = v8['ship']
        self.assertEqual(start,v8['summit'][2])
        self.assertEqual(battery,route.SHIP_SAVE)
        self.assertNotEqual(start,battery)
        self.assertEqual([s[0] for s in scenes[-3:]],['return','restart','journal'])
        self.assertEqual(sum(s[2] for s in scenes),12008)
        self.assertNotEqual(scenes[1][3],route.SHIP_ARRIVAL[1][3])
        for _,name,frames,_ in scenes:
            events = (route.ROUTES/(name+'.txt')).read_text().splitlines()
            times = [int(e.split()[0]) for e in events]
            self.assertEqual(times,sorted(set(times)))
            self.assertLess(times[-1],frames)
