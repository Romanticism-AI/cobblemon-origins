from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest
from uuid import uuid4

from canonical_drop_evidence_gate import Start
from canonical_drop_spawn_ledger import _SpawnLedger
from canonical_drop_tables import compile_tables
from private_rogue_encounter_lease import (
    LeaseRefused, VerifiedClaim, _RogueEncounterLease, open_private_rogue_lease,
)
from rogue_target_preflight import NativeIdentity


class OfflineHost:
    """Explicit unit-only adapter with opaque handles; no sign-in, spawn or combat proof."""

    def __init__(self):
        self.server = True
        self.tick = 12
        self.epoch = uuid4()
        self.entries = {}
        self.active = {}
        self.targets = {}

    def private_server_thread(self):
        return self.server

    def resolve_live_rogue(self, handle):
        row = self.entries.get(handle)
        if row is None:
            return None
        if self.targets.get(row.identity.specimen) != row.identity.entity:
            return None
        if self.active.get(row.session) is not True:
            return None
        return replace(row,tick=self.tick,server_epoch=self.epoch)

    def session_still_enrolled(self, incumbent):
        return self.active.get(incumbent.session)


class RogueLease(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = Path(os.environ['ORIGINS_CANONICAL_CATALOG']).read_bytes()
        cls.row = compile_tables(cls.catalog)['cobblemon:geodude']

    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)/'private-ledger.sqlite'
        self.host = OfflineHost()
        self.target = NativeIdentity(uuid4(),uuid4(),'instance','Articuno','cobblemon:geodude',
                                     True,True,None,False,False,False)
        self.host.targets[self.target.specimen] = self.target.entity
        self.a,self.b = self.enroll(),self.enroll()

    def enroll(self, player=None, target=None):
        key = object()
        body = target or self.target
        row = VerifiedClaim(player or uuid4(),uuid4(),self.host.epoch,self.host.tick,body.world,body.realm,body)
        self.host.entries[key] = row
        self.host.active[row.session] = True
        return key

    def open(self):
        ledger = _SpawnLedger(self.path)
        self.addCleanup(ledger.close)
        binding = ledger.assign(self.target.specimen,self.target.world,self.target.realm,
                                self.row,base_wild_original=True)
        return ledger,binding,_RogueEncounterLease(ledger,self.catalog,self.host,ttl_ticks=20)

    def test_off_and_no_packet_owner_or_unreviewed_host(self):
        with self.assertRaises(PermissionError):
            open_private_rogue_lease(self.path)
        self.assertFalse(self.path.exists())
        ledger,_,leases = self.open()
        before = ledger.db.total_changes
        for evidence in (object(),self.host.entries[self.a],self.target.specimen):
            with self.subTest(evidence=evidence),self.assertRaisesRegex(LeaseRefused,'authenticated'):
                leases.claim(evidence)
        row = self.host.entries[self.a]
        self.host.entries[self.a] = replace(row,identity=replace(row.identity,pokemon_owner=row.player))
        with self.assertRaisesRegex(LeaseRefused,'original_unowned'):
            leases.claim(self.a)
        self.host.server = False
        with self.assertRaisesRegex(LeaseRefused,'server thread'):
            leases.claim(self.b)
        self.assertEqual(ledger.db.total_changes,before)

    def test_same_claim_is_durable_exact_no_refresh_or_battle_participant(self):
        ledger,binding,leases=self.open()
        accepted=leases.claim(self.a)
        self.host.tick+=5
        _,_, reopened=self.open()
        self.assertEqual(reopened.claim(self.a),accepted)
        self.assertEqual(reopened.current(self.a),accepted)
        self.assertIsNone(reopened.current(self.b))
        with self.assertRaisesRegex(LeaseRefused,'different live session'):
            reopened.claim(self.b)
        snapshot=ledger.managed_target_snapshot(binding.specimen)
        self.assertIsNone(snapshot.participant)
        self.assertIsNone(snapshot.battle)
        self.assertFalse(snapshot.has_staged_claim)
        self.assertEqual(ledger.db.execute('SELECT count(*) FROM claims').fetchone(),(0,))

    def test_expiry_releases_to_next_and_backward_tick_never_refreshes(self):
        _,_,leases=self.open()
        original=leases.claim(self.a)
        self.host.tick=original.started_tick-1
        self.assertIsNone(leases.current(self.a))
        with self.assertRaisesRegex(LeaseRefused,'backwards'):
            leases.claim(self.b)
        self.host.tick=original.expires_tick-1
        with self.assertRaisesRegex(LeaseRefused,'different live session'):
            leases.claim(self.b)
        self.host.tick+=1
        self.assertIsNone(leases.current(self.a))
        self.assertNotEqual(leases.claim(self.b).player,original.player)
        self.assertIsNone(leases.current(self.a))

    def test_unknown_vs_disconnected_different_same_account_connection(self):
        _,_,leases=self.open()
        original=leases.claim(self.a)
        newer=self.enroll(player=original.player)
        self.host.active.pop(original.session)
        self.assertIsNone(leases.current(self.a))
        with self.assertRaisesRegex(LeaseRefused,'state unavailable'):
            leases.claim(newer)
        self.host.active[original.session]=False
        self.assertNotEqual(leases.claim(newer).session,original.session)
        self.assertIsNone(leases.current(self.a))

    def test_exact_live_entity_replacement_and_new_server_epoch_invalidate(self):
        _,_,leases=self.open()
        first=leases.claim(self.a)
        replacement=replace(self.target,entity=uuid4())
        self.host.targets[self.target.specimen]=replacement.entity
        fresh=self.enroll(target=replacement)
        self.assertIsNone(leases.current(self.a))
        self.assertEqual(leases.claim(fresh).entity,replacement.entity)
        self.assertIsNone(leases.current(self.a))
        self.host.epoch=uuid4()
        self.host.tick=0
        self.assertIsNone(leases.current(fresh))
        next_lease=leases.claim(fresh)
        self.assertNotEqual(next_lease.server_epoch,first.server_epoch)
        self.assertEqual(next_lease.started_tick,0)

    def test_active_pvw_reservation_cannot_coexist_as_ordinary_authority(self):
        ledger,binding,leases=self.open()
        accepted=leases.claim(self.a)
        native=Start(uuid4(),self.host.entries[self.b].player,binding,True)
        ledger.reserve(native)
        self.assertNotEqual(accepted.player,native.participant)
        self.assertIsNone(leases.current(self.a))
        with self.assertRaisesRegex(LeaseRefused,'battle_reservation'):
            leases.claim(self.b)
        self.assertEqual(ledger.managed_target_snapshot(binding.specimen).participant,native.participant)

    def test_one_live_entity_cannot_adopt_another_managed_specimen(self):
        ledger,_,leases=self.open()
        accepted=leases.claim(self.a)
        collision=replace(self.target,specimen=uuid4())
        ledger.assign(collision.specimen,collision.world,collision.realm,self.row,base_wild_original=True)
        self.host.targets[collision.specimen]=collision.entity
        wrong=self.enroll(target=collision)
        with self.assertRaisesRegex(LeaseRefused,'different specimen'):
            leases.claim(wrong)
        self.assertEqual(leases.current(self.a),accepted)
        self.assertIsNone(leases.current(wrong))

    def test_two_concurrent_claims_one_exact_winner(self):
        ledger,_,watch=self.open()
        ready=Barrier(2,timeout=5)
        def run(key):
            db=_SpawnLedger(self.path)
            try:
                leases=_RogueEncounterLease(db,self.catalog,self.host,ttl_ticks=20)
                ready.wait()
                return leases.claim(key)
            except LeaseRefused:
                return None
            finally:
                db.close()
        with ThreadPoolExecutor(max_workers=2) as pool:
            first,second=pool.map(run,(self.a,self.b))
        self.assertEqual(sum(r is not None for r in (first,second)),1)
        self.assertEqual(sum(watch.current(key) is not None for key in (self.a,self.b)),1)
        self.assertEqual(ledger.db.execute('SELECT count(*) FROM rogue_prebattle_leases_v1').fetchone(),(1,))


if __name__ == '__main__':
    unittest.main()
