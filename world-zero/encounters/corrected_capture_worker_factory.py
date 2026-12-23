"""Exact private capture worker assembly from independently provisioned native boot.

No generated keys, fake tick, fallback actor, automatic Minecraft boot, or native
activation. The worker-only factory approval commits all input identities; the
native stage/clock/registry already exist and are independently authenticated.
"""
from dataclasses import dataclass,fields
from pathlib import Path
from uuid import UUID
from time import time_ns
from hashlib import sha256
import json,os,stat
import corrected_capture_stock as stock
from corrected_capture_miss_return import Journal as Returns
from corrected_capture_profession_progress import CaptureProfession
from corrected_profession_aggregation import CommercialRanks
from corrected_owner_fence import CorrectedOwnerFenceJournal,WOODLAND,GEOMETRY,PACKSET
from corrected_owner_runtime_mux import CorrectedOwnerRuntimeMux
from selected_guardian_journal import SelectedJournal
from corrected_physical_mode_fence import CorrectedPhysicalModeFence
from corrected_capture_population import CorrectedCapturePopulation,APPROVAL as CAP_APPROVAL,auth,canonical,digest,need,ticks,hashid
from corrected_capture_registry_bootstrap import read as registry_read
from corrected_capture_actor_gate import Authority as ActorGate
from corrected_capture_snapshot_source import Authority as SnapshotAuthority,Spool
from corrected_capture_saved_artifact import CorrectedCaptureSavedArtifact,STAGE
from corrected_capture_request_journal import Journal as Requests
from corrected_capture_return_offer import Journal as Offers
from corrected_capture_custody_clear import Journal as Custody
from corrected_capture_runtime_worker_host import Host,PrivateRoot,STAGE_FILE
from corrected_capture_worker import Worker
from corrected_capture_worker_bundle import Bundle
from corrected_capture_artifact_scheduler import ArtifactScheduler
from corrected_capture_runtime_loop import ClockSource,Loop,BOOTSTRAP,DOMAIN as ACTIVE_CLOCK,FILE as CLOCK_FILE
from corrected_capture_nursery_authority import Authority as Nursery,INITIAL_REVIEW as NURSERY_INITIAL,REBIND_REVIEW as NURSERY_REBIND
from corrected_capture_procurement import Procurement,INITIAL_REVIEW as PROCUREMENT_INITIAL,REBIND_REVIEW as PROCUREMENT_REBIND
from selected_ordinary_population import POLICY_PIN

DOMAIN='ORIGINS-CORRECTED-CAPTURE-WORKER-FACTORY-V1'
NATIVE=frozenset(('prepared','generation','debit','outcome','miss','removal','store','flush','request','miss-drop','custody-clear-store','stage','witness','ball','removal-permit','custody-permit','custody-ack','actor-gate','projection','stock','return','snapshot','origin-profile','earned-profile','clock','return-expiry'))
ECON_JOIN={'stock-reservation':'ball','stock':'stock','return-save':'return','stock-debit':'debit','return-miss':'miss'}
ECON=frozenset((*ECON_JOIN,'stock-registry','stock-hit','return-pre'))
PROC=frozenset(('nursery-frame','nursery-native','procurement-frame','procurement-bench'))
WORKER=frozenset(('capture-saved','artifact-export','capture-approval','nursery-approval','procurement-approval','factory-approval'))

@dataclass(frozen=True)
class Paths:
 live:Path
 registry:Path
 stage:Path
 clock:Path
 control:Path
 events:Path
 snapshots:Path
 profiles:Path
 stock_proofs:Path
 return_expiry:Path
 nursery_control:Path
 nursery_events:Path
 procurement_control:Path
 procurement_events:Path
 artifact_export:Path
 stock_db:Path
 def exact(self,create):
  all_paths=[getattr(self,f.name) for f in fields(self)]
  need(all(type(p)is type(Path()) and p.is_absolute() for p in all_paths) and len(set(all_paths))==len(all_paths) and all(a not in b.parents and b not in a.parents for i,a in enumerate(all_paths) for b in all_paths[i+1:]),'distinct exact capture transport/database paths')
  for f,p in zip(fields(self),all_paths):
   if f.name=='stock_db':
    PrivateRoot(p.parent);need(p.parent.resolve(strict=True)==p.parent and (not p.exists() and not p.is_symlink() if create else p.resolve(strict=True)==p and p.is_file() and not p.is_symlink() and p.stat().st_nlink==1 and stat.S_IMODE(p.stat().st_mode)==0o600 and p.stat().st_uid==os.geteuid()),'exact fresh or retained private stock database')
   elif f.name=='live':
    need(p.resolve(strict=True)==p and p.is_dir() and p.stat().st_uid==os.geteuid(),'exact actual native world root')
   else:PrivateRoot(p)
  return {f.name:digest(str(p).encode()) for f,p in zip(fields(self),all_paths)}

@dataclass(frozen=True)
class Keys:
 native:dict
 economy:dict
 procurement:dict
 worker:dict
 pins:dict
 def exact(self,shared,selected,physical):
  groups={'native':(self.native,NATIVE),'economy':(self.economy,ECON),'procurement':(self.procurement,PROC),'worker':(self.worker,WORKER)}
  flat={}
  for group,(keys,names) in groups.items():
   need(type(keys)is dict and set(keys)==names,'exact provisioned capture key roster '+group)
   for k,v in keys.items():
    need(type(v)is bytes and len(v)==32 and any(v),'exact independent capture key '+group+'/'+k);flat[group+'/'+k]=digest(v)
  need(type(self.pins)is dict and self.pins==flat,'externally pinned capture worker signers')
  need(all(self.economy[e]==self.native[n] for e,n in ECON_JOIN.items()),'exact native economy stock key joins')
  unique=[*self.native.values(),*(self.economy[k] for k in ECON-ECON_JOIN.keys()),*self.procurement.values(),*self.worker.values(),*shared.keys.values(),shared._coordinator,*selected.keys.values(),selected.deploy_key,physical._key]
  need(len(set(unique))==len(unique),'distinct independently pinned capture authorities')
  return dict(flat)

@dataclass(frozen=True)
class Signed:
 raw:bytes
 tag:str|bytes
 def mac(self):
  tag=self.tag.hex() if type(self.tag)is bytes else self.tag
  return hashid(tag)
 def proof(self):
  need(type(self.raw)is bytes and 0<len(self.raw)<=66000,'bounded independently supplied approval')
  return digest(canonical([self.raw.hex(),self.mac()]))

@dataclass(frozen=True)
class Approvals:
 capture:Signed
 nursery:Signed
 procurement:Signed
 factory:Signed

@dataclass(frozen=True)
class Assembly:
 book:stock.Book
 ledger:stock.Journal
 returned:Returns
 population:CorrectedCapturePopulation
 host:Host
 loop:Loop
 ranks:CommercialRanks
 artifact_only:bool
 def close(self):
  # Shared/selected/other profession journals belong to their caller.
  self.ledger.close()

def _native_boot(paths,keys,scope,boot,policy,*,artifact_only=False):
 """Actual independent saved clock and stage. No caller-provided now."""
 boot=UUID(boot).hex
 def fresh(root,name,domain,max_size):
  source=PrivateRoot(root);p=root/name;a=p.stat(follow_symlinks=False)
  _,raw,tag=source.wire(name,domain,{'raw','tag'},max_size);b=p.stat(follow_symlinks=False)
  need((a.st_dev,a.st_ino,a.st_mtime_ns)==(b.st_dev,b.st_ino,b.st_mtime_ns) and 0<=time_ns()-b.st_mtime_ns<=5_000_000_000,'actual native bootstrap source stale')
  return raw,tag
 raw,tag=fresh(paths.stage,'current.stage',STAGE_FILE,66000);s=auth(raw,tag,keys.native['stage'],STAGE)
 clock,ct=fresh(paths.clock,'current.clock',CLOCK_FILE,8192)
 d=json.loads(clock)[0];need(d in ((BOOTSTRAP,ACTIVE_CLOCK) if artifact_only else (BOOTSTRAP,)),'control factory requires actual zero-client bootstrap')
 c=auth(clock,ct,keys.native['clock'],d);now=ticks(c['tick']);st=paths.live.stat()
 need(set(c)=={'scope','boot','tick','callbackTick'} and c['scope']==scope and c['boot']==boot and type(c['callbackTick'])is int and 0<=c['callbackTick']<=2**31-1,'actual native boot clock identity')
 need(set(s)=={'scope','boot','policySha','rootPathSha','rootDevice','rootInode','issuedTick','expiresTick','nativeInstallationProofSha'} and s['scope']==scope and s['boot']==boot and s['policySha']==policy and s['rootPathSha']==digest(str(paths.live).encode()) and (s['rootDevice'],s['rootInode'])==(str(st.st_dev),str(st.st_ino)) and hashid(s['nativeInstallationProofSha'])!=s['rootPathSha'] and ticks(s['issuedTick'])<=now<=ticks(s['expiresTick'])<=s['issuedTick']+1200,'exact actual native zero-client stage')
 return now

def assemble(shared,mux,selected,physical,ranks,paths,keys,approvals,boot,runtime,terrain,providers,cobblemon,policy_raw,*,create=False,artifact_only=False,explicit=False):
 need(explicit is True and type(create)is bool and type(artifact_only)is bool and not (create and artifact_only) and type(shared)is CorrectedOwnerFenceJournal and type(mux)is CorrectedOwnerRuntimeMux and shared.host is mux and mux.shared is shared and not mux.sealed and mux.boot==boot and type(selected)is SelectedJournal and type(physical)is CorrectedPhysicalModeFence and physical.j is selected and type(ranks)is CommercialRanks and ranks.shared is shared and ranks.capture is None and type(paths)is Paths and type(keys)is Keys and type(approvals)is Approvals,'exact independently configured capture worker assembly')
 need(str(UUID(boot))==boot and hashid(runtime)==runtime and shared.stage==WOODLAND and shared.geometry==GEOMETRY[WOODLAND] and shared.packset==PACKSET and 'CAPTURE_STOCK' not in mux.sources,'exact selected private capture boot')
 scope=stock.mode_scope(shared);need(scope==dict(selected.scope,modeSchema='corrected-woodland-ordinary-and-capture-v1',populationPolicy=POLICY_PIN),'same exact selected capture/common scope')
 pp=paths.exact(create)
 keys=Keys(dict(keys.native),dict(keys.economy),dict(keys.procurement),dict(keys.worker),dict(keys.pins))
 kp=keys.exact(shared,selected,physical);n,e,q,w=keys.native,keys.economy,keys.procurement,keys.worker
 # Independent already-open durable journals cannot alias a stock database
 # or any native transport/world root. Existing journal SQL is never supplied
 # by this assembly or replaced by an in-memory adapter.
 existing=[]
 for x in (shared,selected,ranks.starter,ranks.lockbank,ranks.workshop):
  row=x.db.execute("PRAGMA database_list").fetchall();need(len(row)==1 and row[0][1]=='main' and row[0][2],'exact already-open durable journal file')
  db=Path(row[0][2]);need(db.is_absolute() and db.resolve(strict=True)==db and db.is_file() and db.stat().st_nlink==1 and db.stat().st_mode&0o077==0 and db.stat().st_uid==os.geteuid(),'private durable journal identity')
  existing.append(db)
 need(len(existing)==len(set(existing)) and all(p!=d and p not in d.parents and d not in p.parents for d in existing for p in (getattr(paths,f.name) for f in fields(paths))),'distinct capture path and independent existing journal roots')
 book=stock.Book(terrain,providers,cobblemon);need(book.geometry==shared.geometry and book.packset==shared.packset and digest(policy_raw)==POLICY_PIN,'exact actual selected stock source')
 now=_native_boot(paths,keys,scope,boot,POLICY_PIN,artifact_only=artifact_only)
 a=auth(approvals.factory.raw,approvals.factory.mac(),w['factory-approval'],DOMAIN)
 expected=dict(scope=scope,boot=UUID(boot).hex,runtime=runtime,source=book.identity,geometry=digest(terrain),providers=digest(providers),cobblemon=digest(cobblemon),policy=POLICY_PIN,paths=pp,pins=kp,captureApproval=approvals.capture.proof(),nurseryApproval=approvals.nursery.proof(),procurementApproval=approvals.procurement.proof(),mode='artifact' if artifact_only else 'control',create=create,issued=a.get('issued'),expires=a.get('expires'),review='explicit-native-capture-worker-assembly-no-native-activation')
 need(a==expected and ticks(a['issued'])<=now<ticks(a['expires']),'exact independently signed capture worker factory approval')
 reg=registry_read(paths.registry,scope,UUID(boot).hex,runtime,book.identity,e['stock-registry'],kp['economy/stock-registry'])
 # Prevalidate all external approvals before creating or reopening stock.
 popkeys={k:n[k] for k in ('prepared','generation','witness','debit','outcome','miss','removal','flush','store')};popkeys.update(saved=w['capture-saved'],permit=n['removal-permit'])
 cap=auth(approvals.capture.raw,approvals.capture.mac(),w['capture-approval'],CAP_APPROVAL)
 need(set(cap)=={'scope','policySha','physicalApproval','stockSource','review','keys','nativeHostSha','issued','expires'} and cap['scope']==scope and cap['policySha']==POLICY_PIN and cap['stockSource']==book.identity and cap['physicalApproval']==physical.approvalPin and cap['review']=='explicit-corrected-native-capture-only-no-activation' and cap['keys']=={k:digest(v) for k,v in popkeys.items()} and hashid(cap['nativeHostSha'])!=POLICY_PIN and ticks(cap['issued'])<=now<ticks(cap['expires']),'exact capture source approval')
 from corrected_capture_nursery_authority import POLICY as NPOL,LAYOUT
 from corrected_capture_procurement import APPROVAL as PAPP
 from native_stage33_scheduler import hexid
 aa=auth(approvals.nursery.raw,approvals.nursery.mac(),w['nursery-approval'],NPOL);bb=auth(approvals.procurement.raw,approvals.procurement.mac(),w['procurement-approval'],PAPP)
 rebinding=aa.get('review')==NURSERY_REBIND
 need(set(aa)==({'scope','boot','runtime','source','layout','frameKey','nativeKey','sites','issued','expires','review'}|({'priorApproval','priorBoot'} if rebinding else set())) and aa['scope']==scope and aa['boot']==UUID(boot).hex and aa['runtime']==runtime and aa['source']==book.identity and aa['layout']==LAYOUT and aa['frameKey']==digest(q['nursery-frame']) and aa['nativeKey']==digest(q['nursery-native']) and aa['review'] in (NURSERY_INITIAL,NURSERY_REBIND) and ticks(aa['issued'])<=now<ticks(aa['expires']) and type(aa['sites'])is dict and set(aa['sites'])==set(book.nodes),'exact same boot independent nursery approval')
 if rebinding:need(not create and hashid(aa['priorApproval']) and hexid(aa['priorBoot'])!=aa['boot'],'exact explicit existing nursery predecessor')
 ids=set()
 for row in aa['sites'].values():
  need(type(row)is dict and set(row)=={'marker','intent'} and hexid(row['marker']) not in ids and hashid(row['intent']) not in ids and row['marker'] not in (aa['boot'],scope['world'],scope['deployment']),'exact independent nursery intent roster');ids.update(row.values())
 need(set(bb)==({'scope','boot','source','nurseryApproval','benchKey','frameKey','issued','expires','review'}|({'priorApproval','priorBoot'} if rebinding else set())) and bb['scope']==scope and bb['boot']==UUID(boot).hex and bb['source']==book.identity and bb['nurseryApproval']==digest(approvals.nursery.raw) and bb['benchKey']==digest(q['procurement-bench']) and bb['frameKey']==digest(q['procurement-frame']) and bb['review']==(PROCUREMENT_REBIND if rebinding else PROCUREMENT_INITIAL) and ticks(bb['issued'])<=now<ticks(bb['expires']),'exact same boot independent procurement approval')
 if rebinding:need(hashid(bb['priorApproval']) and bb['priorBoot']==aa['priorBoot'],'exact same previous nursery and procurement boot')
 ledger=None
 try:
  ledger=stock.Journal(paths.stock_db,book,shared,*reg,{'registry':e['stock-registry'],'hit':e['stock-hit'],'native':n['stock'],'debit':n['debit'],'ball':n['ball']},create=create)
  returned=Returns(ledger,e['return-pre'],n['miss'],n['return'])
  if rebinding:
   # Preflight both separately durable predecessor policy rows before any
   # nursery transition, so a foreign procurement predecessor cannot leave
   # the selected nursery in a new epoch as a side effect.
   for db,table,approval,prior,key in ((selected.db,'corrected_nursery_policy',approvals.nursery,aa,w['nursery-approval']),(ledger.db,'corrected_procurement_policy',approvals.procurement,bb,w['procurement-approval'])):
    row=db.execute('SELECT raw,mac,pin FROM '+table+' WHERE id=1').fetchone();need(row is not None and row[2]==digest(key),'exact retained rollover signer')
    if row[:2]!=(approval.raw,approval.mac()):need(digest(row[0])==prior['priorApproval'],'wrong independently approved predecessor policy')

  pop=CorrectedCapturePopulation(selected,physical,ledger,policy_raw,approvals.capture.raw,approvals.capture.mac(),w['capture-approval'],popkeys,now,returns=returned,explicit=True)
  Requests(pop,n['request'],explicit=True);Offers(pop,n['miss-drop'],explicit=True)
  artifact=CorrectedCaptureSavedArtifact(pop,n['stage'],w['artifact-export'],explicit=True)
  Custody(pop,artifact,n['custody-permit'],n['custody-clear-store'],n['custody-ack'],explicit=True)
  gate=ActorGate(pop,n['origin-profile'],n['earned-profile'],n['actor-gate'],explicit=True)
  # Read-only rank aggregator uses exact same other profession journals and
  # newly constructed stock/returns. Attach caller rank only after success.
  joined=CommercialRanks(shared,ranks.starter,ranks.lockbank,ranks.workshop,capture=CaptureProfession(ledger,returned))
  snapshots=Spool(SnapshotAuthority(gate,ledger,joined,n['snapshot'],explicit=True),paths.snapshots,explicit=True)
  host=Host(pop,snapshots,artifact,paths.profiles,paths.events,paths.stock_proofs,paths.stage,paths.live,UUID(boot).hex,explicit=True)
  host.bind_return_expiry(paths.return_expiry,n['return-expiry'],explicit=True)
  worker=Worker(pop,paths.events,host,projection_key=n['projection'],projection_key_pin=kp['native/projection'],explicit=True)
  bundle=Bundle(worker,artifact,paths.control,gate,explicit=True)
  clock=ClockSource(host,paths.clock,n['clock'],explicit=True)
  scheduler=ArtifactScheduler(bundle,paths.live,paths.artifact_export,explicit=True) if artifact_only else None
  loop=Loop(host,bundle,clock,scheduler=scheduler,explicit=True)
  nursery=Nursery(pop,approvals.nursery.raw,approvals.nursery.mac(),w['nursery-approval'],q['nursery-frame'],q['nursery-native'],UUID(boot).hex,runtime,now,saved_root=paths.live if rebinding else None,explicit=True)
  proc=Procurement(host,nursery,paths.procurement_events,paths.procurement_control,approvals.procurement.raw,approvals.procurement.mac(),w['procurement-approval'],q['procurement-bench'],q['procurement-frame'],now,explicit=True)
  loop.bind_procurement(nursery,paths.nursery_control,paths.nursery_events,proc)
  if not artifact_only:
   need(mux.bind_capture(host) is True,'exact common capture lane binding')
   ranks.attach_capture(joined.capture)
  return Assembly(book,ledger,returned,pop,host,loop,joined,artifact_only)
 except BaseException:
  if ledger is not None:ledger.close()
  raise
