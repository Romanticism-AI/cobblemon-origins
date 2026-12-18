import copy
import json
from pathlib import Path
from types import SimpleNamespace
import unittest

from rooted_guardians import ancestry, compile_rows, SEEDS

DATA = json.loads(Path(__file__).with_name('milestones.json').read_text())


class RootedGuardians(unittest.TestCase):
    def setup_case(self):
        roots, native = {}, {}
        for row in DATA['dungeons']:
            g = row['guardian']
            name = g['species'].lower()
            root = {'luxray': 'shinx', 'camerupt': 'numel'}.get(name, name)
            roots[g['family']] = SimpleNamespace(family=g['family'], native_id=f'cobblemon:{root}',
                                                realms=(row['realm'].title(),))
            native.setdefault(name, {'implemented': True, 'evolutions': []})
            entry = native.setdefault(root, {'implemented': True, 'evolutions': []})
            if root != name:
                entry['evolutions'].append({'result': 'luxio' if name == 'luxray' else name})
        native['luxio'] = {'implemented': True, 'evolutions': [{'result': 'luxray'}]}
        return roots, native

    def test_proposal_chains(self):
        roots, native = self.setup_case()
        rows = {r['dungeon']: r for r in compile_rows(DATA, roots, native.get)}
        self.assertEqual(len(rows), 9)
        self.assertEqual(rows['thunderhead']['ancestry'], ['cobblemon:shinx', 'cobblemon:luxio', 'cobblemon:luxray'])
        self.assertEqual(rows['ashencrown']['ancestry'], ['cobblemon:numel', 'cobblemon:camerupt'])
        for first, middle, last in SEEDS.values():
            self.assertIsNone(rows[first]['requiredPriorNativeClear'])
            self.assertEqual(rows[middle]['requiredPriorNativeClear'], first)
            self.assertEqual(rows[last]['requiredPriorNativeClear'], middle)
            self.assertTrue(rows[last]['eggRitualSeparate'])
        self.assertTrue(all(row['status'] == 'proposed' and row['rewardPolicy'] is None for row in rows.values()))

    def test_no_wrong_progression_or_activation(self):
        roots, native = self.setup_case()
        for path, value in ((('activation',), True), (('rewardPolicy',), 'test'),
                            (('guardian','status'), 'approved'), (('guardian','wild_only'), True),
                            (('admission','previousMilestone'), 'cinderline'),
                            (('admission','partyMinimum'), 1), (('guardian','family'), 'F028'),
                            (('guardian','species'), 'Luxray')):
            with self.subTest(path=path, value=value):
                data = copy.deepcopy(DATA)
                row = next(row for row in data['dungeons'] if row['id'] == 'whiteout')
                target = row if len(path) == 1 else row[path[0]]
                target[path[-1]] = value
                with self.assertRaises(ValueError):
                    compile_rows(data, roots, native.get)

    def test_base_path_cannot_be_shortened_with_form_specific_edge(self):
        roots, native = self.setup_case()
        native['shinx']['evolutions'][0]['result'] = 'luxray form=regional'
        with self.assertRaises(ValueError):
            ancestry('shinx','luxray',native.get)
        with self.assertRaises(ValueError):
            ancestry('luxray','shinx',native.get)
