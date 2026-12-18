import os
from pathlib import Path
from unittest.mock import patch
import unittest

from thunderhead_scree_siting import BED, STAND, main, verify


class ThunderheadScree(unittest.TestCase):
    @unittest.skipUnless(os.environ.get('ORIGINS_AUDIT_WORKSPACE'),'set exact fixture root')
    def test_exact_independent_l9_perch_and_approach_protected(self):
        w=Path(os.environ['ORIGINS_AUDIT_WORKSPACE'])
        f=w/'origins-stage33-fixtures'
        args=(f/'ten-fields/ORIGINS-Ten-Fields-Terrain.zip',
              f/'reviewed-six/ORIGINS-Private-Reviewed-Six-Rehearsal.zip',
              w/'origins-zapdos-windmoor/Gustbreak-Moor-Private.zip',
              w/'origins-zapdos-barometer/Final-Gauge/Rainwake-Scarp-Private.zip',
              f/'ten-fields/rainwake-native-preflight/Native-First.json',
              w/'origins-canonical-approved-trial/macro/fulgar-thunderhead/Fulgar-Thunderhead-Approach-Proof.json',
              w/'origins-canonical-approved-trial/catalog.json',
              w/'fabric-cache-vetted.UIDN6u3a/cache-tree/mods/Cobblemon-fabric-1.8.4+1.21.1.jar')
        p=verify(*args)
        self.assertEqual((p['species'],p['family'],p['level']),('Rookidee','F052',9))
        self.assertEqual((p['bed'],p['stand']),(BED,STAND))
        self.assertEqual(len(p['pins']),10)
        self.assertEqual({r[-1] for r in p['pins'][1:]},{'smooth_basalt'})
        self.assertEqual(p['eyeDistance'],5.06)
        self.assertEqual((p['dryHomeEdges'],p['toArrayDryEdges'],p['arrayApproachDryEdges']),(5904,383,6287))
        self.assertEqual(p['previousGustbreak'],{'Rattata':5786,'Geodude':5853})
        self.assertEqual((p['signedTrailIndex'],len(p['withdraw'])-1),(1995,15))
        self.assertEqual(p['minProtectedDistances'],dict(road=10,rainwake=625,rainwakeNativeEyes=664,
            gustbreakNewTerrain=12,gustbreakWatchAndHabitats=16,array=190,signedResource=1253,localStructureOrMineral=156))
        self.assertEqual(p['generatedFiles'],['coverage JSON only'])
        for flag in ('registered','spawnProvider','runtimeTested','bossApproval','aggressionEnabled'):
            self.assertFalse(p[flag])
        with self.assertRaisesRegex(ValueError,'Incorrect input digest'):
            verify(*args[:4],args[3],*args[5:])

    def test_no_pack_extension_even_with_all_inputs(self):
        args=['thunderhead_scree_siting.py']
        for field in ('ten','old','gust','rain','rain-native','macro','catalog','mod'):
            args.extend(('--'+field,'unread.zip'))
        args.extend(('--out','deny-gameplay.zip'))
        with patch('sys.argv',args),patch('thunderhead_scree_siting.verify') as fn, self.assertRaises(SystemExit) as cm:
            main()
        self.assertEqual(cm.exception.code,2)
        fn.assert_not_called()


if __name__=='__main__':
    unittest.main()
