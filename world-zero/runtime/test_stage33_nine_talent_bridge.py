from pathlib import Path
import os,unittest,json
from tempfile import TemporaryDirectory
from uuid import UUID
from hmac import digest
from hashlib import sha256
from stage33_nine_talent_bridge import *
from stage33_owner_fence import LANES,Refused
KEYS={k:bytes([i+55])*32 for i,k in enumerate(sorted(LANES))}
NATIVE=b't'*32;PROFILE=b'p'*32
def u(i):return str(UUID(int=i))
class H:
    bridge=None;durable=True;legacy=True
    def legacy_talent_writer_off(self,m):return self.legacy
    def current_authenticated(self,*a):return True
    def exclusive_native_freeze(self,*a):return True
    def no_native_dispatch(self,*a):return True
    def independently_durable_lane_commit(self,s):return self.durable and self.bridge.durable_matches(s)
class Test(unittest.TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory();path=Path(self.tmp.name);self.h=H()
        self.s=OwnerFenceJournal(path/'owner.db',u(2),u(9),KEYS,b'z'*32,self.h)
        self.b=TalentBridge(path/'talent.db',self.s,NATIVE,PROFILE,self.h,(Path(__file__).resolve().parents[1]/'combat'/'stage33_nine_talent_native_tree.json').read_bytes());self.h.bridge=self.b
    def tearDown(self):self.b.close();self.s.close();self.tmp.cleanup()
    def fixture(self,nonce=10,rev=1,node=2,branch=1,before=None,profileRev=1,xp=4,lv=3,profileSha=None,tick=101,file='d'):
        before=[0]*9 if before is None else before;after=before.copy();after[node-2]=branch
        m=dict(schema=SCHEMA,owner=u(1),world=u(2),deployment=u(9),session=u(3),nonce=u(nonce),stage=STAGE,geometry=GEOMETRY,tree=TREE,role=2,xp=xp,level=lv,profileRevision=profileRev,
            profileSha=profileSha or 'fd0418312474aae6146eb4f873ef5cf65a96f9c41625f2480b731649c57ac505',revision=rev,tick=tick,node=node,branch=branch,before=before,after=after)
        p=Plan(u(2),u(9),u(1),u(3),u(nonce),'TALENT',rev,tick,tick+40,self.b.intent(m))
        profile=dict(scope=dict(deployment=UUID(m['deployment']).hex,world=UUID(m['world']).hex,archive=GEOMETRY,policy=POLICY,stage=STAGE,packset=PACKSET),actor=UUID(m['owner']).hex,session=UUID(m['session']).hex,realm='Articuno',role=2,characterLevel=lv,xp=xp,profileRevision=profileRev,phase='HUNT_XP',observed=tick,nativeProfileSha=m['profileSha'],playerFileSha='e'*64)
        raw=canonical(dict(m,nativeFileSha=file*64,committedTick=tick+3));return p,m,canonical(profile),digest(PROFILE,canonical(['ORIGINS-STAGE33-CURRENT-CHARACTER-PROFILE-V1',profile]),'sha256'),raw,digest(NATIVE,NATIVE_DOMAIN+raw,'sha256')
    def test_chain(self):
        p,m,profile,pt,raw,tag=self.fixture();self.h.legacy=False
        with self.assertRaises(Refused):self.b.prepare(p,m,profile,pt,101)
        self.h.legacy=True;self.b.prepare(p,m,profile,pt,101);self.b.dispatch(p,m,101)
        self.h.durable=False
        with self.assertRaises(Refused):self.b.accept(p,raw,tag)
        self.assertEqual(self.s.outstanding(p.owner)[1],'started')
        self.h.durable=True;self.assertEqual(self.b.accept(p,raw,tag)[0],'settled');self.assertEqual(self.b.accept(p,raw,tag)[0],'replay')
        p,m,profile,pt,raw,tag=self.fixture(11,2,3,2,[1,0,0,0,0,0,0,0,0],tick=105,file='f')
        self.b.prepare(p,m,profile,pt,105);self.b.dispatch(p,m,105);self.b.accept(p,raw,tag)
        self.assertEqual(count(m['after']),2);self.assertFalse(valid(dict(m,node=2,branch=2,before=m['after'])))
        self.assertEqual(self.b.db.execute("SELECT count(*) FROM talent_order WHERE state='SETTLED'").fetchone()[0],2)
        p2,m2,profile,pt,raw,tag=self.fixture(12,3,4,1,m['after'],profileRev=4,xp=6,lv=4,profileSha='a'*64,tick=109,file='b')
        self.b.prepare(p2,m2,profile,pt,109);self.b.dispatch(p2,m2,109)
        with self.assertRaises(Refused):self.b.accept(p2,raw,b'a'*32)
        self.b.accept(p2,raw,tag);self.assertEqual(count(m2['after']),3)
    def test_native_wire(self):
        path=os.getenv('ORIGINS_NINE_TALENT_JAVA_GOLDEN')
        if not path:self.skipTest('actual Java source not supplied')
        value=next(x.split('Nine talent plan=',1)[1] for x in Path(path).read_text().splitlines() if 'Nine talent plan=' in x).encode()
        p,m,*_=self.fixture(11,2,3,2,[1,0,0,0,0,0,0,0,0],tick=102,file='f')
        self.assertEqual(value,canonical(m));self.assertTrue(valid(m))
if __name__=='__main__':unittest.main()
