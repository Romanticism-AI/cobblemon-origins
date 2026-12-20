from dataclasses import replace
import os
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

from private_slots import OwnedItem, Refused, _EquipmentSlots, open_equipment_slots
from pilot_signature import Actor, Bond, Pilot
from test_private_slots import SlotFixture


class PilotSignature(SlotFixture):
    @classmethod
    def setUpClass(cls):
        catalog=os.environ.get('ORIGINS_STAGE_II_CATALOG')
        runtime=os.environ.get('ORIGINS_CURRENT_RUNTIME_ZIP')
        if not catalog and not runtime:
            import unittest
            raise unittest.SkipTest('exact Stage II catalog and runtime required for pilot integration')
        cls.catalog=Path(catalog).read_bytes()
        cls.runtime=Path(runtime).read_bytes()
        cls.workshop=(Path(__file__).resolve().parents[1]/'profession_chains.json').read_bytes()

    def setUp(self):
        super().setUp()
        self.pilot=Pilot(self.catalog,self.workshop,self.runtime,self)
        self.actors={}
        self.custody={}
        self.rules={r.family:r for r in self.pilot.rules.values()}

    def current_signature_actor(self,owner):
        return self.actors.get(owner)

    def confirmed_signature_item_revoked(self,owner,instance,key,identity):
        return self.custody.get((owner,instance,key,identity))

    def ledger(self, enabled=True):
        db=_EquipmentSlots(self.path,self.auth,signature_pilot=self.pilot if enabled else None)
        self.addCleanup(db.close)
        return db

    def issue(self,family,owner=None,instance=None):
        owner=owner or self.a
        r=self.rules[family]
        item=OwnedItem(owner,instance or uuid4(),r.item_key,r.slot_kind,'a'*64,family,r.species,r.grade)
        self.auth.items[owner,item.instance]=item
        self.seat(family,owner)
        return item

    def seat(self,family,owner=None):
        owner=owner or self.a
        r=self.rules[family]
        self.actors[owner]=Actor(owner,uuid4(),'b'*64,True,6 if family=='F033' else 3,
             Bond(uuid4(),owner,family,r.species,True),frozenset(r.types),frozenset({family}))

    def test_hunter_two_issued_signatures_pass_and_aron_stays_reserved(self):
        db=self.ledger()
        a=self.issue('F028',self.a)
        m=self.issue('F075',self.b)
        self.assertEqual(db.equip(self.a,'feet',a.instance,uuid4()),'applied')
        self.assertEqual(db.equip(self.b,'relic',m.instance,uuid4()),'applied')
        self.assertEqual(len(db.validated_profile(self.a)),10)
        self.assertEqual(db.validated_profile(self.b)[7].status,'verified')
        z=self.issue('F033',self.a)
        for role in (0,1,2,3,4,5,6):
            self.actors[self.a]=replace(self.actors[self.a],canonical_class=role)
            with self.subTest(role=role),self.assertRaisesRegex(Refused,'not eligible'):
                db.equip(self.a,'chest',z.instance,uuid4())
        self.assertEqual(len(db.snapshot(self.a)),1)

    def test_disabled_or_stripped_identity_never_falls_back_to_generic(self):
        item=self.issue('F028')
        off=self.ledger(False)
        self.auth.proofs[item.instance]=self.proof(item)
        with self.assertRaisesRegex(Refused,'authority is off'):
            off.equip(item.owner,'feet',item.instance,uuid4())
        db=self.ledger()
        for updated in (replace(item,grade=True),replace(item,grade=2),
                        replace(item,family=None,species=None,grade=None),
                        replace(item,item_key=item.item_key+'_spoofed'),
                        replace(item,slot_kind='legs')):
            self.auth.items[self.a,item.instance]=updated
            with self.assertRaises(Refused):
                db.equip(self.a,'feet',item.instance,uuid4())
        self.assertEqual(db.snapshot(self.a),())

    def test_actor_species_family_affinity_class_and_owner_are_independent(self):
        db=self.ledger()
        item=self.issue('F028')
        good=self.actors[self.a]
        for actor in (replace(good,account=self.b),replace(good,authenticated=False),
                      replace(good,canonical_class=4),replace(good,bond=None),
                      replace(good,bond=replace(good.bond,standard_root=False)),
                      replace(good,bond=replace(good.bond,owner=self.b)),
                      replace(good,bond=replace(good.bond,family='F075')),
                      replace(good,bond=replace(good.bond,species='cobblemon:dewgong')),
                      replace(good,elemental_affinity=frozenset({'Fire'})),
                      replace(good,eligible_families=frozenset({'F075'}))):
            self.actors[self.a]=actor
            with self.assertRaises(Refused):
                db.equip(self.a,'feet',item.instance,uuid4())
        self.actors[self.a]=good
        with patch.object(self,'current_signature_actor',side_effect=[good,replace(good,session=uuid4())]):
            with self.assertRaisesRegex(Refused,'unavailable'):
                db.equip(self.a,'feet',item.instance,uuid4())
        with patch.object(self.auth,'owned_item',side_effect=[item,None]):
            with self.assertRaisesRegex(Refused,'changed'):
                db.equip(self.a,'feet',item.instance,uuid4())

    def test_confirmed_affinity_revoke_clears_after_restart_but_timeout_does_not(self):
        db=self.ledger()
        item=self.issue('F075')
        request=uuid4()
        db.equip(self.a,'relic',item.instance,request)
        reopened=self.ledger()
        with patch.object(self,'current_signature_actor',return_value=None):
            self.assertFalse(reopened.reconcile_pilot_revocation(self.a,'relic',item.instance,request))
            self.assertEqual(reopened.validated_profile(self.a)[7].status,'unavailable')
        self.assertEqual(len(reopened.snapshot(self.a)),1)
        actor=self.actors[self.a]
        self.actors[self.a]=replace(actor,elemental_affinity=frozenset())
        self.assertTrue(reopened.reconcile_pilot_revocation(self.a,'relic',item.instance,request))
        self.assertEqual(reopened.validated_profile(self.a)[7].status,'empty')
        self.assertEqual(reopened.equip(self.a,'relic',item.instance,request),'replay')
        self.assertFalse(reopened.reconcile_pilot_revocation(self.a,'relic',item.instance,request))
        self.actors[self.a]=actor
        self.assertEqual(reopened.equip(self.a,'relic',item.instance,uuid4()),'applied')

    def test_instance_global_uniqueness_and_revocation_preserve_aba(self):
        db=self.ledger()
        item=self.issue('F028')
        first,latest=uuid4(),uuid4()
        db.equip(self.a,'feet',item.instance,first)
        # Native custody provider moves one issued instance to a different owner.
        other=self.issue('F028',self.b,item.instance)
        self.auth.items.pop((self.a,item.instance))
        with self.assertRaisesRegex(Refused,'already equipped'):
            db.equip(self.b,'feet',item.instance,uuid4())
        self.custody[(self.a,item.instance,item.item_key,item.identity_evidence)]=True
        self.assertTrue(db.reconcile_pilot_revocation(self.a,'feet',item.instance,first))
        self.assertEqual(db.equip(self.b,'feet',other.instance,uuid4()),'applied')
        # ABA in the new owner's same slot: old equip generation cannot revoke a replacement.
        older=uuid4()
        SlotFixture.remove_active(db,self.b,'feet',other.instance,uuid4())
        db.equip(self.b,'feet',other.instance,older)
        SlotFixture.remove_active(db,self.b,'feet',other.instance,uuid4())
        db.equip(self.b,'feet',other.instance,latest)
        self.actors[self.b]=replace(self.actors[self.b],eligible_families=frozenset())
        self.assertFalse(db.reconcile_pilot_revocation(self.b,'feet',other.instance,older))
        self.assertTrue(db.reconcile_pilot_revocation(self.b,'feet',other.instance,latest))

    def test_public_opener_still_refuses(self):
        with self.assertRaises(PermissionError):
            open_equipment_slots(self.path)
        self.assertFalse(self.path.exists())
