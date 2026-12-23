"""Actual native nursery hit / regional paid bench source into the existing
CAPTURE_STOCK journal and sole shared owner fence. OFF, no native actor minted.
A separate bounded signed frame exposes exact RESERVED/STARTED/due/save release."""
import json,hmac,os,stat,tempfile
from dataclasses import asdict
from pathlib import Path
from uuid import UUID
from native_stage33_scheduler import canonical,digest,signed,need,hashid,ticks
from corrected_capture_runtime_worker_host import Host,PrivateRoot
from corrected_capture_nursery_authority import Authority as Nursery
from corrected_owner_fence import DOMAIN as COMMON,Plan
import corrected_capture_stock as stock
BENCH='ORIGINS-CORRECTED-CAPTURE-STOCK-BENCH-V1'
FILE='ORIGINS-CORRECTED-CAPTURE-PROCUREMENT-FILE-V1'
FRAME='ORIGINS-CORRECTED-CAPTURE-PROCUREMENT-CONTROL-V1'
EXPIRY='ORIGINS-CORRECTED-CAPTURE-PROCUREMENT-NO-DISPATCH-V1'
APPROVAL='ORIGINS-CORRECTED-CAPTURE-PROCUREMENT-POLICY-V1'
COURTS={'Articuno':(-1176,115,-502,'polished_andesite'),'Zapdos':(672,78,290,'andesite'),'Moltres':(-896,103,673,'polished_tuff')}
ACTIONS=('harvest_apricorn','harvest_raw_copper','blacksmith_refine','artisan_assemble')
def court_sha(realm,action):return digest(canonical([BENCH,'EXACT_REGIONAL_STOCK_COURT',realm,action,list(COURTS[realm])]))
def wire(raw,tag):return dict(raw=raw.hex(),tag=tag.hex() if type(tag)is bytes else tag)
class Procurement:
 def __init__(self,host,nursery,events,control,approval,tag,approval_key,bench_key,frame_key,now,*,explicit=False):
  need(explicit is True and type(host)is Host and type(nursery)is Nursery and nursery.pop is host.pop and getattr(host,'procurement',None) is None,'exact actual capture procurement source')
  p=host.pop;independent=[approval_key,bench_key,frame_key,nursery.key,nursery.native,*p.keys.values(),*p.j.keys.values(),p.j.deploy_key,p.physical._key,*p.stock.keys.values(),*p.stock.shared.keys.values(),p.stock.shared._coordinator,host.snapshots.authority.key,host.snapshots.authority.actor.origin_key,host.snapshots.authority.actor.earned_key,host.snapshots.authority.actor.gate_key,host.artifact.stage_key,host.artifact.export_key]
  need(all(type(k)is bytes and len(k)==32 and any(k) for k in independent) and len(set(independent[:3]))==3 and set(independent[:3]).isdisjoint(independent[3:]),'independent actual stock procurement source keys')
  a=signed(approval,tag,approval_key,APPROVAL);need(set(a)=={'scope','boot','source','nurseryApproval','benchKey','frameKey','issued','expires','review'} and a['scope']==p.scope and a['boot']==host.boot and a['source']==p.stock.book.identity and a['nurseryApproval']==digest(nursery.approval[0]) and a['benchKey']==digest(bench_key) and a['frameKey']==digest(frame_key) and ticks(a['issued'])<=now<ticks(a['expires']) and a['review']=='explicit-corrected-stock-procurement-no-native-dispatch','exact independent procurement approval')
  self.host,self.pop,self.nursery,self.stock,self.shared,self.a=host,p,nursery,p.stock,p.stock.shared,a;self.bench,self.key=bench_key,frame_key;self.events,self.control=PrivateRoot(events),PrivateRoot(control);self.approval=(approval,tag,digest(approval_key))
  roots=[self.events.path,self.control.path,host.live,host.events.path,host.profiles.path,host.proofs.path,host.stage.path,host.snapshots.root];need(len(set(roots))==len(roots) and all(x==y or x not in y.parents and y not in x.parents for x in roots for y in roots),'separate native procurement roots')
  self.stock.db.executescript("""CREATE TABLE IF NOT EXISTS corrected_procurement_policy(id INTEGER PRIMARY KEY CHECK(id=1),raw BLOB NOT NULL,mac TEXT NOT NULL,pin TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS corrected_procurement_request(nonce TEXT PRIMARY KEY,source TEXT UNIQUE NOT NULL,raw BLOB NOT NULL,mac TEXT NOT NULL,state TEXT NOT NULL,plan BLOB,due INTEGER);""")
  with self.stock.tx():self.stock.db.execute('INSERT OR IGNORE INTO corrected_procurement_policy VALUES(1,?,?,?)',self.approval)
  self._gate(now);host.procurement=self
 def _gate(self,now):
  need(self.a['issued']<=ticks(now)<self.a['expires'] and self.stock.db.execute('SELECT raw,mac,pin FROM corrected_procurement_policy WHERE id=1').fetchone()==self.approval,'inactive procurement source')
 def _read(self,path):
  _,raw,tag=self.events.wire(path.name,FILE,{'raw','tag'},8192);tag=tag.hex();v=json.loads(raw);domain=v[0];need(domain in (stock.HIT,BENCH) and path.name==digest(raw)+'.receipt','exact native procurement receipt')
  b=signed(raw,tag,self.stock.keys['hit'] if domain==stock.HIT else self.bench,domain);need(b['scope']==self.pop.scope and b['source']==self.stock.book.identity,'foreign native procurement scope');return domain,raw,tag,b
 def _source(self,source):
  return self._read(self.events.path/(source+'.receipt'))
 def exact_hit(self,v,node,s):
  domain,raw,tag,b=self._source(digest(canonical([stock.HIT,v])));now=self.host._tick();need(domain==stock.HIT and v==b and v['actor']==s.owner and v['session']==self.host._evidence(s.owner,now).session and v['tick']<=now<=v['tick']+20 and node['realm']==s.realm,'actual current native nursery hit')
  with self.nursery.j.txn():
   self.nursery._gate(now);r=self.nursery.j.db.execute('SELECT marker,state,raw,mac FROM corrected_nursery_install WHERE site=?',(v['node'],)).fetchone();need(r is not None and r[0]==UUID(v['marker']).hex and r[1]=='INSTALLED','native nursery install not independently retained');d,q=self.nursery._source(r[2],r[3],now);need(q['site']==v['node'] and q['marker']==r[0],'wrong retained nursery state')
  return True
 def _bench(self,b,now):
  need(set(b)=={'scope','source','actor','session','nonce','action','realm','selected','observed','profileSha','courtSha'} and b['action'] in ACTIONS[2:] and b['realm'] in COURTS and b['courtSha']==court_sha(b['realm'],b['action']) and b['observed']<=now<=b['observed']+20,'exact actual native regional bench source')
  e=self.host._evidence(b['actor'],now);need(e.session==b['session'] and e.phase=='UNLOCKED' and e.snapshot.realm==b['realm'] and e.selected==b['selected'] and e.profile_sha==b['profileSha'],'actual current bench actor/profile/inventory changed');return e
 def preflight(self,p,o):
  domain,raw,tag,v=self._source(o.source);now=self.host._tick();need(p.owner==o.before.owner and p.nonce==o.after.last_nonce and stock.intent(self.stock.book,o)==p.intent,'exact retained stock procurement plan')
  if domain==stock.HIT:
   need(p.nonce==v['event'] and p.owner==v['actor'] and p.session==v['session'] and p.observed==v['tick'] and o.action==('harvest_apricorn' if self.stock.book.nodes[v['node']]['resource']==stock.APR else 'harvest_raw_copper') and self.exact_hit(v,self.stock.book.nodes[v['node']],o.before),'actual third native nursery stock source')
  else:
   e=self._bench(v,now);need((p.owner,p.session,p.nonce,p.observed,o.action,o.selected)==(v['actor'],v['session'],v['nonce'],v['observed'],v['action'],v['selected']) and e.snapshot==o.before,'actual exact regional bench operation changed')
  return True
 def _ingest(self,path,now):
  domain,raw,tag,v=self._read(path);source=digest(raw);owner=v['actor'];nonce=v['event'] if domain==stock.HIT else v['nonce'];old=self.stock.db.execute('SELECT source,raw,mac,state FROM corrected_procurement_request WHERE nonce=?',(nonce,)).fetchone()
  if old is not None:need(old[:3]==(source,raw,tag),'changed native procurement request');return
  e=self.host._evidence(owner,now);need(e.phase=='UNLOCKED' and e.session==v['session'] and self.shared.outstanding(owner) is None,'actual unlocked current procurement actor')
  if self.stock.head(owner) is None:self.stock.enroll(self.host,owner)
  if domain==stock.HIT:
   prior=self.stock.db.execute('SELECT raw,tag FROM hits WHERE event=?',(nonce,)).fetchone()
   if prior is None:third=self.stock.nursery_hit(self.host,raw,bytes.fromhex(tag))
   else:
    need(prior==(raw,bytes.fromhex(tag)),'changed retained native hit replay');r=self.stock.db.execute('SELECT hits,last,owner,actorSession,marker FROM nodes WHERE node=?',(v['node'],)).fetchone();third=source if r==(3,v['tick'],owner,v['session'],v['marker']) else None
   if third is None:
    with self.stock.tx():self.stock.db.execute("INSERT INTO corrected_procurement_request VALUES(?,?,?,?,'OBSERVED',NULL,NULL)",(nonce,source,raw,tag))
    return
   action='harvest_apricorn' if self.stock.book.nodes[v['node']]['resource']==stock.APR else 'harvest_raw_copper';observed=v['tick'];selected=e.selected
  else:self._bench(v,now);action=v['action'];observed=v['observed'];selected=v['selected']
  need(observed<=now<=observed+20,'stale native procurement input')
  prior=self.stock.db.execute('SELECT plan FROM orders WHERE nonce=?',(nonce,)).fetchone()
  if prior is None:
   order=stock.order(self.stock.book,e.snapshot,nonce,action,source,selected,observed,None,self.stock.units)
   head=self.shared.db.execute('SELECT revision FROM owner_head WHERE owner=?',(owner,)).fetchone();rev=1 if head is None else head[0]+1
   plan=Plan(self.shared.stage,self.shared.geometry,self.shared.packset,self.shared.world,self.shared.deployment,owner,e.session,nonce,'CAPTURE_STOCK',rev,observed,observed+80,stock.intent(self.stock.book,order));self.stock.prepare(self.host,plan,order)
  else:
   b=json.loads(prior[0]);b.pop('schema');plan=Plan(**b);_,order=self.stock._row(plan);need(order.source==source and order.action==action and order.before==e.snapshot,'changed pre-reserve procurement replay')
  with self.stock.tx():self.stock.db.execute("INSERT INTO corrected_procurement_request VALUES(?,?,?,?,'PREPARED',?,NULL)",(nonce,source,raw,tag,canonical(plan.body())))
  seal=hmac.digest(self.shared.keys['CAPTURE_STOCK'],COMMON+b'PLAN\0'+canonical(plan.body()),'sha256');self.shared.reserve(plan,seal,now)
  with self.stock.tx():self.stock.db.execute("UPDATE corrected_procurement_request SET state='RESERVED' WHERE nonce=?",(nonce,))
 def expiry_proof(self,p,now):
  request=self.stock.db.execute('SELECT source,plan FROM corrected_procurement_request WHERE nonce=?',(p.nonce,)).fetchone()
  need(request is not None and request[1]==canonical(p.body()),'exact retained procurement expiry request')
  r,o=self.stock._row(p);need(r[0] in ('PREPARED','EXPIRED') and all(x is None for x in r[4:]) and o.source==request[0] and o.action in ACTIONS,'no dispatched native procurement')
  serial=digest(('origins-corrected-procurement-expiry/'+p.nonce).encode('ascii'))
  if r[0]=='EXPIRED':
   retained=self.stock.db.execute('SELECT raw,tag FROM corrected_procurement_expiry WHERE nonce=?',(p.nonce,)).fetchone();need(retained is not None,'missing durable actual expiry witness');raw,tag=retained
  else:_,raw,tag=self.events.wire(serial+'.expiry',FILE,{'raw','tag'},8192)
  v=signed(raw,tag.hex(),self.bench,EXPIRY)
  need(set(v)=={'scope','boot','source','sourceSha','plan','observed','kind'} and v['scope']==self.pop.scope and v['boot']==self.host.boot and v['source']==self.stock.book.identity and v['sourceSha']==o.source and v['plan']==p.body() and p.expires<ticks(v['observed'])<=now and v['kind']=='EXACT_RETAINED_RESERVED_NEVER_DISPATCHED','exact native never-dispatched procurement witness')
  return raw,tag
 def no_native_dispatch(self,p):
  try:
   now=self.host._tick();held=self.shared.outstanding(p.owner);need(held is not None and held[:2]==(p,'reserved') and now>p.expires,'exact unstarted shared procurement')
   r,_=self.stock._row(p);need(r[0]=='PREPARED','stock order is not untouched')
   self.expiry_proof(p,now);return True
  except (ValueError,KeyError,TypeError,OSError):return False
 def _rows(self,now):
  out=[]
  for nonce,source,state,rawplan,due in self.stock.db.execute("SELECT nonce,source,state,plan,due FROM corrected_procurement_request WHERE state NOT IN ('OBSERVED','HELD') ORDER BY CASE WHEN state IN ('SETTLED','EXPIRED') THEN 1 ELSE 0 END,rowid DESC LIMIT 50"):
   try:
    b=json.loads(rawplan);b.pop('schema');p=Plan(**b);r,o=self.stock._row(p);held=self.shared.outstanding(p.owner);release=self.shared.release_permit(p)
    if release is not None:
     phase=json.loads(release.payload)['phase'];need(phase in ('SETTLED','EXPIRED'),'exact procurement terminal release')
     if phase=='EXPIRED':
      raw,tag=self.expiry_proof(p,now);self.stock.expire_procurement(self.host,p,raw,tag)
     if state!=phase:
      with self.stock.tx():self.stock.db.execute("UPDATE corrected_procurement_request SET state=? WHERE nonce=?",(phase,nonce))
     if now-json.loads(release.payload)['tick']>1200:continue
     out.append(dict(kind=phase,sourceSha=source,plan=p.body(),common=wire(release.payload,release.tag),projection=None));continue
    if held is None and state=='PREPARED' and r[0]=='PREPARED' and now<=p.expires:
     need(self.preflight(p,o),'exact retained native pre-reserve source');seal=hmac.digest(self.shared.keys['CAPTURE_STOCK'],COMMON+b'PLAN\0'+canonical(p.body()),'sha256');self.shared.reserve(p,seal,now);held=self.shared.outstanding(p.owner)
    need(held is not None and held[0]==p,'missing exact shared procurement lock')
    if held[1]=='reserved':
     if now>p.expires:
      if not self.no_native_dispatch(p):continue
      need(self.shared.expire(p,now),'actual independently proved pre-dispatch procurement expiry')
      raw,tag=self.expiry_proof(p,now);self.stock.expire_procurement(self.host,p,raw,tag);q=self.shared.release_permit(p)
      with self.stock.tx():self.stock.db.execute("UPDATE corrected_procurement_request SET state='EXPIRED' WHERE nonce=?",(nonce,))
      out.append(dict(kind='EXPIRED',sourceSha=source,plan=p.body(),common=wire(q.payload,q.tag),projection=None));continue
     if self.host.exact_corrected_stock_reserved(p,now):
      seal=hmac.digest(self.shared.keys['CAPTURE_STOCK'],COMMON+b'PLAN\0'+canonical(p.body()),'sha256');self.shared.start(p,seal,now);held=self.shared.outstanding(p.owner)
     else:
      q=self.shared.recovery_permit(p);out.append(dict(kind='RESERVED',sourceSha=source,plan=p.body(),common=wire(q.payload,q.tag),projection=None));continue
    if r[0]=='COMMITTED' or r[0]=='STARTED' and self.host._evidence(p.owner,now).phase=='CLAIMED':
     receipt=self.stock.recover(self.host,p);seal=self.host.authorize_capture_stock_settlement(receipt);self.shared.settle(receipt,seal);q=self.shared.release_permit(p)
     with self.stock.tx():self.stock.db.execute("UPDATE corrected_procurement_request SET state='SETTLED' WHERE nonce=?",(nonce,))
     out.append(dict(kind='SETTLED',sourceSha=source,plan=p.body(),common=wire(q.payload,q.tag),projection=None));continue
    need(held[1]=='started' and now<=p.expires,'exact current native procurement STARTED')
    q=self.shared.recovery_permit(p);out.append(dict(kind='STARTED',sourceSha=source,plan=p.body(),common=wire(q.payload,q.tag),projection=None))
    if not self.host.exact_corrected_stock_started(p,o):continue
    if r[0]=='PREPARED':self.stock.start(self.host,p);r,o=self.stock._row(p)
    need(r[0]=='STARTED','exact independent procurement stock order')
    if due is None:
     due=max(now+5,p.observed+(40 if o.action in ACTIONS[2:] else 0));need(due<=min(p.expires,r[4]+40),'exact future stock dispatch window')
     with self.stock.tx():self.stock.db.execute("UPDATE corrected_procurement_request SET state='READY',due=? WHERE nonce=? AND due IS NULL",(due,nonce))
    if now>due:continue
    out.append(dict(kind='READY',sourceSha=source,plan=p.body(),common=None,projection=dict(action=o.action,realm=o.before.realm,revision=o.after.revision,priorNonce=o.before.last_nonce,selected=o.selected,beforeCells=[None if x is None else asdict(x) for x in o.before.cells],beforeInventory=stock.inventory_digest(o.before),afterInventory=stock.inventory_digest(o.after),creditsBefore=list(o.before.credits),creditsAfter=list(o.after.credits),stockDigests=[self.stock.units[x] for x in stock.ITEMS],due=due)))
   except (ValueError,KeyError,TypeError,OSError):continue
  return out
 def step(self,now,*,bootstrap=False):
  self._gate(now)
  if not bootstrap:
   paths=sorted(self.events.path.glob('*.receipt'),key=lambda p:p.lstat().st_mtime_ns,reverse=True);need(len(paths)<=50000,'bounded native procurement source')
   for path in paths[:128]:
    try:self._ingest(path,now)
    except (ValueError,OSError,KeyError,TypeError):continue
  rows=[] if bootstrap else self._rows(now);raw=canonical([FRAME,dict(scope=self.pop.scope,boot=self.host.boot,source=self.stock.book.identity,observed=now,expires=now+20,rows=rows)]);doc=canonical(wire(raw,hmac.digest(self.key,raw,'sha256')))
  self.control.current();fd,temp=tempfile.mkstemp(prefix='.procurement-',dir=self.control.path)
  try:
   with os.fdopen(fd,'wb') as f:f.write(doc);f.flush();os.fsync(f.fileno())
   self.control.current();os.replace(temp,self.control.path/'current.procurement');d=os.open(self.control.path,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
   try:os.fsync(d)
   finally:os.close(d)
  finally:
   if os.path.exists(temp):os.unlink(temp)
