"""A large post-Blackglass dry obsidian outwash, with two exact chunk-edge joins."""
from __future__ import annotations

import argparse
from collections import defaultdict
from hashlib import sha256
import json
from math import ceil, exp, floor, hypot, sin
from pathlib import Path

import ashford_channel as ash
import ashford_ember_scrape as navigation
import blackglass_interior as blackglass
import scoria_foothills as scoria
import sparse_world as sparse

LEFT_SOURCE=(-1142,128,2330)
RIGHT_SOURCE=(-1008,137,2442)
LEFT=(-1153,116,2305)
RIGHT=(-972,127,2464)
BOWL=(-1179,125,2422)
EAST=(-1090,130,2465)
SILL=(-1236,136,2441)
DRAIN=(-1151,121,2487)
RIB=(-1080,138,2527)
POLY=((-1260,2354),(-1221,2332),(-1190,2350),(-1171,2379),(-1145,2395),(-1119,2410),
      (-1074,2423),(-1041,2447),(-1012,2468),(-979,2470),(-958,2500),(-992,2531),
      (-1029,2543),(-1080,2555),(-1135,2579),(-1194,2557),(-1235,2518),(-1264,2465),(-1272,2399))
TRACKS=(
    (LEFT,(-1163,117,2305),(-1174,117,2318),(-1182,118,2335),(-1190,119,2350),
     (-1191,122,2370),(-1185,123,2390),(-1176,125,2407),BOWL),
    (RIGHT,(-972,127,2475),(-983,129,2487),(-1004,132,2494),(-1028,132,2499),
     (-1048,133,2488),(-1061,132,2474),EAST),
    (BOWL,(-1160,124,2440),(-1137,123,2452),(-1112,127,2465),EAST),
    (BOWL,(-1198,127,2429),(-1221,133,2434),SILL),
    (BOWL,(-1178,124,2441),(-1170,122,2470),DRAIN),
    (EAST,(-1089,134,2491),(-1083,138,2520),RIB),
)
NEAR=((-1,0),(1,0),(0,-1),(0,1))
SOURCE_ROOTS=('continent','dungeons','hunts','landmarks','macro','neutral','fields')
COLORS={'tuff':'#555359','blackstone':'#232328','basalt':'#3c3d42','obsidian':'#18182a',
        'calcite':'#aaa492','clay':'#655956','smooth_basalt':'#4a3e4b',
        'polished_tuff':'#79727d','andesite':'#6b6770','copper_block':'#b16a50'}


def owned(mask,x,z):
    return bool(mask.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)))


def prior_inventory(root,realm_sha):
    """Read only source-data scopes; don't touch runtime, archives, or user worlds."""
    chunks=set();local_columns=set();entries={};trees=set()
    for folder in SOURCE_ROOTS:
        source=root/folder
        if not source.is_dir():continue
        if source.is_symlink():raise ValueError('Unreviewed source tree symlink')
        trees.add(folder)
        for candidate in sorted(source.rglob('*.json')):
            if candidate.is_symlink():raise ValueError('Unreviewed source path symlink')
            raw=sparse.bounded_read(candidate);doc=sparse.strict(raw)
            if not isinstance(doc,dict) or doc.get('schema') not in (sparse.JOB_SCHEMA,'origins.world-zero.neutral-job.v1'):
                continue
            known=doc.get('mask_sha256',doc.get('pinned_realm_mask_sha256'))
            if known!=realm_sha:raise ValueError(f'Reviewed sources disagree on mask at {candidate.name}')
            payload=sha256(raw).hexdigest()
            if payload in entries:continue
            entries[payload]=candidate.relative_to(root).as_posix()
            for c in doc['chunks']:
                cx,cz=sparse.pos(c)
                chunks.add((cx,cz))
                if -1280//16<=cx<=-950//16 and 2280//16<=cz<=2590//16:
                    for x,z,_,__,___ in c['columns']:
                        local_columns.add((cx*16+x,cz*16+z))
    if not {'macro','dungeons'}.issubset(trees) or len(chunks)<1000:
        raise ValueError('Expected full canonical source tree, not a partial fixture')
    inv=sha256(json.dumps(sorted(entries),separators=(',',':')).encode()).hexdigest()
    return chunks,local_columns,{'source_jobs':len(entries),'locked_chunks':len(chunks),'sorted_source_digest':inv}


def raw_height(x,z):
    bowl=8.5*exp(-((x+1170)**2/3100+(z-2475)**2/4500))
    west=12.5*exp(-((x+1249)**2/1100+(z-2431)**2/2800))
    south=12*exp(-((x+1081)**2/2000+(z-2527)**2/1900))
    ripple=1.2*sin(x*.092+z*.117)+1.6*sin(x*.063-z*.094)
    rut=abs((z-2420)-.39*(x+1210)-10*sin((x+1210)*.051))
    return 130+west+south-bowl+ripple-2.2*exp(-rut**2/13)


def strata(x,z,h,top,edge,lane):
    rut=abs((z-2420)-.39*(x+1210)-10*sin((x+1210)*.051))
    seam=sin(x*.118+z*.147)+sin((x-z)*.164)
    if h==top:
        if edge:return 'blackstone' if seam>-.35 else 'basalt'
        if lane<=1.6:return 'polished_tuff'
        if rut<1.7:return 'clay' if seam>.25 else 'tuff'
        if abs(z-(2520+8*sin((x+1080)*.056)))<1.6 and x>-1120:return 'calcite'
        if seam>1.25:return 'obsidian'
        return 'smooth_basalt' if seam>-.18 else 'blackstone'
    return ('basalt','blackstone','tuff','stone','basalt','andesite','blackstone')[(h+x//6-z//4)%7]


# Through-road cues are tall paired cut-stone benchmarks. The optional spur is
# visibly different: a low broken clinker weir, with no implied continuation.
BENCHMARKS={
    'Clinker Bowl': ((-1184,2418),(-1174,2418),(-1178,2414)),
    'Glassbank Basin': ((-1093,2461),(-1093,2470),(-1098,2465)),
}
WEIR=((-1156,2490,2),(-1155,2491,3),(-1154,2492,3),(-1153,2492,2),
      (-1152,2493,1),(-1150,2493,1),(-1149,2493,2),(-1148,2492,3),
      (-1147,2491,3),(-1146,2490,2))


def ray_clear(blocks,feet,target):
    start=(feet[0]+.5,feet[1]+1.62,feet[2]+.5)
    end=tuple(x+.5 for x in target)
    n=16*(1+ceil(max(abs(a-b) for a,b in zip(start,end))))
    for i in range(1,n+1):
        voxel=tuple(floor(a+(b-a)*i/n) for a,b in zip(start,end))
        if voxel==target:return True
        if voxel in blocks:return False
    raise AssertionError('Ray did not reach its exact target')


def landmark_works(blocks,feet,paths,rim):
    protected={(x+dx,z+dz) for line in paths for x,_,z in line
               for dx,dz in ((0,0),*NEAR)}
    placed=set()
    evidence={}

    def build_stack(x,z,materials):
        if (x,z) in protected or (x,z) in rim or (x,z) not in feet:
            raise ValueError(f'Landmark breaches the reserved travel corridor: {(x,z)}')
        height=feet[x,z]
        if (x,height-1,z) not in blocks:
            raise ValueError(f'Landmark lacks original support: {(x,z)}')
        out=[]
        for i,material in enumerate(materials):
            q=x,height+i,z
            if q in blocks or material not in sparse.DRY:
                raise ValueError(f'Landmark placement collides or is not stable dry stone: {q}')
            blocks[q]=material
            placed.add(q)
            out.append(q)
        return out

    for label,(left,right,sight) in BENCHMARKS.items():
        stacks=[build_stack(*p,('blackstone','polished_tuff','calcite','calcite','copper_block'))
                for p in (left,right)]
        view=(sight[0],feet[sight],sight[1])
        evidence[label]={'silhouette':'paired haulroad benchmarks','view_feet':view,
                         'visible_targets':[s[-2] for s in stacks],'added_blocks':sum(map(len,stacks))}
    stacks=[build_stack(x,z,('blackstone','obsidian','calcite')[:height]) for x,z,height in WEIR]
    evidence['Black Drain']={'silhouette':'broken settling weir with open center','view_feet':DRAIN,
                            'visible_targets':[stacks[1][-1],stacks[-2][-1]],'added_blocks':sum(map(len,stacks))}
    for label,review in evidence.items():
        if not all(ray_clear(blocks,review['view_feet'],q) for q in review['visible_targets']):
            raise ValueError(f'Missing eye-level sightline: {label}')
    if sum(r['added_blocks'] for r in evidence.values())!=len(placed):
        raise AssertionError('Duplicate landmark voxel')
    return evidence


def geometry(mask,locked,prior_cols):
    def blank(p):return (p[0]//16,p[1]//16) not in locked and owned(mask,*p)
    lanes=[ash.interpolate(r) for r in TRACKS]
    intent={}
    for route in lanes:
        for x,y,z in route:
            p=x,z
            if not blank(p):raise ValueError(f'Route crosses a locked chunk or mask boundary at {p}')
            if p in intent and intent[p]!=y:raise ValueError(f'Ridge track grades disagree at {p}')
            intent[p]=y
    footprint={(x,z) for x in range(-1272,-957) for z in range(2332,2580)
               if scoria.inside(x,z,POLY) and blank((x,z))}
    nearby={}
    for (x,z),y in intent.items():
        for u in range(x-9,x+10):
            for v in range(z-9,z+10):
                q=u,v;d=hypot(x-u,z-v)
                if not blank(q):continue
                if d<=3.8:footprint.add(q)
                if d>9:continue
                val=d,x,z,y
                if q not in nearby or val<nearby[q]:nearby[q]=val
    feet={}
    for x,z in footprint:
        p=x,z;h=raw_height(x,z)
        if p in nearby:
            d,_,_,y=nearby[p]
            h=y+(h-y)*ash.ease((d-1.65)/6.9)
        feet[p]=intent.get(p,round(h))
    raw_edge={p for p in footprint if any((p[0]+a,p[1]+b) not in footprint and (p[0]+a,p[1]+b) not in prior_cols
                                          for a,b in NEAR)}
    allowed={p for p in raw_edge if any(hypot(g[0]-p[0],g[2]-p[1])<4.5 for g in (LEFT,RIGHT))}
    rim=raw_edge-allowed
    if rim&intent.keys():raise ValueError(f'Route crosses unguarded external cut: {min(rim&intent.keys())}')
    interior=footprint-rim
    for x,z in rim:
        rel=[feet[x+a,z+b] for a,b in NEAR if (x+a,z+b) in interior]
        if rel:feet[x,z]=max([feet[x,z],*rel])+4+((x*23+z*37)%5>=3)
    blocks={}
    for (x,z),y in feet.items():
        distance=nearby.get((x,z),(99,))[0]
        for h in range(y-6,y):blocks[x,h,z]=strata(x,z,h,y-1,(x,z) in rim,distance)
    if any((x//16,z//16) in locked for x,_,z in blocks):raise ValueError('An authored chunk was reused')
    return blocks,feet,lanes,rim,allowed


def audit(old,top,mask,locked,prior_cols):
    blocks,feet,paths,rim,aprons=geometry(mask,locked,prior_cols)
    features=landmark_works(blocks,feet,paths,rim)
    left=ash.exposed_join(top,LEFT_SOURCE,LEFT)
    right=ash.exposed_join(top,RIGHT_SOURCE,RIGHT)
    for e,n in ((left[-1],LEFT),(right[-1],RIGHT)):
        if (e[0]//16,e[2]//16)==(n[0]//16,n[2]//16):
            raise ValueError('Old/new join did not cross a chunk edge')
    previous={(x,y,z):m for (x,y,z),m in old.items() if -1275<=x<=-950 and 2270<=z<=2585}
    previous.update(blocks)
    for i,line in enumerate(paths):
        ash.chain(previous,(left if i==0 else right if i==1 else [])+line,f'clinker trail {i}')
    route=navigation.navigate(blocks,LEFT,RIGHT)
    reverse=navigation.navigate(blocks,RIGHT,LEFT)
    sites={'Clinker Bowl':BOWL,'Glassbank Basin':EAST,'Folded Sill':SILL,'Black Drain':DRAIN,'Glass Rib':RIB}
    for p in sites.values():
        navigation.navigate(blocks,LEFT,p)
        navigation.navigate(blocks,p,RIGHT)
    clear_feet={(x,z):y for (x,z),y in feet.items()
                if (x,y,z) not in blocks and (x,y+1,z) not in blocks}
    reachable=scoria.flood(clear_feet,BOWL)
    if reachable&rim:raise ValueError(f'Reachable uncontrolled edge: {min(reachable&rim)}')
    if any((p[0],p[2]) not in reachable for p in (LEFT,RIGHT)):raise ValueError('Field does not reach both exterior gates')
    rows=defaultdict(list)
    for x,z in reachable:rows[z].append(x)
    lengths=[]
    for row in rows.values():
        length=1;maximum=1;xs=sorted(row)
        for a,b in zip(xs,xs[1:]):
            length=length+1 if b==a+1 else 1;maximum=max(maximum,length)
        lengths.append(maximum)
    if max(lengths)<130 or sum(x>=130 for x in lengths)<28:
        raise ValueError(f'Reachable field too narrow: max {max(lengths)}')
    if len(reachable)<.85*(len(feet)-len(rim)):raise ValueError('Most playable interior must be connected')
    return blocks,feet,paths,{'two_real_chunk_edge_contacts':[[left[-1],LEFT],[right[-1],RIGHT]],
           'outward_steps_through_new_field':len(route)-1,'reverse_steps_through_new_field':len(reverse)-1,
           'field_foot_cells':len(reachable),'width_max_contiguous':max(lengths),
           'rows_with_130_plus':sum(x>=130 for x in lengths),'unbuilt_perimeter_cells':len(rim),
           'unbuilt_perimeter_reachable':len(reachable&rim),'gate_apron_openings':len(aprons&reachable),
           'sector_waypoints':sites,'landmark_sightlines':features}


def jobs_for(cells,sha,masks):
    parts=defaultdict(dict)
    for p,m in cells.items():
        cx=p[0]//16
        band='clklee_west' if cx<=-75 else ('clklee_bowl' if cx<=-69 else 'clklee_fan')
        parts[band][p]=m
    out=[]
    for label,ops in sorted(parts.items()):
        j=navigation.sparse_job(ops,sha,masks);j['job_id']=label
        sparse.parse_job(j,sha,masks)
        out.append(j)
    return out


def vector(feet,blocks,marks):
    x0=min(x for x,z in feet)-4;z0=min(z for x,z in feet)-6
    width=max(x for x,z in feet)-x0+5;height=max(z for x,z in feet)-z0+7
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {z0} {width} {height}">',
         f'<rect x="{x0}" y="{z0}" width="{width}" height="{height}" fill="#211f28"/>']
    crests={}
    for (x,y,z),material in blocks.items():
        if y>=feet[x,z] and ((x,z) not in crests or y>crests[x,z][0]):
            crests[x,z]=(y,material)
    for (x,z),y in sorted(feet.items(),key=lambda q:(q[0][1],q[0][0])):
        shade=COLORS[crests.get((x,z),(y-1,blocks[x,y-1,z]))[1]]
        out.append(f'<rect x="{x}" y="{z}" width="1" height="1" fill="{shade}"/>')
    for name,(x,y,z) in marks.items():
        out.append(f'<circle cx="{x}" cy="{z}" r="2" fill="#dbb09a"/>')
        out.append(f'<text x="{x+3}" y="{z}" font-family="sans-serif" font-size="5" fill="#f7e7d3" stroke="#24222d" stroke-width=".6" paint-order="stroke">{name}</text>')
    out.append(f'<text x="{x0+4}" y="{z0+8}" font-family="sans-serif" font-weight="bold" font-size="6" fill="#e5d4bf">CLINKER LEE · authored block plan</text></svg>')
    return ''.join(out)+'\n'


def run(mask,kilnward,baseline,destination):
    raw=sparse.bounded_read(mask);sha=sha256(raw).hexdigest();masks=sparse.parse_masks(sparse.strict(raw))
    old,tops=blackglass.load_kiln(kilnward,sha,masks)
    occupied,prior,receipt=prior_inventory(baseline,sha)
    if not {(x//16,z//16) for x,z in tops}<=occupied:raise ValueError('Baseline lacks exact old Kilnward chunks')
    blocks,feet,paths,audit_fields=audit(old,tops,masks['moltres'],occupied,prior)
    jobs=jobs_for(blocks,sha,masks)
    destination.mkdir(parents=True,exist_ok=False)
    for j in jobs:(destination/(j['job_id']+'.json')).write_text(json.dumps(j,separators=(',',':'))+'\n')
    report={'schema':'origins.world-zero.clinker-lee.v1','status':'verified_native_source_geometry_not_installed',
            'realm':'moltres','mask_sha256':sha,'kilnward_manifest_sha256':blackglass.KILNWARD_SHA,
            'baseline_source_inventory':receipt,'strictly_disjoint_prior_chunks':True,
            'blocks':len(blocks),'columns':len(feet),'selected_new_chunks':len({(x//16,z//16) for x,z in feet}),
            'bounds_xz':(min(x for x,z in feet),min(z for x,z in feet),max(x for x,z in feet),max(z for x,z in feet)),
            'jobs':[j['job_id'] for j in jobs],'field_checks':audit_fields,'routes':paths,
            'fluids':0,'entities':0,'realm_activated':False,'server_verified':False,'client_verified':False}
    (destination/'Clinker-Lee-Proof.json').write_text(json.dumps(report,separators=(',',':'))+'\n')
    (destination/'Clinker-Lee-Block-Plan.svg').write_text(vector(feet,blocks,audit_fields['sector_waypoints']))
    return {k:v for k,v in report.items() if k!='routes'}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('mask','kilnward','baseline','output'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(run(a.mask,a.kilnward,a.baseline,a.output),indent=2))
