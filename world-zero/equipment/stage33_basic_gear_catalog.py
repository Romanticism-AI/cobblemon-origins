"""Level 1–10 ordinary gear design with equal per-slot budgets and real regional supply candidates.
No new active model code, native effect, recipe authority, or issuance. Signature items are independent."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json,re
from stage33_signature_recipe_index import WORLD,CAT,CRAFT,HABITAT,decode,need,source_book

ROLES=("Warrior","Rogue","Hunter","Mage","Priest")
REALMS=("Articuno","Zapdos","Moltres")
SLOTS=("head","chest","legs","feet","necklace","ring_offense","ring_defense","relic","shield","Warrior","Rogue","Hunter","Mage","Priest")
POINTS={"head":2,"chest":3,"legs":2,"feet":2,"necklace":2,"ring_offense":1,"ring_defense":1,"relic":2,"shield":2,**{r:4 for r in ROLES}}
STAT_COST={"power":100,"max_health":100,"damage_reduction":70,"recovery":40,"spirit":100,"movement":50,"guard_recovery":50,"healing":100,"resource_capacity":100,"aim":100}
CAP={"power":1200,"max_health":1200,"damage_reduction":840,"recovery":400,"spirit":1200,"movement":500,"guard_recovery":500,"healing":1200,"resource_capacity":1200,"aim":900}
Q_ROLL={1:(70,80),2:(85,92),3:(96,100)}
PREFIX={"Articuno":("Frostpine","Moraine","Iceglass"),"Zapdos":("Reedlock","Fulgar","Thunderhead"),"Moltres":("Ashford","Blackglass","Ashen")}
NAMES={
 "Articuno":("Fur Hood","Quilted Vest","Wool Trousers","Mukluks","Pinebone Pendant","Inset Band","Hearth Ring","Winter Charm","Timber Buckler","Rimewood Club","Needle Knife","Winter Bow","Runewood Staff","Hearth Bell"),
 "Zapdos":("Brim Hood","Lamellar Vest","Reed Legwraps","High Boots","River Cord","Braided Band","Storm Ring","Stormreed Talisman","Reed Buckler","Reedbound Maul","Bramble Knives","Reedbow","Storm Rod","Reed Chime"),
 "Moltres":("Forge Helm","Plate Jacket","Tuff Legguards","Soot Boots","Cinder Pendant","Copper Clasp","Ashguard Band","Coalheart Charm","Forge Buckler","Headstone Mace","Flint Knives","Ashwood Bow","Ember Rod","Forge Bell"),
}
HIGH_NAMES={2:{"head":"Trail Helm","chest":"Fieldcoat","legs":"Field Legguards","feet":"Trail Boots","necklace":"Road Pendant","ring_offense":"Venture Band","ring_defense":"Watch Ring","relic":"Survey Charm","shield":"Trail Guard","Warrior":"Field Maul","Rogue":"Trail Blades","Hunter":"Longbow","Mage":"Field Scepter","Priest":"Aid Bell"},
             3:{"head":"Warden Helm","chest":"Warden Coat","legs":"Warden Legguards","feet":"Summit Boots","necklace":"Keeper Pendant","ring_offense":"Vanguard Seal","ring_defense":"Sentinel Ring","relic":"Realm Relic","shield":"Warden Shield","Warrior":"Vanguard Hammer","Rogue":"Ranger Blades","Hunter":"Sky Bow","Mage":"Keeper Focus","Priest":"Keeper Chime"}}
STAT_MAP={
 "Articuno":{"head":{"max_health":2},"chest":{"max_health":2,"damage_reduction":1},"legs":{"max_health":1,"damage_reduction":1},
   "feet":{"max_health":1,"guard_recovery":1},"necklace":{"resource_capacity":1,"healing":1},"ring_offense":{"spirit":1},"ring_defense":{"max_health":1}},
 "Zapdos":{"head":{"resource_capacity":1,"recovery":1},"chest":{"max_health":1,"damage_reduction":1,"resource_capacity":1},
   "legs":{"movement":1,"max_health":1},"feet":{"movement":2},"necklace":{"resource_capacity":1,"recovery":1},"ring_offense":{"recovery":1},"ring_defense":{"resource_capacity":1}},
 "Moltres":{"head":{"spirit":1,"power":1},"chest":{"max_health":1,"damage_reduction":1,"power":1},"legs":{"max_health":1,"spirit":1},
   "feet":{"movement":1,"power":1},"necklace":{"spirit":1,"resource_capacity":1},"ring_offense":{"power":1},"ring_defense":{"guard_recovery":1}},
}
SHARED={"relic":{"spirit":2},"shield":{"damage_reduction":1,"guard_recovery":1},"Warrior":{"power":3,"guard_recovery":1},
 "Rogue":{"power":3,"movement":1},"Hunter":{"power":3,"aim":1},"Mage":{"power":3,"resource_capacity":1},"Priest":{"healing":3,"spirit":1}}
DROP_PAIRS={
 "Articuno":(("Soft Down","Rock Fragment"),("Frost Silk","Glacial Shard"),("Dream Dust","Glacial Shard")),
 "Zapdos":(("Amber Plumage","Rock Fragment"),("Coiled Fleece","Pulse Fiber"),("Marsh Hide","Conductive Tuft")),
 "Moltres":(("Rat Tail","Basalt Fleck"),("Warm Fur","Cinder Scale"),("Dusk Soot","Crag Flake")),
}
CARRIER={"head":"minecraft:leather_helmet","chest":"minecraft:leather_chestplate","legs":"minecraft:leather_leggings","feet":"minecraft:leather_boots",
 "necklace":"minecraft:heart_of_the_sea","ring":"minecraft:heart_of_the_sea","relic":"minecraft:heart_of_the_sea","weapon":"minecraft:heart_of_the_sea","shield":"minecraft:shield"}
def slug(x):return re.sub('[^a-z0-9]+','_',x.lower()).strip('_')
def build(catalog,craft,habitat):
    decode(catalog,CAT);graph=decode(craft,CRAFT);physical=decode(habitat,HABITAT)
    policy,_,drop_rows=source_book(catalog)
    common={d['family']:next(x for x in d['drops'] if x['category']!='rare_signature') for d in drop_rows}
    rows=[]
    for realm in REALMS:
        for tier in (1,2,3):
            minlevel=1+3*(tier-1);prefix=PREFIX[realm][tier-1]
            for i,designation in enumerate(SLOTS):
                slot='weapon' if designation in ROLES else 'ring' if designation.startswith('ring_') else designation
                role=[designation] if designation in ROLES else ['Warrior'] if designation=='shield' else list(ROLES)
                label=prefix+' '+(NAMES[realm][i] if tier==1 else HIGH_NAMES[tier][designation])
                stats=STAT_MAP[realm].get(designation,SHARED.get(designation))
                need(sum(stats.values())==POINTS[designation],'unbalanced region item budget')
                stat_bps={k:points*tier*STAT_COST[k] for k,points in stats.items()}
                hard=designation in ('shield','Warrior','Rogue','Hunter','Mage','Priest') or designation in ('chest','legs') and realm=='Moltres'
                reagent=DROP_PAIRS[realm][tier-1][1 if hard else 0]
                providers=[s for s in physical['slots'] if s['realm']==realm and minlevel<=s['level']<=minlevel+2 and common[s['family']]['name']==reagent]
                need(providers,'basic gear drop must have primary signed physical home route')
                drop_ids={common[s['family']]['itemIdentity'] for s in providers};need(len(drop_ids)==1,'shared material identity changed')
                profession='Blacksmith' if hard and realm=='Moltres' else 'Artisan'
                if realm=='Articuno':
                    stock='frostpine_timber' if tier==1 else 'frostiron_brace';reserve={'frostpine_timber':2}
                elif realm=='Zapdos':
                    stock='stormfern_wrap';reserve={'stormfern_wrap':1,'stormfern_fiber':2}
                else:
                    stock='blackglass_rivet' if profession=='Blacksmith' else 'cistern_fitting'
                    reserve={'blackglass_copper':3,'cistern_fitting_q1':1}
                need(stock in graph['items'],'unknown native regional material')
                frame_count=(2 if hard or designation=='chest' else 1)+tier-1
                common_count=(3 if hard or designation=='chest' else 2)+tier-1
                identity='origins_equipment:'+realm.lower()+'/'+slug(label)
                rows.append({'identity':identity,'label':label,'realm':realm,'slot':slot,'designation':designation,'allowedRoles':role,'requiredLevel':minlevel,
                    'tier':tier,'nativeCarrierProposal':CARRIER[slot],'selectorModelId':None,'statBudgetPoints':POINTS[designation]*tier,
                    'maximumStatsBasisPoints':stat_bps,'qualityRollBasis':{str(q):list(bounds) for q,bounds in Q_ROLL.items()},
                    'recipe':{'profession':profession,'requiredProfessionTier':tier,'frameMaterial':stock,'frameUnits':frame_count,
                       'minimumMaterialQuality':tier,'commonDropName':reagent,'commonDropIdentity':next(iter(drop_ids)),'commonDropUnits':common_count,
                       'availableFromLevel':min(x['level'] for x in providers),'materialPhysicalHuntSites':sorted({x['site'] for x in providers}),
                       'postCraftProtectedReserves':reserve,'noRareDropRequired':True,
                       'dependencies':['commercial Frostiron qualification'] if realm=='Articuno' and tier>=2 else [],
                       'nativeProductionApproved':False},
                    'affixGroup':designation if slot=='ring' else None,'nativeIssuance':False,'nativeStatsApproved':False})
    need(len(rows)==126 and len({r['identity'] for r in rows})==126,'basic equipment identity roster differs')
    for tier in (1,2,3):
        for slot in SLOTS:
            cohort=[r['statBudgetPoints'] for r in rows if r['tier']==tier and r['designation']==slot]
            need(len(cohort)==3 and len(set(cohort))==1,'unequal realm budgets')
    return {'schema':'origins/stage33-basic-gear-catalog/1','catalog':CAT,'professionGraph':CRAFT,'physicalCandidate':HABITAT,
            'lootPolicy':policy,'rootGenre':'basic non-signature armor/accessory/role weapon','recipeTierCount':3,'itemCount':126,
            'realmTierCounts':{f'{realm}:{tier}':sum(r['realm']==realm and r['tier']==tier for r in rows) for realm in REALMS for tier in (1,2,3)},
            'statCapsBasisPoints':CAP,'spiritMeaning':'only proposed bonus to native elemental damage after an independently valid standard-root Bond affinity; no free element conversion',
            'duplicateRingPolicy':'only strongest same affixGroup; separate serial per ring; mixed realm permitted if acquisition and class/level verified',
            'signatureGearIndependent':True,'allOrdinaryGearNoRareRequired':True,'setBonus':False,'nativeStatEffects':False,'activation':False,'rows':rows}
def native_index(raw):
    doc=json.loads(raw);need(doc['schema']=='origins/stage33-basic-gear-catalog/1' and not doc['activation'],'wrong exact gear design')
    rows=[]
    for r in doc['rows']:
        mask=sum(1<<ROLES.index(role) for role in r['allowedRoles'])
        rows.append({k:r[k] for k in ('identity','label','slot','requiredLevel','tier','maximumStatsBasisPoints','affixGroup','nativeCarrierProposal')}|{'roleMask':mask})
    return (json.dumps({'schema':'origins/stage33-basic-native-index/1','source':sha256(raw).hexdigest(),'nativeIssuance':False,'rows':rows,'statCaps':CAP},sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n').encode()
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('catalog',type=Path);p.add_argument('out',type=Path);p.add_argument('--native-index',type=Path);a=p.parse_args()
    r=build(a.catalog.read_bytes(),(WORLD/'profession_chains.json').read_bytes(),(WORLD/'wildlife/renewable_population/seventy_two_slots_candidate.json').read_bytes())
    raw=(json.dumps(r,indent=2,ensure_ascii=False)+'\n').encode();a.out.write_bytes(raw)
    if a.native_index is not None:a.native_index.write_bytes(native_index(raw))
