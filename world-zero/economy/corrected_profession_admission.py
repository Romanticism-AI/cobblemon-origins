"""Independent actual marker admission/one-attempt worker and service edges.
Seats are explicitly supplied, signed with existing approved resource-marker
key; no UUID generation, inferred geometry, or implicit marker authority.
"""
from corrected_profession_worker import Spool
from corrected_owner_fence import canonical,need,uid,sh,Plan
from dataclasses import asdict
from corrected_resource_marker_journal import Seat,NATIVE,Journal,seal
from hmac import digest,compare_digest
from hashlib import sha256
from pathlib import Path
import os,sqlite3,json,stat,re,tempfile
DOMAIN='origins/corrected-profession-admission-frame/1'
EVENT='origins/corrected-profession-marker-event/1'
def h(raw):return sha256(raw).hexdigest()
class NativeEventHost:
 def __init__(self,seat,phase,doc):self.seat=seat;self.phase=phase;self.doc=doc
 def corrected_marker_activation_and_shape(self,s):return s==self.seat and self.phase=='ABSENT'
 def exact_marker_absent(self,s):return s==self.seat and self.phase=='ABSENT'
 def exact_marker_live(self,s):return s==self.seat and self.phase=='SAVED'
 def exact_marker_saved_entity(self,s,file,entity):return s==self.seat and self.phase=='SAVED' and self.doc.get('entityFileSha')==file and self.doc.get('entitySha')==entity
class MarkerAdmission:
 def __init__(self,path,spool,runtime,approved,frame_key,event_key,*,create=False):
  need(type(spool)is Spool and spool.worker.live is not None and sh(runtime),'actual live profession marker worker required')
  a=spool.worker.adapters;w=spool.worker
  need(a.food is not None and a.commercial is not None and a.recurring is not None and a.kit is not None and a.workshop is not None,'complete independently wired starter, FOOD, Frostiron and recurring service sources')
  journals={'STARTER':a.harvest.marker_journal,'FOOD':a.food.marker_journal,'FROSTIRON_SAMPLE':a.commercial.j.qualification.marker_journal,'FROSTIRON_COMMERCIAL':a.commercial.j.qualification.marker_journal}
  need(all(type(j)is Journal and j.scope[:3]==(w.shared.world,w.shared.deployment,runtime) for j in journals.values()) and len({j.key for j in journals.values()})==1 and len({j.native for j in journals.values()})==1,'exact unified marker seat/save key and world scope')
  key=next(iter(journals.values())).key;native=next(iter(journals.values())).native
  offline={j.offline_review_key for j in journals.values()}
  need(len(offline)==1,'one independently reviewed offline marker provenance policy')
  review=next(iter(offline));need(review is None or review not in (frame_key,event_key,key,native,w.request_key,w.ack_key,w.shared._coordinator,*w.shared.keys.values()),'independent OFF review key distinct from native/worker lanes')
  need(all(type(k)is bytes and len(k)==32 and any(k) for k in (frame_key,event_key)) and len({frame_key,event_key,key,native,w.request_key,w.ack_key,*w.shared.keys.values(),w.shared._coordinator})==len(w.shared.keys)+7,'distinct explicit marker control and native event keys')
  exact={}
  for s,t in approved:
   need(type(s)is Seat and s.kind in journals and type(t)is bytes and len(t)==32,'exact signed explicitly authorized marker seat')
   j=journals[s.kind];j.exact(s,t);k=(s.kind,s.site);need(k not in exact,'duplicate marker seat');exact[k]=(s,t,j)
  expected={(kind,site) for kind,j in journals.items() for site in j.book.books[kind].sites}
  need(set(exact)==expected and len(expected)==22 and len({v for s,t,j in exact.values() for v in (s.marker,s.nonce)}|{w.shared.world,w.shared.deployment,w.live.boot})==47,'all exact 22 distinct approved marker seats required')
  self.spool=spool;self.runtime=runtime;self.approved=exact;self.frame_key=frame_key;self.event_key=event_key;self.boot=w.live.boot;self.scope=dict(w.scope,runtime=runtime)
  identity=canonical(dict(scope=self.scope,boot=self.boot,roster=[s.fields() for s,t,j in sorted(exact.values(),key=lambda x:(x[0].kind,x[0].site))],frame=h(frame_key),event=h(event_key)))
  path=Path(path).absolute();need(not path.is_symlink(),'private exact marker event journal')
  if create:fd=os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
  need(path.is_file() and path.stat().st_nlink==1 and path.stat().st_mode&0o077==0,'private marker event database')
  self.db=sqlite3.connect(path.as_uri()+'?mode=rw',uri=True,isolation_level=None,timeout=5);self.db.execute('PRAGMA synchronous=EXTRA')
  if create:self.db.execute('CREATE TABLE meta(identity BLOB)');self.db.execute('INSERT INTO meta VALUES(?)',(identity,));self.db.execute('CREATE TABLE events(hash PRIMARY KEY,kind TEXT,site TEXT,phase TEXT,raw BLOB,tag BLOB,accepted INTEGER)')
  need(self.db.execute('SELECT identity FROM meta').fetchall()==[(identity,)],'no silent marker authority boot/scope/roster/key repin')
 def close(self):self.db.close()
 def _row(self,s,t,j):
  raw=j.db.execute('SELECT seat FROM marker WHERE site=?',(s.kind+':'+s.site,)).fetchone()
  return None if raw is None else j.row(s,t)
 def ingest(self,raw,tag,tick):
  need(type(raw)is bytes and 1<=len(raw)<=20000 and type(tag)is bytes and len(tag)==32 and compare_digest(tag,digest(self.event_key,raw,'sha256')),'exact actual signed native marker event')
  x=json.loads(raw);need(type(x)is list and len(x)==2 and x[0]==EVENT and canonical(x)==raw,'exact canonical native marker event');d=x[1]
  need(set(d)=={'scope','boot','phase','seat','seatTag','observed','proof','proofTag'} and d['scope']==self.scope and d['boot']==self.boot and type(d['observed'])is int and 0<=d['observed']<=tick,'exact current marker event scope/boot/clock')
  sd=dict(d['seat']);sd.pop('schema');s=Seat(**sd);seat,t,j=self.approved[(s.kind,s.site)];need(s==seat and s.fields()==d['seat'] and t.hex()==d['seatTag'],'exact independently authorized seat')
  phase=d['phase'];need(phase in ('ABSENT','SAVED','QUARANTINE'),'unknown marker event')
  ident=h(raw);prior=self.db.execute('SELECT raw,tag,accepted FROM events WHERE hash=?',(ident,)).fetchone()
  if prior is not None:
   need(prior[:2]==(raw,tag),'changed marker event');
   if prior[2]==1:return 'accepted'
  else:self.db.execute('INSERT INTO events VALUES(?,?,?,?,?,?,0)',(ident,s.kind,s.site,phase,raw,tag))
  current=self._row(s,t,j)
  if phase=='ABSENT':
   need(d['proof'] is None and d['proofTag'] is None and s.issued<=d['observed']<=s.expires and tick<=s.expires,'exact current native marker absence')
   host=NativeEventHost(s,phase,{})
   if current is None:j.prepare(host,s,t);current=j.row(s,t)
   if current[2]=='PREPARED':j.claim(host,s,t,d['observed'])
   else:need(current[2]=='STARTED' and current[3]==d['observed'],'already used or foreign marker attempt')
  elif phase=='QUARANTINE':
   need(d['proof'] is None and d['proofTag'] is None and current is not None and current[2] in ('STARTED','OBSERVED','QUARANTINED'),'actual existing marker attempt required');j.quarantine(s,t)
  else:
   need(current is not None and self.db.execute("SELECT 1 FROM events WHERE kind=? AND site=? AND phase='ABSENT' AND accepted=1",(s.kind,s.site)).fetchone() and type(d['proof'])is str and type(d['proofTag'])is str,'actual claimed native marker required')
   proof=bytes.fromhex(d['proof']);ptag=bytes.fromhex(d['proofTag']);obj=json.loads(proof);need(obj.get('inserted')==d['observed'] and type(obj.get('inserted'))is int and compare_digest(ptag,digest(j.native,(NATIVE+'\0').encode()+proof,'sha256')),'exact actual independently signed saved-marker proof')
   host=NativeEventHost(s,phase,obj)
   if current[2]=='STARTED':j.observe(host,s,t,d['observed'])
   if j.row(s,t)[2]=='DURABLE':need(j.durable(s,t)==h(proof),'changed durable marker proof')
   else:j.recover(host,s,t,proof,ptag)
  self.db.execute('UPDATE events SET accepted=1 WHERE hash=?',(ident,));return 'accepted'
 def drain(self,tick,limit=24):
  self.spool.exact();out=[]
  paths=sorted(p for p in self.spool.root.glob('*.marker-event') if not (self.spool.root/(p.stem+'.marker-ack')).exists());need(len(paths)<=128,'bounded marker event spool')
  for p in paths[:limit]:
   if not re.fullmatch('[0-9a-f]{64}\\.marker-event',p.name):continue
   try:
    env=self.spool._read(p.name);x=json.loads(env);need(set(x)=={'raw','tag'} and canonical(x)==env,'canonical marker event envelope');raw=bytes.fromhex(x['raw']);tag=bytes.fromhex(x['tag']);need(h(raw)==p.stem,'exact marker event filename');self.ingest(raw,tag,tick);self.spool._write(p.stem+'.marker-ack',canonical(dict(event=p.stem,phase='accepted')));out.append((p.stem,'accepted'))
   except (OSError,ValueError,KeyError,TypeError) as denied:out.append((p.stem,'held',str(denied)))
  return tuple(out)
 def frame(self,sequence,tick,owners):
  need(type(sequence)is int and sequence>0 and type(tick)is int and 0<=tick<2**63-80 and len(owners)<=64 and len(set(owners))==len(owners) and all(map(uid,owners)),'exact current marker control clock/roster')
  rows=[]
  for s,t,j in sorted(self.approved.values(),key=lambda x:(x[0].kind,x[0].site)):
   current=self._row(s,t,j);phase='AUTHORIZED' if current is None or current[2]=='PREPARED' else current[2];started=None;proof=None
   if phase=='DURABLE':proof=j.durable(s,t)
   if phase=='STARTED':
    started=current[3]
    if not self.db.execute("SELECT 1 FROM events WHERE kind=? AND site=? AND phase='ABSENT' AND accepted=1",(s.kind,s.site)).fetchone():phase='HELD';started=None
   if phase in ('OBSERVED','QUARANTINED'):phase='HELD'
   if phase in ('AUTHORIZED','STARTED') and tick>s.expires:phase='HELD';started=None
   rows.append(dict(seat=s.fields(),tag=t.hex(),phase=phase,started=started,proof=proof))
  actors=[];harvest=self.spool.worker.adapters.harvest
  for owner in sorted(owners):
   edges=harvest._edges(owner);first=None if not edges else list(edges[0][0]);latest=None if not edges else list(edges[-1][0])
   workshop=self.spool.worker.adapters.workshop.j;current=workshop.current(owner)
   head=None
   if current is not None:
    rev,nonce,progress=current;receipt=None
    if rev:
     row=workshop.db.execute('SELECT scope FROM orders WHERE nonce=?',(nonce,)).fetchone();need(row is not None,'actual current Workshop owner frontier');d=json.loads(row[0]);d.pop('schema');p=Plan(**d);v=workshop.durable(p);release=workshop.shared.release_permit(p);need(release is not None and release.payload==canonical(dict(plan=p.body(),phase='SETTLED',tick=v.settled_tick,receipt=v.receipt)),'exact current Workshop shared receipt');receipt=v.receipt
    head=dict(revision=rev,prior=nonce,progress=asdict(progress),receipt=receipt)
   actors.append(dict(owner=owner,first=first,latest=latest,workshop=head))
  b=dict(scope=self.scope,boot=self.boot,sequence=sequence,observed=tick,expires=tick+20,markers=rows,owners=actors)
  raw=canonical([DOMAIN,b]);return raw,digest(self.frame_key,raw,'sha256')
 def publish(self,tick,owners):
  self.spool.exact();p=self.spool.root/'profession-admission.cache';sequence=1
  if p.exists() or p.is_symlink():
   prior=self.spool._read(p.name);need(compare_digest(prior[:32],digest(self.frame_key,prior[32:],'sha256')),'changed existing marker-control HMAC');x=json.loads(prior[32:]);m=x[1];need(canonical(x)==prior[32:] and x[0]==DOMAIN and m['scope']==self.scope and m['boot']==self.boot and m['observed']<=tick and type(m['sequence'])is int and m['sequence']<2**63-1,'exact monotonic marker-control scope');sequence=m['sequence']+1
  raw,tag=self.frame(sequence,tick,owners);fd,tmp=tempfile.mkstemp(prefix='.profession-admission-',dir=self.spool.root)
  try:
   with os.fdopen(fd,'wb') as out:out.write(tag+raw);out.flush();os.fsync(out.fileno())
   self.spool.exact();os.replace(tmp,p);df=os.open(self.spool.root,os.O_DIRECTORY|os.O_NOFOLLOW)
   try:os.fsync(df)
   finally:os.close(df)
  finally:
   if os.path.exists(tmp):os.unlink(tmp)
  return sequence,len(raw)
