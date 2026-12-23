"""Concrete bounded file-only ordinary worker loop. No fake current clock,
actor roster, active native battle or saved absence. Default OFF."""
import os,stat,json,re,time
from pathlib import Path
from uuid import UUID
from native_stage33_scheduler import canonical,digest,signed,need
from corrected_ordinary_control import OrdinaryControl,ORIGIN,EARNED
from selected_ordinary_lifecycle_worker import LifecycleFileWorker,FILE as LIFE
from selected_ordinary_terminal_ingress import TerminalFileWorker,FILE as TERMINAL
from selected_ordinary_saved_absence import CorrectedOrdinarySavedAbsence,STAGE,FLUSH
CLOCK='ORIGINS-STAGE33-CORRECTED-ORDINARY-WORKER-CLOCK-V1'
CLOCK_FILE='ORIGINS-STAGE33-CORRECTED-ORDINARY-WORKER-CLOCK-FILE-V1'
BOOTSTRAP='ORIGINS-STAGE33-CORRECTED-ORDINARY-WORKER-BOOTSTRAP-CLOCK-V1'
STAGE_FILE='ORIGINS-STAGE33-CORRECTED-ORDINARY-STAGE-FILE-V1'
FLUSH_FILE='ORIGINS-CORRECTED-ORDINARY-FLUSH-FILE-V1'
PROFILE_FILE='ORIGINS-STAGE33-CORRECTED-CAPTURE-PROFILE-FILE-V1'
class Private:
 def __init__(self,root):
  need(type(root)is type(Path()) and root.is_absolute() and root==root.resolve(strict=True),'exact private ordinary worker root')
  s=root.stat();need(stat.S_ISDIR(s.st_mode) and stat.S_IMODE(s.st_mode)==0o700 and s.st_uid==os.getuid(),'private ordinary worker mode');self.root=root;self.identity=(s.st_dev,s.st_ino,s.st_uid)
 def current(self):
  s=self.root.stat();need(self.root==self.root.resolve(strict=True) and (s.st_dev,s.st_ino,s.st_uid)==self.identity and stat.S_IMODE(s.st_mode)==0o700,'changed ordinary source directory')
 def read(self,path,limit):
  self.current();need(path.parent==self.root,'exact ordinary file parent');fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
  try:
   a=os.fstat(fd);need(stat.S_ISREG(a.st_mode) and stat.S_IMODE(a.st_mode)==0o600 and a.st_nlink==1 and a.st_uid==self.identity[2] and 0<a.st_size<=limit,'unsafe ordinary source file')
   with os.fdopen(os.dup(fd),'rb') as f:raw=f.read(limit+1)
   b=os.fstat(fd);c=path.lstat();need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns)==(b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns)==(c.st_dev,c.st_ino,c.st_size,c.st_mtime_ns) and len(raw)==a.st_size,'changing ordinary source file')
   self.current();x=json.loads(raw);need(canonical(x)==raw,'noncanonical ordinary source');return x
  finally:os.close(fd)
 def wire(self,path,domain,limit=8192,fields=frozenset(('raw','tag'))):
  x=self.read(path,limit);need(type(x)is list and len(x)==2 and x[0]==domain and type(x[1])is dict and set(x[1])==fields,'wrong exact ordinary wire')
  return x[1]
class Worker:
 def __init__(self,control,lifecycle,terminal,absence,*,clock,profiles,stage,flush,frame,live,export,clock_key,explicit=False):
  need(explicit is True and type(control)is OrdinaryControl and type(lifecycle)is LifecycleFileWorker and type(terminal)is TerminalFileWorker and type(absence)is CorrectedOrdinarySavedAbsence and lifecycle.lifecycle.pop is control.pop and terminal.ingress.xp.population is control.pop and absence.pop is control.pop and absence.flush_key not in (clock_key,control.key,control.origin,control.earned) and type(clock_key)is bytes and len(clock_key)==32 and any(clock_key) and clock_key not in (control.key,control.origin,control.earned,control.terminal,absence.stage_key,absence.export_key),'explicit exact selected private ordinary worker')
  self.control,self.lifecycle,self.terminal,self.absence=control,lifecycle,terminal,absence;self.clock,self.profiles,self.stage,self.flush,self.frame,self.export=[Private(x) for x in (clock,profiles,stage,flush,frame,export)]
  self.live=live;self.clock_key=clock_key;self.last=-1;self.last_phase=None;self.last_callback=-1;self.processed=set();self.cursors={};self.profile_cache={};self.ignored={}
  dirs=[x.root for x in (self.clock,self.profiles,self.stage,self.flush,self.frame,self.export)]+[lifecycle.root,terminal.root,live]
  need(live.is_absolute() and live==live.resolve(strict=True) and len(set(dirs))==len(dirs) and all(p==q or p not in q.parents and q not in p.parents for p in dirs for q in dirs),'separate exact ordinary native roots')
 def _stage(self):
  x=self.stage.wire(self.stage.root/'current.stage',STAGE_FILE);r=bytes.fromhex(x['raw']);v=signed(r,x['tag'],self.absence.stage_key,STAGE)
  need(v['scope']==self.control.j.scope and v['boot']==self.control.a['boot'] and v['policySha']==self.control.pop.a['policySha'],'foreign native ordinary stage')
  return r,x['tag'],v
 def bootstrap_read_only(self):
  r,tag,v=self._stage();st=self.live.stat();need(v['rootPathSha']==digest(str(self.live).encode()) and v['rootDevice']==str(st.st_dev) and v['rootInode']==str(st.st_ino),'foreign actual ordinary live root')
  if (self.clock.root/'current.clock').exists():
   tick,cb,boot=self._clock();need(boot,'active ordinary clock cannot re-enter bootstrap');now=tick
  else:now=v['issuedTick']
  need(v['issuedTick']<=now<=v['expiresTick'],'stale exact ordinary bootstrap stage')
  return self.control.publish(self.frame.root,[],now)
 def _clock(self):
  path=self.clock.root/'current.clock';before=self._finger(path);x=self.clock.wire(path,CLOCK_FILE);after=self._finger(path);need(before==after and 0<=time.time_ns()-after[3]<=5_000_000_000,'stale actual ordinary native clock')
  raw=bytes.fromhex(x['raw']);domain=json.loads(raw)[0];need(domain in (CLOCK,BOOTSTRAP),'wrong actual ordinary clock phase');v=signed(raw,x['tag'],self.clock_key,domain);bootstrap=domain==BOOTSTRAP
  need(set(v)=={'scope','boot','tick','callbackTick'} and v['scope']==self.control.j.scope and v['boot']==self.control.a['boot'] and type(v['tick'])is int and type(v['callbackTick'])is int and 0<=v['callbackTick'] and self.last<=v['tick'] and self.last_callback<=v['callbackTick'] and (self.last_phase is not False or not bootstrap),'wrong current actual ordinary clock')
  return v['tick'],v['callbackTick'],bootstrap
 @staticmethod
 def _finger(path):
  q=path.lstat();return (q.st_dev,q.st_ino,q.st_size,q.st_mtime_ns,q.st_ctime_ns,q.st_mode,q.st_uid,q.st_nlink)
 def _profiles(self,now):
  out=[];paths=sorted(self.profiles.root.glob('*.profile'));need(len(paths)<=20000,'bounded ordinary profile source');roster=set(paths)
  for old in set(self.profile_cache)-roster:self.profile_cache.pop(old,None)
  for path in paths:
   try:
    before=self._finger(path);cached=self.profile_cache.get(path)
    if cached is None or cached[0]!=before:
     x=self.profiles.wire(path,PROFILE_FILE,66000,frozenset(('kind','raw','tag')));kind=x['kind'];need(kind in ('origin','earned'),'actual native profile kind');raw=bytes.fromhex(x['raw'])
     v=signed(raw,x['tag'],self.control.origin if kind=='origin' else self.control.earned,ORIGIN if kind=='origin' else EARNED)
     need(path.name==str(UUID(hex=v['actor']))+'.profile' and self._finger(path)==before,'wrong or changed native profile filename')
     cached=(before,raw,x['tag'],kind,v['observed']);self.profile_cache[path]=cached
    if cached[4]<=now<=cached[4]+20:out.append(cached[1:4])
   except (ValueError,OSError,TypeError,KeyError):self.profile_cache.pop(path,None);continue
  need(len(out)<=50,'overfull current native profile roster');return out
 def _scan(self,root,domain,now,handler):
  paths=sorted(root.root.glob('*.receipt'));need(len(paths)<=100000,'bounded ordinary native receipt roster')
  if not paths:return
  # A newly published actual callback must not wait behind thousands of
  # immutable historical receipts. File times only order work; no authority
  # comes from them. Rotating remainder retains fairness and exact HMAC checks.
  unseen=[];stamps={}
  for path in paths:
   if (domain,path.name) in self.processed:continue
   try:
    fp=self._finger(path)
    if self.ignored.get((domain,path.name))==fp:continue
    stamps[path]=fp[3];unseen.append(path)
   except OSError:continue
  if not unseen:return
  recent=sorted(unseen,key=lambda p:(stamps[p],p.name),reverse=True)[:64]
  newest=set(recent);older=[x for x in unseen if x not in newest]
  start=self.cursors.get(domain,0)%len(older) if older else 0;self.cursors[domain]=start+min(64,len(older))
  selected=recent+(older[start:]+older[:start])[:64]
  for path in selected:
   ident=(domain,path.name)
   try:
    before=self._finger(path);x=root.read(path,8192)
    if not type(x)is list or len(x)!=2 or x[0]!=domain:
     # Non-source files grant nothing; cache only this exact fingerprint
     # (replacement is reconsidered even under the same filename).
     if self._finger(path)==before:self.ignored[ident]=before
     continue
    handler(path,now);self.processed.add(ident)
   except (ValueError,OSError,TypeError,KeyError):continue # no ACK or false release
 def _flush(self,path,now):
  x=self.flush.wire(path,FLUSH_FILE);raw=bytes.fromhex(x['raw']);need(path.name==digest(raw)+'.receipt','wrong native flush file identity')
  # Old flushes cannot retire a newer generation, and an already exact
  # retired row requires no additional export.
  v=signed(raw,x['tag'],self.absence.flush_key,FLUSH)
  with self.control.j.txn():
   self.control.pop._gate(now);r=self.control.pop._row(v['slot'],v['generation'])
   if r[0]=='retired':return
  sr,st,_=self._stage()
  # Exact private transient export, removed after independently signed
  # retirement (retained SQLite receipt). No persistent duplicate world.
  import tempfile
  self.export.current()
  with tempfile.TemporaryDirectory(prefix='ordinary-verified-',dir=self.export.root) as temporary:
   dest=Path(temporary)/'snapshot';a=self.absence.export(self.live,dest,raw,x['tag'],sr,st,now);proof,tag=self.absence.issue(a,now);self.control.pop.retire(proof,tag,now)
 def step(self):
  now,cb,bootstrap=self._clock()
  if now==self.last:return None
  if bootstrap:
   out=self.bootstrap_read_only();self.last=now;self.last_callback=cb;self.last_phase=True;return out
  self._scan(Private(self.lifecycle.root),LIFE,now,self.lifecycle.process)
  self._scan(Private(self.terminal.root),TERMINAL,now,self.terminal.process)
  self._scan(self.flush,FLUSH_FILE,now,self._flush)
  out=self.control.publish(self.frame.root,self._profiles(now),now);self.last=now;self.last_callback=cb;self.last_phase=False;return out
