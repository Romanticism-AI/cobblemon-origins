import json
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

from audit_rift_ring_authority import PREFIX, audit, inspect_functions
from canonical_rift_ring import build, write


class PackAuthorityAudit(unittest.TestCase):
    def setUp(self):
        p = tempfile.TemporaryDirectory()
        self.addCleanup(p.cleanup)
        self.path = Path(p.name)
        self.catalog = self.path/'catalog.json'
        self.catalog.write_text(json.dumps({
            'registry': [{'id': 'F007', 'species': 'Abra', 'types': ['Psychic'],
                          'realms': ['Articuno'], 'class': 'Mage', 'approval': 'user_approved'}],
            'approvedNotes': ['F007: Rift Ring / Blink, 4 bloques, 25 s, sin invulnerabilidad']}))
        self.files = build(self.catalog)

    def alter(self, f, old, new):
        members = dict(self.files)
        key = PREFIX+f+'.mcfunction'
        self.assertIn(old, members[key])
        members[key] = members[key].replace(old, new)
        return members

    def test_exact_zip_passes_but_unreviewed_duplicate_or_extra_refused(self):
        path = self.path/'pack.zip'
        write(self.catalog, path)
        report = audit(self.catalog, path)
        self.assertTrue(report['trigger_and_recheck_guarded'])
        self.assertFalse(report['authenticated_player_tested'])
        with ZipFile(path, 'a') as z:
            z.writestr('data/rogue/function/blink.mcfunction', 'return 1')
        with self.assertRaisesRegex(ValueError, 'extra pack members'):
            audit(self.catalog, path)

    def test_same_members_and_subtle_nonpolicy_edit_refused(self):
        path = self.path/'different.zip'
        with ZipFile(path, 'w') as z:
            for member, text in self.files.items():
                z.writestr(member, text + ('\n' if member.endswith('pack.mcmeta') else ''))
        with self.assertRaisesRegex(ValueError, 'differs from canonical'):
            audit(self.catalog, path)

    def test_request_must_recheck_gate_even_when_trigger_was_enabled(self):
        with self.assertRaisesRegex(ValueError, 'recheck authority'):
            inspect_functions(self.alter('request',
                'execute unless function origins_canonical_rift_ring:scope run return 0',
                'execute unless dimension minecraft:overworld run return 0'))

    def test_cannot_arm_input_before_scope_or_write_affinity(self):
        with self.assertRaisesRegex(ValueError, 'scoped interface'):
            inspect_functions(self.alter('interface',
                'execute if function origins_canonical_rift_ring:scope run scoreboard players enable',
                'scoreboard players enable'))
        with self.assertRaisesRegex(ValueError, 'authority/side-effect writer'):
            inspect_functions(self.alter('load','scoreboard players reset * owrg_blink',
                'tag @a add origins.native.abra_psychic_bond'))

    def test_diagnostic_authority_is_read_only(self):
        with self.assertRaisesRegex(ValueError, 'Profile may only read'):
            inspect_functions(self.alter('profile/requirements',
                'execute unless entity @s[tag=origins.native.abra_psychic_bond] run',
                'execute if entity @s[tag=origins.native.abra_psychic_bond] run'))
        with self.assertRaisesRegex(ValueError, 'Profile may not mutate'):
            inspect_functions(self.alter('profile/requirements','return 1',
                'scoreboard players set @s owrg_cd 25'))

    def test_no_ring_grant_or_offhand_overwrite(self):
        for command in ('give @a minecraft:amethyst_shard',
                        'item replace entity @s weapon.offhand with minecraft:amethyst_shard'):
            with self.subTest(command=command), self.assertRaisesRegex(ValueError, 'side-effect writer'):
                inspect_functions(self.alter('load','scoreboard players reset * owrg_blink',command))


if __name__ == '__main__':
    unittest.main()
