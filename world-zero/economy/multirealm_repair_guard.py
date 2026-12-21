"""Exact post-debit repair solvability for optional signature paid craft review."""
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import json

from multirealm_gather_conservation import RECIPES,reachable_basic
from signature_recipes import Context, quote

POLICY='3188639e47d45a1917c016b19f4b918118fc324fc3db0d17968c352bee2986b3'
REALMS={
 'Articuno':('stillwing_axe',),
 'Zapdos':('stormkeeper_shears',),
 'Moltres':('ashford_pick',),
}
RELEVANT={
 'Articuno':{'frostpine_timber','frostiron_ingot','frostiron_ore','frostiron_brace','stillwing_repair_kit'},
 'Zapdos':{'stormfern_fiber','stormfern_wrap'},
 'Moltres':{'blackglass_copper','blackglass_rivet','cistern_fitting'},
}

@dataclass(frozen=True)
class ToolState:
    key:str
    uses:int
    issued:bool
    exact_custody:bool
    gather_route:bool
    repair_route:bool

@dataclass(frozen=True)
class RecoverySnapshot:
    realm:str
    policy_sha256:str
    tools:tuple
    stocks:tuple # ((material/key, exact grade or 0 for basic kit), units)
    future_craft_capacity:bool

@dataclass(frozen=True)
class RecoveryRoute:
    tool:str
    current_uses:int
    future_cuts:int
    residual:int
    route:str
    minimum_raw:int
    available_raw:int

def need(v,msg):
    if not v:raise ValueError(msg)
def count(stock,key):return sum(stock.get(('material/'+key,q),0) for q in range(4))
def integer(v,lo,hi):return type(v) is int and lo<=v<=hi
def recipe_source():
    p=Path(__file__).resolve().parents[1]/'profession_chains.json';raw=p.read_bytes()
    need(sha256(raw).hexdigest()==RECIPES,'reviewed canonical recipe graph changed')
    graph=json.loads(raw);by={r['id']:r['inputs'] for r in graph['recipes']}
    need(by['stormfern_wrap']=={'stormfern_fiber':2} and by['blackglass_rivet']=={'blackglass_copper':2} and
         by['cistern_fitting']=={'blackglass_rivet':1,'blackglass_copper':1},'canonical basic repair prices changed')
    return by

def checked_stock(snapshot,recipe_materials):
    allowed={'material/'+k for k in RELEVANT[snapshot.realm]}|{key for key,_ in recipe_materials}
    need(type(snapshot.stocks) is tuple and len(snapshot.stocks)<=45,'bounded full repair stock required')
    stock={}
    for row in snapshot.stocks:
        need(type(row) is tuple and len(row)==2 and type(row[0]) is tuple and len(row[0])==2,'malformed repair stock')
        key,units=row;item,grade=key
        need(item in allowed and integer(grade,0,3) and integer(units,0,2304) and key not in stock,
             'unknown, duplicate or invalid repair stock')
        need((grade==0)==(item=='material/stillwing_repair_kit'),'repair material grade mismatch')
        stock[key]=units
    names={k for k,_ in recipe_materials}
    for item in names:
        for grade in (1,2,3):
            need(stock.get((item,grade),0)==recipe_materials.get((item,grade),0),'quoted recipe and full native stock disagree')
    return stock

def route(tool,stock,future_capacity):
    max_wear=18 if tool.key=='moraine_pick' else 12
    need(type(tool) is ToolState and integer(tool.uses,0,max_wear)
         and tool.issued is True and tool.exact_custody is True and tool.gather_route is True and tool.repair_route is True,
         'actual issued tool, custody and accessible resource/repair path required')
    cuts=tool.uses//3;residue=tool.uses%3
    def value(label,cost,available):return RecoveryRoute(tool.key,tool.uses,cuts,residue,label,cost,available)
    if tool.key=='stillwing_axe':
        if count(stock,'stillwing_repair_kit'):return value('retained basic Repair Kit',0,0)
        if count(stock,'frostiron_brace'):return value('retained Frostiron Brace',0,0)
        a=count(stock,'frostpine_timber')+cuts
        if future_capacity and a>=2:return value('two real Timber for Repair Kit',2,a)
    elif tool.key=='stormkeeper_shears':
        if count(stock,'stormfern_wrap'):return value('retained usable Stormfern Wrap',0,0)
        a=count(stock,'stormfern_fiber')+cuts
        if future_capacity and a>=2:return value('two real Fiber for Q1 Wrap',2,a)
    elif tool.key=='ashford_pick':
        if count(stock,'cistern_fitting'):return value('retained usable Cistern Fitting',0,0)
        a=count(stock,'blackglass_copper')+cuts
        if future_capacity and count(stock,'blackglass_rivet') and a>=1:return value('retained Rivet plus one real Copper',1,a)
        if future_capacity and a>=3:return value('three real Copper for Rivet and Fitting',3,a)
    elif tool.key=='moraine_pick':
        if count(stock,'frostiron_ingot'):return value('retained Frostiron Ingot',0,0)
        a=count(stock,'frostiron_ore')+cuts
        if future_capacity and a>=2:return value('two real Ore, mixed recovery only after residual',2,a)
    raise ValueError('craft would strand '+tool.key+': no reachable post-debit repair')

def post_debit(snapshot,recipe_materials,planned,*,forge_qualified):
    recipe_source()
    need(type(snapshot) is RecoverySnapshot and snapshot.realm in REALMS and snapshot.policy_sha256==POLICY
         and type(snapshot.future_craft_capacity) is bool and type(forge_qualified) is bool,'exact OFF conservation policy required')
    need(type(recipe_materials) is dict and type(planned.debits) is tuple,'exact recipe quote required')
    stock=checked_stock(snapshot,recipe_materials)
    for item,grade,units in planned.debits:
        if not item.startswith('material/'):continue
        key=item,grade;need(integer(grade,1,3) and integer(units,1,2304) and stock.get(key,0)>=units,'exact material debit exceeds witnessed stock')
        stock[key]-=units
    need(type(snapshot.tools) is tuple and len(snapshot.tools)<=2 and all(type(t) is ToolState for t in snapshot.tools),'bounded tool evidence required')
    tools={t.key:t for t in snapshot.tools};required=set(REALMS[snapshot.realm])
    if snapshot.realm=='Articuno' and (forge_qualified or 'moraine_pick' in tools):required.add('moraine_pick')
    need(set(tools)==required and len(tools)==len(snapshot.tools),'missing, duplicate or foreign issued repair tool')
    return tuple(route(tools[k],stock,snapshot.future_craft_capacity) for k in sorted(required))

def quote_with_recovery(book,output,path,context,materials,drops,snapshot):
    need(type(context) is Context and type(snapshot) is RecoverySnapshot and snapshot.realm==context.realm,'repair witness realm mismatch')
    planned=quote(book,output,path,context,materials,drops)
    routes=post_debit(snapshot,materials,planned,forge_qualified=book.recipes[output].forge_qualification)
    return planned,routes
