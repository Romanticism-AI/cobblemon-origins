"""Synthetic signed lifecycle on real SQLite; no actual Cobblemon mutation."""
from pathlib import Path
from uuid import UUID
from tempfile import TemporaryDirectory
from hmac import digest
from dataclasses import replace
import unittest,os,sys
WORLD=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(WORLD/p) for p in ('','economy','runtime','continental','platform','qa','fishing')]
import corrected_capture_stock as s
from corrected_owner_fence import LANES,DOMAIN,WOODLAND,GEOMETRY,PACKSET
U=lambda n:str(UUID(int=n))
H=lambda n:format(n,'064x')
class Host:
 def __init__(self):self.state=s.Snapshot(U(1),U(2),'Articuno',3,1,1,0,None,(None,)*41,(0,0,0,0))
 def snapshot(self,*a):return self.state
 def current_authenticated(self,*a):return True
 def exclusive_native_freeze(self,*a):return True
 def independently_durable_lane_commit(self,r):return (self.returns.durable(r.plan) if getattr(self,'returns',None) is not None and self.returns.db.execute('SELECT 1 FROM corrected_miss_return WHERE nonce=?',(r.plan.nonce,)).fetchone() else self.ledger.durable(r.plan))==r
 def exact_corrected_miss_projected(self,*a):return True
 def exact_corrected_miss_pickup_started(self,*a):return True
 def actual_corrected_native_miss_pickup(self,*a):return self.miss
 def actual_corrected_return_save(self,*a):return self.return_save
 def exact_corrected_return_same_file(self,*a):return True
 def fresh_corrected_stock(self,*a):return True
 def exact_corrected_nursery_hit(self,*a):return True
 def exact_corrected_stock_preflight(self,*a):return True
 def exact_corrected_capture_seat(self,*a):return H(800)
 def exact_corrected_stock_started(self,*a):return True
 def actual_corrected_stock_receipt(self,*a):return self.wire
 def exact_corrected_stock_same_file(self,*a):return True
class Test(unittest.TestCase):
 def test_real_sqlite_synthetic_recipe_and_paid_projectile(self):
  # This construction is exclusively a synthetic test; the public constructor
  # requires exact geometry and actual provider/JAR bytes.
  b=object.__new__(s.Book);b.stage=WOODLAND;b.geometry=GEOMETRY[WOODLAND];b.packset=PACKSET;b.identity='3a2e372579a1a10182e062b56ef0518acee1fc7918b6d4503e38ec55bc943d3d'
  b.nodes={f'n{i}':dict(realm='Articuno',resource=s.APR if i<4 else s.RAW) for i in range(5)}
  key={k:bytes([100+i])*32 for i,k in enumerate(('registry','hit','native','debit','ball'))}
  lane={k:bytes([i+1])*32 for i,k in enumerate(sorted(LANES))};host=Host()
  fixtures=[]
  with TemporaryDirectory() as d:
   f=s.CorrectedOwnerFenceJournal(Path(d)/'fence',U(2),U(4),b.stage,b.geometry,b.packset,lane,b'Z'*32,host)
   reg=s.sign(s.REGISTRY,dict(scope=s.mode_scope(f),source=b.identity,units={x:H(i+1) for i,x in enumerate(s.ITEMS)},modeUnit=s.MODE_UNIT),key['registry'])
   j=s.Journal(Path(d)/'stock',b,f,*reg,key,create=True);host.ledger=j;j.enroll(host,U(1))
   def apply(action,source,nonce,tick,rev,target=None):
    nonlocal j
    o=s.order(b,host.state,nonce,action,source,0,tick,target,j.units)
    p=s.Plan(b.stage,b.geometry,b.packset,U(2),U(4),U(1),U(3),nonce,'CAPTURE_STOCK',rev,tick,tick+80,s.intent(b,o))
    j.prepare(host,p,o);seal=digest(lane['CAPTURE_STOCK'],DOMAIN+b'PLAN\0'+s.canonical(p.body()),'sha256');f.reserve(p,seal,tick)
    if target:
     raw,tag=j.reservation_wire(p);body=s.auth(raw,tag,key['ball'],s.RESERVATION);self.assertEqual(body['ballReservation'],UUID(nonce).hex)
     seat=j.bind_original(host,p,UUID(int=500).hex,UUID(int=501).hex)
    f.start(p,seal,tick);j.start(host,p)
    if target:
     raw,tag=s.sign(s.DEBIT,dict(seat,projectile=UUID(int=502).hex,throwTick=tick+1,selected=0,beforeCount=4,afterCount=3),key['debit'])
     with self.assertRaises(ValueError):j.debit(p,raw,b'x'*32)
     j.debit(p,raw,tag)
    r,_=j._row(p);saved=tick+40 if action in ('blacksmith_refine','artisan_assemble') else tick+1
    fields=j.fields(p,o,r,saved);host.wire=s.sign(s.NATIVE,dict(fields,nativeFileSha=H(1000+rev)),key['native']);fixtures.append(dict(order=s.asdict(o),plan=p.body(),fields=dict(fields,nativeFileSha=H(1000+rev)),raw=host.wire[0].decode(),tag=host.wire[1].hex()));host.state=o.after
    receipt=j.recover(host,p);self.assertEqual(j.recover(host,p),receipt)
    if target:
     with self.assertRaises(ValueError):j.paid_use(p)
    j.close();j=s.Journal(Path(d)/'stock',b,f,*reg,key);host.ledger=j;self.assertEqual(j.durable(p),receipt)
    f.settle(receipt,digest(lane['CAPTURE_STOCK'],DOMAIN+b'SETTLE\0'+s.canonical(receipt.body()),'sha256'))
    if target:self.assertEqual(j.paid_use(p)['projectile'],UUID(int=502).hex)
    return p
   for i in range(5):
    for n in range(3):
     t=100+i*60+n*6;nonce=s.hit_event(b.geometry,U(1),U(3),f'n{i}',U(900+i),t);raw,tag=s.sign(s.HIT,dict(scope=s.mode_scope(f),source=b.identity,actor=U(1),session=U(3),event=nonce,node=f'n{i}',marker=U(900+i),tick=t),key['hit']);src=j.nursery_hit(host,raw,tag)
    apply('harvest_apricorn' if i<4 else 'harvest_raw_copper',src,nonce,t,i+1)
   self.assertEqual(host.state.credits,(4,1,0,0));apply('blacksmith_refine',H(31),U(200),400,6)
   apply('artisan_assemble',H(32),U(201),460,7);self.assertEqual(host.state.credits,(0,0,0,4))
   prior=apply('ball_throw',H(33),U(202),520,8,s.Target('fixture/bed-01',1,s.MODE_UNIT));self.assertEqual(host.state.credits,(0,0,0,3))
   import corrected_capture_miss_return as m
   pre,miss,save=(bytes([i])*32 for i in (110,111,112));returns=m.Journal(j,pre,miss,save);host.returns=returns
   q=m.Request(prior.nonce,UUID(int=503).hex,UUID(int=502).hex,522,525,0,7,H(9001),H(9002),H(9003),'cobblemon:bergmite','F008','Articuno',3,'fixture')
   p=s.Plan(b.stage,b.geometry,b.packset,U(2),U(4),U(1),U(3),U(203),'CAPTURE_STOCK',9,525,600,H(5001));o=m.project(j,q,p,host.state,j.paid_use(prior));p=replace(p,intent=m.intent(j,o));raw,tag=s.sign(m.PRE,returns.preflight_fields(p,o),pre);returns.prepare(host,p,prior,q,raw,tag)
   seal=digest(lane['CAPTURE_STOCK'],DOMAIN+b'PLAN\0'+s.canonical(p.body()),'sha256');f.reserve(p,seal,525);f.start(p,seal,525);returns.start(host,p)
   witness=dict(o.seat,species=q.species,family=q.family,realm=q.realm,level=q.level,region=q.region,populationWitness=q.populationWitness,projectile=q.projectile,returnedItemEntity=q.returnedItemEntity,paidDebitProofSha=o.paidDebit,throwTick=521,dropTick=522,pickupTick=526,selected=0,receivedSlot=7,beforeInventory=q.modeBefore,afterInventory=q.modeAfter,outcome='MISSED_NATIVE_RETURN_PICKUP')
   host.miss=s.sign(m.MISS,witness,miss);host.return_save=s.sign(m.SAVE,dict(returns.save_fields(p,o,s.h(host.miss[0]),526,527),nativeFileSha=H(1009)),save);host.state=o.after
   good=host.miss;host.miss=s.sign(m.MISS,dict(witness,returnedItemEntity=UUID(int=504).hex),miss)
   with self.assertRaises(ValueError):returns.recover(host,p)
   host.miss=good;returned_fixture=dict(previous=fixtures[-1],order=s.asdict(o),plan=p.body(),fields=m.auth(host.return_save[0],host.return_save[1],save,m.SAVE),raw=host.return_save[0].decode(),tag=host.return_save[1].hex());receipt=returns.recover(host,p);self.assertEqual(j.head(U(1))[-1],(0,0,0,4));self.assertEqual(host.state.cells[7].count,1);self.assertEqual(returns.durable(p),receipt);f.settle(receipt,digest(lane['CAPTURE_STOCK'],DOMAIN+b'SETTLE\0'+s.canonical(receipt.body()),'sha256'))
   from corrected_capture_profession_progress import CaptureProfession
   cp=CaptureProfession(j,returns).calculate(U(1));self.assertEqual((cp.paidCopper,cp.paidRefined,cp.minerXP,cp.smithXP),(1,1,5,5))
   with self.assertRaises(ValueError):CaptureProfession(j).calculate(U(1))
   j.close();f.close()
  emit_return=os.getenv("ORIGINS_CORRECTED_RETURN_FIXTURE")
  if emit_return:Path(emit_return).write_bytes(s.canonical(returned_fixture))
  native_return=os.getenv("ORIGINS_CORRECTED_RETURN_GOLDEN")
  if native_return:
   import json
   row=[json.loads(x.split("CORRECTED_RETURN_GOLDEN ",1)[1]) for x in Path(native_return).read_text().splitlines() if "CORRECTED_RETURN_GOLDEN " in x]
   self.assertEqual(len(row),1);self.assertEqual((row[0]["raw"],row[0]["tag"]),(returned_fixture["raw"],returned_fixture["tag"]))
  emit=os.getenv("ORIGINS_CORRECTED_STOCK_FIXTURE")
  if emit:Path(emit).write_bytes(s.canonical(fixtures))
  native=os.getenv("ORIGINS_CORRECTED_STOCK_GOLDEN")
  if native:
   import json
   rows=[json.loads(x.split("CORRECTED_STOCK_GOLDEN ",1)[1]) for x in Path(native).read_text().splitlines() if "CORRECTED_STOCK_GOLDEN " in x]
   self.assertEqual(len(rows),len(fixtures));self.assertEqual([(x["raw"],x["tag"]) for x in rows],[(x["raw"],x["tag"]) for x in fixtures])
 def test_actual_source_if_supplied(self):
  env=['ORIGINS_CORRECTED_WOODLAND','ORIGINS_CORRECTED_PROVIDER_CONTAINER','ORIGINS_CORRECTED_COBBLEMON']
  if not all(os.getenv(k) for k in env):self.skipTest('exact source files not supplied')
  b=s.Book(*(Path(os.environ[k]).read_bytes() for k in env));self.assertEqual(len(b.nodes),15)
if __name__=='__main__':unittest.main()
