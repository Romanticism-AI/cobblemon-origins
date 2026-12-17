"""Dry quarry/hoist leg on the continental Moltres mask. No placement or activation."""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from hashlib import sha256
from math import hypot, sin
from pathlib import Path

if __package__:
    from . import ashford_channel as ash
else:
    import ashford_channel as ash
import sparse_world as sparse

START=ash.END
FIRST_NEW=(-1799,85,1260)
END=(-1187,111,2083)
ASHFORD_BANDS_SHA='4de88676957892b336ee1e104ca192e9dd9a3e2650f4bdcf3ea656c696081682'
CENTER=(
    FIRST_NEW,(-1828,86,1271),(-1857,88,1301),(-1883,90,1330),(-1924,92,1345),
    (-1950,93,1370),(-1983,95,1404),(-2011,96,1429),(-2061,97,1456),
    (-2076,96,1480),(-2084,94,1510),(-2072,91,1552),(-2048,89,1583),
    (-2044,87,1610),(-2053,88,1641),(-2042,90,1664),(-2017,91,1690),
    (-2018,93,1727),(-1998,94,1752),(-1962,96,1770),(-1926,97,1792),
    (-1897,98,1807),(-1862,99,1804),(-1828,99,1817),(-1793,99,1812),
    (-1760,100,1821),(-1731,101,1835),(-1709,99,1847),(-1680,98,1837),
    (-1653,96,1858),(-1638,93,1882),(-1643,92,1911),(-1654,91,1937),
    (-1653,93,1960),(-1640,95,1984),(-1626,96,2011),(-1631,99,2043),
    (-1632,100,2074),(-1613,103,2106),(-1588,106,2116),(-1559,104,2117),
    (-1523,105,2107),(-1496,105,2116),(-1462,107,2108),(-1424,106,2096),
    (-1386,105,2104),(-1350,104,2097),(-1320,104,2082),(-1290,106,2074),
    (-1264,109,2076),(-1240,111,2088),(-1210,111,2091),END,
)
# Prospecting bench instead of the still-unbuilt continental Cinder Rim bypass.
BENCH=((-2053,88,1641),(-2074,93,1652),(-2078,97,1675),(-2051,98,1699),
       (-2031,95,1709),(-2018,93,1727))
SIGHT=((-1760,100,1821),(-1746,103,1805),(-1725,108,1796),(-1718,109,1795))
STATIONS=(
    ('cinder_gate',-1828,1271),('draw_outcrops',-1924,1345),('rake_saddle',-2011,1429),
    ('hammerfall',-2076,1500),('bench_fold',-2053,1641),('upper_winch',-2024,1710),
    ('slagstep',-1926,1792),('ledger_bench',-1793,1812),('survey_turn',-1709,1847),
    ('haul_basin',-1643,1911),('scoria_switch',-1640,2010),('cinder_cut',-1613,2106),
    ('glassy_drift',-1523,2107),('hoist_shale',-1424,2096),('gear_shelf',-1320,2082),
    ('blackglass_gate',-1210,2091),
)


def source_ashford(folder,mask_sha,masks):
    paths=[p for p in sorted(folder.glob('*.json')) if p.name!='ashford-corridor-proof.json']
    manifest=[(p.name,sha256(p.read_bytes()).hexdigest()) for p in paths]
    digest=sha256(json.dumps(manifest,separators=(',',':')).encode()).hexdigest()
    if digest!=ASHFORD_BANDS_SHA:raise ValueError('The 12 original Ashford jobs must match exactly')
    cells={}
    for p in paths:
        _,chunks=sparse.parse_job(sparse.strict(sparse.bounded_read(p)),mask_sha,masks)
        for c in chunks:
            for (x,y,z),m in c.cells.items():
                pos=c.cx*16+x,y,c.cz*16+z
                if pos in cells:raise ValueError('Previous jobs overlap')
                cells[pos]=m
    tops={}
    for x,y,z in cells:tops[x,z]=max(tops.get((x,z),-64),y)
    return cells,tops


def rock(x,z,height,top,distance,side):
    if height==top:
        if distance<1.8:return 'andesite' if z<1780 else 'polished_tuff'
        if 1560<=z<1770:return 'calcite' if side>1.5 else 'yellow_terracotta'
        if 1780<=z<1950:return 'terracotta' if side>0 else 'tuff'
        if z>=2020:return 'obsidian' if sin(x*.47-z*.29)>.77 else 'blackstone'
        return 'basalt' if side>0 else 'dark_oak_planks' if distance<3.4 and 1420<z<1445 else 'terracotta'
    if z>=1960:
        layer=(height+int(x*.087)+int(z*.024))%12
        return 'blackstone' if layer<3 else 'tuff' if layer<7 else 'basalt' if layer<=10 else 'obsidian'
    layer=(height+int(x*.024)+int(z*.064))%12
    return 'calcite' if layer<=1 else 'terracotta' if layer<=4 else 'tuff' if layer<=7 else 'basalt'


def build_terrain(old,tops):
    spine=ash.interpolate(CENTER)
    bench=ash.interpolate(BENCH);sight=ash.interpolate(SIGHT)
    join=ash.exposed_join(tops,START,FIRST_NEW)
    main=join+spine
    route={}
    for path in (spine,bench,sight):
        for x,y,z in path:
            key=x,z
            if key in tops or (key in route and route[key]!=y):raise ValueError(f'Route ownership conflict {key}')
            route[key]=y
    selected={}
    for (x,z),y in route.items():
        wide=12+4*sin(x*.071-z*.113)+2*sin(z*.2)
        if 1600<=z<1760:wide+=2
        for a in range(x-18,x+19):
            for b in range(z-18,z+19):
                if (a,b) in tops:continue
                d=hypot(a-x,b-z)
                if d>wide:continue
                k=d,x,z,y
                if (a,b) not in selected or selected[a,b]>k:selected[a,b]=k
    new={};topography={}
    for (x,z),(d,u,v,height) in selected.items():
        off=(x-u)*.41+(z-v)*.62
        grade=ash.ease((d-2)/10)
        if z<1550:rise=13 if off>0 else -6
        elif z<1780:rise=10 if off<0 else -12
        elif z<1960:rise=7 if off>0 else -9
        else:rise=11 if off>0 else -8
        # Two broad man-worked shelves rather than repeating continuous hills.
        relief=rise*grade+(2.2*sin(x*.187+z*.081))*grade
        if d>4 and 1580<=z<=1750 and off<0:
            relief=round(relief/3)*3
        top=route.get((x,z),round(height+relief))-1
        topography[x,z]=top
        for y in range(top-6,top+1):
            new[x,y,z]=rock(x,z,y,top,d,off)
    # Mark only solid, accessible field reference faces, not harvestable nodes.
    reference=[]
    for name,site,material in (
            ('Calcite Sawface',BENCH[2],'calcite'),('Evidence Ledger',SIGHT[-1],'dark_oak_planks'),
            ('Blackglass Check',CENTER[-5],'obsidian')):
        x,y,z=site
        d=[(a,b) for a,b in ((x-1,z),(x+1,z),(x,z-1),(x,z+1))
           if (a,b) not in route and (a,b) in topography and abs(y-1-topography[a,b])<=1]
        if not d:raise ValueError(f'No usable reference face: {name}')
        a,b=d[0]
        new[a,topography[a,b],b]=material
        reference.append({'name':name,'approach_feet':site,'block':(a,topography[a,b],b),
                          'material':material,'status':'surface_reference_not_harvestable'})
    # Failed tram anchors: offset from traffic and visually aimed downslope.
    for station,z0 in ((-2042,1664),(-1830,1817),(-1459,2108),(-1250,2080)):
        for x,z in ((station-4,z0+2),(station+3,z0-1)):
            if (x,z) not in topography or (x,z) in route:continue
            h=topography[x,z]
            for y in range(h+1,h+4):new[x,y,z]='blackstone' if y<h+3 else 'dark_oak_planks'
    touched={(x,z) for x,_,z in new}
    if touched & tops.keys():raise ValueError('Quarry Drifts rewrites Ashford')
    merged=old|new
    for label,walk in (('Quarry Drifts',main),('prospecting bench',bench),('ledger lookout',sight)):
        ash.chain(merged,walk,label)
    points=[join[-1],BENCH[0],BENCH[-1],SIGHT[-1],CENTER[-5]]
    forward=ash.independent_walk(merged,START,END,points)
    reverse=ash.independent_walk(merged,END,START,points)
    return new,main,bench,sight,join[-1],forward,reverse,reference


def partition(new,mask_sha,masks):
    # Same checked sparse layout as Ashford; differing immutable station IDs.
    buckets=defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
    for (x,y,z),m in new.items():
        name,_,_=min(STATIONS,key=lambda s:((x-s[1])**2+(z-s[2])**2,s[0]))
        buckets[name][x//16,z//16][x%16,z%16].append((y,m))
    result=[]
    for name,data in sorted(buckets.items()):
        job={'schema':sparse.JOB_SCHEMA,'private_test':True,'job_id':name,'mask_sha256':mask_sha,'chunks':[]}
        for (cx,cz),cols in sorted(data.items()):
            c={'realm':'moltres','cx':cx,'cz':cz,'columns':[]}
            for (x,z),rows in sorted(cols.items()):
                start=end=material=None
                for y,m in sorted(rows):
                    if end is not None and (y!=end+1 or m!=material):
                        c['columns'].append([x,z,start,end,material]);start=None
                    if start is None:start=y;material=m
                    end=y
                c['columns'].append([x,z,start,end,material])
            job['chunks'].append(c)
        _,blocks=sparse.parse_job(job,mask_sha,masks)
        result.append((job,len(blocks),sum(len(chunk.cells) for chunk in blocks)))
    return result


def run(mask,ashford,destination):
    raw=sparse.bounded_read(mask);mask_sha=sha256(raw).hexdigest()
    masks=sparse.parse_masks(sparse.strict(raw))
    old,tops=source_ashford(ashford,mask_sha,masks)
    new,main,bench,sight,join,forward,reverse,refs=build_terrain(old,tops)
    jobs=partition(new,mask_sha,masks)
    destination.mkdir(parents=True,exist_ok=False)
    for job,_,_ in jobs:(destination/(job['job_id']+'.json')).write_text(json.dumps(job,separators=(',',':'))+'\n')
    report={'schema':'origins.world-zero.quarry-drifts.v1','status':'authored_private_geometry_not_installed',
            'mask_sha256':mask_sha,'prior_ashford_job_manifest_hash':ASHFORD_BANDS_SHA,
            'protected_ashford_columns':len(tops),'new_columns':len({(x,z) for x,_,z in new}),
            'new_blocks':len(new),'start':START,'end':END,'exact_join':join,
            'authored_steps':len(main)-1,'optional_bench_steps':len(bench)-1,'lookout_spur_steps':len(sight)-1,
            'independent_walk':forward,'independent_return':reverse,'reference_faces':refs,
            'jobs':[{'id':j['job_id'],'chunks':c,'blocks':b} for j,c,b in jobs],
            'main_route':main,'bench_route':bench,'lookout_route':sight,'realms_activated':[],
            'server_verified':False,'client_verified':False}
    (destination/'quarry-drifts-proof.json').write_text(json.dumps(report,separators=(',',':'))+'\n')
    return {k:v for k,v in report.items() if not k.endswith('_route')}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for opt in ('mask','ashford','output-dir'):p.add_argument('--'+opt,type=Path,required=True)
    args=p.parse_args()
    print(json.dumps(run(args.mask,args.ashford,args.output_dir),indent=2))
