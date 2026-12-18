"""Two isolated OFF Zapdos mid-corridor habitats on the unmodified ten-field Anvil."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from math import dist
from pathlib import Path
from zipfile import ZipFile

from gustbreak_private_habitats import read_region
from outwash_starter_habitats import MOD, sense
from rushwater_private_pilot import render
from slagveil_private_habitat import CAT, TEN, pin
from ten_field_coverage import distances, exact_graph
from wildlife_bridge import export
from canonical_stormfern import ANCHORS
from freight_and_outwash import ZAP_ORE, ZAP_USE
from fulgar_approach import ALT, BENCH
from moraine_seam import cross

ROAD = 'cabd4df4bd8ad78f486fd17db26fdb90f5c25b757510bde04f2cfbcbf7753430'
HOME = (672,79,290)
REEDGLASS = (1534,69,672)
FULGAR = (2381,113,227)
DRY = {'andesite','basalt','tuff','polished_andesite','polished_tuff'}
SITES = {
    'fracture-lee': dict(site='Reedglass Fracture Lee', ns='origins_reedglass_fracture_lee', prefix='owzl',
        species='Aron', family='F033', generation=3, typed=('steel','rock'), role='Guardian',
        level=4, profile_min=4, dry_home=2349, material='andesite', grade=(-10,-4),
        region='region/r.3.1.mca', pin='188f4098da64e4dc6a454bcba74eafb11843b7b2124c96d6ea1fa84f88c2287a',
        rx=3,rz=1, stand=(1743,71,806),
        route=((1749,70,806),(1748,70,806),(1747,70,806),(1746,70,806),(1745,70,806),
               (1744,71,806),(1743,71,806),(1742,72,806),(1741,73,806),(1740,73,806),
               (1740,74,807),(1739,75,807),(1739,76,808),(1739,77,809),(1739,77,810),
               (1739,77,811),(1739,77,812))),
    'haul-brow': dict(site='Fulgar High Haul Brow', ns='origins_fulgar_haul_brow', prefix='owzhb',
        species='Magnemite', family='F047', generation=1, typed=('electric','steel'), role='Mage',
        level=6, profile_min=5, dry_home=3846, material='basalt',grade=(5,12),
        region='region/r.4.0.mca', pin='e39735a60bb6db12ddd070860fc2ac577d7408ec3594b60ce25f3166b14cc2e6',
        rx=4,rz=0,stand=(2300,110,400),
        route=((2306,111,400),(2305,111,400),(2304,111,400),(2303,111,400),(2302,111,400),
               (2301,111,400),(2300,110,400),(2299,109,400),(2298,108,400),(2297,107,400),
               (2297,106,401),(2296,105,401),(2295,104,401),(2294,103,401),(2293,103,401),(2292,103,401))),
}


def verify(ten, road, catalog, mod):
    for p,h in ((ten,TEN),(road,ROAD),(catalog,CAT),(mod,MOD)):
        pin(p,h)
    proof=json.loads(road.read_text())
    route=[tuple(p) for p in proof['route']]
    if (proof['physical_steps']!=2036 or proof['reverse_steps']!=2036 or not proof['with_water_same_path']
            or proof['realm']!='zapdos'):
        raise ValueError('Expected exact dry Reedglass to Fulgar signed corridor')
    with ZipFile(ten) as z:
        graph,_=exact_graph(z,json.loads(z.read('geometry-receipt.json'))['regions'],(605,2530,204,1040),set())
        by_region={}
        for s in SITES.values():
            raw=z.read(s['region'])
            if sha256(raw).hexdigest()!=s['pin']:
                raise ValueError(f"Signed Anvil region changed: {s['region']}")
            by_region[s['region']]=read_region(raw,s['rx'],s['rz'])
    wanted={s['stand'] for s in SITES.values()}
    home=distances(graph,HOME,wanted|{REEDGLASS,FULGAR})
    reed_end=distances(graph,REEDGLASS,wanted|{FULGAR})
    fulgar_end=distances(graph,FULGAR,wanted)
    if (wanted-home.keys() or wanted-reed_end.keys() or wanted-fulgar_end.keys()
            or home[REEDGLASS]!=2076 or home[FULGAR]!=4100):
        raise ValueError('Signed bracket endpoints or continuous dry walks differ')
    route_xz={(x,z) for x,y,z in route}
    route_xz|={(x,z) for p in (ALT,BENCH) for x,z in cross(p)}
    all_resources={(x,z) for x,y,z in (ZAP_USE,ZAP_ORE,*(p for _,h,f in ANCHORS for p in (h,f)))}
    hazards={'copper_block','iron_block','stone_bricks','spruce_planks','tuff_bricks','orange_terracotta'}
    picks={r['id']:r for r in json.loads(catalog.read_text())['registry']}
    def margin(ps, reserve):
        return min(max(abs(x-u),abs(z-v)) for x,y,z in ps for u,v in reserve)
    summaries={}
    with ZipFile(mod) as jar:
        for key,s in SITES.items():
            world=by_region[s['region']]
            copied=picks[s['family']]
            root=s['species']
            species=json.loads(jar.read(f"data/cobblemon/species/generation{s['generation']}/{root.lower()}.json"))
            types=(species['primaryType'],species['secondaryType'])
            if (not species['implemented'] or species['name']!=root or types!=s['typed']
                    or copied['species']!=root or copied['class']!=s['role'] or 'Zapdos' not in copied['realms']
                    or any(species['hitbox'][k]*species['baseScale']>2 for k in ('width','height'))):
                raise ValueError('Pinned native species/type/role/realm or hitbox disagrees')
            plan=s['route']; stand=s['stand']; bed=plan[0]; x,y,z=bed
            pads=[(a,y,b) for a in range(x-1,x+2) for b in range(z-1,z+2)]
            infrastructure={(a,c) for (a,b,c),m in world.items() if m.endswith('_ore') or m in hazards}
            def floor(p):
                a,b,c=p;m=world.get((a,b-1,c))
                if m not in DRY or any((a,b+i,c) in world for i in range(3)):
                    raise ValueError(f'Blocked or wet dry footing at {p}')
                return m
            if (plan[-1] not in route or stand not in plan[1:-1]
                    or not s['grade'][0]<=bed[1]-plan[-1][1]<=s['grade'][1]):
                raise ValueError('Relative terrain height no longer matches lower/upper signed route')
            for i,(a,b,c) in enumerate(plan):
                floor((a,b,c))
                if (i<len(plan)-1 and (a,c) in route_xz|infrastructure) or (i and
                        (abs(a-plan[i-1][0])+abs(c-plan[i-1][2])!=1 or abs(b-plan[i-1][1])>1)):
                    raise ValueError('Reserved route/structure overlap or invalid reversible retreat')
            length, ray = sense(stand,bed)
            exposure=bed[1]-plan[-1][1]
            if (floor(bed)!=s['material'] or any(p in world for p in ray) or not 5<length<8
                    or dist(bed,stand)<5 or not home[REEDGLASS]<home[stand]==s['dry_home']<home[FULGAR]):
                raise ValueError(f'{key}: invalid material, geometry progression, separation or eye line')
            margins=dict(road=margin(pads,route_xz),structures=margin((*pads,*plan),infrastructure),
                         signedResource=margin((*pads,*plan),all_resources))
            if margins['road']<4 or margins['structures']<4 or margins['signedResource']<12:
                raise ValueError(f'{key}: resource/road exclusion too small {margins}')
            summaries[key]=dict(site=s['site'],species=root,registryType=types,family=s['family'],
                stageII=copied['approval'],stageIIRole=s['role'],level=s['level'],profileMin=s['profile_min'],
                bed=bed,stand=stand,pins=[(*p,floor(p)) for p in (stand,*pads)],region=s['pin'],terrain=TEN,
                dryHomeEdges=home[stand],fromReedglassDryEdges=reed_end[stand],toFulgarDryEdges=fulgar_end[stand],
                signedTrailContact=plan[-1],signedTrailIndex=route.index(plan[-1]),relativeBedHeight=exposure,
                withdraw=plan[plan.index(stand):],bedExit=plan,eyeRayVoxels=ray,eyeDistance=round(length,3),
                minProtectedDistances=margins,nominalRegistryHitbox=species['hitbox'],
                defaultOff=True,runtimeTested=False,naturalGeneration=False)
    low,high=summaries.values()
    if low['signedTrailIndex']>=high['signedTrailIndex'] or dist(low['bed'],high['bed'])<100:
        raise ValueError('Expected two separate ordered encounters, not repeat sites')
    return summaries,dict(reedglassApproach=home[REEDGLASS],fulgarApproach=home[FULGAR],
                         approachToApproachDryEdges=reed_end[FULGAR],exactSignedRoute=ROAD)


def build(proof,site,bracket,stock=False):
    out=render(dict(proof,unchangedApproachBracket=bracket),stand=site['stand'],bed=site['route'][0],
               species=site['species'].lower(),namespace=site['ns'],prefix=site['prefix'],
               name=site['site'],realm=2,stock=stock,level=site['level'],extra_floor=DRY)
    key=f"data/{site['ns']}/function/eligible.mcfunction"
    out[key]=(f"execute unless score @s owzp_lv matches {site['profile_min']}..6 run return 0\n"
              "execute unless entity @s[scores={owze_id=1..}] run return 0\n"+out[key])
    return out


def main():
    p=ArgumentParser(description=__doc__)
    for name in ('ten','road','catalog','mod','output'):
        p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--private-proposal-only',action='store_true',required=True)
    a=p.parse_args()
    if a.output.exists():
        p.error('Require a fresh private output directory')
    proofs,bracket=verify(a.ten,a.road,a.catalog,a.mod)
    a.output.mkdir()
    for k,s in SITES.items():
        export(build(proofs[k],s,bracket),a.output/f'{k}-OFF.zip')
        export(build(proofs[k],s,bracket,stock=True),a.output/f'{k}-DO-NOT-INSTALL.zip')
    (a.output/'Zapdos-Mid-Coverage.json').write_text(json.dumps(dict(habitats=proofs,bracket=bracket),indent=2)+'\n')


if __name__=='__main__':
    main()
