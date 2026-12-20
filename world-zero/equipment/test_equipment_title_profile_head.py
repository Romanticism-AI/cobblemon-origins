"""Actual SQLite custody head regressions. Deserialized values are not native profile authority."""
import sqlite3
from uuid import uuid4
from unittest.mock import patch

from equipment_title_profile_head import equipped_title_head
import native_title_handover as m
from test_native_title_handover import Host, mark
from test_private_slots import SlotFixture

class Head(SlotFixture):
    def setUp(self):
        super().setUp()
        self.world=uuid4()
        self.host=Host(self.world)
        self.gear=self.item('feet')
        self.host.originals[self.gear.instance]=m.Genesis(self.world,mark('native-issued-head-test'),self.gear,1,True)

    def ledger(self):
        db=m.HandoverSlots(self.path,self.auth,self.host,self.world)
        self.addCleanup(db.close)
        return db

    def start(self):
        db=self.ledger()
        db.register_issued(self.gear.instance)
        generation=uuid4()
        db.equip(self.a,'feet',self.gear.instance,generation)
        return db,generation

    def test_read_uses_saved_title_and_exact_generation_after_reopen_without_provider(self):
        db,generation=self.start()
        expected=equipped_title_head(db,self.a,'feet')
        self.assertIsNotNone(expected)
        self.assertEqual((expected.generation,expected.epoch,expected.world,expected.issued_fingerprint),
                         (generation,1,self.world,self.gear.identity_evidence))
        fresh=self.ledger()
        # Reader must not call live ownership/consent provider nor write the SQLite DB.
        with patch.object(self.auth,'owned_item',side_effect=AssertionError('reader touched live authority')):
            count=fresh._db.total_changes
            self.assertEqual(equipped_title_head(fresh,self.a,'feet'),expected)
            self.assertIsNone(equipped_title_head(fresh,self.a,'chest'))
            self.assertIsNone(equipped_title_head(fresh,self.b,'feet'))
            self.assertEqual(fresh._db.total_changes,count)
        self.remove_active(db,self.a,'feet',self.gear.instance,uuid4())
        self.assertIsNone(equipped_title_head(fresh,self.a,'feet'))
        replacement=uuid4()
        db.equip(self.a,'feet',self.gear.instance,replacement)
        current=equipped_title_head(fresh,self.a,'feet')
        self.assertEqual(current.generation,replacement)
        self.assertNotEqual(current,expected)

    def test_all_connections_closed_then_reopen_retains_exact_head(self):
        db,generation=self.start()
        expected=equipped_title_head(db,self.a,'feet')
        self.assertEqual(expected.generation,generation)
        db.close()
        with patch.object(self.auth,'owned_item',side_effect=AssertionError('reader touched live authority')):
            reopened=self.ledger()
            count=reopened._db.total_changes
            self.assertEqual(equipped_title_head(reopened,self.a,'feet'),expected)
            self.assertEqual(reopened._db.total_changes,count)

    def test_stale_history_owner_and_partial_transfer_fail_closed(self):
        db,_=self.start()
        with sqlite3.connect(self.path) as wrong:
            wrong.execute('UPDATE gear_title SET pending=?',(uuid4().hex,))
        self.assertIsNone(equipped_title_head(db,self.a,'feet'))
        with sqlite3.connect(self.path) as wrong:
            wrong.execute('UPDATE gear_title SET pending=NULL')
            wrong.execute('INSERT INTO gear_title_history VALUES(?,?,?,?,?)',
                (self.gear.instance.hex,2,self.b.hex,mark('new epoch'),mark('new exact save')))
        self.assertIsNone(equipped_title_head(db,self.a,'feet'))

    def test_raw_binding_without_accepted_request_never_furnishes_title(self):
        db,_=self.start()
        with sqlite3.connect(self.path) as wrong:
            wrong.execute('DELETE FROM equipment_requests_v1')
        self.assertIsNone(equipped_title_head(db,self.a,'feet'))
