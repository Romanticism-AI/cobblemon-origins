"""Exact Stage II signature design index and OFF native descriptor reservations."""
from argparse import ArgumentParser
from dataclasses import dataclass
from collections import Counter
from hashlib import sha256
import json
import re
import sys
from pathlib import Path
from types import MappingProxyType

from private_slots import SLOTS

WORLD=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(WORLD/'wildlife'))
from drop_item_registry import _checked_archive, RUNTIME_PIN, CLIENT_PINS, MODEL_KEY
from canonical_drop_tables import compile_tables

CATALOG='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
V5='4aff1554904433d7bb12aed3d4745b75c8158ce0982617048a35f1eb470653e6'
RIFT='7c2e0c999ac147bf39033d5a4bbaab4db4a0e8c45793fc3a29b8bdc871ad440b'
RIFT_MEMBER='ORIGINS-Canonical-Rift-Ring-OFF.zip'
CLASS_MEMBER='ORIGINS-Canonical-Class-OFF.zip'
SCHEMA='origins/stage-ii/signature-equipment-design-index/1'
CARRIER='minecraft:heart_of_the_sea'
STOCK_MODEL='assets/minecraft/models/item/heart_of_the_sea.json'
PREFIX='origins_signature:'
DRAFT_DATA='origins_signature_design'
ELEMENTS=frozenset('Normal Fire Water Electric Grass Ice Fighting Poison Ground Flying Psychic Bug Rock Ghost Dragon Dark Steel Fairy'.split())
ROLES=('Warrior','Rogue','Hunter','Mage','Priest','Guardian')
REALMS={'Articuno','Zapdos','Moltres'}
KIND=tuple(dict.fromkeys(SLOTS.values()))
SLUG=re.compile(r'[a-z0-9][a-z0-9_]{0,55}\Z')

# Earlier v0.21 published dossier, recovered annex, referenced by actual PDF page.
# Role/family are always read from exact v0.22. Historical names never silently
# inherit individual user approval from the family-approved badge.
# Off-hand alone is not shield. Unratified aliases are listed but never resolved.
EARLY=(
 ('F001','Stonefist Gauntlets','weapon',12,'archival_slot',2,()),
 ('F001','Bedrock Shield','shield',12,'archival_slot',None,()),
 ('F001','Boulder Mace','weapon',12,'archival_slot',1,()),
 ('F001','Stonehide Chestplate','chest',12,'archival_slot',None,()),
 ('F002','Lullaby Microphone','weapon',13,'named_in_v022',None,()),
 ('F002','Decoy Balloon',None,13,'offhand_kind_unresolved',None,()),
 ('F002','Topknot Pendant','necklace',13,'named_in_v022',None,()),
 ('F003','Crownfin Sword',None,14,'retrospective_name_unratified',1,()),
 ('F003','Carpscale Chestplate','chest',14,'archival_slot',None,()),
 ('F003','Crown of the Karp','head',14,'archival_original_name',None,('Crown of Defiance',)),
 ('F004','Windfeather Bow','weapon',15,'archival_slot',2,()),
 ('F004','Windward Mantle','chest',15,'archival_slot',None,()),
 ('F005','Mindcrest Staff','weapon',16,'archival_slot',2,()),
 ('F005','Quietmind Circlet','head',16,'archival_slot',None,()),
 ('F006','Twin Incisors','weapon',17,'archival_slot',2,()),
 ('F006','Burrower’s Boots','feet',17,'archival_slot',None,()),
 ('F007','Rift Scepter','weapon',18,'named_in_v022',1,()),
 ('F007','Rift Ring','ring',20,'named_in_v022',None,('Stillmind Ring',)),
 ('F008','Glacier Bulwark','shield',24,'archival_slot',None,()),
 ('F009','Twinfin Glaive','weapon',29,'archival_slot',2,()),
 ('F009','Floatguard Vest','chest',29,'archival_slot',None,()),
 ('F010','Resonant Bell',None,33,'slot_unresolved',None,()),
 ('F010','Harmony Ribbon','necklace',33,'named_in_v022',None,()),
 ('F011','Starweaver Mace','weapon',37,'slot_before_profile_revision',1,()),
 ('F011','Lunar Aegis','shield',38,'slot_before_profile_revision',None,()),
 ('F012','Abyssal Lash','weapon',47,'archival_slot',1,()),
 ('F012','Wraithsilk Mantle',None,47,'slot_unresolved',None,()),
 ('F013','Nightwatch Longbow','weapon',51,'archival_named_bow',None,()),
 ('F013','Nightglass Visor','head',49,'archival_slot',None,()),
)
NAMED_CURRENT={
    'F002':('Lullaby Microphone','Topknot Pendant'),
    'F007':('Rift Scepter / Spatial Anchor','Rift Ring / Blink'),
    'F010':('Harmony Ribbon / Harmonic Ward',),
}
PILOT={
    'origins_signature:f028/trackplate_greaves':('feet',1),
    'origins_signature:f033/riveted_oreguard':('chest',2),
    'origins_signature:f075/pursuit_horn':('relic',3),
}


def need(v,msg):
    if not v:raise ValueError(msg)


def sha(raw):return sha256(raw).hexdigest()


def output(v):
    return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()+b'\n'


def strict_json(raw):
    def pairs(xs):
        seen={}
        for k,v in xs:
            need(k not in seen,'duplicate JSON key')
            seen[k]=v
        return seen
    return json.loads(raw,object_pairs_hook=pairs)


def slug(s):
    text=re.sub(r'[^a-z0-9]+','_',s.casefold().replace("'",'').replace('’','')).strip('_')
    need(SLUG.fullmatch(text) is not None,'unknown equipment identifier')
    return text


def colors(v):
    if isinstance(v,list):
        for n in v:yield from colors(n)
    elif isinstance(v,dict):
        for k,x in v.items():
            if k=='custom_model_data' or k=='minecraft:custom_model_data':
                need(type(x) in (int,float) and 0<=x<=2**31-1 and int(x)==x,'unverified numeric model predicate')
                yield int(x)
            elif isinstance(x,(dict,list)):
                yield from colors(x)
        if (v.get('type') in ('minecraft:range_dispatch','range_dispatch') and
                v.get('property') in ('minecraft:custom_model_data','custom_model_data')):
            need(type(v.get('entries')) is list,'invalid model range dispatch')
            for row in v['entries']:
                x=row.get('threshold')
                need(type(x) in (int,float) and 0<=x<=2**31-1 and int(x)==x,'unverified numeric dispatch')
                yield int(x)


@dataclass(frozen=True)
class Piece:
    identity:str
    label:str
    family:str
    species:str
    role:str
    types:tuple
    realms:tuple
    family_approval:str
    name_and_slot_evidence:str
    archive_page:int|None
    slot:str|None
    held_hands:int|None
    model:int|None
    grade_pilot:int|None
    excluded_aliases:tuple

    def descriptor(self,*,serialized=False):
        """Structural name reservation: never supplies owner, serial, grade, custody or role proof."""
        need(self.model is not None and self.slot in KIND,'equipment slot or current identity unresolved')
        return {'id':CARRIER,'count':1,'components':{
            'minecraft:custom_model_data':self.model,'minecraft:max_stack_size':1,
            'minecraft:item_name':json.dumps(self.label if serialized else {'text':self.label},ensure_ascii=False,
                                               separators=(',',':')),
            'minecraft:custom_data':{DRAFT_DATA:{'schema':1,'id':self.identity,'family':self.family,
              'species':self.species,'role':self.role,'slot':self.slot,'draft_only':1}},
        }}


def _pieces(doc,legacy_early=EARLY):
    raw_rows=doc.get('registry')
    need(type(raw_rows) is list and len(raw_rows)==90,'exact 90 canonical root profiles required')
    roots={}
    names=set()
    for row in raw_rows:
        i=row['id'];sp=row['species'];role=row['class'];ty=row['types'];realms=row['realms']
        need(re.fullmatch(r'F0(?:0[1-9]|[1-8][0-9]|90)',i) is not None and i not in roots
             and type(sp) is str and slug(sp) not in names and role in ROLES
             and len(ty)==len(set(ty)) and 1<=len(ty)<=2 and set(ty)<=ELEMENTS
             and type(realms) is list and len(realms)==len(set(realms)) and bool(realms) and set(realms)<=REALMS
             and row['approval']==('user_approved' if int(i[1:])<=13 else 'agent_reviewed')
             and row['implementation']==row['validation']=='not_verified',
             'unknown role, root, affinity or candidate approval scope')
        roots[i]=row;names.add(slug(sp))
    need(set(roots)=={f'F{i:03d}' for i in range(1,91)},'missing exact linked family')
    # Explicit confirmations by name are not inferred from unstructured nearby notes.
    notes=doc['approvedNotes']
    for family,strings in NAMED_CURRENT.items():
        eligible=[n for n in notes if n.startswith(family+':')]
        need(len(eligible)==1 and all(x in eligible[0] for x in strings),'ratified item identity note changed')
    early=[];used_early=set()
    for family,name,kind,page,origin,hands,excluded in legacy_early:
        need(family in roots and int(family[1:])<=13 and (kind is None or kind in KIND)
             and type(page) is int and 12<=page<=51
             and ('unresolved' in origin or origin=='retrospective_name_unratified' if kind is None
                  else 'unresolved' not in origin and origin!='retrospective_name_unratified'),
             'unknown early slot/name evidence')
        need(origin!='named_in_v022' or any(name in x for x in NAMED_CURRENT.get(family,())),
             'archival piece cannot be promoted to individually named approval')
        used_early.add(family)
        early.append((family,name,kind,page,origin,hands,excluded))
    need(len(early)==29 and used_early=={f'F{i:03d}' for i in range(1,14)},'early coverage changed')
    gathered=early[:]
    batches=doc.get('batch');seen=set()
    need(type(batches) is list and len(batches)==77,'missing exact later Stage II reviews')
    for row in batches:
        i=row['id']
        need(i in roots and roots[i]['approval']=='agent_reviewed' and i not in seen
             and type(row['equipment']) is list and len(row['equipment'])==1,
             'missing, duplicate or unreviewed batch')
        e=row['equipment'][0]
        need(set(e)=={'item','slot','interaction','effect','art'} and
             all(type(v) is str and 0<len(v)<=1200 for v in e.values()) and e['slot'].lower() in KIND,
             'unsupported exact equipment slot or source tuple')
        gathered.append((i,e['item'],e['slot'].lower(),None,'exact_v022_agent_reviewed',None,()))
        seen.add(i)
    need(seen==set(roots)-used_early,'missing later tracked family')
    ordinal=Counter()
    pieces={};model=set();label_ids=set();excluded=set()
    for i,name,slot,page,source,hands,denied in gathered:
        need(type(name) is str and 0<len(name)<=70 and '\n' not in name,'unreviewed item name')
        item=PREFIX+i.lower()+'/'+slug(name)
        need(item not in pieces and slug(name) not in label_ids,'duplicate or aliased equipment name')
        label_ids.add(slug(name))
        denied=tuple(denied)
        excluded.update(map(slug,denied))
        # Slots are fixed offsets within each family. Explicit archived order supplies
        # at most two stable one-slot variants, with a fallback sentinel each.
        index=None
        if slot is not None:
            ordinal[i,slot]+=1
            need(ordinal[i,slot]<=2,'unreserved additional same-slot variant')
            index=660000+int(i[1:])*64+4*KIND.index(slot)+2*(ordinal[i,slot]-1)
            need(index not in model and index+1 not in model,'reserved model collision')
            model|={index,index+1}
        root=roots[i]
        grade=None
        if item in PILOT:
            p,grade=PILOT[item]
            need(p==slot,'pilot slot differs from exact signature design')
        pieces[item]=Piece(item,name,i,'cobblemon:'+slug(root['species']),root['class'],tuple(root['types']),
                           tuple(root['realms']),root['approval'],source,page,slot,hands,index,grade,denied)
    need(not (excluded&label_ids) and len(pieces)==106 and len(model)==204 and PILOT.keys()<=pieces.keys(),
         'named coverage, duplicate alias or model reservation changed')
    return pieces,roots,model


def _audit_pack(raw,slots):
    scan=set()
    with _checked_archive(raw) as z:
        need('pack.mcmeta' in z.namelist(),'requires actual declared pack')
        for name in z.namelist():
            need(name!=STOCK_MODEL and not name.startswith('assets/origins_signature_design/'),'reserved carrier model already assigned')
            if not name.endswith(('.mcfunction','.json')):continue
            body=z.read(name)
            need(CARRIER.encode() not in body and DRAFT_DATA.encode() not in body,
                 'same carrier or draft identity already present')
            if name.endswith('.json'):scan.update(colors(strict_json(body)))
            else:scan.update(map(int,MODEL_KEY.findall(body.decode())))
    need(not (scan&slots),'proposed or sentinel model ID already used')
    return {'sha256':sha(raw),'existingSelectors':sorted(scan)}


def _baseline(raw,v5,slots):
    need(sha(raw)==RUNTIME_PIN and sha(v5)==V5,'exact stock runtime and V5 snapshots required')
    base={}
    with _checked_archive(raw) as original:
        selected={n for n in original.namelist() if n.startswith('datapacks/') and n.endswith('.zip')}
        need(len(selected)==18 and CLIENT_PINS.keys()<=set(original.namelist()),'stock member count changed')
        for n in sorted(selected|CLIENT_PINS.keys()):
            data=original.read(n)
            need(n not in CLIENT_PINS or sha(data)==CLIENT_PINS[n],'stock resource pack changed')
            base[n]=_audit_pack(data,slots)
        ring=original.read('datapacks/'+RIFT_MEMBER)
        with _checked_archive(original.read('datapacks/'+CLASS_MEMBER)) as c:
            roles=strict_json(c.read('origins-class-capabilities.json'))
        need(roles['selectableRoleIds']=={r:i for i,r in enumerate(ROLES[:5],1)} and roles['reservedRoleIds']==[6],
             'stock class selection changed')
    current={}
    with _checked_archive(v5) as alternative:
        targets={n for n in alternative.namelist() if n.startswith('REVIEW_ONLY/') and n.endswith('.zip')}
        need(len(targets)==20 and alternative.read('REVIEW_ONLY/'+RIFT_MEMBER)==ring,'existing Rift Ring changed')
        for n in sorted(targets):current[n]=_audit_pack(alternative.read(n),slots)
    with _checked_archive(ring) as z:
        rr=strict_json(z.read('origins-rift-ring.json'))
        need(sha(ring)==RIFT and (rr['family'],rr['slot'],rr['signature_model_id'],rr['projection'],rr['gear_issuance_included'])
             ==('F007','Ring',427007,'offhand_private_trial',False) and
             any(b'minecraft:amethyst_shard[custom_model_data=427007' in z.read(n)
                 for n in z.namelist() if n.endswith('.mcfunction')),'legacy drop/equip projection changed')
    return base,current


class Registry:
    def __init__(self,catalog,runtime,v5):
        need(sha(catalog)==CATALOG,'exact reviewed v0.22 catalog required')
        compile_tables(catalog) # validates the same canonical linked species as the drop registry
        p,f,m=_pieces(strict_json(catalog))
        self.items=MappingProxyType(p)
        self.families=MappingProxyType(f)
        self.base,self.v5=_baseline(runtime,v5,m)

    def lookup(self,key):
        need(type(key) is str and key in self.items,'unknown or superseded signature')
        return self.items[key]

    def match_design(self,stack):
        try:
            identity=stack['components']['minecraft:custom_data'][DRAFT_DATA]['id']
            p=self.lookup(identity)
            if output(stack) in {output(p.descriptor()),output(p.descriptor(serialized=True))}:
                return p
        except (TypeError,ValueError,KeyError,AttributeError):
            pass
        return None

    def report(self):
        rows=[]
        for p in self.items.values():
            rows.append(dict(p.__dict__,slotPositions=[s for s,k in SLOTS.items() if k==p.slot],
                             archivalSlotIfUnallocated=('offhand' if p.label=='Decoy Balloon'
                                                         else 'weapon' if p.label=='Crownfin Sword' else None),
                             affinityMode='require_exact_owned_standard_root_and_independent_actor_affinity',
                             typeEligibility='any_of_catalogued_types_with_exact_family_bond',
                             stockClassSelectable=p.role!='Guardian',
                             canEquip=False,custodyVerified=False,recipeIssued=False,
                             prospectiveModel=f'origins_signature_design:item/{p.family.lower()}/{slug(p.label)}' if p.model else None,
                             fallbackModelId=p.model+1 if p.model else None,
                             proposedStack=p.descriptor() if p.model else None))
        return dict(schema=SCHEMA,catalogSha256=CATALOG,runtimeSha256=RUNTIME_PIN,v5Sha256=V5,
            rootFamilies=len(self.families),namedPieces=len(rows),resolvedDesignSlots=sum(r['slot'] is not None for r in rows),
            familiesWithResolvedPieces=len({r['family'] for r in rows if r['slot'] is not None}),
            earlyTranscriptionSha256=sha(output(EARLY)),
            unresolved=[r['label'] for r in rows if r['slot'] is None],noNativeGrant=True,noEquipActivation=True,
            designSlotCountByRole=dict(Counter(r['role'] for r in rows if r['slot'] is not None)),
            roleRosterScope='exact stock Class menu; private Guardian fixture is not equipment authority',
            oldRiftRing=dict(sha256=RIFT,carrier='minecraft:amethyst_shard',model=427007,family='F007',
                             projection='offhand_private_trial',acceptedAsDraft=False,nativeIssuance=False),
            sources=dict(early='ORIGINS_Stage_II_Registro_v0.21.pdf recovered annex, per-row page',
                         stage2='exact signed Git design catalog v0.22 F014–F090',
                         noApprovalPromoted=True),occupied=dict(stock=self.base,v5=self.v5),descriptors=rows)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for key in ('catalog','runtime','v5','out'):parser.add_argument('--'+key,type=Path,required=True)
    a=parser.parse_args()
    data=output(Registry(a.catalog.read_bytes(),a.runtime.read_bytes(),a.v5.read_bytes()).report())
    with a.out.open('xb') as f:f.write(data)
    print(sha(data))
