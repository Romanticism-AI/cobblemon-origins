"""Detached v2 grade quote policy: no paid native activation or conversion."""
from corrected_lockbank_grade_choice import *
from uuid import UUID
import unittest
U=lambda n:str(UUID(int=n))
class Test(unittest.TestCase):
 def test_least_grade_and_exact_acceptance(self):
  q=Request(U(3),U(1),U(2),U(4),U(10),U(11),100,0,'b'*64,'c'*64,'d'*64,'e'*64,3)
  source=source_identity('1'*64,'2'*64,'3'*64)
  cells=[None]*41
  def put(i,k,g,n):cells[i]=Cell(material_unit(k,g),n,k,g)
  put(1,KEYS[0],1,1);put(2,KEYS[0],2,1);put(3,KEYS[0],3,4);put(4,KEYS[1],2,1);put(5,KEYS[1],3,2)
  stock={(KEYS[0],1):1,(KEYS[0],2):1,(KEYS[0],3):4,(KEYS[1],2):1,(KEYS[1],3):2}
  a=quote(source,q,tuple(cells),stock,'f'*64,160)
  self.assertEqual(grades(a),((KEYS[0],1,1),(KEYS[0],2,1),(KEYS[1],2,1)));self.assertEqual(a.reserve,((KEYS[1],3,1),));self.assertTrue(a.higher)
  c=Confirm(q.owner,q.session,a.sha(),120,True,grades(a));next=confirm(a,c,tuple(cells),stock,'f'*64,120)
  self.assertEqual(next[3],cells[3]);self.assertEqual(next[5],cells[5]);self.assertIsNone(next[4]);self.assertEqual(next[a.slot].digest,fingerprint(tool_text(q.owner,q.serial,12)))
  for bad in (replace(c,explicitHigher=False),replace(c,quoteSha='0'*64),replace(c,grades=((KEYS[0],1,2),)),replace(c,tick=161),replace(c,session=U(5))):
   with self.assertRaises(ValueError):confirm(a,bad,tuple(cells),stock,'f'*64,bad.tick)
  with self.assertRaises(ValueError):confirm(a,c,tuple(cells),stock,'0'*64,120)
  changed=list(cells);changed[2]=None
  with self.assertRaises(ValueError):confirm(a,c,tuple(changed),stock,'f'*64,120)
  # Uncredited native high grades cannot substitute; no raw item conversion.
  with self.assertRaises(ValueError):quote(source,q,tuple(cells),{(KEYS[0],1):1,(KEYS[1],2):1,(KEYS[1],3):1},'f'*64,160)
  put(6,KEYS[0],1,2);put(7,KEYS[1],1,2);stock[(KEYS[0],1)]=3;stock[(KEYS[1],1)]=2
  b=quote(source,q,tuple(cells),stock,'f'*64,160);self.assertFalse(b.higher);self.assertEqual(grades(b),((KEYS[0],1,2),(KEYS[1],1,1)))
  self.assertEqual(confirm(b,Confirm(q.owner,q.session,b.sha(),120,False,grades(b)),tuple(cells),stock,'f'*64,120)[a.slot].digest,next[a.slot].digest)
if __name__=='__main__':unittest.main()
