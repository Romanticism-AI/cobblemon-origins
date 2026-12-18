from pathlib import Path
from unittest import TestCase
import os

from hunt_layers import articuno, moltres, pin_witness, validate, zapdos

ZAPDOS_REGIONS = {
    '6f06b0b85a416151e74441c602765621a6782168db459ad493959773c0efc9a9',
    '88926378a3c7efa7448bd5259a9c7be16bdf2f35ffe3535388d0c71f3673cab6',
}
ARTICUNO_REGIONS = {'54b071e78ddecaf8b3c55dbc7f5275268b29f7318914e6a34c1be31f113c5f71'}
MOLTRES_REGIONS = {'7e961589b186d4d9999cd3df71fbccd8b188f32734f0524e8145a79e438bb44f'}


class HuntSurvey(TestCase):
    def test_anvil_must_show_actual_clearance_not_unseen_chunks(self):
        view = pin_witness([(0, 70, 0, 'tuff')], [(0, 70, 1)], [(0, 70, 0), (0, 70, 1)])
        marker = {'name': 'Test proof', 'witness': view}
        actual = dict(view)
        actual[(0,69,1)] = 'basalt'
        self.assertEqual(validate([marker], actual), [{'name': 'Test proof'}])
        for missing_or_blocked in ({k:v for k,v in actual.items() if k!=(0,71,1)},
                                   dict(actual)|{(0,71,1): 'copper_block'},
                                   dict(actual)|{(0,69,1): 'water'}):
            with self.assertRaisesRegex(ValueError, 'blocks'):
                validate([marker], missing_or_blocked)

    def test_exact_receipts(self):
        keys=['ORIGINS_ZAPDOS_HUNT_LEDGER','ORIGINS_MOLTRES_HUNT_COVERAGE','ORIGINS_ARTICUNO_HUNT_COVERAGE']
        if not all(os.getenv(k) for k in keys):
            self.skipTest('exact original proof fixtures required')
        a,b,c=[Path(os.environ[k]).read_bytes() for k in keys]
        results=[]
        for method,raw,regions in [(zapdos,a,ZAPDOS_REGIONS),(moltres,b,MOLTRES_REGIONS),(articuno,c,ARTICUNO_REGIONS)]:
            rows=method(raw,regions)
            self.assertEqual(len(rows),2)
            for h in rows:
                self.assertTrue(h['startsOff'])
                self.assertFalse(h['playerTested'] or h['battleTested'])
                results.append((h['species'],h['speciesLevel'],h['approachDryEdges'],h['retreatDryEdges']))
            for rogue,pins in [(raw[:-1]+b'X',regions),(raw,set())]:
                with self.assertRaises(ValueError):
                    method(rogue,pins)
        self.assertEqual(results,[('Pidgey',2,204,7),('Spearow',2,634,49),
                                  ('Rattata',1,111,5),('Rhyhorn',3,198,4),
                                  ('Cleffa',1,165,13),('Chingling',2,294,2)])
