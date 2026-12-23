"""Exact read-only released starter and durable marker authority for the
native observer. The independent cache key cannot mint stock or markers."""
from corrected_owner_fence import canonical,digest,need,uid,sh,Plan
from corrected_starter_harvest import Journal
from corrected_resource_marker_journal import Seat
from dataclasses import asdict
from hashlib import sha256
import time,json
DOMAIN='origins/corrected-starter-custody-frame/1'
def frame(ledger,boot,runtime,sequence,tick,owners,key):
 need(type(ledger)is Journal and uid(boot) and sh(runtime) and type(sequence)is int and sequence>0 and type(tick)is int and tick>=0 and len(owners)<=64 and len(set(owners))==len(owners) and all(map(uid,owners)),'exact bounded starter custody source')
 j=ledger.shared;markers=ledger.marker_journal
 need(markers.scope[:3]==(j.world,j.deployment,runtime) and type(key)is bytes and len(key)==32 and any(key) and key not in {ledger.issue.key,ledger.hit_key,ledger.native_key,markers.key,markers.native,*j.keys.values(),j._coordinator},'distinct exact starter custody cache key')
 heads=[]
 for owner in sorted(owners):
  if ledger.head(owner) is not None:
   head=ledger.custody(owner);row=ledger.issue.db.execute("SELECT scope FROM issue WHERE owner=? AND phase='COMMITTED'",(owner,)).fetchone();need(row is not None,'actual durable issued file absent')
   doc=json.loads(row[0]);doc.pop('schema');proof=ledger.issue.durable(Plan(**doc));need(proof.receipt==head.issueSha,'changed exact initial tool native receipt')
   heads.append(dict(asdict(head),issueFileSha=proof.native_file))
 sites=[]
 for raw,tag in markers.db.execute("SELECT seat,seal FROM marker WHERE phase='DURABLE' ORDER BY site"):
  d=json.loads(raw);d.pop('schema');seat=Seat(**d)
  if seat.kind=='STARTER':sites.append(dict(seat=seat.fields(),tag=tag.hex(),proof=markers.durable(seat,tag)))
 need(len(sites)<=9,'exact starter marker roster')
 body=dict(scope=dict(stage=j.stage,geometry=j.geometry,packset=j.packset,world=j.world,deployment=j.deployment,runtime=runtime),boot=boot,sequence=sequence,observed=tick,expires=tick+20,heads=heads,markers=sites)
 raw=canonical([DOMAIN,body]);return raw,digest(key,raw,'sha256')

def publish(path,ledger,boot,runtime,sequence,tick,owners,key):
 import os,stat,tempfile
 from pathlib import Path
 path=Path(path);need(path.is_absolute() and path.parent.resolve()==path.parent and not path.is_symlink(),'exact private starter cache mailbox')
 d=path.parent.lstat();need(stat.S_ISDIR(d.st_mode) and stat.S_IMODE(d.st_mode)==0o700 and d.st_uid==os.getuid(),'private owner starter cache directory')
 if path.exists():
  s=path.lstat();need(stat.S_ISREG(s.st_mode) and stat.S_IMODE(s.st_mode)==0o600 and s.st_nlink==1 and s.st_uid==d.st_uid,'changed private starter cache')
 raw,tag=frame(ledger,boot,runtime,sequence,tick,owners,key)
 fd,tmp=tempfile.mkstemp(prefix='.starter-custody-',dir=path.parent)
 try:
  with os.fdopen(fd,'wb') as f:f.write(tag+raw);f.flush();os.fsync(f.fileno())
  need(path.parent.lstat().st_ino==d.st_ino,'starter cache directory changed')
  os.replace(tmp,path)
  fd=os.open(path.parent,os.O_DIRECTORY|os.O_NOFOLLOW)
  try:os.fsync(fd)
  finally:os.close(fd)
 finally:
  if os.path.exists(tmp):os.unlink(tmp)
 return len(raw)
