"""Immutable stage33 P/B receipt worker and independently keyed durable ack.
Explicit worker only, no native calls, no default signer or mount."""
from pathlib import Path
from uuid import UUID
import hmac,json,os,re,stat,tempfile
from cadence import Refused,require,_digest
from fifty_scope import FiftyPopulation,FiftyAuthority,NativeEnvelope,canonical
from receipt_spool import finger
ACK='ORIGINS-FIFTY-SPAWN-ACK-V1'
P='SAFE_NATIVE_SPAWN_PREPARE';B='EXACT_NATIVE_ADD_AND_LOAD';CLAIM='FIRST_NATIVE_ENGAGEMENT';START='ACTUAL_NATIVE_BATTLE_ACCEPTED';TERM='EXACT_NATIVE_TERMINAL';IDLE='NATIVE_ORIGINAL_STILL_ALIVE_IDLE'
PHASE={P:'PENDING',B:'BOUND',CLAIM:'RESERVED',START:'BATTLE',TERM:'TERMINAL',IDLE:'BOUND_IDLE'}
def root_safe(root):
    require(type(root) is type(Path()) and root.is_absolute() and root.resolve(strict=True)==root,'canonical private spawn spool')
    s=root.stat();require(stat.S_ISDIR(s.st_mode) and stat.S_IMODE(s.st_mode)==0o700 and s.st_uid==os.geteuid(),'owner-only spool')
    return s
def read(root,serial):
    parent=root_safe(root);require(type(serial) is str and bool(re.fullmatch('[a-f0-9]{64}',serial)),'invalid exact receipt serial')
    fd=os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:
        name=serial+'.receipt';f=os.open(name,os.O_RDONLY|os.O_NONBLOCK|os.O_NOFOLLOW,dir_fd=fd)
        try:
            before=os.fstat(f);require(stat.S_ISREG(before.st_mode) and stat.S_IMODE(before.st_mode)==0o600 and before.st_uid==os.geteuid() and before.st_nlink==1 and 0<before.st_size<=4096,'unsafe immutable receipt')
            raw=os.read(f,4097);require(len(raw)==before.st_size and finger(before)==finger(os.fstat(f))==finger(os.stat(name,dir_fd=fd,follow_symlinks=False)),'receipt changed')
        finally:os.close(f)
        require((parent.st_dev,parent.st_ino)==(os.fstat(fd).st_dev,os.fstat(fd).st_ino)==(root.stat().st_dev,root.stat().st_ino),'spool directory replaced')
    finally:os.close(fd)
    try:
        r=json.loads(raw);require(canonical(r)==raw and set(r)=={'kind','scope','fields','nativeTag','regionalPayload','regionalTag'} and r['kind'] in PHASE,'wrong exact native receipt envelope')
        def decode(name):
            v=r[name]
            if v is None:return None
            require(type(v) is str and bool(re.fullmatch('[a-f0-9]+',v)) and len(v)%2==0,'wrong canonical native bytes')
            return bytes.fromhex(v)
        return r['kind'],r['scope'],r['fields'],NativeEnvelope(decode('nativeTag'),decode('regionalPayload'),decode('regionalTag'))
    except (ValueError,TypeError,KeyError,UnicodeError) as e:raise Refused('invalid native envelope') from e
def ack_body(kind,serial,context,scope,fields):
    return '\t'.join((ACK,kind,serial,context,PHASE[kind],_digest(scope),fields['slot'],str(fields['generation']),fields['entity'],fields['pokemon'],str(fields['now']))).encode('ascii')
def publish_ack(root,serial,raw):
    parent=root_safe(root);fd=os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    name=serial+'.ack';temp=None
    try:
        require((parent.st_dev,parent.st_ino)==(os.fstat(fd).st_dev,os.fstat(fd).st_ino),'wrong ack directory')
        t,path=tempfile.mkstemp(prefix='.fifty-ack-',suffix='.tmp',dir=root);temp=Path(path).name
        try:
            s=os.fstat(t);require(s.st_uid==os.geteuid() and stat.S_IMODE(s.st_mode)==0o600 and s.st_nlink==1,'unsafe ack temp')
            with os.fdopen(t,'wb',closefd=False) as stream:stream.write(raw);stream.flush();os.fsync(t)
        finally:os.close(t)
        try:os.link(temp,name,src_dir_fd=fd,dst_dir_fd=fd,follow_symlinks=False)
        except FileExistsError:pass
        # Exact immutable retry only, never replace a different fixed ack.
        a=os.open(name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=fd)
        try:
            x=os.fstat(a);require(stat.S_ISREG(x.st_mode) and x.st_uid==os.geteuid() and stat.S_IMODE(x.st_mode)==0o600 and x.st_size==len(raw) and hmac.compare_digest(os.read(a,len(raw)+1),raw),'different durable ack')
        finally:os.close(a)
        os.fsync(fd)
    finally:
        if temp is not None:
            os.unlink(temp,dir_fd=fd);os.fsync(fd)
        os.close(fd)
class FiftySpawnWorker:
    def __init__(self,ledger,root,ack_key):
        require(type(ledger) is FiftyPopulation and type(ledger.authority) is FiftyAuthority and type(ack_key) is bytes and len(ack_key)==32 and ack_key not in (ledger.authority._native,ledger.authority._regional),'independent exact spawn ack key required')
        if ledger.authority._saved_absence is not None:require(ledger.authority._saved_absence.independent_of(ack_key),'ack key independent from native save keys')
        root_safe(root);self.ledger=ledger;self.root=root;self._ack=ack_key
    def apply(self,serial):
        k,sc,e,opaque=read(self.root,serial);x=self.ledger
        require(sc==x.scope_fields,'wrong exact spawn spool scope')
        ack=x.authority.review(k,x.scope,e,opaque);require(ack is not None and ack.serial==serial,'unauthenticated native spawn receipt')
        slot,entity,pokemon=e['slot'],UUID(hex=e['entity']),UUID(hex=e['pokemon'])
        with x._lock:
            x._stable();prior=x.db.execute('SELECT kind,context FROM proofs WHERE serial=?',(serial,)).fetchone()
            if prior is not None:require(tuple(prior)==(k,ack.context),'existing native receipt context mismatch')
            else:
                process=max(e['now'],x.db.execute('SELECT tick FROM clock WHERE id=1').fetchone()[0])
                if k==P:
                    generation=x.reserve_spawn(slot,entity,pokemon,e['now'],e['day'],e['planned'],opaque,processing_now=process)
                    require(generation==e['generation'],'different committed generation')
                elif k==B:
                    x.bind_spawn(slot,e['generation'],entity,pokemon,e['now'],e['event_tick'],opaque,processing_now=process)
                elif k==CLAIM:
                    x.claim_engagement(slot,e['generation'],entity,pokemon,UUID(hex=e['actor']),UUID(hex=e['session']),e['now'],opaque,processing_now=process)
                elif k==START:
                    x.begin_battle(slot,e['generation'],entity,pokemon,UUID(hex=e['actor']),UUID(hex=e['session']),UUID(hex=e['battle']),e['now'],e['event_tick'],opaque,processing_now=process)
                elif k==TERM:
                    x.record_terminal(slot,e['generation'],entity,pokemon,e['now'],e['event_tick'],e['reason'],opaque,actor=UUID(hex=e['actor']),session=UUID(hex=e['session']),battle=UUID(hex=e['battle']),processing_now=process)
                else:
                    x.release_engagement(slot,e['generation'],entity,pokemon,UUID(hex=e['actor']),UUID(hex=e['session']),e['now'],e['reason'],opaque,event_tick=e.get('event_tick'),processing_now=process)
            # P ack must see actual current P, never infer from consumed receipt.
            if k==P:
                now=x.db.execute('SELECT tick FROM clock WHERE id=1').fetchone()[0]
                require(x.pending_spawn_witness(e,opaque,serial,now=now) is not None,'no current committed P')
            elif k==B:
                row=x.db.execute('SELECT entity,pokemon,insert_serial,planned_tick,phase FROM generations WHERE slot=? AND generation=?',(slot,e['generation'])).fetchone()
                require(row is not None and tuple(row)[:4]==(e['entity'],e['pokemon'],serial,e['event_tick']) and row[4] in ('BOUND','TERMINAL','RETIRED'),'no exact committed B')
            elif k==CLAIM:
                require(x.engagement_witness(e,opaque,serial) is not None,'no current exact committed reservation')
            elif k==START:
                row=x.db.execute('SELECT slot,generation,actor,started_tick FROM battles WHERE battle=?',(e['battle'],)).fetchone()
                require(row is not None and tuple(row)==(slot,e['generation'],e['actor'],e['event_tick']),'no exact committed native start')
            elif k==TERM:
                row=x.db.execute('SELECT terminal_serial,terminal_context,terminal_tick,terminal_actor,terminal_session,terminal_battle,phase FROM generations WHERE slot=? AND generation=?',(slot,e['generation'])).fetchone()
                require(row is not None and tuple(row)[:6]==(serial,json.dumps(e,sort_keys=True,separators=(',',':')),e['event_tick'],e['actor'],e['session'],e['battle']) and row[6] in ('TERMINAL','RETIRED'),'no exact committed terminal')
            else:
                # The exact proof serial/context is idempotent durable historical
                # release; never derive a new release from a current idle state.
                pass
            current=x.db.execute('SELECT kind,context FROM proofs WHERE serial=?',(serial,)).fetchone()
            require(current is not None and tuple(current)==(k,ack.context),'native proof not durably committed')
            body=ack_body(k,serial,ack.context,sc,e);publish_ack(self.root,serial,body+b'\t'+hmac.digest(self._ack,body,'sha256').hex().encode()+b'\n')
        return 'ALREADY_DURABLE' if prior is not None else 'DURABLY_COMMITTED'
