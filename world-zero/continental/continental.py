"""Production-intent continental geography; never generates or activates the MMO."""
import argparse
from bisect import bisect_right
import json
from math import ceil, exp, floor, hypot, sin, sqrt
from pathlib import Path
import gzip

SCALE=224
GRID=28
CHUNK=16
PACE=4.317
REALMS=('articuno','zapdos','moltres')
ORDER=('central',*REALMS)
EMPTY=None
PLAN=Path(__file__).with_name('continental_layout.json')


def bounds(conf):
    pts=[p for name in ORDER for p in conf[name]['polygon']]
    return tuple(v*SCALE for v in (min(p[0] for p in pts),min(p[1] for p in pts),max(p[0] for p in pts),max(p[1] for p in pts)))


def interval_row(poly,z):
    z=z/SCALE
    edges=[]
    for (x,y),(u,v) in zip(poly,poly[1:]+poly[:1]):
        if (y<=z<v) or (v<=z<y):
            edges.append(SCALE*(x+(u-x)*(z-y)/(v-y)))
    edges.sort()
    return [(ceil(round(a-.5,9)),ceil(round(b-.5,9))) for a,b in zip(edges[::2],edges[1::2])]


def ownership(conf):
    """Scanline cell-center mask. Shared edges yield no double ownership."""
    x0,z0,x1,z1=bounds(conf)
    rows={}
    overlap=0
    for z in range(z0,z1):
        events={}
        for i,key in enumerate(ORDER):
            for a,b in interval_row(conf[key]['polygon'],z+.5):
                events.setdefault(a,[]).append((True,i))
                events.setdefault(b,[]).append((False,i))
        active=set();last=x0;result=[]
        for x,ev in sorted(events.items()):
            if active and x>last:
                if len(active)>1:overlap+=x-last
                i=min(active)
                if result and result[-1][1]==last and result[-1][2]==i:
                    result[-1]=(result[-1][0],x,i)
                else:result.append((last,x,i))
            for doing,i in sorted(ev):
                if doing:active.add(i)
                else:active.discard(i)
            last=x
        rows[z]=result
    return rows,overlap


def realm_at(rows,x,z):
    for a,b,i in rows.get(floor(z),()):
        if a<=floor(x)<b:return ORDER[i]
    return EMPTY


def masks(rows):
    regions=[{} for _ in ORDER]
    counts=[0]*len(ORDER)
    for z,row in rows.items():
        cz,rz=divmod(z,CHUNK)
        for a,b,i in row:
            counts[i]+=b-a
            while a<b:
                cx,lo=divmod(a,CHUNK)
                run=min(CHUNK-lo,b-a)
                coord=(cx,cz)
                if coord not in regions[i]:regions[i][coord]=[0]*CHUNK
                regions[i][coord][rz]|=((1<<run)-1)<<lo
                a+=run
    def render(region):
        return [dict(cx=cx,cz=cz,rows=[f'{v:04x}' for v in bits])
                for (cx,cz),bits in sorted(region.items(),key=lambda item:item[0][::-1])]
    return dict(schema='origins.world-zero.sparse-mask.v1',chunk_size=CHUNK,
        realms={r:dict(chunks=render(regions[ORDER.index(r)])) for r in REALMS}),dict(zip(ORDER,counts))


def sample(knots,res=8):
    """Return stable coordinate and true planimetric chainage."""
    d0=0
    for (x,z),(u,v) in zip(knots,knots[1:]):
        x,z,u,v=[q*SCALE for q in (x,z,u,v)]
        ln=hypot(u-x,v-z);n=ceil(ln/res)
        for i in range(n):yield x+(u-x)*i/n,z+(v-z)*i/n,d0+ln*i/n
        d0+=ln
    (x,z)=knots[-1];yield x*SCALE,z*SCALE,d0


def line_dist(x,z,knots):
    d=1000.0
    for (a,b),(u,v) in zip(knots,knots[1:]):
        U,V=u-a,v-b
        q=max(0,min(1,((x-a)*U+(z-b)*V)/(U*U+V*V)))
        d=min(d,hypot(x-(a+q*U),z-(b+q*V)))
    return d


def natural(conf,key,x,z):
    """Terrain skeleton raster, not an exported voxel or a human playtest."""
    x,z=x/SCALE,z/SCALE
    c=conf[key]
    if key=='central':
        return 75+4*sin(x*.9+z*.55),False,'confluence'
    wet_width={'articuno':.12,'zapdos':.14,'moltres':.08}[key]
    d=line_dist(x,z,c['river'])
    h=63+sum(a*exp(-((x-p)**2+(z-q)**2)/(r*r))
             for _,(p,q),r,a in c['terrain'])
    h+=7*sin(x*1.17+z*.71)+5*sin(z*1.14-x*.44)
    h=60+max(-6,h-60)*min(1,.17+1.95*d)
    wet=d<wet_width
    material={'articuno':('fir','stone','snow'),
        'zapdos':('reed','basalt','basalt'),
        'moltres':('ash','tuff','red_talus')}[key]
    return h,wet,'water' if wet else material[0 if h<93 else (1 if h<127 else 2)]


def route(c,key,name,seq,y0,y1,weight,rows,conf,allow_center=False):
    steps=list(sample(seq));d=steps[-1][2]
    edges=[(x,z,realm_at(rows,x,z)) for x,z,_ in steps]
    outside=[p for p in edges if p[2] not in ((key,'central') if allow_center else (key,))]
    if outside:raise ValueError((key,name,'route leaves its reserve',len(outside),outside[:4]))
    topo_len=sqrt(d*d+(y1-y0)**2)
    # Explicit traversal friction beyond Sprint-free vanilla speed, no combat time modeled.
    adjusted=topo_len*weight
    wet_runs=[]
    start=None
    for i,(x,z,at) in enumerate(edges):
        wet=natural(conf,at,x,z)[1]
        if wet and start is None:start=i
        elif not wet and start is not None:
            wet_runs.append((start,i-1));start=None
    if start is not None:wet_runs.append((start,len(edges)-1))
    crossings=[]
    for i,j in wet_runs:
        a,b,m=edges[i],edges[j],edges[(i+j)//2]
        crossings.append(dict(anchor=[round(m[0]),round(m[1])],baseline_walk_s_crossing=round((steps[j][2]-steps[i][2]+8)/PACE,1),
                              wet_length_blocks=round(steps[j][2]-steps[i][2]+8),status='landform_crossing_requires_voxel_design'))
    # Do not confuse arbitrary natural-to-engineered differences with implemented cut grading.
    vertical_deviation=[]
    for x,z,s in steps:
        h,_,_=natural(conf,realm_at(rows,x,z),x,z)
        vertical_deviation.append((abs(h-(y0+(y1-y0)*s/d)),round(x),round(z)))
    return dict(id=name.lower().replace(' ','_'),name=name,status='measured_planning_corridor_not_voxels',
         vertices=[[round(v*SCALE) for v in p] for p in seq],from_feet=[round(steps[0][0]),y0,round(steps[0][1])],
         to_feet=[round(steps[-1][0]),y1,round(steps[-1][1])],track_blocks=round(d),
         modeled_walk_s=round(adjusted/PACE,1),surface_friction=weight,
         net_elevation=y1-y0,minimum_average_grade_pct=round(abs(y1-y0)/d*100,2),
         height_review=[(round(h,1),x,z) for h,x,z in sorted(vertical_deviation,reverse=True)[::25][:4]],crossings=crossings)


def analyze(conf,rows,exact_columns):
    x0,z0,x1,z1=bounds(conf)
    material_samples={k:{} for k in ORDER}
    drywalk={k:0 for k in ORDER};total={k:0 for k in ORDER}
    for z in range(z0+GRID//2,z1,GRID):
        for x in range(x0+GRID//2,x1,GRID):
            k=realm_at(rows,x,z)
            if not k:continue
            h,w,mat=natural(conf,k,x,z)
            total[k]+=1
            material_samples[k][mat]=material_samples[k].get(mat,0)+1
            dx=abs(natural(conf,k,x+GRID//2,z)[0]-natural(conf,k,x-GRID//2,z)[0])/GRID
            dz=abs(natural(conf,k,x,z+GRID//2)[0]-natural(conf,k,x,z-GRID//2)[0])/GRID
            if not w and hypot(dx,dz)<.35:drywalk[k]+=1
    result=dict(schema='origins.world-zero.continental-plan.v1',status='reserve_only_not_a_built_or_playable_continent',
        storage_envelope=[x0,z0,x1,z1],units='minecraft_blocks',sample_stride=GRID,vanilla_walk_reference_blocks_per_sec=PACE,
        exact_reserved_columns=exact_columns,realms={},central=dict(name=conf['central']['name'],
        candidate_meeting_hub=[round(conf['central']['nodes'][0][0]*SCALE),76,round(conf['central']['nodes'][0][1]*SCALE)],
        roles=['neutral transport transfers','services','shared discovery'],playable=False))
    for k in REALMS:
        c=conf[k]
        legs=[route(c,k,n,seq,c['heights'][i],c['heights'][i+1],c['factor'][i],rows,conf)
            for i,(n,seq) in enumerate(zip(c['legNames'],c['legs']))]
        alt=route(c,k,c['altLabel'],c['alt'],c['heights'][1],c['heights'][2],c['altFactor'],rows,conf)
        link=route(c,k,c['boundary']+' Connector',c['join'],c['heights'][0],76,1.08,rows,conf,True)
        link['relation']='separate neutral connector not on mandatory level curve'
        alt['relation']='optional exposed loop, paired with middle leg, not a second required tier'
        m=[dict(name=n,level=lv,feet=[round(p[0]*SCALE),h,round(p[1]*SCALE)],cumulative_walk_s=round(sum(r['modeled_walk_s'] for r in legs[:i]),1),
                status='planning_candidate_no_lab_relocation')
                for i,(n,lv,p,h) in enumerate(zip(c['milestones'],[1,3,6,10],c['nodes'],c['heights']))]
        result['realms'][k]=dict(name=c['name'],border=c['edge'],exact_reserved_columns=exact_columns[k],
            approximate_grade_screened_dry_columns=round(exact_columns[k]*drywalk[k]/total[k]),sample_count=total[k],raster_material_samples=material_samples[k],
            milestones=m,required=legs,optional=[alt],neutral_connector=link,unresolved_fields=['hand_authored_voxel_corridors','POI_gameplay','terrain_network_and_integer_walk'])
    return result


def render(conf,rows,out):
    """SVG audit raster at map scale; not a beauty or client screenshot."""
    x0,z0,x1,z1=bounds(conf);step=GRID
    hue={'articuno':['#566e73','#7fadb5','#a5bfc6'],'zapdos':['#4b7258','#5e8b66','#86a57a'],'moltres':['#a16c4c','#b3835a','#c6a27a'],'central':['#a4a695']*3}
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0-75} {z0-75} {x1-x0+150} {z1-z0+150}"><rect x="{x0-75}" y="{z0-75}" width="{x1-x0+150}" height="{z1-z0+150}" fill="#182734"/>']
    for z in range(z0,z1,step):
        for x in range(x0,x1,step):
            k=realm_at(rows,x+step/2,z+step/2)
            if not k:continue
            y,w,_=natural(conf,k,x+step/2,z+step/2);fill='#305d70' if w else hue[k][min(2,max(0,floor((y-69)/24)))]
            parts.append(f'<rect x="{x}" y="{z}" width="{step}" height="{step}" fill="{fill}"/>')
    for k in REALMS:
        c=conf[k]
        for source,color,dash in ((*[(s,'#eee1ac','') for s in c['legs']],(c['alt'],'#f7c87c','stroke-dasharray="26 16"'),(c['join'],'#8fd6e6','stroke-dasharray="24 14"'))):
            pts=' '.join(f'{x*SCALE},{z*SCALE}' for x,z in source)
            parts.append(f'<polyline points="{pts}" fill="none" stroke="{color}" {dash} stroke-width="13" stroke-linejoin="round"/>')
        for (x,z),lv in zip(c['nodes'],(1,3,6,10)):
            parts.append(f'<circle cx="{x*SCALE}" cy="{z*SCALE}" r="43" fill="#181c22" stroke="#f2e9cf" stroke-width="7"/><text x="{x*SCALE}" y="{z*SCALE+13}" fill="#fff" font-size="38" font-family="sans-serif" text-anchor="middle">{lv}</text>')
    parts.append('</svg>');out.write_text(''.join(parts),encoding='utf8')


def main():
    cli=argparse.ArgumentParser(description=__doc__);cli.add_argument('--layout',type=Path,default=PLAN);cli.add_argument('--out',type=Path,required=True)
    a=cli.parse_args()
    conf=json.loads(a.layout.read_text());p=a.out;p.mkdir(parents=True,exist_ok=True)
    rows,overlap=ownership(conf)
    mask,exact=masks(rows)
    analysis=analyze(conf,rows,exact);analysis['authored_polygon_overlap_columns_clipped_by_priority']=overlap
    (p/'Continental-Routes.json').write_text(json.dumps(analysis,indent=2)+'\n')
    (p/'Continental-Masks.json.gz').write_bytes(gzip.compress(json.dumps(mask,separators=(',',':')).encode(),mtime=0))
    render(conf,rows,p/'Continental-Relief.svg')
    print(json.dumps({k:[exact[k],analysis['realms'][k]['approximate_grade_screened_dry_columns'],
                            [v['cumulative_walk_s'] for v in analysis['realms'][k]['milestones']]] for k in REALMS}))
    print('Overlap adjudicated as central/first realm:',overlap)


if __name__=='__main__':main()
