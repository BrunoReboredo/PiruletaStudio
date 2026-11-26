import copy,importlib.util,json,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from vendor.postmatch import data_sources as studio

class PrematchCatalogueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder=Path(__file__).resolve().parents[2]/'StatisticsRocketLeague'
        sys.path.insert(0,str(folder))
        try:
            spec=importlib.util.spec_from_file_location('standalone_sources',folder/'data_sources.py')
            cls.standalone=importlib.util.module_from_spec(spec);spec.loader.exec_module(cls.standalone)
        finally:
            sys.path.pop(0)
    def modules(self):
        return (studio,self.standalone)
    def test_exact_catalogue_and_legacy_selection(self):
        wanted={'Goals','Assists','Shots','Saves','Wins','Losses','GoalDiff','GoalPct','Ranking',
            'GoalsPerGame','AssistsPerGame','ShotsPerGame','SavesPerGame','LeaguePoints',
            'SeriesPlayed','SeriesWins','SeriesLosses','SeriesDiff','GoalsAgainst','MMRAvg'}
        for module in self.modules():
            self.assertEqual({m['key'] for m in module.PRE_PICKER},wanted)
            self.assertEqual(len(module.PRE_PICKER),len(wanted))
            self.assertEqual(module.normalize_pre_metrics(['Score','GoalsFor','BoostUsed']),['LeaguePoints','Goals'])
            self.assertEqual(module.normalize_pre_metrics(['BoostCollected']),module.PRE_DEFAULT)
            self.assertIn('BoostCollected',{m['key'] for m in module.PRE_CATALOG})
            with self.assertRaises(ValueError):module.normalize_pre_metrics(['Goals']*2)
    def test_source_mapping_derived_values_and_percentage(self):
        headers=['Equipo','GF','GC','Partidos jugados','Asistencias','Tiros','Salvadas','SJ','Partidos ganados','Porcentaje de goles','Puntos','MMR medio']
        dataset=dict(headers=headers,rows=[dict(zip(headers,[name,12,7,4,8,20,16,5,3,'63,2%',9,1600])) for name in ['Alpha','Beta']])
        config=dict(studio.DB_DEFAULT)
        for module in self.modules():
            players,totals,individual=module.presentation(dataset,config,[dict(name=n) for n in ['Alpha','Beta']],['GoalPct'])
            p=players[0]
            self.assertEqual(p['Goals'],12)
            self.assertEqual(p['SeriesWins'],3)
            self.assertEqual(p['SeriesLosses'],2)
            self.assertEqual(p['SeriesDiff'],1)
            self.assertEqual(p['GoalDiff'],5)
            self.assertEqual([p[k+'PerGame'] for k in ['Goals','Assists','Shots','Saves']],[3,2,5,4])
            self.assertEqual(p['GoalPct'],63.2)
            self.assertEqual(p['LeaguePoints'],9)
            self.assertEqual(p['MMRAvg'],1600)

if __name__=='__main__':unittest.main()
