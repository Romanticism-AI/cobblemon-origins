from hashlib import sha256
from os import environ
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import unittest

from ashford_lower_wash import BED,HOST,NS,STAND,build,measure,read


class LowerWash(unittest.TestCase):
    def test_unknown_geometry_refused(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/'another.zip';p.write_text('not canonical')
            with self.assertRaisesRegex(ValueError,'Unreviewed'):
                read(p)


@unittest.skipUnless(environ.get('ORIGINS_TERRAIN') and environ.get('ORIGINS_CATALOG'),
                     'exact current world archive and Stage II catalog not supplied')
class ExactLowerWash(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.terrain=Path(environ['ORIGINS_TERRAIN'])
        cls.cat=Path(environ['ORIGINS_CATALOG'])
        cls.tmp=TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.root=Path(cls.tmp.name)
        cls.native=cls.root/'candidate-OFF.zip';cls.fixture=cls.root/'parser-DO-NOT-INSTALL.zip'
        cls.proof=build(cls.terrain,cls.cat,cls.native)
        build(cls.terrain,cls.cat,cls.fixture,stock=True)

    def code(self,name):
        with ZipFile(self.native) as z:
            return z.read(f'data/{NS}/function/{name}.mcfunction').decode()

    def test_geo_separation_and_signed_reciprocal_exits(self):
        p=self.proof
        self.assertEqual((p['numelToBedDryEdges'],p['bedToCinderlineDryEdges'],p['addedTravelViaBed']),(822,1053,18))
        self.assertEqual((len(p['northRetreat'])-1,len(p['southRetreat'])-1),(29,26))
        self.assertEqual(set(p['northRetreat'])&set(p['southRetreat']),{STAND})
        self.assertNotIn(BED,p['northRetreat']+p['southRetreat'])
        self.assertTrue(p['bedBlockedForBoth'])
        self.assertFalse(p['nativeRuntimeTested'])
        self.assertFalse(p['encounterReward'])

    def test_wrong_copper_footprint_is_rejected(self):
        old,_=read(self.terrain)
        with self.assertRaisesRegex(ValueError,'overlaps old terrain'):
            measure(old|{HOST:'stone'})

    def test_no_live_reward_or_item_path_in_fixture(self):
        with ZipFile(self.fixture) as z:
            names=z.namelist()
            self.assertFalse(any(n.startswith('data/minecraft/tags/function/') for n in names))
            commands=b'\n'.join(z.read(n) for n in names if n.endswith('.mcfunction'))
            for t in (b'spawnpokemon ',b'item replace entity ',b'setblock '):
                self.assertNotIn(t,commands)
        self.assertIn('ekans',self.code('bed'))
        self.assertIn('uncatchable',self.code('native_spawn'))
        self.assertIn('owzp_lv=2..3',self.code('eligible'))
        self.assertIn('score #armed owpa_gate matches 1',self.code('eligible'))
        self.assertIn('operator/disarm_ore',self.code('load'))

    def test_payment_checks_type_ownership_claim_epoch_capacity_and_wear(self):
        hit=self.code('ore/hit')
        pay=self.code('ore/pay')
        self.assertIn('tag=owrh.issued3',hit)
        self.assertIn('custom_model_data=423232',hit)
        self.assertIn('oaws_oreowner = @s owrh_id',hit)
        self.assertLess(hit.index('oaws_orejoin = @s oaws_leave'),hit.index('owrh_uses3 1\nreturn 1'))
        self.assertIn('function origins_ashford_wash:ore/drop_stale',hit)
        self.assertEqual(pay.count('unless items entity @s hotbar.')+pay.count('unless items entity @s inventory.'),36)
        self.assertEqual(pay.count('item replace entity @s'),36)
        self.assertNotIn('give @s',pay)
        self.assertLess(pay.index('unless score @s oaws_oreok matches 1'),pay.index('oaws_orepaid 1\n'))
        self.assertLess(pay.index('oaws_orepaid 1\n'),pay.index('remove @s owrh_uses3 1'))
        self.assertIn('copper_ore',pay)
        self.assertIn('oaws_orepaid matches 0',self.code('operator/arm_ore'))

    def test_deterministic_candidate(self):
        again=self.root/'candidate-replay.zip'
        build(self.terrain,self.cat,again)
        self.assertEqual(sha256(self.native.read_bytes()).hexdigest(),sha256(again.read_bytes()).hexdigest())


if __name__=='__main__':
    unittest.main()
