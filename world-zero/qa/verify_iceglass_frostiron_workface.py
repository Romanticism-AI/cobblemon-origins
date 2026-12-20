"""Offline approach, retreat and campaign test on the exact Frostiron bank."""
from argparse import ArgumentParser
from gzip import decompress
from pathlib import Path
from zipfile import ZipFile
import json

from compare_landscape_routes import CENTRAL,OFF,distances,load_bits,ADJ
from iceglass_moraine_sill import LATE,SOURCE,ROWS,REG,author as first_author,chunk_key,local,records,top
from iceglass_west_fan import author as fan_author,dimensions as fan_dims
from iceglass_frostiron_workface import PARENT,MASK,WORK_XZ,LOOK_XZ,HOST,author,dims,first_hit,h,need
from sparse_world import parse_masks
from verify_iceglass_moraine_sill import ROUTES,EXPECTED_ART,substrate,masks_for_cells
from verify_iceglass_west_fan import LazyFeet

EXACT='b24e016d37e6d3836f200a092e0f5d2453464c45a4ba98ed507d6542d9acdeb8'
RETREAT=(-1675,85,-1966)


def run(geometry,paired,source,late,prior,mask_path):
    pinned=((geometry,EXACT),(paired,PARENT),(source,SOURCE),(late,LATE),(prior,ROUTES),(mask_path,MASK))
    need(all(h(path.read_bytes())==pin for path,pin in pinned),'wrong exact workface geometry or terrain/route input')
    mask=parse_masks(json.loads(decompress(mask_path.read_bytes())))['articuno']
    rows=json.loads(prior.read_bytes())['candidateWaypoints'];need(len(rows)==21,'prior signed route count drift')
    ice=next(tuple(w['feet']) for w in rows if w['name']=='Iceglass Relay')
    with ZipFile(geometry) as a,ZipFile(paired) as b,ZipFile(source) as c,ZipFile(late) as d:
        regions=json.loads(a.read('geometry-receipt.json'))['regions']
        need(len(regions)==55 and [n for n in sorted(regions) if a.read(n)!=b.read(n)]==[REG],'changed a region outside Articuno west bank')
        native=records(a.read(REG));oldpair=records(b.read(REG));detached=records(c.read(REG));older=records(d.read(REG))
        projected,heights,_=author(local(oldpair,dims()),mask)
        actual=local(native,dims())
        need(actual==local(oldpair,dims())|projected,'native authored workface differs')
        ft=lambda p:(p[0],heights[p]+1,p[1])
        w,l=ft(WORK_XZ),ft(LOOK_XZ)
        need(first_hit(actual,w,HOST)==HOST and first_hit(actual,l,HOST)==HOST,'exact stone face not visible')
        localm=masks_for_cells(actual);localf=LazyFeet(localm)
        out,_=distances(localm,localf,w,{l,RETREAT})
        in_,_=distances(localm,localf,RETREAT,{l,w})
        fc={(x//16,z//16) for x,lo,_,hi,_,_ in ROWS for z in range(lo,hi+1)}
        auth=lambda x,z:chunk_key(x//16,z//16) in older
        first,_,earlier=first_author(top(local(detached,fc)),auth)
        fan,_,later=fan_author(top(local(detached,fan_dims())),auth)
        covered={}
        substrate(covered,c,d)
        need(len(covered)==EXPECTED_ART,'wrong detached bank count')
        del actual,native,oldpair,detached,older,localm,localf
    blocks=load_bits(late,LATE)
    need(all((x+dx,z+dz) not in blocks for x,z in covered for dx,dz in ((0,0),*ADJ)),
         'source detached substrate touched inherited campaign')
    bands={y:16383<<(y+OFF-13) for y in set(covered.values())}
    for p,y in covered.items():blocks[p]=bands[y]
    del covered
    entry=earlier[2][1];west=later[2][1]
    more=masks_for_cells(projected|first|fan)
    need(not more.keys()&blocks.keys(),'additive concerns touch existing column in campaign graph')
    blocks.update(more)
    legal=LazyFeet(blocks)
    from_ice,_=distances(blocks,legal,ice,{entry,west,w})
    from_west,_=distances(blocks,legal,west,{l,w})
    return_west,_=distances(blocks,legal,w,{west})
    need((from_ice[entry],from_ice[west])==(291,257),'a protected tie route changed')
    na,_=distances(blocks,legal,CENTRAL,{tuple(r['feet']) for r in rows})
    delta=[]
    for home in (r for r in rows if r['category']=='sanctuary'):
        group=[r for r in rows if r['realm']==home['realm']]
        reach,_=distances(blocks,legal,tuple(home['feet']),{tuple(r['feet']) for r in group})
        for r in group:
            p=tuple(r['feet'])
            if (reach[p],na[p])!=(r['steps_from_sanctuary'],r['steps_from_archive']):delta.append(r['name'])
    need(not delta,'workface affects inherited campaign routes')
    return {'archive':EXACT,'firstLandingFromIceglassEdges':from_ice[entry],'westLandingFromIceglassEdges':from_ice[west],
            'workFaceFromIceglassEdges':from_ice[w],'westToFirstLookEdges':from_west[l],'westToWorkEdges':from_west[w],
            'workToWestReturnEdges':return_west[west],'inlandRetreat':RETREAT,'workToInlandRetreatEdges':out[RETREAT],
            'inlandToWorkEdges':in_[w],'lookToWorkEdges':out[l],'campaignWaypoints':len(rows),'changedSignedWaypoints':delta,
            'feetGraphOnly':True,'verifiedClientUse':False,'runtimeVerified':False}


if __name__=='__main__':
    q=ArgumentParser(description=__doc__)
    for n in ('geometry','paired','source','late','prior','mask-path'):q.add_argument('--'+n,type=Path,required=True)
    print(json.dumps(run(**vars(q.parse_args())),indent=2))
