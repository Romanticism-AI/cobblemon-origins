"""OFF worker-side exact DROP quote/projection/reserve/STARTED/receipt transport.
No raw client quote, native writes, automatic retries or assumed saved-file custody.
A separate native host must observe/authenticate the owner, freeze and primary file."""
from dataclasses import dataclass
import hmac,json,os,stat
from pathlib import Path
from corrected_owner_fence import Plan,DOMAIN,canonical,need,uid,tick
from corrected_drop_journal import CorrectedDropJournal,parse_plan,parse_receipt
from corrected_drop_book import h
QUOTE='origins/corrected-drop-quote/1'
PROJECTION='origins/corrected-drop-native-projection/1'
@dataclass(frozen=True)
class Signed:
 raw:bytes;tag:bytes
def auth(domain,key,raw):return hmac.digest(key,(domain+'\0').encode('ascii')+raw,'sha256')
def verified(domain,key,raw,tag):
 need(type(raw)is bytes and 1<=len(raw)<=16384 and type(tag)is bytes and len(tag)==32 and hmac.compare_digest(tag,auth(domain,key,raw)),'unverified exact DROP broker wire')
def fields(c):
 s=c.body['source']
 return dict(claim=c.id,terminalSha=s['terminalSha'],sourceSha=c.body['sourceSha'],family=s['family'],species=s['species'],realm=s['realm'],slot=s['slot'],generation=s['generation'],battle=s['battle'],pokemon=s['pokemon'],terminalSession=s['session'],policy=c.body['policy'],bookSha=c.body['bookSha'])
class CorrectedDropTransport:
 def __init__(self,drop,quote_key,projection_key,host,*,explicit=False):
  need(explicit is True and type(drop)is CorrectedDropJournal and host is not None,'explicit independently hosted corrected DROP wire')
  prior={drop.key,drop.roll_key,drop.common._coordinator,*drop.common.keys.values(),*drop.terminal.xp.keys.values(),*drop.terminal.j.keys.values(),drop.terminal.j.deploy_key,*drop.terminal.xp.population.keys.values()}
  need(all(type(k)is bytes and len(k)==32 and any(k) and k not in prior for k in (quote_key,projection_key)) and quote_key!=projection_key,'distinct DROP broker/native projection keys')
  self.drop,self.common,self.qkey,self.pkey,self.host=drop,drop.common,quote_key,projection_key,host
  with self.drop.txn():
   self.drop.db.execute("CREATE TABLE IF NOT EXISTS corrected_drop_transport_meta(id INTEGER PRIMARY KEY CHECK(id=1),quote TEXT NOT NULL,projection TEXT NOT NULL)")
   expected=(h(quote_key),h(projection_key));old=self.drop.db.execute('SELECT quote,projection FROM corrected_drop_transport_meta WHERE id=1').fetchone()
   if old is None:self.drop.db.execute('INSERT INTO corrected_drop_transport_meta VALUES(1,?,?)',expected)
   else:need(old==expected,'changed exact broker key custody')
   self.drop.db.execute("""CREATE TABLE IF NOT EXISTS corrected_drop_transport(nonce TEXT PRIMARY KEY,claim TEXT NOT NULL,owner TEXT NOT NULL,quote BLOB NOT NULL,quote_tag BLOB NOT NULL,projection BLOB,projection_tag BLOB,state TEXT NOT NULL CHECK(state IN ('quoted','projected','reserved','started','committed','expired')))""")
   self.drop.db.execute("CREATE UNIQUE INDEX IF NOT EXISTS corrected_drop_transport_live_claim ON corrected_drop_transport(claim) WHERE state NOT IN ('committed','expired')")
   self.drop.db.execute("CREATE UNIQUE INDEX IF NOT EXISTS corrected_drop_transport_live_owner ON corrected_drop_transport(owner) WHERE state NOT IN ('committed','expired')")
 def _row(self,nonce):
  need(uid(nonce),'exact broker nonce')
  r=self.drop.db.execute('SELECT claim,owner,quote,quote_tag,projection,projection_tag,state FROM corrected_drop_transport WHERE nonce=?',(nonce,)).fetchone()
  need(r is not None,'unknown broker quote');verified(QUOTE,self.qkey,r[2],r[3]);q=json.loads(r[2]);need(canonical(q)==r[2] and q['scope']['nonce']==nonce and q['claim']==r[0] and q['scope']['owner']==r[1],'changed broker quote')
  if r[4] is not None:verified(PROJECTION,self.pkey,r[4],r[5]);self._exact(q,parse_plan(r[4]))
  return r,q
 def _exact(self,q,g):
  b=g.body
  need(b['scope']==q['scope'] and all(b[k]==q[k]for k in fields(self.drop.claim(q['claim'])[0])) and tuple(x['item']for x in b['placements'])==tuple(q['items']),'native DROP projection differs from immutable quote')
 def quote(self,terminal,session,nonce,observed,expires):
  c=self.drop.stage(terminal,observed);need(c.items and self.drop.claim(c.id)[1]=='held','empty or delivered DROP has no native quote')
  need(uid(session) and uid(nonce) and tick(observed) and tick(expires) and observed<expires<=observed+40,'bounded native DROP quote')
  old=self.common.db.execute('SELECT revision,tick FROM owner_head WHERE owner=?',(c.owner,)).fetchone();revision=1 if old is None else old[0]+1
  need(old is None or old[1]<=observed,'old DROP quote clock')
  scope=dict(self.drop.scope,owner=c.owner,session=session,nonce=nonce,revision=revision,observed=observed,expires=expires)
  p=Plan(self.common.stage,self.common.geometry,self.common.packset,self.common.world,self.common.deployment,c.owner,session,nonce,'DROP',revision,observed,expires,h(c.raw));need(p.valid() and self.common.outstanding(c.owner) is None and not self.common.death_held(c.owner),'owner not available for DROP quote')
  need(self.host.independently_current_drop_quote(scope,c)is True and self.host.independently_current_drop_quote(scope,c)is True,'exact authenticated native DROP quote owner required')
  value=dict(schema=QUOTE,scope=scope,**fields(c),items=list(c.items));raw=canonical(value);tag=auth(QUOTE,self.qkey,raw)
  with self.drop.txn():
   row=self.drop.db.execute('SELECT quote,quote_tag,state FROM corrected_drop_transport WHERE nonce=?',(nonce,)).fetchone()
   if row is None:self.drop.db.execute('INSERT INTO corrected_drop_transport(nonce,claim,owner,quote,quote_tag,state) VALUES(?,?,?,?,?,\'quoted\')',(nonce,c.id,c.owner,raw,tag))
   else:need(row==(raw,tag,'quoted'),'changed or consumed exact DROP quote')
  return Signed(raw,tag)
 def project(self,raw,tag,now):
  verified(PROJECTION,self.pkey,raw,tag);g=parse_plan(raw);p=g.owner_plan;r,q=self._row(p.nonce);self._exact(q,g)
  need(r[6] in ('quoted','projected') and p.observed<=tick_checked(now)<=p.expires,'expired or consumed native DROP projection')
  need(self.drop.stage(q['terminalSha'],now).body['sourceSha']==q['sourceSha'],'actual native defeat source changed')
  need(self.host.independently_native_drop_projection(g,q)is True and self.host.independently_native_drop_projection(g,q)is True,'exact capacity and native projection not independently retained')
  with self.drop.txn():
   r2,_=self._row(p.nonce);need(r2==r,'changed concurrent DROP projection')
   if r[6]=='quoted':self.drop.db.execute('UPDATE corrected_drop_transport SET projection=?,projection_tag=?,state=\'projected\' WHERE nonce=?',(raw,tag,p.nonce))
   else:need(r[4:6]==(raw,tag),'different native projection for one quote')
  return p
 def _plan_tag(self,p):return hmac.digest(self.common.keys['DROP'],DOMAIN+b'PLAN\0'+canonical(p.body()),'sha256')
 def reserve(self,nonce,now):
  r,q=self._row(nonce);need(r[4] is not None and r[6] in ('projected','reserved'),'not exact projected DROP owner operation')
  p=parse_plan(r[4]).owner_plan;need(p.observed<=tick_checked(now)<=p.expires,'expired exact DROP reservation')
  current=self.common.outstanding(p.owner)
  if current is None:permit=self.common.reserve(p,self._plan_tag(p),now)
  else:need(current==(p,'reserved',None),'different outstanding owner operation');permit=self.common.recovery_permit(p)
  # Crash between common reservation and lane insertion never permits another owner operation.
  row=self.drop.db.execute('SELECT plan,phase FROM corrected_drop_attempt_v1 WHERE nonce=?',(nonce,)).fetchone()
  if row is None:self.drop.reserve(r[4])
  else:need(row==(r[4],'reserved'),'changed exact DROP lane reservation')
  with self.drop.txn():
   rr,_=self._row(nonce);need(rr[4:6]==r[4:6] and rr[6] in ('projected','reserved'),'changed exact broker reservation')
   self.drop.db.execute('UPDATE corrected_drop_transport SET state=\'reserved\' WHERE nonce=?',(nonce,))
  return permit
 def start(self,nonce,now):
  r,_=self._row(nonce);need(r[4] is not None and r[6] in ('reserved','started'),'not exact reserved DROP operation')
  p=parse_plan(r[4]).owner_plan;need(p.observed<=tick_checked(now)<=p.expires,'expired native DROP start')
  current=self.common.outstanding(p.owner);need(current is not None and current[0]==p,'exact common native DROP authorization missing')
  if current[1]=='reserved':
   need(r[6]=='reserved','cannot recreate native STARTED');permit=self.common.start(p,self._plan_tag(p),now)
  else:raise ValueError('already STARTED DROP cannot be restarted; independently reconcile receipt/hold')
  with self.drop.txn():self.drop.db.execute('UPDATE corrected_drop_transport SET state=\'started\' WHERE nonce=?',(nonce,))
  return permit
 def commit(self,receipt,tag):
  parsed=parse_receipt(receipt,tag,self.drop.key);g=parsed.plan;p=g.owner_plan;r,_=self._row(p.nonce)
  need(r[4]==g.raw and r[6] in ('started','committed'),'wrong verified DROP native receipt for broker attempt')
  settled=self.drop.commit_native(receipt,tag)
  seal=hmac.digest(self.common.keys['DROP'],DOMAIN+b'SETTLE\0'+canonical(settled.body()),'sha256')
  self.common.settle(settled,seal)
  release=self.common.release_permit(p);need(release is not None and self.drop.settled_receipt(p.nonce) is not None,'native release readback missing')
  with self.drop.txn():self.drop.db.execute('UPDATE corrected_drop_transport SET state=\'committed\' WHERE nonce=?',(p.nonce,))
  return release
 def expire(self,nonce,now):
  r,q=self._row(nonce);need(tick(now) and now>q['scope']['expires'] and r[6] in ('quoted','projected','reserved','expired'),'only unstarted exact DROP request may expire')
  if r[6]=='expired':return True
  if r[4] is not None:
   p=parse_plan(r[4]).owner_plan;current=self.common.outstanding(p.owner)
   if current is not None:
    need(current==(p,'reserved',None) and self.common.expire(p,now),'native DROP may already have dispatched')
   else:need(self.common.db.execute('SELECT state FROM owner_operation WHERE nonce=?',(p.nonce,)).fetchone() in (None,('expired',)),'native DROP is not definitely unstarted')
   row=self.drop.db.execute('SELECT plan,phase FROM corrected_drop_attempt_v1 WHERE nonce=?',(nonce,)).fetchone()
   if row is not None:
    need(row[0]==r[4] and row[1] in ('reserved','expired'),'DROP may already be paid')
    if row[1]=='reserved':self.drop.expire_unstarted(r[4])
  with self.drop.txn():self.drop.db.execute('UPDATE corrected_drop_transport SET state=\'expired\' WHERE nonce=?',(nonce,))
  return True
def tick_checked(v):need(tick(v),'invalid exact DROP broker clock');return v

SPOOL="origins/corrected-drop-proof-spool/1"
def read_native_spool(root,kind,nonce):
    need(isinstance(root,Path) and root.is_absolute() and root.resolve()==root and kind in ("projection","receipt") and uid(nonce),"exact native DROP spool path")
    directory=os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:
        base=os.fstat(directory);need(stat.S_ISDIR(base.st_mode) and stat.S_IMODE(base.st_mode)==0o700,"private DROP spool directory")
        path=h((SPOOL+"/"+kind+"/"+nonce).encode("ascii"))+".wire"
        f=os.open(path,os.O_RDONLY|os.O_NOFOLLOW,dir_fd=directory)
        try:
            st=os.fstat(f);need(stat.S_ISREG(st.st_mode) and stat.S_IMODE(st.st_mode)==0o600 and st.st_nlink==1 and 1<=st.st_size<=34000,"bounded private native DROP spool file")
            raw=b""
            while len(raw)<st.st_size:
                chunk=os.read(f,st.st_size-len(raw));need(bool(chunk),"short native DROP spool file");raw+=chunk
            need(not os.read(f,1),"native DROP spool grew")
            after=os.fstat(f);named=os.stat(path,dir_fd=directory,follow_symlinks=False);current=os.stat(root,follow_symlinks=False)
            signature=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns,x.st_mode,x.st_nlink)
            need(signature(st)==signature(after)==signature(named) and (current.st_dev,current.st_ino,current.st_mode)==(base.st_dev,base.st_ino,base.st_mode),"native DROP spool replaced")
        finally:os.close(f)
    finally:os.close(directory)
    try:
        d=json.loads(raw);need(type(d)is dict and set(d)=={"schema","kind","nonce","raw","tag"} and canonical(d)==raw and (d["schema"],d["kind"],d["nonce"])==(SPOOL,kind,nonce),"wrong canonical native DROP spool envelope")
        payload=bytes.fromhex(d["raw"]);tag=bytes.fromhex(d["tag"]);need(payload.hex()==d["raw"] and tag.hex()==d["tag"] and 1<=len(payload)<=16384 and len(tag)==32,"exact native DROP wire encoding")
        return Signed(payload,tag)
    except (TypeError,ValueError) as e:raise ValueError("invalid exact native DROP spool envelope")from e

def consume_projection(transport,root,nonce,now):
    need(type(transport)is CorrectedDropTransport,"exact native DROP worker")
    v=read_native_spool(root,"projection",nonce);p=transport.project(v.raw,v.tag,now);need(p.nonce==nonce,"wrong projection spool nonce");return p

def consume_receipt(transport,root,nonce):
    need(type(transport)is CorrectedDropTransport,"exact native DROP worker")
    v=read_native_spool(root,"receipt",nonce);r=parse_receipt(v.raw,v.tag,transport.drop.key);need(r.plan.owner_plan.nonce==nonce,"wrong receipt spool nonce");return transport.commit(v.raw,v.tag)
