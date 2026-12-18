"""One exact OFF wild lookout bed on the dry upper Kilnward path, not a boss."""
from argparse import ArgumentParser
from fractions import Fraction
from hashlib import sha256
import json
from math import dist
from pathlib import Path
from zipfile import ZipFile

from gustbreak_private_habitats import read_region
from outwash_starter_habitats import MOD, sense, voxels_between
from rushwater_private_pilot import render
from slagveil_private_habitat import CAT, TEN, SLAG, NEW as SLAG_REGION, BED as GEODUDE_BED
from slagveil_private_habitat import COURSE as GEODUDE_RETREAT, STAND as GEODUDE_STAND, pin
from ten_field_coverage import distances, exact_graph
from wildlife_bridge import export
from ashen_crown_traverse import SEATS as CROWN_SOLVER
from blackglass_copper_hosts import NODES as COPPER

REGION = 'region/r.-3.4.mca'
NATIVE = '31350ce557a3dceb2d5808920adb28bd4a490076e289431602bb8b7074cda8b2'
PREVIOUS = 'f7a7277d1d9e0bafce251e6d6ee863c0c1540bb717f388b04410b005cf74c0a0'
FUMAROLE = 'bfbccb13f94b0ab462b0e1385d962322d8c306263d9c450fb7b67bcf5f0cf731'
SEALED = '55cde72ff9a4a9d480fd7d4d1a4bdd2f8e5e4c9927d302414ca00d41d8329453'
LIVE_RAYS = 'a2a5e0a4f3f39fe6fced06b32ae7a132d88383e96133aeaa150072dd1b47c3cd'
SLAG_FILE = 'region/r.-2.4.mca'
HOME = (-896,104,673)
BLACKGLASS = (-1208,101,2053)
ASHEN = (132,162,2128)
NS = 'origins_kilnward_rim_lee'
DRY = {'basalt','smooth_basalt','blackstone','tuff','andesite','terracotta'}
COURSE = ((-1065,134,2328),(-1066,134,2328),(-1066,134,2327),(-1066,134,2326),
          (-1066,134,2325),(-1066,134,2324),(-1066,134,2323),(-1066,134,2322),
          (-1066,134,2321),(-1066,134,2320),(-1066,134,2319),(-1066,135,2318),
          (-1066,135,2317),(-1066,135,2316),(-1066,135,2315),(-1066,135,2314),
          (-1066,136,2313),(-1066,136,2312),(-1066,136,2311),(-1066,136,2310),
          (-1066,137,2309),(-1066,137,2308),(-1066,137,2307))
BED, STAND = COURSE[0], COURSE[7]


def centered(p):
    return tuple(Fraction(v)+Fraction(1,2) for v in p)


def eye(p):
    x,y,z=p
    return Fraction(x)+Fraction(1,2),Fraction(y)+Fraction(162,100),Fraction(z)+Fraction(1,2)


def first_hit(world, eye_point, aim, target, material):
    ray=voxels_between(eye_point,aim)
    hit=next((p for p in ray if p in world),None)
    if hit!=tuple(target) or world.get(hit)!=material:
        raise ValueError(f'Exact protected solver ray changed: expected {target} {material}, got {hit}')
    return ray[:ray.index(hit)+1]


def verify(ten, fumarole, sealed, rays, slag, catalog, mod):
    for p,h in ((ten,TEN),(fumarole,FUMAROLE),(sealed,SEALED),(rays,LIVE_RAYS),
                (slag,SLAG),(catalog,CAT),(mod,MOD)):
        pin(p,h)
    with ZipFile(ten) as t,ZipFile(fumarole) as f,ZipFile(sealed) as b,ZipFile(slag) as s:
        dry=t.read(REGION);old=b.read('ORIGINS-Private-Rehearsal/'+REGION)
        later=t.read(SLAG_FILE)
        crown=t.read('region/r.0.4.mca')
        if (sha256(dry).hexdigest()!=NATIVE or dry!=f.read(REGION) or sha256(old).hexdigest()!=PREVIOUS
                or sha256(later).hexdigest()!=SLAG_REGION or later!=s.read(SLAG_FILE)):
            raise ValueError('Exact native Kilnward/Slagveil baseline differs')
        field=json.loads(f.read('Kilnward-Fumarole-Proof.json'))
        sight=json.loads(s.read('Slagveil-Ravine-Proof.json'))
        graph,_=exact_graph(t,json.loads(t.read('geometry-receipt.json'))['regions'],(-2140,210,490,2580),set())
    blocks, prior=read_region(dry,-3,4),read_region(old,-3,4)
    slag_blocks, boss_blocks=read_region(later,-2,4),read_region(crown,0,4)
    if field['runtimeChanged'] or field['removedOrReplaced']!=0 or any(blocks.get(p)!=m for p,m in prior.items()):
        raise ValueError('Initial campaign or approved dry Fumarole columns changed')
    result=json.loads(rays.read_text())
    native_walk=result['checks']['privateThreeExpansions']['kilnward']
    if not result['passes'] or not result['cleanStop'] or set(native_walk['rays'])!={
            'fractured basalt plug','ochre dry vent lip','cooled basalt levee'}:
        raise ValueError('Expected previous genuine three first-hit witnesses')
    def cursor(feet,aim):
        # Mineflayer lookAt aimed from standing eye height 1.62. Its
        # blockAtCursor read from entity.height=1.8 along that same vector.
        x,y,z=(Fraction(str(v)) for v in feet)
        a,b,c=(Fraction(str(v)) for v in aim)
        return (x,y+Fraction(18,10),z),(a,b+Fraction(18,100),c)
    fumes={name:first_hit(blocks,*cursor(row['feet'],row['aim']),row['target'],row['material'])
           for name,row in native_walk['rays'].items() if row['firstHit'] and row['lookAwayRejected']}
    slag_rays={name:first_hit(slag_blocks,tuple(Fraction(str(v)) for v in witness['eye']),
                              centered(witness['target']),witness['firstHit'],witness['material'])
               for name,witness in sight['sightlines'].items()}
    crown_rays={k:first_hit(boss_blocks,eye(seat),centered(target),target,m)
                for k,(seat,_,target,m) in CROWN_SOLVER.items() if target}
    if len(fumes)!=3 or len(slag_rays)!=2 or len(crown_rays)!=2:
        raise ValueError('Missing protected original solver ray')
    root=next(row for row in json.loads(catalog.read_text())['registry'] if row['id']=='F075')
    with ZipFile(mod) as j: mon=json.loads(j.read('data/cobblemon/species/generation2/houndour.json'))
    if (root['species']!='Houndour' or root['class']!='Hunter' or 'Moltres' not in root['realms']
            or mon['name']!='Houndour' or not mon['implemented'] or
            (mon['primaryType'],mon['secondaryType'])!=('dark','fire')
            or any(mon['hitbox'][k]*mon['baseScale']>2 for k in ('height','width'))):
        raise ValueError('Exact native types/hitbox or canonical Stage I roster slot differs')
    paths=[[tuple(p) for p in line] for line in field['paths']]
    paved={p[::2] for t in paths for p in t}
    oldcols={(x,z) for x,y,z in prior}
    work={(x,z) for (x,y,z),m in blocks.items() if m.endswith('_ore') or m in
          {'copper_block','iron_block','stone_bricks','dark_oak_planks','spruce_planks'}}
    copper={p[::2] for _,h,f,_ in COPPER for p in (h,f)}
    def margin(pts,other):
        return min(max(abs(x-a),abs(z-c)) for x,y,z in pts for a,c in other)
    def floor(p):
        x,y,z=p; m=blocks.get((x,y-1,z))
        if m not in DRY or any((x,y+k,z) in blocks for k in range(3)):
            raise ValueError(f'Unsafe old rim footprint {p}')
        return m
    def flatten(data):
        return {p[::2] for rays in data.values() for p in rays}
    x,y,z=BED
    tiles=[(a,y,c) for a in range(x-1,x+2) for c in range(z-1,z+2)]
    margins=dict(originalRoad=margin(tiles,oldcols|paved),fumaroleSolverRays=margin((*COURSE,*tiles),flatten(fumes)),
                 slagveilSolverRays=margin((*COURSE,*tiles),flatten(slag_rays)),
                 crownSolverRays=margin((*COURSE,*tiles),flatten(crown_rays)),
                 existingGeodude=margin((*COURSE,*tiles),{p[::2] for p in (*GEODUDE_RETREAT,GEODUDE_BED)}),
                 workingCopper=margin((*COURSE,*tiles),copper),otherPhysicalMaterials=margin((*COURSE,*tiles),work))
    if COURSE[-1] not in paths[3] or COURSE[-1][1]-y!=3 or len(COURSE[COURSE.index(STAND):])!=16:
        raise ValueError('Not the exact separate upper rim contact')
    for i,p in enumerate(COURSE):
        floor(p)
        if i<len(COURSE)-1 and p[::2] in paved|oldcols|work:
            raise ValueError('Retreat would cross an existing work/road reservation')
        if i and (sum(abs(p[k]-COURSE[i-1][k]) for k in (0,2))!=1 or abs(p[1]-COURSE[i-1][1])>1):
            raise ValueError('Unsafe retreat grade')
    eye_distance,ray=sense(STAND,BED)
    if (any(floor(p)!='basalt' for p in tiles) or any(p in blocks for p in ray) or
            not 5<eye_distance<8 or dist(STAND,BED)<5 or margins['originalRoad']<5
            or min(m for k,m in margins.items() if k!='originalRoad')<8):
        raise ValueError(f'Footprint intersects protected activity or changes climate-facing substrate: {margins}')
    want={BLACKGLASS,STAND,GEODUDE_STAND,ASHEN}
    costs=distances(graph,HOME,want)
    if want-costs.keys() or not costs[BLACKGLASS]<costs[STAND]==4387<costs[GEODUDE_STAND]<costs[ASHEN]:
        raise ValueError('Native late-route order changed')
    return dict(site='Kilnward Rim Lee',species='Houndour',family='F075',stageII=root['approval'],
        stageIIRole=root['class'],registryType=['dark','fire'],level=7,profileMin=7,
        region=NATIVE,terrain=TEN,bed=BED,stand=STAND,pins=[(*p,floor(p)) for p in (STAND,*tiles)],
        withdraw=COURSE[COURSE.index(STAND):],bedExit=COURSE,eyeRayVoxels=ray,eyeDistance=round(eye_distance,3),
        minProtectedDistances=margins,otherProofs=dict(kilnwardNativeSolver=LIVE_RAYS,slagveil=SLAG),
        dryHomeEdges=costs[STAND],existingLateRoute=dict(blackglass=costs[BLACKGLASS],
            slagveilGeodude=costs[GEODUDE_STAND],ashenCrown=costs[ASHEN]),defaultOff=True,
        runtimeTested=False,naturalGeneration=False,aggressionEnabled=False,bossApproval=False)


def build(proof,stock=False):
    pack=render(proof,stand=STAND,bed=BED,species='houndour',namespace=NS,prefix='owkrh',
                 name='Kilnward Rim Lee',realm=3,stock=stock,level=7,extra_floor=DRY)
    key=f'data/{NS}/function/eligible.mcfunction'
    pack[key]=("execute unless score @s owzp_lv matches 7..10 run return 0\n"
               "execute unless entity @s[scores={owze_id=1..}] run return 0\n"+pack[key])
    return pack


def main():
    p=ArgumentParser(description=__doc__)
    for name in ('ten','fumarole','sealed','rays','slag','catalog','mod','output'):
        p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--private-proposal-only',action='store_true',required=True)
    a=p.parse_args()
    if a.output.exists():
        p.error('Require a distinct new private output location')
    proof=verify(a.ten,a.fumarole,a.sealed,a.rays,a.slag,a.catalog,a.mod)
    a.output.mkdir()
    export(build(proof),a.output/'Kilnward-Rim-Lee-OFF.zip')
    export(build(proof,stock=True),a.output/'Kilnward-Rim-Lee-DO-NOT-INSTALL.zip')
    (a.output/'Kilnward-Rim-Lee-Coverage.json').write_text(json.dumps(proof,indent=2)+'\n')


if __name__=='__main__':
    main()
