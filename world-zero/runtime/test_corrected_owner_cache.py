import tempfile, unittest, os
from pathlib import Path
from base64 import b64encode
from corrected_owner_cache import frame,CACHE,publish as publish_mailbox
from corrected_owner_fence import *
from test_corrected_owner_fence import Host,U,H

class Test(unittest.TestCase):
 def test_snapshot_and_native_fixture(self):
  with tempfile.TemporaryDirectory() as t:
   keys={x:bytes([i+1])*32 for i,x in enumerate(sorted(LANES))};coordinator=b'Z'*32;cache=b'Y'*32
   path=Path(t)/'owner.db';j=CorrectedOwnerFenceJournal(path,U(1),U(2),WOODLAND,GEOMETRY[WOODLAND],PACKSET,keys,coordinator,Host())
   a=Plan(WOODLAND,GEOMETRY[WOODLAND],PACKSET,U(1),U(2),U(3),U(4),U(5),'ORIGIN',1,2**33,2**33+40,H(1))
   sign=lambda p:digest(keys[p.lane],DOMAIN+b'PLAN\0'+canonical(p.body()),'sha256')
   snapshots=[]
   def publish(seq,releases=()):
    r,tag=frame(j,H(100),U(99),seq,cache,releases)
    snapshots.append((r,tag));return json.loads(r)
   self.assertEqual(publish(1)['active'],[])
   j.reserve(a,sign(a),a.observed+1)
   self.assertEqual(len(publish(2)['active']),1)
   j.start(a,sign(a),a.observed+2)
   self.assertEqual(len(publish(3)['active']),1)
   j.quarantine(a)
   original=j.db.execute("SELECT plan FROM owner_operation WHERE nonce=?",(a.nonce,)).fetchone()[0]
   j.db.execute("UPDATE owner_operation SET plan=? WHERE nonce=?",(canonical(dict(a.body(),intent=H(8))),a.nonce))
   with self.assertRaises(Refused):publish(4)
   j.db.execute("UPDATE owner_operation SET plan=? WHERE nonce=?",(original,a.nonce))
   j.db.execute("UPDATE owner_operation SET state='expired' WHERE nonce=?",(a.nonce,))
   with self.assertRaises(Refused):publish(4)
   j.db.execute("UPDATE owner_operation SET state='quarantined' WHERE nonce=?",(a.nonce,))
   # Simultaneously removing the operation and its active attestation does
   # not silently convert a frozen generation into an empty frame.
   row=j.db.execute("SELECT * FROM owner_operation WHERE nonce=?",(a.nonce,)).fetchone()
   mark=j.db.execute("SELECT * FROM owner_cache_state WHERE nonce=?",(a.nonce,)).fetchone()
   j.db.execute("DELETE FROM owner_operation WHERE nonce=?",(a.nonce,))
   j.db.execute("DELETE FROM owner_cache_state WHERE nonce=?",(a.nonce,))
   with self.assertRaises(Refused):publish(4)
   j.db.execute("INSERT INTO owner_operation VALUES(?,?,?,?,?,?,?,?,?,?)",row)
   j.db.execute("INSERT INTO owner_cache_state VALUES(?,?,?,?)",mark)
   s=Settlement(a,H(3),H(4),a.observed+3);tag=digest(keys[a.lane],DOMAIN+b'SETTLE\0'+canonical(s.body()),'sha256');j.settle(s,tag)
   self.assertEqual(len(publish(4,(a,))['releases']),1)
   j.close();j=CorrectedOwnerFenceJournal(path,U(1),U(2),WOODLAND,GEOMETRY[WOODLAND],PACKSET,keys,coordinator,Host())
   self.assertEqual(publish(5,(a,))['active'],[])
   self.assertEqual(len(snapshots),5)
   mailbox=os.getenv('ORIGINS_CORRECTED_OWNER_CACHE_MAILBOX')
   if mailbox:
    path2=Path(mailbox);path2.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    publish_mailbox(path2,j,H(100),U(99),6,cache,(a,))
   else:
    path2=Path(t)/'mailbox'
    publish_mailbox(path2,j,H(100),U(99),6,cache,(a,))
    self.assertEqual(path2.stat().st_mode&0o777,0o600)
   stale=frame(j,H(100),U(99),7,cache,(a,),now=int(__import__('time').time())-11)
   j.db.execute("DELETE FROM owner_cache_state WHERE nonce=?",(a.nonce,))
   with self.assertRaises(Refused):publish(6,(a,))
   j.close()
   fixture=os.getenv('ORIGINS_CORRECTED_OWNER_CACHE_FIXTURE')
   snapshots.append(stale)
   if fixture:Path(fixture).write_text('\n'.join(b64encode(raw).decode()+':'+tag.hex() for raw,tag in snapshots)+'\n')
if __name__=='__main__':unittest.main()
