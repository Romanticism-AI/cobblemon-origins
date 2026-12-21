"""Independent immutable native battle receipt transport and restart-safe ingress.
OFF; no producer is mounted. Flush-only files require separate saved absence."""
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from uuid import UUID
import json,os,re,stat
from cadence import Refused,require
from native_receipt import RenewableBattleReceiptAuthority,KINDS
@dataclass(frozen=True)
class Envelope:
    kind:str
    scope:dict
    fields:dict
    seal:bytes
    serial:str

def canonical(d):return (json.dumps(d,sort_keys=True,separators=(',',':'),ensure_ascii=True)+'\n').encode()
def finger(s):return (s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def read(dir,serial):
    require(type(dir) is type(Path()) and dir.is_absolute() and dir.resolve(strict=True)==dir and type(serial) is str and bool(re.fullmatch('[a-f0-9]{64}',serial)),'wrong canonical spool path')
    parent=dir.stat();require(stat.S_ISDIR(parent.st_mode) and stat.S_IMODE(parent.st_mode)==0o700 and parent.st_uid==os.geteuid(),'unsafe spool directory')
    d=os.open(dir,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:
        p=dir/(serial+'.receipt')
        f=os.open(p.name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=d)
        try:
            before=os.fstat(f)
            require(stat.S_ISREG(before.st_mode) and stat.S_IMODE(before.st_mode)==0o600 and before.st_uid==os.geteuid() and before.st_nlink==1 and 0<before.st_size<=4096,'unsafe or publication in progress')
            raw=os.read(f,4097);require(len(raw)==before.st_size and finger(before)==finger(os.fstat(f))==finger(os.stat(p.name,dir_fd=d,follow_symlinks=False)),'spool file changed')
            require((parent.st_dev,parent.st_ino)==(dir.stat().st_dev,dir.stat().st_ino),'spool directory replaced')
        finally:os.close(f)
    finally:os.close(d)
    try:
        body=json.loads(raw)
        require(canonical(body)==raw and set(body)=={'kind','scope','fields','seal'},'noncanonical native envelope')
        kind=body['kind'];scope=body['scope'];fields=body['fields'];seal=bytes.fromhex(body['seal'])
        require(kind in KINDS|{'NATIVE_SAVE_FLUSH'} and type(scope) is dict and type(fields) is dict and type(body['seal']) is str and seal.hex()==body['seal'],'invalid native envelope type')
        parts=seal.decode('ascii').split('\t')
        require(parts[1 if kind=='NATIVE_SAVE_FLUSH' else 2]==serial,'filename does not match exact receipt serial')
        return Envelope(kind,scope,fields,seal,serial)
    except (ValueError,TypeError,IndexError,KeyError,UnicodeError) as e:raise Refused('invalid native envelope') from e

def ingest(ledger,dir,serial):
    """Authenticates exact native HMAC before any write. No rename/remove.
    Retry only after concurrent watermark changes; no claimed successful delivery
    until independently durable same serial/context in existing ledger.
    """
    require(type(ledger.authority) is RenewableBattleReceiptAuthority,'exact native battle verifier required')
    x=read(dir,serial);require(x.scope==ledger.scope_fields and x.kind in KINDS,'wrong native ingress scope/kind')
    f=x.fields;ack=ledger.authority.review(x.kind,ledger.scope,f,x.seal)
    require(ack is not None and ack.serial==serial,'unverified native HMAC receipt')
    common=(f['slot'],f['generation'],UUID(hex=f['entity']),UUID(hex=f['pokemon']))
    actor,session,battle=(UUID(hex=f[k]) for k in ('actor','session','battle'))
    with ledger._lock:
        ledger._stable()
        prior=ledger.db.execute('SELECT kind,context FROM proofs WHERE serial=?',(serial,)).fetchone()
        if prior is not None:
            require(tuple(prior)==(x.kind,ack.context),'durable receipt conflict')
            return 'ALREADY_DURABLE'
        watermark=ledger.db.execute('SELECT tick FROM clock WHERE id=1').fetchone()[0]
        process=max(f['now'],watermark)
        try:
            if x.kind=='ACTUAL_NATIVE_BATTLE_ACCEPTED':
                ledger.begin_battle(*common,actor,session,battle,f['now'],f['event_tick'],x.seal,processing_now=process)
            elif x.kind=='EXACT_NATIVE_TERMINAL':
                ledger.record_terminal(*common,f['now'],f['event_tick'],f['reason'],x.seal,actor=actor,session=session,battle=battle,processing_now=process)
            else:
                ledger.release_engagement(*common,actor,session,f['now'],f['reason'],x.seal,event_tick=f['event_tick'],processing_now=process)
        except Refused:
            # Independent concurrent connection may have ingested same serial.
            check=ledger.db.execute('SELECT kind,context FROM proofs WHERE serial=?',(serial,)).fetchone()
            if check is not None and tuple(check)==(x.kind,ack.context):return 'ALREADY_DURABLE'
            raise
        prior=ledger.db.execute('SELECT kind,context FROM proofs WHERE serial=?',(serial,)).fetchone()
        require(prior is not None and tuple(prior)==(x.kind,ack.context),'missing durable native receipt')
        return 'DURABLY_INGESTED'
