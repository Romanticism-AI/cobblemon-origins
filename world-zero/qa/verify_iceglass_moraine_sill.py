"""Exact top-surface and campaign graph for the held moraine sill."""
from argparse import ArgumentParser
from collections import deque
from pathlib import Path
from zipfile import ZipFile
import json

from compare_landscape_routes import CENTRAL, OFF, ADJ, distances, feet_masks, load_bits
from compose_landscape_review import REGION,h
from galespine_lee_spall import chunk_key,payload,records
from iceglass_moraine_sill import CODEC,LATE,REG,ROWS,SOURCE,author,local,need,top
from offline_anvil import parse_chunk

ARCHIVE='b52e5629fd9c324d354edeaa5705c6afa5979099db0d0710f9ab2bc0989d1359'
ROUTES='bcb1ada8dee416c7c034ff7547e21036270772438be9a007cbe7bf3035f45d93'
RECEIPT='geometry-receipt.json'
EXPECTED_ART=875941


def masks_for_cells(voxels):
    blocks={}
    for (x,y,z),m in voxels.items():
        if m not in ('short_grass','fern'):
            p=x,z;blocks[p]=blocks.get(p,0)|(1<<(y+OFF))
    return blocks


def substrate(surface,src,late):
    manifest=json.loads(src.read('substrate-receipt.json'))['realms']['articuno']['regions']
    for name in sorted(manifest):
        rx,rz=map(int,REGION.fullmatch(name).groups())
        prior=records(late.read(name)) if name in late.namelist() else {}
        subtotal=0
        for key,packet in records(src.read(name)).items():
            if key in prior:
                need(packet==prior[key],'prior native packet drift in Articuno')
                continue
            cx,cz=32*rx+key%32,32*rz+key//32
            cells=parse_chunk(payload(packet),cx,cz)
            rows={}
            for x,y,z in cells:
                p=x,z;rows[p]=rows.get(p,0)|(1<<(y+OFF))
            for (x,z),m in rows.items():
                need(m.bit_count()==14 and m==16383<<(m.bit_length()-14),'Articuno column layer is not exactly contiguous')
                p=16*cx+x,16*cz+z
                need(p not in surface,'duplicate Articuno substrate coordinate')
                surface[p]=m.bit_length()-1-OFF
            subtotal+=len(rows)
        need(subtotal==manifest[name]['newColumns'],'Articuno region census drift')


def flood(surface,start):
    queue=deque([start]);seen={start}
    while queue:
        p=queue.popleft();x,z=p;start_height=surface[p]
        for dx,dz in ADJ:
            q=x+dx,z+dz
            if q in surface and q not in seen and abs(surface[q]-start_height)<=1:
                seen.add(q);queue.append(q)
    return len(seen)


def build(geometry,prior,codec,source,late):
    need(h(geometry.read_bytes())==ARCHIVE and h(prior.read_bytes())==ROUTES,'wrong exact sill or campaign receipt')
    need(all(h(p.read_bytes())==v for p,v in ((codec,CODEC),(source,SOURCE),(late,LATE))),'wrong exact substrate or inherited input')
    rows=json.loads(prior.read_bytes())['candidateWaypoints']
    need(len(rows)==21,'unexpected number of signed waypoints')
    ice=next(tuple(w['feet']) for w in rows if w['name']=='Iceglass Relay')
    with ZipFile(geometry) as candidate,ZipFile(codec) as union,ZipFile(source) as src,ZipFile(late) as inherited:
        member=json.loads(candidate.read(RECEIPT))['regions']
        need(len(member)==55 and [n for n in sorted(member) if candidate.read(n)!=union.read(n)]==[REG],'candidate changed another union region')
        before=records(src.read(REG));after=records(candidate.read(REG));old=records(inherited.read(REG))
        chunks={(x//16,z//16) for x,s,_,e,_,_ in ROWS for z in range(s,e+1)}
        cells=local(before,chunks)
        added,grade,ends=author(top(cells),lambda x,z:chunk_key(x//16,z//16) in old)
        came_from={p[::2] for p in added}
        need(local(after,chunks)==cells|added and len(came_from)==70,'native sill cells differ')
        masks=masks_for_cells(local(after,chunks))
        foot=feet_masks(masks)
        lands=[]
        for a,b in ends:
            d,_=distances(masks,foot,a,{b})
            need(d[b]==abs(a[2]-b[2]),'exact signed lane cannot be walked on its full native feet graph')
            lands.append(d[b])
        surfaces={}
        substrate(surfaces,src,inherited)
        need(len(surfaces)==EXPECTED_ART and not came_from&surfaces.keys(),'wrong Articuno substrate coverage')
        start=ends[2][1][::2]
        reachable=flood(surfaces,start)
        need(reachable==656837,'sill did not connect the measured largest Articuno landform')
    blocks=load_bits(late,LATE)
    old_start=ends[2][0]
    from_ice,_=distances(blocks,feet_masks(blocks),ice,{old_start})
    need(not came_from&blocks.keys(),'sill touches an old occupied column')
    need(all((x+dx,z+dz) not in blocks for x,z in surfaces for dx,dz in ((0,0),*ADJ)),
         'matched Articuno substrate is not originally detached from the inherited geometry')
    # The other two regions' substrate remains disconnected in the exact
    # codec union. All relevant connected edges are old terrain, Articuno
    # substrate and the sill. Other realm voxel packets are untouched here.
    for (x,z),y in surfaces.items():blocks[x,z]=16383<<(y+OFF-13)
    blocks.update(masks_for_cells(added))
    del surfaces,masks,foot,cells
    foot=feet_masks(blocks)
    arrival=ends[2][1]
    nd,_=distances(blocks,foot,ice,{arrival})
    prev={(w['id']): (w['steps_from_sanctuary'],w['steps_from_archive']) for w in rows}
    central,_=distances(blocks,foot,CENTRAL,{tuple(w['feet']) for w in rows})
    changes=[]
    for home in (w for w in rows if w['category']=='sanctuary'):
        cohort=[w for w in rows if w['realm']==home['realm']]
        ar,_=distances(blocks,foot,tuple(home['feet']),{tuple(w['feet']) for w in cohort})
        for w in cohort:
            pt=tuple(w['feet'])
            now=(ar[pt],central[pt])
            if now!=prev[w['id']]:changes.append({'name':w['name'],'old':prev[w['id']],'new':now})
    need(not changes,'sill changes a signed campaign route')
    return {'archive':ARCHIVE,'priorRouteProof':ROUTES,'comparedCampaignWaypoints':len(rows),'changedCampaignWaypoints':changes,
            'signedOldApproach':'Iceglass Relay stair feet from retained late-front geometry',
            'iceglassToOldLipEdges':from_ice[old_start],'iceglassToSubstrateLandingEdges':nd[arrival],
            'rowsWalkableNativeEdgeCounts':lands,'substrateTopColumns':EXPECTED_ART,
            'reachableNativeTopSurfaceColumnsFromSill':reachable,'unreachedOrSteepFromSill':EXPECTED_ART-reachable,
            'topSurfaceGraphOnly':True,'runtimeVerified':False,'visualApproval':False}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('geometry','prior','codec','source','late'):p.add_argument('--'+n,type=Path,required=True)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
