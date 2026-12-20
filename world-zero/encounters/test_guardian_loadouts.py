from pathlib import Path
from tempfile import TemporaryDirectory
import os
import unittest

from guardian_loadouts import FORBIDDEN, compile_loadouts, java_table, native_move


class GuardianLoadoutProposal(unittest.TestCase):
    def test_fake_jar_does_not_produce_credentials(self):
        with TemporaryDirectory() as d:
            root=Path(d)
            p=root/'unreviewed.json';p.write_text('{}')
            j=root/'unreviewed.jar';j.write_bytes(b'wrong Jar')
            with self.assertRaises(ValueError):
                compile_loadouts(p,j,p)

    def test_forbidden_moves_are_refused_even_when_configured(self):
        for move in ('magnitude','fissure','eruption','hypnosis','doubleteam'):
            self.assertIn(move,FORBIDDEN)
            with self.assertRaisesRegex(ValueError,'disallowed battle metadata'):
                native_move(move,'')
        with self.assertRaisesRegex(ValueError,'disallowed battle metadata'):
            native_move('testmove','    isNonstandard: "Past",')

    @unittest.skipUnless(os.getenv('ORIGINS_CANONICAL_CATALOG') and os.getenv('ORIGINS_COBBLEMON_JAR'),
                         'need exact pinned catalog and Cobblemon distribution')
    def test_nine_real_legal_and_dormant_profiles(self):
        out=compile_loadouts(Path(os.environ['ORIGINS_CANONICAL_CATALOG']),
                             Path(os.environ['ORIGINS_COBBLEMON_JAR']),
                             Path(__file__).with_name('milestones.json'))
        self.assertFalse(out['activation'] or out['runtimeAssignment'] or out['nativeCombatBalancedInClient'])
        rows=out['rows']
        self.assertEqual(len(rows),9)
        self.assertEqual([(r['characterGate'],r['nativeLevel']) for r in rows],[(3,5),(6,8),(10,10)]*3)
        self.assertTrue(all(r['status']=='proposed' and r['rewardPolicy'] is None for r in rows))
        self.assertTrue(all(m['learnedAt']<=r['nativeLevel'] and m['id'] not in FORBIDDEN
                            for r in rows for m in r['moveOrder']))
        self.assertEqual([r['dungeon'] for r in rows if any(m['basePower'] and m['target']!='normal' for m in r['moveOrder'])],
                         ['moraine','iceglass'])
        self.assertEqual([m['id'] for m in rows[3]['moveOrder']],['watergun'])
        self.assertEqual([m['id'] for m in rows[-1]['moveOrder']],['ember','tackle','growl'])
        self.assertIn('ember',java_table(out))
        self.assertNotIn('fissure',java_table(out))


if __name__=='__main__':
    unittest.main()
