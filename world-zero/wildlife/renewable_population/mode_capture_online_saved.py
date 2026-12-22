"""Online capture settlement is separate from stopped/restarted alpha evidence."""
from dataclasses import dataclass
from pathlib import Path
from hashlib import sha256
from uuid import UUID
import hmac,json,os,stat,zlib,struct
from cadence import Receipt,_digest,require
from fifty_scope import canonical as native_canonical
from saved_absence import canonical,need,hex64,_finger,roster,MAX_NBT,MAX_REGION
from mode_capture_saved_absence import (CaptureSnapshot,ModeCaptureSavedAbsenceAuthority,
    storage_roster,_read_evidence,SUCCESS,FAILURE,MISSED_SAVE,MISSED_REASON,REMOVAL,MISSED_REMOVAL)
MANIFEST='ORIGINS-STAGE33-MODE-CAPTURE-ONLINE-WORLD-EXPORT-V1'
STORE='ORIGINS-STAGE33-MODE-CAPTURE-ONLINE-STORE-SAVE-V1'
STAGE='ORIGINS-STAGE33-EXACT-NATIVE-REGISTRY-REVIEW-V1'
ONLINE_SUCCESS='NATIVE_CAPTURE_ONLINE_SAVE_ABSENCE'
ONLINE_FAILURE='NATIVE_CAPTURE_FAILURE_ONLINE_SAVE_ABSENCE'
ONLINE_MISS='NATIVE_CAPTURE_MISSED_ONLINE_SAVE_ABSENCE'
KINDS={ONLINE_SUCCESS:SUCCESS,ONLINE_FAILURE:FAILURE,ONLINE_MISS:MISSED_SAVE}
REASONS={'NATIVE_CAPTURE':ONLINE_SUCCESS,'NATIVE_CAPTURE_FAILED':ONLINE_FAILURE,MISSED_REASON:ONLINE_MISS}
IDS=('slot','generation','entity','pokemon','terminal_serial','reason','saved_tick','capture_actor','capture_session','ball_reservation')
@dataclass(frozen=True)
class OnlineSnapshot:
    snapshot:CaptureSnapshot;stores:tuple
@dataclass(frozen=True)
class OnlineRetirement:
    outcome:object;snapshot:OnlineSnapshot

class ModeCaptureOnlineSavedAuthority:
    def __init__(self,stopped,snapshot_key,store_key):
        require(type(stopped) is ModeCaptureSavedAbsenceAuthority and all(type(k) is bytes and len(k)==32 and any(k) for k in (snapshot_key,store_key)) and len(set(stopped.keys+(snapshot_key,store_key)))==6,'independent online export and actual native store keys')
        self.stopped=stopped;self.independent_keys=(snapshot_key,store_key)
        self.common=ModeCaptureSavedAbsenceAuthority(stopped.keys[0],snapshot_key,stopped.keys[2],stopped.keys[3])
    def review(self,kind,scope,e,x):
        if kind not in KINDS or type(x) is not OnlineSnapshot:return None
        try:return self._verify(kind,scope,e,x)
        except (ValueError,TypeError,KeyError,OSError,UnicodeError,OverflowError,zlib.error,struct.error):return None
    def _verify(self,kind,scope,e,x):
        need(e['settlement']=='ONLINE','not online settlement')
        s=x.snapshot;f,where,msha=self.common._verify(KINDS[kind],scope,e,s,permit_only=True,online=True,manifest_schema=MANIFEST)
        m=json.loads(s.manifest);live=m['liveSource'];need(set(live)=={'rootPathSha','rootDevice','rootInode','stageReviewSha','observedTick','durability'} and all(hex64(live[k]) for k in ('rootPathSha','stageReviewSha')) and all(type(live[k]) is str and live[k].isdigit() for k in ('rootDevice','rootInode')) and live['durability']=='FSYNC_FILE_AND_DIRECTORY_STABLE_READBACK' and type(live['observedTick']) is int and f['saved_tick']<=live['observedTick']<=e['now'],'wrong live filesystem attestation')
        common=dict(scope=scope.fields(),slot=f['slot'],generation=f['generation'],entity=f['entity'],pokemon=f['pokemon'],actor=f['capture_actor'],terminalSerial=f['terminal_serial'])
        if kind==ONLINE_SUCCESS:
            need(type(x.stores) is tuple and len(x.stores)==2 and s.followup==s.followup_tag==b'','two exact native same-owner save callbacks required')
            queued=None
            for store,(raw,tag) in zip(('PARTY','PC'),x.stores):
                need(type(raw) is bytes and len(raw)<8192 and type(tag) is bytes and hmac.compare_digest(tag,hmac.digest(self.independent_keys[1],raw,'sha256')),'wrong online store callback HMAC')
                d=json.loads(raw);need(native_canonical(d)==raw and set(d)==set(common)|{'schema','session','terminalTick','queuedTick','location','store','presence','serializedPrimarySha'} and all(d[k]==v for k,v in common.items()) and d['schema']==STORE and d['session']==f['capture_session'] and d['terminalTick']==f['terminal_tick'] and type(d['queuedTick']) is int and f['terminal_tick']<=d['queuedTick']<=f['saved_tick'] and d['location']==where and d['store']==store and d['presence']==('PRESENT' if where==store else 'ABSENT'),'wrong exact native store callback')
                if queued is None:queued=d['queuedTick']
                need(d['queuedTick']==queued,'different native owner store save batches')
                account=str(UUID(hex=f['capture_actor']));typ='playerpartystore' if store=='PARTY' else 'pcstore';path=f'pokemon/{typ}/{account[:2]}/{account}.dat'
                need(d['serializedPrimarySha']==m['storagePrimaries'][path],'actual native serialized primary differs from fsynced live primary')
            need(e['onlineStoreProof']==sha256(canonical([[raw.hex(),tag.hex()] for raw,tag in x.stores])).hexdigest(),'wrong actual store proof')
        else:
            need(x.stores==() and type(s.followup) is bytes and hmac.compare_digest(s.followup_tag,hmac.digest(self.stopped.keys[3],s.followup,'sha256')),'wrong actual removal seal')
            d=json.loads(s.followup);need(native_canonical(d)==s.followup and set(d)==set(common)|{'schema','session','observedTick','removed','noOwnedReadbackSha'} and all(d[k]==v for k,v in common.items()) and d['schema']==(MISSED_REMOVAL if kind==ONLINE_MISS else REMOVAL) and d['session']==f['capture_session'] and d['removed']=='ORIGINAL_DISCARDED' and hex64(d['noOwnedReadbackSha']) and type(d['observedTick']) is int and f['terminal_tick']<=d['observedTick']<f['saved_tick'] and e['actualNativeRemovalProof']==sha256(s.followup+s.followup_tag).hexdigest(),'wrong online failed/missed removal evidence')
        ctx=_digest([kind,scope.fields(),dict(e)])
        return Receipt(_digest([MANIFEST,msha,m['flush'],ctx]),ctx)

def _fsync_dir(path):
    fd=os.open(path,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:os.fsync(fd)
    finally:os.close(fd)

def _copy_stable(src,dst,limit):
    fd=os.open(src,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        before=os.fstat(fd);need(stat.S_ISREG(before.st_mode) and before.st_uid==os.geteuid() and 0<before.st_size<=limit,'unsafe live primary')
        os.fsync(fd);digest=sha256();dst.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
        with dst.open('xb') as out:
            while True:
                chunk=os.read(fd,1<<20)
                if not chunk:break
                digest.update(chunk);out.write(chunk)
            out.flush();os.fsync(out.fileno())
        need(_finger(os.fstat(fd))==_finger(before)==_finger(src.stat()),'live file changed during fsynced readback')
        _fsync_dir(src.parent);_fsync_dir(dst.parent)
        return digest.hexdigest(),_finger(before)
    finally:os.close(fd)

def export_live(online,scope,live,output,receipt_root,flush_serial,stage_raw,stage_tag,stage_key,observed):
    """Independent exporter; live files are only read/fsynced, never written or restarted."""
    need(type(online) is ModeCaptureOnlineSavedAuthority and type(stage_key) is bytes and len(stage_key)==32 and stage_key not in online.stopped.keys+online.independent_keys and hmac.compare_digest(stage_tag,hmac.digest(stage_key,stage_raw,'sha256')),'exact independent native stage seal required')
    need(type(live) is type(Path()) and live.is_absolute() and live.resolve(strict=True)==live and type(output) is type(Path()) and output.is_absolute() and not output.exists() and output.parent.resolve(strict=True)==output.parent and live not in output.parents,'separate private live export root')
    schema,stage=json.loads(stage_raw);sc=scope.fields();base={k:v for k,v in sc.items() if k!='modeSchema'};root=live.stat()
    need(native_canonical([schema,stage])==stage_raw and schema==STAGE and set(stage)=={'scope','rootPathSha','rootDevice','rootInode','orderedEnabled','issuedTick','expiresTick'} and stage['scope']==base and stage['rootPathSha']==sha256(str(live).encode()).hexdigest() and stage['rootDevice']==str(root.st_dev) and stage['rootInode']==str(root.st_ino) and type(observed) is int and stage['issuedTick']<=observed<=stage['expiresTick']<=stage['issuedTick']+1200,'wrong actual stage/live-root review')
    f,flush=_read_evidence(receipt_root,flush_serial,'NATIVE_CAPTURE_SAVE_FLUSH',sc,online.stopped.keys[0]);need(stage['issuedTick']<=f['saved_tick']<=observed,'flush outside native stage review')
    regions=roster(live);storage=storage_roster(live);output.mkdir(mode=0o700);pins={};hashes={}
    for n in sorted({'level.dat'}|regions|set(storage.values())):
        hashes[n],pins[n]=_copy_stable(live/n,output/n,MAX_REGION if n in regions else MAX_NBT)
    need(roster(live)==regions and storage_roster(live)==storage and all(_finger((live/n).stat())==p for n,p in pins.items()) and (live.stat().st_dev,live.stat().st_ino)==(root.st_dev,root.st_ino) and not any(p.name.startswith('level') and p.name.endswith('.dat') and p.name!='level.dat' for p in live.iterdir()),'live source changed or save in progress')
    for base in (live,output):
        for n in sorted(pins):
            parent=(base/n).parent
            while parent!=base:
                _fsync_dir(parent);parent=parent.parent
        _fsync_dir(base)
    _fsync_dir(output.parent)
    manifest=canonical(dict(schema=MANIFEST,scope=sc,flush=flush_serial,fields=f,levelSha256=hashes['level.dat'],entityRegions={n:hashes[n] for n in regions},storagePrimaries={n:hashes[n] for n in storage.values()},liveSource=dict(rootPathSha=stage['rootPathSha'],rootDevice=stage['rootDevice'],rootInode=stage['rootInode'],stageReviewSha=sha256(stage_raw+stage_tag).hexdigest(),observedTick=observed,durability='FSYNC_FILE_AND_DIRECTORY_STABLE_READBACK')))
    return manifest,hmac.digest(online.independent_keys[0],manifest,'sha256')

def retire_online_from_spool(pop,slot,generation,root,receipt_root,manifest,manifest_tag,flush_serial,followups,retirement_key):
    """Actual online filesystem export + immutable independent native callback source files."""
    from capture_generation_scope import ModePopulation,OutcomeEnvelope,OUTCOME
    require(type(pop) is ModePopulation and pop.outcomes is not None and type(pop.outcomes.capture_online) is ModeCaptureOnlineSavedAuthority and type(retirement_key) is bytes and hmac.compare_digest(retirement_key,pop.outcomes.keys[2]),'exact separate online retirement signer')
    authority=pop.outcomes.capture_online;pop.capture_mode_witness(slot,generation)
    with pop._lock:
        pop._stable();r=pop._slot(pop.db,slot);g=pop.db.execute('SELECT * FROM generations WHERE slot=? AND generation=?',(slot,generation)).fetchone()
        require(g is not None and r['generation']==generation and g['phase']==r['state']=='TERMINAL' and g['terminal_kind'] in REASONS,'no retained online capture terminal')
        kind=REASONS[g['terminal_kind']];sc=pop.scope_fields;m=json.loads(manifest)
        f,flush=_read_evidence(receipt_root,flush_serial,'NATIVE_CAPTURE_SAVE_FLUSH',sc,authority.stopped.keys[0]);require(f==m['fields'] and f['terminal_tick']==g['terminal_tick'],'wrong actual online flush')
        success=kind==ONLINE_SUCCESS;now=max(m['liveSource']['observedTick'],pop.db.execute('SELECT tick FROM clock WHERE id=1').fetchone()[0]);stores=();follow=tag=b''
        if success:
            require(type(followups) is tuple and len(followups)==2,'two actual store callbacks')
            stores=tuple(_read_evidence(receipt_root,n,'NATIVE_CAPTURE_ONLINE_STORE_SAVE',sc,authority.independent_keys[1]) for n in followups)
            where=json.loads(stores[0][0])['location'];proof=sha256(canonical([[raw.hex(),tag.hex()] for raw,tag in stores])).hexdigest()
        else:
            require(type(followups) is tuple and len(followups)==1,'one exact actual removal')
            follow,tag=_read_evidence(receipt_root,followups[0],'EXACT_MISSED_ORIGINAL_REMOVAL' if kind==ONLINE_MISS else 'EXACT_RELEASED_ORIGINAL_REMOVAL',sc,authority.stopped.keys[3]);where='ABSENT';proof=sha256(follow+tag).hexdigest()
        storage=sha256(canonical([MANIFEST,sc,{k:f[k] for k in IDS},m['storagePrimaries'],where])).hexdigest();absence=sha256(manifest+manifest_tag).hexdigest()
        x=OnlineSnapshot(CaptureSnapshot(root,flush,manifest,manifest_tag,follow,tag),stores);e=pop._context(r,now,saved_tick=f['saved_tick'],reason=g['terminal_kind'],terminal_serial=g['terminal_serial'],settlement='ONLINE',savedAbsenceProof=absence,**({'ownedStorageProof':storage,'onlineStoreProof':proof} if success else {'noOwnedStorageProof':storage,'actualNativeRemovalProof':proof}))
        require(authority.review(kind,pop.scope,e,x) is not None,'actual fsynced online capture evidence refused')
        opaque=OnlineRetirement(OutcomeEnvelope(hmac.digest(retirement_key,native_canonical([OUTCOME,kind,sc,e]),'sha256')),x)
        return pop.confirm_online_capture_absence(slot,generation,UUID(hex=g['entity']),UUID(hex=g['pokemon']),now,f['saved_tick'],storage,proof,absence,opaque)

def compact_retired_audit(pop,term,output,manifest,manifest_tag,flush,followups,due,retirement_key,expected_kind):
    """Keep actual signed manifest/terminal audit, remove ONLY our duplicate live export.
    The independently read actual world and immutable native receipts are never altered.
    A crash/failure before durable compact audit leaves the accepted full export intact.
    """
    import shutil
    require(type(output) is type(Path()) and output.is_absolute() and output.resolve(strict=True)==output and output.name=='world' and stat.S_IMODE(output.stat().st_mode)==0o700 and output.stat().st_uid==os.geteuid(),'own private temporary accepted export required')
    parent=output.parent;snapshot=output.stat();need((parent/'manifest.json').read_bytes()==manifest and (parent/'manifest.hmac').read_bytes()==manifest_tag,'durable actual manifest must precede retirement compaction')
    require(type(retirement_key) is bytes and hmac.compare_digest(retirement_key,pop.outcomes.keys[2]),'exact independent retirement audit key')
    with pop._lock:
        pop._stable();g=pop.db.execute("SELECT * FROM generations WHERE terminal_serial=?",(term,)).fetchone()
        require(g is not None and g['phase']=='RETIRED' and g['terminal_serial']==term and g['retire_serial'] is not None,'actual durable terminal retirement first')
        proof=pop.db.execute('SELECT kind,context FROM proofs WHERE serial=?',(g['retire_serial'],)).fetchone()
        require(proof is not None and proof['kind']==expected_kind,'exact committed online receipt kind')
        r=pop._slot(pop.db,g['slot']);require(r['state']=='COOLDOWN' and r['generation']==g['generation'] and r['due']==due,'actual committed exact cooldown')
        doc=dict(schema='ORIGINS-STAGE33-ONLINE-RETIREMENT-COMPACT-AUDIT-V1',scope=pop.scope_fields,slot=g['slot'],generation=g['generation'],entity=g['entity'],pokemon=g['pokemon'],reason=g['terminal_kind'],terminalSerial=term,retireSerial=g['retire_serial'],receiptKind=proof['kind'],receiptContext=proof['context'],savedTick=g['retire_saved_tick'],retiredTick=g['retired_tick'],due=due,manifestSha=sha256(manifest+manifest_tag).hexdigest(),nativeFlush=flush,nativeFollowups=list(followups))
        raw=canonical(doc);tag=hmac.digest(retirement_key,raw,'sha256')
    for name,data in (('retirement.json',raw),('retirement.hmac',tag)):
        fd=os.open(parent/name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
        with os.fdopen(fd,'wb') as sink:sink.write(data);sink.flush();os.fsync(sink.fileno())
    _fsync_dir(parent)
    need(output.resolve(strict=True)==output and (output.stat().st_dev,output.stat().st_ino)==(snapshot.st_dev,snapshot.st_ino),'temporary export identity changed before cleanup')
    shutil.rmtree(output);_fsync_dir(parent)
    return parent

def drain_online_captures(pop,live,export_parent,receipt_root,stage_raw,stage_tag,stage_key,observed,retirement_key,*,limit=8):
    """Bounded independently signed evidence-source pump, no game launch.

    Actual live file copy happens only for a retained exact terminal and a
    complete native callback pair or exact released-original removal. No
    evidence file is removed; a failed disposable export is not a retirement.
    The caller supplies current independent stage review, not generic approval.
    """
    from capture_generation_scope import ModePopulation
    from fifty_spawn_worker import root_safe
    from saved_absence import read as source_read
    import tempfile,shutil
    require(type(pop) is ModePopulation and pop.outcomes is not None and type(pop.outcomes.capture_online) is ModeCaptureOnlineSavedAuthority and type(limit) is int and 1<=limit<=32,'bounded exact online capture source pump')
    root_safe(receipt_root);root_safe(export_parent);a=pop.outcomes.capture_online
    with pop._lock:
        pop._stable();terms={r['terminal_serial']:dict(r) for r in pop.db.execute("SELECT * FROM generations WHERE phase='TERMINAL' AND mode='CAPTURE_ONLY'") if r['terminal_kind'] in REASONS}
    require(len(terms)<=50,'bounded retained capture terminals')
    evidence={k:dict(flush=[],store={},removal=[]) for k in terms};seen=0
    for p in receipt_root.glob('*.receipt'):
        seen+=1;require(seen<=8192,'bounded immutable native evidence source')
        try:
            doc=json.loads(source_read(receipt_root,p.name,8192));kind=doc.get('kind');f=doc.get('fields',{});term=f.get('terminal_serial') if kind=='NATIVE_CAPTURE_SAVE_FLUSH' else f.get('terminalSerial')
            if term not in terms:continue
            g=terms[term];expected=(g['slot'],g['generation'],g['entity'],g['pokemon'])
            if tuple(f.get(k) for k in ('slot','generation' ,'entity','pokemon'))!=expected:continue
            out=evidence[term]
            if kind=='NATIVE_CAPTURE_SAVE_FLUSH':
                native,_=_read_evidence(receipt_root,p.stem,kind,pop.scope_fields,a.stopped.keys[0])
                if native['terminal_tick']==g['terminal_tick'] and native['reason']==g['terminal_kind'] and native['saved_tick']<=observed:out['flush'].append((native['saved_tick'],p.stem))
            elif kind=='NATIVE_CAPTURE_ONLINE_STORE_SAVE' and g['terminal_kind']=='NATIVE_CAPTURE':
                raw,_=_read_evidence(receipt_root,p.stem,kind,pop.scope_fields,a.independent_keys[1]);q=json.loads(raw)
                if q['terminalTick']==g['terminal_tick'] and q['store'] in ('PARTY','PC') and type(q['queuedTick']) is int:
                    out['store'].setdefault(q['queuedTick'],{}).setdefault(q['store'],[]).append(p.stem)
            elif kind==('EXACT_MISSED_ORIGINAL_REMOVAL' if g['terminal_kind']==MISSED_REASON else 'EXACT_RELEASED_ORIGINAL_REMOVAL') and g['terminal_kind']!='NATIVE_CAPTURE':
                raw,_=_read_evidence(receipt_root,p.stem,kind,pop.scope_fields,a.stopped.keys[3]);q=json.loads(raw)
                if type(q['observedTick']) is int:out['removal'].append((q['observedTick'],p.stem))
        except (ValueError,TypeError,KeyError,OSError,UnicodeError,OverflowError):continue
    applied=[];held=[];attempts=0
    for term,g in sorted(terms.items(),key=lambda item:(item[1]['terminal_tick'],item[0])):
        out=evidence[term]
        if not out['flush']:continue
        for tick,fs in sorted(out['flush'],reverse=True)[:1]:
            follow=[]
            if g['terminal_kind']=='NATIVE_CAPTURE':
                for queued,by in sorted(out['store'].items(),reverse=True):
                    if queued<=tick and set(by)=={'PARTY','PC'}:
                        for p in sorted(by['PARTY'])[:4]:
                            for q in sorted(by['PC'])[:4]:follow.append((p,q))
            else:follow=[(rs,) for t,rs in sorted(out['removal'],reverse=True) if t<tick]
            if not follow:continue
            if attempts>=limit:break
            attempts+=1;temp=Path(tempfile.mkdtemp(prefix='online-',dir=export_parent));final=temp/'world';success=False
            try:
                m,mt=export_live(a,pop.scope,live,final,receipt_root,fs,stage_raw,stage_tag,stage_key,observed)
                for name,data in (('manifest.json',m),('manifest.hmac',mt)):
                    fd=os.open(temp/name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
                    with os.fdopen(fd,'wb') as proof:
                        proof.write(data);proof.flush();os.fsync(proof.fileno())
                _fsync_dir(temp);_fsync_dir(export_parent)
                for batch in follow[:32]:
                    try:
                        due=retire_online_from_spool(pop,g['slot'],g['generation'],final,receipt_root,m,mt,fs,batch,retirement_key)
                        success=True;applied.append((term,due,str(temp),sha256(m+mt).hexdigest()))
                        compact_retired_audit(pop,term,final,m,mt,fs,batch,due,retirement_key,REASONS[g['terminal_kind']]);break
                    except (ValueError,TypeError,KeyError,OSError,UnicodeError,OverflowError,RuntimeError) as denied:
                        held.append((term,('retired; compact cleanup held: ' if success else '')+str(denied)[:160]))
                        if success:break
            except (ValueError,TypeError,KeyError,OSError,UnicodeError,OverflowError,RuntimeError) as denied:held.append((term,str(denied)[:160]))
            finally:
                if not success:shutil.rmtree(temp);_fsync_dir(export_parent)
    return dict(applied=tuple(applied),held=tuple(held),attempted=attempts)
