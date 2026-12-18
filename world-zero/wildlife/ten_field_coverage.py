"""Measure ten-field dry route reach, not completion, balance or natural spawns."""
from argparse import ArgumentParser
from collections import Counter, deque
import json
from pathlib import Path
import sys
from zipfile import ZipFile

from gustbreak_private_habitats import SITES as GUST
from kettlecut_private_habitats import SITES as KETTLE
from leegrass_private_habitat import STAND as LEE
from canonical_hunt_pilot import STAND as FROST
from rushwater_private_pilot import STAND as RUSH
from ember_private_pilot import STAND as EMBER
from slagveil_private_habitat import CAT, TEN, STAND as SLAG, pin

WORLD = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(WORLD / n) for n in ('qa','atlas','platform')]
from build_private_reviewed_six import coords, payload, records
from offline_anvil import parse_chunk
from resource_layers import points, validate

ATLAS = '47e86db096e19564b5e494bd3b0d60e3da2106e0b8354232a5c17132056373ed'
BASE_ATLAS = 'c3397bf0191f4839b7a52561191ab48457960c504cfee77deac7ee6ec09c3664'
SEALED = '55cde72ff9a4a9d480fd7d4d1a4bdd2f8e5e4c9927d302414ca00d41d8329453'
REALMS = {
    'articuno': 'Stillwing Sanctuary',
    'zapdos': 'Stormlee Sanctuary',
    'moltres': 'Emberwell Sanctuary',
}
WORLD_EXTENT = (-2140,2530,-2510,2580)
# The command-only flag is limited to a prior disposable macro run, never a natural event.
HUNTS = [
    ('articuno','Frostpine Hollow','F028','Swinub',3,FROST,True),
    ('zapdos','Leegrass Common','F004','Pidgey',2,LEE,True),
    ('zapdos','Rushwater Flats','F059','Spearow',2,RUSH,True),
    ('moltres','Ember Scrape','F078','Numel',2,EMBER,True),
    *(( 'articuno',s['name'],s['family'],s['species'],s['level'],s['stand'],False)
      for s in KETTLE.values()),
    *(('zapdos',s['label'],s['family'],s['root'],s['level'],s['stand'],True)
      for s in GUST.values()),
    ('moltres','Slagveil Blackstone Talus','F001','Geodude',8,SLAG,False),
]
BANDS = ((1,3),(4,6),(7,10))
# Canonical source: canonical_frostpine.py, canonical_stormfern.py,
# moltres/canonical_blackglass.py and profession_chains.json.
GATES = {
    'Lumberjack': dict(tool='Stillwing Hand Axe', toolTier=1, realmProfileLevelMin=1,
                       explicitProfessionRankMin=None,
                       note='No independent Lumberjack level gate in this pack'),
    'Herbalist': dict(tool='Stormkeeper Shears',toolTier=1,explicitProfessionRankMin=1,
                     note='owrh_rank only; no separate Herbalist rank evidenced'),
    'Miner': dict(tool='Ashford Pick',toolTier=1,explicitProfessionRankMin=1,
                  note='owrh_rank only; no separate Miner rank evidenced'),
}


def exact_graph(z, region_digests, bounds, wants):
    x0,x1,z0,z1 = bounds
    graph, seen = {}, {}
    want_chunks = {}
    for p in wants:
        x,y,b = p
        if not (x0<=x<=x1 and z0<=b<=z1):
            raise ValueError(f'Point outside its declared audit extent: {p}')
        want_chunks.setdefault((x//16,b//16), set()).add(p)
    for name, record in region_digests.items():
        rx, rz = coords(name)
        if 512*rx>x1 or 512*rx+511<x0 or 512*rz>z1 or 512*rz+511<z0:
            continue
        from hashlib import sha256
        data = z.read(name)
        if sha256(data).hexdigest()!=record['sha256']:
            raise ValueError(f'Anvil readback differs for {name}')
        for key, pkt in records(data).items():
            cx,cz = 32*rx+key%32,32*rz+key//32
            a,c = 16*cx,16*cz
            if a>x1 or a+15<x0 or c>z1 or c+15<z0:
                continue
            chunk=parse_chunk(payload(pkt),cx,cz,extra_dry={'moss_block'},persistent_spruce=True)
            clear, support = {}, {}
            for (dx,y,dz),material in chunk.items():
                x,b = a+dx,c+dz
                if x0<=x<=x1 and z0<=b<=z1:
                    bit = 1<<(y+64)
                    clear[x,b] = clear.get((x,b),0)|bit
                    if material != 'minecraft:spruce_leaves':
                        support[x,b] = support.get((x,b),0)|bit
            for where, mask in support.items():
                blocked = clear[where]
                stand = mask & ~(blocked>>1|blocked>>2|blocked>>3)
                if stand:
                    if where in graph:
                        raise ValueError('Duplicate geometry column')
                    graph[where] = stand<<1
            for x,y,b in want_chunks.get((cx,cz),()):
                v = chunk.get((x-a,y,b-c))
                seen[x,y,b] = None if v is None else v.removeprefix('minecraft:')
    return graph, seen


def distances(graph, source, targets):
    x,y,z=source
    root=1<<(y+64)
    if not graph.get((x,z),0)&root:
        raise ValueError('Sanctuary has no exact dry headroom')
    todo=set(targets)
    queue=deque([(source,0)])
    visited={source}
    results={}
    while queue and todo:
        p, step = queue.popleft()
        if p in todo:
            results[p] = step
            todo.remove(p)
        a,b,c = p
        hops=7<<(b+63)
        for u,w in ((a-1,c),(a+1,c),(a,c-1),(a,c+1)):
            allowed=graph.get((u,w),0)&hops
            while allowed:
                v=(allowed & -allowed).bit_length()-65
                allowed &= allowed-1
                candidate=(u,v,w)
                if candidate not in visited:
                    visited.add(candidate)
                    queue.append((candidate,step+1))
    return results


def supported(graph, p):
    x,y,z=p
    return bool(graph.get((x,z),0)&(1<<(y+64)))


def trail_summary(graph, fields):
    rows=[]
    for f in fields:
        trails=[[tuple(p) for p in t] for t in f['paths']]
        if len(trails)!=2 or any(not all(supported(graph,p) for p in t) for t in trails):
            raise ValueError(f'Atlas trail differs from ten-field terrain: {f["name"]}')
        if any(not all(abs(x-u)+abs(z-w)==1 and abs(y-v)<=1
                       for ((x,y,z),(u,v,w)) in zip(t,t[1:])) for t in trails):
            raise ValueError(f'Non-reciprocal authored trail: {f["name"]}')
        rows.append(dict(name=f['name'],realm=f['realm'],landmarkFeet=tuple(f['feet']),
                         contactFeet=[t[0] for t in trails], signedRouteEdges=[len(t)-1 for t in trails],
                         exactDryRoutes=True))
    return rows


def audit(geometry,sealed,catalog,atlas):
    for p,h in ((geometry,TEN),(sealed,SEALED),(catalog,CAT),(atlas,ATLAS)):
        pin(p,h)
    registry={r['id']:r for r in json.loads(catalog.read_text())['registry']}
    with ZipFile(sealed) as r:
        waypoints=json.loads(r.read('Region-Preview-Verification.json'))['waypoints']
        nodes=points(r)
    with ZipFile(atlas) as src:
        text=src.read('world.js').decode('utf8').strip()
    data=json.loads(text.removeprefix('window.ORIGINS=').removesuffix(';'))
    if (data['geometry']!=BASE_ATLAS or data['rehearsal']!=SEALED
            or len(data['fields'])!=10 or len({f['name'] for f in data['fields']})!=10
            or not all(f['realm'] in REALMS for f in data['fields'])):
        raise ValueError('Unexpected ten-field atlas route carrier')
    realms = {}
    with ZipFile(geometry) as z:
        regions=json.loads(z.read('geometry-receipt.json'))['regions']
        if len(regions)!=42:
            raise ValueError('Unexpected ten-field Anvil inventory')
        graph, observed=exact_graph(z,regions,WORLD_EXTENT,{p for n in nodes for p in n['witness']})
        validate(nodes,observed)
        fields=trail_summary(graph,data['fields'])
        for realm,home in REALMS.items():
            realm_wp=[p for p in waypoints if p['realm']==realm]
            source=next(tuple(w['feet']) for w in realm_wp if w['name']==home)
            realm_nodes=[n for n in nodes if n['realm']==realm]
            milestones=[w for w in realm_wp if w['category']=='dungeon']
            if sorted(w['level'] for w in milestones)!=[3,6,10]:
                raise ValueError('Expected exactly 3/6/10 dungeon approaches')
            h=[(field,family,root,lvl,stand,macro) for r,field,family,root,lvl,stand,macro in HUNTS if r==realm]
            objectives={p for _,_,_,_,p,_ in h}|{v['feet'] for v in realm_nodes}|{tuple(w['feet']) for w in realm_wp}
            realm_fields=[f for f in fields if f['realm']==realm]
            objectives.update(p for f in realm_fields for p in f['contactFeet'])
            objectives.update(f['landmarkFeet'] for f in realm_fields)
            costs=distances(graph,source,objectives)
            for f in realm_fields:
                f['contactDryEdges']=[costs.get(p) for p in f['contactFeet']]
                f['landmarkDryEdges']=costs.get(f['landmarkFeet'])
            missing = objectives-costs.keys()
            for x,y,z0 in missing:
                if not graph.get((x,z0),0)&(1<<(y+64)):
                    raise ValueError(f'{realm}: signed destination no longer has support/headroom at {(x,y,z0)}')
            hunts=[]
            for field,family,root,level,stand,macro in h:
                v=registry[family]
                if v['species']!=root or realm.title() not in v['realms']:
                    raise ValueError('Invalid Stage I realm stock')
                hunts.append(dict(site=field,species=root,stageIFamily=family,stageIIStatus=v['approval'],
                                  specimenLevel=level,dryEdges=costs.get(stand),observationFeet=stand,
                                  naturalBehaviorEnabled=False, priorSeparateCommandOnlyProof=macro,
                                  candidateStatus='new OFF correction' if stand==SLAG else 'existing OFF pilot'))
            by_band={}
            for lo,hi in BANDS:
                band=[v for v in hunts if lo<=v['specimenLevel']<=hi]
                by_band[f'{lo}-{hi}'] = dict(hunts=band, nativeNaturalSpawnCount=0,
                    materialSites=[dict(id=n['id'],name=n['name'],site=n['site'],profession=n['profession'],
                            tier=1,feet=n['feet'],dryEdges=costs.get(n['feet']),runtimeStartsOff=True,
                            gate=GATES[n['profession']]) for n in realm_nodes] if lo==1 else [],
                    dungeonApproach=next(dict(name=w['name'],dryEdges=costs.get(tuple(w['feet'])),
                            bossReadinessInferred=False) for w in milestones if w['level']==hi))
            realms[realm]=dict(sanctuary=home,realmRoster={
                  'stageIRoots':sum(realm.title() in v['realms'] for v in registry.values()),
                  'stageIIStatuses':dict(Counter(v['approval'] for v in registry.values() if realm.title() in v['realms']))},
                  bands=by_band, alternateTerrainRoutes=realm_fields, unreachableSignedWaypoints=sorted(missing))
    return dict(schema='origins/ten-field-offline-coverage/1', geometrySha256=TEN,
                sealedDeclarationsSha256=SEALED, rosterSha256=CAT, atlasRouteCarrierSha256=ATLAS, realms=realms,
                scope='Shortest cardinal dry geometry traces; platforms/keys/doors/entry and actual movement untested',
                materialScope='Only 9 exact embedded Tier-I resource stances; separate private training, recipes, static geology and observation-only fishing are not repeatable node evidence',
                bandRule='Band denotes an authored specimen level or dungeon approach, not distance, availability or successful clear')


def main():
    p=ArgumentParser(description=__doc__)
    for flag in ('geometry','sealed','catalog','atlas'):
        p.add_argument('--'+flag,type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(audit(a.geometry,a.sealed,a.catalog,a.atlas),indent=2))


if __name__=='__main__':
    main()
