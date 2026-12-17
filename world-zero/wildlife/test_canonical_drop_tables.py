from dataclasses import replace
import os
from pathlib import Path
import unittest
from unittest.mock import patch
from uuid import UUID

import canonical_drop_tables as c


class DropTablesTest(unittest.TestCase):
    key = b'Stage II isolated regression test!!'
    party = c.Species('F028', 'cobblemon:swinub', ('Articuno',), 'agent_reviewed',
                      (c.Drop('Glacial Shard', 'common_shared', 75, 1),
                       c.Drop('Scentstone Nodule', 'rare_signature', 5, 1)))
    # All events in this unit test are mock inputs: never count as a native playtest.
    win = c.Victory(UUID(int=1), UUID(int=2), UUID(int=3), 'cobblemon:swinub', 'Articuno',
                    'F028', 'native_victory', True, 1, True)

    def test_table_has_no_cli_bypass_and_unreviewed_bytes_fail(self):
        with self.assertRaisesRegex(ValueError, 'unreviewed'):
            c.compile_tables(b'{"registry":[],"batch":[]}')

    def test_same_battle_and_specimen_never_reroll_for_a_different_player(self):
        expected = c._plan(self.win, self.party, self.key)
        changed = replace(self.win, player=UUID(int=24))
        self.assertEqual(c._plan(changed, self.party, self.key), expected)
        self.assertEqual(c._plan(self.win, self.party, self.key), expected)
        self.assertNotEqual(c._plan(replace(self.win, battle=UUID(int=4)), self.party, self.key)[0], expected[0])

    def test_rare_selection_is_independent_and_uses_strict_percent_boundary(self):
        with patch.object(c, '_roll', side_effect=lambda key, ident, kind: {'common_shared':75,'rare_signature':4}[kind]):
            result = c._plan(self.win, self.party, self.key)[1]
            self.assertEqual(result, (self.party.drops[1],))
        with patch.object(c, '_roll', side_effect=lambda key, ident, kind: {'common_shared':74,'rare_signature':5}[kind]):
            self.assertEqual(c._plan(self.win, self.party, self.key)[1], (self.party.drops[0],))

    def test_rejection_sampling_removes_32bit_modulo_tail(self):
        with patch.object(c.hmac, 'digest', side_effect=[b'\xff'*32, b'\0'*30 + b'ab']) as digest:
            self.assertEqual(c._roll(self.key, b'x', 'common_shared'),0)
            self.assertEqual(digest.call_count,2)

    def test_ineligible_events_fail_closed(self):
        for fields in ({'native_species':'cobblemon:nonexistent'}, {'realm':'Zapdos'}, {'profile':'F001'},
                       {'outcome':'capture'}, {'outcome':'flee'}, {'outcome':'vanilla_death'},
                       {'outcome':'client_claim'}, {'fainted':False}, {'eligible_wild':False},
                       {'enrolled_winners':0}, {'enrolled_winners':2}, {'enrolled_winners':True},
                       {'battle':UUID(int=0)}, {'battle':self.win.player}):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                c._plan(replace(self.win, **fields), self.party, self.key)
        with self.assertRaises(ValueError):
            c._plan(self.win,self.party,b'short')
        with self.assertRaises(ValueError):
            c._plan(self.win,replace(self.party,drops=()),self.key)

    @unittest.skipUnless(os.getenv('ORIGINS_CANONICAL_CATALOG'), 'set exact Stage II catalog path')
    def test_actual_catalog_does_not_promote_any_drop(self):
        path = Path(os.environ['ORIGINS_CANONICAL_CATALOG'])
        profiles = c.compile_tables(path.read_bytes())
        manifest = c.report(profiles)
        self.assertEqual(len(profiles), 90)
        self.assertEqual(sum(len(row.drops) for row in profiles.values()),154)
        self.assertEqual(sum(bool(row.drops) for row in profiles.values()),77)
        approved = [r for r in manifest['rows'] if r['design_approval']=='user_approved']
        self.assertEqual(len(approved),13)
        self.assertTrue(all(r['state']=='explicit_table_missing' for r in approved))
        self.assertEqual(profiles['cobblemon:swinub'], self.party)
        self.assertFalse(manifest['award_emission'])
        self.assertFalse(manifest['runtime_enabled'])


if __name__ == '__main__':
    unittest.main()
