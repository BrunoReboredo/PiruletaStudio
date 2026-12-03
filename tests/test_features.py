import copy
import json
from pathlib import Path
import struct
import tempfile
import tkinter as tk
import unittest
from unittest.mock import patch

from app import App
from media import mp4_duration, imported_manifest
from studio import Studio, defaults
from library import clip_keys
from render import renderer_signature


def box(kind, content):
    return struct.pack('>I4s', len(content)+8, kind)+content


def mp4(seconds, codec=b'avc1'):
    mvhd = b'\0'*12+struct.pack('>II', 1000, int(seconds*1000))
    stsd = b'\0'*4+struct.pack('>I', 1)+box(codec, b'\0'*20)
    hdlr = b'\0'*8+b'vide'+b'\0'*12
    mdia = box(b'hdlr', hdlr)+box(b'minf', box(b'stbl', box(b'stsd', stsd)))
    return box(b'ftyp', b'isom\0\0\0\0isomavc1')+box(b'moov', box(b'mvhd', mvhd)+box(b'trak', box(b'mdia', mdia)))


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.now = 0
        self.store = Studio(clock=lambda: self.now)
        self.store.armed = True

    def end_auto(self, bestof=3):
        self.store.config['bestof'] = bestof
        self.store.ingest(dict(Event='MatchEnded', Data=dict(WinnerTeamNum=0, MatchGuid='result')))

    def podium(self, guid='result'):
        self.store.ingest(dict(Event='PodiumStart', Data=dict(MatchGuid=guid)))

    def test_waits_for_podium_then_three_seconds_and_ignores_duplicates(self):
        self.end_auto()
        self.now = 40
        self.store.tick()
        self.assertEqual(self.store.phase, 'game')
        self.podium('old-match')
        self.assertIsNone(self.store.podium_due)
        self.podium()
        self.now = 42.9
        self.podium()
        self.store.tick()
        self.assertEqual(self.store.phase, 'game')
        self.now = 43
        self.store.tick()
        self.assertEqual(self.store.phase, 'stats')
        self.assertEqual(self.store.deadline, 53)

    def test_final_order_waits_for_mvp_then_victory_then_stats(self):
        self.end_auto(bestof=1)
        self.assertEqual(self.store.phase, 'game')
        self.now = 40
        self.store.tick()
        self.assertEqual(self.store.phase, 'game')
        self.podium('old-match')
        self.assertIsNone(self.store.podium_due)
        self.podium()
        self.now = 42.9
        self.store.tick()
        self.assertEqual(self.store.phase, 'game')
        self.podium()
        self.now = 43
        self.store.tick()
        self.assertEqual(self.store.phase, 'victory0')
        self.now = 47
        self.store.tick()
        self.assertEqual(self.store.phase, 'stats')
        self.now = 57
        self.store.tick()
        self.assertEqual(self.store.phase, 'complete')
        self.assertEqual(self.store.history, ['game', 'victory0', 'stats', 'complete'])

    def test_stats_disabled_keeps_mvp_then_full_victory(self):
        self.store.stats_enabled = False
        self.end_auto(bestof=1)
        self.podium()
        self.now = 3
        self.store.tick()
        self.assertEqual(self.store.phase, 'victory0')
        self.now = 7
        self.store.tick()
        self.assertEqual(self.store.phase, 'complete')

    def test_manual_show_hide_reset_and_new_match_cancel_pending_stats(self):
        for action in (lambda: self.store.show_stats(), self.store.hide_stats,
                       self.store.reset_series,
                       lambda: self.store.ingest(dict(Event='MatchStarted', Data={}))):
            self.store.reset_series()
            self.end_auto()
            self.podium()
            action()
            self.assertFalse(self.store.pending_stats)
            self.now += 5
            self.store.tick()
        self.assertEqual(self.store.phase, 'game')

    def test_new_kickoff_packet_cancels_old_podium_wait(self):
        self.end_auto()
        self.podium()
        self.store.ingest(dict(Event='UpdateState', Data=dict(
            Game=dict(TimeSeconds=300, Teams=[dict(Score=0, TeamNum=0), dict(Score=0, TeamNum=1)]),
            Players=[dict(Name='New game', TeamNum=0)])))
        self.now = 5
        self.store.tick()
        self.assertFalse(self.store.pending_stats)
        self.assertEqual(self.store.phase, 'game')

    def test_hide_pending_final_stats_keeps_victory_and_finishes_series(self):
        self.end_auto(bestof=1)
        self.podium()
        self.store.hide_stats()
        self.now = 3
        self.store.tick()
        self.assertEqual(self.store.phase, 'victory0')
        self.now = 7
        self.store.tick()
        self.assertEqual(self.store.phase, 'complete')

    def test_disable_auto_while_waiting_does_not_leave_final_series_in_game(self):
        self.end_auto(bestof=1)
        self.now = 4
        self.store.tick()
        self.store.stats_enabled = False
        self.podium()
        self.now = 7
        self.store.tick()
        self.assertEqual(self.store.phase, 'victory0')
        self.now = 11
        self.store.tick()
        self.assertEqual(self.store.phase, 'complete')

    def test_marker_only_in_game_preserves_pause_and_replay(self):
        s = self.store
        self.assertFalse(s.snapshot()['studio']['gameplay'])
        for event in ('MatchInitialized', 'CountdownBegin', 'RoundStarted'):
            s.ingest(dict(Event=event, Data={}))
            self.assertTrue(s.gameplay)
        for event in ('MatchPaused', 'GoalReplayStart', 'GoalReplayEnd', 'MatchUnpaused'):
            s.ingest(dict(Event=event, Data={}))
            self.assertTrue(s.gameplay)
        self.end_auto()
        self.assertFalse(s.gameplay)
        self.podium()
        self.assertFalse(s.gameplay)
        s.ingest(dict(Event='MatchDestroyed', Data={}))
        self.assertFalse(s.gameplay)

    def test_history_replay_and_public_match_do_not_advance_series(self):
        s=self.store
        s.ingest(dict(Event='ReplayCreated',Data={}))
        s.ingest(dict(Event='UpdateState',Data=dict(Game=dict(PlaylistId=6),Players=[dict(Name='A',TeamNum=0)])))
        self.assertFalse(s.snapshot()['studio']['gameplay'])
        s.ingest(dict(Event='MatchEnded',Data=dict(WinnerTeamNum=0,MatchGuid='replay')))
        self.assertEqual(s.config['teams'][0]['wins'],0)
        s.ingest(dict(Event='MatchCreated',Data={}))
        s.ingest(dict(Event='UpdateState',Data=dict(Game=dict(PlaylistId=13),Players=[dict(Name='A',TeamNum=0)])))
        s.ingest(dict(Event='MatchEnded',Data=dict(WinnerTeamNum=0,MatchGuid='public')))
        self.assertEqual(s.config['teams'][0]['wins'],0)

    def test_goal_replay_speed_is_already_kmh(self):
        store = self.store
        store.transition('game')
        store.playlist_id = 6
        for speed, expected in [(87.3, 87), (100, 100), (112.4, 112), (100.5, 101), (0, 0),
                                (None, None), (-1, None), (float('nan'), None), (float('inf'), None), (True, None)]:
            with self.subTest(speed=speed):
                store.ingest(dict(Event='RoundStarted', Data={}))
                store.ingest(dict(Event='GoalScored', Data=dict(GoalSpeed=speed, Scorer=dict(Name='Piru', TeamNum=0))))
                store.ingest(dict(Event='GoalReplayStart', Data={}))
                self.assertEqual(store.snapshot()['goal_replay']['speed_kmh'], expected)
                store.ingest(dict(Event='GoalScored', Data=dict(GoalSpeed=2, Scorer=dict(Name='Other', TeamNum=1))))
                self.assertEqual(store.snapshot()['goal_replay']['speed_kmh'], expected)

    def test_goal_curtain_deduplicates_replays_and_survives_final_goal(self):
        s=self.store
        s.config.update(bestof=1,show_events=True)
        s.transition('game')
        s.ingest(dict(Event='UpdateState',Data=dict(MatchGuid='one',Game=dict(PlaylistId=6),Players=[])))
        def event(name, **data):s.ingest(dict(Event=name,Data=data))
        event('GoalScored',Scorer=dict(TeamNum=1))
        event('GoalScored',Scorer=dict(TeamNum=1))
        self.assertEqual(s.snapshot()['goal_effect']['id'],1)
        event('GoalReplayStart')
        event('GoalScored')
        event('GoalReplayEnd')
        event('GoalScored')
        self.assertEqual(s.goal_sequence,1)
        event('RoundStarted')
        event('GoalScored')
        self.assertEqual(s.goal_sequence,2)
        event('MatchEnded',WinnerTeamNum=0,MatchGuid='one')
        self.assertEqual(s.phase,'game')
        self.assertTrue(s.snapshot()['overlay_visible'])
        self.now=3
        s.tick()
        self.assertFalse(s.snapshot()['overlay_visible'])

    def test_early_podium_uses_configured_delay_before_victory(self):
        s=self.store
        s.config.update(bestof=1,mvp_delay=5)
        s.ingest(dict(Event='UpdateState',Data=dict(MatchGuid='one',Game={},Players=[])))
        self.now=1
        s.ingest(dict(Event='PodiumStart',Data=dict(MatchGuid='one')))
        self.now=2
        s.ingest(dict(Event='MatchEnded',Data=dict(WinnerTeamNum=0,MatchGuid='one')))
        self.now=5.9;s.tick();self.assertEqual(s.phase,'game')
        self.now=6;s.tick();self.assertEqual(s.phase,'victory0')
        self.now=10;s.tick();self.assertEqual(s.phase,'stats')

    def test_swapped_team_plays_its_original_prepared_victory(self):
        s = self.store
        s.config['bestof'] = 1
        original = s.config['teams'][0]['name']
        s.swap_marker_sides()
        self.assertEqual(s.config['teams'][1]['name'], original)
        s.finish(1)
        self.assertEqual(s.phase, 'victory0')

    def test_imported_victory_duration_precedes_ten_second_stats(self):
        s = self.store
        s.config['bestof'] = 1
        s.scene_seconds = dict(pre=20, victory0=7.5, victory1=9)
        s.finish(0)
        self.now = 7.4
        s.tick()
        self.assertEqual(s.phase, 'victory0')
        self.now = 7.5
        s.tick()
        self.assertEqual(s.phase, 'stats')
        self.assertEqual(s.deadline, 17.5)
        self.now = 17.5
        s.tick()
        self.assertEqual(s.phase, 'complete')

    def test_manual_stats_can_be_kept_and_hidden_without_editing_result(self):
        s = self.store
        s.finish(0)
        result = copy.deepcopy(s.postmatch)
        s.show_stats()
        self.now = 100
        s.tick()
        self.assertEqual(s.phase, 'stats')
        self.assertIsNone(s.deadline)
        s.hide_stats()
        self.assertEqual(s.phase, 'game')
        self.assertEqual(s.postmatch, result)

    def test_hide_stats_does_not_cut_victory(self):
        self.store.config['bestof'] = 1
        self.store.finish(0)
        self.store.hide_stats()
        self.assertEqual(self.store.phase, 'victory0')

    def test_optional_stats_off_keeps_victory(self):
        s = self.store
        s.stats_enabled = False
        s.config['bestof'] = 1
        s.finish(0)
        self.assertEqual(s.phase, 'victory0')
        self.now = 4
        s.tick()
        self.assertEqual(s.phase, 'complete')

    def test_disabling_api_wins_still_allows_manual_wins(self):
        s = self.store
        s.config['auto_series'] = False
        s.ingest(dict(Event='MatchEnded', Data=dict(WinnerTeamNum=0, MatchGuid='api')))
        self.assertEqual(s.config['teams'][0]['wins'], 0)
        s.manual_next()
        s.finish(0)
        self.assertEqual(s.config['teams'][0]['wins'], 1)

    def test_reset_preserves_design_and_clears_old_result(self):
        s = self.store
        s.config.update(opacity=73, custom_css='.name{color:red}')
        s.finish(0, 'old')
        s.reset_series()
        self.assertEqual(s.config['opacity'], 73)
        self.assertIsNone(s.postmatch)
        self.assertEqual(s.config['teams'][0]['wins'], 0)
        self.assertFalse(s.finish(0, 'old'))


class MediaTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def write(self, name, seconds, codec=b'avc1'):
        path = self.root/name
        path.write_bytes(mp4(seconds, codec))
        return path

    def test_read_duration_without_blender(self):
        self.assertEqual(mp4_duration(self.write('video.mp4', 7.25)), 7.25)

    def test_reject_invalid_and_unsupported_videos(self):
        for name, seconds, codec in (('bad.mp4', 0, b'avc1'), ('hevc.mp4', 8, b'hvc1'), ('text.txt', 8, b'avc1')):
            with self.assertRaises(ValueError):
                mp4_duration(self.write(name, seconds, codec))
        broken = self.root/'broken.mp4'
        broken.write_bytes(b'not a video')
        with self.assertRaises(ValueError):
            mp4_duration(broken)

    def test_manual_manifest_requires_all_three_and_tracks_durations(self):
        files = {k: str(self.write(k+'.mp4', seconds)) for k,seconds in [('pre', 13), ('victory0', 6), ('victory1', 8)]}
        manifest = imported_manifest('teams', files)
        self.assertEqual(manifest['source'], 'manual')
        self.assertEqual(manifest['durations'], dict(pre=13, victory0=6, victory1=8))
        with self.assertRaises(ValueError):
            imported_manifest('teams', {'pre': files['pre']})


class DesktopIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.mock_connection = patch('app.GameConnection', autospec=True)
        self.connection = self.mock_connection.start()
        self.addCleanup(self.mock_connection.stop)
        warning_patch = patch('app.messagebox.showwarning')
        warning_patch.start()
        self.addCleanup(warning_patch.stop)
        self.opening_patch = patch('app.App.choose_opening', return_value='pre')
        self.opening_patch.start()
        self.addCleanup(self.opening_patch.stop)
        self.root = tk.Tk()
        self.root.withdraw()
        self.app = App(self.root, library_dir=Path(self.temp.name)/'biblioteca')
        self.addCleanup(self.app.close)
        p = defaults()
        p['opening_mode'] = 'Ambos'
        logo = Path(__file__).resolve().parents[1]/'vendor/overlay/assets/torneo.png'
        for i, team in enumerate(p['teams']):
            team.update(name=f'Team {i}', short=f'T{i}', logo=str(logo))
        self.app.populate(p)
        self.app.configure()
        self.app.marker.format_var.set('BO5')
        self.app.marker.change_format()

    def test_empty_marker_defaults_and_live_setup_team_sync(self):
        self.app.populate(defaults())
        self.app.fields[0]['name'].set('Club nuevo')
        self.app.fields[0]['short'].set('CN')
        self.app.fields[0]['color'].set('#123456')
        self.app.fields[0]['logo'].set(str(Path(__file__).resolve().parents[1]/'vendor/overlay/assets/torneo.png'))
        self.app.sync_marker_teams()
        self.assertEqual(self.app.marker.team_vars[0]['name'].get(), 'Club nuevo')
        self.assertEqual(self.app.store.config['teams'][0]['short'], 'CN')
        self.assertTrue(self.app.store.config['teams'][0]['logo'].startswith('data:image/png'))
        self.assertEqual(self.app.store.config['colors']['pink'], '#123456')
        self.app.store.config.update(event='', round='', format_selected=False)
        self.app.marker.sync()
        self.assertEqual(self.app.marker.format_var.get(), '')
        self.assertEqual(self.app.marker.vars['event'].get(), '')
        self.assertEqual(self.app.marker.vars['round'].get(), '')
        self.assertEqual(self.app.marker.apply_button.pack_info()['side'], 'right')
        # Drafts of the next series must not overwrite teams currently on air.
        self.app.store.armed=True
        self.app.fields[0]['name'].set('Borrador siguiente')
        self.app.sync_marker_teams()
        self.assertEqual(self.app.store.config['teams'][0]['name'], 'Club nuevo')

    def test_selected_format_updates_profile_and_render_identity(self):
        from studio import fingerprint
        self.app.store.config['format_selected'] = False
        self.app.media['files'] = {}
        with patch.object(self.app, 'error') as error, patch.object(self.app, 'choose_opening') as opening:
            self.app.start()
            error.assert_called_once()
            opening.assert_not_called()
        self.app.marker.format_var.set('BO3')
        self.app.marker.change_format()
        self.assertEqual(self.app.profile['bestof'], 3)
        self.assertTrue(self.app.store.config['format_selected'])
        self.assertIn(fingerprint(self.app.profile), self.app.profile_fingerprints)

    def test_no_central_comparison_is_independent_and_normalized(self):
        from vendor.overlay.app import normalize_config
        self.app.post_comparison.set('No mostrar')
        self.app.apply_post_comparison()
        self.assertEqual(self.app.store.config['team_mode'], 'none')
        self.app.prematch_panel.pre_comparison.set('No mostrar')
        self.assertTrue(self.app.prematch_panel.apply())
        self.assertEqual(self.app.store.config['pre_team_mode'], 'none')
        config = normalize_config(self.app.store.config)
        self.assertEqual(config['pre_team_mode'], 'none')
        self.assertEqual(config['team_mode'], 'none')
        self.app.post_comparison.set('Totales')
        self.app.apply_post_comparison()
        self.assertEqual(self.app.store.config['team_mode'], 'total')
        self.assertEqual(self.app.store.config['pre_team_mode'], 'none')

    def test_setup_tab_contains_animation_settings_and_manual_field_only_works(self):
        self.assertIn('Configuración de la serie',self.app.tabs.tab(self.app.setup_tab,'text'))
        self.assertTrue(str(self.app.victory_text).startswith(str(self.app.setup)))
        self.assertEqual(self.app.collect()['opening_mode'],'Ambos')
        self.app.vars['opening_mode'].set('Campo')
        self.app.vars['field_title_align'].set('Izquierda')
        self.app.vars['field_title_style'].set('Normal')
        self.assertEqual(self.app.collect()['field_title_align'],'left')
        self.assertEqual(self.app.collect()['field_title_style'],'regular')
        for key in ('field','victory0','victory1'):
            path=Path(self.temp.name)/(key+'.mp4');path.write_bytes(mp4(15 if key=='field' else 4))
            self.app.video_fields[key].set(str(path))
        self.app.use_manual_videos()
        self.assertEqual(set(self.app.media['files']),{'field','victory0','victory1'})
        with patch.object(self.app,'choose_opening',return_value='field'),patch('app.messagebox.showwarning') as warning:
            self.app.start()
        warning.assert_called_once()
        self.assertEqual(self.app.store.phase,'field')
        self.assertTrue(self.app.store.armed)

    def test_overlay_sponsor_sides_and_abbreviations_are_preserved(self):
        from vendor.overlay.app import normalize_config
        marker=self.app.marker
        marker.vars['sponsor_rotation_side'].set('Ambos')
        marker.vars['sponsor_replay_side'].set('Izquierda')
        marker.vars['sponsor_overtime_side'].set('Derecha')
        marker.team_vars[0]['abbreviation'].set('CLUB')
        self.assertTrue(marker.apply())
        c=normalize_config(self.app.store.config)
        self.assertEqual(c['sponsor_rotation_side'],'Ambos')
        self.assertEqual(c['sponsor_replay_side'],'Izquierda')
        self.assertEqual(c['teams'][0]['abbreviation'],'CLUB')
        self.assertFalse(hasattr(marker,'series_hint'))

    def test_field_text_and_victory_text_are_independent(self):
        import field
        before=clip_keys(self.app.profile, 'renderer', 'field-renderer')
        self.app.vars['field_title'].set('Liga especial')
        self.app.vars['field_subtitle'].set('Final de temporada')
        self.app.vars['stadium'].set('Mannfield')
        self.app.change_stadium()
        profile=self.app.profile
        self.assertEqual(field.project(profile)['variables']['torneo'], 'Liga especial')
        self.assertEqual(field.project(profile)['variables']['ronda'], 'Final de temporada')
        after=clip_keys(profile, 'renderer', 'field-renderer')
        self.assertNotEqual(before['field'],after['field'])
        self.assertEqual({k:v for k,v in before.items() if k!='field'}, {k:v for k,v in after.items() if k!='field'})
        self.app.vars['victory_header'].set('Campeones de liga')
        self.app.change_victory_header()
        victory=clip_keys(self.app.profile, 'renderer', 'field-renderer')
        self.assertEqual(victory['field'],after['field'])
        self.assertEqual(victory['pre'],after['pre'])
        self.assertNotEqual(victory['victory0'],after['victory0'])
        self.assertNotEqual(victory['victory1'],after['victory1'])

    def test_marker_options_update_the_shared_output(self):
        marker = self.app.marker
        marker.vars['font'].set('Impact')
        marker.vars['scale'].set('120')
        marker.vars['show_players'].set(False)
        marker.panel_color_vars['boost0'].set('Equipo A')
        marker.vars['stats_style'].set('Barra compacta')
        marker.sponsor_vars['rotation1'][0].set('Patrocinador de prueba')
        self.assertTrue(marker.apply())
        config = self.app.store.snapshot()['config']
        self.assertEqual(config['font'], 'Impact')
        self.assertFalse(config['show_players'])
        self.assertEqual(config['panel_colors']['boost0'], 'pink')
        self.assertEqual(config['stats_style'], 'Barra compacta')
        self.assertEqual(config['sponsors']['rotation1']['name'], 'Patrocinador de prueba')
        self.assertEqual([marker.design_tabs.tab(t, 'text') for t in marker.design_tabs.tabs()],
                         ['Ajustes', 'Elementos', 'Diseño', 'Cámaras', 'Publicidad'])
        self.assertEqual(config['teams'][0]['short'], 'T0')
        self.connection.assert_called_once()
        self.connection.return_value.connect.assert_called_once()

    def test_marker_uses_setup_profile_without_its_own_profile_buttons(self):
        def buttons(widget):
            return [child for child in widget.winfo_children() if child.winfo_class() == 'TButton'] + [b for child in widget.winfo_children() for b in buttons(child)]
        labels = [str(button['text']) for button in buttons(self.app.marker.design_tabs.master)]
        self.assertNotIn('Guardar perfil…', labels)
        self.assertNotIn('Cargar perfil…', labels)
        profile = copy.deepcopy(self.app.profile)
        profile['teams'][0].update(name='Nuevo club', short='NCL', color='#123456')
        profile['marker_settings'] = dict(sponsor_rotation_side='Ambos', sponsor_replay_side='Izquierda',
            font='Verdana', colors=dict(pink='#ffffff', coral='#abcdef'),
            teams=[dict(name='No sustituir')], bestof='1')
        filename = Path(self.temp.name)/'equipos.json'
        filename.write_text(json.dumps(profile), encoding='utf-8')
        with patch('app.filedialog.askopenfilename', return_value=str(filename)):
            self.app.load()
        self.app.configure()
        config = self.app.store.config
        self.assertEqual(config['teams'][0]['name'], 'Nuevo club')
        self.assertEqual(config['teams'][0]['short'], 'NCL')
        self.assertTrue(config['teams'][0]['logo'].startswith('data:image/'))
        self.assertEqual(config['colors']['pink'], '#123456')
        self.assertEqual(self.app.marker.team_vars[0]['name'].get(), 'Nuevo club')
        self.assertEqual(config['sponsor_rotation_side'], 'Ambos')
        self.assertEqual(config['sponsor_replay_side'], 'Izquierda')
        self.assertEqual(config['colors']['coral'], '#abcdef')
        saved=Path(self.temp.name)/'guardado.json'
        with patch('app.filedialog.asksaveasfilename', return_value=str(saved)):
            self.app.save()
        self.assertEqual(json.loads(saved.read_text('utf-8'))['marker_settings']['sponsor_rotation_side'], 'Ambos')

    def test_prematch_picker_is_visible_and_applies_independently(self):
        panel = self.app.prematch_panel
        notebook = panel.prematch_notebook
        self.assertEqual(notebook.tab(notebook.select(), 'text'), 'Datos a mostrar')
        before = list(self.app.store.config['metrics'])
        chosen = self.app.store.config['pre_metrics']
        removed = chosen[0]
        panel.pre_metric_vars[removed].set(False)
        panel.toggle_pre_metric(removed)
        self.assertNotIn(removed, self.app.store.config['pre_metrics'])
        self.assertEqual(self.app.store.config['metrics'], before)
        self.assertEqual(json.loads(panel.path.read_text('utf-8'))['pre_metrics'], self.app.store.config['pre_metrics'])
        order = list(self.app.store.config['pre_metrics'])
        panel.pre_metric_order.selection_set(0)
        panel.move_pre_metric(1)
        self.assertEqual(self.app.store.config['pre_metrics'][:2], order[1::-1])
        # Restore default six and reject adding a seventh through the picker.
        panel.restore({'pre_metrics': ['Goals','Assists','Shots','Saves','Wins','Losses']})
        extra = 'Ranking'
        panel.pre_metric_vars[extra].set(True)
        panel.toggle_pre_metric(extra)
        self.assertEqual(len(self.app.store.config['pre_metrics']), 6)
        self.assertNotIn(extra, self.app.store.config['pre_metrics'])
        panel.restore({'pre_metrics': ['Goals']})
        panel.pre_metric_vars['Goals'].set(False)
        panel.toggle_pre_metric('Goals')
        self.assertEqual(self.app.store.config['pre_metrics'], ['Goals'])

    def test_completed_series_returns_to_empty_setup_once(self):
        app = self.app
        app.store.config['bestof'] = 1
        app.store.armed = True
        app.store.finish(0)
        app.store.transition('complete')
        app.tick()
        self.assertEqual(app.tabs.select(), str(app.setup_tab))
        self.assertIsNone(app.profile)
        self.assertFalse(app.store.armed)
        self.assertEqual(str(app.start_button['state']), 'disabled')
        self.assertEqual(app.store.config['teams'][0]['wins'], 1)
        for fields in app.fields:
            self.assertTrue(all(not v.get() for v in fields.values()))
        app.fields[0]['name'].set('Siguiente equipo')
        app.tick()
        self.assertEqual(app.fields[0]['name'].get(), 'Siguiente equipo')
        self.assertIn('finalizada', app.note.get())

    def test_marker_visibility_uses_check_images(self):
        self.assertEqual(len(self.root.marker_check_images), 2)
        self.assertEqual(self.root.marker_check_images[1].get(7, 12), (255, 255, 255))
        def checks(widget):
            return [child for child in widget.winfo_children() if child.winfo_class() == 'TCheckbutton'] + [c for child in widget.winfo_children() for c in checks(child)]
        checkboxes = checks(self.app.marker.design_tabs)
        self.assertTrue(checkboxes)
        self.assertTrue(all(c['style'] == 'Marker.TCheckbutton' for c in checkboxes))

    def test_marker_defaults_and_legacy_brand_settings(self):
        from vendor.overlay.app import normalize_config
        config = self.app.store.config
        self.assertEqual((config['design'], config['font']), ('rounded', 'Verdana'))
        legacy = normalize_config(dict(design='angular', font='Arial', show_brand=True,
                                       brand_logo='old logo', panels={'brand': [820, 154, 100]}))
        self.assertEqual((legacy['design'], legacy['font']), ('angular', 'Arial'))
        self.assertNotIn('show_brand', legacy)
        self.assertNotIn('brand_logo', legacy)
        self.assertNotIn('brand', legacy['panels'])

    def test_marker_hex_color_preserves_animation_profile(self):
        profile = copy.deepcopy(self.app.profile)
        before = clip_keys(profile, renderer_signature())
        marker = self.app.marker
        marker.color_vars['pink'].set('00ff00')
        self.assertTrue(marker.apply())
        self.assertEqual(marker.color_vars['pink'].get(), '#00FF00')
        marker.color_vars['pink'].set('zzzzzz')
        with patch('vendor.overlay.app.messagebox.showerror'):
            self.assertFalse(marker.apply())
        self.assertEqual(self.app.store.config['colors']['pink'], '#00FF00')
        self.assertEqual(self.app.profile, profile)
        self.assertEqual(clip_keys(self.app.profile, renderer_signature()), before)

    def test_field_opening_uses_manual_video_and_keeps_series_flow(self):
        for key, seconds in [('field',12),('pre',13),('victory0',4),('victory1',4)]:
            video = Path(self.temp.name)/(key+'.mp4')
            video.write_bytes(mp4(seconds))
            self.app.video_fields[key].set(str(video))
        self.app.use_manual_videos()
        with patch('app.App.choose_opening', return_value='field'):
            self.app.start()
        self.assertEqual(self.app.store.phase, 'field')
        store = self.app.store
        self.assertEqual(store.scene_seconds['field'], 12)
        with patch.object(store, 'clock', return_value=store.deadline - 0.01):
            store.tick()
        self.assertEqual(store.phase, 'field')
        with patch.object(store, 'clock', return_value=store.deadline):
            store.tick()
        self.assertTrue(store.snapshot()['studio']['field_opening_elapsed'])
        store.start('field')
        store.duration('cut')
        self.assertFalse(store.snapshot()['studio']['field_opening_elapsed'])
        self.assertEqual(self.app.store.phase, 'game')
        self.app.store.config['bestof'] = 1
        self.app.store.ingest(dict(Event='MatchEnded', Data=dict(WinnerTeamNum=0,MatchGuid='final')))
        self.assertEqual(self.app.store.pending_victory,'victory0')

    def test_manual_camera_modes_are_exclusive(self):
        marker = self.app.marker
        marker.vars['show_players_cameras'].set(True)
        marker.change_camera_mode('show_players_cameras')
        self.assertTrue(self.app.store.config['show_players_cameras'])
        marker.vars['show_stats_camera'].set(True)
        marker.change_camera_mode('show_stats_camera')
        self.assertTrue(self.app.store.config['show_stats_camera'])
        self.assertFalse(marker.vars['show_players_cameras'].get())
        self.assertFalse(self.app.store.config['show_players_cameras'])

    def test_replay_camera_timer_and_hidden_graphics_signal(self):
        store = self.app.store
        store.armed = True
        store.transition('game')
        store.playlist_id = 6
        store.config['auto_replay_cameras'] = True
        store.config['show_goal_replay'] = False
        store.last_goal = dict(name='Player', team=0, speed_kmh=100)
        store.ingest(dict(Event='GoalReplayStart', Data={}))
        self.assertTrue(store.snapshot()['goal_replay_active'])
        with patch.object(store, 'clock', return_value=100):
            store.ingest(dict(Event='GoalReplayEnd', Data={}))
            self.assertEqual(store.snapshot()['auto_camera_remaining'], 6500)
            self.assertFalse(store.snapshot()['goal_replay_active'])
        with patch.object(store, 'clock', return_value=106.6):
            self.assertEqual(store.snapshot()['auto_camera_remaining'], 0)

    def test_marker_settings_clear_and_bo4_slots(self):
        marker = self.app.marker
        self.assertEqual(marker.design_tabs.tab(0, 'text'), 'Ajustes')
        marker.format_var.set('BO4')
        marker.change_format()
        self.assertEqual(self.app.store.snapshot()['series']['slots'], 4)
        marker.clear_teams()
        self.assertTrue(all(not t['name'] and not t['logo'] for t in self.app.store.config['teams']))
        self.assertTrue(self.app.profile['teams'][0]['name'])

    def test_prematch_stays_until_opening_is_confirmed(self):
        from vendor.overlay.app import normalize_config
        from vendor.postmatch.prematch import source_signature
        store = self.app.store
        store.config = normalize_config({**store.config, 'pre_metrics': ['Shots'],
            'database': dict(provider='SQLite', location='fixture.db', team_names=['Alpha', 'Beta'])})
        store.prematch_data = dict(headers=['Team', 'Shots'], rows=[dict(Team='Alpha', Shots=10), dict(Team='Beta', Shots=8)])
        store.prematch_source = source_signature(store.config['database'])
        self.app.prematch_panel.sync()
        for key, seconds in [('field', 15), ('pre', 13), ('victory0', 4), ('victory1', 4)]:
            video = Path(self.temp.name)/(key+'.mp4')
            video.write_bytes(mp4(seconds))
            self.app.video_fields[key].set(str(video))
        self.app.use_manual_videos()
        self.assertEqual(store.phase, 'complete')
        self.app.start()
        self.assertEqual(store.snapshot()['studio']['phase'], 'prematch')
        self.assertTrue(self.app.awaiting_opening)
        with patch('app.App.choose_opening', return_value=None):
            self.app.start()
        self.assertEqual(store.snapshot()['studio']['phase'], 'prematch')
        self.assertTrue(store.prematch_consumed)
        with patch('app.App.choose_opening', return_value='field'):
            self.app.start()
        self.assertEqual(store.phase, 'field')
        self.assertTrue(store.prematch_consumed)
        self.assertIsNone(store.snapshot()['prematch'])
        self.assertEqual([self.app.statistics_tabs.tab(i, 'text') for i in range(2)], ['Prepartido', 'Postpartido'])

    def test_database_connect_automatically_shows_waiting_prematch(self):
        import sqlite3
        import time
        path = Path(self.temp.name)/'source.db'
        conn = sqlite3.connect(path)
        try:
            conn.execute('CREATE TABLE stats (Team TEXT, Shots INTEGER)')
            conn.executemany('INSERT INTO stats VALUES (?, ?)', [('Alpha', 10), ('Beta', 8)])
            conn.commit()
        finally:
            conn.close()
        self.app.store.begin_prematch()
        self.app.prematch_panel.restore(dict(database=dict(provider='SQLite', location=str(path),
            query='SELECT * FROM stats', team_names=['Alpha', 'Beta'], event='Liga', round='Final'), pre_metrics=['Shots']))
        timeout = time.monotonic()+15
        while self.app.store.phase != 'prematch' and time.monotonic() < timeout:
            self.root.update()
            time.sleep(0.02)
        self.assertEqual(self.app.store.phase, 'prematch')
        self.assertTrue((self.app.library.root/'prepartido.json').is_file())
        self.assertEqual(self.app.store.snapshot()['prematch']['config']['teams'][0]['name'], 'Alpha')

    def test_prematch_button_shows_and_hides_without_timer(self):
        from vendor.overlay.app import normalize_config
        from vendor.postmatch.prematch import source_signature
        store = self.app.store
        store.config = normalize_config({**store.config, 'pre_metrics': ['Shots'],
            'database': dict(provider='SQLite', location='fixture.db', team_names=['Alpha', 'Beta'])})
        store.prematch_data = dict(headers=['Team', 'Shots'], rows=[dict(Team='Alpha', Shots=10), dict(Team='Beta', Shots=8)])
        store.prematch_source = source_signature(store.config['database'])
        panel = self.app.prematch_panel
        panel.sync()
        store.armed = True
        store.transition('game')
        panel.toggle_button.invoke()
        self.assertEqual(panel.toggle_button['text'], 'Ocultar prepartido')
        self.assertEqual(store.snapshot()['studio']['phase'], 'prematch')
        self.assertIsNone(store.snapshot()['studio']['remaining'])
        panel.toggle_button.invoke()
        self.assertEqual(panel.toggle_button['text'], 'Mostrar prepartido')
        self.assertEqual(store.snapshot()['studio']['phase'], 'game')

    def test_stats_picker_rejects_seventh_and_preserves_one_minimum(self):
        with patch.object(self.app,'error') as error:
            self.app.metric_vars['Touches'].set(True)
            self.app.toggle_metric('Touches')
            error.assert_called_once()
        self.assertEqual(len(self.app.store.config['metrics']),6)
        self.assertFalse(self.app.metric_vars['Touches'].get())
        self.app.store.config['metrics']=['BoostUsed']
        self.app.refresh_metric_controls()
        with patch.object(self.app,'error') as error:
            self.app.metric_vars['BoostUsed'].set(False)
            self.app.toggle_metric('BoostUsed')
            error.assert_called_once()
        self.assertEqual(self.app.store.config['metrics'],['BoostUsed'])

    def test_user_videos_enable_start_and_use_their_duration(self):
        for key, seconds in [('pre', 22), ('victory0', 6), ('victory1', 8)]:
            path = Path(self.temp.name)/(key+'.mp4')
            path.write_bytes(mp4(seconds))
            self.app.video_fields[key].set(str(path))
        with patch('app.prepare') as blender:
            self.app.use_manual_videos()
            blender.assert_not_called()
        self.assertEqual(str(self.app.start_button.cget('state')), 'normal')
        self.app.start()
        self.assertEqual(self.app.store.phase, 'pre')
        self.assertEqual(self.app.store.scene_seconds['pre'], 22)

    def test_stats_controls_leave_result_read_only(self):
        self.app.store.finish(0)
        result = copy.deepcopy(self.app.store.postmatch)
        self.app.show_statistics(False)
        self.assertEqual(self.app.store.phase, 'stats')
        self.assertIsNone(self.app.store.deadline)
        self.app.store.hide_stats()
        self.assertEqual(self.app.store.postmatch, result)
        self.assertFalse(hasattr(self.app, 'player_rows'))

    def test_same_series_recovers_all_videos_without_rendering(self):
        from field import signature
        keys = clip_keys(self.app.profile, renderer_signature(), signature())
        for key, duration in [('field',15),('pre', 13), ('victory0', 2), ('victory1', 2)]:
            video = Path(self.temp.name)/(key+'.mp4')
            video.write_bytes(mp4(duration))
            self.app.library.save_clip(keys[key], video, dict(engine='EEVEE', kind=key))
        with patch('app.prepare') as renderer:
            self.app.configure()
            renderer.assert_not_called()
        self.assertEqual(str(self.app.start_button.cget('state')), 'normal')
        self.assertEqual(self.app.media['source'], 'library')
        self.app.start()
        self.assertEqual(self.app.store.phase, 'pre')
        self.assertEqual(self.app.store.scene_seconds['pre'], 13)


if __name__ == '__main__':
    unittest.main()
