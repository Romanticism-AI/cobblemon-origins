"""Detached signed wire/spool+real SQLite, no client/auth claims."""
import tempfile, unittest, json, base64, os
from pathlib import Path
from uuid import UUID
from hmac import digest
from corrected_owner_fence import *
from corrected_origin_journal import *
from corrected_origin_worker import *
from corrected_starter_service_journal import CorrectedStarterServiceJournal
from corrected_origin_worker_loop import OriginWorkerLoop,CLOCK

class LoopTest(unittest.TestCase):
 def test_exact_spool_home_and_control(self):
  with tempfile.TemporaryDirectory() as root:
   base=Path(root);(base/'source').mkdir(mode=0o700);(base/'control').mkdir(mode=0o700)
   uid=lambda n:str(UUID(int=n));keys={lane:bytes([i+1])*32 for i,lane in enumerate(sorted(LANES))}
   s=CorrectedOwnerFenceJournal(base/"f.db",uid(1),uid(2),WOODLAND,GEOMETRY[WOODLAND],PACKSET,keys,b'Z'*32,object())
   o=CorrectedOriginJournal(s,b'Y'*32,b'X'*32,object(),b'W'*32,b'R'*32,b'N'*32);ss=CorrectedStarterServiceJournal(s,o,object(),b'P'*32,b'Q'*32,b'W'*32,object());w=CorrectedOriginWorker(o,ss,b'A'*32,UUID(int=9));s.host=o.host=ss.host=w
   loop=OriginWorkerLoop(w,base/'source',base/'control'/'frame',b'F'*32)
   owner=UUID(int=3).hex;session=UUID(int=4).hex;tick=2**33
   m=dict(scope=o.scope,owner=owner,session=session,phase="HOME",realm=2,role=0,xp=0,level=1,points=0,talents=[0]*4,revision=1,savedTick=tick+8,previous="none",proof="a"*64)
   def pub(domain,body,key):
    raw=canonical([domain,body]);wire=canonical(dict(raw=base64.b64encode(raw).decode(),tag=digest(key,raw,"sha256").hex()));p=base/'source'/("current.clock" if domain==CLOCK else str(UUID(body["owner"]))+".admission" if domain==ACK and body["phase"]=="ADMISSION" else hashraw(wire)+".receipt");p.write_bytes(wire);p.chmod(0o600)
   def ack(phase,now,p=None):
    pub(ACK,dict(scope=o.scope,boot=UUID(int=9).hex,owner=owner,session=session,phase=phase,intent="0"*64 if phase=="ADMISSION" else hashraw(canonical(m)),nonce="none" if p is None else UUID(p.nonce).hex,tick=now,fresh=phase in ("PREFLIGHT","ADMISSION")),b'A'*32)
   def step(t):
    pub(CLOCK,dict(scope=o.scope,boot=UUID(int=9).hex,tick=t),b'A'*32);return loop.step()
   ack("ADMISSION",tick);step(tick)
   self.assertTrue(json.loads((base/'control'/'frame').read_bytes()[32:])["rows"][0]["fresh"])
   # A truncated latest admission file is not actor absence while old signed tick is valid.
   latest=base/'source'/(uid(3)+".admission");saved=latest.read_bytes();latest.write_bytes(b"{");step(tick);self.assertTrue(json.loads((base/'control'/'frame').read_bytes()[32:])["rows"][0]["fresh"]);latest.write_bytes(saved)
   ack("PREFLIGHT",tick);pub(PLANNED_ROUTE,dict(marker=m,observed=tick),b'Y'*32);step(tick)
   p=s.outstanding(uid(3))[0];self.assertEqual(s._row(p)[1],"reserved")
   self.assertTrue(json.loads((base/'control'/'frame').read_bytes()[32:])["rows"][0]["fresh"])
   ack("RESERVED",tick+2,p);step(tick+2);self.assertEqual(s._row(p)[1],"started")
   pub(OBSERVED,m,b'Y'*32);pub(DURABLE,dict(marker=m,nativeProfileSha=p.intent,nativeFileSha="c"*64,actualWriteTick=tick+8,originAttachment="origins:corrected_origin_profile"),b'X'*32);step(tick+8)
   self.assertEqual(s._row(p)[1],"started")
   ack("READBACK",tick+9,p);step(tick+9);self.assertEqual(s._row(p)[1],"settled")
   frame=(base/'control'/'frame').read_bytes();v=json.loads(frame[32:]);self.assertFalse(v["rows"][0]["fresh"]);self.assertIsNotNone(v["rows"][0]["origin"]);self.assertEqual(frame[:32],digest(b'F'*32,frame[32:],"sha256"))
   out=os.environ.get("ORIGIN_WORKER_CONTROL_FIXTURE")
   if out:Path(out).write_bytes(frame)
   s.close()
if __name__=="__main__":unittest.main()
