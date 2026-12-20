from dataclasses import replace
from uuid import uuid4
from unittest.mock import patch

from private_slots import ProfileSlot, SLOTS
from test_private_slots import SlotFixture


class ProfileViews(SlotFixture):
    def test_returns_all_ten_positions_including_empty_slots_and_does_not_write(self):
        db = self.ledger()
        shield, ring = self.item('shield'), self.item()
        db.equip(self.a,'shield',shield.instance,uuid4())
        db.equip(self.a,'ring_1',ring.instance,uuid4())
        changes = db._db.total_changes
        rows = db.validated_profile(self.a)
        self.assertEqual(tuple(row.slot for row in rows), tuple(SLOTS))
        self.assertEqual(sum(row.status == 'empty' for row in rows),8)
        found = {row.slot:row for row in rows}
        self.assertEqual(found['shield'].binding.instance,shield.instance)
        self.assertEqual(found['ring_1'].status,'verified')
        self.assertEqual(found['ring_2'],ProfileSlot('ring_2','empty'))
        self.assertEqual(db._db.total_changes,changes)
        self.assertEqual(db.validated_profile(self.b),
                         tuple(ProfileSlot(s,'empty') for s in SLOTS))

    def test_revokes_missing_and_changed_ownership_without_disturbing_other_slots(self):
        db = self.ledger()
        first, second = self.item(), self.item()
        db.equip(self.a,'ring_1',first.instance,uuid4())
        db.equip(self.a,'ring_2',second.instance,uuid4())
        changes = db._db.total_changes
        for response in (None, replace(first,owner=self.b), replace(first,identity_evidence='revoked'),
                         replace(first,item_key='origins:replacement_id')):
            with self.subTest(response=response):
                self.auth.items[(self.a,first.instance)] = response
                view = {r.slot:r for r in db.validated_profile(self.a)}
                self.assertEqual(view['ring_1'],ProfileSlot('ring_1','unavailable'))
                self.assertEqual(view['ring_2'].status,'verified')
                self.assertEqual(view['ring_2'].binding.instance,second.instance)
                self.assertEqual(db._db.total_changes,changes)
        self.auth.items[(self.a,first.instance)] = first
        self.assertEqual(db.validated_profile(self.a)[5].status,'verified')
        self.assertEqual(len(db.snapshot(self.a)),2)

    def test_signature_revocation_is_checked_live_after_reopen_or_provider_failure(self):
        db = self.ledger()
        signature, regular = self.item(signature=True), self.item()
        proof = self.proof(signature)
        self.auth.proofs[signature.instance] = proof
        db.equip(self.a,'ring_1',signature.instance,uuid4())
        db.equip(self.a,'ring_2',regular.instance,uuid4())
        reopened = self.ledger()
        for response in (None, replace(proof,instance=regular.instance), replace(proof,owner=self.b),
                         replace(proof,species='cobblemon:swinub')):
            with self.subTest(response=response):
                self.auth.proofs[signature.instance] = response
                rows = reopened.validated_profile(self.a)
                self.assertEqual(rows[5],ProfileSlot('ring_1','unavailable'))
                self.assertEqual(rows[6].status,'verified')
        with patch.object(self.auth,'signature_eligibility',side_effect=TimeoutError('private host')):
            rows = reopened.validated_profile(self.a)
        self.assertEqual(rows[5],ProfileSlot('ring_1','unavailable'))
        self.assertEqual(rows[6].status,'verified')
        self.auth.items[(self.a,signature.instance)] = replace(signature,family=None,species=None)
        self.assertEqual(reopened.validated_profile(self.a)[5],ProfileSlot('ring_1','unavailable'))
        self.assertEqual(reopened._db.total_changes,0)

    def test_profile_does_not_reuse_validity_across_a_concurrent_slot_removal(self):
        db = self.ledger()
        first = self.item()
        second = self.item('weapon')
        db.equip(self.a,'ring_1',first.instance,uuid4())
        db.equip(self.a,'weapon',second.instance,uuid4())
        other = self.ledger()
        original = self.auth.owned_item
        def owned(owner, instance):
            if instance == first.instance:
                self.remove_active(other,self.a,'ring_1',first.instance,uuid4())
            return original(owner,instance)
        changes = db._db.total_changes
        with patch.object(self.auth,'owned_item',side_effect=owned):
            rows = {r.slot:r for r in db.validated_profile(self.a)}
        self.assertEqual(rows['ring_1'],ProfileSlot('ring_1','unavailable'))
        self.assertEqual(rows['weapon'].status,'verified')
        self.assertEqual(db._db.total_changes,changes)
        self.assertEqual(db.validated_profile(self.a)[5],ProfileSlot('ring_1','empty'))
