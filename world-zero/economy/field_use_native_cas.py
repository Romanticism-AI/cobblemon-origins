"""OFF exact Workshop field-use transitions; all native writers remain unregistered."""
from dataclasses import dataclass,replace,asdict
import re,json
import workshop_native_cas as w
from iceglass_commercial_miner import SHELF_GEOMETRY,uid,integer,need
ACTIVE=('frostiron_brace','cistern_fitting','reedlock_poultice')
@dataclass(frozen=True)
class UseRecipe:
    key:str;grade:int;realm:str;wear_key:str|None;restore:int;max_before:int;effect_ticks:int;source_sha:str
class Book:
    def __init__(self,workshop_book,raw,*,stormfern=None):
        need(type(workshop_book) is w.Book and workshop_book.stage==SHELF_GEOMETRY and w.h(raw)==w.WORKSHOP,'exact current Workshop field source required')
        self.book=workshop_book;self.uses={};f=w.read(raw,w.WORKSHOP)
        for key in ACTIVE:
            for q in (1,2,3):
                body=f[w.P+f'use/{key}/{q}.mcfunction'].decode();r=workshop_book.recipes[key,q]
                need(body.count('run item modify entity @s weapon.offhand origins_professions:consume_one')==1 and 'weapon.offhand' in body and 'execute unless score @s owrp_ok matches 1 run return 0' in body,'field source debit changed')
                if key=='reedlock_poultice':
                    match=re.search(r'^effect give @s minecraft:speed (\d+) 0 true$',body,re.M);need(match is not None and int(match[1])==(2+q) and 'active_effects[{id:"minecraft:speed"}]' in body,'exact Speed formula changed')
                    row=UseRecipe(key,q,r.realm,None,0,0,20*int(match[1]),w.h(body.encode()))
                else:
                    match=re.search(r'^scoreboard players add @s (\w+) (\d+)$',body,re.M);need(match is not None,'field native wear source changed')
                    gate=re.search(r'execute unless score @s '+match[1]+r' matches 0\.\.(\d+) run return',body)
                    need(gate is not None and int(gate[1])+int(match[2])==12,'repair cap mismatch')
                    if key=='frostiron_brace':need(match[1]=='owze_dur' and int(match[2])==2+q*2 and 'custom_model_data=423210' in body,'Frostiron Brace restore changed')
                    else:need(match[1]=='owrh_uses3' and int(match[2])==(10 if q==1 else 12) and 'custom_model_data=423232' in body,'Cistern Fitting restore changed')
                    row=UseRecipe(key,q,r.realm,match[1],int(match[2]),int(gate[1]),0,w.h(body.encode()))
                self.uses[key,q]=row
        self.stormfern_service_sha=None
        if stormfern is not None:
            pin='618fa4f0ad6f0752477deb6c3ce3f633c2123f6a1e69467d781c9779a312d454';need(w.h(stormfern)==pin,'exact scoped Stormfern service source required')
            sf=w.read(stormfern,pin);p='data/origins_canonical_stormfern/function/';court=sf[p+'court.mcfunction']
            need(b'x=672.5,y=79,z=290.5,distance=..1.25' in court,'exact local service radius changed');self.stormfern_service_sha=w.h(court)
            for q in (1,2,3):
                body=sf[p+f'service/grade/{q}.mcfunction'].decode();restore=6+2*q
                need(f'owrh_uses2 matches 0..{12-restore}' in body and f'scoreboard players add @s owrh_uses2 {restore}' in body and 'custom_model_data=423230' in body and 'owxw_r2 matches 4' in body and 'run item modify entity @s weapon.offhand origins_canonical_stormfern:consume_one' in body,'exact native Wrap repair source changed')
                self.uses['stormfern_wrap',q]=UseRecipe('stormfern_wrap',q,'zapdos','owrh_uses2',restore,12-restore,0,w.h(body.encode()))
        self.residual_sha=w.h(f[w.P+'use/cistern_fitting/residual/eligible.mcfunction'])
        for q in (2,3):
            body=f[w.P+f'use/cistern_fitting/residual/{q}.mcfunction'].decode()
            need('execute unless score @s owcr_after = @s owcr_due run return 0' in body and 'scoreboard players set @s owrh_uses3 12' in body,'residual restore source changed')
@dataclass(frozen=True)
class Wear:
    key:str;owner:str;world:str;serial:str;native_unit_sha:str;issued_receipt_sha:str;uses:int
@dataclass(frozen=True)
class Snapshot:
    inventory:w.Snapshot;stage:str;revision:int;last_nonce:str|None;wear:tuple;speed_until:int
@dataclass(frozen=True)
class Request:
    nonce:str;owner:str;world:str;session:str;tick:int;key:str;grade:int
@dataclass(frozen=True)
class Eligibility:
    request:Request;before_sha:str;source_sha:str;stage:str;realm:str
    authenticated:bool;adventure:bool;living:bool;grounded:bool;court_loaded:bool;screen_empty:bool;exclusive_fence:bool;native_wear_authority:bool;other_writers_off:bool
    issued_tool:Wear|None;active_speed:bool;residual_bench:bool;residual_sha:str|None
    stormfern_service_verified:bool=False;stormfern_service_sha:str|None=None
@dataclass(frozen=True)
class Plan:
    request:Request;recipe:UseRecipe;before:Snapshot;after:Snapshot;before_sha:str;after_sha:str;spent:int
def digest(s):return w.digest(json.dumps(asdict(s),sort_keys=True,separators=(',',':')))
def plan(book,request,before,e):
    need(type(book) is Book and type(request) is Request and all(uid(x) for x in (request.nonce,request.owner,request.world,request.session)) and integer(request.tick,0,2**63-101) and integer(request.grade,1,3),'exact current field request')
    r=book.uses.get((request.key,request.grade));need(r is not None and type(before) is Snapshot and before.stage==SHELF_GEOMETRY and integer(before.revision,0,2**63-2) and (before.last_nonce is None)==(before.revision==0) and (before.last_nonce is None or uid(before.last_nonce)) and request.nonce!=before.last_nonce and integer(before.speed_until,0,2**63-1),'exact current field state')
    # Craft revision/progress remain unchanged; shared owner freeze spans both writer authorities.
    w.check_snapshot(book.book,before.inventory,w.Request(request.nonce,request.owner,request.world,request.session,request.tick,request.key,request.grade))
    need(type(before.wear) is tuple and all(type(t) is Wear and t.key in ('owze_dur','owrh_uses2','owrh_uses3') and (t.owner,t.world)==(request.owner,request.world) and uid(t.serial) and w.hv(t.native_unit_sha) and w.hv(t.issued_receipt_sha) and integer(t.uses,0,12) for t in before.wear) and len({t.key for t in before.wear})==len(before.wear),'invalid authoritative wear state')
    need(type(e) is Eligibility and e.request==request and e.before_sha==digest(before) and e.source_sha==r.source_sha and e.stage==before.stage and e.realm==r.realm and all(x is True for x in (e.authenticated,e.adventure,e.living,e.grounded,e.court_loaded,e.screen_empty,e.exclusive_fence,e.native_wear_authority,e.other_writers_off)) and all(type(x) is bool for x in (e.active_speed,e.residual_bench)),'independent native field eligibility absent')
    cells=list(before.inventory.cells);off=cells[40];need(off is not None and (off.key,off.grade)==(request.key,request.grade) and off.native_unit_sha==book.book.recipes[request.key,request.grade].native_output_sha,'exact paid crafted offhand unit required')
    wear=list(before.wear);speed=before.speed_until
    if r.key=="stormfern_wrap":need(e.stormfern_service_verified is True and e.stormfern_service_sha==book.stormfern_service_sha and book.stormfern_service_sha is not None,"exact Stormlee service/rank4 proof required")
    else:need(e.stormfern_service_verified is False and e.stormfern_service_sha is None,"foreign Stormfern service witness")
    if r.wear_key is not None:
        t=e.issued_tool;main=cells[before.inventory.selected]
        need(type(t) is Wear and t in wear and t.key==r.wear_key and main is not None and main.count==1 and main.native_unit_sha==t.native_unit_sha,'exact owner-bound held issued tool custody required')
        if request.key=='cistern_fitting' and request.grade>=2 and 1<=t.uses<=2:
            need(e.residual_bench is True and e.residual_sha==book.residual_sha,'residual premium fitting only at signed local bench');afterwear=12
        else:
            need(t.uses<=r.max_before and e.residual_sha is None,'tool has insufficient wear or ambiguous residual proof');afterwear=t.uses+r.restore
        wear[wear.index(t)]=replace(t,uses=afterwear)
    else:
        need(e.issued_tool is None and e.active_speed is False and speed<=request.tick and e.residual_sha is None,'existing Speed or foreign repair evidence; no poultice spent')
        speed=request.tick+r.effect_ticks
    cells[40]=replace(off,count=off.count-1) if off.count>1 else None
    after=replace(before,inventory=replace(before.inventory,cells=tuple(cells)),revision=before.revision+1,last_nonce=request.nonce,wear=tuple(wear),speed_until=speed)
    # No profession XP, practice, rank or craft nonce changes in field use.
    need(after.inventory.progress==before.inventory.progress and after.inventory.revision==before.inventory.revision,'unexpected craft progress')
    return Plan(request,r,before,after,digest(before),digest(after),1)
