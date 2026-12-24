"""Private exact lower-meltwater Fishing worker. Native cast/READY, common owner
reserve/freeze, globally burned prepared identity, actual durable spawn/empty,
same-file XP, and terminal are separate independently signed events. OFF.
"""
from corrected_owner_fence import Plan,Settlement,DOMAIN as FENCE,canonical,need,uid,sh
from corrected_fishing_paid import Ready,Spawn,EntitySave,Empty,Wire,Progress,snapshot,order,scope,fields,verify,READY,SPAWN,ENTITY,EMPTY,WIRE,PHYSICAL,STAGE,GEOMETRY,PACKSET,SITE,h
from corrected_fishing_physical_fence import CorrectedFishingPhysicalFence,ACTOR,PREPARED,TERMINAL,BANKS,parse_native,tohex,key_ok
from corrected_fishing_spot_cue import frame as cue_frame,DOMAIN as CUE
from corrected_profession_worker import permit_doc,plan_doc
from dataclasses import asdict
from pathlib import Path
import os,sqlite3,json,hmac
REQUEST='origins/corrected-fishing-live-worker/1';ACK='origins/corrected-fishing-live-worker-ack/1';LEASE='origins/corrected-fishing-live-bobber-lease/1'
def sign(domain,doc,key):
 raw=canonical(dict(doc,schema=domain));return raw,hmac.digest(key,(domain+'\0').encode()+raw,'sha256')
def parse(domain,raw,tag,key):
 need(type(raw)is bytes and 1<=len(raw)<=65536 and type(tag)is bytes and len(tag)==32 and hmac.compare_digest(tag,hmac.digest(key,(domain+'\0').encode()+raw,'sha256')),'exact independent fishing runtime wire')
 d=json.loads(raw);need(type(d)is dict and d.get('schema')==domain and canonical(d)==raw,'exact canonical fishing runtime domain');d.pop('schema');return d
def wire(d):
 need(type(d)is dict and set(d)=={'raw','tag'},'exact native fishing proof envelope');return Wire(bytes.fromhex(d['raw']),bytes.fromhex(d['tag']))
class _Source:
 def __init__(self,worker,b,lease,*,frozen=False,out=None,native=None):
  self.w=worker;self.b=b;self.lease=lease;self.frozen=frozen;self.out=out;self.native=native
 def snapshot(self,owner):
  need(owner==self.b.owner,'foreign current native fishing owner');return self.b
 def fresh_enrollment_authorized(self,owner,b):
  return b==self.b and b.owner==owner and (b.revision,b.last_nonce,b.progress)==(0,None,Progress()) and self.lease['owner']==owner
 def exact_ready_and_reserved_site(self,o):
  r=o.ready;return (r.owner,r.world,r.deployment,r.session,r.nonce,r.bobber,r.lease_sha,r.cue_sha,r.rod_digest)==(self.lease['owner'],self.w.shared.world,self.w.shared.deployment,self.lease['session'],self.lease['nonce'],self.lease['bobber'],self.lease['leaseSha'],self.lease['cueSha'],self.lease['rod']) and self.lease['issued']<=r.world_tick<=self.lease['expires'] and o.before==self.b
 def exact_fishing_frozen(self,o,p):return self.frozen and self.exact_ready_and_reserved_site(o) and p.nonce==o.ready.nonce
 def actual_spawn_and_entity_save_settled(self,t,p):
  return self.frozen and self.out is not None and self.out['phase']=='SPAWNED' and self.out['spawnSha']==t.spawn_sha and self.out['entityProofSha']==t.entity_proof_sha and self.out['planSha']==h(canonical(p.body()))
 def actual_known_empty_site_settled(self,t,p):
  return self.frozen and self.out is not None and self.out['phase']=='EMPTY' and self.out['emptySha']==t.empty_sha and self.out['planSha']==h(canonical(p.body()))
 def native_fishing_save_tick(self,t):need(self.native is not None,'no native same-file Fishing save');return json.loads(self.native.raw)['tick']
 def native_fishing_xp_wire(self,t):return self.native
 def actual_fishing_same_file_frozen(self,t,p,file):return self.frozen and self.native is not None and json.loads(self.native.raw)['nativeFileSha']==file and p.nonce==t.order.ready.nonce
class CorrectedFishingRuntimeWorker:
 def __init__(self,path,physical,runtime,boot,request_key,ack_key,cue_key,*,explicit=False,create=False):
  need(explicit is True and type(physical)is CorrectedFishingPhysicalFence and sh(runtime) and uid(boot),'exact independent corrected Fishing worker')
  self.physical=physical;self.paid=physical.paid;self.shared=physical.common;self.runtime=runtime;self.boot=boot;self.req=request_key;self.ack=ack_key;self.cue=cue_key;self.context=None
  keys=(request_key,ack_key,cue_key,physical.key,physical.actor_key,physical.prepared_key,physical.terminal_key,*self.paid.keys,physical.physical._key,physical.j.deploy_key,*physical.j.keys.values(),self.shared._coordinator,*self.shared.keys.values())
  need(all(key_ok(k) for k in keys) and len(set(keys))==len(keys) and all(physical.approval[2]!=h(k) and physical.physical.approval[2]!=h(k) for k in keys[:3]),'independent exact Fishing transport keys')
  self.scope=dict(stage=STAGE,geometry=GEOMETRY,packset=PACKSET,source=PHYSICAL,site=SITE,world=self.shared.world,deployment=self.shared.deployment,runtime=runtime)
  p=Path(path).absolute();need(not p.is_symlink(),'private Fishing worker path')
  if create:
   fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
  need(p.is_file() and p.stat().st_nlink==1 and p.stat().st_mode&0o077==0,'private Fishing worker journal');self.db=sqlite3.connect(p.as_uri()+'?mode=rw',uri=True,isolation_level=None);self.db.execute('PRAGMA synchronous=EXTRA')
  pin=canonical(dict(scope=self.scope,boot=boot,request=h(request_key),ack=h(ack_key),cue=h(cue_key)))
  if create:
   self.db.execute('CREATE TABLE meta(pin BLOB NOT NULL)');self.db.execute('INSERT INTO meta VALUES(?)',(pin,));self.db.execute('CREATE TABLE leases(nonce TEXT PRIMARY KEY,bobber TEXT UNIQUE,owner TEXT NOT NULL,expires INTEGER NOT NULL,phase TEXT NOT NULL,raw BLOB NOT NULL,tag BLOB NOT NULL,origin BLOB NOT NULL,originTag BLOB NOT NULL)')
   self.db.execute("CREATE UNIQUE INDEX current_lease ON leases((1)) WHERE phase IN ('LIVE','PAID')")
   self.db.execute('CREATE TABLE transport(serial TEXT PRIMARY KEY,raw BLOB NOT NULL,tag BLOB NOT NULL,ack BLOB NOT NULL,ackTag BLOB NOT NULL)')
  need(self.db.execute('SELECT pin FROM meta').fetchall()==[(pin,)],'exact same boot/runtime Fishing worker, no implicit recovery migration')
 def close(self):self.db.close()
 def _lease(self,nonce):
  row=self.db.execute('SELECT phase,raw,tag,origin,originTag FROM leases WHERE nonce=?',(nonce,)).fetchone();need(row is not None,'original Fishing bobber lease absent');d=parse(LEASE,row[1],row[2],self.ack);d['leaseSha']=h(row[1]);q=parse(REQUEST,row[3],row[4],self.req)
  need(d['scope']==self.scope and d['boot']==self.boot and d['nonce']==nonce and q['phase']=='LEASE' and all(q[k]==d[k] for k in ('scope','boot','owner','session','nonce','bobber')) and q['payload']['rod']==d['rod'] and q['payload']['selected']==d['selected'],'changed actual native retained cast lease')
  return row,d
 def cue_frame(self,now):return cue_frame(self.physical,self.runtime,self.boot,now,self.cue)
 def _lease_cast(self,q,raw,tag,now):
  p=q['payload'];need(type(p)is dict and set(p)=={'rod','selected','bank','callback','profileSha','originSha','cueRaw','cueTag'} and sh(p['rod']) and sh(p['profileSha']) and sh(p['originSha']) and type(p['selected'])is int and 0<=p['selected']<=8 and tuple(p['bank']) in BANKS and type(p['callback'])is int and 0<=p['callback']<=2147483647,'actual exact native grounded fishing cast')
  c_raw=bytes.fromhex(p['cueRaw']);c_tag=bytes.fromhex(p['cueTag']);c=parse(CUE,c_raw,c_tag,self.cue);need(all(c[k]==self.scope[k] for k in self.scope) and c['boot']==self.boot and c['available'] is True and c['observed']<=q['observed']<=now<=c['expires'],'exact independent current available Fishing cue')
  self.db.execute("UPDATE leases SET phase='EXPIRED' WHERE phase='LIVE' AND expires<?",(now,))
  need(self.shared.outstanding(q['owner']) is None and self.db.execute("SELECT 1 FROM leases WHERE phase IN ('LIVE','PAID') OR nonce=? OR bobber=?",(q['nonce'],q['bobber'])).fetchone() is None,'prior lease or identity still held')
  with self.physical.j.txn():
   f=self.physical;f._gate(now);v=f._latest();need(v is None or v['phase']=='RETIRED' and now>=v['readyAt'],'occupied native Fishing site')
   ids={tohex(q[k]) for k in ('owner','session','nonce','bobber')};need(ids.isdisjoint(f.physical.active_refs_locked()) and all(ids.isdisjoint(r) for r in f.j.db.execute('SELECT actor,session,lead FROM selected_active_seat')),'another native physical actor or identity held')
  d=dict(scope=self.scope,boot=self.boot,owner=q['owner'],session=q['session'],nonce=q['nonce'],bobber=q['bobber'],rod=p['rod'],selected=p['selected'],issued=q['observed'],expires=min(q['observed']+800,self.physical.a['expires']-1),cueSha=h(c_raw))
  lr,lt=sign(LEASE,d,self.ack);self.db.execute("INSERT INTO leases VALUES(?,?,?,?, 'LIVE',?,?,?,?)",(q['nonce'],q['bobber'],q['owner'],d['expires'],lr,lt,raw,tag));return dict(lease=lr.hex(),leaseTag=lt.hex())
 def _exact(self,p,ph,now):
  if self.context is None:return False
  q,t=self.context
  if now!=t or q['phase']!=ph or (q['owner'],q['session'],q['nonce'])!=(p.owner,p.session,p.nonce) or p.lane!='FISHING':return False
  if ph=='READY':return p.observed==q['observed'] and p.observed<=now<=p.expires
  return q['payload']['plan']==p.body() and (ph=='EXPIRE' and now>p.expires or ph!='EXPIRE' and p.observed<=q['observed']<=p.expires+40)
 def current_authenticated(self,p,now):return self._exact(p,'READY',now) or self._exact(p,'PREPARED_FROZEN',now)
 def exclusive_native_freeze(self,p,now):return self._exact(p,'PREPARED_FROZEN',now)
 def no_native_dispatch(self,p):return self.context is not None and self._exact(p,'EXPIRE',self.context[1])
 def independently_durable_lane_commit(self,s):
  try:return type(s)is Settlement and self.context is not None and self._exact(s.plan,'SAVED',self.context[1]) and self.paid.durable(s.plan)==s
  except (ValueError,TypeError,KeyError,AttributeError):return False
 def ingest(self,raw,tag,now):
  q=parse(REQUEST,raw,tag,self.req);need(set(q)=={'scope','boot','phase','owner','session','nonce','bobber','observed','payload'} and q['scope']==self.scope and q['boot']==self.boot and all(uid(q[k]) for k in ('owner','session','nonce','bobber')) and len({q[k] for k in ('owner','session','nonce','bobber')}|{self.shared.world,self.shared.deployment})==6 and type(now)is int and type(q['observed'])is int and 0<=q['observed']<=now and type(q['payload'])is dict,'exact authenticated native Fishing event')
  serial=h(raw);old=self.db.execute('SELECT raw,tag,ack,ackTag FROM transport WHERE serial=?',(serial,)).fetchone()
  if old is not None:
   need(old[:2]==(raw,tag),'changed exact native Fishing replay');a=parse(ACK,*old[2:],self.ack)
   need(a.get('serial')==serial and a.get('scope')==self.scope and a.get('boot')==self.boot and all(a.get(k)==q[k] for k in ('owner','session','nonce','bobber')) and type(a.get('observed'))is int and q['observed']<=a['observed']<=min(now,q['observed']+12),'changed durable signed Fishing ACK')
   return old[2:]
  need(now<=q['observed']+12,'fresh native Fishing authority expired; no retry mutation')
  need(self.context is None,'no concurrent Fishing worker context');self.context=(q,now)
  try:
   phase,payload=self._event(q,raw,tag,now)
   a,b=sign(ACK,dict(scope=self.scope,boot=self.boot,owner=q['owner'],session=q['session'],nonce=q['nonce'],bobber=q['bobber'],serial=serial,phase=phase,observed=now,payload=payload),self.ack);self.db.execute('INSERT INTO transport VALUES(?,?,?,?,?)',(serial,raw,tag,a,b));return a,b
  finally:self.context=None
 def _event(self,q,raw,tag,now):
  phase=q['phase'];d=q['payload'];nonce=q['nonce']
  if phase=='LEASE':return 'LEASED',self._lease_cast(q,raw,tag,now)
  row,lease=self._lease(nonce);need(all(lease[k]==q[k] for k in ('owner','session','nonce','bobber')),'changed original leased Fishing bobber')
  if phase=='ABANDON':
   need(set(d)=={'leaseSha'} and d['leaseSha']==lease['leaseSha'] and row[0] in ('LIVE','EXPIRED','ABANDONED') and self.shared.outstanding(q['owner']) is None,'only exact unused pre-READY cast may be cancelled')
   # A partially committed READY must remain held, rather than freeing a
   # native site using a stale nonce. This branch creates no physical/paid row.
   need(self.paid.db.execute("SELECT 1 FROM orders WHERE nonce=?",(nonce,)).fetchone() is None,'paid Fishing nonce still retained')
   with self.physical.j.txn():
    self.physical._gate(now);need(self.physical.j.db.execute('SELECT 1 FROM corrected_fishing_generation WHERE nonce=?',(tohex(nonce),)).fetchone() is None,'physical Fishing generation still retained')
   if row[0]!='ABANDONED':self.db.execute("UPDATE leases SET phase='ABANDONED' WHERE nonce=? AND phase IN ('LIVE','EXPIRED')",(nonce,))
   return 'ABANDONED',dict(leaseSha=d['leaseSha'])
  if phase=='READY':
   need(row[0] in ('LIVE','PAID') and now<=lease['expires'] and set(d)=={'ready','actor','snapshot'},'fresh exact native original READY')
   rw,aw=wire(d['ready']),wire(d['actor']);rv=parse_native(READY,rw,self.paid.keys[0]);r=Ready(**{k:rv[k] for k in Ready.__dataclass_fields__});b=snapshot(d['snapshot']);o=order(self.paid.book,r,b,rw,self.paid.keys[0]);host=_Source(self,b,lease)
   a=parse_native(ACTOR,aw,self.physical.actor_key);deadline=a['deadline'];need(r.world_tick==q['observed'] and type(deadline)is int and now+3<=deadline<=r.world_tick+39 and host.exact_ready_and_reserved_site(o),'exact original READY opportunity expired or changed')
   old=self.paid.db.execute('SELECT scope FROM orders WHERE nonce=?',(nonce,)).fetchone()
   if old is None:
    head=self.shared.db.execute('SELECT revision FROM owner_head WHERE owner=?',(q['owner'],)).fetchone();p=Plan(STAGE,GEOMETRY,PACKSET,r.world,r.deployment,r.owner,r.session,r.nonce,'FISHING',1 if head is None else head[0]+1,r.world_tick,deadline,h(canonical(asdict(o))))
    if self.paid.current(r.owner) is None:self.paid.enroll(host,r.owner)
    self.paid.prepare(host,r,p,rw)
   else:p=plan_doc(old[0]);need(self.paid.row(p)[1]==o,'changed native READY replay')
   held=self.shared.outstanding(p.owner);seal=hmac.digest(self.shared.keys['FISHING'],FENCE+b'PLAN\0'+canonical(p.body()),'sha256')
   if held is None:permit=self.shared.reserve(p,seal,now)
   else:need(held[:2]==(p,'reserved'),'wrong retained Fishing reservation');permit=self.shared.recovery_permit(p)
   with self.physical.j.txn():self.physical._gate(now);v=self.physical._latest()
   if v is None or v['nonce']!=tohex(nonce):v=self.physical.reserve(p,aw,now)
   else:need(v['phase']=='RESERVED' and v['actorSha']==h(aw.raw) and v['planSha']==h(canonical(p.body())),'different retained native Fishing physical reservation')
   self.db.execute("UPDATE leases SET phase='PAID' WHERE nonce=?",(nonce,));return 'RESERVED',dict(permit=permit_doc(permit),generation=v['generation'],plan=p.body(),order=asdict(o))
  need(set(d)>={'plan','generation'},'exact retained Fishing plan and generation');p=plan_doc(canonical(d['plan']));g=d['generation'];need(p.nonce==nonce and p.owner==q['owner'] and p.session==q['session'] and p.lane=='FISHING' and row[0]=='PAID','exact original paid Fishing lease');pr,o,t=self.paid.row(p)
  if phase=='RESERVED_FROZEN':
   held=self.shared.outstanding(p.owner)
   need(set(d)=={'plan','generation'} and self.physical.retained(g,p,now)['phase']=='RESERVED' and held is not None and held[:2]==(p,'reserved') and pr[0]=='PREPARED' and t is None,'exact original native freeze before specimen preparation')
   permit=self.shared.recovery_permit(p)
   return 'FROZEN',dict(permit=permit_doc(permit),generation=g,plan=p.body())
  if phase=='PREPARED':
   held=self.shared.outstanding(p.owner)
   need(set(d)=={'plan','generation','proof'} and self.physical.retained(g,p,now)['phase']=='RESERVED' and held is not None and held[:2]==(p,'reserved') and pr[0]=='PREPARED' and t is None,'exact native prepared specimen once, before any STARTED')
   v=self.physical.prepared(g,p,wire(d['proof']),now);return 'PREPARED',dict(generation=g,plan=p.body(),preparedSha=v['preparedSha'],entity=v['entity'],pokemon=v['pokemon'])
  if phase=='PREPARED_FROZEN':
   v=self.physical.retained(g,p,now);due=now+5;held=self.shared.outstanding(p.owner)
   # A missed native bite window before STARTED is safely expirable. Validate
   # every native schedule constraint before crossing the common paid boundary.
   need(set(d)=={'plan','generation'} and v['phase']=='PREPARED' and v['observed']<=now and due<=min(v['deadline'],v['expires']) and held is not None and held[:2]==(p,'reserved') and pr[0]=='PREPARED' and t is None,'exact future native Fishing dispatch before STARTED')
   previous=self.db.execute("SELECT ack,ackTag FROM transport WHERE json_extract(CAST(ack AS TEXT),'$.phase')='PREPARED' AND json_extract(CAST(ack AS TEXT),'$.nonce')=?",(nonce,)).fetchall()
   need(len(previous)==1,'exact original prepared ACK required before STARTED')
   prepared=parse(ACK,*previous[0],self.ack);need(prepared['payload']==dict(generation=g,plan=p.body(),preparedSha=v['preparedSha'],entity=v['entity'],pokemon=v['pokemon']),'changed prepared Fishing authority')
   seal=hmac.digest(self.shared.keys['FISHING'],FENCE+b'PLAN\0'+canonical(p.body()),'sha256');permit=self.shared.start(p,seal,now)
   self.paid.start(_Source(self,o.before,lease,frozen=True),p)
   dispatch,seal=self.physical.schedule(g,p,now,due);return 'DISPATCH',dict(generation=g,plan=p.body(),permit=permit_doc(permit),due=due,dispatch=dispatch.hex(),dispatchTag=seal)
  if phase=='OUTCOME':
   need(self.physical.retained(g,p,now)['phase']=='SCHEDULED','actual scheduled native Fishing outcome required')
   if set(d)=={'plan','generation','spawn','entity'}:
    sw,ew=wire(d['spawn']),wire(d['entity']);sp=parse_native(SPAWN,sw,self.paid.keys[1]);es=parse_native(ENTITY,ew,self.paid.keys[2]);sp=Spawn(**{k:sp[k] for k in Spawn.__dataclass_fields__});es=EntitySave(**{k:es[k] for k in EntitySave.__dataclass_fields__});v=self.physical.spawned(g,p,sp,sw,es,ew,now);t=self.paid.attach(_Source(self,o.before,lease,frozen=True,out=v),p,sp,es,sw,ew)
   else:
    need(set(d)=={'plan','generation','empty'},'exact mutually exclusive native Fishing outcome');ew=wire(d['empty']);e=parse_native(EMPTY,ew,self.paid.keys[3]);e=Empty(**{k:e[k] for k in Empty.__dataclass_fields__});v=self.physical.known_empty(g,p,e,ew,now);t=self.paid.attach(_Source(self,o.before,lease,frozen=True,out=v),p,empty=e,empty_wire=ew)
   due=now+5;need(due<=min(o.ready.world_tick+80,p.expires+40),'native Fishing paid writer due expired');return 'XP_DISPATCH',dict(generation=g,plan=p.body(),due=due,marker=fields(t,p,due),cells=[None if c is None else asdict(c) for c in o.before.cells])
  if phase=='SAVED':
   need(set(d)=={'plan','generation','proof'} and t is not None,'actual native same-file Fishing receipt');w=wire(d['proof']);prior=self.db.execute("SELECT ack,ackTag FROM transport WHERE json_extract(CAST(ack AS TEXT),'$.phase')='XP_DISPATCH' AND json_extract(CAST(ack AS TEXT),'$.nonce')=?",(nonce,)).fetchall();need(len(prior)==1,'exact independently issued Fishing XP dispatch');xp=parse(ACK,*prior[0],self.ack);need(xp['payload']['plan']==p.body() and json.loads(w.raw)['tick']==xp['payload']['due'],'actual native XP save not at issued exact due');value=self.paid.recover(_Source(self,t.after,lease,frozen=True,native=w),p);seal=hmac.digest(self.shared.keys['FISHING'],FENCE+b'SETTLE\0'+canonical(value.body()),'sha256');self.shared.settle(value,seal);v=self.physical.release_paid(g,p,now)
   if v['phase']=='RETIRED':self.db.execute("UPDATE leases SET phase='RETIRED' WHERE nonce=?",(nonce,))
   return 'SETTLED',dict(generation=g,plan=p.body(),permit=permit_doc(self.shared.release_permit(p)),phase=v['phase'])
  if phase=='TERMINAL':
   need(set(d)=={'plan','generation','proof'},'actual native Fishing terminal absence');v=self.physical.terminal(g,p,wire(d['proof']),now);self.db.execute("UPDATE leases SET phase='RETIRED' WHERE nonce=?",(nonce,));return 'RETIRED',dict(generation=g,plan=p.body(),readyAt=v['readyAt'])
  if phase=='EXPIRE':
   need(set(d)=={'plan','generation'} and self.shared.expire(p,now),'exact no-dispatch common expiry');self.paid.expire_unstarted(p);v=self.physical.expire(g,p,now);self.db.execute("UPDATE leases SET phase='RETIRED' WHERE nonce=?",(nonce,));return 'EXPIRED',dict(generation=g,plan=p.body(),permit=permit_doc(self.shared.release_permit(p)))
  raise ValueError('unknown native Fishing runtime event')
class Spool:
 """Exact private native off-thread handoff. No automatic activation."""
 def __init__(self,root,worker):
  import stat
  need(type(root)is type(Path()) and root.is_absolute() and root.resolve(strict=True)==root and type(worker)is CorrectedFishingRuntimeWorker,'exact private Fishing spool');a=root.stat();need(stat.S_ISDIR(a.st_mode) and stat.S_IMODE(a.st_mode)==0o700 and a.st_uid==os.geteuid(),'private Fishing spool');self.root=root;self.pin=(a.st_dev,a.st_ino);self.worker=worker;self.cursor=None
 def exact(self):
  import stat
  a=self.root.stat();need(self.root.resolve(strict=True)==self.root and (a.st_dev,a.st_ino)==self.pin and stat.S_IMODE(a.st_mode)==0o700 and a.st_uid==os.geteuid(),'private Fishing spool replaced')
 def _read(self,name):
  import stat
  self.exact();p=self.root/name;a=p.lstat();need(stat.S_ISREG(a.st_mode) and stat.S_IMODE(a.st_mode)==0o600 and a.st_nlink==1 and a.st_uid==os.geteuid() and 0<a.st_size<=200000,'private immutable Fishing native frame')
  fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
  try:
   b=os.fstat(fd);need((a.st_ino,a.st_dev,a.st_size,a.st_mtime_ns)==(b.st_ino,b.st_dev,b.st_size,b.st_mtime_ns),'Fishing native frame identity changed');v=os.read(fd,a.st_size+1);need(len(v)==a.st_size and os.fstat(fd).st_mtime_ns==a.st_mtime_ns,'Fishing native frame changed');return v
  finally:os.close(fd)
 def _write(self,name,raw,*,replace=False):
  self.exact();p=self.root/name
  if p.exists():
   old=self._read(name)
   if old==raw:return
   need(replace,'immutable Fishing ACK changed')
  tmp=self.root/('.'+name+'.tmp');fd=os.open(tmp,os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW,0o600)
  try:
   with os.fdopen(fd,'wb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
   if replace:os.replace(tmp,p)
   else:os.link(tmp,p);os.unlink(tmp)
   dfd=os.open(self.root,os.O_DIRECTORY)
   try:os.fsync(dfd)
   finally:os.close(dfd)
  finally:
   if tmp.exists():tmp.unlink()
 def drain(self,now,limit=16):
  import re
  self.exact();need(type(limit)is int and 1<=limit<=64,'bounded native Fishing worker drain');out=[];paths=sorted(p for p in self.root.glob('*.receipt') if not (self.root/(p.stem+'.ack')).exists());need(len(paths)<=4096,'bounded pending Fishing spool')
  if self.cursor is not None:paths=[p for p in paths if p.name>self.cursor]+[p for p in paths if p.name<=self.cursor]
  for p in paths[:limit]:
   self.cursor=p.name
   if not re.fullmatch('[0-9a-f]{64}\\.receipt',p.name):continue
   try:
    envelope=self._read(p.name);v=json.loads(envelope);need(set(v)=={'raw','tag'} and canonical(v)==envelope,'exact private Fishing worker envelope');raw,tag=bytes.fromhex(v['raw']),bytes.fromhex(v['tag']);need(h(raw)==p.stem,'Fishing native receipt filename changed');a,b=self.worker.ingest(raw,tag,now);self._write(p.stem+'.ack',canonical(dict(raw=a.hex(),tag=b.hex())));out.append((p.stem,'accepted'))
   except (OSError,ValueError,KeyError,TypeError) as e:out.append((p.stem,'held',str(e)))
  return tuple(out)
 def publish_cue(self,now):
  raw,tag=self.worker.cue_frame(now);self._write('fishing-cue.cache',canonical(dict(raw=raw.hex(),tag=tag.hex())),replace=True)
  return h(raw)
