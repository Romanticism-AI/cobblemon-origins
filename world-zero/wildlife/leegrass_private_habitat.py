"""A separate, OFF-only early Zapdos Pidgey proposal, tied to Leegrass native dry terrain."""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile

from gustbreak_private_habitats import CAT, pin, read_region
from rushwater_private_pilot import render
from wildlife_bridge import export

REGION='region/r.1.0.mca'
ARCHIVE='1223536f3ff033cbe6f3b4cd509b615680cd8ab7242bc5a68aa87c132e668a38'
REGION_SHA='6f06b0b85a416151e74441c602765621a6782168db459ad493959773c0efc9a9'
OLD='55cde72ff9a4a9d480fd7d4d1a4bdd2f8e5e4c9927d302414ca00d41d8329453'
SOURCE='bc8a1b4439dc84ca9daab6dcf3a13f16051bb0f229bb8252a8b7dfeb9c5cfb68'
NS='origins_leegrass_pilot'
BED=(755,72,405)
STAND=(761,71,405)
RETREAT=tuple(zip(range(755,769),(72,72,72,71,71,71,71,72,72,72,72,72,72,72),[405]*14,strict=True))
DRY={'moss_block','tuff','polished_tuff','andesite','basalt','smooth_basalt','clay','blackstone','polished_andesite'}


def verify(archive,old,catalog):
    pin(archive.read_bytes(),ARCHIVE);pin(old.read_bytes(),OLD)
    cat=catalog.read_bytes();pin(cat,CAT)
    row=next(r for r in json.loads(cat)['registry'] if r['id']=='F004')
    if row['species']!='Pidgey' or 'Zapdos' not in row['realms'] or row['approval']!='user_approved':
        raise ValueError('Expected exact Stage I Pidgey roster entry')
    with ZipFile(archive) as z, ZipFile(old) as o:
        raw,original=z.read(REGION),o.read('ORIGINS-Private-Rehearsal/'+REGION)
        pin(raw,REGION_SHA);pin(original,SOURCE)
        proof=json.loads(z.read('Leegrass-Common-Proof.json'))
    if (proof['replacesRushwater'] is not False or proof['hasSpawnResourceOrWorldPayout'] is not False
            or proof['originalColumnsChanged']!=0 or proof['oldGateReachFromHome']!=[148,203]):
        raise ValueError('Invalid additive Leegrass geometry')
    blocks,prior=read_region(raw,1,0),read_region(original,1,0)
    if any(blocks.get(k)!=m for k,m in prior.items()):raise ValueError('Older terrain changed')
    old_columns={(x,z) for x,_,z in prior}
    terrain_resource={(x,z) for (x,_,z),m in blocks.items() if m.endswith('_ore') or m=='copper_block'}
    routes=[list(map(tuple,r)) for r in proof['trialRoutes']]
    through={(x,z) for r in routes for x,_,z in r}
    def support(p):
        x,y,z=p
        floor=blocks.get((x,y-1,z))
        if floor not in DRY or any((x,y+i,z) in blocks for i in range(3)):
            raise ValueError(f'Not an exact dry route: {p}')
        return floor
    if support(BED)!='moss_block' or RETREAT[0]!=BED or STAND not in RETREAT:
        raise ValueError('Disagrees with meadow observation layout')
    bed=[(x,BED[1],z) for x in range(BED[0]-1,BED[0]+2) for z in range(BED[2]-1,BED[2]+2)]
    pins=[(*p,support(p)) for p in (STAND,*bed)]
    for i,p in enumerate(RETREAT):
        support(p)
        x,y,z=p
        if (x,z) in old_columns|terrain_resource or (i<len(RETREAT)-1 and (x,z) in through):
            raise ValueError('Proposed habitat retreat overlaps older traffic or resource')
        if i and (abs(y-RETREAT[i-1][1])>1 or abs(x-RETREAT[i-1][0])+abs(z-RETREAT[i-1][2])!=1):
            raise ValueError('Inaccessible retreat grade')
    choices=[(148+21+r.index(RETREAT[-1]),r.index(RETREAT[-1])) for r in routes[2:] if RETREAT[-1] in r]
    if not choices:raise ValueError('Retreat misses the surveyed Stormlee-side route')
    home,_=min(choices)
    excluded=old_columns|terrain_resource|through
    margin=min(max(abs(x-a),abs(z-b)) for x,_,z in bed for a,b in excluded)
    stand_margin=min(max(abs(STAND[0]-a),abs(STAND[2]-b)) for a,b in excluded)
    if margin<5 or stand_margin<4:
        raise ValueError('Existing road or resource exclusion margin is insufficient')
    return dict(region_sha256=REGION_SHA,archive_sha256=ARCHIVE,catalog_sha256=CAT,root='Pidgey',
                family='F004',level=2,pins=pins,retreat=RETREAT,retreat_steps=len(RETREAT)-1,
                stormlee_to_observation_witness_steps=home+len(RETREAT)-1-RETREAT.index(STAND),
                bed_buffer=margin,observation_buffer=stand_margin,rushwater_replaced=False,
                natural_spawn_or_behavior_approved=False)


def build(proof,stock=False):
    return render(proof,stand=STAND,bed=BED,species='pidgey',namespace=NS,prefix='owlg',
                  name='Leegrass Common',realm=2,stock=stock,level=2,
                  extra_floor=DRY)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('archive','old','catalog','out'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--parser-fixture',type=Path)
    p.add_argument('--private-proposal-only',action='store_true',required=True)
    a=p.parse_args()
    if a.out.exists() or (a.parser_fixture and (a.parser_fixture==a.out or a.parser_fixture.exists()
                                               or not a.parser_fixture.name.endswith('DO-NOT-INSTALL.zip'))):
        p.error('Only new separate output paths')
    proof=verify(a.archive,a.old,a.catalog)
    export(build(proof),a.out)
    if a.parser_fixture:export(build(proof,stock=True),a.parser_fixture)


if __name__=='__main__':main()
