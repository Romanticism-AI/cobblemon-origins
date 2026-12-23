"""Detached signed native-source fixture with actual SQLite stock and shared
owner fence, not an authenticated client, world installation or native reward."""
import tempfile,unittest,json,hmac,os,sqlite3
from pathlib import Path
from dataclasses import asdict
from uuid import UUID
from test_corrected_capture_population import U,X,H,K,Host as SetupHost
import corrected_capture_stock as stock
from corrected_owner_fence import LANES,DOMAIN,WOODLAND,GEOMETRY,PACKSET
from selected_guardian_journal import SelectedJournal,DEPLOYMENT,POLICY as BASE_POLICY,GEOMETRY as BASIS,PAIR,SOLO
from corrected_physical_mode_fence import CorrectedPhysicalModeFence,APPROVAL as PHYSICAL,MODES
from selected_ordinary_population import POLICY_PATH,POLICY_PIN
from corrected_capture_population import CorrectedCapturePopulation,APPROVAL,wrap,auth,digest,canonical
from corrected_capture_saved_artifact import CorrectedCaptureSavedArtifact,STAGE
from corrected_capture_worker import Worker
from corrected_capture_actor_gate import Authority as Gate,ORIGIN,DOMAIN as GATE
from corrected_capture_runtime_worker_host import Host,PROFILE_FILE,STAGE_FILE,STOCK_FILE
from corrected_capture_snapshot_source import Authority as SnapAuth,Spool as SnapSpool,DOMAIN as SNAPSHOT
from corrected_capture_worker_bundle import Bundle
from corrected_capture_nursery_authority import Authority as Nursery,POLICY as NPOL,OBSERVED as INSTALLED,LAYOUT,FILE as NFILE
from corrected_capture_procurement import Procurement,APPROVAL as PAPP,BENCH,FILE,FRAME,EXPIRY,court_sha
class Test(unittest.TestCase):
 def test_all_paid_stock_from_actual_signed_sources(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td);scope=dict(deployment=X(4),world=X(2),archive=GEOMETRY[WOODLAND],stage=WOODLAND,packset=PACKSET,policy=BASE_POLICY,geometryBasis=BASIS,pairSelection=PAIR,soloSelection=SOLO)
   dirs={n:root/n for n in ('live','profiles','events','stockproof','stage','snapshots','control','nurserycontrol','nurseryevents','proccontrol','procevents','registry')}
   for p in dirs.values():p.mkdir(mode=0o700)
   def put(path,domain,body):path.write_bytes(canonical([domain,body]));path.chmod(0o600)
   lane={k:K(i+1) for i,k in enumerate(sorted(LANES))};sk={k:K(i+100) for i,k in enumerate(('registry','hit','native','debit','ball'))};host=SetupHost()
   actual_env=('ORIGINS_CORRECTED_WOODLAND','ORIGINS_CORRECTED_PROVIDER_CONTAINER','ORIGINS_CORRECTED_COBBLEMON')
   if all(os.getenv(k) for k in actual_env):
    book=stock.Book(*(Path(os.environ[k]).read_bytes() for k in actual_env));self.assertEqual(book.identity,"3a2e372579a1a10182e062b56ef0518acee1fc7918b6d4503e38ec55bc943d3d")
   else:
    book=object.__new__(stock.Book);book.stage=WOODLAND;book.geometry=GEOMETRY[WOODLAND];book.packset=PACKSET;book.identity="3a2e372579a1a10182e062b56ef0518acee1fc7918b6d4503e38ec55bc943d3d"
    palette=json.loads((Path(__file__).resolve().parents[1]/'qa/evidence/Dec22-Capture-Nursery-Native-Palette-Plan-OFF.json').read_bytes())
    book.nodes={x['id']:dict(realm=x['realm'],resource=x['materialOutput'],target=tuple(x['target'])) for x in palette['nodes']}
   self.assertEqual(len(book.nodes),15)
   shared=stock.CorrectedOwnerFenceJournal(root/'owner',U(2),U(4),WOODLAND,GEOMETRY[WOODLAND],PACKSET,lane,K(90),host)
   reg=stock.sign(stock.REGISTRY,dict(scope=stock.mode_scope(shared),source=book.identity,units={x:H(i+1) for i,x in enumerate(stock.ITEMS)},modeUnit=stock.MODE_UNIT),sk['registry'])
   from corrected_capture_registry_bootstrap import read as registry_read,FILE as REGFILE
   raw=canonical([REGFILE,dict(boot=X(999),runtime=H(9100),raw=reg[0].hex(),tag=reg[1].hex())]);p=dirs['registry']/'registry.receipt';p.write_bytes(canonical(dict(body=raw.hex(),seal=hmac.digest(sk['registry'],raw,'sha256').hex())));p.chmod(0o600)
   self.assertEqual(registry_read(dirs['registry'],stock.mode_scope(shared),X(999),H(9100),book.identity,sk['registry'],digest(sk['registry'])),reg)
   with self.assertRaises(ValueError):registry_read(dirs['registry'],stock.mode_scope(shared),X(998),H(9100),book.identity,sk['registry'],digest(sk['registry']))
   ledger=stock.Journal(root/'stock',book,shared,*reg,sk,create=True)
   jk={k:K(i+120) for i,k in enumerate(('permit','admission','spawn','terminal','completion'))}
   dep,dt=wrap(DEPLOYMENT,dict(scope=scope,keys={k:digest(v) for k,v in jk.items()},issued=100,expires=10000,review='explicit-selected-corrected-native-guardian-terminal-no-reward',installationProofSha=H(1),rawWitnessRetentionSha=H(2),puzzleInstallationSha=H(3),nativeHostProofSha=H(4)),K(130));j=SelectedJournal(root/'selected',dep,dt,K(130),jk,100,explicit=True)
   a,at=wrap(PHYSICAL,dict(scope=scope,policySha=POLICY_PIN,review='explicit-corrected-physical-mode-fence-no-activation',fenceKey=digest(K(132)),modes=sorted(MODES),issued=100,expires=9999),K(131));physical=CorrectedPhysicalModeFence(j,a,at,K(131),K(132),100,explicit=True)
   keys={name:K(i+150) for i,name in enumerate(('prepared','generation','witness','debit','outcome','miss','removal','flush','store','saved','permit'))};keys['debit']=sk['debit']
   a,at=wrap(APPROVAL,dict(scope=ledger.scope,policySha=POLICY_PIN,physicalApproval=physical.approvalPin,stockSource=book.identity,review='explicit-corrected-native-capture-only-no-activation',keys={k:digest(v) for k,v in keys.items()},nativeHostSha=H(9000),issued=100,expires=9999),K(169));pop=CorrectedCapturePopulation(j,physical,ledger,POLICY_PATH.read_bytes(),a,at,K(169),keys,100,explicit=True)
   artifact=CorrectedCaptureSavedArtifact(pop,K(180),K(181),explicit=True);gate=Gate(pop,K(190),K(191),K(192),explicit=True)
   from corrected_profession_aggregation import CommercialRanks,Starter,Lockbank,Workshop
   from corrected_capture_profession_progress import CaptureProfession
   empty=[]
   for typ,sql in ((Starter,'CREATE TABLE heads(owner,head); CREATE TABLE orders(owner,phase,scope);'),(Lockbank,'CREATE TABLE owners(owner,head); CREATE TABLE orders(owner,phase,scope);'),(Workshop,'CREATE TABLE owners(owner,revision,last_nonce,progress);')):
    x=object.__new__(typ);x.shared=shared;x.db=sqlite3.connect(':memory:');x.db.executescript(sql);empty.append(x)
   ranks=CommercialRanks(shared,*empty,capture=CaptureProfession(ledger,None));sa=SnapAuth(gate,ledger,ranks,K(193),explicit=True);spool=SnapSpool(sa,dirs['snapshots'],explicit=True);actual=Host(pop,spool,artifact,dirs['profiles'],dirs['events'],dirs['stockproof'],dirs['stage'],dirs['live'],X(999),explicit=True);shared.host=actual
   worker=Worker(pop,dirs['events'],actual,insertion_lead=2,projection_key=K(199),projection_key_pin=digest(K(199)),explicit=True);Bundle(worker,artifact,dirs['control'],gate,explicit=True)
   live=dirs['live'].stat();stage,st=wrap(STAGE,dict(scope=ledger.scope,boot=X(999),policySha=POLICY_PIN,rootPathSha=digest(str(dirs['live']).encode()),rootDevice=str(live.st_dev),rootInode=str(live.st_ino),issuedTick=100,expiresTick=1300,nativeInstallationProofSha=H(9000)),K(180));put(dirs['stage']/'current.stage',STAGE_FILE,dict(raw=stage.hex(),tag=st))
   roster={site:dict(marker=X(300+i),intent=H(500+i)) for i,site in enumerate(sorted(book.nodes))}
   na,nt=wrap(NPOL,dict(scope=ledger.scope,boot=X(999),runtime=H(9100),source=book.identity,layout=LAYOUT,frameKey=digest(K(201)),nativeKey=digest(K(202)),sites=roster,issued=100,expires=9999,review='explicit-corrected-nursery-install-marker-no-reward'),K(200));nursery=Nursery(pop,na,nt,K(200),K(201),K(202),X(999),H(9100),100,explicit=True)
   for site,node in book.nodes.items():
    value=dict(scope=ledger.scope,boot=X(999),runtime=H(9100),source=book.identity,layout=LAYOUT,site=site,**roster[site],observed=100,target=list(node['target']),stance=nursery.survey[site]['stance'],realm=node['realm'],resource=node['resource'])
    r,t=wrap(INSTALLED,value,K(202));put(dirs['nurseryevents']/(digest(r)+'.receipt'),NFILE,dict(raw=r.hex(),tag=t))
   nursery.process(dirs['nurseryevents'],100);nursery.publish(dirs['nurserycontrol'],100)
   self.assertEqual(j.db.execute("SELECT count(*) FROM corrected_nursery_install WHERE state='INSTALLED'").fetchone()[0],15)
   fixture=os.environ.get('ORIGINS_NURSERY_CONTROL_FIXTURE')
   if fixture:Path(fixture).write_bytes((dirs['nurserycontrol']/'current.nursery').read_bytes())
   # Exact preceding seven-column request schema upgrades without replacing
   # existing source identity or inventing a terminal tick.
   ledger.db.execute("CREATE TABLE corrected_procurement_request(nonce TEXT PRIMARY KEY,source TEXT UNIQUE NOT NULL,raw BLOB NOT NULL,mac TEXT NOT NULL,state TEXT NOT NULL,plan BLOB,due INTEGER)")
   pa,pt=wrap(PAPP,dict(scope=ledger.scope,boot=X(999),source=book.identity,nurseryApproval=digest(na),benchKey=digest(K(204)),frameKey=digest(K(205)),issued=100,expires=9999,review='explicit-corrected-stock-procurement-no-native-dispatch'),K(203));proc=Procurement(actual,nursery,dirs['procevents'],dirs['proccontrol'],pa,pt,K(203),K(204),K(205),100,explicit=True)
   self.assertIn('terminal',tuple(v[1] for v in ledger.db.execute('PRAGMA table_info(corrected_procurement_request)')))
   bootstrap=os.environ.get('ORIGINS_PROCUREMENT_BOOTSTRAP_FIXTURE')
   proc.step(100,bootstrap=True)
   self.assertEqual(json.loads(bytes.fromhex(json.loads((dirs['proccontrol']/'current.procurement').read_bytes())['raw']))[1]['rows'],[])
   if bootstrap:Path(bootstrap).write_bytes((dirs['proccontrol']/'current.procurement').read_bytes())
   state=stock.Snapshot(U(1),U(2),'Articuno',3,1,1,0,None,(None,)*41,(0,0,0,0))
   def observation(t,phase='UNLOCKED',plan=None):
    profile=dict(scope=scope,actor=X(1),session=X(3),realm='articuno',role=1,characterLevel=3,xp=3,profileRevision=5,phase='PAID',observed=t,nativeProfileSha=H(800),playerFileSha=H(801));pr,pt=wrap(ORIGIN,profile,K(190));put(dirs['profiles']/(U(1)+'.profile'),PROFILE_FILE,dict(kind='origin',raw=pr.hex(),tag=pt));gr,gt=gate.issue(pr,pt,'origin',t);g=auth(gr,gt,K(192),GATE);j.db.execute('INSERT OR IGNORE INTO corrected_capture_actor_gate_issued VALUES(?,?,?,?,?)',(digest(gr),X(1),g['expires'],gr,gt))
    v=dict(scope=ledger.scope,owner=U(1),session=U(3),realm='Articuno',level=3,profileSha=H(800),gateSha=digest(gr),tick=t,selected=0,revision=state.revision,lastNonce=state.last_nonce,credits=list(state.credits),inventorySha=stock.inventory_digest(state),units=ledger.units,phase=phase,plan=None if plan is None else plan.body(),cells=[None if x is None else asdict(x) for x in state.cells]);sr,st=wrap(SNAPSHOT,v,K(193));put(dirs['snapshots']/(U(1)+'.snapshot'),'ORIGINS-STAGE33-CORRECTED-CAPTURE-NATIVE-SNAPSHOT-FILE-V1',dict(raw=sr.hex(),tag=st));actual.current_capture_worker_stage(auth(stage,stage_tag,K(180),STAGE),t)
   stage_tag=st
   def event(domain,body,key):
    raw,tag=wrap(domain,body,key);put(dirs['procevents']/(digest(raw)+'.receipt'),FILE,dict(raw=raw.hex(),tag=tag));return digest(raw)
   def frame(t):
    proc.step(t);v=json.loads((dirs['proccontrol']/'current.procurement').read_bytes());raw=bytes.fromhex(v['raw']);self.assertEqual(hmac.digest(K(205),raw,'sha256').hex(),v['tag']);return json.loads(raw)[1]['rows']
   def settle(t,nonce):
    nonlocal state
    held=shared.outstanding(U(1));self.assertIsNotNone(held);plan=held[0];self.assertEqual(plan.nonce,nonce)
    observation(t+1,'RESERVED',plan);self.assertTrue(any(x['kind']=='STARTED' and x['plan']==plan.body() for x in frame(t+1)))
    observation(t+2,'STARTED',plan);ready=next(x for x in frame(t+2) if x['kind']=='READY' and x['plan']==plan.body());due=ready['projection']['due'];r,o=ledger._row(plan)
    fixture=os.environ.get('ORIGINS_PROCUREMENT_CONTROL_FIXTURE')
    if fixture and o.action=='artisan_assemble':Path(fixture).write_bytes((dirs['proccontrol']/'current.procurement').read_bytes())
    observation(due,'STARTED',plan);r,o=ledger._row(plan);fields=ledger.fields(plan,o,r,due);raw,tag=stock.sign(stock.NATIVE,dict(fields,nativeFileSha=H(10000+state.revision)),sk['native']);state=o.after;observation(due,'CLAIMED',plan)
    proof=dirs['stockproof']/(digest(('origins-corrected-stock-proof/'+nonce).encode())+'.receipt');put(proof,STOCK_FILE,dict(returned=False,raw=raw.hex(),tag=tag.hex()));settled=frame(due);self.assertTrue(any(x['kind']=='SETTLED' and x['plan']==plan.body() for x in settled));self.assertIsNone(shared.outstanding(U(1)));return due
   t=110
   # Native fixture signs expiry only for the retained exact never-dispatched
   # original. A missing/wrong-boot proof must keep the common and node hold.
   cancelled_site=next(k for k,v in sorted(book.nodes.items()) if v['realm']=='Articuno')
   for hit in range(3):
    tick=t+hit*6;observation(tick);nonce=stock.hit_event(book.geometry,U(1),U(3),cancelled_site,str(UUID(hex=roster[cancelled_site]['marker'])),tick);source=event(stock.HIT,dict(scope=ledger.scope,source=book.identity,actor=U(1),session=U(3),event=nonce,node=cancelled_site,marker=str(UUID(hex=roster[cancelled_site]['marker'])),tick=tick),sk['hit']);frame(tick)
   held=shared.outstanding(U(1));self.assertIsNotNone(held);p=held[0];now=p.expires+1;observation(now,'RESERVED',p)
   self.assertFalse(any(x['kind']=='EXPIRED' for x in frame(now)));self.assertIsNotNone(shared.outstanding(U(1)))
   expiry_path=dirs['procevents']/(digest(('origins-corrected-procurement-expiry/'+p.nonce).encode())+'.expiry')
   body=dict(scope=ledger.scope,boot=X(998),source=book.identity,sourceSha=source,plan=p.body(),observed=now,kind='EXACT_RETAINED_RESERVED_NEVER_DISPATCHED')
   raw,tag=wrap(EXPIRY,body,K(204));put(expiry_path,FILE,dict(raw=raw.hex(),tag=tag))
   self.assertFalse(any(x['kind']=='EXPIRED' for x in frame(now)));self.assertIsNotNone(shared.outstanding(U(1)))
   body['boot']=X(999);raw,tag=wrap(EXPIRY,body,K(204));put(expiry_path,FILE,dict(raw=raw.hex(),tag=tag))
   with self.assertRaises(ValueError):ledger.expire_procurement(actual,p,raw,bytes.fromhex(tag))
   self.assertTrue(any(x['kind']=='EXPIRED' and x['plan']==p.body() for x in frame(now)));self.assertIsNone(shared.outstanding(U(1)))
   self.assertEqual(ledger._row(p)[0][0],'EXPIRED');self.assertEqual(ledger.head(U(1)),('Articuno',0,None,(0,0,0,0)))
   self.assertEqual(ledger.db.execute('SELECT owner,actorSession,marker,hits FROM nodes WHERE node=?',(cancelled_site,)).fetchone(),(None,None,None,0))
   ef=os.environ.get('ORIGINS_PROCUREMENT_EXPIRY_FIXTURE')
   if ef:Path(ef).write_bytes((dirs['proccontrol']/'current.procurement').read_bytes())
   t=now+20
   for site in sorted(k for k,v in book.nodes.items() if v['realm']=='Articuno'):
    for hit in range(3):
     tick=t+hit*6;observation(tick);nonce=stock.hit_event(book.geometry,U(1),U(3),site,str(UUID(hex=roster[site]['marker'])),tick);event(stock.HIT,dict(scope=ledger.scope,source=book.identity,actor=U(1),session=U(3),event=nonce,node=site,marker=str(UUID(hex=roster[site]['marker'])),tick=tick),sk['hit']);frame(tick)
    t=settle(t+12,nonce)+20
   self.assertEqual(state.credits,(4,1,0,0))
   for index,action in enumerate(('blacksmith_refine','artisan_assemble')):
    observation(t);nonce=U(700+index);event(BENCH,dict(scope=ledger.scope,source=book.identity,actor=U(1),session=U(3),nonce=nonce,action=action,realm='Articuno',selected=0,observed=t,profileSha=H(800),courtSha=court_sha('Articuno',action)),K(204));frame(t);t=settle(t,nonce)+20
   self.assertEqual(state.credits,(0,0,0,4));self.assertEqual(sum(x.count for x in state.cells if x is not None and x.item==stock.BALL),4);self.assertEqual(j.db.execute("SELECT count(*) FROM corrected_nursery_install WHERE state='INSTALLED'").fetchone()[0],15)
   # Large historic native tail is archived only after durable raw+tag;
   # stale signed inputs open neither stock nor shared owner operation.
   old_orders=ledger.db.execute('SELECT count(*) FROM orders').fetchone()[0]
   sources=[]
   for i in range(180):
    nonce=U(2000+i);sources.append(event(BENCH,dict(scope=ledger.scope,source=book.identity,actor=U(1),session=U(3),nonce=nonce,action='blacksmith_refine',realm='Articuno',selected=0,observed=100,profileSha=H(800),courtSha=court_sha('Articuno','blacksmith_refine')),K(204)))
   observation(t)
   for i in range(5):frame(t)
   self.assertEqual(ledger.db.execute("SELECT count(*) FROM corrected_procurement_request WHERE state='IGNORED'").fetchone()[0],180)
   self.assertFalse(any(dirs['procevents'].glob('*.receipt')));self.assertEqual(ledger.db.execute('SELECT count(*) FROM orders').fetchone()[0],old_orders);self.assertEqual(state.credits,(0,0,0,4))
   original=dirs['procevents']/'archive'/sources[0][:2]/(sources[0]+'.receipt');body=original.read_bytes();active=dirs['procevents']/(sources[0]+'.receipt');active.write_bytes(body);active.chmod(0o600);frame(t)
   self.assertFalse(active.exists());self.assertEqual(original.read_bytes(),body);self.assertEqual(ledger.db.execute('SELECT count(*) FROM orders').fetchone()[0],old_orders)
   # Old exact index form migrates transactionally without re-enrolling the
   # player or laundering cancellation into a prize after process reopen.
   with ledger.tx():
    ledger.db.execute('DROP INDEX pending_owner');ledger.db.execute("CREATE UNIQUE INDEX pending_owner ON orders(owner) WHERE phase!='COMMITTED'")
    ledger.db.execute('DROP INDEX pending_node');ledger.db.execute("CREATE UNIQUE INDEX pending_node ON orders(node) WHERE phase!='COMMITTED' AND node IS NOT NULL")
   ledger.close();ledger=stock.Journal(root/'stock',book,shared,*reg,sk)
   self.assertEqual(ledger._row(p)[0][0],'EXPIRED');self.assertEqual(ledger.head(U(1)),('Articuno',state.revision,state.last_nonce,state.credits));self.assertTrue(all('EXPIRED' in v[0] for v in ledger.db.execute("SELECT sql FROM sqlite_master WHERE name IN ('pending_owner','pending_node')")))
   ledger.close();shared.close();j.close()
if __name__=='__main__':unittest.main()
