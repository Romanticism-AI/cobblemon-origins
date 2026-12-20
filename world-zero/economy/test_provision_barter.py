"""Actual shared SQLite settlement; native commits below are deliberately test fixtures."""
from dataclasses import replace
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import private_barter as b
import private_barter_settlement as s
from provision_barter import DIGESTS, MOLTRES, ZAP, TERMS, TERMS_SHA, ProvisionApproval, _ProvisionBarterSettlement,open_provision_barter
from test_private_barter_settlement import Host,JOB,T,WORLD,receipt,u,view


def provide(base):
    legs=[]
    for i,(person,product) in enumerate(zip(base.people,(ZAP,MOLTRES),strict=True)):
        avatar=person.observation
        real=(avatar.inventory[0],avatar.inventory[1],b.Cell(product,2))+(None,)*33
        units=(person.unit_fingerprints[0],person.unit_fingerprints[1],DIGESTS[avatar.realm])+(None,)*33
        legs.append(replace(person,observation=replace(avatar,inventory=real),unit_fingerprints=units))
    return replace(base,people=tuple(legs))


class Provisions(Host):
    def __init__(self,court):
        super().__init__(court);self.override=None
    def approved_provision_terms(self,world,room,nonce):
        if self.override is not None:return self.override
        c=self.court
        return tuple(ProvisionApproval(p.observation.uuid,p.session,p.inventory_revision,c.people[1-i].observation.uuid,
                                        c.rendezvous,c.nonce,c.approvals[i].consent.tick,TERMS_SHA)
                     for i,p in enumerate(c.people))


@unittest.skipUnless(os.getenv('ORIGINS_PROVISION_BARTER_PACKS'),'exact optional Cook archives required')
class ProvisionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p=Path(os.environ['ORIGINS_PROVISION_BARTER_PACKS'])
        cls.silt=(p/'ORIGINS-Rushwater-Siltbud-Cook-CHECKED-DO-NOT-INSTALL.zip').read_bytes()
        cls.soot=(p/'ORIGINS-Ember-Scrape-Sootcap-Cook-CHECKED-DO-NOT-INSTALL.zip').read_bytes()

    def setUp(self):
        folder=TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path=Path(folder.name)/'trade.sqlite'
        self.h=Provisions(provide(view(u(99),u(100),realms=(2,3))))
        self.db=self.open(True)

    def open(self,create=False):
        d=_ProvisionBarterSettlement(self.path,WORLD,JOB,self.h,siltbud=self.silt,sootcap=self.soot,
                                     initialize_absent=create)
        self.addCleanup(d.close)
        return d

    def prepare(self,n=200):
        v=self.h.court
        return self.db.prepare(True,u(n),v.rendezvous,v.nonce)

    def test_exact_tangible_matched_food_not_gold_or_input_stock(self):
        order=self.prepare()
        left,right=order.legs
        for p,old,new in ((left,ZAP,MOLTRES),(right,MOLTRES,ZAP)):
            self.assertEqual(p.before[:2],p.after[:2]) # no raw reserve or tool mutation
            self.assertEqual((p.outgoing_slot,p.incoming_slot),(2,3))
            self.assertEqual(p.after[2:4],(b.Cell(old,1),b.Cell(new,1)))
            self.assertEqual(p.repair_stock_retained,3 if p.realm==2 else 4)
        self.assertEqual(left.units_after[3],DIGESTS[3])
        self.assertEqual(right.units_after[3],DIGESTS[2])
        self.assertEqual(TERMS[2].nutrition,TERMS[3].nutrition)
        self.assertLess(TERMS[2].eat_ticks,TERMS[3].eat_ticks)
        self.assertLess(TERMS[2].saturation_tenths,TERMS[3].saturation_tenths)
        self.assertEqual(self.db.take_handoff(True,self.db.handoff(True,order)),order)
        self.h.commit=receipt(order,T)
        self.assertTrue(self.db.settle(order))
        self.assertIsNone(self.db.settle(order))
        self.assertEqual(self.open().recover(order.request)[1],'S')

    def test_reject_spoofed_food_terms_and_short_raw_reserve_before_holding(self):
        v=self.h.court;a,c=v.people
        real,p2=self.h.approved_provision_terms(WORLD,v.rendezvous,v.nonce)
        for override in ((replace(real,shown_terms_sha256='0'*64),p2),
                         (replace(real,revision=real.revision+1),p2),
                         (replace(real,tick=T-1),p2),(real,real)):
            self.h.override=override
            with self.assertRaises(b.Refused):self.prepare()
        self.h.override=None
        for wrong in (replace(a,unit_fingerprints=(*a.unit_fingerprints[:2],'0'*64,*a.unit_fingerprints[3:])),
                      replace(a,observation=replace(a.observation,inventory=(b.Cell(b.fiber(1),1),*a.observation.inventory[1:]))),
                      replace(a,observation=replace(a.observation,wear=2)),
                      replace(a,observation=replace(a.observation,inventory=(*a.observation.inventory[:2],b.Cell(b.fiber(1),2),*a.observation.inventory[3:])))):
            self.h.court=replace(v,people=(wrong,c))
            with self.assertRaises(b.Refused):self.prepare()
        self.assertEqual(self.db.db.execute('SELECT COUNT(*) FROM barter_orders').fetchone(),(0,))

    def test_same_account_lock_and_nonce_shared_with_unchanged_raw_lane(self):
        v=self.h.court
        order=self.prepare()
        # Open an ordinary raw lane on the *same* retained world asset.
        raw=s._BarterSettlement(self.path,WORLD,JOB,self.h);self.addCleanup(raw.close)
        self.h.court=provide(view(u(90),u(91),realms=(2,3)))
        with self.assertRaisesRegex(b.Refused,'holds either participant'):
            raw.prepare(True,u(201),u(90),u(91))
        self.h.court=v
        with self.assertRaisesRegex(b.Refused,'request or consent nonce already used'):
            raw.prepare(True,u(202),v.rendezvous,v.nonce)
        with self.assertRaisesRegex(b.Refused,'changed ownership'):
            raw.handoff(True,order) # cannot substitute materials for approved provision terms
        self.assertEqual(self.db.take_handoff(True,self.db.handoff(True,order)),order)

    def test_reopen_ambiguous_cannot_deliver_twice_and_wrong_receipt_refused(self):
        order=self.prepare();token=self.db.handoff(True,order)
        self.assertEqual(self.db.take_handoff(True,token),order)
        other=self.open()
        with self.assertRaises(b.Refused):other.take_handoff(True,token)
        a,c=receipt(order,T).sides
        self.h.commit=replace(receipt(order,T),sides=(replace(a,units_after=a.units_before),c))
        with self.assertRaisesRegex(b.Refused,'partial'):other.settle(order)
        self.h.commit=None
        self.assertIsNone(other.settle(order))
        self.assertEqual(other.recover(order.request)[1],'D')
        self.h.commit=receipt(order,T)
        self.assertTrue(other.settle(order))
        self.assertIsNone(self.db.settle(order))
        with self.assertRaises(PermissionError):open_provision_barter(self.path)


if __name__=='__main__':unittest.main()
