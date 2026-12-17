"""Cinderline Quarry, three dry L3 chambers with a separate physical retreat gallery."""
from __future__ import annotations

import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path

import ashford_channel as ash
import ashford_ember_scrape as terrain
import kilnward_switchbacks as kiln
import quarry_drifts as quarry
import sparse_world as sparse

MILESTONE=quarry.START
ENTRY=(-1784,96,1249)
RETURN=(-1788,99,1269)
CHAMBERS=(
    ('survey_cut',(-1755,96,1249),9,7,5,'tuff_bricks'),
    ('split_tram',(-1727,94,1247),10,9,6,'polished_tuff'),
    ('dead_kiln',(-1698,95,1249),12,10,7,'blackstone'),
)
OUTBOUND=(ENTRY,(-1779,96,1249),(-1770,96,1248),CHAMBERS[0][1],
          (-1745,96,1249),(-1739,94,1249),(-1738,94,1247),CHAMBERS[1][1],
          (-1717,94,1247),(-1712,95,1247),(-1710,95,1249),CHAMBERS[2][1])
RETREAT=(RETURN,(-1783,99,1270),(-1774,98,1274),(-1763,97,1273),
         (-1755,97,1273),(-1742,97,1272),(-1727,96,1273),
         (-1715,96,1274),(-1698,96,1274))
CONNECTORS=(
    (CHAMBERS[0][1],(-1755,96,1256),(-1755,97,1264),(-1755,97,1273)),
    (CHAMBERS[1][1],(-1727,94,1256),(-1727,95,1263),(-1727,96,1273)),
    (CHAMBERS[2][1],(-1698,95,1259),(-1698,96,1266),(-1698,96,1274)),
)
ID='cinderline_l3'
ANCHORS={
    'entry':ENTRY,'prepare':CHAMBERS[0][1],'test':CHAMBERS[1][1],
    'combine':CHAMBERS[2][1],'guardian':(-1695,95,1248),'return':RETURN,
}



def chamber_section(i,ch):
    name,(cx,y,cz),a,b,roof,paving=ch
    cells={}
    for x in range(cx-a,cx+a+1):
        for z in range(cz-b,cz+b+1):
            dx, dz=x-cx,z-cz
            if abs(dx)+abs(dz)>a+b-(4 if i<2 else 5):continue
            if i==0 and dx>5 and dz<-4:continue  # rough survey cut
            if i==1 and -4<=dx<=-2 and 2<=dz<=4:continue  # retained tram median
            if i==2 and dx>=8 and -1<=dz<=2:continue  # chimney stack remains solid
            cells[x,z]=y
    return cells


def fit_quarry(blocks,feet,rooms,return_lane):
    """Install fixtures without taking up any standing room or adding a column."""
    recorded={}
    def install(group,point,material,existing=None):
        x,y,z=point
        if groups.get((x,z)) is None or y<feet[x,z]+3:
            raise ValueError('Fixture crosses quarry travel clearance')
        old=blocks.get(point)
        if old!=existing:
            raise ValueError(f'Fixture would overwrite {old} at {point}')
        if (x,y+1,z) not in blocks:
            raise ValueError(f'Unsupported fixture at {point}')
        blocks[point]=material
        recorded.setdefault(group,[]).append((x,y,z,material))
    groups={p:n for n,points in rooms.items() for p in points}
    groups.update(((x,z),'return') for x,_,z in return_lane)
    # Surveyors' roof cuts have parallel white gauge lights, not tram machinery.
    for dx in (-4,0,4):
        for z in (1246,1252):
            install('survey_gauges',(-1755+dx,101,z),'sea_lantern','tuff')
    # A transverse loading gantry is suspended one voxel under the tram roof.
    for z in range(1242,1253):
        install('tram_gantry',(-1723,99,z),'sea_lantern' if z in (1243,1247,1251) else 'copper_block')
    # The two kiln exhaust flues visibly hang in the higher blackstone chamber.
    for x in (-1703,-1693):
        for y,mat in ((101,'blackstone'),(100,'blackstone'),(99,'sea_lantern')):
            install('kiln_flues',(x,y,1245),mat)
    # Low branch ceiling follows the return through all three connectors. Cyan
    # infill between lamps identifies it even when the streetward throat is shut.
    underground=[p for p in return_lane if p[0]>-1778]
    for i,(x,y,z) in enumerate(underground):
        install('return_trace',(x,y+4,z),'sea_lantern' if i%7==0 else 'cyan_terracotta','basalt')
    return recorded


def fixture_sightlines(blocks,fixtures,paths):
    def visible(from_feet,target):
        a=(from_feet[0]+.5,from_feet[1]+1.62,from_feet[2]+.5)
        b=(target[0]+.5,target[1]+.01,target[2]+.5)
        return all(tuple(int((o+(d-o)*i/64)//1) for o,d in zip(a,b)) not in blocks
                   for i in range(1,64))
    checks={}
    for ch,label in zip(CHAMBERS,('survey_gauges','tram_gantry','kiln_flues')):
        points=[p for p in fixtures[label] if p[3]=='sea_lantern']
        checks[label]=sum(visible(ch[1],p) for p in points)
        if checks[label]<2:raise ValueError(f'{label} not visible from its room')
    feet={(x,z):(x,y,z) for x,y,z in paths[1]}
    checks['return_trace']=sum(visible(feet[x,z],(x,y,z,m)) for x,y,z,m in fixtures['return_trace']
                               if m=='sea_lantern')
    if checks['return_trace']!=sum(p[3]=='sea_lantern' for p in fixtures['return_trace']):
        raise ValueError('A return beacon is obscured')
    return checks


def compiled(prior,with_fixtures=True):
    footprint={};owner={};chamber_sets={}
    for i,ch in enumerate(CHAMBERS):
        name=ch[0];cells=chamber_section(i,ch)
        if set(cells)&footprint.keys():raise ValueError('Chamber footprints overlap')
        if set(cells)&prior.keys():raise ValueError('Chamber overwrites original route')
        footprint.update(cells);owner.update((p,name) for p in cells);chamber_sets[name]=set(cells)
    # Reserve centerline heights before corridor tint, ensuring the escape hall
    # cannot accidentally become a false flat polygon across the gallery.
    spine={}
    paths=[ash.interpolate(k) for k in (OUTBOUND,RETREAT,*CONNECTORS)]
    for lane in paths:
        for x,y,z in lane:
            p=x,z
            if p in prior:raise ValueError(f'Approach must not modify prior geometry at {p}')
            if (p in spine and spine[p]!=y) or (p in footprint and footprint[p]!=y):
                raise ValueError(f'Dungeon room and gallery disagree at {p}')
            spine[p]=y
    for xz,y in spine.items():
        if xz not in footprint:footprint[xz]=y;owner[xz]='gallery'
    for lane in paths:
        for x,y,z in lane:
            # 3-wide natural hall. Existing borders remain untouched.
            for p in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
                if p not in footprint and p not in prior:
                    footprint[p]=y;owner[p]='gallery'
    for p in footprint:
        if p in prior:raise ValueError('Would rewrite prior footprint')
    palettes={c[0]:c[-1] for c in CHAMBERS};heights={c[0]:c[-2] for c in CHAMBERS}
    shafts={(-1753,1244),(-1752,1244),(-1730,1241),(-1729,1241),(-1702,1254),(-1701,1254)}
    # Entry breach and return terrace are outdoors only until their true mouths.
    sky_gates={p for p in footprint if p[0]<=-1778}
    blocks={}
    for (x,z),feet in footprint.items():
        area=owner[x,z]
        for y in range(feet-7,feet):
            if y==feet-1:
                mark=(x+2*z)%9==0
                mat='calcite' if mark and area=='survey_cut' else (palettes.get(area,'tuff'))
            else:
                layer=(y+x//3+z//5)%11
                mat=('basalt','basalt','blackstone','tuff','tuff','calcite','terracotta','tuff','blackstone','stone','basalt')[layer]
            blocks[x,y,z]=mat
        if (x,z) not in shafts and (x,z) not in sky_gates:
            y=feet+heights.get(area,4)
            blocks[x,y,z]='tuff' if area=='survey_cut' else ('blackstone' if area=='dead_kiln' else 'basalt')
            blocks[x,y+1,z]='basalt'
    # Actual enclosing dry wall shells and retained pillars in each gap. Keep
    # original columns and open-mouth geology in the outdoor approach unchanged.
    for (x,z),feet in footprint.items():
        if (x,z) in sky_gates:continue
        area=owner[x,z];rh=heights.get(area,4)
        for p in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
            if p in footprint or p in prior:continue
            for y in range(feet-5,feet+rh+2):
                # More pronounced dark kiln masonry to the east.
                mat='blackstone' if area=='dead_kiln' else ('tuff_bricks' if y>=feet and y%4==0 else 'basalt')
                blocks[p[0],y,p[1]]=mat
    if {(x,z) for x,_,z in blocks}&prior.keys():
        raise ValueError('Dungeon rewrites prior terrain')
    if with_fixtures:
        fit_quarry(blocks,footprint,chamber_sets,paths[1])
    return blocks,paths,chamber_sets,footprint,shafts


def audit(old,tops):
    blocks,paths,rooms,feet,shafts=compiled(tops,with_fixtures=False)
    fixtures=fit_quarry(blocks,feet,rooms,paths[1])
    sightlines=fixture_sightlines(blocks,fixtures,paths)
    old_entry=ash.exposed_join(tops,MILESTONE,ENTRY)
    old_return=ash.exposed_join(tops,MILESTONE,RETURN)
    # Source planes are collidable block sets; crop search to the actual site.
    all_cells={(x,y,z):m for (x,y,z),m in old.items() if -1810<=x<=-1675 and 1228<=z<=1286}
    all_cells.update(blocks)
    main=old_entry+paths[0]
    exit_path=paths[1][::-1]+old_return[::-1]
    for path,name in ((main,'main'),(exit_path,'return'),*((c,'escape spur') for c in paths[2:])):
        ash.chain(all_cells,path,name)
    normal_chokes = {(x,z) for x,z in feet if z<=1252 and (-1778<=x<=-1766 or -1743<=x<=-1740 or -1715<=x<=-1712)}
    mouth=(RETURN[0],RETURN[2])
    authentic_dungeon={ (x,z) for x,_,z in blocks }
    avoid_inside=set(tops)|normal_chokes
    avoid_outside=authentic_dungeon-{mouth}
    road_out=terrain.navigate(all_cells,RETURN,MILESTONE,avoid_outside)
    road_back=terrain.navigate(all_cells,MILESTONE,RETURN,avoid_outside)
    decision=[]
    for name,point,_,_,roof,_ in CHAMBERS:
        vault=rooms[name]
        x,y,z=point
        # Dungeons are real roofed voids; not a surface-only strip named a room.
        covered=sum(any((a,feet[a,b]+dy,b) in blocks for dy in range(4,9)) for a,b in vault)
        if covered*100 < len(vault)*90:raise ValueError('Chamber lacks a solid roof')
        if (x,y+roof,z) not in blocks:raise ValueError('Room center missing its roof')
        terrain.open_pad(all_cells,point)
        go=terrain.navigate(all_cells,point,RETURN,avoid_inside)+road_out[1:]
        back=road_back+terrain.navigate(all_cells,RETURN,point,avoid_inside)[1:]
        decision.append({'id':name,'feet':point,'interior_floor_cells':len(vault),'roofed_columns':covered,
                         'roof_height_above_feet':roof,'retreat_steps_main_chokes_blocked':len(go)-1,
                         'reverse_steps_main_chokes_blocked':len(back)-1})
    if len(set(ANCHORS.values()))!=6:raise ValueError('Proof anchors must be distinct')
    for key,p in ANCHORS.items():
        ash.chain(all_cells,[p],key)
        terrain.navigate(all_cells,p,MILESTONE)
    terrain.open_pad(all_cells,ANCHORS['guardian'])
    return blocks,decision,main,exit_path,paths[2:],[old_entry[-1],old_return[-1]],len(shafts),fixtures,sightlines


def run(mask,ashford,quarry_jobs,output):
    raw=sparse.bounded_read(mask);digest=sha256(raw).hexdigest();masks=sparse.parse_masks(sparse.strict(raw))
    old_a,top_a=quarry.source_ashford(ashford,digest,masks)
    old_q,top_q=kiln.load_quarry(quarry_jobs,digest,masks)
    if top_a.keys()&top_q.keys():raise ValueError('Existing route inputs overlap')
    blocks,rooms,main,retreat,spurs,joins,shafts,fixtures,sightlines=audit(old_a|old_q,top_a|top_q)
    job=terrain.sparse_job(blocks,digest,masks)
    job['job_id']=ID
    sparse.parse_job(job,digest,masks)
    output.mkdir(parents=True,exist_ok=False)
    (output/'Cinderline-Quarry-L3-Sparse-Job.json').write_text(json.dumps(job,separators=(',',':'))+'\n')
    proof={'schema':'origins.world-zero.cinderline-physical-interior.v1','status':'verified_dry_voxels_not_installed',
           'mask_sha256':digest,'prior_source_manifest_shas':[quarry.ASHFORD_BANDS_SHA,kiln.QUARRY_JOB_SHA],
           'realm':'moltres','level_candidate':3,'continental_milestone':MILESTONE,
           'entry':ENTRY,'independent_return_mouth':RETURN,'source_road_joins':joins,'roof_vent_cells':shafts,
           'protected_existing_columns':len(top_a)+len(top_q),'blocks':len(blocks),
           'columns':len({(x,z) for x,y,z in blocks}),'chunks':len(job['chunks']),
           'chambers':rooms,'anchors':ANCHORS,'fixtures':fixtures,'fixture_sightlines':sightlines,'main_route':main,'return_route':retreat,'room_return_spurs':spurs,
           'fluids':0,'entities':0,'live_runtime':False,'client_verified':False,'realm_activated':False}
    (output/'Cinderline-Quarry-L3-Proof.json').write_text(json.dumps(proof,separators=(',',':'))+'\n')
    return {k:v for k,v in proof.items() if k!='fixtures' and not k.endswith(('_route','_spurs'))}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for o in ('mask','ashford','quarry','output'):p.add_argument('--'+o,type=Path,required=True)
    args=p.parse_args()
    print(json.dumps(run(args.mask,args.ashford,args.quarry,args.output),indent=2))
