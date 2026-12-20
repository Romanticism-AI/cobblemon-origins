from dataclasses import replace
import sqlite3
from uuid import UUID, uuid4

from native_gear_genesis_journal import IssuanceSlots, PaidIntent, PrimaryProof
from native_title_handover import Genesis, HandoverSlots
from private_slots import OwnedItem, Refused
from signature_paid_entitlement import Escrow, OrderEvidence, SlotDebit, SOURCE, WorkshopEntitlementSlots
from test_native_gear_genesis_journal import FakeHost
from test_native_title_handover import mark
from test_private_slots import SlotFixture
import test_signature_recipes as recipe_test
from signature_pilot_debit_wire import parse


def wire(r):
    i=r.intent
    scope=SOURCE+'/'+r.output.removeprefix('origins_signature:')+'/'+r.path+'/q'+str(i.item.grade)
    header=('origins/pilot-signature-debit/1',scope,i.world.hex,i.item.owner.hex,i.session.hex,i.item.instance.hex,
            r.order.hex,i.payment.hex,str(i.slot),str(r.pre_payment_generation),r.pre_payment_digest,
            str(i.pre_record_generation),i.pre_record_digest)
    lines=['\t'.join(header)]
    lines.extend('\t'.join(map(str,(x.slot,x.key,x.grade,x.before,x.after))) for x in r.debit_slots)
    return ('\n'.join(lines)+'\n').encode('ascii')


class Host(FakeHost):
    record=None
    def signature_workshop_primary_debit(self,world,serial):return self.record


class EscrowTests(SlotFixture):
    @classmethod
    def setUpClass(cls):
        recipe_test.SignatureRecipeTest.setUpClass()
        cls.helper=recipe_test.SignatureRecipeTest()
        cls.recipe=cls.helper.recipes[0]

    def setUp(self):
        super().setUp()
        self.world=uuid4();self.host=Host(self.world);r=self.recipe;p=r.source
        item=OwnedItem(self.a,uuid4(),r.output,p.slot,mark('issued native components'),p.family,'cobblemon:'+p.species,p.grade)
        self.intent=PaidIntent(self.world,uuid4(),uuid4(),item,7,19,mark('paid primary'))
        mats=self.helper.stock(r)
        self.record=OrderEvidence(Escrow(self.intent,uuid4(),SOURCE,'common_only',r.output,18,mark('before payment'),
            (SlotDebit(0,r.common_key,0,p.substitute,0),SlotDebit(2,'material/frostpine_timber',1,mats['material/frostpine_timber',1],2),
             SlotDebit(3,'material/frostiron_ingot',1,1,0))),self.helper.context(r),tuple(mats.items()),
             tuple(self.helper.descriptors(r,False)),b'')
        self.record=replace(self.record,native_wire=wire(self.record.receipt))
        self.host.record=self.record;self.host.paid[item.instance]=self.intent

    def ledger(self):
        db=WorkshopEntitlementSlots(self.path,self.auth,self.host,self.world,
           catalog=recipe_test.CAT.read_bytes(),workshop=recipe_test.WORK,runtime=recipe_test.RUNTIME)
        self.addCleanup(db.close);return db

    def test_exact_workshop_route_and_legacy_route_cannot_bypass(self):
        db=self.ledger();i=self.intent
        legacy=IssuanceSlots(self.path,self.auth,self.host,self.world);self.addCleanup(legacy.close)
        with self.assertRaisesRegex(sqlite3.IntegrityError,'entitlement required'):legacy.reserve(i.item.instance)
        self.assertEqual(db.seal_paid(i.item.instance),i)
        with self.assertRaises(Refused):db.seal_paid(i.item.instance)
        old=HandoverSlots(self.path,self.auth,self.host,self.world);self.addCleanup(old.close)
        self.host.originals[i.item.instance]=Genesis(self.world,mark('wrong route'),i.item,1,True)
        with self.assertRaisesRegex(sqlite3.IntegrityError,'not adopted custody'):old.register_issued(i.item.instance)
        db.reserve(i.item.instance);db.dispatch_once(i)
        self.host.primary[i.item.instance]=PrimaryProof(i,i.item.identity_evidence,20,mark('final primary'),7,1,True)
        self.assertEqual(db.adopt(i),(i.item,1,None))

    def test_cross_route_slot_partial_or_reserve_debit_refused(self):
        db=self.ledger();r=self.record.receipt;d=r.debit_slots
        for suspect in (replace(r,source='origins:wild_reward/v1'),
                        replace(r,debit_slots=(replace(d[0],slot=6),*d[1:])),
                        replace(r,debit_slots=(replace(d[0],after=1),*d[1:])),
                        replace(r,debit_slots=(d[0],replace(d[1],after=1),d[2])),
                        replace(r,debit_slots=(d[0],d[1],replace(d[2],slot=7))),
                        replace(r,path='rare_substitution')):
            self.host.record=replace(self.record,receipt=suspect)
            with self.subTest(suspect=suspect),self.assertRaises(ValueError):db.seal_paid(self.intent.item.instance)
        self.host.record=self.record
        db.seal_paid(self.intent.item.instance)

    def test_changed_order_or_duplicate_save_never_requalifies(self):
        db=self.ledger();i=self.intent
        db.seal_paid(i.item.instance)
        altered=replace(self.record.receipt,order=uuid4())
        self.host.record=replace(self.record,receipt=altered,native_wire=wire(altered))
        with self.assertRaisesRegex(Refused,'missing or changed'):db.reserve(i.item.instance)
        other=replace(i,item=replace(i.item,instance=uuid4()),payment=uuid4())
        altered=replace(self.record.receipt,intent=other,order=uuid4())
        self.host.record=replace(self.record,receipt=altered,native_wire=wire(altered))
        with self.assertRaisesRegex(Refused,'already consumed'):db.seal_paid(other.item.instance)


    def test_strict_wire_and_cross_language_golden_native_vector(self):
        db=self.ledger()
        r=self.record.receipt
        i=replace(r.intent,world=UUID(int=1),item=replace(r.intent.item,owner=UUID(int=2),instance=UUID(int=4)),
            session=UUID(int=3),payment=UUID(int=6),pre_record_digest='2'*64)
        golden=replace(r,intent=i,order=UUID(int=5),pre_payment_digest='1'*64)
        payload=wire(golden)
        parsed=parse(payload)
        self.assertEqual(parsed.digest,'0401430e284a3a9ccd2ef056dbecf796f971e90e2cdcc2a231cdcbeff5ffcc71')
        self.assertEqual(parsed.lines,((0,'origins:drop_shared_glacial_shard',0,12,0),
            (2,'material/frostpine_timber',1,4,2),(3,'material/frostiron_ingot',1,1,0)))
        for raw in (True,{},memoryview(payload),payload+b'\n',payload[:-1],payload.replace(b'\n',b'\r\n'),
                    payload.replace(b'\t18\t',b'\t018\t'),payload.replace(b'\n3\t',b'\n2\t'),
                    payload.replace(b'f028/trackplate_greaves',b'f033/riveted_oreguard')):
            self.host.record=replace(self.record,native_wire=raw)
            with self.subTest(raw=raw),self.assertRaisesRegex(ValueError,'invalid sealed native signature'):
                db.seal_paid(self.intent.item.instance)
        self.host.record=replace(self.record,native_wire=payload)
        with self.assertRaisesRegex(Refused,'scope differs'):
            db.seal_paid(self.intent.item.instance)

    def test_pre_wire_rows_cannot_be_migrated_or_claimed(self):
        db=self.ledger();db.seal_paid(self.intent.item.instance)
        with sqlite3.connect(self.path) as con:
            con.execute("UPDATE signature_entitlement_v1 SET receipt=?",('f'*64,))
        with self.assertRaisesRegex(Refused,'no implicit migration'):
            self.ledger()
        legacy=IssuanceSlots(self.path,self.auth,self.host,self.world);self.addCleanup(legacy.close)
        with self.assertRaisesRegex(sqlite3.IntegrityError,'entitlement required'):
            legacy.reserve(self.intent.item.instance)
