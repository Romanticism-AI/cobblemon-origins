from dataclasses import replace
from pathlib import Path
from uuid import UUID
import os,unittest
from capture_ball_economy_review import *
u=lambda i:str(UUID(int=i))
class CaptureBallStockTest(unittest.TestCase):
 def setUp(self):
  self.reg=StockRegistry(u(2),GEOMETRY,COBBLEMON,tuple((v,str(i+1)*64) for i,v in enumerate(ITEMS)),True)
 def fixture(self,realm='Articuno',credits=(4,1,1,0)):
  cells=[None]*41;cells[0]=Cell(APR,self.reg.get(APR),4,True);cells[1]=Cell(METAL,self.reg.get(METAL),1,True);cells[2]=Cell(RAW,self.reg.get(RAW),1,True);cells[3]=Cell(METAL,'f'*64,4,False);cells[40]=Cell(RAW,'e'*64,3,False);s=Snapshot(u(1),u(2),realm,3,1,1,0,None,tuple(cells),credits);r=Request(u(3),s.owner,s.world,realm,'artisan_assemble',100,True,True,True,True);return s,r
 def test_three_realms_same_stock_and_repair_reserve(self):
  for realm in REALMS:
   s,r=self.fixture(realm);p=plan(self.reg,r,s);self.assertEqual((p.after.credits,p.after.cells[3],p.after.cells[40],p.work_ticks),((0,1,0,4),s.cells[3],s.cells[40],40));self.assertEqual((p.outputs[0][1],p.outputs[0][2]),(BALL,4));self.assertEqual(p.after.cells[0].count,4)
 def test_no_free_stock_and_custom_repair_rejection(self):
  s,r=self.fixture(credits=(0,1,1,0));
  with self.assertRaises(ValueError):plan(self.reg,r,s)
  s,r=self.fixture();cells=list(s.cells);cells[1]=None
  with self.assertRaises(ValueError):plan(self.reg,r,replace(s,cells=tuple(cells)))
  for k in ('bench_radius_verified','paid_workshop_authority','exclusive_native_writer','vanilla_stock_recipe_suppressed'):
   with self.assertRaises(ValueError):plan(self.reg,replace(r,**{k:False}),s)
  with self.assertRaises(ValueError):plan(replace(self.reg,actual_loaded_native_verified=False),r,s)
 def test_refine_and_split_ball_stack(self):
  s,r=self.fixture();p=plan(self.reg,replace(r,action='blacksmith_refine'),s);self.assertEqual(p.after.credits,(4,0,2,0));self.assertEqual(p.after.cells[3],s.cells[3]);cells=list(s.cells);cells[4]=Cell(BALL,self.reg.get(BALL),63,True);p=plan(self.reg,r,replace(s,cells=tuple(cells)));self.assertEqual(p.outputs,((4,BALL,1),(0,BALL,3)))
 def test_full_inventory_no_partial_and_offhand_not_craft_source(self):
  s,r=self.fixture();cells=[Cell('minecraft:dirt','f'*64,64,False) for _ in range(41)];cells[0]=Cell(APR,self.reg.get(APR),5,True);cells[1]=Cell(METAL,self.reg.get(METAL),2,True);s=replace(s,cells=tuple(cells));
  with self.assertRaises(ValueError):plan(self.reg,r,s)
  cells[0]=Cell('minecraft:dirt','f'*64,64,False);cells[40]=Cell(APR,self.reg.get(APR),4,True)
  with self.assertRaises(ValueError):plan(self.reg,r,replace(s,cells=tuple(cells)))
 def test_actual_route_and_released_recipe(self):
  jar=os.getenv('ORIGINS_RELEASED_COBBLEMON');geo=os.getenv('ORIGINS_FINAL_PHYSICAL_GEOMETRY')
  if not jar or not geo:self.skipTest('exact Jar and map required')
  r=Review(Path(jar).read_bytes(),Path(geo).read_bytes(),SURVEY.read_bytes());self.assertEqual(r.cert,{v:240 for v in REALMS});self.assertEqual(len(r.nodes),15)
if __name__=='__main__':unittest.main()
