from dataclasses import replace
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from hashlib import sha256
from multiprocessing import Process
import os
import sqlite3
from uuid import uuid4

import native_title_handover as m
from private_slots import _EquipmentSlots,Refused
from test_private_slots import SlotFixture


def mark(v):return sha256(v.encode()).hexdigest()


class Host:
    """Offline controls; these observations are never eligible for native authority."""
    def __init__(self,world):
        self.world=world
        self.tick=100
        self.originals={}
        self.view=None
        self.commit=None

    def saved_tick(self,world):return self.tick
    def original(self,world,serial):return self.originals.get(serial)
    def current(self,terms):return self.view
    def atomically_committed(self,transfer):return self.commit

    def fresh(self,terms,piece):
        a=m.Seat(terms.sender,uuid4(),terms.world,self.tick,1,12,mark('sender before'),True)
        b=m.Seat(terms.recipient,uuid4(),terms.world,self.tick,3,29,mark('recipient before'),True)
        approvals=(m.Consent(a.owner,a.session,m.digest(terms),self.tick-3,a.slots_revision,5,True),
                   m.Consent(b.owner,b.session,m.digest(terms),self.tick,b.slots_revision,7,True))
        self.view=m.View(terms,a,b,5,7,piece,True,True,True,approvals)

    def feel_paid(self,plan,new_item):
        v=plan.before
        a=m.Side(v.sender,v.sender.slots_revision+1,mark('sender after'),v.sender_slot,0,True)
        b=m.Side(v.recipient,v.recipient.slots_revision+1,mark('recipient after'),v.recipient_slot,1,False)
        self.commit=m.NativeCommit(plan.id,m.digest(plan),plan.terms.world,self.tick,mark(plan.id.hex),
                                   a,b,new_item,plan.terms.epoch+1,True)
        return self.commit


def crash_after_dispatch(path,auth,host,world,id_):
    db=m.HandoverSlots(path,auth,host,world)
    db.dispatch_once(db.restart_plan(id_))
    os._exit(73)


class Titling(SlotFixture):
    def setUp(self):
        super().setUp()
        self.world=uuid4();self.host=Host(self.world)
        self.gear=self.item()
        self.host.originals[self.gear.instance]=m.Genesis(self.world,mark('native-issued-one'),self.gear,1,True)

    def ledger(self):
        db=m.HandoverSlots(self.path,self.auth,self.host,self.world)
        self.addCleanup(db.close)
        return db

    def init(self):
        db=self.ledger()
        db.register_issued(self.gear.instance)
        return db

    def prepare(self,db,piece=None,recipient=None,epoch=1):
        piece=self.gear if piece is None else piece
        t=m.Terms(self.world,uuid4(),piece.owner,recipient or self.b,piece.instance,epoch)
        self.host.fresh(t,piece)
        return db.prepare(t)

    def test_actual_core_installed_slot_blocks_and_stale_provider_denied_on_both_connections(self):
        db=self.init()
        db.equip(self.a,'ring_1',self.gear.instance,uuid4())
        with self.assertRaisesRegex(Refused,'clear the exact'):
            self.prepare(db)
        self.remove_active(db,self.a,'ring_1',self.gear.instance,uuid4())
        p=self.prepare(db)
        # A legacy caller on the same SQL asset cannot accept old current native custody.
        with sqlite3.connect(self.path) as ext:
            n=ext.execute('SELECT COUNT(*) FROM equipment_requests_v1').fetchone()
        plain=_EquipmentSlots(self.path,self.auth);self.addCleanup(plain.close)
        with self.assertRaisesRegex(sqlite3.IntegrityError,'stale equipment custody'):
            plain.equip(self.a,'ring_2',self.gear.instance,uuid4())
        with self.assertRaisesRegex(Refused,'unsettled or stale'):
            db.equip(self.a,'ring_2',self.gear.instance,uuid4())
        with sqlite3.connect(self.path) as ext:
            self.assertEqual(ext.execute('SELECT COUNT(*) FROM equipment_requests_v1').fetchone(),n)
        db.dispatch_once(p)
        future=replace(self.gear,owner=self.b,identity_evidence=mark('B at epoch 2'))
        self.host.feel_paid(p,future)
        self.assertEqual(db.settle(p),'settled')
        self.assertEqual(db.title(self.gear.instance),(future,2,None))
        self.auth.items[(self.b,self.gear.instance)]=future
        with self.assertRaises(Refused):db.equip(self.a,'ring_1',self.gear.instance,uuid4())
        with self.assertRaises(Refused):db.equip(self.b,'head',self.gear.instance,uuid4())
        db.equip(self.b,'ring_1',self.gear.instance,uuid4())
        self.assertEqual(db.snapshot(self.b)[0].instance,self.gear.instance)
        self.assertEqual(db.settle(p),'replay')

    def test_abrupt_unknown_native_dispatch_never_reissues_or_expires(self):
        db=self.init();p=self.prepare(db)
        proc=Process(target=crash_after_dispatch,args=(self.path,self.auth,self.host,self.world,p.id))
        proc.start();proc.join(10)
        self.assertEqual(proc.exitcode,73)
        fresh=self.ledger()
        restored=fresh.restart_plan(p.id)
        self.assertEqual(restored,p)
        with self.assertRaisesRegex(Refused,'already dispatched'):fresh.dispatch_once(restored)
        self.host.tick=1000
        self.assertFalse(fresh.expire_prepared(restored))
        with self.assertRaises(Refused):fresh.settle(restored)
        with self.assertRaises(Refused):fresh.equip(self.a,'ring_1',self.gear.instance,uuid4())

    def test_before_dispatch_expiry_does_not_get_stuck_or_mint_and_nonce_burns(self):
        db=self.init();p=self.prepare(db)
        self.host.tick=p.expires+1
        self.assertTrue(db.expire_prepared(p))
        self.assertEqual(db.title(self.gear.instance),(self.gear,1,None))
        with self.assertRaises(Refused):db.settle(p)
        with self.assertRaises(Refused):db.dispatch_once(p)
        self.host.fresh(p.terms,self.gear)
        with self.assertRaisesRegex(Refused,'already used'):db.prepare(p.terms)
        still_current=db.equip(self.a,'ring_1',self.gear.instance,uuid4())
        self.assertEqual(still_current,'applied')

    def test_native_snapshot_consent_visibility_and_revision_checks(self):
        db=self.init()
        t=m.Terms(self.world,uuid4(),self.a,self.b,self.gear.instance,1)
        self.host.fresh(t,self.gear);good=self.host.view
        for bad in (dict(recipient_slot_empty=False),dict(sender_unique_serial=False),
                    dict(recipient=replace(good.recipient,authenticated=False)),
                    dict(recipient=replace(good.recipient,session=good.sender.session)),
                    dict(consents=(good.consents[0],replace(good.consents[1],concrete_slot=12))),
                    dict(consents=(good.consents[0],replace(good.consents[1],slots_revision=50))),
                    dict(consents=(good.consents[0],replace(good.consents[1],accepted=False)))):
            with self.subTest(bad=bad):
                self.host.view=replace(good,**bad)
                with self.assertRaises(Refused):db.prepare(t)
        self.host.view=good
        transfer=db.prepare(t)
        s=replace(good.sender,slots_revision=good.sender.slots_revision+1)
        c=replace(good.consents[0],slots_revision=s.slots_revision)
        self.host.view=replace(good,sender=s,consents=(c,good.consents[1]))
        with self.assertRaisesRegex(Refused,'generation'):db.dispatch_once(transfer)

    def test_exact_mints_no_currency_and_no_wrong_joint_receipt_or_old_proof(self):
        db=self.init();p=self.prepare(db);db.dispatch_once(p)
        new=replace(self.gear,owner=self.b,identity_evidence=mark('B native epoch'))
        good=self.host.feel_paid(p,new)
        for bad in (dict(atomic_both_persisted=False),dict(epoch=3),dict(world=uuid4()),
                    dict(sender=replace(good.sender,serial_copies=1)),
                    dict(recipient=replace(good.recipient,position=23)),
                    dict(recipient=replace(good.recipient,serial_copies=2)),
                    dict(recipient=replace(good.recipient,after_slots_digest=good.recipient.previous.slots_digest)),
                    dict(item=replace(new,instance=uuid4())),
                    dict(item=replace(new,item_key='origins:changed_definition')),
                    dict(item=replace(new,identity_evidence=self.gear.identity_evidence))):
            self.host.commit=replace(good,**bad)
            with self.assertRaises(Refused):db.settle(p)
            self.assertEqual(db.title(self.gear.instance),(self.gear,1,p.id.hex))
        self.host.commit=good
        self.assertEqual(db.settle(p),'settled')

    def test_trade_back_requires_fresh_epoch_fingerprint_and_old_player_save_never_requalifies(self):
        db=self.init();p=self.prepare(db);db.dispatch_once(p)
        current=replace(self.gear,owner=self.b,identity_evidence=mark('B at epoch 2'))
        self.host.feel_paid(p,current);db.settle(p)
        self.host.tick+=1
        q=self.prepare(db,current,self.a,2);db.dispatch_once(q)
        # A even legitimately reowns the same serial but an older NBT generation is not a new custody proof.
        self.host.feel_paid(q,self.gear)
        with self.assertRaisesRegex(Refused,'fingerprint'):db.settle(q)
        reincarnated=replace(self.gear,identity_evidence=mark('A at epoch 3'))
        self.host.feel_paid(q,reincarnated);db.settle(q)
        self.assertEqual(db.title(self.gear.instance),(reincarnated,3,None))
        with self.assertRaises(Refused):db.equip(self.a,'ring_1',self.gear.instance,uuid4())
        self.auth.items[(self.a,self.gear.instance)]=reincarnated
        self.assertEqual(db.equip(self.a,'ring_1',self.gear.instance,uuid4()),'applied')
        self.assertEqual(db.reconcile_pilot_revocation(self.a,'ring_1',self.gear.instance,uuid4()),False)

    def test_concurrent_legacy_equip_and_cross_owner_fence_have_one_winner(self):
        db=self.init()
        terms=m.Terms(self.world,uuid4(),self.a,self.b,self.gear.instance,1)
        self.host.fresh(terms,self.gear)
        ready=Barrier(2,timeout=5)
        def attempt(kind):
            db_=m.HandoverSlots(self.path,self.auth,self.host,self.world) if kind=='prepare' else _EquipmentSlots(self.path,self.auth)
            try:
                ready.wait()
                if kind=='prepare':db_.prepare(terms)
                else:db_.equip(self.a,'ring_1',self.gear.instance,uuid4())
                return kind
            except (Refused,sqlite3.IntegrityError):
                return 'denied'
            finally:
                db_.close()
        with ThreadPoolExecutor(max_workers=2) as pool:
            result=tuple(pool.map(attempt,('prepare','equip')))
        self.assertEqual(result.count('denied'),1)
        self.assertEqual(bool(db.snapshot(self.a)),result[1]=='equip')
        self.assertEqual(db.title(self.gear.instance)[2] is not None,result[0]=='prepare')

    def test_accounts_cannot_reuse_same_inventory_snapshot_for_parallel_items(self):
        db=self.init();p=self.prepare(db)
        other=self.item(owner=self.b)
        self.host.originals[other.instance]=m.Genesis(self.world,mark('second issued'),other,1,True)
        db.register_issued(other.instance)
        with self.assertRaisesRegex(Refused,'already reserved'):
            self.prepare(db,other,uuid4())
        self.host.tick=p.expires+1
        self.assertTrue(db.expire_prepared(p))
        next_=self.prepare(db,other,uuid4())
        self.assertEqual(db.title(other.instance)[2],next_.id.hex)

    def test_closed_opener_and_same_world_genesis_durable_only(self):
        with self.assertRaises(PermissionError):m.open_handover(self.path)
        self.assertFalse(self.path.exists())
        db=self.ledger()
        real=self.host.originals[self.gear.instance]
        self.host.originals[self.gear.instance]=replace(real,custody_durable=False)
        with self.assertRaises(Refused):db.register_issued(self.gear.instance)
        self.host.originals[self.gear.instance]=real
        db.register_issued(self.gear.instance)
        with self.assertRaises(Refused):db.register_issued(self.gear.instance)
        with self.assertRaises(Refused):m.HandoverSlots(self.path,self.auth,self.host,uuid4())
