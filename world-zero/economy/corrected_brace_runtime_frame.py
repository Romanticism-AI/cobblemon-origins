"""Actual independently earned edible credits and current paid Brace head."""
from corrected_owner_fence import canonical,digest,need,uid,sh,Plan
from corrected_frostiron_brace import Journal,Profile
from dataclasses import asdict
import json
DOMAIN='origins/corrected-brace-runtime-frame/1'
def frame(ledger,boot,runtime,sequence,tick,owners,key):
 need(type(ledger)is Journal and uid(boot) and sh(runtime) and type(sequence)is int and sequence>0 and type(tick)is int and tick>=0 and len(owners)<=64 and len(set(owners))==len(owners) and all(map(uid,owners)),'exact bounded actual Brace custody')
 j=ledger.shared;b=ledger.material;m=b.h.marker_journal
 need(m.scope[:3]==(j.world,j.deployment,runtime) and type(key)is bytes and len(key)==32 and any(key) and key not in {ledger.key,ledger.commercial.obs_key,ledger.commercial.native_key,b.h.issue.key,b.h.hit_key,b.h.native_key,m.key,m.native,b.p.key,b.r.craft_key,b.r.repair_key,b.w._key,*j.keys.values(),j._coordinator},'distinct Brace custody key')
 rows=[]
 for owner in sorted(owners):
  history=ledger.released(owner);profile=ledger.prior(owner);prior=None;revision=0;receipt=None
  if history:
   p,t,v=history[-1];prior=p.nonce;revision=p.revision;receipt=v.receipt
  grades=[]
  for grade in (1,2,3):
   commercial=timber=None
   try:
    if profile.practice>=(0,1,3)[grade-1]:
     commercial=ledger.commercial.paid_ingot(owner,grade);timber=ledger.material.exact_frame(owner,'frostpine_timber',int(grade==1),int(grade==2),int(grade==3))
   except ValueError:commercial=timber=None
   grades.append(dict(commercial=commercial,timber=timber))
  rows.append(dict(owner=owner,grades=grades,revision=revision,prior=prior,progress=asdict(profile),receipt=receipt))
 body=dict(scope=dict(stage=j.stage,geometry=j.geometry,packset=j.packset,world=j.world,deployment=j.deployment,runtime=runtime),boot=boot,sequence=sequence,observed=tick,expires=tick+20,source=ledger.source,owners=rows)
 raw=canonical([DOMAIN,body]);return raw,digest(key,raw,'sha256')
def publish(path,ledger,boot,runtime,sequence,tick,owners,key):
 import os,stat,tempfile
 from pathlib import Path
 path=Path(path);need(path.is_absolute() and path.parent.resolve()==path.parent and not path.is_symlink(),'exact private Brace cache mailbox')
 d=path.parent.lstat();need(stat.S_ISDIR(d.st_mode) and stat.S_IMODE(d.st_mode)==0o700 and d.st_uid==os.getuid(),'private owner Brace cache directory')
 if path.exists():
  s=path.lstat();need(stat.S_ISREG(s.st_mode) and stat.S_IMODE(s.st_mode)==0o600 and s.st_nlink==1 and s.st_uid==d.st_uid,'changed private Brace cache')
 raw,tag=frame(ledger,boot,runtime,sequence,tick,owners,key)
 fd,tmp=tempfile.mkstemp(prefix='.brace-runtime-',dir=path.parent)
 try:
  with os.fdopen(fd,'wb') as f:f.write(tag+raw);f.flush();os.fsync(f.fileno())
  need(path.parent.lstat().st_ino==d.st_ino,'Brace cache directory changed')
  os.replace(tmp,path)
  fd=os.open(path.parent,os.O_DIRECTORY|os.O_NOFOLLOW)
  try:os.fsync(fd)
  finally:os.close(fd)
 finally:
  if os.path.exists(tmp):os.unlink(tmp)
 return len(raw)
