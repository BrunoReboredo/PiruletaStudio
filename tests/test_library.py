import json
import copy
from pathlib import Path
import shutil
import tempfile
import threading
import unittest
from unittest.mock import patch

from library import Library, clip_keys
from render import prepare
from studio import defaults, validate
from test_features import mp4


class LibraryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.library = Library(self.root/'biblioteca')
        self.profile = defaults()
        self.profile['opening_mode'] = 'Ambos'
        logo = self.root/'logo.png'
        shutil.copyfile(Path(__file__).resolve().parents[1]/'vendor/overlay/assets/torneo.png', logo)
        for i, team in enumerate(self.profile['teams']):
            team.update(name='Team '+str(i), short='T'+str(i), logo=str(logo))
        executable = self.root/'blender.exe'
        executable.write_bytes(b'fixture')
        self.profile['blender'] = str(executable)
        self.signature = patch('render.renderer_signature', return_value='template-v1')
        self.signature.start()
        self.addCleanup(self.signature.stop)
        def renderer(blender, config, folder, cancelled):
            for scene in config['render_clips']:
                (folder/(scene+'.mp4')).write_bytes(mp4(13 if scene == 'Prepartido' else 4))
        self.runner_patch = patch('render.run_job', side_effect=renderer)
        self.runner = self.runner_patch.start()
        self.addCleanup(self.runner_patch.stop)
        def field_renderer(profile, folder, report, cancelled):
            path = folder/'Apertura.mp4'
            path.write_bytes(mp4(15))
            return path
        self.field_patch = patch('render.field.render', side_effect=field_renderer)
        self.field_runner = self.field_patch.start()
        self.addCleanup(self.field_patch.stop)

    def prepare(self, profile=None):
        return prepare(profile or self.profile, self.root/'renders', lambda msg: None,
                       threading.Event(), library_dir=self.library.root)

    def test_cars_only_skips_field_and_delivers_three_mp4(self):
        self.profile['opening_mode']='Coches'
        result=self.prepare()
        self.field_runner.assert_not_called()
        self.assertEqual(set(result['files']),{'pre','victory0','victory1'})
        self.assertEqual(self.runner.call_args.args[1]['render_clips'],['Prepartido','Victoria_A','Victoria_B'])
        again=self.prepare()
        self.assertEqual(len(again['reused']),3)

    def test_field_only_reuses_winners_without_rendering_cars_intro(self):
        self.profile['opening_mode']='Coches'
        self.prepare()
        self.runner.reset_mock();self.field_runner.reset_mock()
        self.profile['opening_mode']='Campo'
        self.profile['blender']=str(self.root/'not-installed.exe')
        result=self.prepare()
        self.runner.assert_not_called();self.field_runner.assert_called_once()
        self.assertEqual(set(result['files']),{'field','victory0','victory1'})
        self.assertEqual(set(result['reused']),{'victory0','victory1'})

    def test_field_logo_survives_original_deletion_and_only_invalidates_field(self):
        self.profile['field_logo']=self.profile['teams'][0]['logo']
        imported=self.library.import_profile(self.profile)
        self.assertTrue(Path(imported['field_logo']).is_file())
        before=clip_keys(imported,'renderer','field')
        changed=dict(imported,field_title_size=130,field_relief=False)
        after=clip_keys(changed,'renderer','field')
        self.assertNotEqual(before['field'],after['field'])
        self.assertEqual(before['pre'],after['pre'])
        self.assertEqual(before['victory0'],after['victory0'])

    def test_assets_deduplicate_by_content_and_survive_original_removal(self):
        self.profile['teams'][0].update(skin=self.profile['teams'][0]['logo'], skin_confirmed='Octane')
        saved = self.library.import_profile(validate(self.profile))
        renamed = self.root/'renamed.png'
        shutil.copyfile(self.profile['teams'][0]['logo'], renamed)
        self.assertEqual(self.library.store_asset(renamed, 'logos'), saved['teams'][0]['logo'])
        self.assertEqual(len(list((self.library.root/'logos').iterdir())), 1)
        self.assertEqual(len(list((self.library.root/'calcomanias').iterdir())), 1)
        Path(self.profile['teams'][0]['logo']).unlink()
        renamed.unlink()
        validate(saved)

    def test_filename_model_detection_survives_storage(self):
        skin = self.root/'Octane.png'
        shutil.copyfile(self.profile['teams'][0]['logo'], skin)
        self.profile['teams'][0]['skin'] = str(skin)
        saved = self.library.import_profile(validate(self.profile))
        self.assertEqual(saved['teams'][0]['skin_confirmed'], 'Octane')
        validate(saved)

    def test_second_request_renders_nothing_even_with_different_file_names(self):
        first = self.prepare()
        self.assertEqual(self.runner.call_count, 1)
        other = copy.deepcopy(self.profile)
        renamed = self.root/'another-logo.png'
        shutil.copyfile(other['teams'][0]['logo'], renamed)
        for team in other['teams']:
            team['logo'] = str(renamed)
        self.runner.reset_mock()
        second = self.prepare(other)
        self.runner.assert_not_called()
        self.assertEqual(set(second['reused']), {'field','pre', 'victory0', 'victory1'})
        self.assertNotEqual(first['files']['pre'], second['files']['pre'])

    def test_only_changed_team_and_pre_match_are_regenerated(self):
        self.prepare()
        changed = copy.deepcopy(self.profile)
        changed['teams'][0]['color'] = '#123456'
        self.runner.reset_mock()
        result = self.prepare(changed)
        self.assertEqual(self.runner.call_count, 1)
        self.assertEqual(set(result['reused']), {'field','victory1'})
        self.assertEqual(self.runner.call_args.args[1]['render_clips'], ['Prepartido', 'Victoria_A'])

    def test_team_swap_reuses_both_victories(self):
        self.prepare()
        swapped = copy.deepcopy(self.profile)
        swapped['teams'].reverse()
        self.runner.reset_mock()
        result = self.prepare(swapped)
        self.assertEqual(self.runner.call_count, 1)
        self.assertEqual(set(result['reused']), {'victory0', 'victory1'})

    def test_engine_changes_do_not_reuse_different_quality(self):
        self.prepare()
        cycles = copy.deepcopy(self.profile)
        cycles['render_engine'] = 'CYCLES'
        self.runner.reset_mock()
        result = self.prepare(cycles)
        self.assertEqual(self.runner.call_count, 1)
        self.assertEqual(result['reused'], ['field'])
        self.assertTrue(all(call.args[1]['engine'] == 'CYCLES' for call in self.runner.call_args_list))

    def test_corrupt_cached_video_is_regenerated(self):
        self.prepare()
        key = clip_keys(self.profile, 'template-v1')['victory0']
        (self.library.root/'videos'/key/'video.mp4').write_bytes(b'broken')
        self.runner.reset_mock()
        result = self.prepare()
        self.assertEqual(self.runner.call_count, 1)
        self.assertEqual(set(result['reused']), {'field','pre', 'victory1'})

    def test_full_cache_does_not_require_installed_blender(self):
        self.prepare()
        self.profile['blender'] = str(self.root/'missing-blender.exe')
        self.runner.reset_mock()
        result = self.prepare()
        self.runner.assert_not_called()
        self.assertEqual(len(result['reused']), 4)

    def test_template_change_invalidates_videos(self):
        self.prepare()
        self.runner.reset_mock()
        with patch('render.renderer_signature', return_value='template-v2'):
            self.prepare()
        self.assertEqual(self.runner.call_count, 1)

    def test_delivery_contains_only_mp4_and_can_be_reloaded(self):
        from render import load_preparation
        manifest=self.prepare()
        folder=Path(manifest['files']['pre']).parent
        self.assertEqual({p.name for p in folder.iterdir()},{'Campo.mp4','Prepartido.mp4','Victoria_A.mp4','Victoria_B.mp4'})
        restored=load_preparation(manifest['files']['field'],self.library.root)
        self.assertEqual(restored['files'],manifest['files'])
        old=self.root/'old_manifest.json'
        old.write_text(json.dumps(manifest))
        self.assertEqual(load_preparation(old,self.library.root)['fingerprint'],manifest['fingerprint'])

    def test_finish_changes_only_unskinned_car_clips(self):
        before=clip_keys(self.profile,'renderer','field')
        p=copy.deepcopy(self.profile)
        p['paint_finish']='Mate'
        after=clip_keys(p,'renderer','field')
        self.assertEqual(before['field'],after['field'])
        for key in ('pre','victory0','victory1'):
            self.assertNotEqual(before[key],after[key])
        for team in p['teams']:
            team['skin']=team['logo']
        a=clip_keys(p,'renderer','field')
        p['paint_finish']='Anodizada'
        self.assertEqual(a,clip_keys(p,'renderer','field'))

    def test_missing_field_uses_fast_export_without_blender(self):
        self.prepare()
        from field import signature
        key=clip_keys(self.profile,'template-v1',signature())['field']
        (self.library.root/'videos'/key/'video.mp4').unlink()
        self.profile['blender']=str(self.root/'not-installed.exe')
        self.runner.reset_mock()
        self.field_runner.reset_mock()
        result=self.prepare()
        self.runner.assert_not_called()
        self.field_runner.assert_called_once()
        self.assertEqual(set(result['reused']),{'pre','victory0','victory1'})

    def test_map_change_regenerates_only_fast_field(self):
        self.prepare()
        self.runner.reset_mock()
        self.field_runner.reset_mock()
        self.profile['stadium']='Mannfield'
        result=self.prepare()
        self.runner.assert_not_called()
        self.field_runner.assert_called_once()
        self.assertEqual(set(result['reused']),{'pre','victory0','victory1'})

    def test_series_length_and_round_do_not_force_visual_renders(self):
        self.prepare()
        self.profile.update(bestof=7, round='Semifinal')
        self.runner.reset_mock()
        self.field_runner.reset_mock()
        self.assertEqual(len(self.prepare()['reused']), 4)
        self.runner.assert_not_called()
        self.field_runner.assert_not_called()


    def test_victory_heading_regenerates_only_both_victories(self):
        self.prepare()
        changed = dict(self.profile, victory_header='CAMPEONES')
        self.runner.reset_mock()
        result = self.prepare(changed)
        self.assertEqual(set(result['reused']), {'field', 'pre'})
        self.assertEqual(self.runner.call_count, 1)
        self.assertEqual(self.runner.call_args.args[1]['render_clips'], ['Victoria_A', 'Victoria_B'])
        self.assertEqual(self.runner.call_args.args[1]['victory_header'], 'CAMPEONES')

    def test_completed_clip_is_cached_when_later_clip_fails(self):
        def fail_after_pre(blender, config, folder, cancelled):
            (folder/'Prepartido.mp4').write_bytes(mp4(13))
            raise RuntimeError('Interrupted')
        self.runner.side_effect = fail_after_pre
        with self.assertRaisesRegex(RuntimeError, 'Interrupted'):
            self.prepare()
        self.assertEqual(len(list((self.library.root/'videos').glob('*/video.mp4'))), 2)


if __name__ == '__main__':
    unittest.main()
