from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
from uuid import UUID, uuid4
import sqlite3
import unittest

from private_slots import (
    OwnedItem, Refused, SLOTS, SignatureEvidence, _EquipmentSlots, open_equipment_slots,
)


class OfflineAuthority:
    """Pure unit fixture; never an authenticated player, item, approval or runtime provider."""

    def __init__(self):
        self.items = {}
        self.proofs = {}
        self.calls = []

    def owned_item(self, owner, instance):
        self.calls.append(('owner', owner, instance))
        return self.items.get((owner, instance))

    def signature_eligibility(self, item):
        self.calls.append(('signature', item.owner, item.instance))
        return self.proofs.get(item.instance)


class SlotFixture(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name)/'separate-equipment-test.sqlite3'
        self.auth = OfflineAuthority()
        self.a, self.b = uuid4(), uuid4()

    def ledger(self):
        db = _EquipmentSlots(self.path, self.auth)
        self.addCleanup(db.close)
        return db

    def item(self, kind='ring', owner=None, signature=False, instance=None):
        owner = owner or self.a
        new = OwnedItem(owner, instance or uuid4(), 'origins:fixture_'+kind, kind, 'd'*64,
                        'F007' if signature else None, 'cobblemon:abra' if signature else None)
        self.auth.items[(new.owner,new.instance)] = new
        return new

    @staticmethod
    def remove_active(db,owner,slot,instance,request):
        generation=db.equipped_generation(owner,slot)
        return db.unequip(owner,slot,instance,request,generation=generation)

    @staticmethod
    def proof(item):
        return SignatureEvidence(item.owner, item.instance, item.item_key,
                                 item.family, item.species, 'e'*64)


class Slots(SlotFixture):
    def test_default_off_does_not_create_a_database(self):
        with self.assertRaisesRegex(PermissionError, 'no reviewed live'):
            open_equipment_slots(self.path)
        self.assertFalse(self.path.exists())

    def test_all_ten_slots_and_same_type_distinct_ring_instances_persist(self):
        db = self.ledger()
        expected = []
        for slot, kind in SLOTS.items():
            piece = self.item(kind)
            self.assertEqual(db.equip(self.a, slot, piece.instance, uuid4()), 'applied')
            expected.append((slot, piece.instance, piece.item_key))
        self.assertEqual(tuple(SLOTS),('head','chest','legs','feet','necklace','ring_1','ring_2','relic','weapon','shield'))
        self.assertEqual(expected[5][2], expected[6][2])  # Same ring type is permitted.
        self.assertNotEqual(expected[5][1], expected[6][1])
        reopened = self.ledger()
        self.assertEqual([(r.slot,r.instance,r.item_key) for r in reopened.snapshot(self.a)],expected)
        self.assertEqual(reopened.snapshot(self.b),())

    def test_wrong_owner_kind_bad_identity_and_duplicate_location_refused(self):
        db = self.ledger()
        item = self.item()
        for owner, slot in [(self.b,'ring_1'),(self.a,'shield'),(self.a,'extra_ring')]:
            with self.subTest(owner=owner,slot=slot), self.assertRaises(Refused):
                db.equip(owner,slot,item.instance,uuid4())
        self.auth.items[(self.a,item.instance)] = replace(item,identity_evidence='client says yes')
        with self.assertRaisesRegex(Refused, 'unverified item'):
            db.equip(self.a,'ring_1',item.instance,uuid4())
        self.assertEqual(db.snapshot(self.a),())
        self.auth.items[(self.a,item.instance)] = item
        db.equip(self.a,'ring_1',item.instance,uuid4())
        with self.assertRaisesRegex(Refused, 'instance already equipped'):
            db.equip(self.a,'ring_2',item.instance,uuid4())
        self.item(owner=self.b, instance=item.instance)
        self.auth.items.pop((self.a,item.instance))  # Item moved externally; stored intent remains stale.
        with self.assertRaisesRegex(Refused, 'instance already equipped'):
            db.equip(self.b,'ring_1',item.instance,uuid4())
        self.assertEqual(db.snapshot(self.b),())
        self.assertEqual(self.remove_active(db,self.a,'ring_1',item.instance,uuid4()),'applied')
        self.assertEqual(db.equip(self.b,'ring_1',item.instance,uuid4()),'applied')

    def test_signature_requires_exact_person_piece_family_species_and_definition(self):
        db = self.ledger()
        item = self.item(signature=True)
        approval = self.proof(item)
        request = uuid4()
        for fake in (None, replace(approval,owner=self.b), replace(approval,instance=uuid4()),
                     replace(approval,item_key='origins:other_ring'), replace(approval,family='F008'),
                     replace(approval,species='cobblemon:diglett'), replace(approval,evidence_sha256='not verified')):
            with self.subTest(fake=fake), self.assertRaisesRegex(Refused, 'explicit signature'):
                self.auth.proofs[item.instance] = fake
                db.equip(self.a,'ring_1',item.instance,request)
            self.assertEqual(db.snapshot(self.a),())
        self.auth.proofs[item.instance] = approval
        self.assertEqual(db.equip(self.a,'ring_1',item.instance,request),'applied')
        self.assertEqual(db.snapshot(self.a)[0].family,'F007')
        self.auth.proofs.clear()
        self.assertEqual(self.remove_active(db,self.a,'ring_1',item.instance,uuid4()),'applied')
        with self.assertRaisesRegex(Refused, 'explicit signature'):
            db.equip(self.a,'ring_2',item.instance,uuid4())

    def test_replay_is_durable_and_cannot_restore_or_remove_new_binding(self):
        db = self.ledger()
        first, second = self.item(), self.item()
        put, remove = uuid4(), uuid4()
        db.equip(self.a,'ring_1',first.instance,put)
        old_generation=db.equipped_generation(self.a,'ring_1')
        db.unequip(self.a,'ring_1',first.instance,remove,generation=old_generation)
        fresh = self.ledger()
        self.assertEqual(fresh.equip(self.a,'ring_1',first.instance,put),'replay')
        self.assertEqual(fresh.snapshot(self.a),())
        fresh.equip(self.a,'ring_1',second.instance,uuid4())
        self.assertEqual(fresh.unequip(self.a,'ring_1',first.instance,remove,generation=old_generation),'replay')
        for mutate in (
            lambda: fresh.unequip(self.a,'ring_1',first.instance,uuid4(),generation=old_generation),
            lambda: fresh.equip(self.a,'ring_1',first.instance,uuid4()),
            lambda: fresh.equip(self.a,'ring_2',first.instance,put),
            lambda: fresh.unequip(self.b,'ring_1',first.instance,remove,generation=old_generation),
            lambda: fresh.equip(UUID(int=0),'ring_2',first.instance,uuid4()),
        ):
            with self.assertRaises(Refused):
                mutate()
        self.assertEqual(fresh.snapshot(self.a)[0].instance,second.instance)

    def test_commit_failure_rolls_back_slot_and_request_as_one_operation(self):
        db, piece, request = self.ledger(), self.item(), uuid4()
        with sqlite3.connect(self.path) as external:
            external.execute("""CREATE TRIGGER fixture_reject_request BEFORE INSERT ON equipment_requests_v1
             BEGIN SELECT RAISE(ABORT,'fixture write aborted'); END""")
        with self.assertRaisesRegex(sqlite3.IntegrityError, 'fixture write aborted'):
            db.equip(self.a,'ring_1',piece.instance,request)
        self.assertEqual(db.snapshot(self.a),())
        with sqlite3.connect(self.path) as external:
            external.execute('DROP TRIGGER fixture_reject_request')
        self.assertEqual(db.equip(self.a,'ring_1',piece.instance,request),'applied')

    def test_two_connections_cannot_equip_one_item_twice(self):
        db, piece = self.ledger(), self.item()
        ready = Barrier(2,timeout=5)
        def attempt(slot):
            branch = _EquipmentSlots(self.path,self.auth)
            try:
                ready.wait()
                return branch.equip(self.a,slot,piece.instance,uuid4())
            except Refused:
                return 'refused'
            finally:
                branch.close()
        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertCountEqual(pool.map(attempt,('ring_1','ring_2')),['applied','refused'])
        self.assertEqual(len(db.snapshot(self.a)),1)


if __name__ == '__main__':
    unittest.main()
