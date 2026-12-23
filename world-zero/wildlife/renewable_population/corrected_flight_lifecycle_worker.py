"""Private flight lifecycle spool and immutable signed control frames, OFF.
Native thread must only enqueue; file/SQLite work runs on private worker.
"""
from pathlib import Path
import json,os,re,stat
from native_stage33_scheduler import canonical,digest,signed,need,hashid,ticks,hexid
from selected_ordinary_terminal_ingress import TerminalFileWorker
from corrected_flight_lifecycle_journal import Journal,MODE,POLICY,SLOT,PREPARED,INSERT,BOUND,DUE,ARM,END,REMOVE,FLUSH,START,wire,validkey
FILE='ORIGINS-CORRECTED-FLIGHT-LIFECYCLE-FILE-V1';FRAME='ORIGINS-CORRECTED-FLIGHT-CONTROL-FRAME-V1'
DOMAIN_KEYS={PREPARED:'prepared',BOUND:'bound',ARM:'arm',END:'terminal',FLUSH:'flush'}
class FlightFileWorker(TerminalFileWorker):
 def __init__(self,journal,root,runtime_sha,boot,frame_key,*,explicit=False):
  need(explicit is True and type(journal)is Journal and type(root)is type(Path()) and root==root.resolve(strict=True) and hashid(runtime_sha) and hexid(boot) not in (journal.j.scope['world'],journal.j.scope['deployment']) and validkey(frame_key),'exact isolated flight private worker')
  all_keys=[frame_key,journal.key,*journal.keys.values(),journal.p._key,journal.j.deploy_key,*journal.j.keys.values()]
  need(len(set(all_keys))==len(all_keys) and digest(frame_key) not in (journal.approval[2],journal.p.approval[2]),'independent flight control frame key')
  st=root.stat();need(stat.S_ISDIR(st.st_mode) and stat.S_IMODE(st.st_mode)==0o700 and st.st_uid==os.getuid(),'private native flight spool')
  self.journal,self.root,self.runtime,self.boot,self.frame_key=journal,root,runtime_sha,boot,frame_key;self.identity=(st.st_dev,st.st_ino,st.st_uid)
 def _read(self,path):
  self._current();need(path.parent==self.root,'exact private flight source path')
  fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
  try:
   a=os.fstat(fd);need(stat.S_ISREG(a.st_mode) and stat.S_IMODE(a.st_mode)==0o600 and a.st_nlink==1 and a.st_uid==self.identity[2] and 0<a.st_size<=32768,'unsafe native flight spool data')
   with os.fdopen(os.dup(fd),'rb') as f:raw=f.read(32769)
   b=os.fstat(fd);c=path.lstat();pin=lambda v:(v.st_dev,v.st_ino,v.st_size,v.st_mtime_ns)
   need(pin(a)==pin(b)==pin(c) and len(raw)==a.st_size,'changed exact native flight source');self._current();return raw
  finally:os.close(fd)
 def process(self,path,now):
  data=self._read(path);parts=data.split(b'\n',5);need(len(parts)==6 and parts[0]==FILE.encode() and parts[1].decode()==self.runtime,'wrong flight spool header/runtime')
  d=parts[2].decode();tag=parts[3].decode();raw=parts[5];need(d in DOMAIN_KEYS and parts[4]==str(len(raw)).encode() and path.name==digest(('origins-flight-source/'+digest(raw)).encode())+'.receipt','invalid immutable flight source')
  v=signed(raw,tag,self.journal.keys[DOMAIN_KEYS[d]],d);j=self.journal;current=j.inspect(now);source=digest(raw)
  if d==PREPARED:
   if current is None or current['phase']=='RETIRED' and current['generation']<v['generation']:j.reserve(raw,tag,now)
   else:need(current['preparedSha']==source,'foreign prepared flight replay')
  elif d==BOUND:
   if current and current['phase']=='RESERVED':j.bind(raw,tag,now)
   else:need(current and current['boundSha']==source,'foreign bound flight replay')
   current=j.inspect(now)
   if current['phase']=='BOUND' and not current['removeSha']:j.schedule(now,now+6)
  elif d==ARM:
   if current and current['phase']=='SCHEDULED':j.arm(raw,tag,now)
   else:need(current and current['armSha']==source,'foreign native arm replay')
  elif d==END:
   if current and current['phase']=='MOVING':j.terminal(raw,tag,now)
   else:need(current and current['endSha']==source,'foreign native terminal replay')
  else: # actual flush is retained; only independent saved-absence scanner can retire
   need(current and current['removeSha']==v['removeSha'] and current['generation']==v['generation'] and current['entity']==v['entity'] and current['pokemon']==v['pokemon'] and v['boot']==self.boot,'foreign native flush')
  return source
 def _permit(self,d,q,expected):
  raw,tag=wire(d,q,self.journal.key);need(digest(raw)==expected,'changed reconstructed immutable native permit')
  return dict(raw=raw.hex(),tag=tag)
 def frame(self,now):
  j=self.journal
  with j.j.txn():
   j._gate(now);v=j._latest();next_generation=j._head()+1 if v is None or v['phase']=='RETIRED' else None
   doc=dict(scope=j.j.scope,mode=MODE,policy=POLICY,slot=SLOT,runtimeSha=self.runtime,boot=self.boot,observed=ticks(now),expires=min(now+20,j.a['expires']-1,j.p.a['expires']-1,j.j.a['expires']-1),nextGeneration=next_generation,generation=None,phase=None,preparedSha=None,boundSha=None,dueSha=None,armSha=None,endSha=None,insert=None,due=None,removal=None)
   if v is not None:
    doc.update({k:v[k] for k in ('generation','phase','preparedSha','boundSha','dueSha','armSha','endSha')})
    base=j._common(v)
    if v['phase']=='RESERVED' and not v['removeSha'] and now<=v['insertExpires']:
     doc['insert']=self._permit(INSERT,dict(**base,preparedSha=v['preparedSha'],issued=v['insertExpires']-20,expires=v['insertExpires'],insertOnce=True),v['insertSha'])
    if v['phase']=='SCHEDULED' and not v['removeSha'] and now<=v['due']:
     doc['due']=self._permit(DUE,dict(**base,boundSha=v['boundSha'],corridor=j.policy['corridorCorpus'],issued=v['dueIssued'],due=v['due'],validThrough=v['validThrough'],positionMilli=START,oneUse=True),v['dueSha'])
    if v['phase']!='RETIRED' and v['removeSha'] and now<=v['removeExpires']:
     doc['removal']=self._permit(REMOVE,dict(**base,boundSha=v['boundSha'],dueSha=v['dueSha'],armSha=v['armSha'],endSha=v['endSha'],reason=v['removeReason'],issued=v['removeExpires']-20,expires=v['removeExpires'],removeOnce=True),v['removeSha'])
   raw,tag=wire(FRAME,doc,self.frame_key);encoded=canonical(dict(raw=raw.hex(),tag=tag))
  # Immutable time-indexed control frame. Duplicate time with changed state
  # refuses; worker should process durable native callbacks then publish once.
  p=self.root/f'flight-control-{now:020d}.receipt';self._write(p,encoded);return p

 def prune_frames(self,now):
  """Only authenticated expired ephemeral control frames. Native source receipts
  and newest eight controls stay. Unknown/foreign files are never deleted."""
  self._current();frames=sorted(p for p in self.root.iterdir() if re.fullmatch(r'flight-control-[0-9]{20}\.receipt',p.name));need(len(frames)<=65536,'unbounded flight control files')
  remove=[]
  for p in frames[:-8]:
   tick=int(p.name[15:35])
   if tick>=now-40:continue
   data=self._read(p);v=json.loads(data);need(canonical(v)==data and type(v)is dict and set(v)=={'raw','tag'},'invalid expired native flight control file')
   q=signed(bytes.fromhex(v['raw']),v['tag'],self.frame_key,FRAME);need(q['scope']==self.journal.j.scope and q['runtimeSha']==self.runtime and q['boot']==self.boot and q['mode']==MODE and q['policy']==POLICY and q['observed']==tick and q['expires']<now,'foreign or current flight frame')
   remove.append(p)
  for p in remove:self._current();p.unlink()
  if remove:
   fd=os.open(self.root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
   try:os.fsync(fd)
   finally:os.close(fd)
  return len(remove)
