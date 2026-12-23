from pathlib import Path
from tempfile import TemporaryDirectory
import json,unittest,os
from uuid import UUID
from hmac import digest
from corrected_owner_fence import CorrectedOwnerFenceJournal,WOODLAND,GEOMETRY,PACKSET,LANES,canonical,Refused
from corrected_nine_talent_bridge import CorrectedTalentBridge,SCHEMA,TREE,POLICY,GEOMETRY_BASIS,PAIR,SOLO,NATIVE_DOMAIN
from corrected_talent_worker import CorrectedTalentWorker,IN,OUT,packed,unpack,wire
U=lambda n:str(UUID(int=n));H=lambda n:format(n,'064x')
class Test(unittest.TestCase):
 def test_native_event_to_exact_shared_sqlite_and_release(self):
  scope=dict(world=U(1),deployment=U(2),stage=WOODLAND,geometry=GEOMETRY[WOODLAND],packset=PACKSET,runtime=H(90));boot=U(10);owner=U(3);session=U(4);clock=2**34
  class Source:
   def current_selected_profile_matches(self,v):return v.get('nativeProfileSha')==H(9) and v.get('actor')==UUID(owner).hex
   def legacy_talent_writer_off(self,m):return True
  class Shared:
   target=None
   def current_authenticated(self,p,t):return self.target.current_authenticated(p,t)
   def exclusive_native_freeze(self,p,t):return self.target.exclusive_native_freeze(p,t)
   def independently_durable_lane_commit(self,s):return self.target.independently_durable_lane_commit(s)
   def no_native_dispatch(self,p):return self.target.no_native_dispatch(p)
  keys={k:bytes([i+1])*32 for i,k in enumerate(sorted(LANES))};profile_key=b'P'*32;native_key=b'N'*32;ingress=b'I'*32;frame_key=b'F'*32;proof_key=b'V'*32
  tree=(Path(__file__).resolve().parents[1]/'combat/corrected_woodland_nine_talent_tree.json').read_bytes()
  def profile(observed):
   body=dict(scope=dict(deployment=UUID(scope['deployment']).hex,world=UUID(scope['world']).hex,archive=scope['geometry'],stage=scope['stage'],packset=scope['packset'],policy=POLICY,geometryBasis=GEOMETRY_BASIS,pairSelection=PAIR,soloSelection=SOLO),actor=UUID(owner).hex,session=UUID(session).hex,realm='Moltres',role=6,characterLevel=3,xp=3,profileRevision=1,phase='DUNGEON_REWARD',observed=observed,nativeProfileSha=H(9),playerFileSha=H(10))
   raw=canonical(body);return wire(raw,digest(profile_key,canonical(['ORIGINS-STAGE33-CURRENT-CHARACTER-PROFILE-V1',body]),'sha256'))
  def event(kind,body,epoch=boot):return packed(ingress,IN,dict(schema=IN,scope=scope,boot=epoch,kind=kind,body=body))
  def marker(nonce,rev,clock,prior,node):
   after=prior.copy();after[node-2]=1
   return dict(schema=SCHEMA,owner=owner,world=scope['world'],deployment=scope['deployment'],session=session,nonce=nonce,stage=WOODLAND,geometry=scope['geometry'],packset=PACKSET,tree=TREE,role=6,xp=3,level=3,profileRevision=1,profileSha=H(9),revision=rev,tick=clock,node=node,branch=1,before=prior,after=after)
  with TemporaryDirectory() as d:
   root=Path(d);sharedhost=Shared();source=Source();s=CorrectedOwnerFenceJournal(root/'owner.db',scope['world'],scope['deployment'],WOODLAND,scope['geometry'],PACKSET,keys,b'Z'*32,sharedhost)
   b=CorrectedTalentBridge(root/'talent.db',s,native_key,profile_key,source,tree);w=CorrectedTalentWorker(b,scope,boot,ingress,frame_key,proof_key,source);sharedhost.target=w
   m=marker(U(12),1,clock,[0]*9,2)
   with self.assertRaises(Refused):w.ingest(event('PROFILE',dict(profile=profile(clock),marker='none'),U(99)),clock)
   w.ingest(event('PROFILE',dict(profile=profile(clock),marker='none')),clock+1)
   w.ingest(event('EARNED_CANDIDATE',dict(profile=profile(clock)['raw'])),clock+1)
   first=unpack(frame_key,OUT,w.frame(clock+2));self.assertEqual(len(first['current']),1);self.assertEqual(len(first['earned']),1)
   # Optional Java cross-wire fixture uses only ephemeral test keys and synthetic source identity.
   fixture=os.getenv('ORIGINS_TALENT_JAVA_FIXTURE')
   if fixture:
    path=Path(fixture);path.mkdir(exist_ok=True)
    (path/'frame').write_bytes(w.frame(clock+2));(path/'scope.json').write_bytes(canonical(scope));(path/'earned.json').write_bytes(bytes.fromhex(profile(clock)['raw']))
   w.ingest(event('INTENT',dict(profile=profile(clock),marker=canonical(m).hex())),clock+2)
   p,state,_=s.outstanding(owner);self.assertEqual(state,'reserved');permit=s.recovery_permit(p)
   with self.assertRaises(Refused):b.dispatch(p,m,clock+3)
   with self.assertRaises(Refused):w.ingest(event('FROZEN',dict(permit=wire(permit.payload,permit.tag),observed=clock+3)),clock+10)
   w.ingest(event('FROZEN',dict(permit=wire(permit.payload,permit.tag),observed=clock+3)),clock+3)
   self.assertEqual(s.outstanding(owner)[1],'started')
   raw=canonical(dict(m,nativeFileSha=H(20),committedTick=clock+4));tag=digest(native_key,NATIVE_DOMAIN+raw,'sha256')
   w.ingest(event('SAVED',dict(receipt=wire(raw,tag))),clock+5)
   self.assertIsNone(s.outstanding(owner));r=unpack(frame_key,OUT,w.frame(clock+45));self.assertEqual(len(r['settled']),1);self.assertEqual(len(r['permits']),1)
   release=s.release_permit(p);w.ingest(event('RELEASED',dict(permit=wire(release.payload,release.tag),observed=clock+46)),clock+46);self.assertFalse(w.release_watch)
   w.ingest(event('PROFILE',dict(profile=profile(clock+47),marker=b.intent(m))),clock+47);f=unpack(frame_key,OUT,w.frame(clock+48));self.assertEqual(len(f['current']),1)
   n=marker(U(13),2,clock+50,m['after'],3);w.ingest(event('INTENT',dict(profile=profile(clock+50),marker=canonical(n).hex())),clock+50)
   p2=s.outstanding(owner)[0];q=s.recovery_permit(p2)
   w.ingest(event('UNSTARTED_EXPIRED',dict(permit=wire(q.payload,q.tag),observed=clock+91)),clock+91)
   self.assertIsNone(s.outstanding(owner));self.assertIsNone(b.db.execute('SELECT state FROM corrected_talent_order_v1 WHERE nonce=?',(p2.nonce,)).fetchone());self.assertEqual(b.current_settled(owner)[0]['after'],m['after'])
   b.close();s.close()
if __name__=='__main__':unittest.main()
