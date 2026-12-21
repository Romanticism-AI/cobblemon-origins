import json,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from scan import scan
def cube(name,a,b):
 return {'name':name,'from':a,'to':b,'origin':[8,8,8],'rotation':[0,0,0]}
class CoplanarScan(unittest.TestCase):
 def test_same_side_exposed_and_hidden(self):
  with TemporaryDirectory() as t:
   r=Path(t);p=r/'a.bbmodel';a=cube('a',[1,1,2],[4,4,3]);b=cube('b',[2,2,2],[5,5,4]);p.write_text(json.dumps({'name':'a','elements':[a,b]}));s=scan(r)
   self.assertEqual(len(s['candidates']),1);self.assertEqual(s['candidates'][0]['overlapArea'],4)
   p.write_text(json.dumps({'name':'a','elements':[a,b,cube('nearer',[1,1,1],[5,5,1.5])]}));self.assertEqual(scan(r)['candidates'],[])
 def test_touching_or_separate_depth_are_not_same_plane(self):
  with TemporaryDirectory() as t:
   r=Path(t);p=r/'a.bbmodel';p.write_text(json.dumps({'name':'a','elements':[cube('a',[1,1,1],[4,4,3]),cube('b',[4,1,1],[6,4,3]),cube('c',[1,1,3],[4,4,4])]}));self.assertEqual(scan(r)['candidates'],[])
if __name__=='__main__':unittest.main()
