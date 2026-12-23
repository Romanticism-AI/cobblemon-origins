"""Real 1.21.1 native stack and compressed NBT + actual SQLite fixture.
Detached test authentication/freezes only; not a live player, writer or award.
Run with ORIGINS_GEAR_WIRE_CP full pinned remapped runtime classpath.
"""
import os,subprocess,tempfile,unittest
from pathlib import Path
from hashlib import sha256
from hmac import digest as mac
from corrected_owner_fence import canonical,Refused,Settlement,DOMAIN
from corrected_gear_journal import CorrectedGearJournal,parse_plan
from corrected_gear_read_control import CorrectedGearReadControl,CorrectedGearReadSpoolWorker,PROFILE,tag
from corrected_ordinary_gear_worker import CorrectedOrdinaryGearWorker,REQUEST
from corrected_ordinary_gear_transport import CorrectedOrdinaryGearTransport,enc,dec,publish,wire
from test_corrected_gear_journal import Journal,U

class NativeWire(unittest.TestCase):
 @unittest.skipUnless(os.environ.get('ORIGINS_GEAR_WIRE_CP'),'pinned native classpath required')
 def test_actual_codec_sqlite_title_equip(self):
  j=Journal();j.setUp();self.addCleanup(j.doCleanups);d=j.dir;root=Path(__file__).parent.resolve();recipes=root/'stage33_basic_craft_native_index.json';index=root/'stage33_basic_native_index.json';j.local.close();j.local=CorrectedGearJournal(d/'fresh-local.sqlite',j.common,j.runtime,j.index,j.receipt_key,j.host,recipes.read_bytes());self.addCleanup(j.local.close);j.host.local=j.local
  def native(stage):subprocess.run(['java','-cp',os.environ['ORIGINS_GEAR_WIRE_CP'],'origins.equipment.CorrectedOrdinaryGearWireFixture',str(index),str(recipes),str(d),stage],check=True)
  def r(name):return (d/name).read_bytes()
  def commit(prefix,craft=False):
   g=j.start(r(prefix+'.plan'));j.host.independently_durable_corrected_gear_receipt=lambda receipt,seal: sha256(r(prefix+'.dat')).hexdigest()==receipt.native_file and seal==r(prefix+'.tag')
   if craft:
    with self.assertRaises(Refused):j.local.commit_native(r(prefix+'.receipt'),r(prefix+'.tag'),r(prefix+'.frame'),b'x'*32)
   extra=(r(prefix+'.frame'),r(prefix+'.frametag')) if craft else ()
   s=j.local.commit_native(r(prefix+'.receipt'),r(prefix+'.tag'),*extra);self.assertIsNone(j.local.settled_receipt(g.owner_plan.nonce));j.settle(s);self.assertIsNotNone(j.local.settled_receipt(g.owner_plan.nonce));return g
  native('craft');workshop=None;primary=d/'playerdata';primary.mkdir(mode=0o700);primary_file=primary/(j.owner+'.dat');primary_file.write_bytes(r('craft.dat'))
  exact=os.environ.get('ORIGINS_GEAR_WIRE_PROVIDER')
  if exact:
   from zipfile import ZipFile
   from corrected_workshop_paid import Book,Journal as Workshop
   import workshop_native_cas as w
   from corrected_gear_profession_progress import CorrectedBasicGearContribution
   from corrected_owner_fence import WOODLAND
   container=Path(exact).read_bytes()
   with ZipFile(exact) as source:terrain=source.read('REVIEW_ONLY/Geometry-Native-OFF.zip')
   book=Book(WOODLAND,terrain,container,(root.parent/'profession_chains.json').read_bytes())
   work=CorrectedBasicGearContribution(j.local,recipes.read_bytes());workshop=Workshop(d/'workshop.sqlite',book,j.common,b'N'*32,basic_bridge=work,create=True);self.addCleanup(workshop.close)
   class Enrollment:
    def snapshot(self,*_):return w.Snapshot(j.owner,j.world,j.session,0,None,0,(None,)*41,w.Progress((0,)*3,(0,)*9,(0,)*3,()))
    def corrected_fresh_workshop_enrollment(self,*_):return True
   workshop.enroll(Enrollment(),j.owner);self.assertEqual(workshop.levels(j.owner),((0,0,0),(1,1,1)))
   worker=CorrectedOrdinaryGearWorker(j.local,b'W'*32,b'T'*32,b'A'*32,workshop,explicit=True,playerdata=primary);j.host.independently_durable_lane_commit=worker.independently_durable_lane_commit;j.host.independently_authorized_corrected_gear_plan=worker.independently_authorized_corrected_gear_plan;j.host.independently_durable_corrected_gear_receipt=worker.independently_durable_corrected_gear_receipt;g=parse_plan(r('craft.plan'));p=g.owner_plan;pending=worker.reserve(g.raw,r('craft.reqtag'),p.observed);import json
   (d/'rank.raw').write_bytes(pending.admission.raw);(d/'rank.tag').write_bytes(pending.admission.tag);body=json.loads(pending.admission.raw);self.assertEqual((body['kind'],body['rank'],body['professionLevel'],body['professionXp']),('EARNED_RANK',1,1,0))
   (d/'reserve.raw').write_bytes(pending.permit.payload);(d/'reserve.tag').write_bytes(pending.permit.tag);native('ack-craft');worker.ingest_ack(r('ack.raw'),r('ack.tag'),p.observed+1)
   worker.commit(r('craft.receipt'),r('craft.tag'),r('craft.frame'),r('craft.frametag'));self.assertGreater(workshop.levels(j.owner)[0][0],0)
  else:g=commit('craft',True)
  self.assertIsNotNone(j.local.settled_frame_debit(g.owner_plan.nonce));self.assertEqual(j.local.settled_title(g.serial)[3],g.title_fingerprint)
  # Actual observation signer is Java production source; detached test uses
  # independent fixture key and explicitly does not claim native authentication.
  pk,fk,phk,rk=(b'O'*32,b'F'*32,b'P'*32,b'K'*32)
  c=CorrectedGearReadControl(j.local,U(9),pk,fk,phk,rk,(root/'corrected_woodland_gear_role_policy.json').read_bytes(),explicit=True)
  profiles=d/'profiles';controls=d/'controls';profiles.mkdir(mode=0o700);controls.mkdir(mode=0o700);spool=CorrectedGearReadSpoolWorker(c,profiles,controls,explicit=True)
  t=g.owner_plan.observed
  def frame(name,now,refuse=False):
   p=dict(schema=PROFILE,scope=c.scope,boot=U(9),owner=j.owner,session=j.session,observed=now,profileRevision=1,nativeProfileSha='e'*64,scopeSha='d'*64,role=3,level=1,xp=0,originOnly=True,phase='PAID')
   raw=canonical(p);seal=tag(pk,PROFILE,raw);path=profiles/(j.owner+'.wire');path.write_bytes(seal+raw);path.chmod(0o600)
   if refuse:
    prior=(controls/(j.owner+'.wire')).read_bytes()
    self.assertEqual(spool.poll(),[]);self.assertEqual((controls/(j.owner+'.wire')).read_bytes(),prior)
    with self.assertRaises(Refused):c.issue(raw,seal,now)
    return
   self.assertEqual(spool.poll(),[j.owner]);self.assertEqual(spool.poll(),[]);(d/(name+'.wire')).write_bytes((controls/(j.owner+'.wire')).read_bytes())
   with self.assertRaises(Refused):c.issue(raw,b'x'*32,now)
  frame('equip',t+5);native('equip')
  g=parse_plan(r('equip.plan'));p=g.owner_plan;worker=CorrectedOrdinaryGearWorker(j.local,b'W'*32,b'T'*32,b'A'*32,workshop,explicit=True,playerdata=primary);j.host.independently_durable_lane_commit=worker.independently_durable_lane_commit;j.host.independently_authorized_corrected_gear_plan=worker.independently_authorized_corrected_gear_plan;j.host.independently_durable_corrected_gear_receipt=worker.independently_durable_corrected_gear_receipt;signature=r('equip.reqtag');self.assertEqual(signature,mac(b'W'*32,REQUEST+g.raw,'sha256'))
  with self.assertRaises(Refused):worker.reserve(g.raw,b'x'*32,p.observed)
  req=d/'gear-requests';resp=d/'gear-responses';req.mkdir(mode=0o700);resp.mkdir(mode=0o700);mk=b'M'*32;transport=CorrectedOrdinaryGearTransport(worker,req,resp,mk,explicit=True,reconnect_key=b'C'*32)
  def exchange(phase,body,now,nonce=p.nonce):
   name=f'{nonce}.{phase}.wire';expected=enc(mk,dict(nonce=nonce,phase=phase,**body))
   if phase in ('REQUEST','FROZEN'):
    native('mail-'+phase.lower());self.assertEqual((req/name).read_bytes(),expected)
   else:publish(req,name,expected)
   self.assertIn(name,transport.poll(now));self.assertEqual(transport.poll(now),[])
   if phase in ('REQUEST','FROZEN'):native('mail-'+phase.lower()+'-reply')
   return dec(mk,(resp/name).read_bytes())
  v=exchange('REQUEST',dict(wire=wire(g.raw,signature),materials=None),p.observed);from corrected_gear_admission import Signed
  from corrected_owner_fence import Permit
  title=Signed(bytes.fromhex(v['admission']['raw']),bytes.fromhex(v['admission']['tag']));permit=Permit(bytes.fromhex(v['permit']['raw']),bytes.fromhex(v['permit']['tag']));self.assertEqual(worker.reserve(g.raw,signature,p.observed).admission,title);(d/'title.raw').write_bytes(title.raw);(d/'title.tag').write_bytes(title.tag)
  (d/'reserve.raw').write_bytes(permit.payload);(d/'reserve.tag').write_bytes(permit.tag);native('ack')
  with self.assertRaises(Refused):worker.ingest_ack(r('ack.raw'),b'x'*32,p.observed+1)
  self.assertTrue(worker.current_authenticated(p,p.observed));self.assertFalse(worker.exclusive_native_freeze(p,p.observed))
  v=exchange('FROZEN',dict(wire=wire(r('ack.raw'),r('ack.tag'))),p.observed+1);self.assertEqual(v['admission'],wire(title.raw,title.tag));self.assertTrue(worker.exclusive_native_freeze(p,p.observed+1))
  with self.assertRaises(Refused):worker.start(g.raw,signature,p.observed+1)
  primary_file.write_bytes(b'changed actual primary')
  with self.assertRaises(Refused):worker.commit(r('equip.receipt'),r('equip.tag'))
  primary_file.write_bytes(r('equip.dat'))
  self.assertIsNone(j.local.settled_binding(j.owner,'RING_1'));v=exchange('RECEIPT',dict(wire=wire(r('equip.receipt'),r('equip.tag')),frame=None),p.observed+4);restarted=CorrectedOrdinaryGearTransport(worker,req,resp,mk,explicit=True,reconnect_key=b'C'*32);self.assertEqual(restarted.poll(p.observed+4),[]);permit=Permit(bytes.fromhex(v['permit']['raw']),bytes.fromhex(v['permit']['tag']));self.assertEqual(worker.commit(r('equip.receipt'),r('equip.tag')),permit);self.assertEqual(j.local.settled_binding(j.owner,'RING_1')[0],g.serial)
  frame('verify',t+9);native('verify')
  native('reconnect-observe');import json;obs=json.loads(r('reconnect.obs'));v=exchange('RECONNECT',dict(observation=obs),t+10,U(18));(d/'reconnect.raw').write_bytes(bytes.fromhex(v['permit']['raw']));(d/'reconnect.tag').write_bytes(bytes.fromhex(v['permit']['tag']));native('reconnect-verify')
  j.local.db.execute('DELETE FROM corrected_gear_binding_v1 WHERE owner=?',(j.owner,))
  frame('broken',t+10,True)

if __name__=='__main__':unittest.main()
