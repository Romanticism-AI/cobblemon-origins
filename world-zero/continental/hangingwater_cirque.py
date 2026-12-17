"""Native dry later-level Articuno side field, extending the audited upper road only."""
import argparse,json
from bisect import bisect_right
from gzip import decompress
from hashlib import sha256
from math import dist,exp,floor,hypot,cos,sin
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from sparse_world import parse_masks,parse_job
from moraine_approach import unpack
from freight_and_outwash import job_for,vox_walk
from hangingwater_shelves import SHELF

X0,Z0=-1731,-1603
FRAME=(0,164,-116,42)
CONTACT={
 'Wash Mouth':((0,111,0),(-1732,111,-1603)),
 'Snow Shelf':((20,112,-36),(-1712,112,-1639)),
}
TRAILS={
 'Meltwater fan':[(0,111,0),(7,111,0),(15,108,1),(25,104,7),(41,101,8),(56,100,3),(63,100,-8)],
 'Sheltered bench':[(20,112,-36),(27,112,-36),(36,114,-44),(52,117,-51),(72,119,-51),(83,121,-46),(89,122,-34)],
 'Glacier head switchback':[(63,100,-8),(85,102,-10),(103,106,-16),(109,109,-28),(103,112,-38),
                          (95,114,-38),(94,117,-31),(89,122,-34)],
 'Serrac overlook':[(89,122,-34),(89,122,-40),(95,123,-45),(110,126,-42),(128,131,-53),(134,132,-65)],
 'High dry benches':[(72,119,-51),(76,120,-66),(92,122,-79),(108,124,-85),(126,124,-83)],
 'Dry receiver':[(63,100,-8),(62,100,-22),(59,102,-27),(58,102,-34)],
}
# Cross-sections sketched as: row, first/last dry land x, five high/low support elevations.
# Broad cirque terminates in a smaller irregular fluvial fan. x cuts selected
# by neighboring crests and a diagonal thalweg, not rectangular terrain tiles.
PROFILE=[
 (-116,101,123,(128,132,145,142,140)),(-108,80,141,(126,133,147,149,142)),
 (-98,65,152,(121,124,139,145,137)),(-86,53,160,(119,119,125,138,131)),
 (-74,42,164,(115,119,118,136,129)),(-61,30,164,(114,115,110,134,129)),
 (-48,22,162,(111,116,109,129,125)),(-36,20,161,(111,114,107,127,124)),
 (-24,15,159,(109,111,105,122,118)),(-12,7,155,(108,107,100,119,117)),
 (0,0,147,(110,104,98,112,110)),(12,11,136,(106,101,100,106,109)),
 (24,33,118,(99,101,98,103,109)),(35,44,102,(98,98,96,102,105)),
 (42,58,85,(98,98,98,99,102)),
]
# Named natural sites are full support and clear after all edits; no spawn/ore tags.
BAYS={
 'Snow-shadow bench':(54,117,-51),
 'Dry glacier receiver':(58,102,-34),
 'Lichen lip':(76,120,-66),
 'Outwash lee':(62,100,-22),
}
MAT={'stone','andesite','tuff','polished_tuff','calcite','snow_block','packed_ice','blue_ice',
     'deepslate','deepslate_bricks','cobbled_deepslate','spruce_planks','stripped_spruce_log'}
JOBS=('hanging_cirque_w','hanging_cirque_e')

def world(p):
    x,y,z=p;return (x+X0,y,z+Z0)

def grid(nodes):
    out=[]
    for a,b in zip(nodes,nodes[1:]):
        x,y,z=a;u,h,v=b
        steps=abs(u-x)+abs(v-z)
        for i in range(steps):
            out.append((x,round(y+(h-y)*i/steps),z))
            if x!=u and (z==v or i%2==0):x+=(u>x)-(u<x)
            elif z!=v:z+=(v>z)-(v<z)
    return out+[nodes[-1]]

def section(z):
    i=max(0,min(len(PROFILE)-2,bisect_right([p[0] for p in PROFILE],z)-1))
    a,x,y,A=PROFILE[i];b,u,v,B=PROFILE[i+1]
    q=(z-a)/(b-a)
    return round(x+(u-x)*q),round(y+(v-y)*q),[a+(b-a)*q for a,b in zip(A,B)]

def contours(x,z):
    a,b,h=section(z)
    k=max(0,min(3.9999,(x-a)/max(1,b-a)*4))
    i=floor(k)
    high=h[i]+(h[i+1]-h[i])*(k-i)
    # Exposed headwall segmented by glacial scours; broad silt floor has
    # low smooth strata, upper lip has broken layered knuckles.
    glacial=5.1*exp(-((x-(65-.31*z))/10.8)**2-((z+35)/61)**2)
    striae=1.8*sin((x+.44*z)/8.2)+1.2*cos((z-.13*x)/5.2)
    folded=2.2*max(0,sin(x*.31+z*.11)) if x>100 and z<-39 else 0
    return high-glacial+striae+folded

def build_field(used):
    patch={}; hmap={}
    routes={k:grid(v) for k,v in TRAILS.items()}
    centres={};profile={}
    for n,path in routes.items():
        for x,y,z in path:
            if (x,z) in centres:assert y==centres[x,z],(n,x,z,y,centres[x,z])
            centres[x,z]=y
            for dx in range(-8,9):
                for dz in range(-8,9):
                    d=hypot(dx,dz)
                    if d>8:continue
                    k=x+dx,z+dz;trial=d,y
                    if trial<profile.get(k,(999,999)):profile[k]=trial
    for z in range(FRAME[2],FRAME[3]+1):
        a,b,_=section(z)
        for x in range(a,b+1):
            if (X0+x,Z0+z) in used:continue
            base=contours(x,z)
            d,y=profile.get((x,z),(999,0))
            if d<8:
                t=max(0,min(1,(d-2)/6))
                base=y*(1-t)+base*t
            h=round(base)
            frozen=(abs(x-(65-.31*z))<3.5 and -62<=z<=35) and d>3
            exposed=h>=132 and d>=3
            if d<=2:top='andesite'
            elif frozen:top='blue_ice' if z in (-49,-31,-12,10,21) else 'packed_ice'
            elif exposed:top='calcite' if cos((x-z*.27)/4.4)>.2 else 'snow_block'
            elif x>98 and sin((x+z*.5)/9)>.48:top='calcite'
            elif z<-20 and cos((z-x*.1)/7)>.75:top='snow_block'
            else:top='tuff' if sin((z+x*.23)/10)>.28 else 'andesite'
            for depth in range(1,6):
                m=top if depth==1 else 'tuff' if depth==2 else 'stone'
                if depth==3 and x>95 and sin((z+x*.17)/7)>.3:m='deepslate'
                patch[world((x,h-depth,z))]=m
            hmap[x,z]=h

    # Authored pairs of ice/stone serracs separated by visible blue seams.
    # Stacks are drawn from ledge profiles with broken tops, not generated trees.
    for cx,cz,rise,w,a,b in [
       (130,-73,10,4,2,4),(143,-68,8,5,2,4),(153,-62,8,4,2,3),
       (110,-79,9,4,3,4),(119,-90,6,4,2,2),(141,-91,7,3,3,2),
       (95,-104,5,4,2,2),(67,-76,4,4,1,3),(149,-44,7,5,2,4),
       (131,-29,6,7,2,4),(120,-23,5,4,2,3),(115,-10,4,5,3,3),
       (66,-41,5,3,2,3),(73,-28,6,4,2,2),(49,-24,4,4,3,2),
       (50,-14,3,5,2,3),(79,25,3,5,3,2),(90,23,4,5,3,4),
       (28,11,3,4,1,2),(13,5,2,3,2,2),(38,-39,4,3,2,2),
    ]:
        for dx in range(-w,w+1):
            for dz in range(-a,a+1):
                p=cx+dx,cz+dz
                if p not in hmap or profile.get(p,(999,0))[0]<=3:continue
                peak=rise-abs(dx)//1-abs(dz)*b//max(2,a)
                if peak<1:continue
                y=hmap[p]
                for j in range(peak):
                    mat='calcite' if j==peak-1 else 'blue_ice' if dx in (-1,1) and j in (2,3,4) else 'tuff'
                    patch[world((p[0],y+j,p[1]))]=mat

    # Shelter without roof tile/schematic: banked rock shelf at the receiver.
    # Single spruce sill indicates a former bivouac; most of the scene is natural.
    for x,z,h in [(54,-32,3),(54,-33,4),(54,-34,5),(54,-35,5),
                   (55,-35,4),(56,-36,5),(57,-36,6),(59,-36,4),(61,-35,3)]:
        if (x,z) not in hmap or profile.get((x,z),(999,0))[0]<=2:continue
        y=hmap[x,z]
        for j in range(h):patch[world((x,y+j,z))]='tuff' if j<h-1 else 'calcite'
    for x,z,y in [(56,-32,105),(57,-32,106),(57,-33,107),(57,-34,107),
                   (58,-33,107),(58,-34,107),(59,-34,107),(60,-34,107)]:
        patch[world((x,y,z))]='calcite'
    for x,z in [(55,-33),(56,-33),(60,-34)]:
        if (x,z) in hmap and profile.get((x,z),(999,0))[0]>1:
            k=world((x,hmap[x,z],z))
            if k not in patch:patch[k]='stripped_spruce_log'
    return patch,routes

def load(root,extra,masksha):
    ready=root/'macro/moraine-iceglass'
    nearby={};pinned={}
    for f in sorted(ready.glob('*.json')):
        raw=f.read_bytes();j=json.loads(raw)
        if j.get('schema')!='origins.world-zero.sparse-job.v1':continue
        assert j['mask_sha256']==masksha
        p=unpack(j); assert not p.keys()&nearby.keys()
        nearby.update(p);pinned[f.name]=sha256(raw).hexdigest()
    assert len(pinned)==8
    sample=json.loads((ready/'Moraine-Iceglass-Approach-Proof.json').read_bytes())
    assert len(nearby)==sample['exact_new_blocks']
    occupied={(x,z) for x,y,z in nearby}; job_guard=set()
    for f in sorted(set(root.rglob('*.json'))|set(extra)):
        raw=f.read_bytes();j=json.loads(raw)
        if not isinstance(j,dict) or j.get('schema') not in ('origins.world-zero.sparse-job.v1','origins.world-zero.neutral-job.v1'):continue
        for c in j['chunks']:
            occupied.update((c['cx']*16+x,c['cz']*16+z) for x,z,*_ in c['columns'])
        job_guard.add(sha256(raw).hexdigest())
    return nearby,occupied,pinned,job_guard,sample

def safe(v,p,clear=3):
    x,y,z=p
    return v.get((x,y-1,z)) in MAT and all((x,y+h,z) not in v for h in range(clear))

def ray(v,eye,target):
    a=world(eye);b=world(target)
    for t in range(1,1001):
        p=tuple(floor(x+(y-x)*t/1000) for x,y in zip(a,b))
        if p in v:return (p,v[p])
    return None

def check(old,guard,patch,routes,sample):
    shape={(x,z) for x,y,z in patch}
    assert not shape&guard
    bound=(min(x for x,z in shape),min(z for x,z in shape),max(x for x,z in shape),max(z for x,z in shape))
    assert min(bound[2]-bound[0]+1,bound[3]-bound[1]+1)>=130
    base=vox_walk(old,SHELF); union=old|patch; hull=vox_walk(union,SHELF)
    assert base.keys()<=hull.keys() and all(tuple(p) in hull for p in sample['authored_route'])
    new_contacts=[world(p) for p,q in CONTACT.values()]
    old_contacts=[q for p,q in CONTACT.values()]
    f=vox_walk(patch,new_contacts[0]);r=vox_walk(patch,new_contacts[-1])
    assert f[new_contacts[-1]]==r[new_contacts[0]]
    for p,q in zip(new_contacts,old_contacts):
        assert sum(abs(x-y) for x,y in zip(p,q))==1 and q in base and p in hull
    for name,route in routes.items():
        for p in map(world,route):
            assert safe(union,p) and p in f and p in r,(name,p,union.get((p[0],p[1]-1,p[2])))
    assert all(safe(union,world(p)) and world(p) in r for p in BAYS.values())
    prior_only=vox_walk(old,old_contacts[0])[old_contacts[1]]
    with_field=vox_walk(union,old_contacts[0])[old_contacts[1]]
    assert with_field==prior_only<=f[new_contacts[-1]]+2
    vistas={}
    for title,eye,target,expected,min_distance in [
        ('Outwash looks up to snow ledge',(41.5,102.62,8.5),(124.5,124.5,-29.5),'snow_block',93),
        ('Saddle to north bedrock crown',(89.5,123.62,-33.5),(112.5,148.5,-107.5),'calcite',81),
        ('Overlook to broken serrac',(134.5,133.62,-64.5),(110.5,133.5,-78.5),'calcite',27),
    ]:
        stand=world((floor(eye[0]),round(eye[1]-1.62),floor(eye[2])))
        assert safe(union,stand)
        hit=ray(union,eye,target)
        assert hit and hit[0]==tuple(map(floor,world(target))) and hit[1]==expected,(title,hit)
        d=dist(world(eye),tuple(v+.5 for v in hit[0]))
        assert d>=min_distance
        vistas[title]=dict(eye=world(eye),target=world(target),first_hit=hit,distance_blocks=round(d,1))
    return dict(bounds=bound,added_columns=len(shape),guard_columns=len(guard),reused_columns=0,
                inherited_states=len(base),new_dry_states=len(hull)-len(base),native_outdoor_anchor=SHELF,
                contacts={k:dict(inherited=q,new=world(p),existing_steps=base[q]) for k,(p,q) in CONTACT.items()},
                reversible_field_route=[f[new_contacts[-1]],r[new_contacts[0]]],
                original_shelf_steps_preserved=prior_only,first_person_vistas=vistas,
                trail_states={k:len(p) for k,p in routes.items()},sheltered_bay_feet={k:world(p) for k,p in BAYS.items()},
                field_material_levels=[min(y for x,y,z in patch),max(y for x,y,z in patch)])

def build(mask,root,extra,out):
    raw=decompress(mask.read_bytes());dig=sha256(raw).hexdigest()
    old,used,pinned,guards,prior=load(root,extra,dig)
    patch,paths=build_field(used)
    proof=check(old,used,patch,paths,prior)
    masks=parse_masks(json.loads(raw))
    out.mkdir(parents=True,exist_ok=True)
    reports=[]
    for name,east in zip(JOBS,(False,True)):
        grouped={p:m for p,m in patch.items() if (p[0]>=X0+80)==east}
        pack=job_for('articuno',name,grouped,raw)
        job,native=parse_job(pack,dig,masks)
        assert job==name and len(grouped)==sum(len(c.cells) for c in native) and unpack(pack)==grouped
        path=out/(name+'.json')
        path.write_text(json.dumps(pack,sort_keys=True,separators=(',',':'))+'\n')
        reports.append(dict(id=job,sha256=sha256(path.read_bytes()).hexdigest(),blocks=len(grouped),chunks=len(native)))
    proof.update(schema='origins.world-zero.hangingwater-cirque.v1',realm='articuno',name='Hangingwater Cirque',
                 level_band=[4,6],installed=False,mobs_registered=False,nodes_registered=False,
                 client_verified=False,compilers_changed=False,mask_sha256=dig,base_job_sha256=pinned,
                 guarded_job_count=len(guards),jobs=reports)
    (out/'Hangingwater-Cirque-Proof.json').write_text(json.dumps(proof,indent=2)+'\n')
    print(json.dumps(proof,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('mask','artifacts','out'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--guard',type=Path,action='append',default=[])
    a=p.parse_args();build(a.mask,a.artifacts,a.guard,a.out)
