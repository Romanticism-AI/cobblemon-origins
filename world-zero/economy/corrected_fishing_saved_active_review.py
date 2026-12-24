"""Read-only crossboot Fishing ACTIVE specimen review. No new entity, roll,
reward, stock debit, retirement, actor seat or runtime activation. A signed
complete stopped export and exact prior independently paid active generation
are necessary before a separately reviewed new native host can rebind.
"""
from dataclasses import dataclass
from pathlib import Path
from uuid import UUID
from hashlib import sha256
import hmac,json,os,stat,struct,sys,math
W=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(W/p) for p in ('economy','runtime','wildlife/renewable_population','wildlife/native','encounters')]
from corrected_fishing_runtime_worker import CorrectedFishingRuntimeWorker
from corrected_owner_fence import canonical,need,uid,sh
from corrected_fishing_paid import PHYSICAL,STAGE,GEOMETRY,PACKSET,SITE,h
from corrected_profession_worker import plan_doc
from corrected_fishing_physical_fence import tohex
from saved_absence import raw_nbt,entity as refuse_alias_entity,alias_scan,read,roster,MAX_REGION,MAX_NBT,_finger
from capture_save_artifact import _NBT,exact,field,Tag,decode,mon_id
from mode_capture_saved_absence import storage_roster,members

DOMAIN='origins/corrected-fishing-active-stopped-export/1'
PERMIT='origins/corrected-fishing-active-rebind-review/1'

@dataclass(frozen=True)
class StoppedExport:
    root:Path
    raw:bytes
    tag:bytes

def signed(domain,raw,tag,key):
    need(type(raw)is bytes and 0<len(raw)<=4_000_000 and type(tag)is bytes and len(tag)==32 and hmac.compare_digest(tag,hmac.digest(key,(domain+'\0').encode()+raw,'sha256')),'exact independent signed stopped Fishing export')
    d=json.loads(raw);need(type(d)is dict and canonical(d)==raw and d.get('schema')==domain,'noncanonical native Fishing review');return d

def stock_original(t,entity,pokemon,cx,cz):
    d=exact(t,10)
    need(field(d,'id',8)=='cobblemon:pokemon' and field(d,'UUID',11)==entity and 'Pokemon' in d and 'Tethering' not in d and 'BattleId' not in d and 'Owner' not in d and 'Passengers' not in d,'unexpected owned/tethered/battling/passed fishing original')
    p=field(d,'Pokemon',10)
    need(field(p,'UUID',11)==pokemon and field(p,'Species',8)=='cobblemon:psyduck' and field(p,'FormId',8)=='normal' and field(p,'Level',3)==3 and field(p,'PokemonOriginalTrainerType',8)=='NONE' and 'PokemonOriginalTrainer' not in p,'wrong stock saved F005 identity')
    kind,data=field(p,'PokemonData',9);need(kind==8 and bool(data) and all(x.value=='uncatchable' for x in data),'exact saved uncatchable original not proven')
    typ,coords=field(d,'Pos',9);need(typ==6 and len(coords)==3 and all(math.isfinite(q.value) for q in coords),'invalid native positional readback')
    x,y,z=(q.value for q in coords);need((math.floor(x)//16,math.floor(z)//16)==(cx,cz),'native entity stored in foreign positional chunk')
    # Only the two independently preserved original UUID values may occur
    # within this one exact top-level original. No nested Poké aliases,
    # rider, owned-store alias or replayed specimen is accepted.
    aliases={entity,pokemon};other=dict(d);other.pop('UUID');mon=dict(p);mon.pop('UUID');other['Pokemon']=Tag(10,mon);alias_scan(Tag(10,other),aliases)
    return (x,y,z)

def active_region(raw,name,entity,pokemon,expected_chunk):
    need(type(raw)is bytes and len(raw)<=MAX_REGION and type(entity)is bytes and len(entity)==16 and type(pokemon)is bytes and len(pokemon)==16 and entity!=pokemon and any(entity) and any(pokemon),'bounded exact native Fishing region/IDs')
    if not raw:return 0,0,None
    need(len(raw)>=8192 and len(raw)%4096==0,'invalid native entity region sectors')
    rx,rz=map(int,Path(name).name[2:-4].split('.'));used={0,1};chunks=0;count=0;found=None
    for i in range(1024):
        v=int.from_bytes(raw[4*i:4*i+4],'big')
        if not v:continue
        start,n=v>>8,v&255
        need(start>=2 and n>0 and start+n<=len(raw)//4096,'invalid native entity allocation')
        sectors=set(range(start,start+n));need(not used&sectors,'overlapping native entity allocation');used|=sectors
        off=start*4096;length=int.from_bytes(raw[off:off+4],'big');need(1<length<=n*4096-4,'wrong native entity record length')
        root=_NBT(raw_nbt(raw[off+5:off+4+length],raw[off+4])).root()
        cx,cz=rx*32+i%32,rz*32+i//32
        need(field(root,'DataVersion',3)==3955 and field(root,'Position',11)==struct.pack('>ii',cx,cz),'wrong actual native entity chunk version/location')
        sub,rows=field(root,'Entities',9);need(sub in (0,10) and (sub==10 or not rows) and len(rows)<=4096,'invalid native entity count')
        for q in rows:
            d=exact(q,10);eid=field(d,'UUID',11)
            if eid==entity:
                need(found is None and (cx,cz)==expected_chunk and name==f'entities/r.{cx//32}.{cz//32}.mca','duplicates or active specimen escaped reviewed original chunk')
                found=stock_original(q,entity,pokemon,cx,cz)
            else:refuse_alias_entity(q,{entity,pokemon})
        chunks+=1;count+=len(rows)
    return chunks,count,found

def checked_region(root,rel,expected,entity,pokemon,chunk):
    p=root/rel;need(p.resolve(strict=True)==p,'unsafe Fishing stopped region')
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
    try:
        a=os.fstat(fd);need(stat.S_ISREG(a.st_mode) and a.st_uid==os.geteuid() and a.st_nlink==1 and 0<=a.st_size<=MAX_REGION,'unsafe native entity region')
        with os.fdopen(os.dup(fd),'rb') as stream:raw=stream.read(MAX_REGION+1)
        pin=_finger(a);need(len(raw)==a.st_size and pin==_finger(os.fstat(fd))==_finger(p.lstat()) and h(raw)==expected,'changed sealed Fishing entity region')
        return active_region(raw,rel,entity,pokemon,chunk),pin
    finally:os.close(fd)

class SavedActiveFishingReview:
    def __init__(self,worker,export_key,permit_key,*,explicit=False):
        need(explicit is True and type(worker)is CorrectedFishingRuntimeWorker,'exact prior native Fishing worker')
        physical=worker.physical
        keys=(export_key,permit_key,worker.req,worker.ack,worker.cue,physical.key,physical.actor_key,physical.prepared_key,physical.terminal_key,*physical.paid.keys,physical.physical._key,physical.j.deploy_key,*physical.j.keys.values(),worker.shared._coordinator,*worker.shared.keys.values())
        need(all(type(k)is bytes and len(k)==32 and any(k) for k in keys) and len(set(keys))==len(keys) and h(export_key) not in (physical.approval[2],physical.physical.approval[2]) and h(permit_key) not in (physical.approval[2],physical.physical.approval[2]),'distinct stopped export and native rebind reviewer keys')
        self.worker=worker;self.export_key=export_key;self.permit_key=permit_key
    def review(self,x,next_boot,now,expires):
        need(type(x)is StoppedExport and uid(next_boot) and next_boot not in (self.worker.boot,self.worker.shared.world,self.worker.shared.deployment) and type(now)is int and type(expires)is int and 0<=now<=expires<=now+20,'bounded actual new boot rebind review')
        m=signed(DOMAIN,x.raw,x.tag,self.export_key);f=self.worker.physical
        scope=self.worker.scope
        need(set(m)=={'schema','scope','priorBoot','nextBoot','generation','planSha','spawnSha','entityProofSha','commonReceipt','entity','pokemon','savedTick','levelSha256','entityRegions','storagePrimaries'} and m['scope']==scope and m['priorBoot']==self.worker.boot and m['nextBoot']==next_boot and type(m['generation'])is int and type(m['savedTick'])is int and 0<=m['savedTick']<=now,'wrong stopped Fishing boot or scope')
        with f.j.txn():
            f._gate(now);v=f._latest()
            need(v is not None and v['phase']=='ACTIVE' and v['generation']==m['generation'] and v['observed']<=m['savedTick'] and all(m[k]==v[k] for k in ('planSha','spawnSha','entityProofSha','commonReceipt','entity','pokemon')),'not exact retained independently paid active original')
            row=f.paid.db.execute('SELECT scope FROM orders WHERE nonce=?',(str(UUID(hex=v['nonce'])),)).fetchone();need(row is not None,'missing settled native Fishing paid lineage')
            p=plan_doc(row[0]);rr,o,t=f._plan(p,v);need(rr[0]=='COMMITTED' and t is not None and t.spawn is not None,'actual active native Fishing paid save not committed')
            settlement=f.paid.durable(p);permit=f.common.release_permit(p)
            need(settlement.receipt==v['commonReceipt'] and permit is not None and permit.payload==canonical(dict(plan=p.body(),phase='SETTLED',tick=settlement.settled_tick,receipt=settlement.receipt)),'independent exact release receipt changed')
        old=self.worker._lease(p.nonce);need(old[0][0]=='PAID','original independently signed Fishing worker lease not retained')
        root=x.root;need(type(root)is type(Path()) and root.is_absolute() and root.resolve(strict=True)==root,'private exact stopped export root')
        before=root.stat();need(stat.S_ISDIR(before.st_mode) and stat.S_IMODE(before.st_mode)==0o700 and before.st_uid==os.geteuid(),'private stopped export root')
        level=read(root,'level.dat',MAX_NBT);need(h(level)==m['levelSha256'] and not any(n.name.startswith('level') and n.name.endswith('.dat') and n.name!='level.dat' for n in root.iterdir()),'changed exact saved native world or unfinished primary')
        data=field(decode(level),'Data',10);need(field(data,'DataVersion',3)==3955 and field(data,'Time',4)==m['savedTick'],'wrong actual saved world clock')
        files=roster(root);pins=m['entityRegions'];need(type(pins)is dict and set(pins)==files and all(sh(k) for k in pins.values()),'complete independently pinned world entity roster required')
        entity,pokemon=bytes.fromhex(v['entity']),bytes.fromhex(v['pokemon']);total=0;found=[];finger={'level.dat':_finger((root/'level.dat').stat())}
        for rel in sorted(files):
            result,pin=checked_region(root,rel,pins[rel],entity,pokemon,(-81,-28));finger[rel]=pin;total+=result[0]
            if result[2] is not None:found.append(result[2])
        need(total>0 and len(found)==1,'actual stopped world must contain exactly one original, never guessed empty')
        primaries=storage_roster(root);storage=m['storagePrimaries'];need(type(storage)is dict and set(storage)==set(primaries.values()) and all(sh(k) for k in storage.values()) and all((v['owner'],k) in primaries for k in ('playerpartystore','pcstore')),'complete signed native primary storage roster')
        seen=set()
        for (owner,kind),rel in sorted(primaries.items()):
            raw=read(root,rel,MAX_NBT);need(h(raw)==storage[rel],'changed exact native storage bytes');finger[rel]=_finger((root/rel).stat())
            for _,mon in members(raw,kind):
                ident=mon_id(mon).bytes;need(ident not in seen and ident not in {entity,pokemon},'native active fishing entity/Pokemon duplicated or owned');seen.add(ident);alias_scan(Tag(10,mon),{entity,pokemon});need(len(seen)<=300_000,'bounded storage members')
        need(roster(root)==files and storage_roster(root)==primaries and _finger(root.stat())==_finger(before) and all(_finger((root/k).stat())==pin for k,pin in finger.items()),'changed stopped native Fishing export during review')
        with f.j.txn():
            f._gate(now);need(f._latest()==v and f.paid.durable(p)==settlement,'changed paid active state during independent stopped scan')
        out=dict(schema=PERMIT,scope=scope,priorBoot=self.worker.boot,nextBoot=next_boot,generation=v['generation'],entity=v['entity'],pokemon=v['pokemon'],owner=v['owner'],session=v['session'],nonce=v['nonce'],bobber=v['bobber'],planSha=v['planSha'],spawnSha=v['spawnSha'],entityProofSha=v['entityProofSha'],commonReceipt=v['commonReceipt'],manifestSha=h(x.raw+x.tag),savedTick=m['savedTick'],observed=now,expires=expires)
        raw=canonical(out);return raw,hmac.digest(self.permit_key,(PERMIT+'\0').encode()+raw,'sha256')
