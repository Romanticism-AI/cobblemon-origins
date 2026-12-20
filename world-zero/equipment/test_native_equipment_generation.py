from dataclasses import replace
import sqlite3
from uuid import uuid4

from private_slots import Refused
from test_private_slots import SlotFixture


class ExactGeneration(SlotFixture):
    def test_same_serial_delayed_new_request_cannot_remove_later_generation(self):
        db=self.ledger();item=self.item();old,new,remove,delayed=uuid4(),uuid4(),uuid4(),uuid4()
        db.equip(self.a,'ring_1',item.instance,old)
        captured=db.equipped_generation(self.a,'ring_1')
        db.unequip(self.a,'ring_1',item.instance,remove,generation=captured)
        db.equip(self.a,'ring_1',item.instance,new)
        fresh=self.ledger()
        self.assertEqual(fresh.equipped_generation(self.a,'ring_1').equipped_by,new)
        count=fresh._db.total_changes
        with self.assertRaisesRegex(Refused,'exact equip generation'):
            fresh.unequip(self.a,'ring_1',item.instance,delayed,generation=captured)
        self.assertEqual(fresh._db.total_changes,count)
        self.assertEqual(fresh.snapshot(self.a)[0].instance,item.instance)
        # Replay the accepted prior removal without replaying its mutation.
        self.assertEqual(fresh.unequip(self.a,'ring_1',item.instance,remove,generation=captured),'replay')
        current=fresh.equipped_generation(self.a,'ring_1')
        with self.assertRaisesRegex(Refused,'different removal generation'):
            fresh.unequip(self.a,'ring_1',item.instance,remove,generation=current)
        self.assertEqual(fresh.unequip(self.a,'ring_1',item.instance,delayed,generation=current),'applied')

    def test_same_public_fields_new_native_issuance_evidence_hidden_only_that_slot(self):
        db=self.ledger();old,shield=self.item(),self.item('shield')
        db.equip(self.a,'ring_1',old.instance,uuid4());db.equip(self.a,'shield',shield.instance,uuid4())
        old_view=db.snapshot(self.a)
        self.auth.items[(self.a,old.instance)]=replace(old,identity_evidence='a'*64)
        fresh=self.ledger()
        self.assertEqual(fresh.snapshot(self.a),old_view)
        self.assertEqual(fresh.validated_profile(self.a)[5].status,'unavailable')
        self.assertEqual(fresh.validated_profile(self.a)[9].status,'verified')
        gen=fresh.equipped_generation(self.a,'ring_1')
        with self.assertRaisesRegex(Refused,'exact equip generation'):
            fresh.unequip(self.a,'ring_1',old.instance,uuid4(),generation=replace(gen,issued_evidence='a'*64))
        # Authentic owner may clear the *old binding* after possession/evidence has changed.
        self.assertEqual(fresh.unequip(self.a,'ring_1',old.instance,uuid4(),generation=gen),'applied')

    def test_scope_write_failure_rolls_back_removal_and_preserves_req_reusability(self):
        db=self.ledger();item=self.item();request=uuid4()
        db.equip(self.a,'ring_1',item.instance,uuid4())
        gen=db.equipped_generation(self.a,'ring_1')
        with sqlite3.connect(self.path) as ext:
            ext.execute("""CREATE TRIGGER reject_scope BEFORE INSERT ON equipment_removal_scope_v2
                       BEGIN SELECT RAISE(ABORT,'reject independent witness'); END""")
        with self.assertRaisesRegex(sqlite3.IntegrityError,'reject independent witness'):
            db.unequip(self.a,'ring_1',item.instance,request,generation=gen)
        self.assertEqual(db.equipped_generation(self.a,'ring_1'),gen)
        with sqlite3.connect(self.path) as ext:ext.execute('DROP TRIGGER reject_scope')
        self.assertEqual(db.unequip(self.a,'ring_1',item.instance,request,generation=gen),'applied')
        self.assertEqual(db.snapshot(self.a),())

    def test_legacy_remove_replay_has_no_matching_generation_and_never_mutates(self):
        db=self.ledger();item=self.item();old_remove=uuid4();old_equip=uuid4()
        db.equip(self.a,'ring_1',item.instance,old_equip)
        # Exact shape of the prior ledger's retained unversioned accepted request.
        with db._txn():
            db._db.execute('DELETE FROM equipment_slots_v1 WHERE owner=? AND slot=?',(self.a.hex,'ring_1'))
            db._db.execute('INSERT INTO equipment_requests_v1 VALUES(?,?,?,?,?)',
                          (old_remove.hex,self.a.hex,'unequip','ring_1',item.instance.hex))
        db.equip(self.a,'ring_1',item.instance,uuid4())
        active=db.equipped_generation(self.a,'ring_1')
        with self.assertRaisesRegex(Refused,'legacy or different'):
            db.unequip(self.a,'ring_1',item.instance,old_remove,generation=active)
        self.assertEqual(db.equipped_generation(self.a,'ring_1'),active)
