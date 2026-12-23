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
FAILED='ORIGINS-CORRECTED-NURSERY-ACTUAL-HELD-V1'
FILE='ORIGINS-CORRECTED-NURSERY-NATIVE-FILE-V1'
LAYOUT='1631f0a748fbc5850a34d10c00852b57184d55f5f925593d4336e0ec0f9bb16c'
class Authority:
 def __init__(self,pop,approval,tag,approval_key,frame_key,native_key,boot,runtime,now,*,explicit=False):
  need(explicit is True and type(pop)is CorrectedCapturePopulation and hashid(runtime),'explicit selected exact nursery installation')
  independent=[approval_key,frame_key,native_key,*pop.keys.values(),*pop.j.keys.values(),pop.j.deploy_key,pop.physical._key,*pop.stock.keys.values(),*pop.stock.shared.keys.values(),pop.stock.shared._coordinator]
  need(all(type(x)is bytes and len(x)==32 and any(x) for x in independent) and len(set(independent[:3]))==3 and set(independent[:3]).isdisjoint(independent[3:]),'independent actual nursery install keys')
  a=signed(approval,tag,approval_key,POLICY);book=pop.stock.book
  need(set(a)=={'scope','boot','runtime','source','layout','frameKey','nativeKey','sites','issued','expires','review'} and a['scope']==pop.scope and a['boot']==hexid(boot) and a['runtime']==runtime and a['source']==book.identity and a['layout']==LAYOUT and a['frameKey']==digest(frame_key) and a['nativeKey']==digest(native_key) and a['review']=='explicit-corrected-nursery-install-marker-no-reward' and ticks(a['issued'])<=now<ticks(a['expires']),'exact independent nursery install approval')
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
CREATE TABLE IF NOT EXISTS corrected_nursery_install(site TEXT PRIMARY KEY,marker TEXT UNIQUE NOT NULL,intent TEXT UNIQUE NOT NULL,state TEXT NOT NULL,raw BLOB,mac TEXT);""")
  with self.j.txn():
   self.j.db.execute('INSERT OR IGNORE INTO corrected_nursery_policy VALUES(1,?,?,?)',self.approval)
   for site,r in roster.items():self.j.db.execute("INSERT OR IGNORE INTO corrected_nursery_install VALUES(?,?,?,'READY',NULL,NULL)",(site,r['marker'],r['intent']))
   self._gate(now)
 def _gate(self,now):
  self.pop._gate(now);need(self.a['issued']<=ticks(now)<self.a['expires'] and self.j.db.execute('SELECT raw,mac,pin FROM corrected_nursery_policy WHERE id=1').fetchone()==self.approval,'inactive exact nursery installation authority')
  need({(site,marker,intent) for site,marker,intent in self.j.db.execute('SELECT site,marker,intent FROM corrected_nursery_install')}=={(s,r['marker'],r['intent']) for s,r in self.a['sites'].items()},'damaged nursery install roster')
 def _source(self,raw,tag,now):
  domain=json.loads(raw)[0];need(domain in (OBSERVED,FAILED),'actual native nursery source domain');v=signed(raw,tag,self.native,domain)
  common={'scope','boot','runtime','source','layout','site','marker','intent','observed'}
  need(set(v)==(common|({'target','stance','realm','resource'} if domain==OBSERVED else set())) and all(v[k]==self.a[k] for k in ('scope','boot','runtime','source','layout')) and v['site'] in self.a['sites'] and all(v[k]==self.a['sites'][v['site']][k] for k in ('marker','intent')) and self.a['issued']<=ticks(v['observed'])<=now,'wrong exact native nursery install source')
  if domain==OBSERVED:
   node=self.pop.stock.book.nodes[v['site']];survey=self.survey[v['site']]
   need(v['realm']==node['realm'] and v['resource']==node['resource'] and tuple(v['target'])==tuple(node['target']) and v['stance']==survey['stance'],'wrong exact native nursery physical readback')
  return domain,v
 def accept(self,raw,tag,now):
  with self.j.txn():
   self._gate(now);domain,v=self._source(raw,tag,now);row=self.j.db.execute('SELECT state,raw,mac FROM corrected_nursery_install WHERE site=?',(v['site'],)).fetchone();state='INSTALLED' if domain==OBSERVED else 'HELD'
   if row[0]==state:need(row[1:]==(raw,tag),'changed actual nursery result replay');return digest(raw)
   need(row==('READY',None,None) and now-v['observed']<=40,'one exact native nursery install result');self.j.db.execute('UPDATE corrected_nursery_install SET state=?,raw=?,mac=? WHERE site=?',(state,raw,tag,v['site']));return digest(raw)
 def frame(self,now):
  with self.j.txn():
   self._gate(now);rows=[]
   for site,marker,intent,state,raw,tag in self.j.db.execute('SELECT site,marker,intent,state,raw,mac FROM corrected_nursery_install ORDER BY site'):
    if state=='READY':need(raw is None and tag is None,'unstarted nursery has native proof')
    else:
     d,v=self._source(raw,tag,now);need(v['site']==site and state==('INSTALLED' if d==OBSERVED else 'HELD'),'changed retained native nursery installation')
    rows.append(dict(site=site,marker=marker,intent=intent,state=state,nativeReadbackSha=None if raw is None else digest(raw)))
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
  source=Private(root);paths=sorted(root.glob('*.receipt'));need(len(paths)<=100,'bounded native nursery result roster')
  for p in paths:
   try:
    x=source.wire(p,FILE);raw=bytes.fromhex(x['raw']);need(p.name==digest(raw)+'.receipt','wrong native nursery result filename');self.accept(raw,x['tag'],now)
   except (ValueError,OSError,KeyError,TypeError):continue
