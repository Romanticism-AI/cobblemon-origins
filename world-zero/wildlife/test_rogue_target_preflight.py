from dataclasses import replace
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from uuid import UUID

from canonical_drop_evidence_gate import Start
from canonical_drop_spawn_ledger import _SpawnLedger
from canonical_drop_tables import compile_tables
from rogue_target_preflight import NativeIdentity, _RogueTargetPreflight, open_rogue_target_preflight


class RogueTarget(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = Path(os.environ['ORIGINS_CANONICAL_CATALOG']).read_bytes()
        cls.registry = compile_tables(cls.catalog)
        cls.species = cls.registry['cobblemon:geodude']

    def setUp(self):
        root = TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.path = Path(root.name)/'proof-only.sqlite3'
        with self.assertRaises(PermissionError):
            open_rogue_target_preflight(self.path)
        self.assertFalse(self.path.exists())
        self.ledger = _SpawnLedger(self.path)
        self.addCleanup(self.ledger.close)
        self.inspect = _RogueTargetPreflight(self.ledger,self.catalog).inspect
        self.live = NativeIdentity(UUID(int=1),UUID(int=2),'test-instance','Articuno','cobblemon:geodude',
                                   True,True,None,False,False,False)

    def check(self, actual=None):
        return self.inspect(actual or self.live,active_world='test-instance',active_realm='Articuno')

    def assign(self, species=None):
        return self.ledger.assign(self.live.specimen,self.live.world,self.live.realm,
                                  species or self.species,base_wild_original=True)

    def test_read_only_even_with_exact_approved_live_managed_identity(self):
        self.assertEqual(self.check(),'not_managed')
        self.assign()
        before = self.ledger.db.total_changes
        self.assertEqual(self.check(),'prebattle_encounter_owner_missing')
        self.assertEqual(self.ledger.db.total_changes,before)

    def test_active_and_persisted_battle_cannot_be_rogue_ownership(self):
        binding=self.assign()
        self.ledger.reserve(Start(UUID(int=3), UUID(int=4), binding, True))
        before=self.ledger.db.total_changes
        self.assertEqual(self.check(replace(self.live,in_battle=True)),'native_battle_active')
        self.assertEqual(self.check(),'battle_reservation_cannot_enroll_physical_action')
        self.assertEqual(self.ledger.db.total_changes,before)

    def test_rejects_clone_owner_original_trainer_and_substitution_even_with_existing_uuid(self):
        self.assign()
        for facts, reason in [
            (replace(self.live,entity=self.live.specimen),'unverified_native_entity'),
            (replace(self.live,original_entity=False),'unverified_native_entity'),
            (replace(self.live,standard_form=None),'unverified_native_entity'),
            (replace(self.live,pokemon_owner=UUID(int=8)),'not_original_unowned_wild'),
            (replace(self.live,had_trainer=True),'not_original_unowned_wild'),
            (replace(self.live,is_clone=True),'not_original_unowned_wild'),
            (replace(self.live,world='other-instance'),'inactive_or_foreign_instance'),
            (replace(self.live,realm='Zapdos'),'inactive_or_foreign_instance'),
            (replace(self.live,species='cobblemon:abra'),'binding_does_not_match_live_identity'),
            (replace(self.live,species='cobblemon:no_such_species'),'species_not_approved_for_this_realm'),
        ]:
            with self.subTest(facts=facts):
                self.assertEqual(self.check(facts),reason)
        self.assertEqual(self.check(),'prebattle_encounter_owner_missing')


if __name__ == '__main__':
    unittest.main()
