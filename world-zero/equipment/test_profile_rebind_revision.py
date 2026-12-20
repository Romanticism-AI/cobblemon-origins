"""Regression witness for the dormant profile observer; no game or host activation."""
from dataclasses import replace
from uuid import uuid4
from unittest.mock import patch

from private_slots import ProfileSlot, Refused
from test_private_slots import SlotFixture


class RebindObservation(SlotFixture):
    def rotate_current_binding(self):
        reader, writer = self.ledger(), self.ledger()
        a, b = self.item(signature=True), self.item()
        proof_a = self.proof(a)
        proof_b = replace(proof_a,evidence_sha256='f'*64)
        self.auth.proofs[a.instance] = proof_a
        reader.equip(self.a,'ring_1',a.instance,uuid4())
        reader.equip(self.a,'ring_2',b.instance,uuid4())
        before = reader.snapshot(self.a)
        observations = []
        flipped = False
        eligibility = self.auth.signature_eligibility
        def authority(item):
            nonlocal flipped
            if item.instance != a.instance or flipped:
                return eligibility(item)
            flipped = True
            old = eligibility(item)
            self.assertEqual(old, proof_a)
            self.assertEqual(self.remove_active(writer,self.a,'ring_1',a.instance,uuid4()),'applied')
            self.auth.proofs[a.instance] = proof_b
            self.assertEqual(writer.equip(self.a,'ring_1',a.instance,uuid4()),'applied')
            self.auth.proofs.pop(a.instance)
            observations.append(writer.snapshot(self.a))
            # An already-started check returns earlier evidence, not authority
            # for the newly accepted binding. Signature was revoked meanwhile.
            return old
        writes_before = reader._db.total_changes
        with patch.object(self.auth,'signature_eligibility',side_effect=authority):
            view = {r.slot:r for r in reader.validated_profile(self.a)}
        self.assertEqual([before],observations)  # semantic tuple equal across rebind
        self.assertEqual(reader._db.total_changes,writes_before)  # still only an observation
        self.assertEqual(reader.validated_profile(self.a)[5],ProfileSlot('ring_1','unavailable'))
        self.assertEqual(view['ring_2'].binding.instance,b.instance)
        return view, a

    def test_exact_aba_never_inherits_old_affinity_verification(self):
        view, _ = self.rotate_current_binding()
        self.assertEqual(view['ring_1'],ProfileSlot('ring_1','unavailable'))

    def test_unrelated_slot_change_does_not_poison_two_distinct_rings(self):
        reader,writer=self.ledger(),self.ledger()
        a,b,shield=self.item(),self.item(),self.item('shield')
        self.assertEqual(a.item_key,b.item_key);self.assertNotEqual(a.instance,b.instance)
        reader.equip(self.a,'ring_1',a.instance,uuid4())
        reader.equip(self.a,'ring_2',b.instance,uuid4())
        lookup=self.auth.owned_item
        moved=False
        def authority(owner,instance):
            nonlocal moved
            if instance==a.instance and not moved:
                moved=True
                writer.equip(self.a,'shield',shield.instance,uuid4())
                self.remove_active(writer,self.a,'shield',shield.instance,uuid4())
            return lookup(owner,instance)
        with patch.object(self.auth,'owned_item',side_effect=authority):
            rows={r.slot:r for r in reader.validated_profile(self.a)}
        self.assertEqual(rows['shield'],ProfileSlot('shield','unavailable'))
        self.assertEqual([rows[f'ring_{i}'].binding.instance for i in (1,2)],[a.instance,b.instance])
        self.assertEqual(reader.validated_profile(self.a)[9],ProfileSlot('shield','empty'))

    def test_legacy_unrevisioned_intent_never_verifies_but_fresh_equip_can(self):
        reader=self.ledger()
        a,b=self.item(signature=True),self.item()
        self.auth.proofs[a.instance]=self.proof(a)
        reader.equip(self.a,'ring_2',b.instance,uuid4())
        reader._db.execute('INSERT INTO equipment_slots_v1 VALUES(?,?,?,?,?,?,?,?)',(
            self.a.hex,'ring_1',a.instance.hex,a.item_key,a.family,a.species,a.identity_evidence,'e'*64))
        self.assertEqual(reader.snapshot(self.a)[0].instance,a.instance)
        self.assertEqual(reader.validated_profile(self.a)[5],ProfileSlot('ring_1','unavailable'))
        self.assertEqual(reader.validated_profile(self.a)[6].binding.instance,b.instance)
        self.assertIsNone(reader.equipped_generation(self.a,'ring_1'))
        with self.assertRaisesRegex(Refused,'generation'):
            reader.unequip(self.a,'ring_1',a.instance,uuid4())
        self.assertEqual(reader.validated_profile(self.a)[5].status,'unavailable')
        # The distinct legitimately logged binding can be removed and re-equipped.
        self.remove_active(reader,self.a,'ring_2',b.instance,uuid4())
        reader.equip(self.a,'ring_2',b.instance,uuid4())
        self.assertEqual(reader.validated_profile(self.a)[6].binding.instance,b.instance)
