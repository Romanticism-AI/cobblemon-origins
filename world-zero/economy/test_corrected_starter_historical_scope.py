"""Exact paid Workshop historical cutoff, real SQLite common signed roster.
Test-only independent owner/settlement keys; no native payout."""
import sqlite3,tempfile,unittest,json
from pathlib import Path
from uuid import UUID
from hmac import digest
from dataclasses import replace
from types import SimpleNamespace
from corrected_owner_fence import CorrectedOwnerFenceJournal,Plan,Settlement,DOMAIN,WOODLAND,GEOMETRY,PACKSET,LANES,canonical
from corrected_starter_parts import paid_workshop_scopes
U=lambda n:str(UUID(int=n));H=lambda n:format(n,'064x')
class Host:
 def current_authenticated(self,*a):return True
 def exclusive_native_freeze(self,*a):return True
 def independently_durable_lane_commit(self,*a):return True
class Test(unittest.TestCase):
 def test_exact_signed_cutoff_and_tamper(self):
  with tempfile.TemporaryDirectory()as d:
   key={x:bytes([i+1])*32 for i,x in enumerate(sorted(LANES))};owner=U(1);session=U(2);world=U(3);deployment=U(4);c=CorrectedOwnerFenceJournal(Path(d)/'common',world,deployment,WOODLAND,GEOMETRY[WOODLAND],PACKSET,key,b'Z'*32,Host());db=sqlite3.connect(Path(d)/'local',isolation_level=None);workshop=SimpleNamespace(db=db)
   try:
    db.execute("CREATE TABLE orders(nonce TEXT PRIMARY KEY,owner TEXT,phase TEXT,scope BLOB)")
    plans=[]
    for i,t in enumerate((100,200,300),1):
     p=Plan(WOODLAND,GEOMETRY[WOODLAND],PACKSET,world,deployment,owner,session,U(10+i),'WORKSHOP',i,t,t+40,H(999+i));seal=digest(key[p.lane],DOMAIN+b'PLAN\0'+canonical(p.body()),'sha256');c.reserve(p,seal,t);c.start(p,seal,t+1);v=Settlement(p,H(100+i),H(200+i),t+2);c.settle(v,digest(key[p.lane],DOMAIN+b'SETTLE\0'+canonical(v.body()),'sha256'));db.execute("INSERT INTO orders VALUES(?,?,'COMMITTED',?)",(p.nonce,owner,canonical(p.body())));plans.append(p)
    self.assertEqual(paid_workshop_scopes(workshop,c,owner),tuple(plans));self.assertEqual(paid_workshop_scopes(workshop,c,owner,200),tuple(plans[:2]));self.assertEqual(paid_workshop_scopes(workshop,c,owner,99),())
    p=plans[0];changed=replace(p,observed=500,expires=540);db.execute('UPDATE orders SET scope=? WHERE nonce=?',(canonical(changed.body()),p.nonce))
    with self.assertRaises(ValueError):paid_workshop_scopes(workshop,c,owner,200)
    db.execute('UPDATE orders SET scope=? WHERE nonce=?',(canonical(p.body()),p.nonce));db.execute('DELETE FROM orders WHERE nonce=?',(p.nonce,))
    with self.assertRaises(ValueError):paid_workshop_scopes(workshop,c,owner,200)
    db.execute("INSERT INTO orders VALUES(?,?,'COMMITTED',?)",(p.nonce,owner,canonical(p.body())))
    with self.assertRaises(ValueError):paid_workshop_scopes(workshop,c,owner,200)
    db.execute("DELETE FROM orders WHERE nonce=?",(p.nonce,));db.execute("INSERT INTO orders(rowid,nonce,owner,phase,scope) VALUES(1,?,?,'COMMITTED',?)",(p.nonce,owner,canonical(p.body())))
    future=plans[2];tag=c.db.execute('SELECT tag FROM owner_operation WHERE nonce=?',(future.nonce,)).fetchone()[0];c.db.execute('UPDATE owner_operation SET tag=? WHERE nonce=?',(b'x'*32,future.nonce))
    with self.assertRaises(ValueError):paid_workshop_scopes(workshop,c,owner,200)
    c.db.execute('UPDATE owner_operation SET tag=? WHERE nonce=?',(tag,future.nonce))
    self.assertEqual(paid_workshop_scopes(workshop,c,owner,200),tuple(plans[:2]))
    p=plans[0];changed=replace(p,observed=500,expires=540);c.db.execute('UPDATE owner_operation SET plan=? WHERE nonce=?',(canonical(changed.body()),p.nonce));db.execute('UPDATE orders SET scope=? WHERE nonce=?',(canonical(changed.body()),p.nonce))
    with self.assertRaises(ValueError):paid_workshop_scopes(workshop,c,owner,200)
    c.db.execute('UPDATE owner_operation SET plan=? WHERE nonce=?',(canonical(p.body()),p.nonce));db.execute('UPDATE orders SET scope=? WHERE nonce=?',(canonical(p.body()),p.nonce));c.db.execute("UPDATE owner_operation SET lane='HARVEST' WHERE nonce=?",(p.nonce,))
    with self.assertRaises(ValueError):paid_workshop_scopes(workshop,c,owner,200)
    c.db.execute("UPDATE owner_operation SET lane='WORKSHOP' WHERE nonce=?",(p.nonce,));c.db.execute('UPDATE owner_operation SET owner=? WHERE nonce=?',(U(666),p.nonce))
    with self.assertRaises(ValueError):paid_workshop_scopes(workshop,c,owner,200)
    c.db.execute('UPDATE owner_operation SET owner=? WHERE nonce=?',(owner,p.nonce));self.assertEqual(paid_workshop_scopes(workshop,c,owner,200),tuple(plans[:2]))
    # Future local COMMITTED but shared STARTED: cannot be skipped by mutable scope.
    p=replace(future,nonce=U(99),revision=4,observed=400,expires=440);seal=digest(key[p.lane],DOMAIN+b'PLAN\0'+canonical(p.body()),'sha256');c.reserve(p,seal,400);c.start(p,seal,401);db.execute("INSERT INTO orders VALUES(?,?,'COMMITTED',?)",(p.nonce,owner,canonical(p.body())));self.assertEqual(paid_workshop_scopes(workshop,c,owner,200),(*plans[:2],p))
   finally:db.close();c.close()
if __name__=='__main__':unittest.main()
