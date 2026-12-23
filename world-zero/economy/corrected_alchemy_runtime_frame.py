"""Actual independently earned edible credits and current paid Alchemy head."""
from corrected_owner_fence import canonical,digest,need,uid,sh,Plan
from corrected_alchemy_paid import CorrectedAlchemyJournal
from stage33_alchemy_paid import Progress
from dataclasses import asdict
import json
DOMAIN='origins/corrected-alchemy-runtime-frame/1'
def frame(ledger,boot,runtime,sequence,tick,owners,key):
 need(type(ledger)is CorrectedAlchemyJournal and ledger.food_credit is not None and ledger.material_budget is not None and uid(boot) and sh(runtime) and type(sequence)is int and sequence>0 and type(tick)is int and tick>=0 and len(owners)<=64 and len(set(owners))==len(owners) and all(map(uid,owners)),'exact bounded actual Alchemy custody')
 j=ledger.shared;food=ledger.food_credit.food;m=food.marker_journal
 need(m.scope[:3]==(j.world,j.deployment,runtime) and type(key)is bytes and len(key)==32 and any(key) and key not in {ledger.key,food.key,food.hit_key,m.key,m.native,*j.keys.values(),j._coordinator},'distinct Alchemy custody key')
 budget=ledger.material_budget
 need(key not in (budget.h.issue.key,budget.h.hit_key,budget.h.native_key,budget.p.key,budget.r.craft_key,budget.r.repair_key,budget.w._key,*budget.p.service_keys),'independent Alchemy graded material witness key')
 rows=[]
 for owner in sorted(owners):
  credit=ledger.food_credit.calculate(owner);stock,material=ledger.material_budget.ledger(owner);head=ledger.current(owner);revision,nonce,progress=(0,None,Progress()) if head is None else head;receipt=None
  if revision:
   row=ledger.db.execute('SELECT scope FROM orders WHERE nonce=?',(nonce,)).fetchone();need(row is not None,'exact actual Alchemy head');d=json.loads(row[0]);d.pop('schema');p=Plan(**d);v=ledger.durable(p);release=j.release_permit(p);need(release is not None and release.payload==canonical(dict(plan=p.body(),phase='SETTLED',tick=v.settled_tick,receipt=v.receipt)),'exact shared current Alchemy settlement');receipt=v.receipt
  rows.append(dict(owner=owner,units=credit.units,edible=credit.evidence_sha,material=material,binders=[stock.get((key,g),0) for key in ("frostpine_timber","blackglass_copper") for g in (1,2,3)],revision=revision,prior=nonce,progress=asdict(progress),receipt=receipt))
 body=dict(scope=dict(stage=j.stage,geometry=j.geometry,packset=j.packset,world=j.world,deployment=j.deployment,runtime=runtime),boot=boot,sequence=sequence,observed=tick,expires=tick+20,source=ledger.book.identity,owners=rows)
 raw=canonical([DOMAIN,body]);return raw,digest(key,raw,'sha256')

def publish(path,ledger,boot,runtime,sequence,tick,owners,key):
 import os,stat,tempfile
 from pathlib import Path
 path=Path(path);need(path.is_absolute() and path.parent.resolve()==path.parent and not path.is_symlink(),'exact private Alchemy cache mailbox')
 d=path.parent.lstat();need(stat.S_ISDIR(d.st_mode) and stat.S_IMODE(d.st_mode)==0o700 and d.st_uid==os.getuid(),'private owner Alchemy cache directory')
 if path.exists():
  s=path.lstat();need(stat.S_ISREG(s.st_mode) and stat.S_IMODE(s.st_mode)==0o600 and s.st_nlink==1 and s.st_uid==d.st_uid,'changed private Alchemy cache')
 raw,tag=frame(ledger,boot,runtime,sequence,tick,owners,key)
 fd,tmp=tempfile.mkstemp(prefix='.alchemy-runtime-',dir=path.parent)
 try:
  with os.fdopen(fd,'wb') as f:f.write(tag+raw);f.flush();os.fsync(f.fileno())
  need(path.parent.lstat().st_ino==d.st_ino,'Alchemy cache directory changed')
  os.replace(tmp,path)
  fd=os.open(path.parent,os.O_DIRECTORY|os.O_NOFOLLOW)
  try:os.fsync(fd)
  finally:os.close(fd)
 finally:
  if os.path.exists(tmp):os.unlink(tmp)
 return len(raw)
