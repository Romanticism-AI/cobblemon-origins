"""OFF single-slot regional Cook item exchange; no cross-save XP atomicity claim."""
from argparse import ArgumentParser
from pathlib import Path
import json,re
from stormfern_usable_repair_reserve import bundle,js,read,need
import staged_cook_site_certification as cert
import regional_cook_expansion as e
from canonical_tool_issue import SLOTS

BASE='d41a9092a4abf7d3d6967cadd1c4fddda9df5bd9a6ed898bf8effbf19babb3ba'
SHORE='Shore-Field-Cook-Scoped-XP-OFF.zip';SILT='ORIGINS-Rushwater-Siltbud-Cook-LINKED-OFF.zip';SOOT='ORIGINS-Ember-Scrape-Sootcap-Cook-OFF.zip'
SALVE='ORIGINS-Meltwater-Lantern-Salve-Q2-OFF.zip';CHALK='ORIGINS-Blackglass-Survey-Chalk-OFF.zip'
PINS={SHORE:'8d9ba90a84c37cecf14ee49caad0b3be9fb5cda81266bc21a72abef4862f71f6',SILT:'99f5ee2d41fedcc883ace9b369f0111527b0e57ac0fd75eb946b63d4ae4ca159',SOOT:'45974d1f32eae1fa9ed95342a56dfd81e902f3d9467fc85892403c38f58b691e'}
ROOT='REVIEW_ONLY/';SP='data/origins_private_shore_pith/function/';META='origins-regional-cook-single-slot-exchange.json'
SHORE_STOCK='minecraft:wheat[custom_data={origins_seed:{key:"river_pith",quality:1}},!minecraft:custom_model_data]'


def slot_count(i,cost):return f'data entity @s Inventory[{{Slot:{i-1}b,count:{cost}}}]'
def scan(obj,stock,cost):
    return [f'execute if score @s {obj} matches 0 if items entity @s {slot} {stock} if {slot_count(i,cost)} run scoreboard players set @s {obj} {i}' for i,slot in enumerate(SLOTS,1)]
def tell(text):return 'tellraw @s '+json.dumps({'text':text})
def setv(o,n):return f'scoreboard players set @s {o} {n}'
def output_checks(i,slot,slot_obj,ok,food):
    prefix=f'execute if score @s {slot_obj} matches {i} if score @s {ok} matches 1'
    return [f'{prefix} unless items entity @s {slot} {food} run '+setv(ok,0),f'{prefix} unless {slot_count(i,1)} run '+setv(ok,0)]
def put(f,k,lines):f[k]=('\n'.join(lines)+'\n').encode()
def metadata(realm,source,qualities,cost):return js({'schema':'origins/regional-cook-single-slot-exchange/1','active':False,'realm':realm,'predecessor':source,'qualities':qualities,'exactStackCost':cost,
     'rawAndOutputSameSlot':True,'emptySlotRequired':False,'inventoryMutatingCommandsPerOrderMaximum':1,'fullInventoryPossibleWithExactStack':True,'multiIngredientCraftsUnchanged':True,'crossSaveXpCrashAtomic':False,'nativeTransactionObserved':False})


def base_variant(raw,realm,shore_sha):
    name=SILT if realm==2 else SOOT;b=e.BASES[realm];cost=2 if realm==2 else 3;qualities=list(range(1,3 if realm==2 else 4));old=read(raw,PINS[name]);f=dict(old)
    for q in qualities:
        order=b.B+f'cook/order/{q}.mcfunction';deliver=b.B+f'cook/deliver/{q}.mcfunction';o=old[order].decode().splitlines();d=old[deliver].decode().splitlines();stock=b.stock(q);food=b.food(q)
        probe=f'execute store result score @s {b.COUNT} run clear @s {stock} 0';debit=f'execute store result score @s {b.COUNT} run clear @s {stock} {cost}'
        need(o.count(probe)==o.count(debit)==1 and o.index(probe)<o.index(debit),'exact old clear/debit path missing')
        start=o.index(probe);end=o.index(setv(b.PAID,q));need(o.index(debit)<end,'old payout order changed')
        put(f,order,[*o[:start],*scan(b.SLOT,stock,cost),f'execute unless score @s {b.SLOT} matches 1..36 run return run '+tell(f'Split exactly {cost} genuine Q{q} ingredients into one main inventory stack. No ingredients spent.'),*o[end:]])
        need(d[:3]==[f'execute unless score @s {b.PAID} matches {q} run return 0',setv(b.PAID,0),setv(b.OK,0)] and d[-1]==setv(b.SLOT,0),'old delivery authority changed')
        need(len(d[3:-1])==36 and all('unless items entity @s ' in v and f' with {food} 1' in v for v in d[3:-1]),'old item output changed')
        writes=[]
        for i,slot in enumerate(SLOTS,1):
            writes.append(f'execute if score @s {b.SLOT} matches {i} if items entity @s {slot} {stock} if {slot_count(i,cost)} store success score @s {b.OK} run item replace entity @s {slot} with {food} 1')
            writes.extend(output_checks(i,slot,b.SLOT,b.OK,food))
        put(f,deliver,[*d[:3],*writes,d[-1]])
    menu=b.B+'cook/offer.mcfunction';body=old[menu].decode();prefix='Rushwater Cook: spend 2 genuine buds of the same quality.' if realm==2 else 'Ember Scrape Cook: spend 3 genuine Sootcaps of one quality.'
    need(body.count(prefix)==1,'exact old scoped menu text not found');f[menu]=body.replace(prefix,f'Cook: split exactly {cost} genuine same-quality resources into one main inventory stack.').encode()
    meta_name='origins-rushwater-siltbud-cook.json' if realm==2 else 'origins-ember-scrape-sootcap-cook.json';info=json.loads(old[meta_name]);need(info['sources']['articunoCookCurve']==PINS[SHORE],'old Shore dependency pin differs');info['sources']['articunoCookCurve']=shore_sha;f[meta_name]=js(info)
    f[META]=metadata(realm,PINS[name],qualities,cost)
    expected={b.B+f'cook/{kind}/{q}.mcfunction' for q in qualities for kind in ('order','deliver')}|{menu,meta_name}
    need({k for k in old if old[k]!=f[k]}==expected and set(f)-set(old)=={META},'unintended base Cook command change')
    return bundle(f)


def shore_variant(raw):
    old=read(raw,PINS[SHORE]);f=dict(old);order=SP+'cook/order.mcfunction';o=old[order].decode().splitlines()
    probe=f'execute store result score @s owxsh_count run clear @s {SHORE_STOCK} 0';debit=f'execute store result score @s owxsh_paid run clear @s {SHORE_STOCK} 2'
    need(o.count(probe)==o.count(debit)==1,'exact old Shore clear path missing');start=o.index(probe);end=o.index(setv('owcx_cake_paid',1));need(o.index(debit)<end,'Shore paid ordering changed')
    put(f,order,[*o[:start],setv('owxsh_slot',0),*scan('owxsh_slot',SHORE_STOCK,2),
       'execute unless score @s owxsh_slot matches 1..36 run return run '+tell('Split exactly two authentic River Pith Q1 into one main inventory stack. No Pith spent.'),setv('owxsh_paid',0),*o[end:]])
    for i,slot in enumerate(SLOTS,1):
        name=SP+f'cook/place/{i}.mcfunction';lines=old[name].decode().splitlines();need(len(lines)==6 and lines[3]=='execute unless score @s owxsh_paid matches 2 run return 0' and lines[5].startswith(f'execute unless items entity @s {slot} * store success score @s owxsh_ok run item replace entity @s {slot} with '),'old Shore placement changed')
        food=lines[5].split(' with ',1)[1].removesuffix(' 1')
        put(f,name,[*lines[:3],'execute unless score @s owxsh_paid matches 0 run return 0',lines[4],
            f'execute unless items entity @s {slot} {SHORE_STOCK} run return 0',f'execute unless {slot_count(i,2)} run return 0',
            f'execute store success score @s owxsh_ok run item replace entity @s {slot} with {food} 1',*output_checks(i,slot,'owxsh_slot','owxsh_ok',food),
            'execute if score @s owxsh_ok matches 1 run scoreboard players set @s owxsh_paid 2'])
    menu=SP+'cook/desk.mcfunction';body=old[menu].decode();prior='Two authentic River Pith Q1 make one Meltwater Trail Cake Q1.';need(body.count(prior)==1,'old scoped Shore menu missing');f[menu]=body.replace(prior,'Split exactly two authentic River Pith Q1 into one main inventory stack to make one Meltwater Trail Cake Q1.').encode()
    f[META]=metadata(1,PINS[SHORE],[1],2)
    need({k for k in old if old[k]!=f[k]}=={order,menu}|{SP+f'cook/place/{i}.mcfunction' for i in range(1,37)} and set(f)-set(old)=={META},'unexpected Shore paid change')
    return bundle(f)


def rebind(raw,pin,name,field,before,after):
    old=read(raw,pin);f=dict(old);info=json.loads(f[name]);need(info[field]==before and info['active'] is False,'old exact metadata peer mismatch');info[field]=after;f[name]=js(info);return bundle(f)

def build(base):
    source=read(base,BASE);proof=json.loads(source['Compatibility-Proof.json']);members=cert.c.c.c.manifest(source);need(proof['members']==members and len(members)==29 and proof['defaultOff'] is True,'wrong exact certification review')
    need(tuple(SLOTS)==tuple([f'hotbar.{i}' for i in range(9)]+[f'inventory.{i}' for i in range(27)]),'slot NBT index policy changed')
    dst=dict(source);shore=shore_variant(source[ROOT+SHORE]);dst[ROOT+SHORE]=shore
    for realm,name in ((2,SILT),(3,SOOT)):dst[ROOT+name]=base_variant(source[ROOT+name],realm,e.h(shore))
    dst[ROOT+SALVE]=rebind(source[ROOT+SALVE],members[SALVE],'origins-meltwater-lantern-salve.json','shoreSha256',PINS[SHORE],e.h(shore))
    dst[ROOT+CHALK]=rebind(source[ROOT+CHALK],members[CHALK],'origins-blackglass-survey-chalk.json','sootcapPeerSha256',PINS[SOOT],e.h(dst[ROOT+SOOT]))
    after=cert.c.c.c.manifest(dst);need({k for k in members if members[k]!=after[k]}=={SHORE,SILT,SOOT,SALVE,CHALK},'unintended provider delta')
    # Existing historical source pins remain in provenance, but no stale
    # actual dependency remains embedded in another runtime provider.
    for name in (SILT,SOOT,SALVE,CHALK):
        actual=read(dst[ROOT+name],after[name]);need(not any(PINS[SHORE].encode() in v for k,v in actual.items() if k!=META) and not any(PINS[SOOT].encode() in v for k,v in actual.items() if k!=META),'old genuine runtime peer remains')
    resolution=proof['runtimePeerResolution'].copy()
    for realm,name in ((2,SILT),(3,SOOT)):resolution[str(realm)]={**resolution[str(realm)],'priorRuntimePeer':resolution[str(realm)]['runtimePeer'],'runtimePeer':after[name]}
    report={**proof,'schema':'origins/current-regional-cook-single-slot-exchange-review/1','predecessor':BASE,'members':after,'unchangedPriorPacks':24,'runtimePeerResolution':resolution,
       'regionalAtomicItemExchange':{name:{'prior':members[name],'new':after[name],'maximumInventoryWrites':1,'exactStackCost':3 if name==SOOT else 2} for name in (SHORE,SILT,SOOT)},
       'sourceMetadataOnlyPeerRebindings':[SALVE,CHALK],'sequentialCertificateProviderUnchanged':True,'craftCostsQualityOutputXpUnchanged':True,'crossSaveXpCrashAtomic':False,'nativeTransactionObserved':False,'runtimeActivated':False,'notAPlayableRelease':True}
    dst['Compatibility-Proof.json']=js(report);dst['README.txt']=b'OFF single-slot regional Cook exchange review. Exact stack cost only. No live transaction, cross-save XP atomicity, enablement or installation.\n'
    return bundle(dst),report

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('base',type=Path);p.add_argument('out',type=Path);r=p.parse_args();raw,proof=build(r.base.read_bytes())
    with r.out.open('xb') as f:f.write(raw)
    print(json.dumps({'archive':e.h(raw),**proof},sort_keys=True))
