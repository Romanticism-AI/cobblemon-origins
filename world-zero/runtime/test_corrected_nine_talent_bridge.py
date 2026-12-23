import unittest,tempfile
from pathlib import Path
from uuid import UUID
from hmac import digest
from hashlib import sha256
from corrected_owner_fence import CorrectedOwnerFenceJournal,Plan,Settlement,DOMAIN,WOODLAND,GEOMETRY,PACKSET,LANES,canonical,Refused
from corrected_nine_talent_bridge import CorrectedTalentBridge,SCHEMA,TREE,NATIVE_DOMAIN,valid,GEOMETRY_BASIS,PAIR,SOLO
U=lambda n:str(UUID(int=n));H=lambda n:format(n,'064x')
class Host:
 def __init__(self):self.local=None;self.other=None
 def current_authenticated(self,p,t):return True
 def exclusive_native_freeze(self,p,t):return True
 def no_native_dispatch(self,p):return True
 def independently_durable_lane_commit(self,s):return s==self.other or self.local.durable_matches(s)
 def current_selected_profile_matches(self,v):return True
 def legacy_talent_writer_off(self,m):return True
 def actual_corrected_talent_marker_observed(self,v,mark):return getattr(self,"marker",None)==mark
class Test(unittest.TestCase):
 def test_guardian_two_points_and_native_settlement(self):
  keys={k:bytes([i+1])*32 for i,k in enumerate(sorted(LANES))};host=Host();coordinator=b'Z'*32;native=b'N'*32;profilekey=b'P'*32
  tree=(Path(__file__).resolve().parents[1]/'combat/corrected_woodland_nine_talent_tree.json').read_bytes()
  self.assertEqual(sha256(tree).hexdigest(),TREE)
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);world,dep,owner,session=map(U,(1,2,3,4));shared=CorrectedOwnerFenceJournal(root/'owner.db',world,dep,WOODLAND,GEOMETRY[WOODLAND],PACKSET,keys,coordinator,host)
   local=CorrectedTalentBridge(root/'talent.db',shared,native,profilekey,host,tree);host.local=local
   scope=dict(deployment=UUID(dep).hex,world=UUID(world).hex,archive=GEOMETRY[WOODLAND],stage=WOODLAND,packset=PACKSET,policy="1250634fb849a9e41ca7d46e4f420842ab413078e124acc25d1b4fbc2a4f6296",geometryBasis=GEOMETRY_BASIS,pairSelection=PAIR,soloSelection=SOLO)
   def make(node,branch,rev,prev,clock):
    after=list(prev);after[node-2]=branch;m=dict(schema=SCHEMA,owner=owner,world=world,deployment=dep,session=session,nonce=U(rev+10),stage=WOODLAND,geometry=GEOMETRY[WOODLAND],packset=PACKSET,tree=TREE,role=6,xp=3,level=3,profileRevision=1,profileSha=H(9),revision=rev,tick=clock,node=node,branch=branch,before=prev,after=after)
    v=dict(scope=scope,actor=UUID(owner).hex,session=UUID(session).hex,realm='Moltres',role=6,characterLevel=3,xp=3,profileRevision=1,phase='DUNGEON_REWARD',observed=clock,nativeProfileSha=H(9),playerFileSha=H(10))
    p=Plan(WOODLAND,GEOMETRY[WOODLAND],PACKSET,world,dep,owner,session,m['nonce'],'TALENT',rev+1,clock,clock+40,local.intent(m));tag=digest(profilekey,canonical(['ORIGINS-STAGE33-CURRENT-CHARACTER-PROFILE-V1',v]),'sha256')
    return p,m,canonical(v),tag
   # Actual common owner order includes a prior independent XP mutation.
   # Local talent revision starts at one, common owner revision starts at two.
   first=Plan(WOODLAND,GEOMETRY[WOODLAND],PACKSET,world,dep,owner,session,U(90),'XP',1,(1<<33)-20,(1<<33)-10,H(99))
   seal=digest(keys['XP'],DOMAIN+b'PLAN\0'+canonical(first.body()),'sha256')
   shared.reserve(first,seal,first.observed);shared.start(first,seal,first.observed+1)
   paid=Settlement(first,H(100),H(101),first.observed+2);host.other=paid
   shared.settle(paid,digest(keys['XP'],DOMAIN+b'SETTLE\0'+canonical(paid.body()),'sha256'))
   p,m,raw,tag=make(3,1,1,[0]*9,1<<33)
   self.assertFalse(valid(m))
   p,m,raw,tag=make(2,1,1,[0]*9,1<<33);local.prepare(p,m,raw,tag,p.observed)
   with self.assertRaises(Refused):local.current_settled(owner)
   local.dispatch(p,m,p.observed+1);receipt=canonical(dict(m,nativeFileSha=H(20),committedTick=p.observed+2));seal=digest(native,NATIVE_DOMAIN+receipt,'sha256');local.accept(p,receipt,seal)
   self.assertEqual(local.current_settled(owner)[0]['after'],m['after'])
   p,m,raw,tag=make(3,2,2,m['after'],(1<<33)+10);local.prepare(p,m,raw,tag,p.observed);local.dispatch(p,m,p.observed+1);receipt=canonical(dict(m,nativeFileSha=H(21),committedTick=p.observed+2));seal=digest(native,NATIVE_DOMAIN+receipt,'sha256');local.accept(p,receipt,seal)
   local.close();local=CorrectedTalentBridge(root/'talent.db',shared,native,profilekey,host,tree);host.local=local
   self.assertEqual(local.current_settled(owner)[0]['after'][:2],[1,2])
   host.marker=local.intent(m);proof_key=b'V'*32
   with self.assertRaises(Refused):local.current_proof(raw,tag,p.observed+7,proof_key) # observed before actual commit
   import json
   current=json.loads(raw);current['observed']=p.observed+3;raw=canonical(current);tag=digest(profilekey,canonical(['ORIGINS-STAGE33-CURRENT-CHARACTER-PROFILE-V1',current]),'sha256')
   claim,proof=local.current_proof(raw,tag,p.observed+7,proof_key)
   self.assertEqual(claim['observed'],p.observed+3)
   with self.assertRaises(Refused):local.current_proof(raw,tag,p.observed+24,proof_key)
   with self.assertRaises(Refused):local.current_proof(raw,tag,p.observed-1,proof_key)
   self.assertEqual(claim['talentRevision'],2);self.assertEqual(claim['markerSha'],host.marker)
   self.assertEqual(proof,digest(proof_key,b'origins/corrected-woodland-current-nine-talent/2\0'+canonical(claim),'sha256'))
   host.marker='none'
   with self.assertRaises(Refused):local.current_proof(raw,tag,p.observed+7,proof_key)
   p,m,raw,tag=make(2,2,3,m['after'],(1<<33)+20);self.assertFalse(valid(m))
   local.close();shared.close()
if __name__=='__main__':unittest.main()
