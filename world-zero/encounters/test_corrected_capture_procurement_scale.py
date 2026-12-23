"""Pure scheduler census tests: no fabricated native owner, release or reward."""
import sqlite3,unittest
from types import SimpleNamespace
from corrected_capture_procurement import Procurement,ACTIVE_CAP,TERMINAL_FRAME_CAP
class Test(unittest.TestCase):
 def test_all_active_and_fair_legacy_terminal_tail(self):
  db=sqlite3.connect(':memory:');db.execute('CREATE TABLE corrected_procurement_request(nonce,source,state,plan,due,terminal)')
  p=object.__new__(Procurement);p.stock=SimpleNamespace(db=db);p.epoch_floor=p.active_cursor=p.terminal_cursor=0
  def add(n,state,due=None,terminal=None):db.execute('INSERT INTO corrected_procurement_request VALUES(?,?,?,?,?,?)',(str(n),'source',state,None,due,terminal))
  for i in range(39):add(i,'RESERVED')
  self.assertTrue(p._capacity());add(39,'READY',100);self.assertFalse(p._capacity())
  for i in range(40,105):add(i,'SETTLED' if i%2 else 'EXPIRED',terminal=99)
  for i in range(105,120):add(i,'OBSERVED')
  for i in range(120,135):add(i,'IGNORED')
  seen=set()
  for _ in range(4):
   rows=p._select(100);self.assertLessEqual(len(rows),ACTIVE_CAP+TERMINAL_FRAME_CAP);self.assertEqual({int(r[1]) for r in rows[:40]},set(range(40)));seen.update(int(r[1]) for r in rows[40:])
  self.assertEqual(seen,set(range(40,105)))
  # Pre-cap historic over-40 active rows cannot starve older records. The
  # exact due set remains preferred; this is scheduling, not authority.
  for i in range(135,155):add(i,'READY',100 if i<140 else None)
  seen=set()
  for _ in range(4):
   rows=p._select(100);a={int(r[1]) for r in rows[:40]};self.assertTrue(set(range(135,140))<=a);seen|=a
  self.assertEqual(seen,set(range(40))|set(range(135,155)))
  self.assertFalse(p._capacity());self.assertTrue(all(r[3] not in ('SETTLED','EXPIRED') for r in p._select(1301)))
  db.close()
if __name__=='__main__':unittest.main()
