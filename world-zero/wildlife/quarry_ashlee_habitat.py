"""One exact OFF Moltres level-five placement on a sheltered Quarry Drifts ash bench."""
from argparse import ArgumentParser
from hashlib import sha256
from math import dist
import json
from pathlib import Path
from zipfile import ZipFile

from gustbreak_private_habitats import read_region
from outwash_starter_habitats import MOD, sense
from rushwater_private_pilot import render
from slagveil_private_habitat import CAT, TEN, pin
from ten_field_coverage import distances, exact_graph
from wildlife_bridge import export
from blackglass_copper_hosts import NODES as COPPER
from moltres.cinderline_interior import ENTRY as CI_ENTRY, RETURN as CI_RETURN
from moltres.blackglass_interior import ENTRY as BG_ENTRY, RETURN as BG_RETURN

REGION = 'region/r.-4.3.mca'
REGION_SHA = '1b568053526662505105c16072d03e0ae91d7f067c196aed263bab3a6c4e962f'
QUARRY = '4995c6568b198049ee5f2a5fcdc0aab8a75cb41b9c850f383fb317edaa96dae8'
FIREDRAIN = 'aee591d3af1fbc6ddc6c796d73149fadbc5c61416cdb02c4f42783a2278a37d2'
FIREDRAIN_REGION = 'region/r.-2.1.mca'
FIREDRAIN_BEFORE = '7e961589b186d4d9999cd3df71fbccd8b188f32734f0524e8145a79e438bb44f'
FIREDRAIN_AFTER = 'ed0f9accf7e93b0a00bc5c232672425f2a04d3303aa02f8b887dfef64186d240'
HOME = (-896,104,673)
CINDERLINE = (-1755,96,1249)
BLACKGLASS = (-1208,101,2053)
NS = 'origins_quarry_ash_lee'
DRY = {'tuff','terracotta','yellow_terracotta','andesite','polished_tuff','basalt','blackstone'}
COURSE = tuple(zip(range(-1651,-1638),(86,86,87,88,89,89,90,91,92,93,93,93,93),
                   [1886]*13,strict=True))
BED, STAND = COURSE[0], COURSE[5]


def verify(ten, quarry, firedrain, catalog, mod):
    for p,h in ((ten,TEN),(quarry,QUARRY),(firedrain,FIREDRAIN),(catalog,CAT),(mod,MOD)):
        pin(p,h)
    source=json.loads(quarry.read_text())
    if (source['independent_walk']['shortest_four_neighbour_steps']!=2052
            or source['independent_return']['shortest_four_neighbour_steps']!=2052):
        raise ValueError('Signed Quarry Drifts transit differs')
    signed={k:[tuple(p) for p in source[k]] for k in ('main_route','bench_route','lookout_route')}
    with ZipFile(ten) as z,ZipFile(firedrain) as f:
        raw=z.read(REGION)
        fd_old=z.read(FIREDRAIN_REGION)
        fd_new=f.read(FIREDRAIN_REGION)
        proof=json.loads(f.read('Firedrain-Saddle-Proof.json'))
        if (sha256(raw).hexdigest()!=REGION_SHA or sha256(fd_old).hexdigest()!=FIREDRAIN_BEFORE
                or sha256(fd_new).hexdigest()!=FIREDRAIN_AFTER or proof['source']!=TEN
                or proof['region']!=FIREDRAIN_REGION or proof['oldOccupiedColumnsChanged']!=0
                or proof['worldRuntimeOrNodesAdded']):
            raise ValueError('Quarry or independent Firedrain native route source differs')
        graph,_=exact_graph(z,json.loads(z.read('geometry-receipt.json'))['regions'],(-2140,210,490,2580),set())
    dry=read_region(raw,-4,3)
    old, added=read_region(fd_old,-2,1),read_region(fd_new,-2,1)
    if any(added.get(p)!=m for p,m in old.items()):
        raise ValueError('Pending Firedrain no longer additive')
    fd_footprint={(x,z) for x,y,z in added}-{(x,z) for x,y,z in old}
    if (len(fd_footprint)!=2861 or
         (min(x for x,z in fd_footprint),max(x for x,z in fd_footprint),
          min(z for x,z in fd_footprint),max(z for x,z in fd_footprint))!=(-989,-917,525,589)):
        raise ValueError('Pending Firedrain exact occupied footprint differs')
    row=next(v for v in json.loads(catalog.read_text())['registry'] if v['id']=='F067')
    with ZipFile(mod) as j:
        mon=json.loads(j.read('data/cobblemon/species/generation2/cyndaquil.json'))
    if (row['species']!='Cyndaquil' or row['class']!='Rogue' or 'Moltres' not in row['realms']
            or mon['name']!='Cyndaquil' or not mon['implemented'] or mon['primaryType']!='fire'
            or any(mon['hitbox'][a]*mon['baseScale']>2 for a in ('width','height'))):
        raise ValueError('Expected Moltres Stage I F067 and exact native Fire root/size')
    x,y,z=BED
    beds=[(a,y,c) for a in range(x-1,x+2) for c in range(z-1,z+2)]
    def foot(p):
        a,b,c=p; m=dry.get((a,b-1,c))
        if m not in DRY or any((a,b+k,c) in dry for k in range(3)):
            raise ValueError(f'No exact native dry foothold {p}')
        return m
    def margin(points,other):
        return min(max(abs(x-u),abs(z-v)) for x,y,z in points for u,v in other)
    road={p[::2] for seq in signed.values() for p in seq}
    references={tuple(p)[::2] for ref in source['reference_faces'] for p in (ref['approach_feet'],ref['block'])}
    structures={(x,z) for (x,y,z),m in dry.items() if m.endswith('_ore') or
                m in {'copper_block','iron_block','dark_oak_planks','stone_bricks','spruce_planks'}}
    copper={p[::2] for _,host,stance,_ in COPPER for p in (host,stance)}
    egress=COURSE[COURSE.index(STAND):]
    if COURSE[-1] not in signed['main_route'] or COURSE[-1][1]-y!=7 or len(egress)!=8:
        raise ValueError('Not on the actual lower ash bench retreat')
    for i,p in enumerate(COURSE):
        foot(p)
        if i<len(COURSE)-1 and p[::2] in road|structures|references:
            raise ValueError('Overlaps existing transit or physical marker')
        if i and (sum(abs(p[k]-COURSE[i-1][k]) for k in (0,2))!=1 or abs(p[1]-COURSE[i-1][1])>1):
            raise ValueError('Dry retreat not reversible')
    length,eye=sense(STAND,BED)
    protected=dict(road=margin(beds,road),firedrain=margin((*beds,*COURSE),fd_footprint),
        cinderline=margin((*beds,*COURSE),{p[::2] for p in (CINDERLINE,CI_ENTRY,CI_RETURN)}),
        blackglass=margin((*beds,*COURSE),{p[::2] for p in (BLACKGLASS,BG_ENTRY,BG_RETURN)}),
        referenceFaces=margin((*beds,*COURSE),references),
        copper=margin((*beds,*COURSE),copper),visibleStructureOrMineral=margin((*beds,*COURSE),structures))
    if (any(foot(p)!='tuff' for p in beds) or not 5.5<=length<=7.5 or any(p in dry for p in eye)
            or dist(STAND,BED)<5 or protected['road']<5 or min(v for k,v in protected.items() if k!='road')<12):
        raise ValueError(f'No exact clear warm ash bed or sufficient independent buffers: {protected}')
    wants={CINDERLINE,BLACKGLASS,STAND}
    home=distances(graph,HOME,wants)
    if (wants-home.keys() or home[CINDERLINE]!=2023 or home[BLACKGLASS]!=4040
            or not home[CINDERLINE]<home[STAND]==3319<home[BLACKGLASS]):
        raise ValueError('Dry brackets or midgame pacing changed')
    before=distances(graph,CINDERLINE,{STAND})[STAND]
    after=distances(graph,STAND,{BLACKGLASS})[BLACKGLASS]
    return dict(site='Haul Basin Ash Lee',species='Cyndaquil',family='F067',stageII=row['approval'],
        stageIIRole=row['class'],registryType='fire',nominalRegistryHitbox=mon['hitbox'],level=5,
        profileMin=4,bed=BED,stand=STAND,pins=[(*p,foot(p)) for p in (STAND,*beds)],
        dryHomeEdges=home[STAND],fromCinderlineDryEdges=before,toBlackglassDryEdges=after,
        signedTrailContact=COURSE[-1],signedTrailIndex=signed['main_route'].index(COURSE[-1]),
        withdraw=egress,bedExit=COURSE,eyeRayVoxels=eye,eyeDistance=round(length,3),
        minProtectedDistances=protected,terrain=TEN,region=REGION_SHA,declaredPendingFiredrain=FIREDRAIN,
        nominalDominantGround='tuff',signpostedHeat=False,waterOrLavaPresent=False,ownedResourceAdded=False,
        defaultOff=True,runtimeTested=False,naturalGeneration=False)


def build(proof, stock=False):
    f=render(proof,stand=STAND,bed=BED,species='cyndaquil',namespace=NS,prefix='owqa',
             name='Haul Basin Ash Lee',realm=3,stock=stock,level=5,extra_floor=DRY)
    key=f'data/{NS}/function/eligible.mcfunction'
    f[key]=("execute unless score @s owzp_lv matches 4..6 run return 0\n"
            "execute unless entity @s[scores={owze_id=1..}] run return 0\n"+f[key])
    return f


def main():
    p=ArgumentParser(description=__doc__)
    for name in ('ten','quarry','firedrain','catalog','mod','output'):
        p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--private-proposal-only',action='store_true',required=True)
    a=p.parse_args()
    if a.output.exists():
        p.error('Require new distinct private destination')
    proof=verify(a.ten,a.quarry,a.firedrain,a.catalog,a.mod)
    a.output.mkdir()
    export(build(proof),a.output/'Haul-Basin-Ash-Lee-OFF.zip')
    export(build(proof,stock=True),a.output/'Haul-Basin-Ash-Lee-DO-NOT-INSTALL.zip')
    (a.output/'Haul-Basin-Ash-Lee-Coverage.json').write_text(json.dumps(proof,indent=2)+'\n')


if __name__=='__main__':
    main()
