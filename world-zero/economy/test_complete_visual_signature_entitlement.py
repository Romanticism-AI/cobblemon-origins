from dataclasses import replace
from pathlib import Path
from uuid import UUID,uuid4
import sqlite3,unittest
from hashlib import sha256
from native_gear_genesis_journal import IssuanceSlots,PaidIntent,PrimaryProof
from native_title_handover import digest
from private_slots import OwnedItem,Refused
from signature_paid_entitlement import Escrow,OrderEvidence,SlotDebit,SOURCE,WorkshopEntitlementSlots
from signature_complete_visual_wire import PLAN,GENESIS,PROFILE,RESOURCE,DATA,common,parse_plan,parse_genesis
from complete_visual_signature_entitlement import CompleteVisualWorkshopEntitlementSlots
from test_signature_paid_entitlement import Host,wire
from test_private_slots import SlotFixture
from test_native_title_handover import mark
import test_signature_recipes as recipe_test

class VisualHost(Host):
    plan=None;receipt=None
    def complete_signature_visual_plan(self,world,serial):return self.plan
    def durable_complete_signature_visual_genesis(self,world,serial):return self.receipt

def native_plan(i,legacy,before=None,after=None):
    return ('\t'.join((PLAN,*common(i,legacy),before or mark('visual before'),after or mark('visual after'),PROFILE,RESOURCE,DATA))+'\n').encode('ascii')

def native_receipt(i,legacy,plan,p):
    v=parse_plan(plan,i,legacy)
    return ('\t'.join((GENESIS,*v.common,digest(i),v.before_inventory,v.after_inventory,str(p.generation),p.primary_digest,PROFILE,RESOURCE,DATA))+'\n').encode('ascii')

class CompleteVisualTests(SlotFixture):
    @classmethod
    def setUpClass(cls):
        recipe_test.SignatureRecipeTest.setUpClass();cls.helper=recipe_test.SignatureRecipeTest();cls.recipe=cls.helper.recipes[0]
    def setUp(self):
        super().setUp();self.world=uuid4();self.host=VisualHost(self.world);r=self.recipe;p=r.source
        item=OwnedItem(self.a,uuid4(),r.output,p.slot,mark('combined visual native title'),p.family,'cobblemon:'+p.species,p.grade);self.intent=PaidIntent(self.world,uuid4(),uuid4(),item,7,19,mark('paid primary'));mats=self.helper.stock(r)
        self.record=OrderEvidence(Escrow(self.intent,uuid4(),SOURCE,'common_only',r.output,18,mark('before payment'),(SlotDebit(0,r.common_key,0,p.substitute,0),SlotDebit(2,'material/frostpine_timber',1,mats['material/frostpine_timber',1],2),SlotDebit(3,'material/frostiron_ingot',1,1,0))),self.helper.context(r),tuple(mats.items()),tuple(self.helper.descriptors(r,False)),b'')
        self.record=replace(self.record,native_wire=wire(self.record.receipt));self.host.record=self.record;self.host.paid[item.instance]=self.intent;self.host.plan=native_plan(self.intent,self.record.native_wire)
    def ledger(self,kind=CompleteVisualWorkshopEntitlementSlots):
        db=kind(self.path,self.auth,self.host,self.world,catalog=recipe_test.CAT.read_bytes(),workshop=recipe_test.WORK,runtime=recipe_test.RUNTIME);self.addCleanup(db.close);return db
    def test_exact_combined_title_recovery_and_legacy_adoption_refused(self):
        db=self.ledger();i=self.intent;self.assertEqual(db.seal_paid(i.item.instance),i);db.reserve(i.item.instance);db.dispatch_once(i)
        primary=PrimaryProof(i,i.item.identity_evidence,20,mark('actual primary visual commit'),7,1,True);self.host.primary[i.item.instance]=primary
        legacy=IssuanceSlots(self.path,self.auth,self.host,self.world);self.addCleanup(legacy.close)
        # Same legacy paid wire and current native title fingerprint are not sufficient for marked visual escrow.
        with self.assertRaisesRegex(sqlite3.IntegrityError,'complete visual native genesis receipt required'):legacy.adopt(i)
        with self.assertRaises(Refused):db.adopt(i)
        self.host.receipt=native_receipt(i,self.record.native_wire,self.host.plan,primary)
        old=self.host.receipt
        for bad in (old.replace(PROFILE.encode(),b'old-profile'),old.replace(RESOURCE.encode(),b'0'*64),old.replace(digest(i).encode(),b'9'*64),old.replace(mark('visual after').encode(),b'a'*64),old.replace(primary.primary_digest.encode(),b'b'*64),old+b'\n'):
            self.host.receipt=bad
            with self.subTest(bad=bad),self.assertRaises(ValueError):db.adopt(i)
        self.host.receipt=old;db.close();reopened=self.ledger();self.assertEqual(reopened.recovery(i.item.instance),(i,'dispatched'));self.assertEqual(reopened.adopt(i),(i.item,1,None))
        with self.assertRaises(Refused):reopened.adopt(i)
    def test_no_legacy_escrow_migration_and_wrong_plan(self):
        db=self.ledger();i=self.intent;old=self.host.plan
        self.host.plan=old.replace(DATA.encode(),b'9'*64)
        with self.assertRaises(ValueError):db.seal_paid(i.item.instance)
        self.host.plan=old;legacy=self.ledger(WorkshopEntitlementSlots);legacy.seal_paid(i.item.instance)
        with self.assertRaisesRegex(Refused,'no visual migration'):db.seal_paid(i.item.instance)
        with self.assertRaisesRegex(Refused,'no legacy adoption'):db.reserve(i.item.instance)
    def test_changed_plan_after_seal_never_dispatches(self):
        db=self.ledger();i=self.intent;db.seal_paid(i.item.instance);self.host.plan=native_plan(i,self.record.native_wire,mark('other before'),mark('other after'))
        with self.assertRaisesRegex(Refused,'missing or changed'):db.reserve(i.item.instance)

class NativeGolden(unittest.TestCase):
    def test_actual_native_golden_matches_python_scope_and_receipt(self):
        d=Path(__file__).parent/'fixtures/complete_visual_native';legacy=(d/'paid-debit.bin').read_bytes();plan=(d/'visual-plan.bin').read_bytes();receipt=(d/'visual-genesis.bin').read_bytes()
        self.assertEqual(sha256(legacy).hexdigest(),'0401430e284a3a9ccd2ef056dbecf796f971e90e2cdcc2a231cdcbeff5ffcc71');self.assertEqual(sha256(plan).hexdigest(),'db681467208e420cf8815229836d886b4b463bb75712353ed9e70e2e2f939a03');self.assertEqual(sha256(receipt).hexdigest(),'5c0f4d98e9cf49be2a230cf25d4bce8b589f84a6edf8652256d083306acc3278')
        i=PaidIntent(UUID(int=1),UUID(int=6),UUID(int=3),OwnedItem(UUID(int=2),UUID(int=4),'origins_signature:f028/trackplate_greaves','feet','819df9462f63ff1ac882ce6553cc0554d574829f5b1b1f2e3612c2e70ee55706','F028','cobblemon:swinub',1),7,19,'2'*64)
        self.assertEqual(digest(i),'6e84212f6715abec897df74a0d531c6526048dd893be45851055a08d5825ee6b');p=PrimaryProof(i,i.item.identity_evidence,20,'3'*64,7,1,True);v=parse_plan(plan,i,legacy);self.assertEqual(parse_genesis(receipt,v,legacy,p).primary,p)
        for bad in (receipt[:-1],receipt+b'\n',receipt.replace(b'\t19\t',b'\t019\t'),receipt.replace(b'\tf028',b'\tf033'),receipt.replace(RESOURCE.encode(),b'9'*64),receipt.replace(i.item.identity_evidence.encode(),b'a'*64)):
            if bad==receipt:continue
            with self.assertRaises(ValueError):parse_genesis(bad,v,legacy,p)
if __name__=='__main__':unittest.main()
