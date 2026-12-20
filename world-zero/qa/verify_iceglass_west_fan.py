"""Verify paired Articuno landing surfaces and all inherited signed routes."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json

from compare_landscape_routes import CENTRAL,OFF,ADJ,distances,feet_masks,load_bits
from iceglass_moraine_sill import LATE,SOURCE,REG,author as first_author,ROWS as FIRST_ROWS,local,top,records,chunk_key,need,h
from iceglass_west_fan import FIRST,FIRST_REGION,author as west_author,dimensions as west_chunks
from verify_iceglass_moraine_sill import ROUTES,EXPECTED_ART,substrate,masks_for_cells,flood

EXACT='5ee09b910ce76bd92a55dae98b03233ba44449297b399028980d82c8f8f611c6'


class LazyFeet:
    """Same signed support mask as feet_masks, without a second full atlas dict."""
    def __init__(self,blocks):
        self.blocks=blocks

    def get(self,key,default=0):
        m=self.blocks.get(key)
        return default if m is None else (m<<1)&~m&~(m>>1)


def verify(geometry,first,source,late,prior):
    need(all(h(p.read_bytes())==pin for p,pin in (
         (geometry,EXACT),(first,FIRST),(source,SOURCE),(late,LATE),(prior,ROUTES))),'wrong exact two-sill/late geometry or prior route receipt')
    rows=json.loads(prior.read_bytes())['candidateWaypoints'];need(len(rows)==21,'unexpected waypoint count')
    ice=next(tuple(w['feet']) for w in rows if w['name']=='Iceglass Relay')
    with ZipFile(geometry) as new,ZipFile(first) as prev,ZipFile(late) as late_stage,ZipFile(source) as subs:
        indices=json.loads(new.read('geometry-receipt.json'))['regions']
        need(len(indices)==55 and [n for n in sorted(indices) if new.read(n)!=prev.read(n)]==[REG],
             'another region was changed')
        base=records(subs.read(REG));old=records(late_stage.read(REG));p=records(prev.read(REG));n=records(new.read(REG))
        need(h(prev.read(REG))==FIRST_REGION,'wrong first sill region')
        old_at=lambda x,z:chunk_key(x//16,z//16) in old
        fc={(x//16,z//16) for x,lo,_,hi,_,_ in FIRST_ROWS for z in range(lo,hi+1)}
        wp=west_chunks()
        primary,_,first_ends=first_author(top(local(base,fc)),old_at)
        side,side_top,west_ends=west_author(top(local(p,wp)),old_at)
        need(all(p[k]==n[k] for k in (chunk_key(x,z) for x,z in fc)),
             'first sill native bytes changed')
        p_scope=local(p,wp);n_scope=local(n,wp)
        need(n_scope==p_scope|side,'West Fan touched prior voxels')
        bf=masks_for_cells(n_scope);ff=feet_masks(bf)
        west_lanes=[]
        for a,b in west_ends:
            d,_=distances(bf,ff,a,{b})
            need(d[b]==abs(a[2]-b[2]),'West Fan direct lane has a dry-foot obstruction')
            west_lanes.append(d[b])
        all_top={(x,y+1,z) for (x,z),y in side_top.items()}
        reached,_=distances(bf,ff,west_ends[2][0],all_top)
        need(len(reached)==51 and max(reached.values())==9,'an added West Fan shoulder is not ordinary foot-accessible')
        del n,p,old,base,p_scope,n_scope
        lands={}
        substrate(lands,subs,late_stage)
    need(len(lands)==EXPECTED_ART,'unexpected Articuno substrate count')
    main=first_ends[2][1];west=west_ends[2][1]
    reachable=[flood(lands,start[::2]) for start in (main,west)]
    need(reachable==[656837,211177],'verified detached components differ')
    # Reaching the same component would give equal totals from both seeds.
    # The unequal graph floods are disjoint in this undirected top graph.
    both=sum(reachable)
    blocks=load_bits(late,LATE)
    inherited_foot=LazyFeet(blocks);old_start=first_ends[2][0];west_start=west_ends[2][0]
    approaches,_=distances(blocks,inherited_foot,ice,{old_start,west_start})
    del inherited_foot
    need(all((x+dx,z+dz) not in blocks for x,z in lands for dx,dz in ((0,0),*ADJ)),
         'original Articuno substrate is not detached from old geometry')
    bands={y:16383<<(y+OFF-13) for y in set(lands.values())}
    for p,y in lands.items():blocks[p]=bands[y]
    blocks.update(masks_for_cells(primary|side))
    del lands
    # Other realm substrate stays disconnected and unchanged under the
    # previously verified exact codec-union pins.
    legal=LazyFeet(blocks)
    reach,_=distances(blocks,legal,ice,{main,west})
    central,_=distances(blocks,legal,CENTRAL,{tuple(w['feet']) for w in rows})
    diffs=[]
    for home in (w for w in rows if w['category']=='sanctuary'):
        group=[w for w in rows if w['realm']==home['realm']]
        m,_=distances(blocks,legal,tuple(home['feet']),{tuple(w['feet']) for w in group})
        for w in group:
            p=tuple(w['feet']);old=(w['steps_from_sanctuary'],w['steps_from_archive']);new=(m[p],central[p])
            if old!=new:diffs.append({'name':w['name'],'old':old,'new':new})
    need(not diffs,'the West Fan changes a signed campaign distance')
    return {'archive':EXACT,'iceglassToFirstOldLipEdges':approaches[old_start],'iceglassToFirstLandingEdges':reach[main],
            'iceglassToWestOldLipEdges':approaches[west_start],'iceglassToWestLandingEdges':reach[west],
            'westLaneEdges':west_lanes,'westAddedStancesReachable':len(reached),'westFarthestNewStanceEdges':max(reached.values()),'firstComponentColumns':reachable[0],'secondComponentColumns':reachable[1],
            'reachableArticunoSubstrateTopColumns':both,'reachableSubstrateAndNewTieStances':both+70+len(reached),'substrateTopColumnTotal':EXPECTED_ART,'remainingDetachedOrSteep':EXPECTED_ART-both,
            'auditedCampaignWaypoints':len(rows),'changedCampaignWaypoints':diffs,'topGraphOnly':True,
            'runtimeVerified':False,'visualApproval':False}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('geometry','first','source','late','prior'):p.add_argument('--'+n,type=Path,required=True)
    print(json.dumps(verify(**vars(p.parse_args())),indent=2))
