"""Offline Stage I Snorunt siting; this tool cannot export playable content."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

from gustbreak_private_habitats import CAT, read_region
from hangingwater_snom_survey import HOME, ICEGLASS, MORAINE, STAND as SNOM
from kettlecut_private_habitats import SITES as KETTLE
from outwash_starter_habitats import MOD, sense
from slagveil_private_habitat import pin
from ten_field_coverage import distances, exact_graph
from whiteout_cirque import LOOK
from whiteout_roost_l10 import ANCHOR, MAIN, ESC, CROSS
from moraine_seam import cross

TERRAIN='83bac63c1ef83307fc5d6268bb92b8e5b118d04ddede1c541717db3fc8cbe856'
SEALED='55cde72ff9a4a9d480fd7d4d1a4bdd2f8e5e4c9927d302414ca00d41d8329453'
MACRO='73e4a8d24a5c9fa36dc436452ab17731da74223123eb77191b88c009d485b764'
REGION='region/r.-3.-5.mca'
R_SHA='b35bd481838f26dc498847315592d835d0ab541e1a0a8488278bfdd1eac1eae4'
STOCK_REGION='region/r.-2.-5.mca'
G_SHA='2f24620b5fe62a8dae1258286400a71e7cfe2a145ae8c93ef495fff030cc14a8'
STOCK_SEAT=(-611,162,-2253)
COURSE=((-1061,158,-2464),(-1060,158,-2464),(-1059,158,-2464),(-1059,158,-2463),
        (-1059,157,-2462),(-1059,156,-2461),(-1058,155,-2461),(-1057,154,-2461),
        (-1056,153,-2461),(-1055,153,-2461),(-1054,152,-2461),(-1053,151,-2461),
        (-1052,150,-2461),(-1051,149,-2461),(-1050,149,-2461),(-1049,148,-2461),
        (-1048,147,-2461),(-1047,147,-2461),(-1047,147,-2460))
CONTACT,STAND,BED=COURSE[0],COURSE[12],COURSE[-1]
DRY={'snow_block','calcite','andesite','tuff','polished_tuff'}


def verify(terrain,sealed,macro,catalog,mod):
    for p,h in ((terrain,TERRAIN),(sealed,SEALED),(macro,MACRO),(catalog,CAT),(mod,MOD)):pin(p,h)
    r=json.loads(macro.read_text());track=tuple(tuple(p) for p in r['route'])
    if track[1132]!=CONTACT or track[-1]!=ANCHOR or r['exact_steps']!=1626 or r['reverse_steps']!=1626:
        raise ValueError('Wrong signed Iceglass–Whiteout route')
    with ZipFile(terrain) as z,ZipFile(sealed) as o:
        for n,h in ((REGION,R_SHA),(STOCK_REGION,G_SHA)):
            raw=z.read(n)
            if sha256(raw).hexdigest()!=h or raw!=o.read('ORIGINS-Private-Rehearsal/'+n):
                raise ValueError('Changed original corridor or sealed Whiteout stock region')
        blocks=read_region(z.read(REGION),-3,-5)
        graph,_=exact_graph(z,json.loads(z.read('geometry-receipt.json'))['regions'],(-2150,-590,-2530,-320),set())
    row=next(r for r in json.loads(catalog.read_text())['registry'] if r['id']=='F024')
    with ZipFile(mod) as j:
        stock=json.loads(j.read('data/cobblemon/species/generation3/snorunt.json'))
    if (row['species']!='Snorunt' or row['class']!='Mage' or 'Articuno' not in row['realms']
            or stock['name']!='Snorunt' or not stock['implemented'] or stock['primaryType']!='ice'
            or stock.get('secondaryType') or not stock['behaviour']['moving']['swim']['avoidsWater']
            or any(stock['hitbox'][k]*stock['baseScale']>1 for k in ('width','height'))):
        raise ValueError('Wrong original species or native habitat compatibility')

    x,y,z=BED
    pad=[(a,y,b) for a in range(x-1,x+2) for b in range(z-1,z+2)]
    def floor(p):
        a,b,c=p
        m=blocks.get((a,b-1,c))
        if m not in DRY or any((a,b+i,c) in blocks for i in range(3)):
            raise ValueError(f'Missing dry floor or headroom at {p}')
        return m
    if any(floor(p)!='calcite' for p in pad) or CONTACT[1]-BED[1]!=11:
        raise ValueError('Expected the lower recessed calcite bed')
    main={p[::2] for p in track}
    spur=set(cross(LOOK))
    guard=set(cross(MAIN))|set(cross(ESC))|set().union(*(set(cross(seq)) for seq in CROSS))|{STOCK_SEAT[::2]}
    former={MORAINE[::2],ICEGLASS[::2],SNOM[::2],*(p[::2] for s in KETTLE.values() for p in s['route'])}
    work={(a,c) for (a,_,c),m in blocks.items() if m.endswith('_ore') or m in
           {'copper_block','stone_bricks','iron_block','spruce_planks','dark_oak_planks'}}
    for idx,p in enumerate(COURSE):
        floor(p)
        a,b,c=p
        if idx:
            x0,y0,z0=COURSE[idx-1]
            if abs(a-x0)+abs(c-z0)!=1 or abs(b-y0)>1 or (a,c) in main|spur|guard|former|work:
                raise ValueError('Retreat cannot legally travel into its old contact')
    eyes,ray=sense(STAND,BED)
    if not 6<eyes<7 or any(p in blocks for p in ray):
        raise ValueError('Lower-slope eye line obstructed')
    def margin(source,reserved):
        return min((max(abs(a-x),abs(b-z)) for a,_,b in source for x,z in reserved),default=None)
    actual=dict(travelLane=margin(pad,main),oldSpur=margin((*COURSE,*pad),spur),
                guardEntryReturn=margin((*COURSE,*pad),guard),previousSurveys=margin((*COURSE,*pad),former),
                localProduction=margin((*COURSE,*pad),work))
    if actual['travelLane']<5 or min(actual['oldSpur'],actual['guardEntryReturn'],actual['previousSurveys'])<100 or (
            actual['localProduction'] is not None and actual['localProduction']<6):
        raise ValueError(f'Insufficient reserve {actual}')
    hd=distances(graph,HOME,{STAND,ICEGLASS,ANCHOR})
    di=distances(graph,ICEGLASS,{STAND})
    dw=distances(graph,STAND,{ANCHOR})
    if not hd[ICEGLASS]<hd[STAND]<hd[ANCHOR] or min(di[STAND],dw[ANCHOR])<260:
        raise ValueError('Not a measured intermediate L7–9 reserve')
    return dict(site='Whiteout Calcite Lee',bed=BED,stand=STAND,level=8,species='Snorunt',family='F024',
                stageIIRole=row['class'],stageIIApproval=row['approval'],biome='dry lower cirque calcite recess',
                terrain=TERRAIN,region=R_SHA,untouchedStockRegion=G_SHA,stockGuard='Sneasel',stockSeat=STOCK_SEAT,
                pins=[(*p,floor(p)) for p in (STAND,*pad)],signedContact=CONTACT,signedTrailIndex=1132,
                withdrawal=list(reversed(COURSE[:13])),fullBedRoute=COURSE,eyeDistance=round(eyes,3),
                eyeRayVoxels=ray,protectedDistances=actual,dryHomeEdges=hd[STAND],
                approachProfile=[dict(distanceFromContact=i,feet=p,floor=floor(p)) for i,p in enumerate(COURSE)],
                visualIdentity="Look down from the calcite shoulder toward the recessed pale shelf; return uphill to the signed high track.",
                fromIceglassDryEdges=di[STAND],toWhiteoutApproachDryEdges=dw[ANCHOR],
                whiteoutApproachDryHomeEdges=hd[ANCHOR],registered=False,spawnProvider=False,runtimeTested=False,
                bossApproval=False,aggressionEnabled=False)


def main():
    a=ArgumentParser(description=__doc__)
    for n in ('terrain','sealed','macro','catalog','mod','out'):
        a.add_argument('--'+n,type=Path,required=True)
    v=vars(a.parse_args());out=v.pop('out')
    if out.suffix!='.json':a.error('Only a JSON survey can be produced')
    result=verify(**v)
    with out.open('x') as f:json.dump(result,f,indent=2);f.write('\n')


if __name__=='__main__':main()
