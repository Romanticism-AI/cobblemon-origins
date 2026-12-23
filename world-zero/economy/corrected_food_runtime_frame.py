"""Exact actual durable FOOD native marker and released owner frontier."""
from corrected_owner_fence import canonical,digest,need,uid,sh,Plan
from corrected_food_nodes import Journal
from corrected_resource_marker_journal import Seat
import json
DOMAIN='origins/corrected-food-runtime-frame/1'
def frame(ledger,boot,runtime,sequence,tick,owners,key):
 need(type(ledger)is Journal and uid(boot) and sh(runtime) and type(sequence)is int and sequence>0 and type(tick)is int and tick>=0 and len(owners)<=64 and len(set(owners))==len(owners) and all(map(uid,owners)),'exact bounded FOOD marker and owner frame')
 j=ledger.shared;m=ledger.marker_journal
 need(m.scope[:3]==(j.world,j.deployment,runtime) and type(key)is bytes and len(key)==32 and any(key) and key not in {ledger.key,ledger.hit_key,m.key,m.native,*j.keys.values(),j._coordinator},'distinct exact FOOD read key')
 heads=[]
 for owner in sorted(owners):
  nonce,revision=ledger.latest(owner);receipt=None
  if nonce:
   row=ledger.db.execute("SELECT scope FROM orders WHERE nonce=? AND owner=? AND phase='RELEASED'",(nonce,owner)).fetchone();need(row is not None,'actual released Food frontier');d=json.loads(row[0]);d.pop('schema');p=Plan(**d);v=ledger.durable(p);release=j.release_permit(p)
   need(release is not None and release.payload==canonical(dict(plan=p.body(),phase='SETTLED',tick=v.settled_tick,receipt=v.receipt)) and p.revision==revision,'exact released Food settlement');receipt=v.receipt
  heads.append(dict(owner=owner,prior=nonce,revision=revision,receipt=receipt))
 markers=[]
 for raw,tag in m.db.execute("SELECT seat,seal FROM marker WHERE phase='DURABLE' ORDER BY site"):
  d=json.loads(raw);d.pop('schema');s=Seat(**d)
  if s.kind=='FOOD':need(s.source==ledger.book.identity,'exact native FOOD marker source');markers.append(dict(seat=s.fields(),tag=tag.hex(),proof=m.durable(s,tag)))
 need(len(markers)<=9,'exact bounded FOOD marker roster')
 b=dict(scope=dict(stage=j.stage,geometry=j.geometry,packset=j.packset,world=j.world,deployment=j.deployment,runtime=runtime),boot=boot,sequence=sequence,observed=tick,expires=tick+20,source=ledger.book.identity,heads=heads,markers=markers)
 raw=canonical([DOMAIN,b]);return raw,digest(key,raw,'sha256')

def publish(path,ledger,boot,runtime,sequence,tick,owners,key):
 import os,stat,tempfile
 from pathlib import Path
 path=Path(path);need(path.is_absolute() and path.parent.resolve()==path.parent and not path.is_symlink(),'exact private food cache mailbox')
 d=path.parent.lstat();need(stat.S_ISDIR(d.st_mode) and stat.S_IMODE(d.st_mode)==0o700 and d.st_uid==os.getuid(),'private owner food cache directory')
 if path.exists():
  s=path.lstat();need(stat.S_ISREG(s.st_mode) and stat.S_IMODE(s.st_mode)==0o600 and s.st_nlink==1 and s.st_uid==d.st_uid,'changed private food cache')
 raw,tag=frame(ledger,boot,runtime,sequence,tick,owners,key)
 fd,tmp=tempfile.mkstemp(prefix='.food-runtime-',dir=path.parent)
 try:
  with os.fdopen(fd,'wb') as f:f.write(tag+raw);f.flush();os.fsync(f.fileno())
  need(path.parent.lstat().st_ino==d.st_ino,'food cache directory changed')
  os.replace(tmp,path)
  fd=os.open(path.parent,os.O_DIRECTORY|os.O_NOFOLLOW)
  try:os.fsync(fd)
  finally:os.close(fd)
 finally:
  if os.path.exists(tmp):os.unlink(tmp)
 return len(raw)
