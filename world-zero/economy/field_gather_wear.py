"""Closed native gathering-to-field wear conservation bridge for exact six sites."""
from dataclasses import dataclass,replace
import json,re
import field_use_native_cas as x
import workshop_native_cas as w
from iceglass_commercial_miner import need,uid,integer
FROST='9922e003d5a847130ab04adfdee10a37fb37e7b8f3b733f7ec709bc24a0efd76'
STORM='618fa4f0ad6f0752477deb6c3ce3f633c2123f6a1e69467d781c9779a312d454'
COPPER='c256b86fd82ea31ab627828e24502f9e6e56bc79dda6595536ea5ff332a76de4'
@dataclass(frozen=True)
class Site:
    key:str;wear_key:str;material:str;renew:int;source_sha:str
class Book:
    def __init__(self,field_book,frost,copper,*,stormfern=None):
        need(type(field_book) is x.Book and w.h(frost)==FROST and w.h(copper)==COPPER,'exact current extraction pack pair required')
        self.field=field_book;self.sites={}
        for data,pin,ns,group,keys,wear,material,renew in (
          (frost,FROST,'origins_canonical_frostpine','finish',('kettle','outwash','shoulder'),'owze_dur','frostpine_timber',600),
          (copper,COPPER,'origins_canonical_blackglass','harvest',('basalt_shoulder','calcite_rib','dry_fan'),'owrh_uses3','blackglass_copper',700)):
            f=w.read(data,pin)
            for key in keys:
                raw=f[f'data/{ns}/function/{group}/{key}.mcfunction'];s=raw.decode()
                need(s.count('scoreboard players remove @s '+wear+' 3')==1 and f'@s {wear} matches 3..12' in s and re.search(r'scoreboard players add #\S+ \w+ '+str(renew)+r'$',s,re.M),'exact old gathering wear/regrowth changed')
                self.sites[key]=Site(key,wear,material,renew,w.h(raw))
        if stormfern is not None:
            need(w.h(stormfern)==STORM and field_book.stormfern_service_sha is not None,'exact scoped Stormfern shared pool source required')
            f=w.read(stormfern,STORM);p='data/origins_canonical_stormfern/function/'
            for key in ('bank','clay','shelf'):
                raw=f[p+f'finish/{key}.mcfunction'];src=raw.decode();strike=f[p+f'windfold/strike/{key}.mcfunction'].decode()
                need('scoreboard players remove @s owrh_uses2 3' in src and f'scoreboard players add #sf_{key} owxsf_ready 500' in src and 'owwf_from matches 1..2' in strike and 'owwf_left = @s owwf_leave' in strike and 'owxsf_until 100' in strike and 'owxsf_delta matches 8..14' in strike,'exact shared Stormfern origin/lease/quality changed')
                self.sites['stormfern_'+key]=Site('stormfern_'+key,'owrh_uses2','stormfern_fiber',500,w.h(raw))

@dataclass(frozen=True)
class Receipt:
    nonce:str;owner:str;world:str;session:str;stage:str;site:str;grade:int;tick:int;before_due:int;after_due:int;slot:int;source_sha:str
    before:x.Snapshot;after:x.Snapshot;native_save_sha:str;native_same_file:bool;independent_native_hits:bool;shared_node_lease:bool;shared_owner_freeze:bool;durable:bool
    origin:int=1;leave_count:int=0
def material_digest(material,q):
    if material=='frostpine_timber':text='{components:{"minecraft:custom_data":{stillwing:{quality:'+str(q)+',timber:1b}},"minecraft:custom_model_data":423211,"minecraft:custom_name":'+chr(39)+'"Frostpine Timber · Q'+str(q)+'"'+chr(39)+'},count:1,id:"minecraft:stick"}'
    elif material=='stormfern_fiber':text='{components:{"minecraft:custom_data":{origins_realm_harvest:{gather:1b,quality:'+str(q)+',realm:2}},"minecraft:custom_model_data":423231,"minecraft:custom_name":'+chr(39)+'"Stormfern Fiber Q'+str(q)+'"'+chr(39)+'},count:1,id:"minecraft:string"}'
    else:text='{components:{"minecraft:custom_data":{origins_realm_harvest:{gather:1b,quality:'+str(q)+',realm:3}},"minecraft:custom_model_data":423233,"minecraft:custom_name":'+chr(39)+'"Blackglass Copper Q'+str(q)+'"'+chr(39)+'},count:1,id:"minecraft:raw_copper"}'
    return w.h(b'origins/iceglass-native-unit/1\n'+text.encode())
def validate(book,r):
    need(type(r) is Receipt and all(uid(v) for v in (r.nonce,r.owner,r.world,r.session)) and r.stage==w.SHELF_GEOMETRY and integer(r.grade,1,3) and integer(r.tick,0,2**63-701) and integer(r.before_due,0,r.tick) and integer(r.slot,0,35) and w.hv(r.native_save_sha) and all(v is True for v in (r.native_same_file,r.independent_native_hits,r.shared_node_lease,r.shared_owner_freeze,r.durable)),'exact independent current native gathering receipt required')
    site=book.sites.get(r.site);need(site is not None and site.source_sha==r.source_sha and r.after_due==r.tick+site.renew,'exact site source and shared regrowth required')
    need(integer(r.origin,1,2) and integer(r.leave_count,0,2147483000) and (site.material=='stormfern_fiber' or (r.origin,r.leave_count)==(1,0)),'foreign/shared gathering origin witness')
    a,b=r.before,r.after
    need(type(a) is x.Snapshot and type(b) is x.Snapshot and a.stage==b.stage==r.stage and a.inventory.owner==r.owner and a.inventory.session==r.session and a.inventory.world==r.world and a.revision+1==b.revision and b.last_nonce==r.nonce and a.speed_until==b.speed_until and a.inventory.progress==b.inventory.progress and a.inventory.revision==b.inventory.revision and a.inventory.last_nonce==b.inventory.last_nonce,'native field gather state scope differs')
    req=w.Request(r.nonce,r.owner,r.world,r.session,r.tick,'frostiron_brace',r.grade)
    w.check_snapshot(book.field.book,a.inventory,req);w.check_snapshot(book.field.book,b.inventory,req)
    tools=[t for t in a.wear if t.key==site.wear_key];need(len(tools)==1 and tools[0].uses>=3,'exact issued tool cannot spend three wear');tool=tools[0]
    need((tool.owner,tool.world)==(r.owner,r.world) and a.inventory.cells[a.inventory.selected] is not None and a.inventory.cells[a.inventory.selected].native_unit_sha==tool.native_unit_sha,'exact held issued tool missing')
    wear=tuple(replace(t,uses=t.uses-3) if t==tool else t for t in a.wear);need(b.wear==wear,'native gathering wear conservation failed')
    old=a.inventory.cells[r.slot];new=b.inventory.cells[r.slot];need(new is not None and (new.key,new.grade)==(site.material,r.grade) and new.native_unit_sha==material_digest(site.material,r.grade) and new.count==((old.count+1) if old is not None else 1),'exact one output resource required')
    if old is not None:
        need(site.material=='blackglass_copper' and old.count<64 and (old.native_unit_sha,old.key,old.grade,old.selector_sha)==(new.native_unit_sha,new.key,new.grade,new.selector_sha),'Frostpine must use empty slot; Blackglass may exact-stack')
    need(all(i==r.slot or a.inventory.cells[i]==b.inventory.cells[i] for i in range(41)),'unrelated native inventory changed')
    eligible=[]
    if site.material=='blackglass_copper':
        eligible=[i for i,v in enumerate(a.inventory.cells[:36]) if v is not None and v.count<64 and (v.key,v.grade,v.native_unit_sha)==(site.material,r.grade,material_digest(site.material,r.grade))]
    expected=eligible[0] if eligible else next((i for i,v in enumerate(a.inventory.cells[:36]) if v is None),-1)
    need(r.slot==expected,'actual first eligible stack or empty native output differs')
    return r
