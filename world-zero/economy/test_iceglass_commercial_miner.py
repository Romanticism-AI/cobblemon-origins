from dataclasses import replace
import json
from pathlib import Path
import tempfile
import unittest
from uuid import uuid4

import iceglass_commercial_miner as m

def uid():return str(uuid4())

class Host:
    """Native-host boundary double, not an authenticated or game-world run."""
    def __init__(self,owner,world,marker,tick=100):
        self.p=m.Profile(owner,uid(),world,tick,m.BENCH,1,1,6,15,3,4,3,101,(101,)*3,True,True,True,True)
        self.s=m.Site(world,tick,m.GEOMETRY,m.REGION,m.FACE,m.STANCE,'minecraft:terracotta',marker,1,True,True,True)
        self.i=m.Inventory(owner,self.p.session,world,tick,0,(0,)*6,tuple(range(36)),None)
        self.r=None
    def profile(self,owner):return self.p
    def site(self,world):return self.s
    def inventory(self,owner):return self.i
    def receipt(self,order):return self.r
    def at(self,tick,position=None):
        self.p=replace(self.p,tick=tick,position=position or self.p.position)
        self.s=replace(self.s,tick=tick);self.i=replace(self.i,tick=tick)
    def finish(self,o):
        t=m.Tool(m.PICK,o.owner,o.serial,1,2,423215,'minecraft:stone_pickaxe',o.new_uses,'inventory' if o.action=='issue' else 'mainhand')
        self.r=m.Receipt(o,o.revision+1,o.after,t,o.slot,True)
        return t
    def accept(self,o):
        t=self.finish(o)
        self.i=replace(self.i,stock=o.after,revision=o.revision+1,
                       free_slots=tuple(x for x in self.i.free_slots if x!=o.slot),tool=replace(t,hand='mainhand'))
    def hit(self,tick,nonce=None):
        self.at(tick,m.STANCE)
        return m.Hit(nonce or uid(),self.p.player,self.p.session,self.p.world,tick,self.s.marker,self.i.tool.serial,m.STANCE,True,True)

class Trial(unittest.TestCase):
    def setUp(self):
        self.d=tempfile.TemporaryDirectory();self.addCleanup(self.d.cleanup)
        self.path=Path(self.d.name)/'native-authority.sqlite'
        self.world=uid();self.marker=uid();self.a=Host(uid(),self.world,self.marker);self.b=Host(uid(),self.world,self.marker)
        self.j=m.Journal(self.path,self.world,create=True);self.addCleanup(lambda:self.j.close())
    def reopen(self):
        self.j.close();self.j=m.Journal(self.path,self.world)
    def issue(self,h=None):
        h=h or self.a
        order=self.j.issue(h,h.p.player,uid(),0)
        h.accept(order);self.j.settle(h,h.p.player)
        return order
    def harvest(self,h,tick,step=10,settle=True):
        self.assertIsNone(self.j.strike(h,h.hit(tick)))
        self.assertIsNone(self.j.strike(h,h.hit(tick+step)))
        o=self.j.strike(h,h.hit(tick+2*step))
        if settle:h.accept(o);self.j.settle(h,h.p.player)
        return o
    def test_exact_earned_issuer_not_legacy_or_training_conversion(self):
        h=self.a;p=h.p
        for edits in (dict(level=3,xp=3),dict(level=6,xp=10),dict(service=3),
                     dict(home=2),dict(realm=2),dict(work_receipts=(101,101,102)),
                     dict(expedition_step=2),dict(grounded=False),dict(authenticated=False),
                     dict(dimension='minecraft:the_nether'),dict(position=m.STANCE)):
            h.p=replace(p,**edits)
            with self.assertRaises(m.Refused):self.j.issue(h,h.p.player,uid(),0)
        h.p=p
        h.i=replace(h.i,free_slots=())
        with self.assertRaises(m.Refused):self.j.issue(h,h.p.player,uid(),0)
        h.i=replace(h.i,free_slots=(0,1))
        o=self.j.issue(h,h.p.player,uid(),0)
        self.assertEqual(o.before,o.after) # No owner-bound training stock converted.
        self.reopen()
        with self.assertRaises(m.Refused):self.j.issue(h,h.p.player,uid(),0)
        h.finish(o)
        for bad in (replace(h.r,atomic=False),replace(h.r,revision=0),
                    replace(h.r,tool=replace(h.r.tool,identity='origins_forge_training'))):
            h.r=bad
            with self.assertRaises(m.Refused):self.j.settle(h,h.p.player)
        h.accept(o);self.j.settle(h,h.p.player);self.reopen()
        with self.assertRaises(m.Refused):self.j.issue(h,h.p.player,uid(),1)

    def test_nonce_never_crosses_native_operation_kind(self):
        h=self.a
        order=self.j.issue(h,h.p.player,uid(),0)
        h.accept(order);self.j.settle(h,h.p.player)
        with self.assertRaisesRegex(m.Refused,'replayed'):
            self.j.strike(h,h.hit(100,order.nonce))
        hit=h.hit(100)
        self.assertIsNone(self.j.strike(h,hit))
        h.at(101,m.BENCH);h.i=replace(h.i,stock=(2,0,0,0,0,0))
        with self.assertRaisesRegex(m.Refused,'replayed'):
            self.j.forge(h,h.p.player,hit.nonce,'smelt',1)

    def test_native_interaction_one_tick_delivery_keeps_strike_cadence(self):
        h=self.a;self.issue(h)
        first=h.hit(100);h.at(101)
        self.assertIsNone(self.j.strike(h,first))
        second=h.hit(108)
        self.assertIsNone(self.j.strike(h,second))
        third=h.hit(122);h.at(123)
        o=self.j.strike(h,third)
        self.assertEqual((o.after,o.tick),((0,0,1,0,0,0),123))

    def test_q3_native_strikes_rival_and_regeneration(self):
        self.issue(self.a);self.issue(self.b)
        h=self.a;b=self.b
        first=h.hit(100)
        self.assertIsNone(self.j.strike(h,first))
        with self.assertRaisesRegex(m.Refused,'replayed'):self.j.strike(h,first)
        with self.assertRaises(m.Refused):self.j.strike(b,b.hit(101))
        with self.assertRaises(m.Refused):self.j.strike(h,h.hit(105))
        self.assertIsNone(self.j.strike(h,h.hit(110)))
        h.i=replace(h.i,free_slots=())
        with self.assertRaisesRegex(m.Refused,'clear'):self.j.strike(h,h.hit(120))
        self.assertEqual(self.j.owned(h.p.player,h.p.profile_id)[1],18)
        h.i=replace(h.i,free_slots=(1,2))
        o=self.j.strike(h,h.hit(120))
        self.assertEqual((o.before,o.after,o.old_uses,o.new_uses),((0,)*6,(0,0,1,0,0,0),18,15))
        self.reopen()
        with self.assertRaises(m.Refused):self.j.strike(b,b.hit(122))
        h.accept(o);self.j.settle(h,h.p.player);self.reopen()
        with self.assertRaises(m.Refused):self.j.settle(h,h.p.player)
        with self.assertRaisesRegex(m.Refused,'regrowing'):self.j.strike(b,b.hit(919))
        self.assertIsNone(self.j.strike(b,b.hit(920)))

    def test_lease_expiry_and_exact_native_marker_tool_profile(self):
        self.issue(self.a);self.issue(self.b);h=self.a
        h.i=replace(h.i,tool=replace(h.i.tool,identity='origins_forge_training'))
        with self.assertRaises(m.Refused):self.j.strike(h,h.hit(100))
        h.i=replace(h.i,tool=replace(h.i.tool,identity=m.PICK))
        h.p=replace(h.p,profile_id=102,work_receipts=(102,)*3)
        with self.assertRaises(m.Refused):self.j.strike(h,h.hit(100))
        h.p=replace(h.p,profile_id=101,work_receipts=(101,)*3)
        self.assertIsNone(self.j.strike(h,h.hit(100)))
        self.assertIsNone(self.j.strike(self.b,self.b.hit(200)))
        self.reopen()
        with self.assertRaises(m.Refused):self.j.strike(h,h.hit(199))
        with self.assertRaises(m.Refused):self.j.strike(h,h.hit(210))
        b=self.b
        self.assertIsNone(self.j.strike(b,b.hit(210)))
        x=b.hit(220)
        for bad in (replace(x,native=False),replace(x,marker=uid()),replace(x,direct=False)):
            with self.assertRaises(m.Refused):self.j.strike(b,bad)
        o=self.j.strike(b,x)
        self.assertEqual(o.after[2],1)

    def test_exact_q3_ore_ingot_and_wear_receipts(self):
        h=self.a;self.issue(h)
        self.harvest(h,100);self.harvest(h,920)
        h.at(941,m.BENCH);o=self.j.forge(h,h.p.player,uid(),'smelt',3)
        self.assertEqual(o.before,(0,0,2,0,0,0));self.assertEqual(o.after,(0,0,0,0,0,1))
        h.accept(o);self.j.settle(h,h.p.player)
        o=self.j.forge(h,h.p.player,uid(),'repair',3)
        self.assertEqual((o.old_uses,o.new_uses,o.after),(12,18,(0,)*6))
        h.finish(o);h.r=replace(h.r,stock=(0,0,0,0,0,1))
        with self.assertRaises(m.Refused):self.j.settle(h,h.p.player)
        self.assertEqual(self.j.owned(h.p.player,h.p.profile_id)[1],12)
        h.accept(o);self.j.settle(h,h.p.player);self.reopen()
        with self.assertRaises(m.Refused):self.j.forge(h,h.p.player,uid(),'repair',3)

    def test_source_pins_and_existing_sink(self):
        root=Path(__file__).resolve().parents[1]
        ev=json.loads((root/'qa/evidence/Iceglass-Frostiron-Workface-Offline.json').read_text())
        g=ev['geometry'];self.assertEqual((g['archive'],g['newRegion'],tuple(g['workFeet']),tuple(g['visibleInertFace'])),(m.GEOMETRY,m.REGION,m.STANCE,m.FACE))
        self.assertFalse(g['nodesInstalled']);self.assertFalse(g['runtimeActivated'])
        shelf=(root/'continental/forge_shelf_trial.py').read_text()
        self.assertIn('STAND=(-1677,117,-1654)',shelf)
        self.assertIn('MINIMUM_LEVEL=6',shelf)
        self.assertTrue(all('origins_forge_training' not in s for s in m.MATERIALS))
        self.assertEqual(m.INGOT[2],'minecraft:iron_ingot/423214/origins_forge:realm1/ingot:1b/quality:3')

if __name__=='__main__':unittest.main()
