"""Match telemetry and broadcast integration for the latest component updates."""
import base64
import copy
import json
from pathlib import Path
import threading
import unittest
from urllib.request import urlopen

from studio import Studio
from server import make_server
from vendor.overlay.app import normalize_config, switch_design, preview_snapshot
from vendor.postmatch.basic_metrics import normalize_metrics


class CurrentComponentTests(unittest.TestCase):
    def setUp(self):
        self.now = 100
        self.store = Studio(clock=lambda: self.now)
        self.store.armed = True
        self.store.transition('game')

    def event(self, name, **data):
        return self.store.ingest(dict(Event=name, Data=data))

    def update(self, boost=0, boosting=False, guid='one', players=None, **game):
        return self.event('UpdateState', MatchGuid=guid,
            Game=dict(PlaylistId=6, TimeSeconds=200, **game),
            Players=players if players is not None else [dict(Name='A', TeamNum=0, PrimaryId='shared',
                Boost=boost, bBoosting=boosting, bHasCar=True)])

    def test_requested_metrics_collect_time_pickups_and_both_demo_sides(self):
        self.update(boost=50, boosting=True)
        self.now += 1
        self.update(boost=0)
        self.now += 1.5
        self.update(boost=0)
        self.event('BoostPickup', Player=dict(Name='A'), BoostAmount=12, BoostType='Boost_Pad')
        self.event('BoostPickup', Player=dict(Name='A'), BoostAmount=80, BoostType='Boost_Pill')
        self.update(players=[dict(Name='B', TeamNum=1, PrimaryId='shared', Boost=10, bHasCar=True)])
        self.event('StatfeedEvent', EventName='Demolish', MainTarget=dict(Name='A'), SecondaryTarget=dict(Name='B', TeamNum=1))
        players = {p['Name']:p for p in self.store.match['players']}
        self.assertEqual(players['A']['BoostingTime'], 1)
        self.assertEqual(players['A']['BoostZeroTime'], 1.5)
        self.assertEqual(players['A']['BoostCollected'], 92)
        self.assertEqual(players['A']['Demos'], 1)
        self.assertEqual(players['B']['DemosReceived'], 1)
        self.assertEqual(players['B']['BoostCollected'], 0)
        # Scoreboard acknowledgement must not count the same demolition twice.
        self.update(players=[dict(Name='A', Demos=1)])
        self.assertEqual(self.store.match['players'][0]['Demos'], 1)

    def test_pause_replay_countdown_and_long_gaps_do_not_add_time(self):
        self.update(boost=0, boosting=True)
        self.now += 1
        self.update(boost=0, boosting=True)
        for stop, resume in [('MatchPaused','MatchUnpaused'), ('GoalReplayStart','RoundStarted'), ('CountdownBegin','RoundStarted')]:
            self.event(stop)
            self.now += 1
            self.update(boost=0, boosting=True)
            self.event('BoostPickup', Player=dict(Name='A'), BoostAmount=100)
            self.event(resume)
            self.update(boost=0, boosting=True)
        self.now += 30
        self.update(boost=0, boosting=True)
        self.assertEqual(self.store.match['players'][0]['BoostZeroTime'], 1)
        self.assertEqual(self.store.match['players'][0]['BoostingTime'], 1)
        self.assertEqual(self.store.match['players'][0]['BoostCollected'], 0)

    def test_result_freezes_metrics_and_next_match_resets(self):
        self.update(boost=0)
        self.now += 1
        self.update(boost=0)
        self.event('BoostPickup', Player=dict(Name='A'), BoostAmount=12)
        self.event('MatchEnded', WinnerTeamNum=0, MatchGuid='one')
        frozen = copy.deepcopy(self.store.postmatch)
        self.now += 1
        self.update(boost=0)
        self.event('BoostPickup', Player=dict(Name='A'), BoostAmount=100)
        self.assertEqual(self.store.postmatch, frozen)
        self.event('MatchStarted', MatchGuid='two')
        self.update(boost=50, guid='two')
        self.assertEqual(self.store.match['players'][0]['BoostCollected'], 0)
        self.assertEqual(self.store.match['players'][0]['BoostZeroTime'], 0)
        self.assertEqual(self.store.postmatch, frozen)

    def test_partial_rosters_and_shared_ids_keep_separate_metrics(self):
        self.update(players=[dict(Name=n, PrimaryId='shared', Boost=0, bHasCar=True) for n in ['A','B']])
        self.now += 1
        self.update(players=[dict(Name='A', PrimaryId='shared', Boost=0, bHasCar=True)])
        self.event('BoostPickup', Player=dict(Name='B'), BoostAmount=12)
        players = {p['Name']:p for p in self.store.match['players']}
        self.assertEqual(players['A']['BoostZeroTime'], 1)
        self.assertEqual(players['B']['BoostZeroTime'], 0)
        self.assertEqual(players['B']['BoostCollected'], 12)
        self.assertEqual(players['A']['BoostCollected'], 0)

    def test_overtime_ad_only_in_first_countdown_and_private_live_game(self):
        self.update(bOvertime=True)
        self.assertEqual(self.store.snapshot()['overtime_remaining'], 0)
        self.event('CountdownBegin')
        self.assertEqual(self.store.snapshot()['overtime_remaining'], 3000)
        self.now += 1
        self.update(bOvertime=True)
        self.assertEqual(self.store.snapshot()['overtime_remaining'], 2000)
        self.event('RoundStarted')
        self.assertEqual(self.store.snapshot()['overtime_remaining'], 0)
        self.event('CountdownBegin')
        self.assertEqual(self.store.snapshot()['overtime_remaining'], 0)
        self.event('MatchCreated')
        self.update(bOvertime=True)
        self.event('CountdownBegin')
        self.assertEqual(self.store.snapshot()['overtime_remaining'], 3000)

    def test_replay_scorer_assist_speed_including_rck(self):
        self.update()
        self.store.config['design'] = 'RCK'
        self.event('GoalScored', Scorer=dict(Name='A', TeamNum=0), Assister=dict(Name=' B '), GoalSpeed=100.5)
        self.event('GoalReplayStart')
        self.assertEqual(self.store.snapshot()['goal_replay'], dict(name='A', team=0, assist_name='B', speed_kmh=101))
        self.event('RoundStarted')
        self.event('GoalScored', Scorer=dict(Name='A'), Assister=None, GoalSpeed=100)
        self.event('GoalReplayStart')
        self.assertEqual(self.store.snapshot()['goal_replay']['assist_name'], '')

    def test_sponsor_profile_roundtrip_and_legacy_styles(self):
        c = normalize_config(dict(sponsor_rotation_count=2, sponsor_interval=12,
            sponsors={'rotation5':dict(name='Five', logo='')}, stats_style='Actual',
            metrics=['BoostCollected','BoostingTime','BoostZeroTime','Demos','DemosReceived']))
        self.assertEqual(c['sponsor_rotation_count'], 5)
        self.assertEqual(c['sponsors']['rotation5']['name'], 'Five')
        self.assertEqual(c['stats_style'], 'Rectángulo')
        self.assertEqual(normalize_config(json.loads(json.dumps(c))), c)
        self.assertEqual(len(normalize_metrics(c['metrics'])), 5)
        with self.assertRaises(ValueError):
            normalize_metrics(c['metrics']+['Score','Goals'])

    def test_compact_design_has_independent_palette_and_positions(self):
        c = normalize_config({})
        c['colors']['pink'] = '#123456'
        c['design'] = 'Compacto'
        compact = normalize_config(switch_design(c, 'rounded'))
        self.assertEqual(compact['x'], 640)
        compact['design'] = 'rounded'
        restored = normalize_config(switch_design(compact, 'Compacto'))
        self.assertEqual(restored['colors']['pink'], '#123456')

    def test_sponsor_server_image_and_preview_preserve_live_state(self):
        data = (Path(__file__).resolve().parents[1]/'vendor/overlay/assets/torneo.png').read_bytes()
        logo = 'data:image/png;base64,'+base64.b64encode(data).decode()
        self.store.config['sponsors']['replay'] = dict(name='Sponsor', logo=logo)
        server = make_server(self.store, dict(fingerprint='test', files={}), 0)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        root = f'http://127.0.0.1:{server.server_port}'
        with urlopen(root+'/preview-state?replay=1') as response:
            state = json.load(response)
        with urlopen(root+state['config']['sponsors']['replay']['logo']) as response:
            self.assertEqual(response.headers['Content-Type'], 'image/png')
            self.assertEqual(response.read(), data)
        self.assertEqual(self.store.config['sponsors']['replay']['logo'], logo)
        with urlopen(root+'/preview-state?overtime=1') as response:
            self.assertEqual(json.load(response)['overtime_remaining'], 3000)
        with urlopen(root+'/assets/patrocinate-aqui.png') as response:
            self.assertEqual(response.status, 200)


if __name__ == '__main__':
    unittest.main()
