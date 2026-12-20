"""Compile and dry-plan optional contextual Signature Equipment; no inventory/currency writes."""
from argparse import ArgumentParser
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from types import MappingProxyType

WORLD = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(WORLD), str(WORLD/'wildlife')]
from drop_item_registry import Registry, RUNTIME_PIN  # noqa: E402
from profession_chains import MASTER, compile_graph  # noqa: E402

EQUIPPABLE_PILOT_ROLES=frozenset(('Warrior','Rogue','Hunter','Mage','Priest'))

WORKSHOP_SHA = 'e30d1f0082446a826fbb2314b8dd510fd2b7fd17c0e0864df9f6eca1495ac4f6'


@dataclass(frozen=True)
class Proposal:
    family: str
    species: str
    realm: str
    hunt: str
    hunt_level: int
    item: str
    slot: str
    profession: str
    grade: int
    common: int
    substitute: int
    materials: tuple
    reserve: str


# Output grade is fixed. This is proposal source, not an approved replacement for the legacy ingredient notes.
PROPOSALS = (
    Proposal('F028','swinub','Articuno','Frostpine Hollow',3,'Trackplate Greaves','feet','Artisan',
             1,5,12,(('frostpine_timber',2),('frostiron_ingot',1)),'frostpine_timber'),
    Proposal('F033','aron','Zapdos','Reedglass Fracture Lee',4,'Riveted Oreguard','chest','Blacksmith',
             2,4,11,(('stormfern_wrap',1),('stormfern_fiber',1)),'stormfern_wrap'),
    Proposal('F075','houndour','Moltres','Kilnward Rim Lee',7,'Pursuit Horn','relic','Artisan',
             3,4,11,(('cistern_fitting',1),('blackglass_rivet',1)),'cistern_fitting'),
)

# Post-debit protection chosen from real start-loop repairs, not an assertion a currently equipped
# tool can accept a full repair. Keeping a gr. 1 fitting specifically avoids a wear-1 deadlock.
REPAIR = {
    'Articuno': ('frostpine_timber', (1,2,3), 2),
    'Zapdos': ('stormfern_wrap', (1,2,3), 1),
    'Moltres': ('cistern_fitting', (1,), 1),
}


@dataclass(frozen=True)
class Recipe:
    source: Proposal
    output: str
    common_key: str
    rare_key: str
    common_name: str
    rare_name: str
    common_pct: int
    rare_pct: int
    practice: int
    legacy_components: str
    design_status: str
    forge_qualification: bool
    drop_policy_digest: str
    role: str
    paid_practice_sources: tuple
    blockers: tuple
    gold: int = 0


@dataclass(frozen=True)
class RecipeBook:
    recipes: MappingProxyType
    registry: Registry


def slug(text):
    return re.sub(r'[^a-z0-9]+','_',text.lower()).strip('_')


def compile_recipes(catalog: bytes, workshop: bytes, runtime: bytes, proposals=PROPOSALS):
    return _compile_recipes(catalog,workshop,runtime,proposals,pilot_only=True)


def _compile_recipes(catalog,workshop,runtime,proposals,*,pilot_only):
    registry=Registry(catalog,runtime)
    if sha256(workshop).hexdigest()!=WORKSHOP_SHA:
        raise ValueError('unreviewed workshop material graph')
    graph=compile_graph(json.loads(workshop))
    raw=json.loads(catalog)
    batches={r['id']:r for r in raw['batch']}
    canonical_items={}
    for family,r in batches.items():
        for item in r['equipment']:
            canonical_items.setdefault(slug(item['item']),set()).add((family,item['slot'].lower()))
    if (pilot_only and len(proposals)!=3) or {p.realm for p in proposals}!=set(REPAIR):
        raise ValueError('exactly one separate pilot per realm')
    result={}
    seen_families=set()
    for p in proposals:
        native='cobblemon:'+p.species
        bindings=registry.canonical.get(native)
        profile=next((row for row in raw['registry'] if row['id']==p.family),None)
        if (profile is None or bindings is None or p.family in seen_families
                or p.realm not in profile['realms']
                or any((b.family,b.species,b.provenance)!=(p.family,native,'canonical') for b in bindings)):
            raise ValueError('incorrect or repeated realm/family/species input')
        seen_families.add(p.family)
        home=p.realm.lower()
        item_slug=slug(p.item)
        batch=batches[p.family]
        if (canonical_items.get(item_slug)!={(p.family,p.slot)}
                or not any(x['item']==p.item and x['slot'].lower()==p.slot for x in batch['equipment'])
                or batch['recipe']['profession']!=p.profession
                or item_slug in graph['items']):
            raise ValueError('signature identity, profession, or output conflict')
        if (type(p.grade) is not int or p.grade not in MASTER or type(p.hunt_level) is not int
                or not 1<=p.hunt_level<=10 or type(p.common) is not int or type(p.substitute) is not int
                or not 1<=p.common<p.substitute<=16):
            raise ValueError('invalid optional craft thresholds')
        mats=dict(p.materials)
        if len(mats)!=len(p.materials) or not 2<=len(mats)<=3 or p.reserve!=REPAIR[p.realm][0] or p.reserve not in mats:
            raise ValueError('missing repair reserve or duplicate input')
        for key,n in mats.items():
            row=graph['items'].get(key)
            if (not row or row['realm']!=home or row.get('quality','graded') is None
                    or type(n) is not int or not 1<=n<=4 or key==item_slug):
                raise ValueError('unreviewed or cross-realm material input')
        common,=tuple(d for d in bindings if d.category!='rare_signature')
        rare,=tuple(d for d in bindings if d.category=='rare_signature')
        identities,policy_digest=registry.policy(native).exact_mapping()
        if identities!={b.label:b.identity for b in bindings} or len(set(identities.values()))!=2:
            raise ValueError('canonical drop policy differs from recipe bindings')
        for b in bindings:
            item=registry.items[b.identity]
            if (item.origin,item.category,item.label)!=('canonical',b.category,b.label) or b.units!=1:
                raise ValueError('noncanonical recipe input descriptor')
        # Follow the known canonical drop quantities on the rare route without treating
        # archived material IDs as equivalent to current Workshop-issued materials.
        legacy=batch['recipe']['components']
        if f'{common.label} ×{p.common}' not in legacy or f'{rare.label} ×1' not in legacy:
            raise ValueError('canonical ingredient quantity changed')
        output='origins_signature:'+p.family.lower()+'/'+item_slug
        if output in result:
            raise ValueError('signature output reused')
        sources=tuple(rec['id'] for rec in graph['recipes']
                      if (rec['realm'],rec['profession'])==(home,p.profession)
                      and not rec.get('dormant_source'))
        role=profile['class']
        blockers=tuple(s for s,holds in (
            ('no_local_paid_practice_source',MASTER[p.grade]>0 and not sources),
            ('pilot_equipment_role_reserved',role not in EQUIPPABLE_PILOT_ROLES),
        ) if holds)
        result[output]=Recipe(p,output,common.identity,rare.identity,common.label,rare.label,
                             common.chance_pct,rare.chance_pct,MASTER[p.grade],legacy,
                             profile['approval'],any(graph['items'][k]['tier']>=2 for k in mats),policy_digest,role,sources,blockers)
    return RecipeBook(MappingProxyType(result),registry)


@dataclass(frozen=True)
class Context:
    realm: str
    at_exact_workshop: bool
    arrival_complete: bool
    profession: str
    paid_local_practice: int
    forge_qualified: bool
    has_output_capacity: bool


@dataclass(frozen=True)
class Quote:
    output: str
    family: str
    species: str
    slot: str
    path: str
    grade: int
    debits: tuple
    gold: int


def quote(book: RecipeBook, output: str, path: str, context: Context, materials, drop_stacks) -> Quote:
    """Read-only arithmetic. Exact structural descriptors are not native issuance receipts."""
    recipe=book.recipes.get(output)
    if recipe is None:
        raise ValueError('unknown optional signature output')
    if recipe.blockers:
        raise ValueError('currently unavailable signature recipe: '+', '.join(recipe.blockers))
    return _quote_review_math(book,recipe,path,context,materials,drop_stacks)


def _quote_review_math(book,recipe,path,context,materials,drop_stacks):
    """Closed design arithmetic, not a payable quote for a blocked proposal."""
    p=recipe.source
    if (context.realm!=p.realm or context.at_exact_workshop is not True or context.arrival_complete is not True
            or context.profession!=p.profession or type(context.paid_local_practice) is not int
            or context.paid_local_practice<recipe.practice or context.has_output_capacity is not True
            or (recipe.forge_qualification and context.forge_qualified is not True)):
        raise ValueError('unqualified local workshop or missing output capacity')
    if path not in ('common_only','rare_substitution'):
        raise ValueError('explicit optional craft path required')
    material_keys={'material/'+k for k,_ in p.materials}
    remaining={}
    for key,n in materials.items():
        if (type(key) is not tuple or len(key)!=2 or key[0] not in material_keys
                or type(key[1]) is not int or not 1<=key[1]<=3
                or type(n) is not int or not 0<=n<=2304):
            raise ValueError('invalid exact material snapshot')
        remaining[key]=n
    if type(drop_stacks) not in (tuple,list) or len(drop_stacks)>36:
        raise ValueError('bounded exact drop descriptor list required')
    # Known unrelated canonical drops are not substitutes. A malformed or proposal-only
    # descriptor is a refusal, not a hint to recover an identity from its label/alias.
    seen_slots=set()
    for pair in drop_stacks:
        if (type(pair) is not tuple or len(pair)!=2 or type(pair[0]) is not int or not 0<=pair[0]<36
                or pair[0] in seen_slots):
            raise ValueError('invalid or duplicate drop snapshot slot')
        slot,stack=pair
        seen_slots.add(slot)
        descriptor=book.registry.match_descriptor(stack)
        if descriptor is None:
            raise ValueError('noncanonical or spoofed drop descriptor')
        if descriptor.identity not in (recipe.common_key,recipe.rare_key):
            continue
        key=(descriptor.identity,0)
        remaining[key]=remaining.get(key,0)+stack['count']
    reserved, reserve_grades, keep=REPAIR[p.realm]
    debits=[]
    def debit(key,grades,need,protect=False):
        left=need
        for grade in grades:
            index=(key,grade)
            available=remaining.get(index,0)
            if protect and grade in reserve_grades:
                reserve_total=sum(remaining.get((key,rank),0) for rank in reserve_grades)
                available=min(available,max(0,reserve_total-keep))
            taken=min(available,left)
            if taken:
                remaining[index]-=taken
                debits.append((key,grade,taken))
                left-=taken
            if left==0:
                return
        raise ValueError('missing exact stock or protected repair reserve')
    debit(recipe.common_key,(0,),p.substitute if path=='common_only' else p.common)
    if path=='rare_substitution':
        debit(recipe.rare_key,(0,),1)
    for key,n in p.materials:
        # Prefer lowest usable grade, except preserve the grades reserved for actual tool repair.
        grades=tuple(range(p.grade,4))
        if key==reserved:
            if sum(remaining.get(('material/'+key,rank),0) for rank in reserve_grades)<keep:
                raise ValueError('missing protected repair reserve')
            grades=tuple(sorted(grades,key=lambda g:(g in reserve_grades,g)))
        debit('material/'+key,grades,n,protect=key==reserved)
    debits=tuple(debits)
    return Quote(recipe.output,p.family,'cobblemon:'+p.species,p.slot,path,p.grade,debits,recipe.gold)


def report(book):
    rows=[]
    for r in book.recipes.values():
        p=r.source
        rows.append(dict(output=r.output,item=p.item,realm=p.realm,family=p.family,species='cobblemon:'+p.species,
            hunt=p.hunt,hunt_level=p.hunt_level,slot=p.slot,profession=p.profession,grade=p.grade,
            required_paid_local_practice=r.practice,extra_tier2_forge_qualification=r.forge_qualification,
            role=r.role,paid_local_practice_sources=r.paid_practice_sources,
            eligible_for_quote=not r.blockers,availability_blockers=r.blockers,
            common_only={r.common_name:p.substitute},rare_substitution={r.common_name:p.common,r.rare_name:1},
            exact_drop_item_identities={r.common_name:r.common_key,r.rare_name:r.rare_key},
            exact_drop_policy_sha256=r.drop_policy_digest,
            materials=dict(p.materials),post_debit_repair_reserve=REPAIR[p.realm],gold=r.gold,
            canonical_stage_ii_status=r.design_status,canonical_legacy_components=r.legacy_components,
            expected_eligible_victories_common_only=round(p.substitute*100/r.common_pct,2),
            expected_eligible_victories_for_rare_alone=round(100/r.rare_pct,2),
            required_for_levels_or_dungeon=False,grants_practice=False,equips_item=False))
    return dict(schema='origins.optional-signature-recipe-proposal/1',activated=False,native_issuance=False,
                proposal_not_approval=True,drop_registry_source_runtime_sha256=RUNTIME_PIN,recipes=rows)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--catalog',type=Path,required=True)
    p.add_argument('--workshop',type=Path,default=WORLD/'profession_chains.json')
    p.add_argument('--runtime',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    proof=report(compile_recipes(a.catalog.read_bytes(),a.workshop.read_bytes(),a.runtime.read_bytes()))
    with a.out.open('x') as f:
        f.write(json.dumps(proof,indent=2,ensure_ascii=False)+'\n')
