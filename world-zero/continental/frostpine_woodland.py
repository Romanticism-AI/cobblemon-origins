"""Wide Frostpine wilderness attached at three dry, strictly additive native contacts."""
import argparse
from collections import defaultdict
from gzip import decompress
from hashlib import sha256
import json
from math import exp,floor,hypot,sin,cos,dist
from pathlib import Path
from zipfile import ZIP_DEFLATED,ZipFile,ZipInfo
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from sparse_world import parse_masks,parse_job
from freight_and_outwash import job_for,vox_walk
from moraine_approach import START,unpack

X0,Z0=-1285,-428
BOUNDS=(-77,78,-46,105)
ROAD_OLD=(-1265,111,-475)
EAST_OLD=(-1269,103,-450)
WEST_OLD=(-1301,103,-448)
CONTACTS={'Road Shoulder':((20,111,-46),ROAD_OLD),
          'East Hollow Shelf':((17,103,-22),EAST_OLD),
          'West Hollow Shelf':((-17,103,-20),WEST_OLD)}
# The mandatory player's route remains untouched; these paths are optional.
TRAILS={
 'High Shoulder':[(20,111,-46),(22,110,-40),(26,108,-32),(30,106,-24),
                  (29,104,-16),(22,103,-9),(20,103,5)],
 'East Hollow spur':[(17,103,-22),(22,103,-22),(26,104,-18),(29,104,-16)],
 'West Hollow spur':[(-17,103,-20),(-24,102,-16),(-32,100,-4),(-39,99,10)],
 'Ridge Traverse':[(-39,99,10),(-43,103,21),(-53,107,28),(-63,110,37),(-66,110,44)],
 'Kettle descent':[(20,103,5),(26,101,20),(22,100,37),(17,98,53),(0,96,58),(-12,97,55),(-26,98,50)],
 'Woodland Return':[(-26,98,50),(-35,98,39),(-38,99,24),(-39,99,10)],
 'Outwash Shelf':[(0,96,58),(4,96,69),(0,97,80),(0,97,88)],
}
# Lobe width per actual terrace z coordinate. Outer extents read like a joined
# landform, not a rectangular floor. Shallow southern outlet is partly open.
PROFILE=[(-46,18,22),(-42,12,33),(-34,-5,47),(-25,-24,59),
         (-16,-39,67),(-6,-55,72),(8,-65,75),(23,-72,78),(39,-77,78),
         (54,-76,75),(68,-70,71),(81,-62,63),(94,-44,50),(102,-17,31),(105,-7,18)]
TREE_GROVES=[
 # x, z, trunk height; named slope clusters, not forest grid or random scatter
 [(-53,7,8),(-59,13,9),(-57,20,11),(-64,24,8),(-52,25,9),(-61,31,10),
  (-71,35,8),(-68,43,10),(-57,47,8),(-61,55,10),(-52,54,11)],
 [(-44,40,10),(-47,48,9),(-43,56,8),(-36,54,11),(-45,63,10),(-35,65,8),
  (-32,72,9),(-47,74,8),(-29,80,10),(-17,83,9),(-22,91,7)],
 [(33,-6,8),(39,-1,11),(34,7,8),(44,10,11),(47,18,10),(50,27,9),
  (57,34,10),(63,27,11),(65,39,9),(60,47,8),(51,45,10),(48,53,8)],
 [(35,51,9),(30,60,8),(38,66,11),(47,63,10),(52,70,9),(42,76,10),
  (36,81,8),(29,84,11),(21,91,8),(11,94,7),(15,102,6)],
 [(-9,8,9),(-15,11,7),(-20,18,10),(-23,24,8),(-10,17,9),(-4,22,8),
  (4,28,10),(9,34,8),(-4,39,9),(-15,36,8),(-19,45,10),(-10,44,7)],
]
MAT={'stone','tuff','andesite','polished_tuff','calcite','snow_block','packed_ice','blue_ice','stripped_spruce_log'}
GROUPS=('frostwood_west','frostwood_east')

def world(p):
    x,y,z=p;return X0+x,y,Z0+z

def trace(nodes):
    result=[]
    for A,B in zip(nodes,nodes[1:]):
        x,h,z=A;a,hi,b=B
        steps=abs(a-x)+abs(b-z)
        for i in range(steps):
            result.append((x,z,round(h+(hi-h)*i/steps)))
            if x!=a and z!=b:
                if i%2==0:x+=(a>x)-(a<x)
                else:z+=(b>z)-(b<z)
            elif x!=a:x+=(a>x)-(a<x)
            elif z!=b:z+=(b>z)-(b<z)
    x,h,z=nodes[-1]
    return result+[(x,z,h)]

def outline(z):
    for (a,l1,r1),(b,l2,r2) in zip(PROFILE,PROFILE[1:]):
        if a<=z<=b:
            s=(z-a)/(b-a)
            return round(l1+(l2-l1)*s),round(r1+(r2-r1)*s)
    raise ValueError(z)

def relief(x,z):
    # Three purposeful slope faces: a moraine spine at west, low kettle
    # northeast of the outlet, and a less abrupt sheltered tree bank east.
    west=16*exp(-((x+59)/22)**2-((z-32)/35)**2)
    east=11*exp(-((x-55)/27)**2-((z-10)/39)**2)
    kettle=6*exp(-((x-5)/29)**2-((z-57)/19)**2)
    stem=102-z*.033
    drift=1.3*sin((x+z*.49)/8)+1.35*cos((z-x*.20)/11)
    ribbon=3.2*exp(-((x+.35*z-15)/5.1)**2-((z-69)/42)**2)
    return round(stem+west+east-kettle-ribbon+drift)

def native_dry(existing,p,n=2):
    x,y,z=p
    return existing.get((x,y-1,z)) in MAT and all((x,y+i,z) not in existing for i in range(n))

def wooded(guard):
    b={}; crowns={}; tree_info=[]
    # Grading graph: nearest shoulders are graded from hand selected controls,
    # then feather into slopes. Centre samples at intersections agree exactly.
    routes={name:trace(nodes) for name,nodes in TRAILS.items()}
    centre={}
    profile={}
    for name,segments in routes.items():
        for x,z,h in segments:
            if (x,z) in centre:assert centre[x,z]==h,(name,x,z,h,centre[x,z])
            centre[x,z]=h
            for dx in range(-8,9):
                for dz in range(-8,9):
                    dist=hypot(dx,dz)
                    if dist>8:continue
                    k=x+dx,z+dz
                    record=(dist,h)
                    if k not in profile or record<profile[k]:profile[k]=record
    columns={}
    for z in range(BOUNDS[2],BOUNDS[3]+1):
        l,r=outline(z)
        for x in range(l,r+1):
            d,y=profile.get((x,z),(999,0))
            if (X0+x,Z0+z) in guard:continue
            h=relief(x,z)
            if d<8:
                t=max(0,min(1,(d-2)/6))
                h=round(y*(1-t)+h*t)
            if d<=2:
                mat='andesite' if d<1 else 'tuff'
            else:
                wash=abs(x+.35*z-15)<2.6 and z>=31 and h<102
                if wash:mat='packed_ice' if (z%11)<5 else 'calcite'
                elif h>=108 and sin(x/5.2+z/15)>.05:mat='snow_block'
                elif h>=106:mat='calcite' if sin((z+x*.22)/5)<-.5 else 'tuff'
                else:mat='tuff' if cos(x/5.5-z/13)>.28 else 'andesite'
            for j in range(h-4,h):b[world((x,j,z))]=mat if j==h-1 else 'tuff' if j==h-2 else 'stone'
            columns[x,z]=h
    # Glacier-borne tooth clusters provide visual passage framing instead of
    # random block placement. They avoid the trail apron and old footprints.
    for x,z,h,w in [(-51,17,4,2),(-59,28,6,2),(-68,43,3,2),(-74,42,2,1),
                       (-61,44,5,2),(-53,55,3,2),(-20,36,3,2),(-24,52,2,2),
                       (-10,64,2,2),(8,61,3,1),(19,60,4,2),(27,61,3,2),
                       (55,-2,6,2),(62,17,5,2),(70,32,4,2),(66,56,4,2),
                       (37,74,3,2),(30,78,3,2),(13,85,2,2)]:
        for dx in range(-w,w+1):
            for dz in range(-w,w+1):
                p=x+dx,z+dz
                if p not in columns or hypot(dx,dz)>w+.2 or profile.get(p,(999,0))[0]<=3:continue
                top=h-int(hypot(dx,dz)*1.45)
                if top<=0:continue
                for y in range(columns[p],columns[p]+top):
                    b[world((p[0],y,p[1]))]='calcite' if y>=columns[p]+top-1 and top>=2 else 'tuff'
    # Rooted trunks are the native dry geometry. True persistent leaves are
    # intentionally NOT written by the base path (current Anvil stores Name only).
    for grove,trees in enumerate(TREE_GROVES,1):
        for x,z,h in trees:
            if (x,z) not in columns or profile.get((x,z),(999,0))[0]<=3:continue
            y=columns[x,z]
            if world((x,y,z)) in b or b[world((x,y-1,z))] in ('packed_ice','blue_ice'):continue
            root=world((x,y,z))
            for i in range(h):b[world((x,y+i,z))]='stripped_spruce_log'
            tree_info.append((root,h,grove))
            # Three tiered, pierced whorls. No live canopy block state in dry jobs.
            for j in range(max(4,h-5),h+2):
                rad=0 if j>=h else 1 if j==h-1 else 2 if j%2==0 else 3
                for a in range(-rad,rad+1):
                    for c in range(-rad,rad+1):
                        if abs(a)+abs(c)>rad+1 or (x+a,z+c) not in columns:continue
                        k=world((x+a,y+j,z+c))
                        # Keep exact player headroom and omit neighbour old columns.
                        if k in b or j+y<columns[x+a,z+c]+4:continue
                        if a==c==0 and j<h:continue
                        crowns.setdefault(k,root)
    crowns={p:r for p,r in crowns.items() if p not in b}
    return b,routes,columns,tree_info,crowns

def read_job(raw):
    j=json.loads(raw)
    if j.get('schema')!='origins.world-zero.sparse-job.v1':raise ValueError('Expected a canonical native sparse-job')
    return j
def load(artifacts,mask_sha):
    root=artifacts
    first=root/'continent/Moraine-Seam-Sparse-Job.json'
    pocket=root/'hunts/Frostpine-Hollow-Sparse-Job.json'
    receipt=root/'hunts/Frostpine-Hollow-Proof.json'
    assert json.loads(receipt.read_bytes())['name']=='Frostpine Hollow'
    road=[first,*sorted((root/'macro/stillwing-moraine').glob('*.json'))]
    base={}
    pinned={}
    for f in [*road,pocket]:
        blob=f.read_bytes();parsed=json.loads(blob)
        if parsed.get('schema')!='origins.world-zero.sparse-job.v1':continue
        old=unpack(parsed)
        assert parsed['mask_sha256']==mask_sha and not base.keys()&old.keys()
        base.update(old);pinned[str(f.relative_to(root))]=sha256(blob).hexdigest()
    assert len(pinned)==10
    guard={(x,z) for x,y,z in base}
    # Latest authored macro+landmark+hunting+canonical-dungeon set, including
    # alternate duplicate receipts. Restrict rows only by X/Z, never Y.
    extra=0
    for rel in ('macro','landmarks','hunts','neutral','dungeons-nine'):
        for f in sorted((root/rel).rglob('*.json')):
            j=json.loads(f.read_bytes())
            if j.get('schema') not in ('origins.world-zero.sparse-job.v1','origins.world-zero.neutral-job.v1'):continue
            for c in j.get('chunks',[]):
                guard.update((c['cx']*16+x,c['cz']*16+z) for x,z,*_ in c.get('columns',[]))
            extra+=1
    return base,guard,pinned,extra

def ray(cells,eye,aim):
    a=world(eye);b=world(aim)
    for i in range(1,801):
        p=tuple(floor(v+(w-v)*i/800) for v,w in zip(a,b))
        if p in cells:return p,cells[p]
    return None

def verify(existing,new,guard,routes,heights,trees,crowns):
    seen={(x,z) for x,y,z in new}
    assert not seen & guard
    assert all(n>=130 for n in (max(x for x,z in seen)-min(x for x,z in seen)+1,
                                 max(z for x,z in seen)-min(z for x,z in seen)+1))
    world_=existing|new
    old=vox_walk(existing,START);fwd=vox_walk(world_,START)
    assert old.keys()<=fwd.keys()
    for name,(local,oldp) in CONTACTS.items():
        assert oldp in old and world(local) in fwd and native_dry(world_,world(local))
        assert sum(abs(a-b) for a,b in zip(world(local),oldp))==1, name
    look_pins={k:world((route[-1][0],route[-1][2],route[-1][1])) for k,route in routes.items()}
    for k,route in routes.items():
        for x,z,y in route:
            p=world((x,y,z))
            assert native_dry(world_,p,3) and p in fwd,(k,p,world_.get((p[0],p[1]-1,p[2])))
    rev=vox_walk(world_,look_pins['Ridge Traverse'])
    assert all(oldp in rev and world(local) in rev for local,oldp in CONTACTS.values()) and START in rev
    assert fwd[look_pins['Ridge Traverse']]==rev[START]
    eyes={
       'High Shoulder to white moraine':((20.5,104.62,5.5),(-49.5,113.5,35.5),75),
       'Frostback to glacial erratic':((-66+.5,111.62,44.5),(-50.5,114.5,18.5),29),
       'Dry outlet to wooded east bank':((.5,98.62,88.5),(47.5,105.5,40.5),66),
    }
    hits={}
    for key,(eye,aim,min_dist) in eyes.items():
        start=(int(eye[0]//1),int(eye[1]-1.62+.001),int(eye[2]//1))
        assert native_dry(world_,world(start)),(key,start)
        seen_=ray(world_,eye,aim)
        assert seen_ and seen_[0] in new and seen_[0]==tuple(map(floor,world(aim))),(key,seen_)
        distance=dist(world(eye),tuple(i+.5 for i in seen_[0]))
        assert distance>=min_dist and seen_[1]=='calcite',(key,seen_,distance)
        hits[key]=dict(eye=world(eye),target=world(aim),first_authored_hit=seen_,distance_blocks=round(distance,1))
    for p,root in crowns.items():
        assert p not in world_ and (p[0],p[2]) not in guard and new[root]=='stripped_spruce_log'
    return dict(old_columns_unchanged=len(guard),added_columns=len(seen),old_walkable_retained=len(old),
        bounds=[min(x for x,z in seen),min(z for x,z in seen),max(x for x,z in seen),max(z for x,z in seen)],
        trail_samples={k:len(r) for k,r in routes.items()},
        contact_steps={k:fwd[world(v[0])] for k,v in CONTACTS.items()},
        contacts={k:[v[1],world(v[0])] for k,v in CONTACTS.items()},
        waypoints=look_pins,first_person_vistas=hits,turnaround_steps=rev[START],
        physical_trunks=len(trees),optional_leaves=len(crowns),total_dry_walkable=len(fwd))

def canopy(out,crowns,source):
    path=out/'ORIGINS-Frostpine-Canopy-Optional.zip'
    rows=defaultdict(list)
    for p,root in crowns.items():rows[p[0]//16,p[2]//16].append((p,root))
    def add(z,k,v):
        info=ZipInfo(k,(2026,1,1,0,0,0));z.writestr(info,v,ZIP_DEFLATED,compresslevel=9)
    # Each leaf op binds to a loaded rooted tree and owned dry terrain stage.
    # Host or leaf target changed? Refuse that cell. No keep-on-tick/automatic run.
    with ZipFile(path,'w') as z:
        add(z,'pack.mcmeta',json.dumps(dict(pack=dict(pack_format=48,description='ORIGINS | Optional live canopy overlay'))))
        for (cx,cz),items in sorted(rows.items()):
            lines=[]
            for ((x,y,k),(a,b,c)) in sorted(items):
                lines.append(f'execute in minecraft:overworld if score #{GROUPS[0]} owzs_stage matches 2 if score #{GROUPS[1]} owzs_stage matches 2 if loaded {x} {y} {k} if block {a} {b} {c} minecraft:stripped_spruce_log if block {x} {y} {k} minecraft:air run setblock {x} {y} {k} minecraft:spruce_leaves[persistent=true,waterlogged=false] keep')
            key=f'{"m"+str(-cx) if cx<0 else cx}_{"m"+str(-cz) if cz<0 else cz}'
            add(z,'data/origins_frostwood_canopy/function/chunk/'+key+'.mcfunction','\n'.join(lines)+'\n')
        add(z,'canopy-source.json',json.dumps(dict(jobs=source,manual_chunks=len(rows),
                         base_anvil_canopy=False,installed=False),indent=2)+'\n')
    return path

def build(mask,artifacts,out):
    raw=decompress(mask.read_bytes());dig=sha256(raw).hexdigest()
    base,guard,inputs,extra=load(artifacts,dig)
    b,routes,heights,trees,crowns=wooded(guard)
    proof=verify(base,b,guard,routes,heights,trees,crowns)
    out.mkdir(parents=True,exist_ok=True)
    masks=parse_masks(json.loads(raw));job_digests={}
    for id, side in zip(GROUPS,(-1,1)):
        part={p:m for p,m in b.items() if (p[0]<X0)==(side<0)}
        job=job_for('articuno',id,part,raw)
        got,chunks=parse_job(job,dig,masks)
        assert got==id and sum(len(c.cells) for c in chunks)==len(part) and unpack(job)==part
        path=out/(id+'.json')
        path.write_text(json.dumps(job,sort_keys=True,separators=(',',':'))+'\n')
        job_digests[id]=sha256(path.read_bytes()).hexdigest()
    c=canopy(out,crowns,job_digests)
    proof.update(schema='origins.world-zero.frostpine-woodland.v1',audited_guard_jobs=extra,authored_blocks=len(b),
                 source_jobs=inputs,new_jobs=job_digests,shared_allowlist_unchanged=True,
                 optional_overlay_sha256=sha256(c.read_bytes()).hexdigest(),
                 installed=False,source_mobs=False,source_nodes=False,client_verified=False)
    (out/'Frostpine-Woodland-Proof.json').write_text(json.dumps(proof,indent=2)+'\n')
    print(json.dumps(proof,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('mask','artifacts','out'):p.add_argument('--'+k,required=True,type=Path)
    a=p.parse_args();build(a.mask,a.artifacts,a.out)
