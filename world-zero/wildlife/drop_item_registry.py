"""Candidate Stage II item identities. No art, payout, item commands or runtime registration."""
from __future__ import annotations

from argparse import ArgumentParser
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path, PurePosixPath
import re
from types import MappingProxyType
from zipfile import ZipFile

from canonical_drop_pipeline import _policy_from_catalog
from canonical_drop_tables import compile_tables
from propose_early_drop_tables import proposal

RUNTIME_PIN='c3980ea5c25865dd9b3d270bcc2e180c6618a7a5ce9629038165f88af582d275'
CLIENT_PINS={
 'client-assets/ORIGINS-Canonical-Starter-Art.zip':'4b511d2cfb3b808104f0fd23b638665f4af196f791ac6d20dd00f9f2153aab66',
 'client-assets/ORIGINS-Rift-Ring-Resource-Pack.zip':'1492ef1abaf49a09da073b90190770c68157ebee74a215a664ba011429978ef0',
}
CARRIER='minecraft:prismarine_crystals'
CARRIER_MODEL='assets/minecraft/models/item/prismarine_crystals.json'
MODEL_KEY=re.compile(r'(?:minecraft:)?custom_model_data\s*=\s*([0-9]+)\b')
VALID_ID=re.compile(r'origins:[a-z][a-z0-9_]{0,63}\Z')
SHARED={
 'Amber Plumage':0,'Coarse Flight Feather':1,'Coldwater Down':2,'Dream Dust':3,'Dune Fiber':4,'Forest Fiber':5,
 'Glacial Shard':6,'Grainstone':7,'Heat-Treated Fiber':8,'Ironstone Chip':9,'Marsh Hide':10,'Meadow Fiber':11,
 'Rock Fragment':12,'Shell Flake':13,'Silent Plumage':14,'Tide Resin':15,'Water Essence':16,'Waterproof Plumage':17,
}
SCHEMA='origins/stage-ii/candidate-drop-item-identities/1'

def require(ok,why):
    if not ok:raise ValueError(why)

def canonical(v):
    return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()

def slug(s):
    return re.sub(r'[^a-z0-9]+','_',s.casefold()).strip('_')

@dataclass(frozen=True)
class Item:
    identity: str
    label: str
    category: str
    model: int
    future_model: str
    origin: str       # canonical or proposal_only; this is not activation approval

    def native_stack(self,count=1):
        require(type(count) is int and 1<=count<=64,'invalid stack count')
        return {'id':CARRIER,'count':count,'components':{
          'minecraft:custom_model_data':self.model,
          'minecraft:custom_data':{'origins_drop':{'schema':1,'id':self.identity}},
          'minecraft:item_name':canonical({'text':self.label}).decode(),
          'minecraft:max_stack_size':64,
        }}

    def native_serialized_stack(self,count=1):
        """Exact official 1.21.1 codec output, using the default carrier stack size."""
        out=self.native_stack(count)
        del out['components']['minecraft:max_stack_size']
        out['components']['minecraft:item_name']=canonical(self.label).decode()
        return out

@dataclass(frozen=True)
class Binding:
    family: str
    species: str
    category: str
    label: str
    units: int
    chance_pct: int
    identity: str
    provenance: str

def _descriptor(family,label,category,draft):
    fam=int(family[1:])
    if category=='common_shared':
        require(label in SHARED,'shared label lacks explicit reserved model slot')
        ident='origins:drop_shared_'+slug(label)
        model=640000+2*SHARED[label]
        origin='canonical'
    else:
        ident=f'origins:drop_{family.lower()}_{slug(label)}'
        model=(642000 if draft else 641000)+4*fam+(2 if category=='rare_signature' else 0)
        origin='proposal_only' if draft else 'canonical'
    require(VALID_ID.fullmatch(ident) and slug(label) and category in {'common_shared','common_specific','rare_signature'},
            'unsafe exact item identity')
    return Item(ident,label,category,model,'origins_drop:item/'+ident.split(':',1)[1],origin)

def _checked_archive(raw):
    require(type(raw) is bytes and 0<len(raw)<=4_000_000,'outside reviewed pack size')
    z=ZipFile(BytesIO(raw))
    try:
        infos=z.infolist();names=[n.filename for n in infos]
        require(len(names)<=15_000 and len(names)==len(set(names)) and sum(n.file_size for n in infos)<=32_000_000,
                'unsafe archive extent or duplicate member')
        require(all(not n.startswith('/') and '\\' not in n and '..' not in PurePosixPath(n).parts for n in names),
                'unsafe archive member path')
        return z
    except Exception:
        z.close();raise

def _walk_codes(v):
    if isinstance(v,dict):
        for k,x in v.items():
            if k in {'custom_model_data','minecraft:custom_model_data'}:
                require((type(x) in (int,float)) and 0<=x<2_147_483_648 and int(x)==x,'unknown current model selector')
                yield int(x)
            elif isinstance(x,(dict,list)):
                yield from _walk_codes(x)
    elif isinstance(v,list):
        for x in v:
            yield from _walk_codes(x)

def audit_pack(raw,identities,reserved):
    """Read real pack members. Scope is only these input ZIPs, not arbitrary co-installation."""
    codes=set();checked=0
    identity_strings=tuple(i.encode() for i in identities)
    hint=b'origins:drop_'
    with _checked_archive(raw) as z:
        require('pack.mcmeta' in z.namelist(),'not a single declared pack')
        for path in z.namelist():
            require(path!=CARRIER_MODEL and not path.startswith('assets/origins_drop/'),'reserved carrier/name namespace already occupied')
            if not (path.endswith('.json') or path.endswith('.mcfunction') or path=='pack.mcmeta'):continue
            checked+=1
            body=z.read(path)
            require(CARRIER.encode() not in body,'reserved carrier already configured by present pack')
            if hint in body:require(not any(i in body for i in identity_strings),'candidate id already referenced by present pack')
            if path.endswith('.json'):
                codes.update(_walk_codes(json.loads(body)))
            elif path.endswith('.mcfunction'):
                codes.update(map(int,MODEL_KEY.findall(body.decode())))
    require(not reserved&codes,'reserved model or fallback slot already configured by present pack')
    return {'sha256':sha256(raw).hexdigest(),'existingModelSelectors':sorted(codes),'textMembersChecked':checked}

def audit_current_runtime(raw,identities,model_slots):
    require(type(raw) is bytes and sha256(raw).hexdigest()==RUNTIME_PIN,'exact reviewed canonical runtime ZIP required')
    audit={}
    with _checked_archive(raw) as z:
        available=z.namelist()
        pack_names={p for p in available if p.startswith('datapacks/') and p.endswith('.zip')}
        client={p for p in available if p.startswith('client-assets/') and p.endswith('.zip') and 'Blockbench' not in p}
        require(len(pack_names)==18 and client==CLIENT_PINS.keys(),'unexpected canonical pack inventory')
        for name in sorted(pack_names|client):
            pack=z.read(name)
            if name in CLIENT_PINS:require(sha256(pack).hexdigest()==CLIENT_PINS[name],'canonical client pack changed')
            audit[name]=audit_pack(pack,identities,model_slots)
    return audit

class Registry:
    def __init__(self,raw,runtime):
        profiles=compile_tables(raw)
        early=proposal(raw)
        items={};canonical_rows={};proposed_rows={};labels={}
        def add(family,species,label,category,units,chance,draft):
            obj=_descriptor(family,label,category,draft)
            prior=items.get(obj.identity)
            require(prior is None or (category=='common_shared' and prior==obj),'conflicting public item id')
            require(label.casefold() not in labels or labels[label.casefold()]==obj.identity,'label would alias another native item')
            require(not draft or category!='common_shared' or prior is not None,'early shared item lacks exact canonical identity')
            labels[label.casefold()]=obj.identity
            items[obj.identity]=obj
            return Binding(family,species,category,label,units,chance,obj.identity,'proposal_only' if draft else 'canonical')
        for p in sorted(profiles.values(),key=lambda x:x.family):
            if p.drops:
                canonical_rows[p.native_id]=tuple(
                    add(p.family,p.native_id,d.name,d.category,d.units,d.chance_percent,False) for d in p.drops)
        for p in early['rows']:
            proposed_rows[p['species']]=tuple(add(p['family'],p['species'],d['name'],d['category'],d['units'],
                                                  d['chance_pct'],True) for d in p['drops'])
        calls=[*canonical_rows.values(),*proposed_rows.values()]
        require(len(canonical_rows)==77 and len(proposed_rows)==13 and not canonical_rows.keys()&proposed_rows.keys()
            and len(items)==153 and sum(len(pair) for pair in calls)==180,'unexpected reviewed coverage')
        require(set(SHARED)=={i.label for i in items.values() if i.category=='common_shared'}
            and len(set(SHARED.values()))==len(SHARED),'explicit shared slot map differs from catalog')
        slots={n for i in items.values() for n in (i.model,i.model+1)}
        require(len(slots)==2*len(items) and len({i.future_model for i in items.values()})==len(items),'duplicate model or sentinel')
        audit=audit_current_runtime(runtime,items,slots)
        self._raw=raw
        self.items=MappingProxyType(dict(sorted(items.items())))
        self.canonical=MappingProxyType(canonical_rows)
        self.proposed=MappingProxyType(proposed_rows)
        self._audit=audit

    def policy(self,species):
        """Exact canonical-only candidate inputs for the existing dry-run pipeline."""
        rows=self.canonical.get(species)
        require(rows is not None,'species absent from exact canonical bindings (proposals cannot bind)')
        return _policy_from_catalog(self._raw,species,tuple((x.label,x.identity) for x in rows))

    def match_descriptor(self,stack,*,allow_proposed=False):
        """Strict structural identity lookup only. A matching stack is not an issuance receipt."""
        try:
            if type(stack) is not dict or stack.get('id')!=CARRIER or type(stack.get('count')) is not int:return None
            ident=stack['components']['minecraft:custom_data']['origins_drop']['id']
            row=self.items.get(ident)
            if row is None or (row.origin=='proposal_only' and allow_proposed is not True):return None
            encoded=canonical(stack)
            known=(canonical(row.native_stack(stack['count'])), canonical(row.native_serialized_stack(stack['count'])))
            return row if encoded in known else None
        except (KeyError,TypeError,ValueError,AttributeError):
            return None

    def report(self):
        def grouped(values):
            return [{'species':k,'drops':[r.__dict__.copy() for r in v]} for k,v in values.items()]
        return {'schema':SCHEMA,'sourceCatalogSha256':sha256(self._raw).hexdigest(),'sourceRuntimeSha256':RUNTIME_PIN,
          'runtimeEnabled':False,'nativePaymentVerified':False,'artAssigned':False,'nativeCodecVerified':False,
          'canonicalTables':len(self.canonical),'canonicalBindings':sum(map(len,self.canonical.values())),
          'proposalTables':len(self.proposed),'proposalBindings':sum(map(len,self.proposed.values())),
          'identities':len(self.items),'itemOriginCounts':dict(Counter(i.origin for i in self.items.values())),
          'descriptors':[dict(identity=i.identity,label=i.label,category=i.category,carrier=CARRIER,
            modelId=i.model,reservedFallbackThreshold=i.model+1,prospectiveArtPath=i.future_model,
            origin=i.origin,nativeStackCandidate=i.native_stack()) for i in self.items.values()],
          'canonical':grouped(self.canonical),'proposed':grouped(self.proposed),
          'collisionAudit':{'scope':'only exact current rehearsal 18 server packs plus 2 client packs',
                            'unboundedCoInstallCertified':False,'exactPacks':json.loads(canonical(self._audit))}}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for param in ('catalog','runtime','out'):p.add_argument('--'+param,type=Path,required=True)
    a=p.parse_args()
    result=Registry(a.catalog.read_bytes(),a.runtime.read_bytes()).report()
    with a.out.open('xb') as f:f.write(canonical(result)+b'\n')
