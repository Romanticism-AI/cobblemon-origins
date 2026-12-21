"""Exact 41-slot commercial inventory plan. No live writer or receipt synthesis."""
from dataclasses import dataclass,replace
from hashlib import sha256
import json
import re
from uuid import UUID

from iceglass_commercial_miner import Order, Tool, PICK, MATERIALS, MAX_USES,     integer, uid, need, tool, Refused

DOMAIN=b'origins/iceglass-native-unit/1\n'
def digest(text):return sha256(DOMAIN+text.encode()).hexdigest()
def hv(s):return type(s) is str and re.fullmatch('[0-9a-f]{64}',s) is not None

def material_text(index):
    kind='ore' if index<3 else 'ingot'
    q=index%3+1
    model=423213 if index<3 else 423214
    item='raw_iron' if index<3 else 'iron_ingot'
    name='Ore' if index<3 else 'Ingot'
    return ('{components:{"minecraft:custom_data":{origins_forge:{'+kind+':1b,quality:'+str(q)+
       ',realm:1}},"minecraft:custom_model_data":'+str(model)+',"minecraft:custom_name":\'"Frostiron '+name+' Q'+
       str(q)+'"\'},count:1,id:"minecraft:'+item+'"}')
MATERIAL_DIGESTS=tuple(digest(material_text(i)) for i in range(6))

def uuid_array(v):
    n=UUID(v).int
    a=[(n>>s)&0xffffffff for s in (96,64,32,0)]
    return '[I;'+','.join(str(x if x<2**31 else x-2**32) for x in a)+']'
def pick_text(owner, serial, uses):
    return ('{components:{"minecraft:custom_data":{origins_forge:{commercial:1b,owner:'+uuid_array(owner)+
        ',realm:1,serial:'+uuid_array(serial)+',tier:2,uses:'+str(uses)+
        '}},"minecraft:custom_model_data":423215,"minecraft:custom_name":\'"Moraine Pick"\',"minecraft:unbreakable":{}},count:1,id:"minecraft:stone_pickaxe"}')

@dataclass(frozen=True)
class Cell:
    unit_digest:str       # canonical native full component digest normalized to count=1
    count:int
    material:int|None=None
    commercial_tool:Tool|None=None

@dataclass(frozen=True)
class InventorySlots:
    owner:str
    session:str
    world:str
    revision:int
    selected:int
    cells:tuple

@dataclass(frozen=True)
class Plan:
    order:Order
    before:InventorySlots
    after:InventorySlots
    edited:tuple
    before_sha256:str
    after_sha256:str

def snapshot_sha(s):
    return sha256(json.dumps((s.owner,s.session,s.world,s.revision,s.selected,
        [None if c is None else (c.unit_digest,c.count,c.material) for c in s.cells]),
        separators=(',',':')).encode()).hexdigest()

def check_slots(s,order,before=True):
    need(type(s) is InventorySlots and (s.owner,s.session,s.world)==(order.owner,order.session,order.world)
         and integer(s.revision,order.revision+(not before),order.revision+(not before))
         and integer(s.selected,0,8) and type(s.cells) is tuple and len(s.cells)==41,'exact current 41-slot native snapshot required')
    counts=[0]*6
    commercial=[]
    for i,c in enumerate(s.cells):
        if c is None:continue
        need(type(c) is Cell and hv(c.unit_digest) and integer(c.count,1,64),'invalid native unit/count')
        if c.material is not None:
            need(integer(c.material,0,5) and c.unit_digest==MATERIAL_DIGESTS[c.material] and c.commercial_tool is None,
                 'noncanonical commercial material component')
            if i<36:counts[c.material]+=c.count
        elif c.commercial_tool is not None:
            t=c.commercial_tool
            need(type(t) is Tool and uid(t.owner) and uid(t.serial) and integer(t.uses,0,MAX_USES)
                 and c.count==1 and c.unit_digest==digest(pick_text(t.owner,t.serial,t.uses)),'noncanonical commercial pick component')
            commercial.append((i,t))
        else:
            need(c.unit_digest not in MATERIAL_DIGESTS and c.unit_digest not in tuple(digest(pick_text(order.owner,order.serial,u)) for u in range(MAX_USES+1)),
                 'commercial component classification omitted')
    need(tuple(counts)==(order.before if before else order.after),'native slot material aggregate mismatch')
    return commercial

def material_cell(i,count):return Cell(MATERIAL_DIGESTS[i],count,i)
def pick_cell(t):return Cell(digest(pick_text(t.owner,t.serial,t.uses)),1,None,t)

def build(order,before):
    need(type(order) is Order and order.action in ('issue','harvest','smelt','repair','recovery')
         and all(uid(v) for v in (order.owner,order.session,order.world,order.nonce,order.serial))
         and integer(order.old_uses,0,MAX_USES) and integer(order.new_uses,0,MAX_USES)
         and all(type(s) is tuple and len(s)==6 and all(integer(n,0,2304) for n in s) for s in (order.before,order.after)),
         'invalid authorized commercial order')
    tools=check_slots(before,order)
    cells=list(before.cells)
    if order.action=='issue':
        need(not tools and integer(order.slot,0,35) and cells[order.slot] is None and
             order.before==order.after and order.old_uses==0 and order.new_uses==MAX_USES,'issuer cannot overwrite an item or mint an extra tool')
        t=Tool(PICK,order.owner,order.serial,1,2,423215,'minecraft:stone_pickaxe',order.new_uses,'mainhand' if order.slot==before.selected else 'inventory')
        cells[order.slot]=pick_cell(t)
    else:
        need(len(tools)==1 and tools[0][0]==before.selected and tool(tools[0][1],order.owner,order.serial,order.old_uses,'mainhand'),
             'exact unique selected commercial pick required; duplicate/foreign tool in any slot fails')
        t=tools[0][1]
        deltas=[b-a for a,b in zip(order.before,order.after,strict=True)]
        # Conservation guards deliberately do not allow an authorized order to
        # add arbitrary items or consume unrelated inventory components.
        gains=[(i,d) for i,d in enumerate(deltas) if d>0]
        debits=[(i,-d) for i,d in enumerate(deltas) if d<0]
        if order.action=='harvest':
            need(len(gains)==1 and gains[0][0]<3 and gains[0][1]==1 and not debits and
                 order.old_uses-order.new_uses==3,'invalid harvest conservation')
        elif order.action=='smelt':
            need(len(gains)==1 and len(debits)==1 and gains[0]==(debits[0][0]+3,1)
                 and debits[0][0]<3 and debits[0][1]==2 and order.old_uses==order.new_uses,'invalid smelt conservation')
        elif order.action=='recovery':
            need(gains==[(3,1)] and sum(d for _,d in debits)==2 and all(i<3 for i,_ in debits)
                 and order.old_uses==order.new_uses<3,'invalid recovery conservation')
            remaining=2;expected=[]
            for i in range(3):
                take=min(remaining,order.before[i]);remaining-=take
                if take:expected.append((i,take))
            need(debits==expected,'mixed recovery must debit least grades first')
        else:
            need(not gains and len(debits)==1 and 3<=debits[0][0]<=5 and debits[0][1]==1 and
                 order.new_uses==min(MAX_USES,order.old_uses+8+2*(debits[0][0]-3)) and
                 order.new_uses>order.old_uses and order.slot is None,'invalid repair conservation')
        # Output slot must be vacant BEFORE debit, so clearing a resource may
        # never opportunistically create delivery space after reservation.
        if gains:
            need(integer(order.slot,0,35) and cells[order.slot] is None,'reserved empty output slot unavailable')
        for i,amount in debits:
            for slot,c in enumerate(cells[:36]):
                if c is None or c.material!=i:continue
                take=min(amount,c.count)
                cells[slot]=None if take==c.count else replace(c,count=c.count-take)
                amount-=take
                if not amount:break
            need(amount==0,'exact debit could not be placed')
        for i,amount in gains:cells[order.slot]=material_cell(i,amount)
        if order.old_uses!=order.new_uses:cells[before.selected]=pick_cell(replace(t,uses=order.new_uses))
    after=replace(before,revision=before.revision+1,cells=tuple(cells))
    after_tools=check_slots(after,order,False)
    need(len(after_tools)==1 and after_tools[0][1].owner==order.owner and after_tools[0][1].serial==order.serial
         and after_tools[0][1].uses==order.new_uses,'tool conservation failed')
    return Plan(order,before,after,tuple(i for i,(a,b) in enumerate(zip(before.cells,after.cells)) if a!=b),
                snapshot_sha(before),snapshot_sha(after))

def verify_observed(plan,observed):
    """Verify exact atomic save snapshot supplied independently to a host.
    This comparison alone is NOT proof a native durable save actually occurred.
    """
    try:return type(plan) is Plan and plan==build(plan.order,plan.before) and observed==plan.after and snapshot_sha(observed)==plan.after_sha256
    except (Refused,TypeError,AttributeError,ValueError):return False
