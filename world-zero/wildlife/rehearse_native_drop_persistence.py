"""Atomic inventory persistence rehearsal on disposable synthetic Java 1.21.1 player NBT only."""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory, NamedTemporaryFile
from uuid import UUID
import fcntl
import gzip
import json
import os
import re
import struct
import sys
import zlib

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'platform'))
from save_evidence import NBT
from canonical_drop_redemption import Intent, PreparedDrop
from drop_item_registry import Registry, CARRIER

VERSION=3955
LIMIT=1_000_000
HEX=re.compile(r'[0-9a-f]{64}\Z')
SEAL='origins_drop_rehearsal_commit'
SYNTHETIC='origins_drop_rehearsal_only'

class Refusal(ValueError):pass
class SimulatedLoss(OSError):pass

def need(ok,why):
    if not ok:raise Refusal(why)

def integer(fmt,*x):return struct.pack('>'+fmt,*x)
def strtag(s):
    v=s.encode('ascii')
    return integer('H',len(v))+v

def tag(t,n,body):return bytes((t,))+strtag(n)+body
def nbtstr(n,s):return tag(8,n,strtag(s))
def nbtint(n,i):return tag(3,n,integer('i',i))
def compound(entries):return b''.join(entries)+b'\0'
def nbtuuid(n,u):return tag(11,n,integer('i',4)+u.bytes)
def list_tag(n,sub,items):return tag(9,n,bytes((sub,))+integer('i',len(items))+b''.join(items))

@dataclass(frozen=True)
class Field:
    kind:int
    value:object
    exact:bytes

def read_compound(raw):
    n=NBT(raw);parts={}
    while True:
        start=n.s.tell();kind=n.num('B')
        if not kind:break
        name=n.string()
        need(name not in parts,'duplicate NBT field')
        value=n.value(kind)
        parts[name]=Field(kind,value,raw[start:n.s.tell()])
    need(n.s.tell()==len(raw),'trailing NBT compound bytes')
    return parts

def inventory_bytes(fields):
    field=fields.get('Inventory')
    need(field is not None and field.kind==9,'Inventory NBT list missing')
    n=NBT(field.exact)
    need(n.num('B')==9 and n.string()=='Inventory','Inventory payload mismatch')
    kind,amount=n.num('B'),n.num('i')
    need((kind==10 or (kind==0 and amount==0)) and 0<=amount<=41,'unexpected vanilla Inventory list')
    items={}
    for _ in range(amount):
        start=n.s.tell()
        _=n.value(10);raw=field.exact[start:n.s.tell()]
        info=read_compound(raw)
        need(info.get('Slot') is not None and info['Slot'].kind==1,'inventory slot byte missing')
        slot=info['Slot'].value
        need((slot in range(36) or slot in (100,101,102,103,-106)) and slot not in items,'unsupported or repeated native slot')
        need(info.get('id') is not None and info['id'].kind==8 and info.get('count') is not None
             and info['count'].kind==3 and 1<=info['count'].value<=99,'malformed item in synthetic fixture')
        items[slot]=(raw,info)
    need(n.s.tell()==len(field.exact),'trailing Inventory payload')
    return items

def _read(raw):
    need(0<len(raw)<=LIMIT,'synthetic fixture size')
    d=zlib.decompressobj(16+zlib.MAX_WBITS)
    data=d.decompress(raw,LIMIT+1)
    need(len(data)<=LIMIT and d.eof and not d.unconsumed_tail and not d.unused_data,'malformed or concatenated gzip fixture')
    need(data[:3]==b'\x0a\0\0','expected root CompoundTag')
    return read_compound(data[3:])

def _write(fields):
    return gzip.compress(b'\x0a\0\0'+compound(fields),mtime=0)

def stock(slot,item='minecraft:stone',count=64):
    return compound((tag(1,'Slot',integer('b',slot)),nbtstr('id',item),nbtint('count',count)))

def exact_item(slot,item,count=1):
    # Native 1.21.1 ItemStack component map: component text is a serialized JSON string.
    raw=item.native_serialized_stack(count)
    c=raw['components']
    name=c['minecraft:item_name']
    need(type(name) is str,'candidate must use actual 1.21.1 encoded name component')
    marker=tag(10,'origins_drop',compound((nbtint('schema',1),nbtstr('id',item.identity))))
    components=tag(10,'components',compound((
        nbtint('minecraft:custom_model_data',item.model),tag(10,'minecraft:custom_data',compound((marker,))),
        nbtstr('minecraft:item_name',name),
    )))
    return compound((tag(1,'Slot',integer('b',slot)),nbtstr('id',CARRIER),nbtint('count',count),components))

def item_key(info):
    # Compare the full raw component payload. Nonidentical encodings defer, never merge by name/model alone.
    return tuple(sorted((n,f.exact) for n,f in info.items() if n not in {'Slot','count'}))

@dataclass(frozen=True)
class Placement:
    slot:int
    old_slot_sha:str
    identity:str
    count:int

@dataclass(frozen=True)
class Plan:
    claim:str
    owner:UUID
    world:UUID
    intent_key:str
    entitlement_digest:str
    input_sha:str
    placements:tuple
    token:str

def _plan_token(intent_key,owner,world,entitlement,source,placements):
    need(type(placements) is tuple and all(type(x) is Placement for x in placements),'malformed placement witness')
    return sha256(json.dumps([intent_key,owner.hex,world.hex,entitlement,source,
        [(x.slot,x.old_slot_sha,x.identity,x.count) for x in placements]],separators=(',',':')).encode()).hexdigest()

@dataclass(frozen=True)
class SyntheticCommit:
    disposition:str
    candidate_generation_sha:str
    token:str
    authenticated_native_delivery:bool=False

class Fixture:
    """Allocates a private workspace. No external save path, no player sessions, never a delivery sink."""
    def __init__(self,registry,prepared,inventory):
        need(type(registry) is Registry and type(prepared) is PreparedDrop and type(prepared.intent) is Intent,
             'exact in-process candidate registry and pending intent required')
        self.registry=registry;self.prepared=prepared
        i=prepared.intent
        need(all(isinstance(v,str) and HEX.fullmatch(v) for v in (i.claim,i.key,i.entitlement_digest))
             and all(type(v) is UUID and v.int for v in (i.owner,i.world)),'invalid synthetic intent scope')
        pre=json.dumps(['origins/native-redemption/v1',i.world.hex,i.claim,i.entitlement_digest],separators=(',',':')).encode()
        need(sha256(pre).hexdigest()==i.key,'wrong immutable redemption intent key')
        need(type(prepared.items) is tuple and 1<=len(prepared.items)<=2
             and all(type(row) is tuple and len(row)==2 and type(row[0]) is str and type(row[1]) is int and row[1]==1
                     and row[0] in registry.items and registry.items[row[0]].origin=='canonical' for row in prepared.items)
             and len({x[0] for x in prepared.items})==len(prepared.items),'ineligible candidate items or proposed payout')
        self._scratch=TemporaryDirectory(prefix='origins-native-drop-disposable-')
        self._dir=Path(self._scratch.name)
        self._file=self._dir/'synthetic-player.dat'
        self._lock=self._dir/'synthetic.lock'
        initial=_write((
            nbtint('DataVersion',VERSION),nbtuuid('UUID',i.owner),
            tag(9,'Pos',b'\x06'+integer('i',3)+integer('ddd',-19.5,64.,83.5)),
            nbtstr('Dimension','minecraft:overworld'),
            nbtint('XpLevel',7),
            list_tag('EnderItems',10,(stock(0,'minecraft:torch',5),)),
            list_tag('Inventory',10,tuple(inventory)),
            tag(10,SYNTHETIC,compound((nbtstr('world',i.world.hex),nbtstr('purpose','offline_candidate_only')))),
        ))
        try:
            self._file.write_bytes(initial);self._lock.touch(exist_ok=False)
            self._state()
        except BaseException:
            self._scratch.cleanup();raise

    def __enter__(self):return self
    def __exit__(self,*unused):self._scratch.cleanup()

    @contextmanager
    def _locked(self):
        with self._lock.open('rb') as f:
            fcntl.flock(f.fileno(),fcntl.LOCK_EX)
            yield

    def _state(self):
        need(not self._file.is_symlink() and self._file.stat().st_size<=LIMIT,'unsafe synthetic candidate file')
        compressed=self._file.read_bytes()
        fields=_read(compressed);i=self.prepared.intent
        u=fields.get('UUID');magic=fields.get(SYNTHETIC);v=fields.get('DataVersion')
        need(u is not None and u.kind==11 and u.value==i.owner.bytes
            and magic is not None and magic.kind==10 and magic.value=={'purpose':'offline_candidate_only','world':i.world.hex}
            and v is not None and v.kind==3 and v.value==VERSION,'wrong player, world or synthetic format')
        return compressed,fields,inventory_bytes(fields)

    def _make_plan(self,raw,slots):
        i=self.prepared.intent;places=[]
        for item_id,_ in sorted(self.prepared.items):
            item=self.registry.items[item_id]; target=item_key(read_compound(exact_item(0,item)))
            same=next((s for s,(v,n) in sorted(slots.items()) if s in range(36) and
                       n['count'].value<64 and item_key(n)==target),None)
            k=same if same is not None else next((s for s in range(36) if s not in slots),None)
            if k is None:return None
            old=slots.get(k)
            count=1 if old is None else old[1]['count'].value+1
            places.append(Placement(k,sha256(old[0] if old else b'').hexdigest(),item_id,count))
            new=exact_item(k,item,count);slots[k]=(new,read_compound(new))
        begin=sha256(raw).hexdigest()
        token=_plan_token(i.key,i.owner,i.world,i.entitlement_digest,begin,tuple(places))
        return Plan(i.claim,i.owner,i.world,i.key,i.entitlement_digest,begin,tuple(places),token)

    def plan(self,owner,world):
        need(owner==self.prepared.intent.owner and world==self.prepared.intent.world,'foreign synthetic scope')
        with self._locked():
            raw,base,slots=self._state()
            need(SEAL not in base,'synthetic intent already committed')
            return self._make_plan(raw,slots)

    def _fsync_dir(self):
        fd=os.open(self._dir,os.O_RDONLY|os.O_DIRECTORY)
        try:os.fsync(fd)
        finally:os.close(fd)

    def apply(self,plan,*,fault=None):
        i=self.prepared.intent
        need(type(plan) is Plan and (plan.claim,plan.owner,plan.world,plan.intent_key,plan.entitlement_digest)
             ==(i.claim,i.owner,i.world,i.key,i.entitlement_digest),'wrong exact synthetic intent')
        need(plan.token==_plan_token(i.key,i.owner,i.world,i.entitlement_digest,plan.input_sha,plan.placements),
             'plan token does not match exact slots')
        need(fault in {None,'pre_replace','lost_ack_after_fsync'},'unknown rehearsal fault')
        with self._locked():
            raw,fields,slots=self._state()
            seal={'marker':'synthetic_only','owner':i.owner.hex,'world':i.world.hex,'claim':i.claim,
                'intent':i.key,'entitlement':i.entitlement_digest,'input':plan.input_sha,'token':plan.token}
            if SEAL in fields:
                body=compound(f.exact for k,f in fields.items() if k!=SEAL)
                seal['output_payload']=sha256(body).hexdigest()
                need(fields[SEAL].kind==10 and fields[SEAL].value==seal,'replay marker or saved payload disagrees')
                return SyntheticCommit('already_committed',sha256(raw).hexdigest(),plan.token)
            need(sha256(raw).hexdigest()==plan.input_sha,'stale synthetic player generation')
            before=dict(slots);actual=self._make_plan(raw,slots)
            need(actual is not None and actual==plan,'slot witness, complete capacity or candidate mapping changed')
            # Preserve source order and exact bytes of every untouched saved inventory record.
            order=[*before,*sorted(set(slots)-set(before))]
            changed=list_tag('Inventory',10,tuple(slots[k][0] for k in order))
            body=[changed if k=='Inventory' else f.exact for k,f in fields.items()]
            seal['output_payload']=sha256(compound(body)).hexdigest()
            finalized=tag(10,SEAL,compound(nbtstr(k,v) for k,v in seal.items()))
            result=_write([*body,finalized])
            tmp=None
            try:
                with NamedTemporaryFile(dir=self._dir,delete=False) as temp:
                    tmp=Path(temp.name);temp.write(result);temp.flush();os.fsync(temp.fileno())
                require_roundtrip=_read(tmp.read_bytes())
                need(require_roundtrip[SEAL].value==seal and
                     {k:v[0] for k,v in inventory_bytes(require_roundtrip).items()}
                    =={k:v[0] for k,v in slots.items()},'synthetic native bytes did not roundtrip')
                if fault=='pre_replace':raise SimulatedLoss('before atomic rename')
                os.replace(tmp,self._file);tmp=None;self._fsync_dir()
                if fault=='lost_ack_after_fsync':raise SimulatedLoss('after committed rename before acknowledgement')
                need(self._file.read_bytes()==result,'reopened synthetic generation differs')
                return SyntheticCommit('committed',sha256(result).hexdigest(),plan.token)
            finally:
                if tmp is not None:tmp.unlink(missing_ok=True)
