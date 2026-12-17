"""Three dry capstone chambers at Ashen Crown with an independent rim return."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path

import ashford_channel as ash
import ashford_ember_scrape as terrain
import blackglass_interior as blackglass
import kilnward_switchbacks as kiln
import sparse_world as sparse

MILESTONE=kiln.END
ENTRY=(107,161,2144)
RETURN=(105,165,2160)
ROOMS=(
    ('crown_survey',(132,162,2128),10,9,6),
    ('feather_vault',(160,164,2143),12,10,8),
    ('egg_observatory',(195,161,2141),15,13,9),
)
MAIN=(ENTRY,(115,161,2144),(119,161,2136),(122,162,2132),ROOMS[0][1],
      (140,162,2133),(143,162,2137),(147,164,2140),(150,164,2142),ROOMS[1][1],
      (171,164,2142),(173,164,2142),(176,163,2140),(179,161,2140),(181,161,2142),ROOMS[2][1])
RIM=(RETURN,(111,165,2163),(120,164,2168),(132,164,2171),(146,164,2174),
     (163,164,2173),(181,163,2174),(195,163,2175))
ROOM_RETURNS=(
    (ROOMS[0][1],(132,162,2139),(130,163,2151),(132,164,2171)),
    (ROOMS[1][1],(160,164,2154),(164,164,2163),(163,164,2173)),
    (ROOMS[2][1],(195,161,2155),(193,162,2164),(195,163,2175)),
)
ANCHORS={'entry':ENTRY,'prepare':ROOMS[0][1],'test':ROOMS[1][1],'combine':ROOMS[2][1],
         'guardian':(198,161,2140),'return':RETURN}
PLINTH=(204,161,2147)
SIDES=((-1,0),(1,0),(0,-1),(0,1))


def cell_shape(i,u,v,a,b):
    if i==0:
        return abs(u)+abs(v)<=a+b-4 and (u<6 or v>-4)
    if i==1:
        # Feather-vault side chambers bend outward and retain a triangular sill.
        return (abs(u)/a)**1.44+(abs(v)/b)**1.65<=1.04 and not (-8<=u<=-6 and v>=4)
    # Broad caldera oval with a remaining east abutment, not a rectangular arena.
    return (u/a)**2+(v/b)**2<=1.02 and not (u>=12 and -1<=v<=2)


def compiled(old):
    floor={};owner={};cavities={}
    for i,(name,(x,y,z),a,b,roof) in enumerate(ROOMS):
        chamber={(x+u,z+v):y for u in range(-a,a+1) for v in range(-b,b+1) if cell_shape(i,u,v,a,b)}
        if set(chamber)&(floor.keys()|old.keys()):raise ValueError(f'Chamber {name} crosses prior geometry')
        floor.update(chamber);owner.update((p,name) for p in chamber);cavities[name]=set(chamber)
    paths=[ash.interpolate(path) for path in (MAIN,RIM,*ROOM_RETURNS)]
    mandated={}
    for line in paths:
        for x,y,z in line:
            p=x,z
            if p in old:raise ValueError(f'Placement crosses original summit rim at {p}')
            if (p in floor and floor[p]!=y) or (p in mandated and mandated[p]!=y):
                raise ValueError(f'Incompatible grade {(x,y,z)} existing {(floor.get(p),mandated.get(p))}')
            mandated[p]=y
    for p,y in mandated.items():
        if p not in floor:floor[p]=y;owner[p]='gallery'
    for line in paths:
        for x,y,z in line:
            for a,b in SIDES:
                p=(x+a,z+b)
                if p not in floor and p not in old:floor[p]=y;owner[p]='gallery'
    tops={c[0]:c[-1] for c in ROOMS}
    outdoor={p for p in floor if p[0]<=115}
    vents={(129,2124),(130,2124),(158,2138),(159,2138),(186,2146),(187,2147)}
    solids={}
    for (x,z),y in floor.items():
        group=owner[x,z]
        rh=tops.get(group,4)
        for h in range(y-7,y):
            if h==y-1:
                if group=='crown_survey':m='calcite' if (x+z)%9==0 else 'polished_andesite'
                elif group=='feather_vault':m='blackstone' if x%7==0 else 'tuff_bricks'
                elif group=='egg_observatory':
                    r=(x-195)**2+(z-2141)**2
                    m='obsidian' if 60<=r<=75 else ('smooth_basalt' if r<50 else 'blackstone')
                else:m='tuff'
            else:
                m=('basalt','blackstone','calcite','tuff','terracotta','blackstone','basalt')[(h+x//5-z//7)%7]
            solids[x,h,z]=m
        if (x,z) in outdoor:continue
        if (x,z) not in vents:
            for h in range(y+rh,y+rh+2):
                solids[x,h,z]='tuff' if group=='crown_survey' else ('blackstone' if x%5==0 else 'basalt')
        for a,b in SIDES:
            p=(x+a,z+b)
            if p in floor or p in old:continue
            for h in range(y-6,y+rh+2):
                mat='obsidian' if group=='egg_observatory' and h>=y+3 and (x+z)%4==0 else ('tuff_bricks' if h%4==0 else 'basalt')
                solids[p[0],h,p[1]]=mat
    # Low dedicated display dais exists physically but owns no live object,
    # challenge or resource claim. Keep four blocks between it and the actor.
    px,py,pz=PLINTH
    for a in range(px-1,px+2):
        for b in range(pz-1,pz+2):
            if (a,b) not in cavities['egg_observatory'] or (a,b) in mandated:
                raise ValueError('Empty dais cannot obstruct the walk or leave its chamber')
            solids[a,py,b]='polished_tuff'
    solids[px,py+1,pz]='calcite'
    if {(x,z) for x,_,z in solids}&old.keys():raise ValueError('Authored output overwrites summit rim')
    return solids,paths,cavities,floor,vents


def audit(old,top):
    geometry,paths,rooms,feet,vents=compiled(top)
    entry=ash.exposed_join(top,MILESTONE,ENTRY);back=ash.exposed_join(top,MILESTONE,RETURN)
    nearby={(x,y,z):m for (x,y,z),m in old.items() if 72<=x<=216 and 2107<=z<=2200}
    nearby.update(geometry)
    main=entry+paths[0];retreat=paths[1][::-1]+back[::-1]
    for l,n in ((main,'primary approach'),(retreat,'rim way back'),*((p,'room return link') for p in paths[2:])):
        ash.chain(nearby,l,n)
    # Closed primary cuts between chambers and at the entry leave a separate
    # south-wall corridor and all three lateral room returns usable.
    chokes={(x,z) for x,z in feet if (117<=x<=119 and z<=2145)
             or (144<=x<=146 and z<=2145) or (174<=x<=177 and z<=2148)}
    mouth=RETURN[0],RETURN[2]
    inside=set(top)|chokes
    outside={(x,z) for x,_,z in geometry}-{mouth}
    f=terrain.navigate(nearby,RETURN,MILESTONE,outside)
    r=terrain.navigate(nearby,MILESTONE,RETURN,outside)
    decisions=[]
    for name,p,a,b,h in ROOMS:
        x,y,z=p
        room=rooms[name]
        roofed=sum(any((u,feet[u,v]+k,v) in geometry for k in range(5,12)) for u,v in room)
        if (x,y+h,z) not in geometry or roofed*100<len(room)*90:
            raise ValueError('Room is not a solid roofed chamber')
        terrain.open_pad(nearby,p)
        go=terrain.navigate(nearby,p,RETURN,inside);no=terrain.navigate(nearby,RETURN,p,inside)
        decisions.append({'id':name,'feet':p,'interior_floor_cells':len(room),'roofed_columns':roofed,
                          'roof_height_above_feet':h,'retreat_steps_main_blocked':len(go)+len(f)-2,
                          'reverse_steps_main_blocked':len(no)+len(r)-2})
    if len(set(ANCHORS.values()))!=6:raise ValueError('Duplicate authoring anchors')
    for role,p in ANCHORS.items():
        ash.chain(nearby,[p],role)
        terrain.navigate(nearby,p,MILESTONE)
    terrain.open_pad(nearby,ANCHORS['guardian'])
    return geometry,decisions,main,retreat,paths[2:],[entry[-1],back[-1]],len(vents)


def run(mask,kiln_jobs,output):
    raw=sparse.bounded_read(mask);sha=sha256(raw).hexdigest();masks=sparse.parse_masks(sparse.strict(raw))
    old,top=blackglass.load_kiln(kiln_jobs,sha,masks)
    geometry,rooms,main,retreat,links,joins,vents=audit(old,top)
    job=terrain.sparse_job(geometry,sha,masks);job['job_id']='ashen_crown_l10'
    sparse.parse_job(job,sha,masks)
    output.mkdir(parents=True,exist_ok=False)
    (output/'Ashen-Crown-L10-Sparse-Job.json').write_text(json.dumps(job,separators=(',',':'))+'\n')
    proof={'schema':'origins.world-zero.ashen-crown-physical-interior.v1','status':'verified_dry_voxels_not_installed',
           'realm':'moltres','level_candidate':10,'mask_sha256':sha,'prior_kilnward_job_digest':blackglass.KILNWARD_SHA,
           'protected_kilnward_columns':len(top),'continental_milestone':MILESTONE,'entry':ENTRY,
           'separate_rim_return':RETURN,'source_road_joins':joins,'anchors':ANCHORS,
           'empty_dais':{'base_at':PLINTH,'status':'physical_scenery_no_egg_entity_or_reward'},
           'chambers':rooms,'roof_vent_cells':vents,'main_route':main,'return_route':retreat,'room_return_spurs':links,
           'blocks':len(geometry),'columns':len({(x,z) for x,_,z in geometry}),'chunks':len(job['chunks']),
           'fluids':0,'entities':0,'live_runtime':False,'client_verified':False,'realm_activated':False}
    (output/'Ashen-Crown-L10-Proof.json').write_text(json.dumps(proof,separators=(',',':'))+'\n')
    return {k:v for k,v in proof.items() if not k.endswith(('_route','_spurs'))}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for a in ('mask','kilnward','output'):p.add_argument('--'+a,type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(run(a.mask,a.kilnward,a.output),indent=2))
