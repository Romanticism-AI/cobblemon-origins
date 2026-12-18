"""Two optional private Moltres starter wildlife beds on actual Cistern Outwash."""
from argparse import ArgumentParser
from fractions import Fraction
from hashlib import sha256
import json
from math import ceil, dist, floor
from pathlib import Path
from zipfile import ZipFile

from ember_private_pilot import BED as EMBER_BED, STAND as EMBER_STAND
from gustbreak_private_habitats import read_region
from rushwater_private_pilot import render
from slagveil_private_habitat import CAT, TEN, pin
from ten_field_coverage import distances, exact_graph
from wildlife_bridge import export
from blackglass_copper_hosts import NODES as COPPER

OUTWASH = '72b819f9e4a274559aef514a3a07af9ca3bebb96217d6b075b01703e2bc9684d'
REGION = 'region/r.-2.1.mca'
NEW = '7e961589b186d4d9999cd3df71fbccd8b188f32734f0524e8145a79e438bb44f'
SEALED = '55cde72ff9a4a9d480fd7d4d1a4bdd2f8e5e4c9927d302414ca00d41d8329453'
OLD = '2f2f31ef1864fe90c290a56e0a03af61a9947613b5f1d43d12372566e99f0126'
SURVEY = 'c4a9b9df56251946aff0bcc8571999a7aaf9d7100eee2574b4442750b4967d69'
MOD = '77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978'
HOME = (-896,104,673)
SCORIA = (-1040,94,661)
DRY = {'tuff','basalt','polished_tuff','terracotta','clay','yellow_terracotta','blackstone'}
SITES = {
    'silt-verge': dict(site='Split Weir Silt Verge', ns='origins_outwash_silt', prefix='owos',
        species='Rattata', family='F006',level=1,profile_min=1,trail=2,
        material='clay', eye_range=(6,8), distance=111, stand=(-846,89,734),
        route=((-851,85,734),(-850,85,734),(-849,86,734),(-848,87,734),(-847,88,734),
               (-846,89,734),(-845,90,734),(-844,90,734),(-843,91,734),(-842,91,734),(-841,91,734))),
    'basalt-shoulder': dict(site='Outwash Basalt Shoulder', ns='origins_outwash_basalt', prefix='owob',
        species='Rhyhorn', family='F081',level=3,profile_min=3,trail=3,
        material='basalt',eye_range=(7,9), distance=198, stand=(-807,105,782),
        route=((-809,108,775),(-808,108,775),(-807,108,775),(-807,108,776),(-807,107,777),
               (-807,107,778),(-807,106,779),(-807,105,780),(-807,105,781),(-807,105,782),
               (-807,104,783),(-807,104,784),(-807,104,785),(-807,104,786))),
}


def voxels_between(a,b):
    # Exact rational traversal through every occupied-volume voxel intersected.
    # Edge-only tangencies do not add a second voxel; no sampling shortcuts.
    a,b=tuple(map(Fraction,a)),tuple(map(Fraction,b))
    d=tuple(v-u for u,v in zip(a,b,strict=True))
    cuts={Fraction(0),Fraction(1)}
    for orig,v,target in zip(a,d,b,strict=True):
        if v:
            cuts|={(edge-orig)/v for edge in range(floor(min(orig,target))+1,ceil(max(orig,target)))}
    seq=sorted(cuts)
    probes=[seq[0],*((x+y)/2 for x,y in zip(seq,seq[1:])),seq[-1]]
    return tuple(dict.fromkeys(tuple(floor(u+t*v) for u,v in zip(a,d,strict=True)) for t in probes))


def sense(a,b):
    x,y,z=a;u,v,w=b
    origin=(x+Fraction(1,2),y+Fraction(162,100),z+Fraction(1,2))
    target=(u+Fraction(1,2),v+Fraction(2,5),w+Fraction(1,2))
    return dist(origin,target), voxels_between(origin,target)


def geometry(ten, outwash, sealed, survey, catalog, mod):
    for p,h in ((ten,TEN),(outwash,OUTWASH),(sealed,SEALED),(survey,SURVEY),(catalog,CAT),(mod,MOD)):
        pin(p,h)
    with ZipFile(ten) as t,ZipFile(outwash) as o,ZipFile(sealed) as b,ZipFile(survey) as s:
        raw=t.read(REGION);base=b.read('ORIGINS-Private-Rehearsal/'+REGION)
        if (sha256(raw).hexdigest()!=NEW or raw!=o.read(REGION) or sha256(base).hexdigest()!=OLD):
            raise ValueError('Outwash native Anvil differs from the exact additive survey')
        trail=json.loads(o.read('Cistern-Outwash-Proof.json'))
        work=json.loads(s.read('origins-outwash-survey-evidence.json'))
        graph,_=exact_graph(t,json.loads(t.read('geometry-receipt.json'))['regions'],(-1165,-765,575,860),set())
    blocks, old=read_region(raw,-2,1),read_region(base,-2,1)
    if (work['nativeRegion']!=NEW or trail['existingColumnsChanged']!=0 or not trail['wildTerrainOnly']
            or any(blocks.get(p)!=m for p,m in old.items())):
        raise ValueError('Previously occupied Emberwell terrain or survey authority changed')
    row={r['id']:r for r in json.loads(catalog.read_text())['registry']}
    old_roads={(x,z) for x,y,z in old}
    surveyed_roads={p[:3] for seg in trail['trails'] for p in map(tuple,seg)}
    trails={(x,z) for x,y,z in surveyed_roads}
    masonry={(x,z) for (x,y,z),m in blocks.items() if
             m in {'copper_block','stone_bricks','polished_tuff','polished_andesite'} or m.endswith('_ore')}
    def xz(p):return p[0],p[2]
    maintenance={xz(p) for w in work['witnesses'].values()
                 for p in (w['feet'],w['block'],*voxels_between(
                     tuple(Fraction(str(v)) for v in w['eye']),tuple(Fraction(v)+Fraction(1,2) for v in w['block'])))}
    reserved=old_roads|trails|masonry
    copper={xz(p) for _,host,stand,_ in COPPER for p in (host,stand)}
    observed={s['stand'] for s in SITES.values()}|{EMBER_STAND,SCORIA}|{p for _,h,f,_ in COPPER for p in (f,)}
    home=distances(graph,HOME,observed)
    if observed-home.keys():
        raise ValueError('Disconnected starter route or inaccessible existing economy')
    def margin(positions,occupied):
        return min(max(abs(x-u),abs(z-v)) for x,_,z in positions for u,v in occupied)

    results={}
    with ZipFile(mod) as species:
        for key,s in SITES.items():
            family=row[s['family']]
            stock=json.loads(species.read(f'data/cobblemon/species/generation1/{s["species"].lower()}.json'))
            box=stock['hitbox']; scale=stock['baseScale']
            if (family['species']!=s['species'] or 'Moltres' not in family['realms'] or not stock['implemented']
                    or stock['name']!=s['species'] or box['width']*scale>2 or box['height']*scale>2):
                raise ValueError('Species not in exact roster/registry or cannot fit nominal footbed')
            plan=s['route'];stand=s['stand'];bed=plan[0]
            x,y,z=bed
            tiles=[(u,y,w) for u in range(x-1,x+2) for w in range(z-1,z+2)]
            def support(p):
                a,b,c=p
                m=blocks.get((a,b-1,c))
                if m not in DRY or any((a,b+k,c) in blocks for k in range(3)):
                    raise ValueError(f'Unsafe dry foot profile {p}')
                return m
            if plan[-1] not in {tuple(p) for p in trail['trails'][s['trail']]} or stand not in plan[1:-1]:
                raise ValueError('No exact low/high route continuation')
            for i,p in enumerate(plan):
                support(p)
                if (i<len(plan)-1 and (xz(p) in reserved or margin((p,),maintenance)<6)
                        or i and (abs(plan[i-1][0]-p[0])+abs(plan[i-1][2]-p[2])!=1
                                  or abs(plan[i-1][1]-p[1])>1)):
                    raise ValueError('Protected surface or non-reciprocal withdrawal')
            if not all(support(p)==s['material'] for p in tiles):
                raise ValueError('Distinct exact all-clay/all-basalt bed required')
            ray_length,ray=sense(stand,bed)
            if (not s['eye_range'][0]<=ray_length<=s['eye_range'][1] or any(p in blocks for p in ray)
                    or home[stand]!=s['distance']):
                raise ValueError(f'Sightline or home route differs for {key}: {ray_length}, {home[stand]}')
            pads=margin(tiles,reserved)
            survey_buffer=margin(tiles,maintenance)
            work_buffer=margin((*tiles,*plan),copper)
            if pads<5 or survey_buffer<6 or work_buffer<12:
                raise ValueError('Bed overlaps terrain, survey sightline, or profession work')
            results[key]=dict(pins=[(*p,support(p)) for p in (stand,*tiles)], bed=bed, stand=stand,
                species=s['species'],family=s['family'],stageII=family['approval'],
                nominalRegistryHitbox=box, registryType=[stock['primaryType'],stock.get('secondaryType')],
                level=s['level'],profileMin=s['profile_min'],dryHomeEdges=home[stand],
                withdraw=plan[plan.index(stand):], bedExit=plan, eyeRayVoxels=ray,
                eyeDistance=round(ray_length,3),minBedProtection=pads,minSurveyProtection=survey_buffer,
                minCopperProtection=work_buffer,region=NEW,terrain=TEN,cobblemonJar=MOD,
                runtimeTested=False,defaultOff=True,naturalGeneration=False)
    a,b=[p['bed'] for p in results.values()]
    if dist(a,b)<25 or not distances(graph,SITES['silt-verge']['stand'],{SITES['basalt-shoulder']['stand']}):
        raise ValueError('Habitats must be independent and connected by dry geometry')
    compare=dict(emberScrapeObservation=home[EMBER_STAND],emberScrapeSpecies='Numel',
                 scoriaApproach=home[SCORIA],scoriaCopperWorkFaces={k:home[f] for k,h,f,_ in COPPER})
    return results,compare


def build(proof,site,compare,stock=False):
    data=render(dict(proof,unchangedExisting=compare),stand=site['stand'],bed=site['route'][0],
                species=site['species'].lower(),namespace=site['ns'],prefix=site['prefix'],
                name=site['site'],realm=3,stock=stock,level=site['level'],extra_floor=DRY)
    key=f"data/{site['ns']}/function/eligible.mcfunction"
    data[key]=(f"execute unless score @s owzp_lv matches {site['profile_min']}..3 run return 0\n"
               "execute unless entity @s[scores={owze_id=1..}] run return 0\n"+data[key])
    return data


def main():
    p=ArgumentParser(description=__doc__)
    for name in ('ten','outwash','sealed','survey','catalog','mod','output'):
        p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--private-proposal-only',action='store_true',required=True)
    a=p.parse_args()
    if a.output.exists():
        p.error('Require a new private output directory')
    results, compare=geometry(a.ten,a.outwash,a.sealed,a.survey,a.catalog,a.mod)
    a.output.mkdir()
    for key,s in SITES.items():
        export(build(results[key],s,compare),a.output/f'{key}-OFF.zip')
        export(build(results[key],s,compare,stock=True),a.output/f'{key}-DO-NOT-INSTALL.zip')
    (a.output/'Outwash-Starter-Coverage.json').write_text(json.dumps(dict(habitats=results,existing=compare),indent=2)+'\n')


if __name__=='__main__':
    main()
