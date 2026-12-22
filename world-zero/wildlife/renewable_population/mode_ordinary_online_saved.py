"""Distinct live-world ordinary defeat retirement; no capture, stock or restart."""
from dataclasses import dataclass
from pathlib import Path
from uuid import UUID
from hashlib import sha256
import hmac,json,os,stat,tempfile,shutil,zlib,struct
from cadence import Receipt,_digest,require
from fifty_scope import canonical as wire
from saved_absence import SavedAbsenceAuthority,SnapshotInput,canonical,need,hex64,read,roster,MAX_REGION,MAX_NBT,_finger
from mode_ordinary_saved_absence import ModeOrdinarySavedAbsenceAuthority,DOMAIN
from mode_capture_online_saved import STAGE,_copy_stable,_fsync_dir,compact_retired_audit
KIND='NATIVE_TERMINAL_ONLINE_SAVE_ABSENCE'
MANIFEST='ORIGINS-STAGE33-MODE-ORDINARY-ONLINE-WORLD-EXPORT-V1'
@dataclass(frozen=True)
class OnlineRetirement:
    outcome:object;snapshot:SnapshotInput
class ModeOrdinaryOnlineSavedAuthority(SavedAbsenceAuthority):
    _manifest=MANIFEST;_kind=KIND;_online=True
    def __init__(self,stopped,snapshot_key):
        from capture_generation_scope import CaptureStageScope
        require(type(stopped) is ModeOrdinarySavedAbsenceAuthority and type(snapshot_key) is bytes and len(snapshot_key)==32 and any(snapshot_key) and snapshot_key not in stopped.keys,'separate online ordinary exporter')
        super().__init__(stopped.keys[0],snapshot_key);self.stopped=stopped;self._scope_type=CaptureStageScope;self._domain=DOMAIN;self.independent_keys=(snapshot_key,)
    def review(self,kind,scope,e,x):
        from capture_generation_scope import ORDINARY
        if kind!=KIND or type(scope) is not self._scope_type or type(e) is not dict or e.get('mode')!=ORDINARY or any(e.get(k) is not None for k in ('capture_actor','capture_session','ball_reservation')):return None
        try:
            m=json.loads(x.manifest);live=m['liveSource'];need(set(live)=={'rootPathSha','rootDevice','rootInode','stageReviewSha','observedTick','durability'} and all(hex64(live[k]) for k in ('rootPathSha','stageReviewSha')) and all(type(live[k]) is str and live[k].isdigit() for k in ('rootDevice','rootInode')) and live['durability']=='FSYNC_FILE_AND_DIRECTORY_STABLE_READBACK' and type(live['observedTick']) is int and e['saved_tick']<=live['observedTick']<=e['now'],'invalid actual live ordinary export')
            return self._verify(scope,e,x)
        except (ValueError,TypeError,KeyError,AttributeError,OSError,UnicodeError,OverflowError,zlib.error,struct.error):return None

def read_flush(a,scope,root,serial):
    from fifty_spawn_worker import root_safe
    before=root_safe(root);need(hex64(serial),'exact native ordinary flush serial');p=root/(serial+'.receipt');st=p.lstat()
    need(stat.S_IMODE(st.st_mode)==0o600 and st.st_nlink==1,'private immutable actual native flush')
    raw=read(root,p.name,8192);d=json.loads(raw);need(_finger(p.lstat())==_finger(st) and (root.stat().st_dev,root.stat().st_ino)==(before.st_dev,before.st_ino) and wire(d)==raw and set(d)=={'kind','scope','fields','nativeTag','regionalPayload','regionalTag','ballPayload','ballTag'} and d['kind']=='NATIVE_SAVE_FLUSH' and d['scope']==scope.fields() and all(d[k] is None for k in ('regionalPayload','regionalTag','ballPayload','ballTag')),'wrong native ordinary flush')
    f=d['fields'];ctx=_digest(['NATIVE_SAVE_FLUSH',scope.fields(),f]);want=sha256((DOMAIN+'\x00'+ctx).encode()).hexdigest();body='\t'.join((DOMAIN,want,ctx,str(f['saved_tick']))).encode();tag=bytes.fromhex(d['nativeTag'])
    need(want==serial and hmac.compare_digest(tag,body+b'\t'+hmac.digest(a._flush,body,'sha256').hex().encode()+b'\n'),'wrong exact actual ordinary flush signature')
    return f,tag

def export_live(a,scope,live,output,spool,serial,stage_raw,stage_tag,stage_key,observed):
    need(type(a) is ModeOrdinaryOnlineSavedAuthority and type(stage_key) is bytes and len(stage_key)==32 and stage_key not in a.stopped.keys+a.independent_keys and hmac.compare_digest(stage_tag,hmac.digest(stage_key,stage_raw,'sha256')),'independent actual stage seal')
    need(type(live) is type(Path()) and live.is_absolute() and live.resolve(strict=True)==live and type(output) is type(Path()) and output.is_absolute() and not output.exists() and output.parent.resolve(strict=True)==output.parent and live not in output.parents,'separate private live export')
    schema,s=json.loads(stage_raw);sc=scope.fields();root=live.stat();need(wire([schema,s])==stage_raw and schema==STAGE and set(s)=={'scope','rootPathSha','rootDevice','rootInode','orderedEnabled','issuedTick','expiresTick'} and s['scope']=={k:v for k,v in sc.items() if k!='modeSchema'} and s['rootPathSha']==sha256(str(live).encode()).hexdigest() and s['rootDevice']==str(root.st_dev) and s['rootInode']==str(root.st_ino) and type(observed) is int and s['issuedTick']<=observed<=s['expiresTick']<=s['issuedTick']+1200,'wrong actual ordinary live stage')
    f,flush=read_flush(a,scope,spool,serial);need(s['issuedTick']<=f['saved_tick']<=observed,'ordinary flush outside review')
    regions=roster(live);output.mkdir(mode=0o700);pins={};hashes={}
    for n in sorted(regions|{'level.dat'}):hashes[n],pins[n]=_copy_stable(live/n,output/n,MAX_REGION if n in regions else MAX_NBT)
    need(roster(live)==regions and all(_finger((live/n).stat())==p for n,p in pins.items()) and (live.stat().st_dev,live.stat().st_ino)==(root.st_dev,root.st_ino) and not any(p.name.startswith('level') and p.name.endswith('.dat') and p.name!='level.dat' for p in live.iterdir()),'ordinary source changed/save ongoing')
    for base in (live,output):
        for n in sorted(pins):
            parent=(base/n).parent
            while parent!=base:_fsync_dir(parent);parent=parent.parent
        _fsync_dir(base)
    _fsync_dir(output.parent)
    m=canonical(dict(schema=MANIFEST,scope=sc,flush=serial,fields=f,levelSha256=hashes['level.dat'],entityRegions={n:hashes[n] for n in regions},liveSource=dict(rootPathSha=s['rootPathSha'],rootDevice=s['rootDevice'],rootInode=s['rootInode'],stageReviewSha=sha256(stage_raw+stage_tag).hexdigest(),observedTick=observed,durability='FSYNC_FILE_AND_DIRECTORY_STABLE_READBACK')))
    return SnapshotInput(output,flush,m,hmac.digest(a._snapshot,m,'sha256'))

def retire(pop,x,key):
    from capture_generation_scope import ModePopulation,OutcomeEnvelope,OUTCOME,ORDINARY
    require(type(pop) is ModePopulation and pop.outcomes is not None and type(pop.outcomes.ordinary_online) is ModeOrdinaryOnlineSavedAuthority and hmac.compare_digest(key,pop.outcomes.keys[2]),'exact separate online ordinary retirement signer')
    with pop._lock:
        pop._stable();m=json.loads(x.manifest);f=m['fields'];r=pop._slot(pop.db,f['slot']);g=pop.db.execute('SELECT * FROM generations WHERE slot=? AND generation=?',(f['slot'],f['generation'])).fetchone()
        require(g is not None and g['phase']==r['state']=='TERMINAL' and g['mode']==r['mode']==ORDINARY and g['terminal_kind']==r['terminal_kind']=='NATIVE_PVW_DEFEAT' and g['terminal_serial']==f['terminal_serial'] and g['terminal_tick']==f['terminal_tick'],'exact ordinary native defeat required')
        now=max(m['liveSource']['observedTick'],pop.db.execute('SELECT tick FROM clock WHERE id=1').fetchone()[0])
        e=pop._context(r,now,saved_tick=f['saved_tick'],reason=g['terminal_kind'],terminal_serial=g['terminal_serial'])
        require(pop.outcomes.ordinary_online.review(KIND,pop.scope,e,x) is not None,'actual live ordinary save absence refused')
        tag=hmac.digest(key,wire([OUTCOME,KIND,pop.scope_fields,e]),'sha256')
        return pop.confirm_online_ordinary_absence(f['slot'],f['generation'],UUID(hex=f['entity']),UUID(hex=f['pokemon']),now,f['saved_tick'],OnlineRetirement(OutcomeEnvelope(tag),x))

def drain(pop,live,export_parent,spool,stage_raw,stage_tag,stage_key,observed,retirement_key,*,limit=8):
    from capture_generation_scope import ModePopulation
    from fifty_spawn_worker import root_safe
    require(type(pop) is ModePopulation and pop.outcomes is not None and type(pop.outcomes.ordinary_online) is ModeOrdinaryOnlineSavedAuthority and type(limit) is int and 1<=limit<=32,'bounded independent ordinary online source pump')
    root_safe(spool);root_safe(export_parent);a=pop.outcomes.ordinary_online
    with pop._lock:
        pop._stable();terms={r['terminal_serial']:dict(r) for r in pop.db.execute("SELECT * FROM generations WHERE phase='TERMINAL' AND mode='ORDINARY_PVW' AND terminal_kind='NATIVE_PVW_DEFEAT'")}
    require(len(terms)<=50,'bounded retained ordinary terminals')
    candidates={};seen=0
    for p in spool.glob('*.receipt'):
        seen+=1;require(seen<=8192,'bounded native evidence directory')
        try:
            d=json.loads(read(spool,p.name,8192));f=d.get('fields',{});ts=f.get('terminal_serial')
            if d.get('kind')!='NATIVE_SAVE_FLUSH' or ts not in terms:continue
            f,_=read_flush(a,pop.scope,spool,p.stem);g=terms[ts];tick=f['saved_tick']
            need(tuple(f[k] for k in ('slot','generation','entity','pokemon','terminal_tick'))==tuple(g[k] for k in ('slot','generation','entity','pokemon','terminal_tick')) and f['reason']=='NATIVE_PVW_DEFEAT' and g['terminal_tick']<tick<=observed,'foreign ordinary terminal')
            if ts not in candidates or candidates[ts][0]<tick:candidates[ts]=(tick,p.stem)
        except (ValueError,TypeError,KeyError,OSError,UnicodeError,OverflowError):continue
    applied=[];held=[]
    for ts,(tick,serial) in sorted(candidates.items(),key=lambda q:(terms[q[0]]['terminal_tick'],q[0]))[:limit]:
        temp=Path(tempfile.mkdtemp(prefix='ordinary-online-',dir=export_parent));output=temp/'world';ok=False
        try:
            x=export_live(a,pop.scope,live,output,spool,serial,stage_raw,stage_tag,stage_key,observed)
            for name,data in (('manifest.json',x.manifest),('manifest.hmac',x.tag)):
                fd=os.open(temp/name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
                with os.fdopen(fd,'wb') as proof:proof.write(data);proof.flush();os.fsync(proof.fileno())
            _fsync_dir(temp);_fsync_dir(export_parent)
            due=retire(pop,x,retirement_key);ok=True;applied.append((ts,due,str(temp),sha256(x.manifest+x.tag).hexdigest()))
            compact_retired_audit(pop,ts,output,x.manifest,x.tag,serial,(),due,retirement_key,KIND)
        except (ValueError,TypeError,KeyError,OSError,UnicodeError,OverflowError,RuntimeError) as denied:held.append((ts,('retired; compact cleanup held: ' if ok else '')+str(denied)[:160]))
        finally:
            if not ok:shutil.rmtree(temp);_fsync_dir(export_parent)
    return dict(applied=tuple(applied),held=tuple(held))
