"""Detached signed native-frame fixture with actual selected ingress, common
SQLite and actual Java native inventory/receipt codec. No authenticated client."""
import os,json,unittest,subprocess,shutil
from pathlib import Path
from uuid import UUID
from test_selected_hunt_xp import Test as HuntFixture
from test_selected_guardian_journal import uid,key,sign
from native_stage33_rewards import REWARD,PROFILE,native_id,digest
from selected_guardian_rewards import SelectedRewards,FRESH
from corrected_progression_worker import CorrectedProgressionWorker,FRAME
from corrected_owner_fence import canonical
from corrected_drop_book import DropBook,h
from corrected_drop_journal import CorrectedDropJournal
from corrected_drop_transport import CorrectedDropTransport,auth
from corrected_drop_native_worker import CorrectedDropNativeWorker,CorrectedDropNativeWorkerClock,REVIEW,INGRESS,CONTROL

class NativeDropTest(unittest.TestCase):
 def test_actual_shared_ingress_drop_control(self):
  if not os.environ.get('ORIGINS_DROP_JAVA_CP') or not os.environ.get('ORIGINS_DROP_CATALOG'):self.skipTest('external exact actual Java/book')
  fixture=HuntFixture('test_corrected_hunt_earned_level4_and_replay');fixture.setUp()
  try:fixture._run_hunt(True,terminal_hook=lambda *args:self.flow(fixture,*args))
  finally:fixture.tearDown()
 def test_exact_never_installed_expiry_keeps_roll(self):
  if not os.environ.get('ORIGINS_DROP_JAVA_CP') or not os.environ.get('ORIGINS_DROP_CATALOG'):self.skipTest('external exact actual Java/book')
  fixture=HuntFixture('test_corrected_hunt_earned_level4_and_replay');fixture.setUp()
  try:fixture._run_hunt(True,terminal_hook=lambda *args:self.flow(fixture,*args,expire_only=True))
  finally:fixture.tearDown()
 def flow(self,fixture,shared,ingress,old_host,terminal,runtime,now,expire_only=False):
  scope0=fixture.scope;xp=ingress.xp
  keys={x:key(i+80) for i,x in enumerate(('binding','member','profile','receipt'))};fresh_key=key(89);frame_key=key(88);boot=native_id(uid(45000))
  a,t=sign(REWARD,dict(scope=scope0,review='explicit-selected-dungeon-reward-native-saved-no-item-grant',keys={k:digest(v) for k,v in keys.items()},lane=digest(shared.keys['DUNGEON_REWARD']),personalXp={'3':1,'6':2,'10':0},factionHealthBasisPoints=200,freshOriginKey=digest(fresh_key)),key(87))
  rewards=SelectedRewards(fixture.j,shared,a,t,key(87),keys,now,fresh_origin_key=fresh_key,explicit=True)
  prog=CorrectedProgressionWorker(rewards,xp,boot,frame_key,explicit=True)
  root=fixture.path.parent/'drop-native';out=fixture.path.parent/'drop-codec';player=fixture.path.parent/'playerdata'
  for d in (root,out,player):d.mkdir(mode=0o700)
  proof=out/'spool';proof.mkdir(mode=0o700)
  book=DropBook(Path(os.environ['ORIGINS_DROP_CATALOG']).read_bytes());bookFile=out/'book.json';bookFile.write_bytes(book.raw)
  scope=dict(world=shared.world,deployment=shared.deployment,stage=shared.stage,geometry=shared.geometry,packset=shared.packset,runtime=runtime)
  with ingress.j.txn():source=ingress.source_locked(terminal,now)
  roll=next(k.to_bytes(32,'big') for k in range(256,8192) if len(book.roll(source,k.to_bytes(32,'big'),scope))==2)
  ik,ck,rk=key(186),key(187),key(188);review=canonical(dict(schema=REVIEW,scope=scope,boot=boot,bookSha=book.sha,policy=book.policy,ingressKeySha=h(ik),controlKeySha=h(ck),progressionKeySha=h(frame_key),issued=now,expires=now+1000,review='explicit-native-drop-no-fabricated-defeat-or-roll'))
  work=CorrectedDropNativeWorker(prog,root,proof,player,boot,ik,ck,review,auth(REVIEW,rk,review),rk,book,explicit=True)
  drop=CorrectedDropJournal(fixture.path.parent/'native-drop.sqlite',shared,ingress,book,roll,key(195),runtime,work);broker=CorrectedDropTransport(drop,key(192),key(193),work,explicit=True);work.bind(drop,broker);shared.host=work
  owner,session=native_id(uid(1)),native_id(uid(2))
  def wire(raw,tag):return dict(raw=raw.hex(),tag=tag.hex() if isinstance(tag,bytes) else tag)
  def event(kind,observed,detail,profile=False):
   raw=canonical(dict(schema=INGRESS,scope=scope,boot=boot,kind=kind,observed=observed,detail=detail));path=root/((owner+'.drop-profile') if profile else h(raw)+'.drop-in')
   path.write_bytes(canonical(wire(raw,auth(INGRESS,ik,raw))));path.chmod(0o600);return path
  def control():
   e=json.loads((root/'current.drop-control').read_bytes());raw=bytes.fromhex(e['raw']);self.assertEqual(bytes.fromhex(e['tag']),auth(CONTROL,ck,raw));return json.loads(raw)
  try:
   self.assertEqual(work.publish(now),0);self.assertEqual(control()['demand'],[owner]);self.assertIsNone(work.propose(now))
   first=dict(scope=scope0,actor=uid(1),session=uid(2),realm='zapdos',role=2,xp=3,level=3,points=2,talents=[0,0,0,0],originRevision=5,phase='PAID',observed=now,markerSavedTick=now-10,nativeFileSha='a'*64,nativeProfileSha='b'*64,originAttachment='origins:corrected_origin_profile',paidReceiptSha='c'*64)
   fr,ft=sign(FRESH,first,fresh_key);p={k:first[k] for k in ('scope','actor','session','realm','role','level','xp','points','talents','originRevision','observed','nativeProfileSha','nativeFileSha')};p.update(revision=0,milestones=0,originFreshSha=digest(fr))
   v=dict(scope=scope0,boot=boot,owner=owner,session=session,observed=now,reward=wire(*sign(PROFILE,p,keys['profile'])),ordinaryXp=None,freshOrigin=wire(fr,ft))
   detail=dict(owner=owner,session=session,profileSha='b'*64,profileRevision=5,talentRevision=0,progression=wire(*sign(FRAME,v,frame_key)))
   self.assertEqual(work.ingest(event('PROFILE',now,detail,True),now),owner)
   nonce=work.propose(now);self.assertIsNotNone(nonce);work.publish(now);q=control()['rows'][0];self.assertEqual(q['state'],'QUOTED');self.assertEqual(q['profileSha'],'b'*64)
   r,quote=broker._row(nonce);claim=drop.claim(r[0])[0];self.assertEqual(len(claim.items),2)
   req=out/'request.json';req.write_bytes(canonical(dict(scope=quote['scope'],claim=claim.body,quoteRaw=r[2].hex(),quoteTag=r[3].hex())))
   subprocess.run(['java','-ea','-Xmx512m','-cp',os.environ['ORIGINS_DROP_JAVA_CP'],'origins.wilddrops.CorrectedDropJournalWireFixture',str(bookFile),str(req),str(out)],check=True)
   reserved=work.proof(nonce,now);p=shared.outstanding(owner)[0];self.assertEqual(json.loads(reserved.payload)['phase'],'RESERVED');self.assertFalse(work.exclusive_native_freeze(p,now))
   with self.assertRaises(ValueError):broker.start(nonce,now)
   work.publish(now);self.assertEqual(control()['rows'][0]['state'],'RESERVED')
   subprocess.run(['java','-ea','-cp',os.environ['ORIGINS_DROP_JAVA_CP'],'origins.wilddrops.CorrectedDropNativeMailboxWireFixture',str(root),str(player),str(now),owner,nonce,'RESERVED',shared._coordinator.hex()],check=True)
   d=dict(owner=owner,nonce=nonce,intent=p.intent,permit=wire(reserved.payload,reserved.tag))
   if expire_only:
    with self.assertRaises(ValueError):work.ingest(event('UNSTARTED_NO_INSTALL',now+1,d),now+1)
    when=p.expires+1;release=work.ingest(event('UNSTARTED_NO_INSTALL',when,d),when);self.assertEqual(json.loads(release.payload)['phase'],'EXPIRED');self.assertIsNone(shared.outstanding(owner))
    self.assertEqual(drop.claim(claim.id),(claim,'held'));self.assertTrue(work.release_pending(owner));work.publish(when);self.assertEqual(control()['rows'][0]['state'],'EXPIRED')
    d['permit']=wire(release.payload,release.tag);work.ingest(event('RELEASED',when+1,d),when+1);self.assertFalse(work.release_pending(owner));self.assertEqual(drop.stage(terminal,when+1),claim)
    return
   started=work.ingest(event('FROZEN',now+1,d),now+1);self.assertEqual(json.loads(started.payload)['phase'],'STARTED')
   work.publish(now+1);self.assertEqual(control()['rows'][0]['state'],'STARTED')
   subprocess.run(['java','-ea','-cp',os.environ['ORIGINS_DROP_JAVA_CP'],'origins.wilddrops.CorrectedDropNativeMailboxWireFixture',str(root),str(player),str(now+1),owner,nonce,'STARTED',shared._coordinator.hex()],check=True)
   with self.assertRaises((ValueError,OSError)):work.proof(nonce,now+4) # actual primary file absent
   primary=player/(owner+'.dat');shutil.copyfile(out/'player.dat',primary)
   release=work.proof(nonce,now+4);self.assertEqual(json.loads(release.payload)['phase'],'SETTLED');work.publish(now+4);self.assertEqual(control()['rows'][0]['state'],'COMMITTED');self.assertTrue(work.release_pending(owner))
   d['permit']=wire(release.payload,release.tag);work.ingest(event('RELEASED',now+5,d),now+5);self.assertFalse(work.release_pending(owner));self.assertEqual(work.publish(now+5),0)
   self.assertEqual(drop.claim(claim.id)[1],'committed');self.assertIsNone(work.propose(now+5))
   from corrected_ordinary_worker import CLOCK,CLOCK_FILE
   clockroot=fixture.path.parent/'drop-clock';clockroot.mkdir(mode=0o700);clockkey=key(189);clock=CorrectedDropNativeWorkerClock(work,clockroot,clockkey,explicit=True)
   def setclock(bootid):
    raw,tag=sign(CLOCK,dict(scope=scope0,boot=bootid,tick=now+6,callbackTick=12),clockkey);path=clockroot/'current.clock';path.write_bytes(canonical([CLOCK_FILE,wire(raw,tag)]));path.chmod(0o600)
   setclock(uid(3333))
   with self.assertRaises(ValueError):clock.step()
   setclock(UUID(boot).hex);self.assertEqual(clock.step(),0);self.assertIsNone(clock.step())
   boot2=native_id(uid(45001));prog2=CorrectedProgressionWorker(rewards,xp,boot2,frame_key,explicit=True)
   review2=canonical(dict(json.loads(review),boot=boot2,issued=now+7,expires=now+1007))
   w2=CorrectedDropNativeWorker(prog2,root,proof,player,boot2,ik,ck,review2,auth(REVIEW,rk,review2),rk,book,explicit=True)
   d2=CorrectedDropJournal(fixture.path.parent/'native-drop.sqlite',shared,ingress,book,roll,key(195),runtime,w2)
   try:
    t2=CorrectedDropTransport(d2,key(192),key(193),w2,explicit=True);w2.bind(d2,t2);shared.host=w2
    self.assertEqual(w2.publish(now+7),0);self.assertEqual(d2.claim(claim.id),(claim,'committed'))
    with self.assertRaises(ValueError):work.publish(now+7) # superseded boot cannot emit control
    w3=CorrectedDropNativeWorker(prog,root,proof,player,boot,ik,ck,review,auth(REVIEW,rk,review),rk,book,explicit=True)
    d3=CorrectedDropJournal(fixture.path.parent/'native-drop.sqlite',shared,ingress,book,roll,key(195),runtime,w3)
    try:
     t3=CorrectedDropTransport(d3,key(192),key(193),w3,explicit=True)
     with self.assertRaises(ValueError):w3.bind(d3,t3)
    finally:d3.close()
   finally:d2.close()


  finally:shared.host=old_host;drop.close()
if __name__=='__main__':unittest.main()
