from dataclasses import replace
import os
import unittest

from signature_recipes import Quote
from multirealm_repair_guard import *

def tool(key,wear):return ToolState(key,wear,True,True,True,True)
def q(debits):return Quote('review','F028','cobblemon:swinub','feet','common_only',1,debits,0)

class RepairGuard(unittest.TestCase):
    def test_articuno_last_ingot_after_quoted_paid_signature(self):
        mats={('material/frostpine_timber',1):4,('material/frostiron_ingot',1):1}
        debit=q((('material/frostpine_timber',1,2),('material/frostiron_ingot',1,1)))
        before=RecoverySnapshot('Articuno',POLICY,(tool('stillwing_axe',0),tool('moraine_pick',0)),tuple(mats.items()),True)
        with self.assertRaisesRegex(ValueError,'strand moraine_pick'):post_debit(before,mats,debit,forge_qualified=True)
        with self.assertRaisesRegex(ValueError,'missing'):post_debit(replace(before,tools=(tool('stillwing_axe',0),)),mats,debit,forge_qualified=True)
        planned=replace(before,stocks=before.stocks+((('material/frostiron_ore',2),1),(('material/frostiron_ore',3),1)))
        self.assertEqual(post_debit(planned,mats,debit,forge_qualified=True)[0].minimum_raw,2)
        future=replace(before,tools=(tool('stillwing_axe',0),tool('moraine_pick',6)))
        self.assertEqual(post_debit(future,mats,debit,forge_qualified=True)[0].future_cuts,2)
        with self.assertRaisesRegex(ValueError,'strand'):post_debit(replace(future,future_craft_capacity=False),mats,debit,forge_qualified=True)
    def test_zapdos_premium_residual_and_moltres_repair_components(self):
        zmat={('material/stormfern_wrap',2):1,('material/stormfern_fiber',2):1}
        zd=q((('material/stormfern_wrap',2,1),('material/stormfern_fiber',2,1)))
        z=RecoverySnapshot('Zapdos',POLICY,(tool('stormkeeper_shears',2),),tuple(zmat.items()),True)
        with self.assertRaisesRegex(ValueError,'strand'):post_debit(z,zmat,zd,forge_qualified=False)
        # Snapshot and quote must agree about the retained premium Wrap.
        zmat[('material/stormfern_wrap',3)]=1
        z=replace(z,stocks=tuple(zmat.items()))
        self.assertEqual(post_debit(z,zmat,zd,forge_qualified=False)[0].residual,2)
        mmat={('material/cistern_fitting',3):1,('material/blackglass_rivet',3):1}
        md=q((('material/cistern_fitting',3,1),('material/blackglass_rivet',3,1)))
        m=RecoverySnapshot('Moltres',POLICY,(tool('ashford_pick',1),),tuple(mmat.items()),True)
        with self.assertRaisesRegex(ValueError,'strand'):post_debit(m,mmat,md,forge_qualified=False)
        m=replace(m,stocks=m.stocks+((('material/blackglass_copper',1),3),))
        self.assertEqual(post_debit(m,mmat,md,forge_qualified=False)[0].available_raw,3)
        with self.assertRaisesRegex(ValueError,'actual issued'):post_debit(replace(m,tools=(replace(m.tools[0],exact_custody=False),)),mmat,md,forge_qualified=False)
    def test_no_hidden_grade_or_unreviewed_policy(self):
        mats={('material/stormfern_wrap',2):1}
        planned=q((('material/stormfern_wrap',2,1),))
        s=RecoverySnapshot('Zapdos',POLICY,(tool('stormkeeper_shears',12),),tuple(mats.items())+((('material/stormfern_wrap',3),1),),True)
        with self.assertRaisesRegex(ValueError,'disagree'):post_debit(s,mats,planned,forge_qualified=False)
        with self.assertRaisesRegex(ValueError,'policy'):post_debit(replace(s,policy_sha256='0'*64),mats,planned,forge_qualified=False)

if os.getenv('ORIGINS_STAGE_II') and os.getenv('ORIGINS_CURRENT_RUNTIME_ZIP'):
    import sqlite3
    from uuid import uuid4
    from native_gear_genesis_journal import PaidIntent
    from private_slots import OwnedItem,Refused
    from test_native_title_handover import mark
    from test_private_slots import SlotFixture
    from test_signature_paid_entitlement import Host,wire
    from signature_paid_entitlement import OrderEvidence,Escrow,SlotDebit,SOURCE,WorkshopEntitlementSlots
    from signature_recovery_entitlement import RecoveryCheckedWorkshopEntitlementSlots,RecoveryEvidence
    import test_signature_recipes as recipe_test

    class RecoveryHost(Host):
        recovery=None
        def signature_workshop_recovery_before(self,world,serial):return self.recovery

    class RecoveryPaid(SlotFixture):
        @classmethod
        def setUpClass(cls):
            recipe_test.SignatureRecipeTest.setUpClass();cls.helper=recipe_test.SignatureRecipeTest()
            cls.recipe=cls.helper.recipes[0]
        def setUp(self):
            super().setUp()
            self.world=uuid4();self.host=RecoveryHost(self.world);r=self.recipe;p=r.source
            item=OwnedItem(self.a,uuid4(),r.output,p.slot,mark('issued native test'),p.family,'cobblemon:'+p.species,p.grade)
            self.intent=PaidIntent(self.world,uuid4(),uuid4(),item,7,19,mark('paid primary'))
            mats=self.helper.stock(r)
            self.record=OrderEvidence(Escrow(self.intent,uuid4(),SOURCE,'common_only',r.output,18,mark('before payment'),
                (SlotDebit(0,r.common_key,0,p.substitute,0),SlotDebit(2,'material/frostpine_timber',1,mats['material/frostpine_timber',1],2),
                 SlotDebit(3,'material/frostiron_ingot',1,1,0))),self.helper.context(r),tuple(mats.items()),
                tuple(self.helper.descriptors(r,False)),b'')
            self.record=replace(self.record,native_wire=wire(self.record.receipt));self.host.record=self.record;self.host.paid[item.instance]=self.intent
            snap=RecoverySnapshot('Articuno',POLICY,(tool('stillwing_axe',0),tool('moraine_pick',0)),tuple(mats.items()),True)
            e=self.record.receipt;i=self.intent
            self.host.recovery=RecoveryEvidence(i.world,i.item.owner,i.session,i.item.instance,e.order,i.payment,e.pre_payment_generation,e.pre_payment_digest,snap)
        def ledger(self,cls):
            db=cls(self.path,self.auth,self.host,self.world,catalog=recipe_test.CAT.read_bytes(),workshop=recipe_test.WORK,runtime=recipe_test.RUNTIME)
            self.addCleanup(db.close);return db
        def test_unsafe_last_ingot_rejected_then_exact_witness_sealed(self):
            db=self.ledger(RecoveryCheckedWorkshopEntitlementSlots);i=self.intent
            with self.assertRaisesRegex(Refused,'strand moraine_pick'):db.seal_paid(i.item.instance)
            self.assertIsNone(db._db.execute('SELECT 1 FROM signature_recovery_v2').fetchone())
            # Historical v1 cannot bypass the independently selected v2 mode.
            legacy=self.ledger(WorkshopEntitlementSlots)
            with self.assertRaisesRegex(sqlite3.IntegrityError,'repair recovery required'):legacy.seal_paid(i.item.instance)
            w=self.host.recovery
            self.host.recovery=replace(w,snapshot=replace(w.snapshot,stocks=w.snapshot.stocks+((('material/frostiron_ore',2),2),)))
            self.assertEqual(db.seal_paid(i.item.instance),i)
            true=self.host.recovery
            self.host.recovery=replace(true,snapshot=replace(true.snapshot,stocks=true.snapshot.stocks[:-1]+((('material/frostiron_ore',2),3),)))
            with self.assertRaisesRegex(Refused,'witness changed'):db.reserve(i.item.instance)
            self.host.recovery=true;db.reserve(i.item.instance)
        def test_no_implicit_adoption_of_old_paid_escrow(self):
            old=self.ledger(WorkshopEntitlementSlots);old.seal_paid(self.intent.item.instance)
            with self.assertRaisesRegex(Refused,'no migration'):self.ledger(RecoveryCheckedWorkshopEntitlementSlots)

if __name__=='__main__':unittest.main()
