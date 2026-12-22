import json,unittest,tempfile,os,sqlite3
from pathlib import Path
from uuid import UUID
from hmac import digest as mac
from hashlib import sha256
from corrected_owner_fence import CorrectedOwnerFenceJournal,Plan,Settlement,WOODLAND,GEOMETRY,PACKSET,LANES,DOMAIN,canonical,Refused
from corrected_gear_journal import CorrectedGearJournal,parse_plan,parse_receipt,SCHEMA,INDEX,RECIPES
U=lambda n:str(UUID(int=n));H=lambda n:format(n,'064x')
class Host:
 def __init__(self):self.local=None;self.authorize=True;self.primary=True
 def current_authenticated(self,p,t):return True
 def exclusive_native_freeze(self,p,t):return True
 def no_native_dispatch(self,p):return True
 def independently_durable_lane_commit(self,s):
  if s.plan.lane not in ('GEAR','GEAR_CRAFT'):return True
  r=self.local.local_receipt(s.plan.nonce);return r is not None and (r.plan.owner_plan,r.receipt_sha,r.native_file,r.committed_tick)==(s.plan,s.receipt,s.native_file,s.settled_tick)
 def independently_authorized_corrected_gear_plan(self,p):return self.authorize
 def independently_durable_corrected_gear_receipt(self,r,tag):return self.primary
class Journal(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.addCleanup(self.t.cleanup);self.dir=Path(self.t.name);self.host=Host();self.keys={k:bytes([i+1])*32 for i,k in enumerate(sorted(LANES))};self.coordinator=b'Z'*32;self.receipt_key=b'R'*32
  self.world=U(3);self.deployment=U(4);self.runtime='a'*64;self.owner=U(1);self.session=U(2);self.serial=U(1126);self.fp='49487fd659498979e1825288e55e9d96bc76e47ab4280b825c610c7a6be9ec24'
  self.common=CorrectedOwnerFenceJournal(self.dir/'common.sqlite',self.world,self.deployment,WOODLAND,GEOMETRY[WOODLAND],PACKSET,self.keys,self.coordinator,self.host);self.addCleanup(self.common.close)
  index=Path(os.environ.get('ORIGINS_BASIC_NATIVE_INDEX',str(Path(__file__).parent/'stage33_basic_native_index.json'))).read_bytes();self.assertEqual(sha256(index).hexdigest(),INDEX);self.index=index;self.local=self.open();self.host.local=self.local
 def open(self):
  j=CorrectedGearJournal(self.dir/'local.sqlite',self.common,self.runtime,self.index,self.receipt_key,self.host);self.addCleanup(j.close);return j
 def scope(self,nonce,rev,clock=None,owner=None,session=None):
  t=(1<<33)+rev*3 if clock is None else clock;return dict(owner=owner or self.owner,session=session or self.session,world=self.world,deployment=self.deployment,nonce=U(nonce),stage=WOODLAND,geometry=GEOMETRY[WOODLAND],packset=PACKSET,runtime=self.runtime,revision=rev,observed=t,expires=t+40)
 def craft(self,nonce=10,rev=1,owner=None,session=None):
  s=self.scope(nonce,rev,owner=owner,session=session);return canonical(dict(schema=SCHEMA,scope=s,lane='GEAR_CRAFT',appearance='plain',loadedVisualProfile='none',titleFingerprint=self.fp,craft=dict(item='origins_equipment:articuno/frostpine_inset_band',realm='Articuno',profession='Artisan',rank=2,requestedGrade=2,actualGrade=2,outputSlot=7,serial=self.serial,tick=s['observed'],revision=rev,before=H(11),after=H(12),recipeIndex=RECIPES,outputFingerprint=self.fp)))
 def move(self,nonce=11,rev=3,equip=True,fp=None,slot='RING_1'):
  s=self.scope(nonce,rev);return canonical(dict(schema=SCHEMA,scope=s,lane='GEAR',appearance='title_move',loadedVisualProfile='none',titleFingerprint=fp or self.fp,move=dict(slot=slot,bag=10,selected=0,equip=equip,instance=self.serial,epoch=1,revision=rev,tick=s['observed'],before=H(21),after=H(22))))
 def tag(self,plan,domain=b'PLAN\0'):return mac(self.keys[plan.lane],DOMAIN+domain+canonical(plan.body()),'sha256')
 def start(self,raw):
  g=parse_plan(raw);p=g.owner_plan;self.common.reserve(p,self.tag(p),p.observed);self.local.reserve(raw);self.common.start(p,self.tag(p),p.observed+1);return g
 def receipt(self,g,file):
  o=dict(g.body,nativeFileSha=file,committedTick=g.owner_plan.observed+3);raw=canonical(o);tag=mac(self.receipt_key,(SCHEMA+'\0').encode()+raw,'sha256');return raw,tag
 def settle(self,s):
  return self.common.settle(s,mac(self.keys[s.plan.lane],DOMAIN+b'SETTLE\0'+canonical(s.body()),'sha256'))
 def other(self,rev):
  s=self.scope(75,rev);p=Plan(WOODLAND,GEOMETRY[WOODLAND],PACKSET,self.world,self.deployment,self.owner,self.session,s['nonce'],'HARVEST',rev,s['observed'],s['expires'],H(999));self.common.reserve(p,self.tag(p),p.observed);self.common.start(p,self.tag(p),p.observed+1);self.settle(Settlement(p,H(888),H(889),p.observed+2))
 def test_craft_move_common_settlement_and_interleaving(self):
  g=self.start(self.craft());raw,tag=self.receipt(g,H(100));self.host.primary=False
  with self.assertRaises(Refused):self.local.commit_native(raw,tag)
  self.host.primary=True
  with self.assertRaises(Refused):self.local.commit_native(raw,b'x'*32)
  s=self.local.commit_native(raw,tag);self.assertIsNotNone(self.local.local_receipt(g.owner_plan.nonce));self.assertIsNone(self.local.settled_title(self.serial));self.assertEqual(self.local.commit_native(raw,tag),s);self.settle(s)
  title=self.local.settled_title(self.serial);self.assertEqual(title[0],self.owner);self.assertEqual(title[2:4],(1,self.fp));self.assertEqual(title[7],31)
  self.other(2);g=self.start(self.move());raw,tag=self.receipt(g,H(101));s=self.local.commit_native(raw,tag);self.assertIsNone(self.local.settled_binding(self.owner,'RING_1'));self.settle(s)
  self.assertEqual(self.local.settled_binding(self.owner,'RING_1')[:3],(self.serial,1,self.fp));self.local.close();self.local=self.open();self.host.local=self.local;self.assertEqual(self.local.settled_binding(self.owner,'RING_1')[:3],(self.serial,1,self.fp))
  old_binding=self.local.settled_binding(self.owner,'RING_1')
  g=self.start(self.move(nonce=12,rev=4,equip=False));raw,tag=self.receipt(g,H(102));s=self.local.commit_native(raw,tag);self.settle(s);self.assertIsNone(self.local.settled_binding(self.owner,'RING_1'));self.assertIsNotNone(self.local.settled_title(self.serial))
  self.local.db.execute('INSERT INTO corrected_gear_binding_v1 VALUES(?,?,?,?,?,?,?)',(self.owner,'RING_1',*old_binding))
  with self.assertRaises(Refused):self.local.settled_binding(self.owner,'RING_1')
 def test_reconnect_complete_current_binding_and_native_marker(self):
  from corrected_gear_reconnect import sign_reconnect,DOMAIN
  key=b'C'*32;g=self.start(self.craft());raw,tag=self.receipt(g,H(800));self.settle(self.local.commit_native(raw,tag))
  self.other(2);g=self.start(self.move());raw,tag=self.receipt(g,H(801));self.settle(self.local.commit_native(raw,tag))
  actual=[dict(serial=self.serial,epoch=1,fingerprint=self.fp)]
  p=g.owner_plan
  proof=sign_reconnect(self.local,self.owner,self.session,p.observed+4,p.revision,H(900),H(901),p.intent,actual,key);body=json.loads(proof.raw)
  self.assertEqual(body["bindings"][0]["physical"],-1);self.assertEqual(body["lastGearPlanSha"],p.intent);self.assertEqual(proof.tag,mac(key,(DOMAIN+"\0").encode()+proof.raw,"sha256"))
  with self.assertRaises(Refused):sign_reconnect(self.local,self.owner,self.session,p.observed+4,p.revision,H(900),H(901),p.intent,[],key)
  with self.assertRaises(Refused):sign_reconnect(self.local,self.owner,self.session,p.observed+4,p.revision,H(900),H(901),H(999),actual,key)
  old=self.local.settled_binding(self.owner,"RING_1");self.local.db.execute("DELETE FROM corrected_gear_binding_v1 WHERE owner=? AND slot=?",(self.owner,"RING_1"))
  with self.assertRaises(Refused):sign_reconnect(self.local,self.owner,self.session,p.observed+4,p.revision,H(900),H(901),p.intent,actual,key)
  self.local.db.execute("INSERT INTO corrected_gear_binding_v1 VALUES(?,?,?,?,?,?,?)",(self.owner,"RING_1",*old))
 def test_physical_status_unbound_bound_and_missing_binding(self):
  from corrected_gear_admission import sign_physical_status,PHYSICAL_DOMAIN
  key=b"U"*32;g=self.start(self.craft());raw,tag=self.receipt(g,H(700));s=self.local.commit_native(raw,tag)
  def proof(now):return sign_physical_status(self.local,self.owner,self.session,self.serial,1,self.fp,now,key)
  with self.assertRaises(Refused):proof(1<<33)
  self.settle(s);out=proof((1<<33)+7);body=json.loads(out.raw);self.assertEqual((body["binding"],body["equipReceipt"]),("NONE","none"));self.assertEqual(out.tag,mac(key,(PHYSICAL_DOMAIN+"\0").encode()+out.raw,"sha256"))
  self.other(2);g=self.start(self.move());raw,tag=self.receipt(g,H(701));self.settle(self.local.commit_native(raw,tag));out=proof(g.owner_plan.observed+4);self.assertEqual(json.loads(out.raw)["binding"],"RING_1")
  current=self.local.settled_binding(self.owner,"RING_1");self.local.db.execute("DELETE FROM corrected_gear_binding_v1 WHERE owner=? AND slot=?",(self.owner,"RING_1"))
  with self.assertRaises(Refused):proof(g.owner_plan.observed+5)
  self.local.db.execute("INSERT INTO corrected_gear_binding_v1 VALUES(?,?,?,?,?,?,?)",(self.owner,"RING_1",*current));g=self.start(self.move(nonce=36,rev=4,equip=False));raw,tag=self.receipt(g,H(702));self.settle(self.local.commit_native(raw,tag));out=proof(g.owner_plan.observed+4);self.assertEqual(json.loads(out.raw)["binding"],"NONE")
 def test_exact_basic_profession_released_only_and_first_paid(self):
  from corrected_gear_profession_progress import CorrectedBasicGearContribution
  recipes=Path(os.environ.get("ORIGINS_BASIC_CRAFT_INDEX",str(Path(__file__).parent/"stage33_basic_craft_native_index.json"))).read_bytes();b=CorrectedBasicGearContribution(self.local,recipes);initial=b.calculate(self.owner);self.assertEqual(initial.xp,(0,0,0));g=self.start(self.craft());raw,tag=self.receipt(g,H(301));s=self.local.commit_native(raw,tag);self.assertEqual(b.calculate(self.owner),initial);self.settle(s);self.assertEqual(b.calculate(self.owner).xp,(6,0,0))
  self.serial=U(1234);g=self.start(self.craft(nonce=35,rev=2));raw,tag=self.receipt(g,H(302));self.settle(self.local.commit_native(raw,tag));second=b.calculate(self.owner);self.assertEqual(second.xp,(9,0,0));self.assertEqual(second.released_paid,2);self.assertNotEqual(second.evidence_sha,initial.evidence_sha)
  self.local.db.execute("UPDATE corrected_gear_operation_v1 SET receipt_tag=? WHERE nonce=?",(b"x"*32,g.owner_plan.nonce))
  with self.assertRaises(Refused):b.calculate(self.owner)
 def test_current_title_admission_from_durable_journal(self):
  from corrected_gear_admission import sign_current_title,SCHEMA as ADMISSION,TITLE
  key=b"T"*32;g=self.start(self.craft());raw,tag=self.receipt(g,H(108));self.settle(self.local.commit_native(raw,tag));self.other(2);g=parse_plan(self.move());p=g.owner_plan;self.common.reserve(p,self.tag(p),p.observed);self.local.reserve(g.raw)
  proof=sign_current_title(self.local,g.raw,key,p.observed);body=json.loads(proof.raw);self.assertEqual(body["intent"],p.intent);self.assertEqual(body["instance"],self.serial);self.assertEqual(body["titleFingerprint"],self.fp);self.assertEqual(proof.tag,mac(key,(ADMISSION+"\0"+TITLE+"\0").encode()+proof.raw,"sha256"))
  self.common.start(p,self.tag(p),p.observed+1);self.assertEqual(sign_current_title(self.local,g.raw,key,p.observed+1),proof)
  with self.assertRaises(Refused):sign_current_title(self.local,g.raw,self.receipt_key,p.observed+1)
  raw,tag=self.receipt(g,H(109));self.settle(self.local.commit_native(raw,tag))
  with self.assertRaises(Refused):sign_current_title(self.local,g.raw,key,p.observed+2)
 def test_visual_title_needs_exact_genesis_profile(self):
  craft=json.loads(self.craft());craft["appearance"]="complete_visual";craft["loadedVisualProfile"]=H(500);g=self.start(canonical(craft));raw,tag=self.receipt(g,H(103));self.settle(self.local.commit_native(raw,tag))
  raw=self.move(nonce=15,rev=2);g=parse_plan(raw);p=g.owner_plan;self.common.reserve(p,self.tag(p),p.observed)
  with self.assertRaises(Refused):self.local.reserve(raw)
  self.assertTrue(self.common.expire(p,p.expires+1))
  move=json.loads(self.move(nonce=16,rev=2));move["scope"]["observed"]=p.expires+2;move["scope"]["expires"]=p.expires+42;move["move"]["tick"]=p.expires+2;move["loadedVisualProfile"]=H(500);g=self.start(canonical(move));raw,tag=self.receipt(g,H(104));self.settle(self.local.commit_native(raw,tag));self.assertIsNotNone(self.local.settled_binding(self.owner,"RING_1"))
 def test_unstarted_expiry_releases_same_revision_and_serial(self):
  g=parse_plan(self.craft());p=g.owner_plan;self.common.reserve(p,self.tag(p),p.observed);self.local.reserve(g.raw);raw,tag=self.receipt(g,H(110))
  with self.assertRaises(Refused):self.local.commit_native(raw,tag)
  self.assertTrue(self.common.expire(p,p.expires+1));self.assertTrue(self.local.expire_unstarted(g.raw))
  next_plan=self.craft(nonce=13,rev=1);g2=self.start(next_plan);self.assertNotEqual(g.owner_plan.nonce,g2.owner_plan.nonce)
 def test_global_serial_reservation_and_missing_title(self):
  g=parse_plan(self.craft());p=g.owner_plan;self.common.reserve(p,self.tag(p),p.observed);self.local.reserve(g.raw)
  g2=parse_plan(self.craft(nonce=14,owner=U(20),session=U(21)));p2=g2.owner_plan;self.common.reserve(p2,self.tag(p2),p2.observed)
  with self.assertRaises(sqlite3.IntegrityError):self.local.reserve(g2.raw)
  # separate owner move cannot claim absent title, even if caller has exact-looking fingerprint.
  self.assertIsNone(self.local.settled_title(self.serial))
 def test_native_golden_wire(self):
  d=Path(__file__).parent/'fixtures/corrected_gear';plan=(d/'corrected-gear-plan.json').read_bytes();receipt=(d/'corrected-gear-receipt.json').read_bytes()
  self.assertEqual(sha256(plan).hexdigest(),'3ddb440a2dd7e642d81b176ba14971c3a9073a93e9ae08256cc7745b1ac9e0c9');self.assertEqual(sha256(receipt).hexdigest(),'ebb01e5eebd1ebceb5abab54a965364e9de4279d3e7ebb0a9411bc341b10886c')
  p=parse_plan(plan);r=parse_receipt(receipt,mac(self.receipt_key,(SCHEMA+'\0').encode()+receipt,'sha256'),self.receipt_key);self.assertEqual(r.plan,p);self.assertEqual(p.owner_plan.revision,393)
  legacy=json.loads(plan);legacy['scope']['stage']='591330e68676e97ac9180e520cd548e8dcd0670d282e059b9e38258c5c44ed4a'
  with self.assertRaises(Refused):parse_plan(canonical(legacy))
if __name__=='__main__':unittest.main()
