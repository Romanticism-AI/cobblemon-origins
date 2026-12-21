"""OFF protected-world capture supply design from exact released Cobblemon recipe.
No physical placement, server registration, ordinary recipe replacement or capture reward authority.
"""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
from dataclasses import dataclass,asdict,replace
from hashlib import sha256
from uuid import UUID
from types import MappingProxyType
import json,re,sys
WORLD=Path(__file__).resolve().parents[1]
for sub in ('platform','continental','qa','fishing'):sys.path.insert(0,str(WORLD/sub))
from compose_final_physical_providers import Actual
from compact_realm_access_routes import PASSABLE
GEOMETRY='cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e'
COBBLEMON='77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978'
RECIPE='b711c90e20488c6fe05c9cfb229d489ff212ed497294d4663ca679b7556ca43e'
TAG='f81d0d2b9031ef189867df43d28a33368069f06d7911ad48be54d427722efe5e'
SURVEY=Path(__file__).with_name('capture_ball_regional_survey.json')
SURVEY_SHA='257120c982a366fd5a751040c48275921af54be6af2b271afc8e82544ad50129'
REALMS=('Articuno','Zapdos','Moltres');APR='cobblemon:red_apricorn';RAW='minecraft:raw_copper';METAL='minecraft:copper_ingot';BALL='cobblemon:poke_ball';ITEMS=(APR,RAW,METAL,BALL)
REFILL=1200;HITS=3;HIT_CADENCE=6;REFINE_TICKS=40;ASSEMBLE_TICKS=40

def h(x):return sha256(x).hexdigest()
def need(x,msg):
 if not x:raise ValueError(msg)
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def u(v):
 try:return type(v) is str and str(UUID(v))==v and UUID(v).int!=0
 except (ValueError,TypeError):return False
def hv(v):return type(v) is str and re.fullmatch('[0-9a-f]{64}',v) is not None
class Review:
 def __init__(self,jar,geometry,survey):
  need(h(jar)==COBBLEMON and h(geometry)==GEOMETRY and h(survey)==SURVEY_SHA,'exact released stock recipe and final native survey required')
  with ZipFile(BytesIO(jar)) as z:
   recipe=z.read('data/cobblemon/recipe/poke_ball.json');tag=z.read('data/cobblemon/tags/item/tier_1_poke_ball_materials.json');need(h(recipe)==RECIPE and h(tag)==TAG,'released recipe/tag changed');r=json.loads(recipe);t=json.loads(tag)
   need(r['type']=='minecraft:crafting_shaped' and r['pattern']==[' t ','lcr',' b '] and r['result']=={'count':4,'id':BALL} and set(r['key'])=={'b','c','l','r','t'} and all(r['key'][k]=={'item':APR} for k in 'blrt') and r['key']['c']=={'tag':'cobblemon:tier_1_poke_ball_materials'} and t['values']==['#c:ingots/copper'] and not t['replace'],'wrong exact stock recipe')
  s=json.loads(survey);need(s['geometry']==GEOMETRY and set(s['realms'])==set(REALMS),'wrong true geometry/realm roster');g=Actual(geometry);self.nodes={};self.cert={};self.vertical={};self.survey_sha=h(survey);self.recipe_sha=RECIPE
  passable=set(PASSABLE)|{'minecraft:brown_mushroom','minecraft:air'}
  def dry(p):
   x,y,z=p;return g.get(x,y-1,z) not in passable|{'minecraft:water'} and g.get(x,y,z) in passable and g.get(x,y+1,z) in passable
  for realm in REALMS:
   a=s['realms'][realm];route=[tuple(p) for p in a['route']];need(len(route)==121 and route[0]==tuple(a['home']) and len(a['nodes'])==5 and a['roundTripEdges']==240 and all(dry(p) for p in route),'actual dry route changed')
   for q,p in zip(route,route[1:]):
    x,y,z=q;xx,yy,zz=p;need(abs(x-xx)+abs(z-zz)==1 and abs(y-yy)<=1 and (yy<=y or g.get(x,y+2,z) in passable) and (yy>=y or g.get(xx,y+1,zz) in passable),'native route step obstructed')
   for i,n in enumerate(a['nodes']):
    stance=tuple(n['stance']);host=tuple(n['host']);x,y,z=host;sx,sy,sz=stance;need(route[n['routeStep']]==stance and host not in route and y==sy and abs(x-sx)+abs(z-sz)==1 and n['resource']==(APR if i<4 else RAW) and n['id'] not in self.nodes,'wrong independent candidate host footprint')
    for dx,dy,dz,m in ((x,y-1,z,n['hostSupport']),(x,y,z,'minecraft:air'),(x,y+1,z,'minecraft:air'),(sx,sy-1,sz,n['stanceSupport']),(sx,sy,sz,'minecraft:air'),(sx,sy+1,sz,'minecraft:air')):g.guard(dx,dy,dz,m)
    self.nodes[n['id']]={**n,'realm':realm,'refill':REFILL,'hits':HITS,'hostNotAuthored':True}
   need(a['nodes'][-1]['routeStep']==120,'exact balanced round trip');self.cert[realm]=a['roundTripEdges'];vertical=sum(p[1]!=q[1] for q,p in zip(route,route[1:]));need(a['roundTripUpSteps']==a['roundTripDownSteps']==vertical,'native vertical count differs');self.vertical[realm]=vertical
  g.z.close();need(len(self.nodes)==15 and self.vertical=={'Articuno':27,'Zapdos':25,'Moltres':26},'expected balanced route/host census');self.nodes=MappingProxyType({k:MappingProxyType({**v,'stance':tuple(v['stance']),'host':tuple(v['host'])}) for k,v in self.nodes.items()})

@dataclass(frozen=True)
class StockRegistry:
 world:str;geometry:str;released_jar:str;unit_digests:tuple;actual_loaded_native_verified:bool
 def get(self,item):return dict(self.unit_digests).get(item)
 def valid(self):return u(self.world) and self.geometry==GEOMETRY and self.released_jar==COBBLEMON and self.actual_loaded_native_verified is True and type(self.unit_digests) is tuple and len(self.unit_digests)==4 and all(type(v) is tuple and len(v)==2 for v in self.unit_digests) and set(dict(self.unit_digests))==set(ITEMS) and len(set(dict(self.unit_digests).values()))==4 and all(hv(v) for v in dict(self.unit_digests).values())
@dataclass(frozen=True)
class Cell:
 item:str;digest:str;count:int;plain_stock:bool
 def valid(self):return type(self.item) is str and hv(self.digest) and type(self.count) is int and 1<=self.count<=64 and type(self.plain_stock) is bool
@dataclass(frozen=True)
class Snapshot:
 owner:str;world:str;realm:str;level:int;artisan:int;blacksmith:int;revision:int;last_nonce:str|None;cells:tuple;credits:tuple
 def valid(self):return u(self.owner) and u(self.world) and self.realm in REALMS and type(self.level) is int and 3<=self.level<=10 and type(self.artisan) is int and 1<=self.artisan<=10 and type(self.blacksmith) is int and 1<=self.blacksmith<=10 and type(self.revision) is int and self.revision>=0 and (self.last_nonce is None if self.revision==0 else u(self.last_nonce)) and len(self.cells)==41 and all(v is None or type(v) is Cell and v.valid() for v in self.cells) and len(self.credits)==4 and all(type(n) is int and 0<=n<=2**31-1 for n in self.credits)
@dataclass(frozen=True)
class Request:
 nonce:str;owner:str;world:str;realm:str;action:str;tick:int;bench_radius_verified:bool;paid_workshop_authority:bool;exclusive_native_writer:bool;vanilla_stock_recipe_suppressed:bool
@dataclass(frozen=True)
class Plan:
 request:Request;before:Snapshot;after:Snapshot;debits:tuple;outputs:tuple;work_ticks:int

def plan(registry,request,s):
 need(type(registry) is StockRegistry and registry.valid() and type(s) is Snapshot and s.valid() and type(request) is Request and u(request.nonce) and request.nonce!=s.last_nonce and (request.owner,request.world,request.realm)==(s.owner,s.world,s.realm) and registry.world==s.world and type(request.tick) is int and 0<=request.tick<=2**63-1201 and all(v is True for v in (request.bench_radius_verified,request.paid_workshop_authority,request.exclusive_native_writer,request.vanilla_stock_recipe_suppressed)),'independent exact capture workshop/native stock custody required')
 if request.action=='blacksmith_refine':inputs=((RAW,1),);result=(METAL,1);duration=REFINE_TICKS
 elif request.action=='artisan_assemble':inputs=((APR,4),(METAL,1));result=(BALL,4);duration=ASSEMBLE_TICKS
 else:raise ValueError('unsupported capture economy action')
 cells=list(s.cells);credits=list(s.credits);debits=[];outputs=[]
 for item,n in inputs:
  idx=ITEMS.index(item);need(credits[idx]>=n,'no independently earned stock credits (vanilla/gift/replay insufficient)');remain=n
  for i,c in enumerate(cells[:36]):
   if c is not None and c.plain_stock is True and (c.item,c.digest)==(item,registry.get(item)):
    spend=min(c.count,remain);debits.append((i,item,spend));cells[i]=None if spend==c.count else replace(c,count=c.count-spend);remain-=spend
    if remain==0:break
  need(remain==0,'actual exact plain stock absent; custom repair materials not eligible');credits[idx]-=n
 item,remain=result
 for i,c in enumerate(cells[:36]):
  if c is not None and c.plain_stock and (c.item,c.digest)==(item,registry.get(item)) and c.count<64:
   amount=min(64-c.count,remain);outputs.append((i,item,amount));cells[i]=replace(c,count=c.count+amount);remain-=amount
   if not remain:break
 if remain:
  for i,c in enumerate(cells[:36]):
   if c is None:amount=min(64,remain);outputs.append((i,item,amount));cells[i]=Cell(item,registry.get(item),amount,True);remain-=amount
   if not remain:break
 need(remain==0,'whole stock output capacity absent; no input/credit spent');credits[ITEMS.index(item)]+=result[1];need(credits[ITEMS.index(item)]<=2**31-1,'stock credit cap')
 after=replace(s,revision=s.revision+1,last_nonce=request.nonce,cells=tuple(cells),credits=tuple(credits));return Plan(request,s,after,tuple(debits),tuple(outputs),duration)
if __name__=='__main__':
 p=ArgumentParser(description=__doc__);p.add_argument('jar',type=Path);p.add_argument('geometry',type=Path);a=p.parse_args();r=Review(a.jar.read_bytes(),a.geometry.read_bytes(),SURVEY.read_bytes());print(json.dumps(dict(schema='origins/capture-regional-stock-review/1',geometry=GEOMETRY,sourceJar=COBBLEMON,recipe=RECIPE,tag=TAG,survey=SURVEY_SHA,actualHostGuards=90,nodes=len(r.nodes),dryRoundTripEdges=r.cert,roundTripUpSteps=r.vertical,roundTripDownSteps=r.vertical,refillTicks=REFILL,harvestHits=HITS,minimumHitCadence=HIT_CADENCE,processingTicks=REFINE_TICKS+ASSEMBLE_TICKS,repairWearSpent=0,physicalPlacement=False,nativeHostMounted=False,stockRecipeExecuted=False),sort_keys=True))
