"""Complete optional signature-crafting design connected to exact Stage II, loot and physical realm data.
Existing three pilots are distinct, not overwritten. No equipment issuance or active selector migration."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from math import ceil,comb
from pathlib import Path
import json,re,sys
WORLD=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(WORLD/'wildlife'/'renewable_population'),str(WORLD/'wildlife'),str(WORLD/'economy')]
from reward_outbox import source_book
from signature_equipment_registry import _pieces,CATALOG
from signature_recipes import PROPOSALS
CAT=CATALOG
ART='dfe8694a7358f9040a52c9069f97d3f5835d993f9493808dd48c09e465e2e047'
CRAFT='e30d1f0082446a826fbb2314b8dd510fd2b7fd17c0e0864df9f6eca1495ac4f6'
HABITAT='f26ca26833cf6191089c6258ec166e6fd78d90f3147c6d339099fcb74a9f8347'
FIVE={'Warrior','Rogue','Hunter','Mage','Priest'}
CARRIER={'head':'minecraft:leather_helmet','chest':'minecraft:leather_chestplate','legs':'minecraft:leather_leggings','feet':'minecraft:leather_boots',
         'shield':'minecraft:shield','weapon':'minecraft:heart_of_the_sea','ring':'minecraft:heart_of_the_sea','necklace':'minecraft:heart_of_the_sea','relic':'minecraft:heart_of_the_sea'}
PILOTS={f'origins_signature:{p.family.lower()}/'+re.sub('[^a-z0-9]+','_',p.item.lower()).strip('_'):p for p in PROPOSALS}
def need(x,m):
    if not x:raise ValueError(m)
def sha(raw):return sha256(raw).hexdigest()
def decode(raw,pin):
    need(sha(raw)==pin,'wrong immutable equipment input');return json.loads(raw)
def mixed_wins(common,rare,units):
    """E[max(T_c,T_r)] for independent per-eligible-victory common and rare rolls.
    Sum the discrete survival function. Tail bound is conservative below 1e-9."""
    p,q=common/100,rare/100
    need(0<q<p<1 and 1<=units<=20,'bad probability or quantity')
    total=0.0
    for n in range(20000):
        missing=sum(comb(n,k)*(p**k)*((1-p)**(n-k)) for k in range(min(units-1,n)+1))
        rare_missing=(1-q)**n
        survive=missing+rare_missing-missing*rare_missing
        total+=survive
        if n>units/p and survive<1e-12:return total
    raise ValueError('convergence failed')
def fixed_count(text,label):
    matches=re.findall(r'(?<![A-Za-z])'+re.escape(label)+r'\s*×\s*([0-9]+)(?![0-9])',text)
    need(len(matches)==1 and 1<=int(matches[0])<=20,'exact signature source ingredient missing: '+label)
    return int(matches[0])
def realm_frame(realm,profession,level,graph):
    need(realm in ('Articuno','Zapdos','Moltres') and profession in ('Artisan','Blacksmith'),'unreviewed realm/profession')
    if realm=='Articuno':
        if profession=='Artisan' and level is not None and level<=3:
            ingredients={'frostpine_timber':3};tier=1
        elif profession=='Artisan':
            ingredients={'frostpine_timber':1,'frostiron_brace':1};tier=2
        else:
            ingredients={'frostiron_ingot':2,'frostpine_timber':1};tier=2
        reserves={'frostpine_timber':2};extra=['commercial Frostiron qualification and native issuance'] if tier==2 else []
    elif realm=='Zapdos':
        if profession=='Artisan':
            ingredients={'stormfern_wrap':1,'stormfern_fiber':2};tier=1;extra=[]
        else:
            ingredients={'plain_copper_ingot':2,'stormfern_wrap':1};tier=1;extra=['earned native copper credit debit and future graded regional metal']
        reserves={'stormfern_wrap':1,'stormfern_fiber':2}
        if profession=='Blacksmith':reserves['plain_copper_ingot']=1
    else:
        if profession=='Artisan':ingredients={'cistern_fitting':1,'blackglass_rivet':1}
        else:ingredients={'blackglass_rivet':2,'blackglass_copper':1}
        tier=1;reserves={'blackglass_copper':3,'cistern_fitting_q1':1};extra=[]
    need(all(k in graph['items'] or k=='plain_copper_ingot' for k in ingredients),'unknown physical profession material')
    return {'components':ingredients,'minimumProfessionTier':tier,'minimumPostCraftReserves':reserves,
            'additionalDependencies':extra,'gradeCap':1 if 'plain_copper_ingot' in ingredients else 3,
            'reservesAreNonSpent':True,'nativeWorkshopIssuance':False}
def build(catalog,art,craft,habitats):
    source=decode(catalog,CAT);art=decode(art,ART);graph=decode(craft,CRAFT);physical=decode(habitats,HABITAT)
    pieces,roots,_=_pieces(source);loot_sha,loot,drop_rows=source_book(catalog);drops={r['family']:r for r in drop_rows}
    previews={r['identity']:r for r in art['items']};need(set(previews)==set(pieces),'wrong exact art/equipment registry set')
    batch={r['id']:r for r in source['batch']};levels={}
    for h in physical['slots']:
        k=(h['family'],h['realm']);levels[k]=min(h['level'],levels.get(k,11))
    out=[]
    for identity,p in sorted(pieces.items()):
        visual=previews[identity];need(visual['family']==p.family and visual['designSlot']==p.slot and visual['modelReservation']==p.model,'visual source identity drift')
        root=roots[p.family];dr=drops[p.family]['drops'];common=next(d for d in dr if d['category']!='rare_signature');rare=next(d for d in dr if d['category']=='rare_signature')
        original=batch.get(p.family)
        if original:
            recipe=original['recipe'];profession=recipe['profession'];basis='exact_later_stage_ii_counts_new_regional_frame_proposal'
            common_units=fixed_count(recipe['components'],common['name']);rare_units=fixed_count(recipe['components'],rare['name'])
            need(rare_units==1,'unexpected rare quantity');legacy=recipe['components']
        else:
            profession='Blacksmith' if p.slot in ('head','chest','legs','feet','shield') else 'Artisan'
            common_units=5;rare_units=1;basis='early_optional_recipe_proposal_not_canonical';legacy=None
        expected=mixed_wins(common['chance_percent'],rare['chance_percent'],common_units)
        substitute=max(common_units+1,ceil(expected*common['chance_percent']/100))
        pilot=PILOTS.get(identity);variants=[]
        if p.slot is not None:
            for realm in p.realms:
                lv=levels.get((p.family,realm));frame=realm_frame(realm,profession,lv,graph)
                current={'realm':realm,'earliestPhysicalHuntLevel':lv,'priorMilestoneRequired':None if lv is None else 0 if lv<=3 else 3 if lv<=6 else 6,
                    'frameProposal':frame,'commonOnlyQuantity':substitute,'commonPlusRareQuantity':[common_units,rare_units],
                    'newFrameIsProposal':True}
                if pilot is not None and realm==pilot.realm:
                    current['separateExistingPilot']={'grade':pilot.grade,'commonOnlyQuantity':pilot.substitute,'commonPlusRareQuantity':[pilot.common,1],
                        'materials':dict(pilot.materials),'profession':pilot.profession,'notReplaced':True}
                blockers=['native issued title and approved affinity','native material debit, profession XP and quality roll','actual equipped carrier and art compatibility']
                if lv is None:blockers.append('no verified physical primary spawn for this family in this realm')
                if root['class'] not in FIVE:blockers.append('Guardian class reserved, not active base class')
                if visual['mode'] in ('hold','unallocated') or p.name_and_slot_evidence in ('slot_before_profile_revision','archival_named_bow'):
                    blockers.append('signature name/slot or visual identity held')
                blockers+=frame['additionalDependencies']
                current['blockers']=blockers;current['enabled']=False;variants.append(current)
        out.append({'identity':identity,'label':p.label,'family':p.family,'species':p.species,'role':p.role,'slot':p.slot,
          'designSource':p.name_and_slot_evidence,'familyApproval':p.family_approval,'recipeBasis':basis,'profession':profession,
          'sourceComponentText':legacy,'common':{'identity':common['itemIdentity'],'name':common['name'],'chancePercent':common['chance_percent'],'units':common_units},
          'rare':{'identity':rare['itemIdentity'],'name':rare['name'],'chancePercent':rare['chance_percent'],'units':rare_units},
          'expectedEligibleVictoriesMixed':round(expected,4),'expectedEligibleVictoriesCommonOnly':round(substitute*100/common['chance_percent'],4),
          'commonOnly':substitute,'nativeCarrierProposal':CARRIER.get(p.slot),'previewModelReservation':p.model,'previewMode':visual['mode'],
          'gradeRule':'maximum of output is weakest graded frame input, capped by current profession qualification and frame cap; rolled stats remain unapproved',
          'variants':variants,'campaignRequired':False,'nativeItemIssued':False,'nativeHeldAndWornTested':False,'artSelectorInstalled':False})
    need(len(out)==106 and {r['family'] for r in out}=={f'F{i:03}' for i in range(1,91)} and sum(r['slot'] is not None for r in out)==102,'incomplete exact gear design')
    need(sum('separateExistingPilot' in v for r in out for v in r['variants'])==3,'historical pilots lost')
    return {'schema':'origins/stage33-signature-recipe-index/1','catalog':CAT,'art':ART,'professionGraph':CRAFT,'physicalCandidate':HABITAT,'lootPolicy':loot_sha,
        'rootFamilies':90,'namedPieces':len(out),'resolvedSlots':sum(r['slot'] is not None for r in out),
        'realmRecipeVariants':sum(len(r['variants']) for r in out),'variantsWithPhysicalPrimary':sum(v['earliestPhysicalHuntLevel'] is not None for r in out for v in r['variants']),
        'legacyPilotCountUnchanged':3,'allSignatureRecipesOptional':True,'activation':False,'rows':out}
def native_carrier_index(report_bytes):
    data=json.loads(report_bytes);need(data['schema']=='origins/stage33-signature-recipe-index/1' and data['activation'] is False,'wrong gear proposal')
    rows=[]
    for r in data['rows']:
        eligible=(r['slot'] is not None and r['previewMode'] in ('model','flat') and r['role'] in FIVE and
                  r['designSource'] not in ('slot_before_profile_revision','archival_named_bow'))
        rows.append(dict(identity=r['identity'],label=r['label'],family=r['family'],species=r['species'],role=r['role'],
            slot=r['slot'],carrier=r['nativeCarrierProposal'],model=r['previewModelReservation'],detachedEligible=eligible))
    out={'schema':'origins/stage33-signature-native-carriers/1','recipeSource':sha(report_bytes),'nativeIssuance':False,'rows':rows}
    return (json.dumps(out,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n').encode()
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('catalog',type=Path);p.add_argument('out',type=Path);p.add_argument('--native-index',type=Path);a=p.parse_args()
    r=build(a.catalog.read_bytes(),(WORLD/'qa/evidence/Stage33-Signature-Item-Display-Review-Offline.json').read_bytes(),(WORLD/'profession_chains.json').read_bytes(),(WORLD/'wildlife/renewable_population/seventy_two_slots_candidate.json').read_bytes())
    raw=(json.dumps(r,indent=2,ensure_ascii=False)+'\n').encode();a.out.write_bytes(raw)
    if a.native_index is not None:a.native_index.write_bytes(native_carrier_index(raw))
