"""Closed Workshop whole-player transaction plan, bound to actual recipe pack."""
from dataclasses import dataclass,asdict,replace
from hashlib import sha256
from pathlib import Path
from typing import Protocol
import json,re
from stormfern_usable_repair_reserve import read,projected
from profession_chains import compile_graph,canonical_pred,result,MASTER
from iceglass_commercial_miner import (SHELF_GEOMETRY,SHELF_REGION,verify_shelf_geometry,Profile,Receipt,Authority,profile as earned_profile,tool as commercial_tool,BENCH,MAX_USES,uid,integer,need,stable,Refused)
from iceglass_slot_plan import MATERIAL_DIGESTS

REVIEW='f3337de19f6841df17c07d0374fac279e5f13123aa2f74cc9aaadbbc56daa197'
GRAPH='e30d1f0082446a826fbb2314b8dd510fd2b7fd17c0e0864df9f6eca1495ac4f6'
WORKSHOP='b9c1df9182f192d02b43df32c75c3016b14e4ece3faea0adceb45bd0da442630'
P='data/origins_professions/function/';REALMS=('articuno','zapdos','moltres');PROFS=('art','black','alch')
ACTIVE=('frostiron_brace','stormfern_wrap','reedlock_poultice','blackglass_rivet','cistern_fitting')
DOMAIN=b'origins/workshop-native-cas/1\n'
LEGACY_STAGE='02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7'
CURRENT_QUALIFICATION='90dc9e5bc8470a6878ead43d05e8a08739629d8edb2190bf2ddc1d647d1d4605'
CURRENT_COMMERCIAL='889cf7b41ff257d345987e5b48a8d8da131efeb90becf7ded21e005b0964a968'

def h(raw):return sha256(raw).hexdigest()
def digest(x):return sha256(DOMAIN+x.encode()).hexdigest()
def hv(x):return type(x) is str and re.fullmatch('[0-9a-f]{64}',x) is not None
def native_output(key,q,item):
    text='{components:{"minecraft:custom_data":{origins_craft:{key:"'+key+'",quality:'+str(q)+'}},"minecraft:custom_model_data":'+str(item["cmd"])+',"minecraft:custom_name":'+chr(39)+'"'+item["name"]+' Q'+str(q)+'"'+chr(39)+'},count:1,id:"minecraft:'+item["base"]+'"}'
    return h(b"origins/iceglass-native-unit/1\n"+text.encode())
def wire(x):return json.dumps(asdict(x),sort_keys=True,separators=(',',':'))
def snapsha(s):return digest(wire(s))

@dataclass(frozen=True)
class Recipe:
    key:str;code:int;realm:str;profession:str;grade:int;inputs:tuple;selectors:tuple;output_spec:str;output_selector:str;native_output_sha:str
    award:int;first:int;practice_min:int;exact_grade:bool;check_sha:str;court_sha:str

class Book:
    def __init__(self,graph,workshop,*,physical_geometry=None):
        need(h(graph)==GRAPH and h(workshop)==WORKSHOP,'exact reviewed recipe graph and Workshop required');data=json.loads(graph);compile_graph(data);f=read(workshop,WORKSHOP)
        self.recipes={};self.catalog={};self.graph=GRAPH;self.workshop=WORKSHOP
        self.stage=LEGACY_STAGE if physical_geometry is None else verify_shelf_geometry(physical_geometry)
        for r in data['recipes']:
            if r['id'] not in ACTIVE:continue
            key=r['id'];realm=r['realm'];craftprof={'Artisan':'art','Blacksmith':'black','Alchemist':'alch'}[r['profession']];exact=realm=='articuno'
            for q in (1,2,3):
                raw=f[P+f'craft/{key}/{q}.mcfunction'].decode();check=f[P+f'craft/check/{key}/{q}.mcfunction'];court=f[P+f'court/{realm}.mcfunction'];desc=result(data,key,q)
                need(not re.search(rb'(?:give @s|item replace)|run clear @s .+ [1-9]\d*$',check,re.M),'native check performs inventory mutation')
                selectors=tuple((material,grade,canonical_pred(data,material,grade)) for material,n in r['inputs'].items() for grade in ((q,) if exact else range(q,4)))
                expected_queries=[s for _,_,s in selectors];queries=re.findall(r'run clear @s (.+) 0$',raw,re.M)
                need(queries==expected_queries,'actual grade selection/recipe terms differ')
                charges=re.findall(r'run clear @s (.+) ([1-9]\d*)$',raw,re.M);expected=[]
                for material,n in r['inputs'].items():
                    for grade in ((q,) if exact else range(q,4)):
                        s=canonical_pred(data,material,grade);expected.extend([(s,str(n))] if exact else [(s,'1')]*n)
                need(charges==expected,'actual emitted debit term or least-grade order changed')
                deliver=f[P+f'conservation/deliver/craft/{key}/{q}.mcfunction'].decode();need(deliver.count(' with '+desc+' 1')==36,'actual recipe output differs')
                award=f[P+f'craft_profession/award/{key}/{q}.mcfunction'].decode();base=re.search(r'scoreboard players set @s owcpx_gain (\d+)$',award,re.M);bonus=re.search(r'execute if score @s owcpx_f\d+ matches 0 run scoreboard players add @s owcpx_gain (\d+)$',award,re.M)
                need(base is not None and bonus is not None and f'return run function origins_professions:craft_profession/commit/{craftprof}' in award,'actual paid XP source differs')
                if q>1:need(f'Practice {r["profession"]} here before crafting Q{q}' in raw and f'matches {MASTER[q]}..' in raw,'actual grade practice threshold differs')
                for material,grade,s in selectors:self.catalog[material,grade]=digest(s)
                outselector=digest(canonical_pred(data,key,q));self.catalog[key,q]=outselector
                self.recipes[key,q]=Recipe(key,r['code'],realm,craftprof,q,tuple(r['inputs'].items()),selectors,desc,outselector,native_output(key,q,data["items"][key]),int(base[1]),int(bonus[1]),MASTER[q],exact,h(check),h(court))
        need(len(self.recipes)==15,'only current 15 paid grade recipes supported')

@dataclass(frozen=True)
class Cell:
    # Full normalized native stack fingerprint and exact selector witness.
    native_unit_sha:str; key:str|None;grade:int|None;selector_sha:str|None;count:int

@dataclass(frozen=True)
class Progress:
    rank:tuple; practice:tuple; xp:tuple; first_paid:tuple

@dataclass(frozen=True)
class Snapshot:
    owner:str;world:str;session:str;revision:int;last_nonce:str|None;selected:int;cells:tuple;progress:Progress

@dataclass(frozen=True)
class Request:
    nonce:str;owner:str;world:str;session:str;tick:int;recipe:str;grade:int

@dataclass(frozen=True)
class CommercialCredit:
    issuer:Receipt;smelt:Receipt;earned:Profile;native_custody_sha:str;native_same_file_verified:bool
    geometry:str|None=None;region:str|None=None;qualification_pack:str|None=None;commercial_pack:str|None=None
    issuer_native_payload:str|None=None;smelt_native_payload:str|None=None

@dataclass(frozen=True)
class Eligibility:
    request:Request;before_sha:str;check_sha:str;court_sha:str;output_descriptor_sha:str;output_native_unit_sha:str
    native_check_passed:bool;authenticated:bool;adventure:bool;living:bool;grounded:bool;station_loaded:bool;screen_empty:bool
    xp_gate:bool;exclusive_owner_fence:bool;other_transaction_pending:bool;forge_qualified:bool
    issued_herbal_tool:bool;herbal_wear:int;ordinary_herbal_tool:bool;issued_mining_tool:bool;mining_wear:int;residual_fitting_eligible:bool
    credit:CommercialCredit|None=None

@dataclass(frozen=True)
class Plan:
    request:Request;recipe:Recipe;before:Snapshot;after:Snapshot;before_sha:str;after_sha:str;debits:tuple;output_slot:int;award:int;credit_nonce:str|None;stage:str


def check_snapshot(book,s,request):
    need(type(s) is Snapshot and (s.owner,s.world,s.session)==(request.owner,request.world,request.session) and all(uid(v) for v in (s.owner,s.world,s.session)) and integer(s.revision) and (s.last_nonce is None or uid(s.last_nonce)) and (s.revision==0)==(s.last_nonce is None) and integer(s.selected,0,8),'exact owner/world/session/revision snapshot required')
    need(type(s.cells) is tuple and len(s.cells)==41,'whole persistent 41-slot snapshot required')
    identities={}
    for cell in s.cells:
        if cell is None:continue
        need(type(cell) is Cell and hv(cell.native_unit_sha) and integer(cell.count,1,64),'invalid native cell')
        if cell.key is None:need(cell.grade is None and cell.selector_sha is None,'unclassified cell cannot masquerade as recipe stock')
        else:
            need((cell.key,cell.grade) in book.catalog and cell.selector_sha==book.catalog[cell.key,cell.grade],'native selector identity changed')
            if (cell.key,cell.grade) in book.recipes:need(cell.native_unit_sha==book.recipes[cell.key,cell.grade].native_output_sha,'not exact paid craft native fingerprint')
            if cell.key=='frostiron_ingot':need(cell.native_unit_sha==MATERIAL_DIGESTS[2+cell.grade],'not exact commercial Ingot native fingerprint')
        identity=(cell.key,cell.grade,cell.selector_sha);need(identities.get(cell.native_unit_sha,identity)==identity,'ambiguous native fingerprint classification');identities[cell.native_unit_sha]=identity
    p=s.progress;need(type(p) is Progress and type(p.rank) is tuple and len(p.rank)==3 and all(integer(v,0,2**31-2) for v in p.rank) and type(p.practice) is tuple and len(p.practice)==9 and all(integer(v,0,2**31-2) for v in p.practice) and type(p.xp) is tuple and len(p.xp)==3 and all(integer(v,0,576) for v in p.xp) and type(p.first_paid) is tuple and tuple(sorted(set(p.first_paid)))==p.first_paid and all(type(q) is int and q in (10,20,30,40,50) for q in p.first_paid),'invalid native profession progression')

def custody_digest(i,s):
    return h(b'origins/current-commercial-custody/1\n'+i.encode()+b'\n'+s.encode())

def current_credit_from_journal(journal,issuer_nonce,smelt_nonce,earned):
    # Exact readback from the current durable ledger; no legacy receipt adapter.
    from iceglass_commercial_miner import CURRENT_SCHEMA,decode
    from iceglass_native_commit import decode_saved
    need(journal.schema==CURRENT_SCHEMA and journal.geometry==SHELF_GEOMETRY,'current native commercial ledger required')
    i,s=journal.current_receipt(issuer_nonce),journal.current_receipt(smelt_nonce)
    def reconstruct(raw):
        order=decode(json.dumps(json.loads(raw)['order'],sort_keys=True,separators=(',',':')))
        p=decode_saved(raw,order);pick=next(c.commercial_tool for c in p.after.cells if c is not None and c.commercial_tool is not None)
        return Receipt(order,p.after.revision,order.after,pick,order.slot,True)
    return CommercialCredit(reconstruct(i),reconstruct(s),earned,custody_digest(i,s),True,SHELF_GEOMETRY,SHELF_REGION,CURRENT_QUALIFICATION,CURRENT_COMMERCIAL,i,s)

def credit_check(credit,request,grade,stage):
    need(type(credit) is CommercialCredit and credit.native_same_file_verified is True and hv(credit.native_custody_sha),'commercial Frostiron custody receipt absent')
    if stage==SHELF_GEOMETRY:
        need((credit.geometry,credit.region,credit.qualification_pack,credit.commercial_pack)==(SHELF_GEOMETRY,SHELF_REGION,CURRENT_QUALIFICATION,CURRENT_COMMERCIAL),'commercial custody must be issued and smelted by exact current physical shelf authority')
        from iceglass_native_commit import decode_saved
        from iceglass_slot_plan import check_slots,snapshot_sha
        raws=(credit.issuer_native_payload,credit.smelt_native_payload)
        need(all(type(v) is str and 0<len(v)<=131072 for v in raws) and custody_digest(*raws)==credit.native_custody_sha,'exact current durable native issue/smelt payloads required')
        for raw,r in zip(raws,(credit.issuer,credit.smelt),strict=True):
            need(type(r) is Receipt,'commercial receipt missing')
            proof=decode_saved(raw,r.order);picks=check_slots(proof.after,r.order,before=False)
            need(proof.geometry==SHELF_GEOMETRY and proof.native_same_file_receipt is True and proof.durable_readback is True and hv(proof.player_save_sha256) and hv(proof.before_sha256) and proof.after_sha256==snapshot_sha(proof.after) and proof.after.revision==r.revision and len(picks)==1 and picks[0][1]==r.tool,'stored current native custody proof differs')
    else:
        need(stage==LEGACY_STAGE and all(v is None for v in (credit.geometry,credit.region,credit.qualification_pack,credit.commercial_pack,credit.issuer_native_payload,credit.smelt_native_payload)),'historical closed review must not alias current authority')
    p=credit.earned
    class Historical:
        def profile(self,owner):return p
    earned_profile(Historical(),request.owner,BENCH)
    i,s=credit.issuer,credit.smelt
    need(type(i) is Receipt and type(s) is Receipt and i.atomic is True and s.atomic is True,'native durable commercial issuer/smelt receipt missing')
    a,b=i.order,s.order
    need(a.action=='issue' and b.action=='smelt' and a.owner==b.owner==p.player==request.owner and a.world==b.world==p.world==request.world and a.profile_id==b.profile_id==p.profile_id and a.session==p.session and a.serial==b.serial and a.tick==p.tick<=b.tick<=request.tick and i.revision==a.revision+1 and s.revision==b.revision+1 and a.revision<b.revision and a.before==a.after and i.stock==a.after and s.stock==b.after and a.old_uses==0 and a.new_uses==MAX_USES and integer(a.slot,0,35) and i.slot==a.slot and integer(b.slot,0,35) and s.slot==b.slot,'commercial provenance chain mismatch')
    need(i.tool.hand in ('mainhand','inventory') and commercial_tool(i.tool,request.owner,a.serial,MAX_USES,i.tool.hand) and commercial_tool(s.tool,request.owner,b.serial,b.new_uses,'mainhand'),'commercially issued exact Moraine Pick required')
    delta=tuple(y-x for x,y in zip(b.before,b.after,strict=True));expected=tuple(-2 if q==grade-1 else 1 if q==grade+2 else 0 for q in range(6))
    need(delta==expected and b.old_uses==b.new_uses and uid(b.nonce),'two exact same-grade commercial Ore smelt receipt required, no training or recovery conversion')
    return b.nonce

def counts(s,key):return tuple(sum(c.count for c in s.cells if c is not None and c.key==key and c.grade==q) for q in (1,2,3))

def plan(book,request,before,eligibility):
    need(type(request) is Request and all(uid(v) for v in (request.nonce,request.owner,request.world,request.session)) and integer(request.tick) and integer(request.grade,1,3),'invalid native Workshop request')
    r=book.recipes.get((request.recipe,request.grade));need(r is not None,'dormant or unapproved recipe')
    check_snapshot(book,before,request);p=before.progress;ri=REALMS.index(r.realm);pi=PROFS.index(r.profession);practice_index=ri*3+pi
    need(type(eligibility) is Eligibility and eligibility.request==request and eligibility.before_sha==snapsha(before) and eligibility.check_sha==r.check_sha and eligibility.court_sha==r.court_sha and eligibility.output_descriptor_sha==digest(r.output_spec) and eligibility.output_native_unit_sha==r.native_output_sha,'exact native court/check/output witness required')
    need(all(x is True for x in (eligibility.native_check_passed,eligibility.authenticated,eligibility.adventure,eligibility.living,eligibility.grounded,eligibility.station_loaded,eligibility.screen_empty,eligibility.xp_gate,eligibility.exclusive_owner_fence)) and eligibility.other_transaction_pending is False,'native qualification/fresh frozen owner scope missing')
    need(all(type(x) is bool for x in (eligibility.forge_qualified,eligibility.issued_herbal_tool,eligibility.ordinary_herbal_tool,eligibility.issued_mining_tool,eligibility.residual_fitting_eligible)) and integer(eligibility.herbal_wear,0,12) and integer(eligibility.mining_wear,0,12),'invalid typed reserve/tool witness')
    need(p.practice[practice_index]>=r.practice_min,'existing grade practice threshold not satisfied')
    credit=None
    if r.key=='frostiron_brace':
        need(eligibility.forge_qualified is True,'existing forge qualification missing');credit=credit_check(eligibility.credit,request,r.grade,book.stage)
    else:need(eligibility.credit is None,'unexpected commercial credit')
    if r.key=='reedlock_poultice' and eligibility.issued_herbal_tool:
        need(projected(eligibility.herbal_wear,counts(before,'stormfern_wrap'),counts(before,'stormfern_fiber'),r.grade,eligibility.ordinary_herbal_tool),'native reserve leaves no usable Wrap/recovery Fiber')
    if r.key=='blackglass_rivet' and sum(counts(before,'blackglass_copper'))<3:
        fitting=counts(before,'cistern_fitting');need(eligibility.issued_mining_tool is True and integer(eligibility.mining_wear,0,12) and (fitting[0]>0 or (fitting[1]+fitting[2]>0 and (eligibility.mining_wear==0 or eligibility.residual_fitting_eligible is True))),'native reserve leaves no Copper or usable Cistern Fitting')
    # Exact old preflight requires initially empty normal inventory slot.
    output=next((i for i,c in enumerate(before.cells[:36]) if c is None),None);need(output is not None,'old exact Craft output capacity absent')
    cells=list(before.cells);debits=[]
    for material,count in r.inputs:
        due=count
        for grade in ((r.grade,) if r.exact_grade else range(r.grade,4)):
            for i,cell in enumerate(cells):
                if due and cell is not None and (cell.key,cell.grade)==(material,grade):
                    take=min(due,cell.count);due-=take;debits.append((i,material,grade,take));cells[i]=replace(cell,count=cell.count-take) if take<cell.count else None
        need(due==0,'exact native eligible grade stock insufficient')
    need(cells[output] is None,'output cell no longer empty');cells[output]=Cell(eligibility.output_native_unit_sha,r.key,r.grade,r.output_selector,1)
    award=r.award+(r.first if r.code not in p.first_paid else 0);rank=list(p.rank);practice=list(p.practice);xp=list(p.xp);rank[ri]+=1;practice[practice_index]+=1;xp[pi]=min(576,xp[pi]+award)
    progress=Progress(tuple(rank),tuple(practice),tuple(xp),tuple(sorted(set(p.first_paid)|{r.code})))
    after=replace(before,revision=before.revision+1,last_nonce=request.nonce,cells=tuple(cells),progress=progress)
    check_snapshot(book,after,request)
    return Plan(request,r,before,after,snapsha(before),snapsha(after),tuple(debits),output,xp[pi]-p.xp[pi],credit,book.stage)
