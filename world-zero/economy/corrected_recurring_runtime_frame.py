"""Read-only exact unspent paid regional repair receipts; no stack mint."""
from corrected_owner_fence import canonical,digest,need,uid,sh,Plan
from corrected_recurring_tool_repair import Journal,Request,part_digest,KIT,h
from dataclasses import asdict
from uuid import UUID
import json
DOMAIN='origins/corrected-recurring-runtime-frame/1'
def frame(ledger,boot,runtime,sequence,tick,owners,key):
 need(type(ledger)is Journal and uid(boot) and sh(runtime) and type(sequence)is int and sequence>0 and type(tick)is int and 0<=tick<2**63-80 and len(owners)<=64 and len(set(owners))==len(owners) and all(map(uid,owners)),'exact bounded recurring repair source')
 j=ledger.shared;harvest=ledger.harvest;work=ledger.parts.workshop
 need(harvest.marker_journal.scope[:3]==(j.world,j.deployment,runtime) and type(key)is bytes and len(key)==32 and any(key) and key not in {ledger.craft_key,ledger.repair_key,ledger.parts.key,work._key,harvest.issue.key,harvest.hit_key,harvest.native_key,harvest.marker_journal.key,harvest.marker_journal.native,*j.keys.values(),j._coordinator,*ledger.parts.service_keys},'distinct recurring repair read key')
 rows=[]
 for owner in sorted(owners):
  edge=ledger.parts.native_service_edge(owner)
  if edge is None:continue
  head=harvest.custody(owner)
  if head is None:continue
  craft=None;parts=[]
  if head.realm==1:
   budget=ledger.kit_budget(owner,head)
   if budget>=2:craft=h(canonical(dict(source=ledger.source,owner=owner,harvest=head.revision,budget=budget)))
   candidates=[]
   for raw, in ledger._rows(owner,'craft'):
    p=ledger._scope(raw);_,t=ledger.row(p);v=ledger.durable(p);candidates.append((p.revision,v.receipt,0,KIT))
  else:
   recipe='stormfern_wrap' if head.realm==2 else 'cistern_fitting'
   candidates=[]
   for raw, in work.db.execute("SELECT scope FROM orders WHERE owner=? AND phase='COMMITTED'",(owner,)):
    d=json.loads(raw);d.pop('schema');p=Plan(**d);_,t,_,_=work._row(p)
    if t.recipe.key==recipe:
     v=work.durable(p);candidates.append((p.revision,v.receipt,t.recipe.grade,part_digest(recipe,t.recipe.grade)))
  for revision,receipt,grade,part in sorted(candidates):
   if any(r['grade']==grade for r in parts) or ledger.db.execute("SELECT 1 FROM recurring_tool_orders WHERE kind='repair' AND partIssue=?",(receipt,)).fetchone():continue
   # The typed source independently checks aggregate spent/produced, exact
   # settled first-service exclusion and each receipt's source/grade/owner.
   q=Request(owner,j.world,j.deployment,str(UUID(int=1)),str(UUID(int=2)),tick,0,'repair',part,receipt,grade,False)
   try:proof=ledger.part_source(owner,q)
   except ValueError:continue
   need(proof==receipt,'exact independently retained part receipt')
   parts.append(dict(grade=grade,partSha=part,partIssue=receipt))
  rows.append(dict(head=asdict(head),service=edge[0][0],craft=craft,parts=parts))
 body=dict(scope=dict(stage=j.stage,geometry=j.geometry,packset=j.packset,world=j.world,deployment=j.deployment,runtime=runtime),boot=boot,sequence=sequence,observed=tick,expires=tick+20,source=ledger.source,owners=rows)
 raw=canonical([DOMAIN,body]);return raw,digest(key,raw,'sha256')

def publish(path,ledger,boot,runtime,sequence,tick,owners,key):
 import os,stat,tempfile
 from pathlib import Path
 path=Path(path);need(path.is_absolute() and path.parent.resolve()==path.parent and not path.is_symlink(),'exact private recurring cache mailbox')
 d=path.parent.lstat();need(stat.S_ISDIR(d.st_mode) and stat.S_IMODE(d.st_mode)==0o700 and d.st_uid==os.getuid(),'private owner recurring cache directory')
 if path.exists():
  s=path.lstat();need(stat.S_ISREG(s.st_mode) and stat.S_IMODE(s.st_mode)==0o600 and s.st_nlink==1 and s.st_uid==d.st_uid,'changed private recurring cache')
 raw,tag=frame(ledger,boot,runtime,sequence,tick,owners,key)
 fd,tmp=tempfile.mkstemp(prefix='.recurring-runtime-',dir=path.parent)
 try:
  with os.fdopen(fd,'wb') as f:f.write(tag+raw);f.flush();os.fsync(f.fileno())
  need(path.parent.lstat().st_ino==d.st_ino,'recurring cache directory changed')
  os.replace(tmp,path)
  fd=os.open(path.parent,os.O_DIRECTORY|os.O_NOFOLLOW)
  try:os.fsync(fd)
  finally:os.close(fd)
 finally:
  if os.path.exists(tmp):os.unlink(tmp)
 return len(raw)
