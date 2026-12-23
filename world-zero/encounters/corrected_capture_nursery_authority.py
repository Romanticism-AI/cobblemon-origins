"""Private independently reviewed nursery install/marker journal for selected
Woodland stock. Actual native loaded-state readback only; no player grant or
world-save persistence claim. All source installation intents durable before
the native writer attempts the protected cells and one marker."""
import os,stat,json,hmac,tempfile
from pathlib import Path
from native_stage33_scheduler import canonical,digest,signed,need,hexid,hashid,ticks
from corrected_capture_population import CorrectedCapturePopulation
from capture_ball_economy_review import SURVEY,SURVEY_SHA
POLICY='ORIGINS-CORRECTED-NURSERY-INSTALL-POLICY-V1'
FRAME='ORIGINS-CORRECTED-NURSERY-INSTALL-CONTROL-V1'
OBSERVED='ORIGINS-CORRECTED-NURSERY-ACTUAL-INSTALLED-V1'
REBOUND='ORIGINS-CORRECTED-NURSERY-ACTUAL-REBOUND-V1'
INITIAL_REVIEW='explicit-corrected-nursery-install-marker-no-reward'
REBIND_REVIEW='explicit-corrected-nursery-rebind-existing-marker-no-mutation'
FAILED='ORIGINS-CORRECTED-NURSERY-ACTUAL-HELD-V1'
FILE='ORIGINS-CORRECTED-NURSERY-NATIVE-FILE-V1'
LAYOUT='1631f0a748fbc5850a34d10c00852b57184d55f5f925593d4336e0ec0f9bb16c'
def no_pending_capture(pop):
 db=pop.stock.db;shared=pop.stock.shared
 return not shared.db.execute("SELECT 1 FROM owner_operation WHERE lane='CAPTURE_STOCK' AND state IN ('reserved','started','quarantined')").fetchone() and not db.execute("SELECT 1 FROM orders WHERE phase NOT IN ('COMMITTED','EXPIRED')").fetchone() and (not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='corrected_miss_return'").fetchone() or not db.execute("SELECT 1 FROM corrected_miss_return WHERE phase!='COMMITTED'").fetchone()) and (not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='corrected_procurement_request'").fetchone() or not db.execute("SELECT 1 FROM corrected_procurement_request WHERE state NOT IN ('OBSERVED','IGNORED','SETTLED','EXPIRED')").fetchone()) and not pop.j.db.execute("SELECT 1 FROM corrected_capture_generation WHERE state!='retired'").fetchone() and (not pop.j.db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='corrected_capture_custody_clear'").fetchone() or not pop.j.db.execute("SELECT 1 FROM corrected_capture_custody_clear WHERE state!='cleared'").fetchone())
class Authority:
 def __init__(self,pop,approval,tag,approval_key,frame_key,native_key,boot,runtime,now,*,saved_root=None,explicit=False):
  need(explicit is True and type(pop)is CorrectedCapturePopulation and hashid(runtime),'explicit selected exact nursery installation')
  independent=[approval_key,frame_key,native_key,*pop.keys.values(),*pop.j.keys.values(),pop.j.deploy_key,pop.physical._key,*pop.stock.keys.values(),*pop.stock.shared.keys.values(),pop.stock.shared._coordinator]
  need(all(type(x)is bytes and len(x)==32 and any(x) for x in independent) and len(set(independent[:3]))==3 and set(independent[:3]).isdisjoint(independent[3:]),'independent actual nursery install keys')
  a=signed(approval,tag,approval_key,POLICY);book=pop.stock.book
  base={'scope','boot','runtime','source','layout','frameKey','nativeKey','sites','issued','expires','review'}
  rebinding=a.get('review')==REBIND_REVIEW
  need(set(a)==(base|({'priorApproval','priorBoot'} if rebinding else set())) and a['scope']==pop.scope and a['boot']==hexid(boot) and a['runtime']==runtime and a['source']==book.identity and a['layout']==LAYOUT and a['frameKey']==digest(frame_key) and a['nativeKey']==digest(native_key) and a['review'] in (INITIAL_REVIEW,REBIND_REVIEW) and ticks(a['issued'])<=now<ticks(a['expires']),'exact independent nursery install approval')
  if rebinding:need(hashid(a['priorApproval']) and hexid(a['priorBoot'])!=a['boot'],'exact independently authorized previous nursery boot')
  roster=a['sites'];need(type(roster)is dict and set(roster)==set(book.nodes) and len(roster)==15,'exact 15 nursery site intents')
  ids=set()
  for site,row in roster.items():
   need(set(row)=={'marker','intent'} and hexid(row['marker']) not in ids and hashid(row['intent']) not in ids and row['marker'] not in (a['boot'],a['scope']['world'],a['scope']['deployment']),'exact distinct nursery marker and install intent');ids.update(row.values())
  raw=SURVEY.read_bytes();need(digest(raw)==SURVEY_SHA,'exact native nursery source survey')
  self.survey={x['id']:x for realm in json.loads(raw)['realms'].values() for x in realm['nodes']}
  need(set(self.survey)==set(roster),'exact native nursery survey roster')
  self.pop,self.j,self.a,self.key,self.native=pop,pop.j,a,frame_key,native_key
  self.approval=(approval,tag,digest(approval_key))
  self.j.db.executescript("""CREATE TABLE IF NOT EXISTS corrected_nursery_policy(id INTEGER PRIMARY KEY CHECK(id=1),raw BLOB NOT NULL,mac TEXT NOT NULL,pin TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS corrected_nursery_install(site TEXT PRIMARY KEY,marker TEXT UNIQUE NOT NULL,intent TEXT UNIQUE NOT NULL,state TEXT NOT NULL,raw BLOB,mac TEXT);
CREATE TABLE IF NOT EXISTS corrected_nursery_policy_history(sha TEXT PRIMARY KEY,raw BLOB NOT NULL,mac TEXT NOT NULL,pin TEXT NOT NULL,next TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS corrected_nursery_install_history(policy TEXT NOT NULL,site TEXT NOT NULL,marker TEXT NOT NULL,intent TEXT NOT NULL,state TEXT NOT NULL,raw BLOB,mac TEXT,saved BLOB,PRIMARY KEY(policy,site));
CREATE TABLE IF NOT EXISTS corrected_nursery_rebind(site TEXT PRIMARY KEY,saved BLOB NOT NULL,saved_sha TEXT NOT NULL,predecessor TEXT NOT NULL);""")
  previous=self.j.db.execute('SELECT raw,mac,pin FROM corrected_nursery_policy WHERE id=1').fetchone()
  if previous is None:
   need(not rebinding,'cannot rebind a never-installed nursery')
   with self.j.txn():
    self.j.db.execute('INSERT INTO corrected_nursery_policy VALUES(1,?,?,?)',self.approval)
    for site,r in roster.items():self.j.db.execute("INSERT INTO corrected_nursery_install VALUES(?,?,?,'READY',NULL,NULL)",(site,r['marker'],r['intent']))
    self._gate(now)
  elif previous==self.approval:
   with self.j.txn():self._gate(now)
  else:
   need(rebinding and previous[2]==self.approval[2] and digest(previous[0])==a['priorApproval'] and no_pending_capture(pop),'explicit same signer predecessor and no unresolved capture/stock operation required')
   old=signed(previous[0],previous[1],approval_key,POLICY)
   need(old['scope']==a['scope'] and old['source']==a['source'] and old['layout']==a['layout'] and old['sites']==a['sites'] and old['boot']==a['priorBoot'] and old['frameKey']==a['frameKey'] and old['nativeKey']==a['nativeKey'] and old['review'] in (INITIAL_REVIEW,REBIND_REVIEW),'exact same previously retained nursery marker roster and native key lineage')
   rows=self.j.db.execute('SELECT site,marker,intent,state,raw,mac FROM corrected_nursery_install ORDER BY site').fetchall()
   need(len(rows)==15 and all(state in ('READY','INSTALLED') and (marker,intent)==(roster[site]['marker'],roster[site]['intent']) for site,marker,intent,state,_,_ in rows),'held or unresolved prior nursery install cannot rebind')
   old_saved={site:raw for site,raw in self.j.db.execute('SELECT site,saved FROM corrected_nursery_rebind')}
   for site,_,_,state,raw,tag in rows:
    if state=='READY':need(raw is None and tag is None,'prior untouched nursery state')
    else:
     d,v=self._source_for(old,raw,tag,now);need(d in (OBSERVED,REBOUND) and v['site']==site and (d!=REBOUND or site in old_saved and v['savedProofSha']==digest(old_saved[site])),'exact retained prior native nursery result')
   from corrected_capture_nursery_saved import scan
   saved=scan(saved_root,book,self.survey,roster,{r[0]:r[3] for r in rows})
   with self.j.txn():
    need(no_pending_capture(pop) and self.j.db.execute('SELECT raw,mac,pin FROM corrected_nursery_policy WHERE id=1').fetchone()==previous and self.j.db.execute('SELECT site,marker,intent,state,raw,mac FROM corrected_nursery_install ORDER BY site').fetchall()==rows,'changed predecessor during actual saved nursery scan')
    self.j.db.execute('INSERT INTO corrected_nursery_policy_history VALUES(?,?,?,?,?)',(a['priorApproval'],*previous,digest(approval)))
    for site,marker,intent,state,raw,tag in rows:
     self.j.db.execute('INSERT INTO corrected_nursery_install_history VALUES(?,?,?,?,?,?,?,?)',(a['priorApproval'],site,marker,intent,state,raw,tag,old_saved.get(site)))
    self.j.db.execute('DELETE FROM corrected_nursery_rebind')
    for site,marker,intent,state,raw,tag in rows:
     if state=='INSTALLED':
      self.j.db.execute('INSERT INTO corrected_nursery_rebind VALUES(?,?,?,?)',(site,saved[site],digest(saved[site]),digest(raw)));self.j.db.execute("UPDATE corrected_nursery_install SET state='REBIND',raw=NULL,mac=NULL WHERE site=?",(site,))
    self.j.db.execute('UPDATE corrected_nursery_policy SET raw=?,mac=?,pin=? WHERE id=1',self.approval);self._gate(now)
 def _gate(self,now):
  self.pop._gate(now);need(self.a['issued']<=ticks(now)<self.a['expires'] and self.j.db.execute('SELECT raw,mac,pin FROM corrected_nursery_policy WHERE id=1').fetchone()==self.approval,'inactive exact nursery installation authority')
  need({(site,marker,intent) for site,marker,intent in self.j.db.execute('SELECT site,marker,intent FROM corrected_nursery_install')}=={(s,r['marker'],r['intent']) for s,r in self.a['sites'].items()},'damaged nursery install roster')
 def _source_for(self,a,raw,tag,now):
  domain=json.loads(raw)[0];need(domain in (OBSERVED,FAILED,REBOUND),'actual native nursery source domain');v=signed(raw,tag,self.native,domain)
  common={'scope','boot','runtime','source','layout','site','marker','intent','observed'}
  extra=({'target','stance','realm','resource'} if domain in (OBSERVED,REBOUND) else set())|({'savedProofSha'} if domain==REBOUND else set())
  need(set(v)==common|extra and all(v[k]==a[k] for k in ('scope','boot','runtime','source','layout')) and v['site'] in a['sites'] and all(v[k]==a['sites'][v['site']][k] for k in ('marker','intent')) and a['issued']<=ticks(v['observed'])<=now,'wrong exact native nursery install source')
  if domain in (OBSERVED,REBOUND):
   node=self.pop.stock.book.nodes[v['site']];survey=self.survey[v['site']]
   need(v['realm']==node['realm'] and v['resource']==node['resource'] and tuple(v['target'])==tuple(node['target']) and v['stance']==survey['stance'],'wrong exact native nursery physical readback')
  if domain==REBOUND:need(a['review']==REBIND_REVIEW and hashid(v['savedProofSha']),'actual saved-marker rebound proof')
  return domain,v
 def _source(self,raw,tag,now):
  d,v=self._source_for(self.a,raw,tag,now)
  if d==REBOUND:
   row=self.j.db.execute('SELECT saved,saved_sha FROM corrected_nursery_rebind WHERE site=?',(v['site'],)).fetchone();need(row is not None and digest(row[0])==row[1]==v['savedProofSha'],'exact independently retained saved marker readback')
  return d,v
 def accept(self,raw,tag,now):
  with self.j.txn():
   self._gate(now);domain,v=self._source(raw,tag,now);row=self.j.db.execute('SELECT state,raw,mac FROM corrected_nursery_install WHERE site=?',(v['site'],)).fetchone();state='INSTALLED' if domain in (OBSERVED,REBOUND) else 'HELD'
   if row[0]==state:need(row[1:]==(raw,tag),'changed actual nursery result replay');return digest(raw)
   need(row==('REBIND' if domain==REBOUND else 'READY',None,None) and now-v['observed']<=40,'one exact native nursery install or rebind result');self.j.db.execute('UPDATE corrected_nursery_install SET state=?,raw=?,mac=? WHERE site=?',(state,raw,tag,v['site']));return digest(raw)
 def frame(self,now):
  with self.j.txn():
   self._gate(now);rows=[]
   for site,marker,intent,state,raw,tag in self.j.db.execute('SELECT site,marker,intent,state,raw,mac FROM corrected_nursery_install ORDER BY site'):
    proof=None;ticket=None
    if state=='READY':need(raw is None and tag is None,'unstarted nursery has native proof')
    elif state=='REBIND':
     r=self.j.db.execute('SELECT saved,saved_sha FROM corrected_nursery_rebind WHERE site=?',(site,)).fetchone();need(raw is None and tag is None and r is not None and digest(r[0])==r[1],'exact saved-rebind marker proof');proof=r[1];ticket=json.loads(r[0]).get('ticket')
    else:
     d,v=self._source(raw,tag,now);need(v['site']==site and state==('INSTALLED' if d in (OBSERVED,REBOUND) else 'HELD'),'changed retained native nursery installation');proof=digest(raw)
    extra={}
    if ticket is not None:
     from corrected_capture_nursery_saved import TICKET_RADIUS,geometry
     import math
     pos,_,_=geometry(site,self.pop.stock.book.nodes[site],self.survey[site]);expected=[math.floor(pos[0])//16,math.floor(pos[2])//16]
     need(set(ticket)=={'radius','chunk','proofSha'} and ticket['radius']==TICKET_RADIUS and ticket['chunk']==expected and hashid(ticket['proofSha']),'exact independent saved FULL ticket dependency proof')
     extra=dict(ticketRadius=ticket['radius'],ticketChunk=ticket['chunk'],ticketProofSha=ticket['proofSha'])
    rows.append(dict(site=site,marker=marker,intent=intent,state=state,nativeReadbackSha=proof,**extra))
   body=dict(scope=self.a['scope'],boot=self.a['boot'],runtime=self.a['runtime'],source=self.a['source'],layout=LAYOUT,observed=now,expires=min(now+20,self.a['expires']),rows=rows)
   raw=canonical([FRAME,body]);return raw,hmac.digest(self.key,raw,'sha256').hex()
 def publish(self,root,now):
  need(type(root)is type(Path()) and root.is_absolute() and root==root.resolve(strict=True),'exact private nursery control root');st=root.stat();need(stat.S_IMODE(st.st_mode)==0o700 and st.st_uid==os.getuid(),'private nursery control mode')
  raw,tag=self.frame(now);doc=canonical(dict(raw=raw.hex(),tag=tag));fd,temporary=tempfile.mkstemp(prefix='.nursery-',dir=root)
  try:
   with os.fdopen(fd,'wb') as f:f.write(doc);f.flush();os.fsync(f.fileno())
   need((root.stat().st_dev,root.stat().st_ino)==(st.st_dev,st.st_ino),'changed nursery root')
   os.replace(temporary,root/'current.nursery');d=os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
   try:os.fsync(d)
   finally:os.close(d)
  finally:
   if os.path.exists(temporary):os.unlink(temporary)
 def process(self,root,now):
  from corrected_ordinary_worker import Private
  source=Private(root);paths=sorted(root.glob('*.receipt'));need(len(paths)<=10000,'bounded retained native nursery result roster');current=0
  for p in paths:
   try:
    x=source.wire(p,FILE);raw=bytes.fromhex(x['raw']);need(p.name==digest(raw)+'.receipt','wrong native nursery result filename')
    d=json.loads(raw)[0]
    if d not in (OBSERVED,REBOUND,FAILED):continue
    v=signed(raw,x['tag'],self.native,d)
    if v['boot']!=self.a['boot']:continue
    current+=1;need(current<=100,'bounded current native nursery result roster');self.accept(raw,x['tag'],now)
   except (ValueError,OSError,KeyError,TypeError):continue
