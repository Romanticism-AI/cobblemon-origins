"""Two OFF native starter footprints within the already signed Frostpine Woodland."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from math import dist
from pathlib import Path
from zipfile import ZipFile

from canonical_field_signs import PADS, RETREATS
from canonical_frostpine import BINDINGS
from continental_hunt import FROSTPINE_BEDS
from gustbreak_private_habitats import read_region
from kettlecut_private_habitats import SITES as KETTLE
from outwash_starter_habitats import MOD, sense
from rushwater_private_pilot import render
from slagveil_private_habitat import CAT, TEN, pin
from ten_field_coverage import distances, exact_graph
from frostpine_woodland import TRAILS, trace, world
from shore_pith_trial import NODES as PITH
from wildlife_bridge import export

REGION = 'region/r.-3.-1.mca'
NATIVE = '54b071e78ddecaf8b3c55dbc7f5275268b29f7318914e6a34c1be31f113c5f71'
WOOD = '1c78599c0249f8d76fae315bb82053f6d9a7a07ed1f552cfb08e5cf2074eb4a3'
WET = 'a73dbeac51acbd04810eda49860e1a80cc31a76b2fec14563864d053630721aa'
HOME = (-1176,116,-502)
SWINUB_STAND = PADS[0][0]
DRY = {'tuff','andesite','stone','snow_block','calcite','polished_tuff'}
SITES = {
    'calcite-bench': dict(site='East Hollow Calcite Bench', ns='origins_frostpine_calcite',prefix='owfc',
        species='Cleffa',family='F011',generation=2,role='Guardian',native_type='fairy',
        level=1,profile_min=1,trail='High Shoulder',material='calcite',distance=165,
        stand=(-1243,105,-448),route=tuple(zip(range(-1237,-1257,-1),
             (106,106,106,106,105,105,105,105,105,105,105,105,105,105,105,105,105,105,105,105),[-448]*20,strict=True))),
    'snow-ledge': dict(site='Frostpine Echo Ledge',ns='origins_frostpine_echo',prefix='owfe',
        species='Chingling',family='F010',generation=4,role='Priest',native_type='psychic',
        level=2,profile_min=2,trail='Ridge Traverse',material='snow_block',distance=294,
        stand=(-1352,110,-384),route=((-1357,111,-384),(-1356,111,-384),(-1355,111,-384),
            (-1354,110,-384),(-1353,110,-384),(-1352,110,-384),(-1351,110,-384),(-1351,110,-385))),
}


def geometry(ten, woodland, wet, catalog, mod):
    for p,h in ((ten,TEN),(woodland,WOOD),(wet,WET),(catalog,CAT),(mod,MOD)):
        pin(p,h)
    routes={k:{world((x,y,z)) for x,z,y in trace(t)} for k,t in TRAILS.items()}
    wood=json.loads(woodland.read_text())
    if ({k:len(trace(t)) for k,t in TRAILS.items()}!=wood['trail_samples']
            or wood['old_columns_unchanged']<1 or wood['source_mobs'] or wood['source_nodes']):
        raise ValueError('Expected reviewed signed terrain-only woodland source')
    with ZipFile(wet) as w:
        melt=json.loads(w.read('origins-meltwater-private-fixture.json'))
    with ZipFile(ten) as t:
        raw=t.read(REGION)
        if sha256(raw).hexdigest()!=NATIVE:
            raise ValueError('Exact native Frostpine region required')
        graph,_=exact_graph(t,json.loads(t.read('geometry-receipt.json'))['regions'],(-1405,-1080,-535,-315),set())
    native=read_region(raw,-3,-1)
    routes_union=set.union(*routes.values())
    xz=lambda p:(p[0],p[2])
    fish={(x,z) for x,y,z in melt['headroom']+melt['floors']+melt['rim']+melt['targets']+melt['stances']}
    pith={xz(p) for _,h,f in PITH for p in (h,f)}
    timber={xz(p) for _,_,_,h,f,_ in BINDINGS for p in (h,f)}|{(-1254,-440)}
    baseline_swinub={xz(p) for p in [*FROSTPINE_BEDS,*PADS[0],*(a[-1] for a in RETREATS[0])]}
    kettle={xz(p) for s in KETTLE.values() for p in s['route']}
    stages={s['id']:s for s in json.loads(catalog.read_text())['registry']}
    tree={xz(p) for p,m in native.items() if m.endswith('spruce_log') or m.endswith('spruce_leaves')}
    reserve=fish|pith|timber|baseline_swinub|tree|{xz(p) for p in routes_union}
    costs=distances(graph,HOME,{SWINUB_STAND,*[s['stand'] for s in SITES.values()],
                               *(f for _,_,_,h,f,_ in BINDINGS)})
    if len(costs)!=6:
        raise ValueError('Existing signed Timber/Swinub path has disconnected')
    results={}
    def margin(ps,exclude):
        return min(max(abs(x-a),abs(z-b)) for x,y,z in ps for a,b in exclude)
    with ZipFile(mod) as species:
        for key,s in SITES.items():
            row=stages[s['family']]
            stock=json.loads(species.read(f"data/cobblemon/species/generation{s['generation']}/{s['species'].lower()}.json"))
            if (row['species']!=s['species'] or row['class']!=s['role'] or row['approval']!='user_approved'
                    or 'Articuno' not in row['realms'] or stock['primaryType']!=s['native_type']
                    or not stock['implemented'] or stock['name']!=s['species']
                    or any(stock['hitbox'][k]*stock['baseScale']>2 for k in ('width','height'))):
                raise ValueError('Unapproved Articuno root, role or mismatching native hitbox/type')
            plan=s['route']; bed=plan[0]; stand=s['stand']; x,y,z=bed
            if plan[-1] not in routes[s['trail']] or stand not in plan[1:-1]:
                raise ValueError('Missing signed dry branch contact')
            pins=[(a,y,b) for a in range(x-1,x+2) for b in range(z-1,z+2)]
            def support(p):
                a,b,c=p
                m=native.get((a,b-1,c))
                if m not in DRY or any((a,b+k,c) in native for k in range(3)):
                    raise ValueError(f'Frostpine blocked clearance at {p}')
                return m
            for i,(a,b,c) in enumerate(plan):
                support((a,b,c))
                if i<len(plan)-1 and ((a,c) in reserve and (a,b,c) not in routes[s['trail']]):
                    raise ValueError('Retreat intersects legacy allocation')
                if i:
                    u,v,w=plan[i-1]
                    if abs(a-u)+abs(c-w)!=1 or abs(b-v)>1:
                        raise ValueError('Unsafe return grade')
            dist_eye,ray=sense(stand,bed)
            counts=sum(support(p)==s['material'] for p in pins)
            if (counts<7 or support(bed)!=s['material'] or not 4.8<=dist_eye<=8
                    or dist(bed,stand)<4.9 or any(p in native for p in ray)
                    or stand in routes_union or costs[stand]!=s['distance']):
                raise ValueError(f'Exact microhabitat material, sightline or off-road stance mismatch: {key}/{counts}')
            owned={n:margin((*plan,*pins),v) for n,v in (
                ('fishing',fish),('pith',pith),('timber',timber),('swinub',baseline_swinub),('kettlecut',kettle))}
            if min(owned.values())<8 or margin(pins,reserve)<4:
                raise ValueError(f'Insufficient clearance for {key}: {owned}, bed {margin(pins,reserve)}')
            results[key]=dict(site=s['site'],species=s['species'],family=s['family'],stageII=row['approval'],
                stageIIRole=s['role'],registryType=stock['primaryType'],nominalRegistryHitbox=stock['hitbox'],
                level=s['level'],profileMin=s['profile_min'],bed=bed,stand=stand,
                pins=[(*p,support(p)) for p in (stand,*pins)],dryHomeEdges=costs[stand],
                withdraw=plan[plan.index(stand):],bedExit=plan,eyeRayVoxels=ray,eyeDistance=round(dist_eye,3),
                dominantFloor=s['material'],dominantFloorCount=counts,minProtectedDistances=owned,
                minBedProtection=margin(pins,reserve),region=NATIVE,terrain=TEN,defaultOff=True,
                naturalGeneration=False,runtimeTested=False)
    comparison=dict(existingSwinub=dict(level=3,dryHomeEdges=costs[SWINUB_STAND],unchanged=True),
                    timberDryHomeEdges={key:costs[feet] for key,_,_,_,feet,_ in BINDINGS},
                    separateKettlecutLevels=[4,6],wetFootprintEnabled=False)
    return results,comparison


def build(p,s,comparison,stock=False):
    out=render(dict(p,baseline= comparison),stand=s['stand'],bed=s['route'][0],species=s['species'].lower(),
               namespace=s['ns'],prefix=s['prefix'],name=s['site'],realm=1,stock=stock,
               level=s['level'],extra_floor=DRY)
    route=f"data/{s['ns']}/function/eligible.mcfunction"
    out[route]=(f"execute unless score @s owzp_lv matches {s['profile_min']}..3 run return 0\n"
                "execute unless entity @s[scores={owze_id=1..}] run return 0\n"+out[route])
    return out


def main():
    p=ArgumentParser(description=__doc__)
    for name in ('ten','woodland','wet','catalog','mod','output'):
        p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--private-proposal-only',action='store_true',required=True)
    a=p.parse_args()
    if a.output.exists():
        p.error('Require new private output directory')
    results,comparison=geometry(a.ten,a.woodland,a.wet,a.catalog,a.mod)
    a.output.mkdir()
    for k,s in SITES.items():
        export(build(results[k],s,comparison),a.output/f'{k}-OFF.zip')
        export(build(results[k],s,comparison,stock=True),a.output/f'{k}-DO-NOT-INSTALL.zip')
    (a.output/'Frostpine-Starter-Coverage.json').write_text(json.dumps(dict(habitats=results,existing=comparison),indent=2)+'\n')


if __name__=='__main__':
    main()
