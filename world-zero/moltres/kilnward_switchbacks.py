"""Dry Blackglass–Ashen Crown approach built in bounded sparse selections."""
from __future__ import annotations

import argparse
from collections import defaultdict
from hashlib import sha256
import json
from math import hypot, sin
from pathlib import Path

if __package__:
    from . import ashford_channel as ash
else:
    import ashford_channel as ash
import sparse_world as sparse

START=(-1187,111,2083)
FIRST=(-1178,122,2098)
END=(90,158,2150)
QUARRY_JOB_SHA='1e657663204620a70d798213e5d2915d8f81c2b75c3de0852dc8ac0e9f33d445'
PATH=(
    FIRST,(-1160,124,2105),(-1151,123,2133),(-1172,120,2160),(-1160,121,2186),
    (-1144,122,2215),(-1153,124,2253),(-1138,126,2286),(-1142,128,2330),
    (-1122,130,2360),(-1076,132,2368),(-1045,133,2390),(-1031,136,2419),
    (-1008,137,2442),(-979,137,2445),(-941,138,2464),(-909,139,2457),
    (-894,141,2430),(-874,141,2407),(-847,143,2394),(-812,145,2397),
    (-787,147,2374),(-783,149,2353),(-763,149,2330),(-723,150,2314),
    (-694,149,2285),(-666,151,2275),(-654,152,2306),(-628,151,2311),
    (-617,153,2336),(-596,151,2351),(-558,150,2356),(-538,149,2374),
    (-516,148,2355),(-485,147,2329),(-452,149,2302),(-429,151,2275),
    (-409,151,2245),(-386,152,2223),(-374,153,2193),(-345,155,2168),
    (-314,155,2150),(-280,156,2152),(-258,157,2165),(-232,158,2176),
    (-203,160,2162),(-180,159,2138),(-147,157,2129),(-118,158,2135),
    (-86,158,2140),(-58,159,2128),(-31,158,2117),(-10,157,2128),
    (21,157,2142),(46,158,2137),(70,158,2141),END,
)
# A windward shelf detour excludes the passable old counterline below.
VIEW_LOOP=((-874,141,2407),(-882,146,2382),(-867,151,2369),(-846,154,2364),
           (-822,151,2374),(-812,145,2397))
SUMMIT_SIGHT=((-118,158,2135),(-105,162,2116),(-95,166,2101),(-88,168,2094))
STAGES=(
    ('hoist_release',-1160,2145),('ash_rake',-1144,2215),('kiln_approach',-1142,2330),
    ('turbine_shelf',-1055,2391),('clinker_bowl',-979,2445),('basalt_saddle',-909,2457),
    ('vent_windows',-851,2388),('wind_scarp',-780,2350),('kiln_traverse',-700,2290),
    ('furnace_fold',-645,2306),('slag_ramp',-579,2354),('split_buttress',-485,2329),
    ('ash_switch',-410,2245),('kiln_neck',-350,2182),('crown_fan',-252,2167),
    ('echo_lip',-151,2128),('rim_ordinals',-68,2127),('ash_crown_gate',29,2142),
)


def load_quarry(folder,mask_sha,masks):
    files=[p for p in sorted(folder.glob('*.json')) if p.name!='quarry-drifts-proof.json']
    hashes=[(p.name,sha256(p.read_bytes()).hexdigest()) for p in files]
    if sha256(json.dumps(hashes,separators=(',',':')).encode()).hexdigest()!=QUARRY_JOB_SHA:
        raise ValueError('Expected 16 unchanged Quarry Drifts job inputs')
    snapshot={}
    for f in files:
        _,parts=sparse.parse_job(sparse.strict(sparse.bounded_read(f)),mask_sha,masks)
        for part in parts:
            for (x,y,z),m in part.cells.items():
                p=(part.cx*16+x,y,part.cz*16+z)
                if p in snapshot:raise ValueError('Source jobs overlap')
                snapshot[p]=m
    tops={}
    for x,y,z in snapshot:tops[x,z]=max(tops.get((x,z),-64),y)
    return snapshot,tops


def kiln_material(x,z,y,top,d,side):
    if y==top:
        if d<1.5:return 'polished_tuff' if x<-330 else 'andesite'
        if x<-930:return 'blackstone' if side<0 else 'basalt'
        if x<-510:return 'terracotta' if side>0 else 'tuff'
        if x<-130:return 'smooth_basalt' if side>0 else 'blackstone'
        v=sin(x*.19+z*.21)
        return 'obsidian' if v>.78 else 'basalt' if side>0 else 'tuff'
    r=(y+int(x*.058)+int(z*.037))%13
    return ('basalt','basalt','tuff','tuff','blackstone','blackstone','calcite',
            'tuff','terracotta','terracotta','basalt','basalt','blackstone')[r]


def build(old,tops):
    new_path=ash.interpolate(PATH);view=ash.interpolate(VIEW_LOOP);summit=ash.interpolate(SUMMIT_SIGHT)
    exact=ash.exposed_join(tops,START,FIRST)
    spine=exact+new_path
    centre={}
    for route in (new_path,view,summit):
        for x,y,z in route:
            p=x,z
            if p in tops or (p in centre and y!=centre[p]):raise ValueError('Conflicting prior or new route')
            centre[p]=y
    side_fields={}
    for (x,z),h in centre.items():
        # Thin saddle ledges flatten into a deliberately broad summit apron.
        width=11+3.1*sin(x*.187-z*.033)+2*sin(z*.181)
        if x>=24:width+=5
        if -459<x<-385:width-=2
        for a in range(x-20,x+21):
            for b in range(z-20,z+21):
                if (a,b) in tops:continue
                d=hypot(a-x,b-z)
                if d>width:continue
                q=d,x,z,h
                if (a,b) not in side_fields or q<side_fields[a,b]:side_fields[a,b]=q
    solid={};topography={}
    for (x,z),(d,u,v,feet) in side_fields.items():
        side=(x-u)*.47-(z-v)*.58
        if x<-940:amp=10 if side>0 else -9
        elif x<-620:amp=-10 if side>0 else 13
        elif x<-335:amp=12 if side>0 else -11
        elif x<10:amp=11 if side>0 else -8
        else:amp=5 if side>0 else -5
        relief=(amp+2.1*sin(x*.16-z*.193))*ash.ease((d-2)/10)
        if d>5 and -830<x<-675 and side<0:
            relief=round(relief/2)*2
        h=centre.get((x,z),round(feet+relief))-1
        topography[x,z]=h
        for y in range(h-6,h+1):solid[x,y,z]=kiln_material(x,z,y,h,d,side)
    # Three inert collapsed kiln faces/grates identify contour decisions. No lava,
    # powder snow, loose blocks, hot-block damage, simulated water, or live hazard.
    points=[]
    for name,p,mat in (
            ('Abandoned Cold Vent',PATH[12],'blackstone'),
            ('Ridge Survey Shelf',VIEW_LOOP[3],'calcite'),
            ('Broken Kiln Lip',PATH[37],'obsidian'),
            ('Crown View',SUMMIT_SIGHT[-1],'polished_tuff')):
        x,y,z=p
        sides=[(a,b) for a,b in ((x-1,z),(x+1,z),(x,z-1),(x,z+1))
               if (a,b) in topography and (a,b) not in centre and abs(topography[a,b]-(y-1))<=1]
        if not sides:raise ValueError(f'Missing adjacent safe landmark face: {name}')
        a,b=sides[0];h=topography[a,b]
        solid[a,h,b]=mat
        points.append({'name':name,'feet':p,'landmark_block':(a,h,b),'material':mat,'status':'physical_landmark_only'})
    # Broken ribs bordering the saddle; traffic retains native two-block headroom.
    for p in ((-1048,2392),(-846,2397),(-724,2317),(-447,2304),(-312,2146),(-91,2100),(72,2142)):
        if p in topography and p not in centre:
            h=topography[p]
            for y in range(h+1,h+4):solid[p[0],y,p[1]]='basalt' if y<=h+2 else 'blackstone'
    if {(x,z) for x,_,z in solid}&tops.keys():raise ValueError('Would overwrite a Quarry Drifts column')
    combined=old|solid
    for label,path in (('Kilnward',spine),('Windward shelf',view),('Crown view',summit)):
        ash.chain(combined,path,label)
    waypoints=[exact[-1],*(x['feet'] for x in points),VIEW_LOOP[-1]]
    fwd=ash.independent_walk(combined,START,END,waypoints)
    rev=ash.independent_walk(combined,END,START,waypoints)
    return solid,spine,view,summit,exact[-1],points,fwd,rev


def partition(solid,mask_sha,masks):
    buckets=defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
    for (x,y,z),m in solid.items():
        label,_,_=min(STAGES,key=lambda a:((x-a[1])**2+(z-a[2])**2,a[0]))
        buckets[label][x//16,z//16][x%16,z%16].append((y,m))
    out=[]
    for label,bucket in sorted(buckets.items()):
        j={'schema':sparse.JOB_SCHEMA,'private_test':True,'job_id':label,'mask_sha256':mask_sha,'chunks':[]}
        for (cx,cz),cols in sorted(bucket.items()):
            c={'realm':'moltres','cx':cx,'cz':cz,'columns':[]}
            for (x,z),items in sorted(cols.items()):
                start=end=mat=None
                for y,v in sorted(items):
                    if end is not None and (y!=end+1 or mat!=v):
                        c['columns'].append([x,z,start,end,mat]);start=None
                    if start is None:start=y;mat=v
                    end=y
                c['columns'].append([x,z,start,end,mat])
            j['chunks'].append(c)
        _,chunks=sparse.parse_job(j,mask_sha,masks)
        out.append((j,len(chunks),sum(len(c.cells) for c in chunks)))
    return out


def whole_chain(redwash,ashford,quarry_cells,new,digest,area):
    if __package__:
        from .quarry_drifts import source_ashford
    else:
        from quarry_drifts import source_ashford
    red_raw=sparse.bounded_read(redwash)
    if sha256(red_raw).hexdigest()!=ash.REDWASH_SHA:
        raise ValueError('Redwash source changed')
    _,parts=sparse.parse_job(sparse.strict(red_raw),digest,area)
    red={(c.cx*16+x,y,c.cz*16+z):m for c in parts for (x,y,z),m in c.cells.items()}
    first,_=source_ashford(ashford,digest,area)
    unique_columns=set()
    combined={}
    for section in (red,first,quarry_cells,new):
        owned={(x,z) for x,_,z in section}
        if unique_columns & owned:raise ValueError('An authored leg overwrites previous terrain')
        if any(m.removeprefix('minecraft:') not in sparse.DRY for m in section.values()):
            raise ValueError('A non-dry voxel entered the corridor chain')
        unique_columns.update(owned);combined.update(section)
    stops=[ash.END,START]
    return {'total_authored_blocks':len(combined),'total_unique_columns':len(unique_columns),'fluid_voxels':0,
            'start':ash.START,'end':END,
            'forward':ash.independent_walk(combined,ash.START,END,stops),
            'return':ash.independent_walk(combined,END,ash.START,stops)}


def run(mask,quarry,destination,ashford=None,redwash=None):
    raw=sparse.bounded_read(mask);digest=sha256(raw).hexdigest();area=sparse.parse_masks(sparse.strict(raw))
    old,top=load_quarry(quarry,digest,area)
    solid,main,view,summit,join,points,fwd,rev=build(old,top)
    jobs=partition(solid,digest,area)
    if (ashford is None)!=(redwash is None):
        raise ValueError('Whole chain needs both Ashford jobs and the exact Redwash job')
    chain=whole_chain(redwash,ashford,old,solid,digest,area) if redwash is not None else None
    destination.mkdir(parents=True,exist_ok=False)
    for j,_,_ in jobs:(destination/(j['job_id']+'.json')).write_text(json.dumps(j,separators=(',',':'))+'\n')
    report={'schema':'origins.world-zero.kilnward.v1','status':'authored_private_geometry_not_installed',
            'mask_sha256':digest,'prior_quarry_job_manifest_hash':QUARRY_JOB_SHA,
            'preserved_quarry_columns':len(top),'new_columns':len({(x,z) for x,_,z in solid}),
            'new_blocks':len(solid),'dry_voxels_only':True,'fluid_voxels':0,
            'start':START,'end':END,'exact_join_feet':join,'first_new_feet':FIRST,
            'authored_steps':len(main)-1,'windward_loop_steps':len(view)-1,'crown_view_steps':len(summit)-1,
            'forward_search':fwd,'return_search':rev,'landmarks':points,
            'jobs':[{'id':j['job_id'],'chunks':n,'blocks':b} for j,n,b in jobs],
            'main_route':main,'view_loop_route':view,'summit_view_route':summit,
            'whole_dry_chain':chain,'realms_activated':[],'server_verified':False,'client_verified':False}
    (destination/'kilnward-proof.json').write_text(json.dumps(report,separators=(',',':'))+'\n')
    return {k:v for k,v in report.items() if not k.endswith('_route')}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for o in ('mask','quarry','output-dir'):p.add_argument('--'+o,type=Path,required=True)
    p.add_argument('--ashford',type=Path)
    p.add_argument('--redwash',type=Path)
    a=p.parse_args()
    print(json.dumps(run(a.mask,a.quarry,a.output_dir,a.ashford,a.redwash),indent=2))
