from dataclasses import replace
from hashlib import sha256
import unittest
from uuid import uuid4

import iceglass_commercial_miner as m
import iceglass_slot_plan as s

def uid():return str(uuid4())

class Slots(unittest.TestCase):
    def setUp(self):
        self.owner,self.session,self.world,self.serial=uid(),uid(),uid(),uid()
        self.base=m.Order(uid(),self.owner,self.session,self.world,100,123,'issue',self.serial,0,
                          (0,)*6,(0,)*6,0,18,0,None)
        self.unrelated=s.Cell(sha256(b'native unrelated normalized component').hexdigest(),7)
        self.snap=s.InventorySlots(self.owner,self.session,self.world,0,0,
                                  (None,)*40+(self.unrelated,))
    def held(self,uses=18):
        return s.pick_cell(m.Tool(m.PICK,self.owner,self.serial,1,2,423215,'minecraft:stone_pickaxe',uses,'mainhand'))
    def setcells(self,snap,**kw):
        x=list(snap.cells)
        for i,c in kw.items():x[int(i)]=c
        return replace(snap,cells=tuple(x))
    def test_issue_harvest_and_smelting_exact_slot_conservation(self):
        p=s.build(self.base,self.snap)
        self.assertEqual(p.edited,(0,))
        self.assertEqual(p.after.cells[0].commercial_tool.hand,"mainhand")
        self.assertTrue(s.verify_observed(p,p.after))
        self.assertEqual(p.after.cells[40],self.unrelated)
        held=self.setcells(p.after,**{'0':self.held()})
        harvest=replace(self.base,nonce=uid(),action='harvest',revision=1,old_uses=18,new_uses=15,
                        slot=2,after=(0,0,1,0,0,0),marker=uid())
        hp=s.build(harvest,held)
        self.assertEqual(hp.edited,(0,2));self.assertEqual(hp.after.cells[2],s.material_cell(2,1))
        next_snap=self.setcells(hp.after,**{'2':s.material_cell(2,1),'3':s.material_cell(2,4)})
        forge=replace(harvest,nonce=uid(),action='smelt',revision=2,old_uses=15,new_uses=15,
                      slot=4,before=(0,0,5,0,0,0),after=(0,0,3,0,0,1),marker=None)
        fp=s.build(forge,next_snap)
        self.assertEqual(fp.edited,(2,3,4))
        self.assertIsNone(fp.after.cells[2]);self.assertEqual(fp.after.cells[3].count,3)
        self.assertEqual(fp.after.cells[4],s.material_cell(5,1))
        self.assertFalse(s.verify_observed(fp,self.setcells(fp.after,**{'40':None})))
        self.assertFalse(s.verify_observed(fp,replace(fp.after,revision=4)))
    def test_exact_native_grade_and_duplicate_pick_refused(self):
        before=self.setcells(self.snap,**{'0':self.held(),'2':s.material_cell(0,2)})
        o=replace(self.base,action='smelt',slot=4,before=(2,0,0,0,0,0),after=(0,0,0,1,0,0),old_uses=18,new_uses=18)
        for bad in (self.setcells(before,**{'40':self.held()}),
                    self.setcells(before,**{'40':s.Cell(self.held().unit_digest,1)}),
                    self.setcells(before,**{'2':replace(s.material_cell(0,2),unit_digest=s.MATERIAL_DIGESTS[1])}),
                    self.setcells(before,**{'4':self.unrelated}),
                    replace(before,selected=1)):
            with self.assertRaises(m.Refused):s.build(o,bad)
    def test_repair_and_recovery_preserve_other_slots_and_low_grade_order(self):
        before=self.setcells(self.snap,**{'0':self.held(1),'2':s.material_cell(0,1),
                                        '3':s.material_cell(1,1),'4':s.material_cell(2,4)})
        recovery=replace(self.base,action='recovery',slot=5,old_uses=1,new_uses=1,
                         before=(1,1,4,0,0,0),after=(0,0,4,1,0,0))
        rp=s.build(recovery,before)
        self.assertEqual(rp.edited,(2,3,5));self.assertEqual(rp.after.cells[4].count,4)
        with self.assertRaisesRegex(m.Refused,'least grades'):
            s.build(replace(recovery,after=(1,1,2,1,0,0)),before)
        repair=replace(recovery,action='repair',revision=1,slot=None,old_uses=1,new_uses=9,
                       before=recovery.after,after=(0,0,4,0,0,0))
        p=s.build(repair,rp.after)
        self.assertEqual(p.edited,(0,5))
        self.assertEqual(p.after.cells[0].commercial_tool.uses,9)
        self.assertTrue(s.verify_observed(p,p.after))

if __name__=='__main__':unittest.main()
