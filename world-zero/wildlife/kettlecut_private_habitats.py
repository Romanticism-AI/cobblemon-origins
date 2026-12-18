"""Two disjoint OFF-only Kettlecut habitats bound to exact exported dry terrain."""
from argparse import ArgumentParser
from pathlib import Path
import json
from zipfile import ZipFile

from gustbreak_private_habitats import CAT, pin, read_region
from rushwater_private_pilot import render
from wildlife_bridge import export

REGION='region/r.-4.-3.mca'
EIGHT='2c0826cc3acdbebb8b9313bec5d7fa79443935b4ee85d18fe5bbdc567747a4c2'
KETTLE='b7bf709e22f0323e7d03a7f8aed18362f05cc45f17beea6330d7e1831b60992f'
KETTLE_REGION='3b63b434bbc971efdc632f921177fb8ed46dc02b8b0cc443f3cad1e7ca90efbe'
OLD='55cde72ff9a4a9d480fd7d4d1a4bdd2f8e5e4c9927d302414ca00d41d8329453'
DRY={'snow_block','moss_block','tuff','stone','andesite','polished_andesite','calcite','clay'}
SITES={
 'spruce-lee':dict(name='Kettlecut Spruce Lee',ns='origins_kettlecut_lee',prefix='owkl',species='Hoothoot',family='F013',
     level=4,light='sheltered spruce margin',floor='andesite',stand=(-1945,114,-1407),
     route=((-1945,119,-1400),(-1945,119,-1401),(-1945,119,-1402),(-1945,118,-1403),
       (-1945,117,-1404),(-1945,116,-1405),(-1945,115,-1406),(-1945,114,-1407),
       (-1945,113,-1408),(-1944,112,-1408),(-1944,111,-1409),(-1944,111,-1410),
       (-1944,110,-1411),(-1943,109,-1411))),
 'cold-rim':dict(name='Kettlecut Cold Rim',ns='origins_kettlecut_rim',prefix='owkr',species='Bergmite',family='F008',
     level=6,light='exposed dry snow ledge',floor='snow_block',stand=(-1897,126,-1375),
     route=((-1902,128,-1375),(-1901,128,-1375),(-1900,128,-1375),(-1899,128,-1375),
       (-1898,127,-1375),(-1897,126,-1375),(-1896,126,-1375),(-1895,125,-1375),(-1894,125,-1375),(-1893,124,-1375))),
}


def verify(eight,kettle,old,catalog):
    for p,h in ((eight,EIGHT),(kettle,KETTLE),(old,OLD),(catalog,CAT)):pin(p.read_bytes(),h)
    with ZipFile(eight) as a,ZipFile(kettle) as k,ZipFile(old) as o:
        raw=a.read(REGION);pin(raw,KETTLE_REGION)
        if raw!=k.read(REGION):raise ValueError('Kettlecut differs from the eight-field release geometry')
        trail=json.loads(k.read('Kettlecut-Reach-Proof.json'))
        earlier=o.read('ORIGINS-Private-Rehearsal/'+REGION);pin(earlier,trail['sourceRegion'])
    if trail['hasMobsNodesPayoutsOrLiveFluids'] or trail['previousOccupiedColumnsChanged']!=0:
        raise ValueError('Expected a terrain-only additive field')
    blocks,prior=read_region(raw,-4,-3),read_region(earlier,-4,-3)
    if any(blocks.get(p)!=m for p,m in prior.items()):raise ValueError('Changed original occupied blocks')
    rows=json.loads(catalog.read_text())['registry']
    routes={tuple(v) for r in trail['trails'] for v in r}
    old_columns={(x,z) for x,_,z in prior}
    gauge=trail['restorationRelic']
    reserved={(x,z) for x,_,z in [gauge['dryScaleFoot'],gauge['exposedCalciteAtEye'],*gauge['drySpurFromLowerTrail']]}
    reserved|={(x,z) for (x,_,z),m in blocks.items() if m=='copper_block' or m.endswith('_ore')}
    protected=reserved|old_columns|{(x,z) for x,_,z in routes}
    spruce={(x,z) for (x,_,z),m in blocks.items() if m=='spruce_log' and (x,z) not in old_columns}
    def support(p):
        x,y,z=p
        m=blocks.get((x,y-1,z))
        if m not in DRY or any((x,y+k,z) in blocks for k in range(3)):
            raise ValueError(f'Unsafe dry Kettlecut footing {p}')
        return m
    proofs={}
    for key,s in SITES.items():
        row=next(r for r in rows if r['id']==s['family'])
        if row['species']!=s['species'] or row['approval']!='user_approved' or 'Articuno' not in row['realms']:
            raise ValueError('Exact approved Stage I / Stage II Articuno root required')
        route=s['route'];stand=s['stand'];bed=route[0];x,y,z=bed
        if support(bed)!=s['floor'] or route[-1] not in routes or stand not in route:
            raise ValueError('Ecological material/retreat mismatch')
        for i,p in enumerate(route):
            support(p)
            if i and (abs(p[1]-route[i-1][1])>1 or abs(p[0]-route[i-1][0])+abs(p[2]-route[i-1][2])!=1):
                raise ValueError('Retreat is not an ordinary reversible dry path')
            if i<len(route)-1 and (p[0],p[2]) in protected:
                raise ValueError('Retreat consumes protected route, gauge or resource')
        bed_cells=[(a,y,c) for a in range(x-1,x+2) for c in range(z-1,z+2)]
        margin=min(max(abs(a-u),abs(c-v)) for a,_,c in bed_cells for u,v in protected)
        nearest_spruce=min(max(abs(x-u),abs(z-v)) for u,v in spruce)
        rim_minimum=14 if key=='cold-rim' else 0
        if margin<4 or nearest_spruce<rim_minimum or (key=='spruce-lee' and not 2<=nearest_spruce<=9):
            raise ValueError('Site too close to reserved terrain or habitat type mismatch')
        if sum((a-b)**2 for a,b in zip(stand,bed,strict=True))<=16:
            raise ValueError('Observation overlaps player-clearance radius')
        proofs[key]=dict(archive=EIGHT,region=KETTLE_REGION,approved_registry=CAT,name=s['name'],
           family=s['family'],species=s['species'],level=s['level'],microhabitat=s['light'],
           pins=[(*p,support(p)) for p in (stand,*bed_cells)],retreat=route,
           retreat_steps=len(route)-1,minimum_bed_buffer=margin,nearest_spruce=nearest_spruce,
           ecology_enabled=False,gameplay_tested=False)
    a,b=[SITES[k]['route'][0] for k in SITES]
    if max(abs(a[0]-b[0]),abs(a[2]-b[2]))<20:raise ValueError('Independent habitats are too close')
    return proofs


def build(proof,key,stock=False):
    s=SITES[key]
    files=render(proof,stand=s['stand'],bed=s['route'][0],species=s['species'].lower(),
                 namespace=s['ns'],prefix=s['prefix'],name=s['name'],realm=1,stock=stock,
                 level=s['level'],extra_floor=DRY)
    k=f"data/{s['ns']}/function/eligible.mcfunction"
    files[k]='execute unless score @s owzp_lv matches 4..10 run return 0\n'+files[k]
    return files


def main():
    p=ArgumentParser(description=__doc__)
    for k in ('eight','kettle','old','catalog','out'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--key',choices=SITES,required=True)
    p.add_argument('--parser-fixture',type=Path)
    p.add_argument('--private-proposal-only',action='store_true',required=True)
    a=p.parse_args()
    if a.out.exists() or (a.parser_fixture and (a.parser_fixture.exists() or a.parser_fixture==a.out
                                              or not a.parser_fixture.name.endswith('DO-NOT-INSTALL.zip'))):
        p.error('Expected new private output paths')
    proof=verify(a.eight,a.kettle,a.old,a.catalog)[a.key]
    export(build(proof,a.key),a.out)
    if a.parser_fixture:export(build(proof,a.key,stock=True),a.parser_fixture)


if __name__=='__main__':main()
