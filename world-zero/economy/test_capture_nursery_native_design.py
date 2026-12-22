import unittest,os,json
from pathlib import Path
from capture_nursery_native_design import *
class Nursery(unittest.TestCase):
 def setUp(self):
  self.node={'id':'nursery_fixture','resource':APR,'host':[2,2,0],'stance':[1,2,0]}
  self.occupied={(1,y,0) for y in range(1,5)}
  self.earth={(3,1,0),(2,1,1),(2,1,-1)}
 def read(self,p):return 'minecraft:tuff' if p in self.earth else 'minecraft:air'
 def test_attached_native_plant(self):
  layout,fruit,support=footprint(self.node,'Articuno',self.occupied,self.read)
  self.assertEqual(fruit,(2,3,0));self.assertEqual(support,(3,3,0));self.assertEqual(layout[fruit],state(APR,age='3',facing='east'))
  self.assertEqual(layout[support],state(LEAF));self.assertEqual(layout[3,2,0],state(LOG,axis='y'))
  self.assertFalse(layout.keys()&self.occupied)
 def test_side_or_refusal(self):
  layout,fruit,support=footprint(self.node,'Zapdos',self.occupied|{(3,3,0)},self.read)
  self.assertNotEqual(support,(3,3,0));self.assertEqual(layout[support],state(LEAF))
  with self.assertRaises(ValueError):footprint(self.node,'Moltres',self.occupied|{(3,3,0),(2,3,1),(2,3,-1)},self.read)
  with self.assertRaises(ValueError):footprint(self.node,'Moltres',self.occupied,lambda _:None)
 def test_copper_exact(self):
  node={**self.node,'resource':RAW}
  self.assertEqual(footprint(node,'Moltres',self.occupied,self.read),({(2,2,0):state(ORE)},(2,2,0),None))
  with self.assertRaises(ValueError):footprint(node,'Moltres',self.occupied|{(2,2,0)},self.read)
 def test_survey_actual_fifteen(self):
  raw=SURVEY.read_bytes();self.assertEqual(h(raw),SURVEY_SHA);survey=json.loads(raw)
  self.assertEqual(set(survey['realms']),set(REALMS));self.assertEqual(sum(len(r['nodes']) for r in survey['realms'].values()),15)
  for a in survey['realms'].values():
   self.assertEqual(a['roundTripEdges'],240)
   self.assertEqual([n['resource'] for n in a['nodes']],[APR]*4+[RAW])
 def test_pinned_release(self):
  path=os.getenv('ORIGINS_COBBLEMON_JAR')
  if not path:self.skipTest('exact pinned jar path not supplied')
  raw=Path(path).read_bytes();self.assertFalse(release(raw)['nativeRegistryLoaded'])
  with self.assertRaises(ValueError):release(raw+b'x')
if __name__=='__main__':unittest.main()
