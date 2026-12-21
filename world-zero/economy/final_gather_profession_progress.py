"""OFF exact final gathered material XP projection; never a loose scoreboard grant.
Existing native gather/field journal does not accept this new stage or XP scheme.
"""
from argparse import ArgumentParser
from dataclasses import dataclass,replace,asdict
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
from io import BytesIO
from uuid import UUID
import json,re
PACKSET='27f7a1e54471d5f8c13b428e946c6a40fc538e920029bba175592ddf6af1f4bc'
GEOMETRY='cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e'
CURVE=(0,24,54,96,150,222,312,420,558,720)
SPEC=(('frostpine_timber','Lumberjack','ORIGINS-Canonical-Frostpine-OFF.zip','origins_canonical_frostpine',1,6,600),('stormfern_fiber','Herbalist','ORIGINS-Canonical-Stormfern-OFF.zip','origins_canonical_stormfern',2,5,500),('blackglass_copper','Miner','ORIGINS-Canonical-Blackglass-Copper-OFF.zip','origins_canonical_blackglass',3,7,700))
def h(raw):return sha256(raw).hexdigest()
def need(ok,msg):
 if not ok:raise ValueError(msg)
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def uid(x):
 try:return type(x) is str and str(UUID(x))==x and UUID(x).int!=0
 except (ValueError,TypeError):return False
def hv(x):return type(x) is str and re.fullmatch('[0-9a-f]{64}',x) is not None
def level(xp):
 need(type(xp) is int and 0<=xp<=720,'invalid gathering XP');return sum(xp>=t for t in CURVE)
class Book:
 def __init__(self,archive):
  need(h(archive)==PACKSET,'exact final OFF providers required');self.source={}
  with ZipFile(BytesIO(archive)) as z:
   for material,profession,pack,ns,i,award,renew in SPEC:
    with ZipFile(BytesIO(z.read('REVIEW_ONLY/'+pack))) as p:
     pre=f'data/{ns}/function/profession/';parts={k:p.read(pre+k+'.mcfunction') for k in ('add','derive','award','final')};a=parts['add'].decode();d=parts['derive'].decode();r=parts['award'].decode();f=parts['final'].decode()
     need(a==f'scoreboard players add @s owpg_x{i} {award}\nreturn run function {ns}:profession/announce\n' and f==f'scoreboard players set @s owpg_x{i} 720\nreturn run function {ns}:profession/announce\n','canonical XP amount/cap changed')
     need([int(t) for t,l in re.findall(rf'owpg_x{i} matches (\d+)\.\. run scoreboard players set @s owpg_l{i} (\d+)',d)]==list(CURVE[1:]) and f'owpg_x{i} matches ..{720-award}' in r and f'owpg_x{i} matches {721-award}..719' in r,'canonical level curve or clamp changed')
     self.source[material]=(i-1,award,renew,h(b'origins/final-gather-xp-source/1\n'+b''.join(k.encode()+b'='+h(parts[k]).encode()+b'\n' for k in sorted(parts))))
@dataclass(frozen=True)
class Progress:
 owner:str;world:str;stage:str;revision:int;last_event:str|None;xp:tuple
 def valid(self):return uid(self.owner) and uid(self.world) and self.stage==GEOMETRY and type(self.revision) is int and self.revision>=0 and (self.last_event is None if self.revision==0 else uid(self.last_event)) and type(self.xp) is tuple and len(self.xp)==3 and all(type(t) is int and 0<=t<=720 for t in self.xp)
@dataclass(frozen=True)
class Wear:
 key:str;owner:str;world:str;serial:str;native_unit_sha:str;issuer_sha:str;uses:int
 def valid(self):return self.key in ('owze_dur','owrh_uses2','owrh_uses3') and all(uid(v) for v in (self.owner,self.world,self.serial)) and hv(self.native_unit_sha) and hv(self.issuer_sha) and type(self.uses) is int and 0<=self.uses<=12
@dataclass(frozen=True)
class PaidGather:
 event:str;owner:str;world:str;session:str;stage:str;material:str;grade:int;tick:int;before_due:int;after_due:int;wear_before:int;wear_after:int;selected:int;output_slot:int;tool_serial:str;tool_digest:str;inventory_before:str;inventory_after:str;source_sha:str;independent_native_final_hit:bool;shared_stock_started:bool;exclusive_player_freeze:bool;wear_before_vector:tuple;wear_after_vector:tuple
@dataclass(frozen=True)
class Mark:
 paid:PaidGather;before:Progress;after:Progress
 def digest(self):return h(b'origins/final-gather-xp-mark/2\n'+canon(asdict(self)))
def plan(book,p,before):
 need(type(book) is Book and type(p) is PaidGather and type(before) is Progress and before.valid() and all(uid(v) for v in (p.event,p.owner,p.world,p.session)) and p.event!=before.last_event and (p.owner,p.world,p.stage)==(before.owner,before.world,GEOMETRY),'new exact final same-file gather event required')
 need(all(v is True for v in (p.independent_native_final_hit,p.shared_stock_started,p.exclusive_player_freeze)) and type(p.grade) is int and 1<=p.grade<=3 and type(p.tick) is int and 0<=p.tick<=2**63-701 and type(p.before_due) is int and 0<=p.before_due<=p.tick and type(p.selected) is int and 0<=p.selected<9 and type(p.output_slot) is int and 0<=p.output_slot<36 and uid(p.tool_serial) and hv(p.tool_digest) and type(p.wear_before) is int and 3<=p.wear_before<=12 and p.wear_after==p.wear_before-3 and hv(p.inventory_before) and hv(p.inventory_after) and p.inventory_before!=p.inventory_after,'exact planned inventory/wear/stock STARTED evidence required')
 item=book.source.get(p.material);need(item is not None,'unsupported gather source');i,award,renew,source=item;keys=('owze_dur','owrh_uses2','owrh_uses3');
 for vector in (p.wear_before_vector,p.wear_after_vector):
  need(type(vector) is tuple and 1<=len(vector)<=3 and all(type(v) is Wear and v.valid() and (v.owner,v.world)==(p.owner,p.world) for v in vector) and tuple(v.key for v in vector)==tuple(sorted(set(v.key for v in vector))) and len({v.serial for v in vector})==len(vector),'complete exact ordered issued tool wear vector required')
 selected=[v for v in p.wear_before_vector if v.key==keys[i] and v.serial==p.tool_serial and v.native_unit_sha==p.tool_digest and v.uses==p.wear_before];need(len(selected)==1 and p.wear_after_vector==tuple(replace(v,uses=p.wear_after) if v==selected[0] else v for v in p.wear_before_vector),'exact one-tool wear debit; all other wear retained');need(p.source_sha==source and p.after_due==p.tick+renew,'exact source/stock interval required')
 xp=list(before.xp);xp[i]=min(720,xp[i]+award);return Mark(p,before,replace(before,revision=before.revision+1,last_event=p.event,xp=tuple(xp)))
if __name__=='__main__':
 p=ArgumentParser(description=__doc__);p.add_argument('packset',type=Path);a=p.parse_args();b=Book(a.packset.read_bytes());print(json.dumps({'geometry':GEOMETRY,'sources':b.source,'curve':CURVE,'nativeMounted':False},sort_keys=True))
