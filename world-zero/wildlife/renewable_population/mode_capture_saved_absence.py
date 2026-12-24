"""Exact stopped native world and complete primary Cobblemon storage review for capture V2.
No native launch, deletion, restart attestation, signer, item grant or refund.
"""
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from uuid import UUID
import hmac,json,os,re,stat,zlib,struct
from cadence import Receipt,_digest
from fifty_scope import canonical as native_canonical
from saved_absence import (canonical,hex32,hex64,read,roster,region_scan,MAX_REGION,MAX_NBT,
                           need,field,decode,_finger,Refused)
from capture_save_artifact import exact,mon_id,slots
DOMAIN='ORIGINS-STAGE33-MODE-CAPTURE-NATIVE-SAVE-FLUSH-V2'
MANIFEST='ORIGINS-STAGE33-MODE-CAPTURE-STOPPED-WORLD-EXPORT-V2'
RESTART='ORIGINS-STAGE33-MODE-CAPTURE-RESTART-READBACK-V2'
RESTART_PERMIT='ORIGINS-STAGE33-MODE-CAPTURE-RESTART-PERMIT-V2'
REMOVAL='ORIGINS-STAGE33-MODE-CAPTURE-RELEASED-ORIGINAL-REMOVAL-V2'
SUCCESS='NATIVE_CAPTURE_SAVE_ABSENCE';FAILURE='NATIVE_CAPTURE_FAILURE_SAVE_ABSENCE'
from mode_capture_missed_return import SAVE as MISSED_SAVE,REASON as MISSED_REASON,REMOVAL as MISSED_REMOVAL
@dataclass(frozen=True)
class CaptureSnapshot:
    root:Path;flush:bytes;manifest:bytes;tag:bytes
    followup:bytes;followup_tag:bytes # actual restart read-back or release removal; independently keyed
@dataclass(frozen=True)
class CaptureRetirement:
    outcome:object;snapshot:CaptureSnapshot

def exact_entity_region(root,rel,aliases,expected):
    """Stock shutdown legitimately creates stable zero-byte region placeholders.
    Exact full manifest pin still required; an empty roster alone never suffices."""
    path=root/rel
    need(path.resolve(strict=True)==path,'unsafe capture entity region path')
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
    try:
        before=os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and before.st_uid==os.geteuid() and before.st_nlink==1 and 0<=before.st_size<=MAX_REGION,'unsafe capture entity region')
        with os.fdopen(os.dup(fd),'rb') as stream:raw=stream.read(MAX_REGION+1)
        pin=_finger(before)
        need(len(raw)==before.st_size and pin==_finger(os.fstat(fd))==_finger(path.lstat()) and sha256(raw).hexdigest()==expected,'changed native entity region')
        if not raw:return 0,0,pin
        chunks,count=region_scan(raw,rel,aliases);return chunks,count,pin
    finally:os.close(fd)

def storage_roster(root):
    out={}
    for kind in ('playerpartystore','pcstore'):
        base=root/'pokemon'/kind
        need(base.resolve(strict=True)==base and base.is_dir() and base.stat().st_uid==os.geteuid(),'private native storage directory required')
        for prefix in sorted(base.iterdir()):
            need(prefix.resolve(strict=True)==prefix and prefix.is_dir() and prefix.stat().st_uid==os.geteuid() and re.fullmatch('[0-9a-f]{2}',prefix.name),'unknown native storage directory')
            for p in prefix.iterdir():
                need(p.resolve(strict=True)==p and p.is_file() and p.stat().st_uid==os.geteuid(),'unsafe storage file')
                m=re.fullmatch(r'([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\.dat(?:\.old)?',p.name)
                need(m is not None and m.group(1)[:2]==prefix.name,'unexpected native storage or unfinished save')
                if p.name.endswith('.old'):continue # normal historical native backup is not a current primary
                account=UUID(m.group(1)).hex;need(account!='0'*32,'zero native storage account')
                k=(account,kind);need(k not in out,'duplicate native primary path');out[k]=p.relative_to(root).as_posix()
                need(len(out)<=8192,'unbounded native storage roster')
    need(out,'empty native primary roster')
    return out

def members(raw,kind):
    data=decode(raw)
    if kind=='playerpartystore':
        need(field(data,'SlotCount',3)==6,'wrong native party capacity')
        return [('PARTY',d) for d in slots(data,6,('SlotCount',)).values()]
    count=field(data,'BoxCount',2);need(1<=count<=333 and field(data,'BoxCountLocked',1) in (0,1),'wrong native PC capacity')
    need(field(data,'UnlockedWallpapers',9)[0] in (0,8) and field(data,'UnseenWallpapers',9)[0] in (0,8),'wrong wallpaper metadata')
    rows=[('BACKUP',d) for d in slots(field(data,'BackupStore',10),10_000,required=True).values()];boxes={}
    for name,v in data.items():
        if name in ('BoxCount','BoxCountLocked','BackupStore','UnlockedWallpapers','UnseenWallpapers'):continue
        m=re.fullmatch(r'Box(0|[1-9][0-9]{0,3})',name);need(m is not None,'unknown native PC field')
        i=int(m[1]);need(i<count,'native box out of range');box=exact(v,10);field(box,'BoxWallpaper',8)
        if 'BoxName' in box:field(box,'BoxName',8)
        boxes[i]=slots(box,30,('BoxName','BoxWallpaper'))
    need(set(boxes)==set(range(count)),'missing native PC box')
    return rows+[('PC',d) for i in range(count) for d in boxes[i].values()]

def verify_member(d,e,loc):
    need(loc in ('PARTY','PC') and field(d,'Species',8)==e['species'] and field(d,'FormId',8)=='normal'
      and field(d,'Level',3)==e['level'] and field(d,'CaughtBall',8)=='cobblemon:poke_ball'
      and field(d,'PokemonOriginalTrainerType',8)=='PLAYER' and field(d,'PokemonOriginalTrainer',8)==str(UUID(hex=e['capture_actor'])),'wrong exact saved native captured original')
    if 'PokemonData' in d:
        code,properties=field(d,'PokemonData',9);need(code in (0,8) and all(x.code==8 for x in properties)
         and not any(re.search(r'(?i)(?:^|\W)(?:uncatchable|battleclone)(?:$|\W)',x.value) for x in properties),'saved original is flagged or ambiguous')

class ModeCaptureSavedAbsenceAuthority:
    def __init__(self,flush,snapshot,restart,removal):
        self.keys=(flush,snapshot,restart,removal)
        if not all(type(k) is bytes and len(k)==32 and any(k) for k in self.keys) or len(set(self.keys))!=4:raise ValueError('four separate capture save keys required')
    def review(self,kind,scope,e,x):
        from capture_generation_scope import CaptureStageScope
        if type(scope) is not CaptureStageScope or kind not in (SUCCESS,FAILURE,MISSED_SAVE) or type(x) is not CaptureSnapshot:return None
        try:return self._verify(kind,scope,e,x)
        except (ValueError,TypeError,KeyError,OSError,UnicodeError,OverflowError,zlib.error,struct.error):return None
    def _verify(self,kind,scope,e,x,*,permit_only=False,online=False,manifest_schema=MANIFEST):
        success=kind==SUCCESS;missed=kind==MISSED_SAVE;reason='NATIVE_CAPTURE' if success else MISSED_REASON if missed else 'NATIVE_CAPTURE_FAILED';sc=scope.fields()
        need(e['mode']=='CAPTURE_ONLY' and e['reason']==reason,'wrong capture mode/terminal')
        need(type(x.manifest) is bytes and 0<len(x.manifest)<4_000_000 and type(x.tag) is bytes and hmac.compare_digest(hmac.digest(self.keys[1],x.manifest,'sha256'),x.tag),'wrong independent stopped export seal')
        m=json.loads(x.manifest);need(canonical(m)==x.manifest and set(m)==({'schema','scope','flush','fields','levelSha256','entityRegions','storagePrimaries'}|({'liveSource'} if online else set())),'wrong capture stopped manifest')
        need(m['schema']==manifest_schema and m['scope']==sc and hex64(m['levelSha256']),'wrong exact capture export scope')
        f=m['fields'];ids=('slot','generation','entity','pokemon','terminal_serial','reason','saved_tick','capture_actor','capture_session','ball_reservation')
        need(set(f)==set(ids)|{'terminal_tick','boot'} and all(f[k]==e[k] for k in ids),'wrong capture original/terminal identity')
        need(all(hex32(f[k]) for k in ('entity','pokemon','boot','capture_actor','capture_session','ball_reservation')) and hex64(f['terminal_serial']) and type(f['terminal_tick']) is int and type(f['saved_tick']) is int and 0<=f['terminal_tick']<f['saved_tick']<=e['now'],'wrong capture saved clock')
        need(len({f[k] for k in ('entity','pokemon','boot','capture_actor','capture_session','ball_reservation')})==6 and f['boot'] not in (sc['deployment'],sc['world']),'capture alias or boot conflict')
        ctx=_digest(['NATIVE_SAVE_FLUSH',sc,f]);serial=sha256((DOMAIN+'\x00'+ctx).encode()).hexdigest();body='\t'.join((DOMAIN,serial,ctx,str(f['saved_tick']))).encode()
        need(type(x.flush) is bytes and hmac.compare_digest(body+b'\t'+hmac.digest(self.keys[0],body,'sha256').hex().encode()+b'\n',x.flush) and m['flush']==serial,'wrong actual capture flush receipt')
        root=x.root;need(type(root) is type(Path()) and root.is_absolute() and root.resolve(strict=True)==root,'wrong canonical snapshot root')
        before=root.stat();need(stat.S_ISDIR(before.st_mode) and stat.S_IMODE(before.st_mode)==0o700 and before.st_uid==os.geteuid(),'private snapshot required')
        files=roster(root);regions=m['entityRegions'];need(type(regions) is dict and set(regions)==files and all(hex64(v) for v in regions.values()),'wrong complete wild dimension entity roster')
        lvl=read(root,'level.dat',MAX_NBT);need(sha256(lvl).hexdigest()==m['levelSha256'] and not any(re.fullmatch(r'level[0-9]+\.dat',n.name) for n in root.iterdir()),'wrong level save or incomplete primary')
        data=field(decode(lvl),'Data',10);need(field(data,'DataVersion',3)==3955 and field(data,'Time',4)==f['saved_tick'],'wrong exact world save clock/version')
        aliases={bytes.fromhex(f[k]) for k in ('entity','pokemon')};total=0;fingerprints={'level.dat':_finger((root/'level.dat').stat())}
        for n in sorted(files):
            chunks,_,finger=exact_entity_region(root,n,aliases,regions[n]);total+=chunks;fingerprints[n]=finger
        need(total>0,'empty world entity export')
        primaries=storage_roster(root);pins=m['storagePrimaries'];need(type(pins) is dict and set(pins)==set(primaries.values()) and all(hex64(v) for v in pins.values()),'wrong complete native primary storage roster')
        need(all((f['capture_actor'],k) in primaries for k in ('playerpartystore','pcstore')),'capturing owner primary pair missing')
        matched=[];seen=set()
        for (account,typ),n in sorted(primaries.items()):
            raw=read(root,n,MAX_NBT);need(sha256(raw).hexdigest()==pins[n],'changed native storage primary');fingerprints[n]=_finger((root/n).stat())
            for loc,d in members(raw,typ):
                uid=mon_id(d).hex;need(uid not in seen and uid!=f['entity'],'duplicate storage UUID or entity alias');seen.add(uid)
                if uid==f['pokemon']:
                    need(success and account==f['capture_actor'],'foreign owner or failed capture stored alias')
                    verify_member(d,e,loc);matched.append(loc)
                need(len(seen)<=300_000,'unbounded storage members')
        need(len(matched)==(1 if success else 0),'native saved capture presence differs')
        where=matched[0] if success else 'ABSENT'
        storage_proof=sha256(canonical([manifest_schema,sc,{k:f[k] for k in ids},pins,where])).hexdigest()
        manifest_sha=sha256(x.manifest).hexdigest();absence=sha256(x.manifest+x.tag).hexdigest()
        need(e['savedAbsenceProof']==absence and e['ownedStorageProof' if success else 'noOwnedStorageProof']==storage_proof,'wrong computed independent storage/absence digest')
        def stable():
            need(roster(root)==files and storage_roster(root)==primaries and all(_finger((root/n).stat())==pin for n,pin in fingerprints.items()) and _finger(root.stat())==_finger(before),'changed private stopped export')
        if permit_only:
            need(success or online,'restart permission only for saved successful capture')
            stable();return f,where,manifest_sha

        need(type(x.followup) is bytes and 0<len(x.followup)<8192 and type(x.followup_tag) is bytes and hmac.compare_digest(hmac.digest(self.keys[2 if success else 3],x.followup,'sha256'),x.followup_tag),'wrong independent actual restart/removal seal')
        follow=json.loads(x.followup);need(native_canonical(follow)==x.followup,'noncanonical subsequent native proof')
        common={'scope':sc,'slot':f['slot'],'generation':f['generation'],'entity':f['entity'],'pokemon':f['pokemon'],'actor':f['capture_actor'],'terminalSerial':f['terminal_serial']}
        if success:
            need(set(follow)==set(common)|{'schema','originBoot','restartedBoot','freshSession','manifestSha','species','level','ball','location','nativeReadbackSha','observedTick'}
              and all(follow[k]==v for k,v in common.items()) and follow['schema']==RESTART and follow['originBoot']==f['boot'] and follow['manifestSha']==manifest_sha
              and hex32(follow['restartedBoot']) and follow['restartedBoot'] not in (f['boot'],sc['deployment'],sc['world']) and hex32(follow['freshSession']) and follow['freshSession']!=f['capture_session']
              and (follow['species'],follow['level'],follow['ball'],follow['location'])==(e['species'],e['level'],'cobblemon:poke_ball',where)
              and hex64(follow['nativeReadbackSha']) and type(follow['observedTick']) is int and f['saved_tick']<=follow['observedTick']<=e['now'],'wrong native authenticated restarted owner read-back')
            need(e['nativeRestartProof']==sha256(x.followup+x.followup_tag).hexdigest(),'wrong actual restart evidence digest')
        else:
            need(set(follow)==set(common)|{'schema','session','observedTick','removed','noOwnedReadbackSha'} and all(follow[k]==v for k,v in common.items()) and follow['schema']==(MISSED_REMOVAL if missed else REMOVAL)
               and follow['session']==f['capture_session'] and follow['removed']=='ORIGINAL_DISCARDED' and hex64(follow['noOwnedReadbackSha']) and type(follow['observedTick']) is int
               and f['terminal_tick']<=follow['observedTick']<f['saved_tick'],'wrong actual failed native removal/readback')
            need(e['actualNativeRemovalProof']==sha256(x.followup+x.followup_tag).hexdigest(),'wrong actual removal evidence digest')
        stable()
        context=_digest([kind,sc,dict(e)])
        return Receipt(sha256((MANIFEST+'\x00'+serial+'\x00'+manifest_sha+'\x00'+context).encode()).hexdigest(),context)

    def restart_permit(self,pop,slot,generation,snapshot,restarted_boot,observed,expires):
        """Independent post-stop saved export verification before exact native fresh-session readback.
        No restart is performed, no retirement or entitlement is granted."""
        from capture_generation_scope import ModePopulation,CAPTURE
        from mode_capture_spawn_ack import Ack
        from cadence import require,_tick
        require(type(pop) is ModePopulation and pop.outcomes is not None and pop.outcomes.capture_saved is self
           and type(snapshot) is CaptureSnapshot and type(generation) is int and generation>0
           and type(restarted_boot) is UUID and restarted_boot.int!=0,'exact capture saved ledger required')
        _tick(observed);_tick(expires);require(observed<=expires<=observed+20,'bounded native restart readback permit')
        pop.capture_mode_witness(slot,generation)
        with pop._tx() as tx:
            r=pop._slot(tx,slot);g=tx.execute('SELECT * FROM generations WHERE slot=? AND generation=?',(slot,generation)).fetchone()
            require(g is not None and r['generation']==generation and g['phase']==r['state']=='TERMINAL' and g['mode']==CAPTURE
               and g['terminal_kind']==r['terminal_kind']=='NATIVE_CAPTURE' and g['terminal_serial']==r['terminal_serial'],'only retained successful actual native terminal')
            pop._require_retained_stock(tx,g)
            m=json.loads(snapshot.manifest);f=m['fields'];sc=pop.scope_fields
            e=pop._context(r,observed,saved_tick=f['saved_tick'],reason='NATIVE_CAPTURE',terminal_serial=g['terminal_serial'])
            # Derive both complete storage positions; the actual parser rejects
            # whichever does not match the exact one in the signed export.
            ids=('slot','generation','entity','pokemon','terminal_serial','reason','saved_tick','capture_actor','capture_session','ball_reservation')
            e['savedAbsenceProof']=sha256(snapshot.manifest+snapshot.tag).hexdigest();result=None
            for location in ('PARTY','PC'):
                e['ownedStorageProof']=sha256(canonical([MANIFEST,sc,{k:f[k] for k in ids},m['storagePrimaries'],location])).hexdigest()
                try:result=self._verify(SUCCESS,pop.scope,e,snapshot,permit_only=True);break
                except Refused:continue
            require(result is not None,'actual stopped capture export refused')
            f,location,msha=result;require(f['terminal_tick']==g['terminal_tick'] and f['boot']!=restarted_boot.hex and restarted_boot.hex not in (sc['deployment'],sc['world'],f['capture_actor'],f['capture_session'],f['entity'],f['pokemon']),'wrong origin/restarted native boot')
            payload=native_canonical(dict(schema=RESTART_PERMIT,scope=sc,slot=slot,generation=generation,entity=f['entity'],pokemon=f['pokemon'],
              actor=f['capture_actor'],priorSession=f['capture_session'],terminalSerial=f['terminal_serial'],originBoot=f['boot'],restartedBoot=restarted_boot.hex,
              manifestSha=msha,species=e['species'],level=e['level'],ball='cobblemon:poke_ball',location=location,observed=observed,expires=expires))
            return Ack(payload,hmac.digest(self.keys[1],payload,'sha256'))

def _read_evidence(root,serial,kind,scope,key):
    from fifty_spawn_worker import root_safe
    parent=root_safe(root);need(hex64(serial),'wrong exact capture source serial')
    p=root/(serial+'.receipt');before=p.lstat()
    need(stat.S_IMODE(before.st_mode)==0o600 and before.st_nlink==1,'private immutable native evidence required')
    raw=read(root,p.name,8192)
    need(_finger(p.lstat())==_finger(before) and (parent.st_dev,parent.st_ino)==(root.stat().st_dev,root.stat().st_ino),'native evidence changed')
    doc=json.loads(raw);need(native_canonical(doc)==raw and set(doc)=={'kind','scope','fields','nativeTag','regionalPayload','regionalTag','ballPayload','ballTag'}
      and doc['kind']==kind and doc['scope']==scope and type(doc['fields']) is dict and all(doc[k] is None for k in ('regionalPayload','regionalTag','ballPayload','ballTag')),
      'wrong native capture evidence scope or domain')
    n=doc['nativeTag'];need(type(n) is str and len(n)%2==0 and bool(re.fullmatch('[0-9a-f]+',n)),'noncanonical native evidence seal')
    tag=bytes.fromhex(n);f=doc['fields']
    if kind=='NATIVE_CAPTURE_SAVE_FLUSH':
        ctx=_digest(['NATIVE_SAVE_FLUSH',scope,f]);want=sha256((DOMAIN+'\x00'+ctx).encode()).hexdigest()
        body='\t'.join((DOMAIN,want,ctx,str(f['saved_tick']))).encode()
        need(serial==want and hmac.compare_digest(tag,body+b'\t'+hmac.digest(key,body,'sha256').hex().encode()+b'\n'),'actual native capture flush HMAC/serial mismatch')
        return f,tag
    payload=native_canonical(f)
    need(serial==sha256(payload).hexdigest() and len(tag)==32 and hmac.compare_digest(tag,hmac.digest(key,payload,'sha256')),'actual native follow-up HMAC/serial mismatch')
    return payload,tag

def snapshot_from_spool(authority,scope,root,receipt_root,manifest,manifest_tag,flush_serial,followup_serial,success,missed=False):
    """Exact immutable native evidence files; exporter must independently sign stopped world manifest."""
    need(type(authority) is ModeCaptureSavedAbsenceAuthority and type(success) is bool and type(missed) is bool and not (success and missed),'independent capture save authority required')
    sc=scope.fields();m=json.loads(manifest)
    need(canonical(m)==manifest and m['scope']==sc and m['flush']==flush_serial and hmac.compare_digest(hmac.digest(authority.keys[1],manifest,'sha256'),manifest_tag),'wrong independent export manifest')
    fields,flush=_read_evidence(receipt_root,flush_serial,'NATIVE_CAPTURE_SAVE_FLUSH',sc,authority.keys[0])
    need(fields==m['fields'],'native flush fields differ from independent manifest')
    follow,tag=_read_evidence(receipt_root,followup_serial,'EXACT_CAPTURE_RESTART_READBACK' if success else 'EXACT_MISSED_ORIGINAL_REMOVAL' if missed else 'EXACT_RELEASED_ORIGINAL_REMOVAL',sc,authority.keys[2 if success else 3])
    return CaptureSnapshot(root,flush,manifest,manifest_tag,follow,tag)

def retire_from_spool(pop,slot,generation,root,receipt_root,manifest,manifest_tag,flush_serial,followup_serial,retirement_key):
    """After complete actual signed artifact review, atomically consume exact ledger retirement.
    The separate outer retirement signer cannot substitute a digest or unsigned source."""
    from capture_generation_scope import ModePopulation,OutcomeEnvelope,OUTCOME
    from cadence import require
    require(type(pop) is ModePopulation and pop.outcomes is not None and type(pop.outcomes.capture_saved) is ModeCaptureSavedAbsenceAuthority
      and type(retirement_key) is bytes and hmac.compare_digest(retirement_key,pop.outcomes.keys[2]),'exact independent capture retirement signer required')
    authority=pop.outcomes.capture_saved;pop.capture_mode_witness(slot,generation)
    with pop._lock:
        pop._stable();r=pop._slot(pop.db,slot);g=pop.db.execute('SELECT * FROM generations WHERE slot=? AND generation=?',(slot,generation)).fetchone()
        require(g is not None and r['generation']==generation and g['phase']==r['state']=='TERMINAL' and g['terminal_kind'] in ('NATIVE_CAPTURE','NATIVE_CAPTURE_FAILED',MISSED_REASON),'no exact current capture terminal')
        success=g['terminal_kind']=='NATIVE_CAPTURE';missed=g['terminal_kind']==MISSED_REASON;x=snapshot_from_spool(authority,pop.scope,root,receipt_root,manifest,manifest_tag,flush_serial,followup_serial,success,missed)
        m=json.loads(manifest);f=m['fields'];follow=json.loads(x.followup)
        now=follow['observedTick'] if success else f['saved_tick'];e=pop._context(r,now,saved_tick=f['saved_tick'],reason=g['terminal_kind'],terminal_serial=g['terminal_serial'])
        ids=('slot','generation','entity','pokemon','terminal_serial','reason','saved_tick','capture_actor','capture_session','ball_reservation')
        where=follow['location'] if success else 'ABSENT'
        storage=sha256(canonical([MANIFEST,pop.scope_fields,{k:f[k] for k in ids},m['storagePrimaries'],where])).hexdigest()
        absence=sha256(x.manifest+x.tag).hexdigest();proof=sha256(x.followup+x.followup_tag).hexdigest()
        e['savedAbsenceProof']=absence;e['ownedStorageProof' if success else 'noOwnedStorageProof']=storage;e['nativeRestartProof' if success else 'actualNativeRemovalProof']=proof
        kind=SUCCESS if success else MISSED_SAVE if missed else FAILURE;require(authority.review(kind,pop.scope,e,x) is not None,'actual independently reviewed capture artifact refused')
        opaque=CaptureRetirement(OutcomeEnvelope(hmac.digest(retirement_key,native_canonical([OUTCOME,kind,pop.scope_fields,e]),'sha256')),x)
        args=(slot,generation,UUID(hex=g['entity']),UUID(hex=g['pokemon']),now,f['saved_tick'],storage,proof,absence,opaque)
        return (pop.confirm_capture_absence if success else pop.confirm_missed_capture_absence if missed else pop.confirm_failed_capture_absence)(*args)
