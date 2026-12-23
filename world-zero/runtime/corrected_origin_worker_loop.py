"""OFF private immutable origin transport. Exact native ACK timestamps drive
individual operations; wall-clock stale source does not authorize new writes.
No default process or key generation, no world/actor access from this worker."""
import os, stat, json, base64, tempfile, time
from pathlib import Path
from uuid import UUID
from corrected_owner_fence import canonical,need,Refused,Plan
from corrected_origin_journal import auth,hashraw,PLANNED_CLASS,PLANNED_ROUTE,PLANNED_GUARDIAN,OBSERVED,DURABLE,NO_EFFECT,PAID,RESUME
from corrected_starter_service_journal import PLANNED as STARTER_PLANNED,CUSTODY
from corrected_origin_worker import CorrectedOriginWorker,ACK
CLOCK="ORIGINS-CORRECTED-ORIGIN-NATIVE-CLOCK-V1"

class OriginWorkerLoop:
 def __init__(self,worker,spool,control,key):
    need(type(worker)is CorrectedOriginWorker,"exact origin worker")
    self.w=worker;self.root=Path(spool);self.path=Path(control);self.key=key
    need(self.root.is_absolute() and self.root.resolve()==self.root and self.path.is_absolute() and self.path.parent.resolve()==self.path.parent and self.path.parent!=self.root,"separate private roots")
    self._dir(self.root);self._dir(self.path.parent)
    self.db=worker.s.db;self.pending={};self.ack_seen=set()
    with worker.s.txn():
      self.db.execute("CREATE TABLE IF NOT EXISTS corrected_origin_worker_event(sha TEXT PRIMARY KEY,domain TEXT NOT NULL)")
      self.db.execute("CREATE TABLE IF NOT EXISTS corrected_origin_worker_frame_head(boot TEXT PRIMARY KEY,sequence INTEGER NOT NULL,tick INTEGER NOT NULL)")
    h=self.db.execute("SELECT sequence,tick FROM corrected_origin_worker_frame_head WHERE boot=?",(worker.boot,)).fetchone();self.sequence,self.frontier=(0,-1) if h is None else h
 @staticmethod
 def _dir(path):
    a=path.lstat();need(stat.S_ISDIR(a.st_mode) and a.st_uid==os.getuid() and stat.S_IMODE(a.st_mode)==0o700,"private exact directory");return a
 def _wire(self,path,latest=False):
    if latest:
      need(path.parent==self.root and (path.name=="current.clock" or path.suffix==".admission" and str(UUID(path.stem))==path.stem),"fixed latest native projection")
    else:need(path.parent==self.root and path.name.endswith(".receipt") and len(path.stem)==64,"fixed immutable source")
    d=self._dir(self.root)
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
    try:
      f=os.fstat(fd);need(stat.S_ISREG(f.st_mode) and f.st_uid==d.st_uid and stat.S_IMODE(f.st_mode)==0o600 and f.st_nlink==1 and 0<f.st_size<=8192,"exact private native receipt")
      raw=os.read(fd,8193);a=os.fstat(fd);b=path.lstat();need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns)==(f.st_dev,f.st_ino,f.st_size,f.st_mtime_ns)==(b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns) and len(raw)==f.st_size and (latest or hashraw(raw)==path.stem),"changed receipt")
      nd=self._dir(self.root);need((nd.st_dev,nd.st_ino)==(d.st_dev,d.st_ino),"changed source directory")
      o=json.loads(raw);need(set(o)=={"raw","tag"} and canonical(o)==raw,"wrong immutable wire")
      p=base64.b64decode(o["raw"],validate=True);t=bytes.fromhex(o["tag"]);need(len(t)==32 and base64.b64encode(p).decode()==o["raw"] and t.hex()==o["tag"],"wrong wire encoding")
      return p,t,f.st_mtime_ns
    finally:os.close(fd)
 def _plan(self,owner,intent,lane):
    q=self.db.execute("SELECT plan FROM owner_operation WHERE owner=? AND lane=? ORDER BY revision DESC",(owner,lane)).fetchall()
    for row in q:
      v=json.loads(row[0]);v.pop("schema");p=Plan(**v)
      if p.intent==intent:return p
    return None
 def _ack(self,p,phase):
    a=self.w.current.get((p.owner,phase,p.intent))
    return a if a and a["session"]==UUID(p.session).hex and a["nonce"]==UUID(p.nonce).hex else None
 def _store(self,sha,domain):
    with self.w.s.txn():self.db.execute("INSERT OR IGNORE INTO corrected_origin_worker_event VALUES(?,?)",(sha,domain))
 def _process(self,sha,domain,raw,tag):
    w=self.w
    if domain==RESUME:
      w.ingest_resume(raw,tag);return True
    if domain in (PLANNED_CLASS,PLANNED_ROUTE,PLANNED_GUARDIAN,STARTER_PLANNED,OBSERVED):
      key=w.starter.preview_key if domain==STARTER_PLANNED else w.origin.observe_key
      b=auth(raw,tag,key,domain);m=b["marker"] if domain!=OBSERVED else b
      lane="FIELD_USE" if domain==STARTER_PLANNED else "ORIGIN";owner=str(UUID(m["owner"]));intent=hashraw(canonical(m))
      p=self._plan(owner,intent,lane)
      if domain==OBSERVED and p is not None:
        if w.s._row(p)[1]=="started":w.observe(p,raw,tag)
        else:need(w.s._row(p)[1]=="settled","native observation waits for exact STARTED")
      elif p is None:
        a=w.current.get((owner,"PREFLIGHT",intent));need(a is not None and 0<=self.frontier-a["tick"]<=8,"actual current preflight ACK unavailable")
        w.reserve(raw,tag,a["tick"])
      return True
    if domain in (DURABLE,NO_EFFECT):
      b=auth(raw,tag,w.origin.save_key if domain==DURABLE else w.origin.no_effect_key,domain)
      m=b["marker"] if domain==DURABLE else None
      p=self._plan(str(UUID(m["owner"] if m else b["owner"])),hashraw(canonical(m)) if m else b["intended"],"ORIGIN");need(p is not None,"unknown origin outcome")
      if w.s._row(p)[1]=="settled":return True
      a=self._ack(p,"READBACK");need(a is not None,"actual native readback unavailable");w.commit_origin(p,raw,tag,a["tick"]);return True
    if domain in (CUSTODY,PAID):
      b=auth(raw,tag,w.starter.custody_key if domain==CUSTODY else w.starter.paid_key,domain)
      nonce=str(UUID(b["marker"]["nonce"] if domain==CUSTODY else b["nonce"]))
      key=(nonce,domain);prior=self.pending.get(key);need(prior is None or prior==(sha,raw,tag),"changed paired native service proof");self.pending[key]=(sha,raw,tag)
      a=self.pending.get((nonce,CUSTODY));b=self.pending.get((nonce,PAID));need(a and b,"waiting exact dual service evidence")
      q=self.db.execute("SELECT plan FROM corrected_starter_service_v1 WHERE nonce=?",(nonce,)).fetchone();need(q is not None,"unknown exact native service")
      v=json.loads(q[0]);v.pop("schema");p=Plan(**v)
      if w.s._row(p)[1]!="settled":
        f=self._ack(p,"READBACK");need(f is not None,"actual service readback unavailable");w.commit_starter(p,*a[1:],*b[1:],f["tick"])
      self._store(a[0],CUSTODY);self._store(b[0],PAID);self.pending.pop((nonce,CUSTODY));self.pending.pop((nonce,PAID));return True
    return False
 def step(self):
    """Only actual native signed saved clock drives the worker, no caller tick.
    Every operation further joins independent signed actor ACK."""
    raw,tag,mtime=self._wire(self.root/"current.clock",latest=True)
    need(0<=time.time_ns()-mtime<=2_000_000_000,"stale actual native latest clock")
    v=auth(raw,tag,self.w.key,CLOCK);need(set(v)=={"scope","boot","tick"} and v["scope"]==self.w.origin.scope and v["boot"]==self.w.boot and type(v["tick"])is int and v["tick"]>=self.frontier>=-1,"actual native clock missing or regressed")
    actual_tick=v["tick"];self.frontier=actual_tick;rows=[]
    # Keep old valid live projections until their authenticated tick expires.
    # An unreadable/truncated current file never represents actor absence.
    self.w.current={k:v for k,v in self.w.current.items() if 0<=actual_tick-v["tick"]<=80}
    self.w.resumes={k:v for k,v in self.w.resumes.items() if 0<=actual_tick-k[3]<=80}
    admissions=sorted(self.root.glob("*.admission"));need(len(admissions)<=4096,"bounded current admission file roster")
    for p in admissions:
      try:
        raw,tag,mtime=self._wire(p,latest=True)
        if not 0<=time.time_ns()-mtime<=5_000_000_000:continue
        a=auth(raw,tag,self.w.key,ACK);need(a["phase"]=="ADMISSION" and a["owner"]==UUID(p.stem).hex and 0<=actual_tick-a["tick"]<=20,"wrong current native admission projection");self.w.ingest_ack(raw,tag)
      except (ValueError,OSError,TypeError,KeyError):continue
    for p in sorted(self.root.glob("*.receipt")):
      if p.stem in self.ack_seen or self.db.execute("SELECT 1 FROM corrected_origin_worker_event WHERE sha=?",(p.stem,)).fetchone():continue
      try:
        raw,tag,mtime=self._wire(p);domain=json.loads(raw)[0]
        if domain==ACK:
          if not 0<=time.time_ns()-mtime<=5_000_000_000:continue
          a=auth(raw,tag,self.w.key,ACK);need(a["phase"]!="ADMISSION" and a["tick"]<=actual_tick,"future or nontransactional native ACK");self.w.ingest_ack(raw,tag);self.ack_seen.add(p.stem)
        elif domain!=CLOCK:rows.append((p.stem,domain,raw,tag))
      except (ValueError,OSError,TypeError,KeyError):continue
    # Stage source proposals before observed and durable. Revisit exact retained
    # proofs next step if prerequisite source or readback not yet arrived.
    order={RESUME:-1,PLANNED_CLASS:0,PLANNED_ROUTE:0,PLANNED_GUARDIAN:0,STARTER_PLANNED:0,OBSERVED:1,DURABLE:2,NO_EFFECT:2,CUSTODY:3,PAID:3}
    for sha,domain,raw,tag in sorted(rows,key=lambda r:order.get(r[1],9)):
      try:
        if self._process(sha,domain,raw,tag) and domain!=RESUME:self._store(sha,domain)
      except (ValueError,TypeError,KeyError):continue
    for row in self.db.execute("SELECT plan FROM owner_operation WHERE state='reserved' AND lane IN ('ORIGIN','FIELD_USE')").fetchall():
      v=json.loads(row[0]);v.pop("schema");p=Plan(**v);ack=self._ack(p,"RESERVED")
      try:
        lane=self.w.origin if p.lane=="ORIGIN" else self.w.starter
        marker=json.loads(lane._row(p)[1]);due=marker.get("savedTick",marker.get("tick"))
        start_until=p.expires if marker.get("phase")=="PAID" else due
        if ack and ack["tick"]<=actual_tick<=start_until:self.w.start(p,ack["tick"])
        elif actual_tick>p.expires and self.w.no_native_dispatch(p):
          if p.lane=="ORIGIN":self.w.origin.expire_planned(p,actual_tick)
          else:self.w.starter.expire_unstarted(p,actual_tick)
      except (ValueError,TypeError,KeyError):continue
    with self.w.s.txn():
      prior=self.db.execute("SELECT sequence,tick FROM corrected_origin_worker_frame_head WHERE boot=?",(self.w.boot,)).fetchone()
      need(prior is None and self.sequence==0 or prior is not None and prior[0]==self.sequence and prior[1]<=actual_tick,"changed durable worker frame frontier")
      self.sequence+=1
      self.db.execute("INSERT INTO corrected_origin_worker_frame_head VALUES(?,?,?) ON CONFLICT(boot) DO UPDATE SET sequence=excluded.sequence,tick=excluded.tick",(self.w.boot,self.sequence,actual_tick))
    raw,tag=self.w.control(self.sequence,actual_tick,self.key)
    self._dir(self.path.parent)
    if self.path.exists():a=self.path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_uid==os.getuid() and a.st_nlink==1 and stat.S_IMODE(a.st_mode)==0o600,"exact control file")
    fd,tmp=tempfile.mkstemp(dir=self.path.parent,prefix=".origin-control-")
    try:
      with os.fdopen(fd,"wb") as f:f.write(tag+raw);f.flush();os.fsync(f.fileno())
      os.replace(tmp,self.path);d=os.open(self.path.parent,os.O_RDONLY|os.O_DIRECTORY)
      try:os.fsync(d)
      finally:os.close(d)
    finally:
      if os.path.exists(tmp):os.unlink(tmp)
    return self.sequence
