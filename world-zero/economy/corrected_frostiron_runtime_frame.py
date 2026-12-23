"""Actual corrected commercial rank/qualification/marker snapshot authority.
Not a credential, progression mutation, or commercial tool grant."""
from corrected_owner_fence import Plan,canonical,digest,need,uid,sh
from corrected_frostiron_paid import Journal
from corrected_resource_marker_journal import Seat
from dataclasses import asdict
import json
DOMAIN='origins/corrected-frostiron-runtime-frame/1'
def frame(ledger,boot,runtime,sequence,tick,owners,key):
 need(type(ledger)is Journal and ledger.qualification is not None and ledger.qualification.marker_journal is not None and ledger.progress.capture is not None and uid(boot) and sh(runtime) and type(sequence)is int and sequence>0 and type(tick)is int and 0<=tick<2**63-20 and len(owners)<=64 and len(set(owners))==len(owners) and all(map(uid,owners)),'exact bounded actual commercial cache')
 j=ledger.shared;m=ledger.qualification.marker_journal
 need(m.scope[:3]==(j.world,j.deployment,runtime) and type(key)is bytes and len(key)==32 and any(key) and key not in {ledger.obs_key,ledger.native_key,ledger.qualification.key,m.key,m.native,*j.keys.values(),j._coordinator},'independent exact commercial cache key')
 ranks=[]
 for owner in sorted(owners):
  miner,smith=ledger.progress.commercial_xp(owner,ledger);qual=ledger.qualification.qualifications(owner);head=ledger.effective_current(owner)
  if head is not None:
   row=ledger.db.execute('SELECT scope FROM orders WHERE nonce=?',(head.last,)).fetchone();need(row is not None,'exact commercial head scope');d=json.loads(row[0]);d.pop('schema');p=Plan(**d);need(ledger.shared.release_permit(p) is not None,'commercial cache refuses unreleased native head')
  ranks.append(dict(owner=owner,miner=miner,smith=smith,qualification=qual,head=None if head is None else asdict(head)))
 markers=[]
 for raw,tag in m.db.execute("SELECT seat,seal FROM marker WHERE phase='DURABLE' ORDER BY site"):
  d=json.loads(raw);d.pop('schema');s=Seat(**d)
  if s.kind.startswith('FROSTIRON_'):markers.append(dict(seat=s.fields(),tag=tag.hex(),proof=m.durable(s,tag)))
 need(len(markers)<=4,'bounded exact qualification/workface marker roster')
 body=dict(scope=dict(stage=j.stage,geometry=j.geometry,packset=j.packset,world=j.world,deployment=j.deployment,runtime=runtime),boot=boot,sequence=sequence,observed=tick,expires=tick+20,ranks=ranks,markers=markers)
 raw=canonical([DOMAIN,body]);return raw,digest(key,raw,'sha256')

def publish(path,ledger,boot,runtime,sequence,tick,owners,key):
 import os,stat,tempfile
 from pathlib import Path
 path=Path(path);need(path.is_absolute() and path.parent.resolve()==path.parent and not path.is_symlink(),'exact private Frostiron cache mailbox')
 d=path.parent.lstat();need(stat.S_ISDIR(d.st_mode) and stat.S_IMODE(d.st_mode)==0o700 and d.st_uid==os.getuid(),'private owner Frostiron cache directory')
 if path.exists():
  s=path.lstat();need(stat.S_ISREG(s.st_mode) and stat.S_IMODE(s.st_mode)==0o600 and s.st_nlink==1 and s.st_uid==d.st_uid,'changed private Frostiron cache')
 raw,tag=frame(ledger,boot,runtime,sequence,tick,owners,key)
 fd,tmp=tempfile.mkstemp(prefix='.frostiron-runtime-',dir=path.parent)
 try:
  with os.fdopen(fd,'wb') as f:f.write(tag+raw);f.flush();os.fsync(f.fileno())
  need(path.parent.lstat().st_ino==d.st_ino,'Frostiron cache directory changed')
  os.replace(tmp,path)
  fd=os.open(path.parent,os.O_DIRECTORY|os.O_NOFOLLOW)
  try:os.fsync(fd)
  finally:os.close(fd)
 finally:
  if os.path.exists(tmp):os.unlink(tmp)
 return len(raw)
