"""Separate closed complete-visual plan/committed wire; legacy debit parser stays exact.
Wire is identity evidence only, never a native durable receipt authenticator.
"""
from dataclasses import dataclass
from hashlib import sha256
import re
from native_gear_genesis_journal import PaidIntent, PrimaryProof, validate_intent
from native_title_handover import digest
from signature_pilot_debit_wire import parse as legacy_debit

PLAN='origins/stage33-complete-pilot-visual-plan/1'
GENESIS='origins/stage33-complete-pilot-visual-genesis/1'
PROFILE='origins/stage33-complete-signature-visual-stack/1'
RESOURCE='6fae181869f66c2297e415d234a1daa55531c0671a1d715b50e48469d3b6fd30'
DATA='211ad7d0309997b54c09cc9b4aac9ff2c1976ccc2744fbf9c0e5ccb1aae729e1'
HEX=re.compile('[0-9a-f]{64}')

@dataclass(frozen=True)
class VisualPlan:
    intent: PaidIntent
    common: tuple
    before_inventory: str
    after_inventory: str
    raw: bytes
    digest: str

@dataclass(frozen=True)
class VisualGenesis:
    plan: VisualPlan
    primary: PrimaryProof
    raw: bytes
    digest: str

def need(x):
    if not x:raise ValueError('invalid complete visual signature native witness')

def exact_hash(s):return type(s)is str and HEX.fullmatch(s)is not None and s!='0'*64

def split(raw,count):
    need(type(raw)is bytes and 1<=len(raw)<=4096 and raw.endswith(b'\n') and raw.count(b'\n')==1 and b'\r' not in raw)
    try:fields=raw[:-1].decode('ascii').split('\t')
    except UnicodeDecodeError as exc:raise ValueError('invalid complete visual signature native witness')from exc
    need(len(fields)==count and all(fields));return tuple(fields)

def common(i,legacy):
    validate_intent(i,i.world);w=legacy_debit(legacy)
    need((w.world,w.owner,w.session,w.serial,w.payment,w.slot,w.next,w.next_sha,w.output,w.grade)==(i.world,i.item.owner,i.session,i.item.instance,i.payment,i.slot,i.pre_record_generation,i.pre_record_digest,i.item.item_key,i.item.grade))
    pairs={'origins_signature:f028/trackplate_greaves':('F028','cobblemon:swinub','feet',1),'origins_signature:f075/pursuit_horn':('F075','cobblemon:houndour','relic',3)}
    need(pairs.get(i.item.item_key)==(i.item.family,i.item.species,i.item.slot_kind,i.item.grade) and exact_hash(i.item.identity_evidence) and exact_hash(i.pre_record_digest))
    recipe='origins:signature_workshop/v1/'+w.output.removeprefix('origins_signature:')+'/'+w.path+'/q'+str(w.grade)
    return (recipe,i.item.item_key,str(i.item.grade),i.world.hex,i.item.owner.hex,i.session.hex,i.item.instance.hex,w.order.hex,i.payment.hex,str(i.slot),str(i.pre_record_generation),i.pre_record_digest,i.item.identity_evidence,w.digest)

def parse_plan(raw,i,legacy):
    f=split(raw,20);c=common(i,legacy);need(f[0]==PLAN and f[1:15]==c and f[17:]==(PROFILE,RESOURCE,DATA) and exact_hash(f[15]) and exact_hash(f[16]) and f[15]!=f[16]);return VisualPlan(i,c,f[15],f[16],raw,sha256(raw).hexdigest())

def parse_genesis(raw,plan,legacy,primary):
    need(type(plan)is VisualPlan and type(primary)is PrimaryProof and parse_plan(plan.raw,plan.intent,legacy)==plan);i=plan.intent
    need(primary.intent==i and primary.primary_durable is True and primary.receipt_fingerprint==i.item.identity_evidence and type(primary.epoch)is int and primary.epoch==1 and type(primary.generation)is int and primary.generation==i.pre_record_generation+1 and type(primary.slot)is int and primary.slot==i.slot and exact_hash(primary.primary_digest) and primary.primary_digest!=i.pre_record_digest)
    f=split(raw,23);expected=(GENESIS,*plan.common,digest(i),plan.before_inventory,plan.after_inventory,str(primary.generation),primary.primary_digest,PROFILE,RESOURCE,DATA);need(f==expected)
    return VisualGenesis(plan,primary,raw,sha256(raw).hexdigest())
