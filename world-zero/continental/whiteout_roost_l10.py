"""Original canonical L10 Whiteout Roost interior. Geometry only; no native guardian."""
from argparse import ArgumentParser
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))

from moraine_approach import unpack
from moraine_seam import cross
from freight_and_outwash import job_for
from moltres.ashford_channel import independent_walk
from sparse_world import bounded_read, parse_job, parse_masks

ANCHOR=(-694,166,-2330)
ENTRY_OLD=(-662,156,-2325)
ENTRY=(-662,156,-2324)
RETURN_OLD=(-675,156,-2327)
RETURN=(-675,156,-2326)
ROOMS={
    'Glacier Register':(-645,158,-2298),
    'Lens Gallery':(-628,159,-2278),
    'Crown Perch':(-605,162,-2253),
}
MAIN=(ENTRY,(-662,156,-2317),(-648,157,-2311),ROOMS['Glacier Register'],
      (-645,158,-2284),(-636,159,-2278),ROOMS['Lens Gallery'],
      (-615,160,-2278),(-605,161,-2266),ROOMS['Crown Perch'],(-605,162,-2243))
ESC=(RETURN,(-675,156,-2310),(-674,156,-2300),(-674,155,-2282),
     (-668,154,-2272),(-657,154,-2264),(-648,155,-2254),(-639,156,-2246),
     (-622,158,-2239),(-610,159,-2238),(-605,161,-2238),(-605,162,-2243))
CROSS=(
    (ROOMS['Glacier Register'],(-655,157,-2298),(-663,156,-2298),(-674,156,-2298)),
    (ROOMS['Lens Gallery'],(-629,158,-2269),(-631,157,-2258),(-639,156,-2246)),
)
STAGES=[
    ('Glacier Register',9,7,'polished_tuff','tuff','snow_block'),
    ('Lens Gallery',11,8,'andesite','deepslate_bricks','packed_ice'),
    ('Crown Perch',13,10,'polished_andesite','polished_tuff','calcite')
]


def generate(job_path,cirque_dir,mask):
    mask_raw=bounded_read(mask)
    mask_sha=sha256(mask_raw).hexdigest()
    prior={}
    for src in [*sorted(cirque_dir.glob('cirque_*.json')),job_path]:
        doc=json.loads(bounded_read(src))
        if doc.get('mask_sha256')!=mask_sha:
            raise ValueError('Previous Whiteout input uses different territorial mask')
        previous=unpack(doc)
        if set(prior)&set(previous):
            raise ValueError('Intersecting historical Whiteout packages')
        prior.update(previous)
    if len(prior)!=266785:
        raise ValueError('Expected original cirque and leeward hall')
    occupied={(x,z) for x,y,z in prior}
    paths=[cross(p) for p in (MAIN,ESC,*CROSS)]
    height={c:y for lane in reversed(paths) for c,y in lane.items()}
    cubes={}
    terrain={}
    cuts=set()

    # Ledger, lens and crown carved as distinct oval profiles in a dry roof.
    # Keep their carved clear corridors free; add only new X/Z columns.
    for name,rx,rz,face,wall,ridge in STAGES:
        x,y,z=ROOMS[name]
        for u in range(-rx,rx+1):
            for v in range(-rz,rz+1):
                d=(u/rx)**2+(v/rz)**2
                if d>1.08:
                    continue
                p=(x+u,z+v)
                terrain[p]=(y,face,wall,ridge,round(6+3*max(0,1-d)),d>.81)
                if abs(u)<=1 or abs(v)<=1 or d<.61:
                    cuts.add(p)

    for (x,z),y in height.items():
        for dx,dz in ((0,0),(-1,0),(1,0),(0,-1),(0,1)):
            p=(x+dx,z+dz)
            terrain.setdefault(p,(y,'andesite','polished_tuff','tuff',4,False))
            cuts.add(p)
        c=terrain[x,z]
        terrain[x,z]=(y,c[1],c[2],c[3],c[4],False)
    for (x,z),(y,face,wall,ridge,high,edge) in terrain.items():
        if (x,z) in occupied:
            continue
        cubes[x,y-1,z]=face
        for i in range(2,6):
            cubes[x,y-i,z]='tuff' if i<4 else 'stone'
        if edge and (x,z) not in cuts:
            for i in range(high):
                cubes[x,y+i,z]=wall
        # Sloped roof ribs and a thick frost crest.
        cubes[x,y+high,z]=ridge if (x+2*z)%7<3 else wall
        if (x-2*z)%6==0:
            cubes[x,y+high+1,z]='calcite'
    # Ancient gatework in corner bays, not on a measured walking centerline.
    for r,ox,oz,mat in [
        ('Glacier Register',5,4,'copper_block'),('Lens Gallery',5,-5,'packed_ice'),
        ('Lens Gallery',-5,5,'packed_ice'),('Crown Perch',6,5,'calcite'),
        ('Crown Perch',-6,5,'calcite')]:
        x,y,z=ROOMS[r];p=(x+ox,z+oz)
        if p in cuts or p in occupied or p not in terrain:
            continue
        for i in range(4):
            cubes[p[0],y+i,p[1]]=mat
    world={**prior,**cubes}
    fields=list(ROOMS.values())
    normal=independent_walk(world,ANCHOR,fields[-1],[ENTRY_OLD,ENTRY,*fields[:-1],RETURN,RETURN_OLD])
    # Close the normal arrival causeway ahead of the main gate. Retreat
    # from each room must still reach the original trail in both directions.
    sealed={p:m for p,m in world.items() if not(-669<=p[0]<=-654 and -2324<=p[2]<=-2315)}
    escapes={}
    for name,pos in ROOMS.items():
        out=independent_walk(sealed,pos,ANCHOR,[RETURN,RETURN_OLD])
        back=independent_walk(sealed,ANCHOR,pos,[RETURN,RETURN_OLD])
        if out['shortest_four_neighbour_steps']!=back['shortest_four_neighbour_steps']:
            raise ValueError('Whiteout relief creates a one-way egress')
        escapes[name]=out['shortest_four_neighbour_steps']
    if any((x,z) in occupied for x,y,z in cubes):
        raise ValueError('Whiteout authoring overlaps existing terrain')
    jobs=defaultdict(dict)
    for p,b in cubes.items():
        x,y,z=p
        key='whiteout_l10a' if x//16<-40 else 'whiteout_l10b'
        jobs[key][p]=b
    mask_parsed=parse_masks(json.loads(mask_raw))
    output={}
    for key,cells in sorted(jobs.items()):
        j=job_for('articuno',key,cells,mask_raw)
        parse_job(j,mask_sha,mask_parsed)
        output[key]=j
    return {'state':'geometry_only_uninstalled','name':'Whiteout Roost','level':10,
            'rooms':ROOMS,'entry':ENTRY,'return':RETURN,'old_approach':ANCHOR,
            'path':normal,'retreat_when_primary_sealed':escapes,
            'voxel_count':len(cubes),'dry':True,'guardian_installed':False},output


if __name__=='__main__':
    p=ArgumentParser()
    for v in ('mask','gate-job','cirque','out'):p.add_argument('--'+v,type=Path,required=True)
    a=p.parse_args();report,jobs=generate(a.gate_job,a.cirque,a.mask)
    a.out.mkdir(parents=True,exist_ok=True)
    for n,v in jobs.items():(a.out/(n+'.json')).write_text(json.dumps(v,separators=(',',':'))+'\n')
    (a.out/'Whiteout-Roost-L10-Proof.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
