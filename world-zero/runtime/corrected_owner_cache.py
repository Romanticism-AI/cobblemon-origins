"""Read-only, complete boot-scoped signed coordinator snapshot. No permit minted
from native inputs; only the exact current durable journal supplies rows."""
from corrected_owner_fence import *
from base64 import b64encode
from time import time
CACHE="origins/corrected-owner-coordinator-cache/2"

def frame(journal, runtime, boot, sequence, key, release_plans=(), now=None):
    need(type(journal) is CorrectedOwnerFenceJournal and sh(runtime) and uid(boot) and tick(sequence) and sequence>0,"exact coordinator snapshot scope")
    need(type(key) is bytes and len(key)==32 and any(key) and key not in {*journal.keys.values(),journal._coordinator},"distinct cache key")
    now=int(time()) if now is None else now
    need(tick(now) and now<=MAX-10 and len(release_plans)<=1024,"bounded current snapshot")
    def wire(p):
        return dict(payload=b64encode(p.payload).decode("ascii"),tag=p.tag.hex())
    def plan(raw):
        body=json.loads(raw);need(body.pop("schema")==SCHEMA,"changed plan schema")
        p=Plan(**body);journal._scope(p);need(canonical(p.body())==raw,"changed canonical plan")
        return p
    with journal.txn():
        journal._cache_head_verify();journal._death_cache_verify()
        death=[r[0] for r in journal.db.execute("SELECT owner FROM owner_death_hold WHERE phase IN ('held','quarantined') ORDER BY owner LIMIT 1025")]
        need(len(death)<=1024 and len(death)==len(set(death)) and all(map(uid,death)),"complete bounded native death hold roster")
        rows=journal.db.execute("SELECT plan,state,started FROM owner_operation WHERE state IN ('reserved','started','quarantined') ORDER BY owner").fetchall()
        need(len(rows)<=1024,"too many current open locks")
        known=journal.db.execute("SELECT nonce FROM owner_cache_state WHERE state IN ('reserved','started','quarantined') ORDER BY nonce").fetchall()
        need(known==sorted((plan(raw).nonce,) for raw,_,_ in rows),"missing/changed complete current owner roster")
        active=[]
        for raw,state,started in rows:
            p=plan(raw);journal._cache_verify(p); q=journal.recovery_permit(p)
            need(q is not None and (state!="reserved" or started is None),"invalid recovery state")
            active.append(wire(q))
        releases=[]
        seen=set()
        for p in sorted(release_plans,key=lambda p:p.nonce):
            journal._scope(p);need(p.nonce not in seen,"duplicate release request");seen.add(p.nonce)
            journal._cache_verify(p);q=journal.release_permit(p)
            need(q is not None,"release is not durable")
            releases.append(wire(q))
        body=dict(schema=CACHE,scope=dict(world=journal.world,deployment=journal.deployment,stage=journal.stage,geometry=journal.geometry,packset=journal.packset,runtime=runtime),
                  boot=boot,sequence=sequence,issued=now,expires=now+10,active=active,releases=releases,deathHeld=death)
        raw=canonical(body)
    return raw,digest(key,(CACHE+"\0").encode()+raw,"sha256")

def publish(path, journal, runtime, boot, sequence, key, release_plans=()):
    """Publish one atomic signed frame in an operator-owned private directory.
    The file itself is not authority, and is never read on the native thread."""
    import stat,tempfile
    path=Path(path)
    need(path.is_absolute() and path.parent.resolve()==path.parent and not path.is_symlink(),"exact non-symlink private path")
    p=path.parent.stat()
    need(stat.S_ISDIR(p.st_mode) and p.st_uid==os.getuid() and p.st_mode&0o077==0,"private operator coordinator directory")
    if path.exists():
        old=path.lstat();need(stat.S_ISREG(old.st_mode) and old.st_nlink==1 and old.st_uid==p.st_uid and old.st_mode&0o077==0,"changed private coordinator file")
    raw,tag=frame(journal,runtime,boot,sequence,key,release_plans)
    fd,tmp=tempfile.mkstemp(dir=path.parent,prefix=".owner-frame.")
    try:
        with os.fdopen(fd,"wb") as f:
            f.write(tag+raw);f.flush();os.fsync(f.fileno())
        os.replace(tmp,path)
        d=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
        try:os.fsync(d)
        finally:os.close(d)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
    return len(raw)
