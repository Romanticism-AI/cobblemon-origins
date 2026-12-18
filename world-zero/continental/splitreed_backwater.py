"""Private exact dry Zapdos backwater. No world, launch path, or runtime pack."""
import argparse
from collections import Counter, defaultdict, deque
import gzip
import json
from math import hypot, sin
from pathlib import Path
import sys
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'qa'),str(ROOT/'platform')]
from build_private_reviewed_six import decode, records, sha, dump
from build_exploration_save import zip_item
from galespine_lee_spall import chunk_key, payload, write_region
from offline_anvil import chunk_nbt, parse_chunk, SECTOR
from verify_anvil_with_minecraft import audit

BASE='c3397bf0191f4839b7a52561191ab48457960c504cfee77deac7ee6ec09c3664'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
REGION='region/r.1.1.mca'
WEST=((883,74,628),(883,74,629),(884,74,636),(882,73,647),(889,72,660),(891,71,673),(901,70,688),(911,70,697),(924,71,703))
EAST=((976,76,652),(976,76,653),(976,75,661),(968,74,666),(963,73,673),(954,73,682),(949,72,691),(936,71,699),(924,71,703))
# Distinct scoured west and lee terraces in one asymmetrical low flood splay.
RIM=((885,624),(896,637),(910,654),(923,658),(940,652),(958,647),(969,647),(978,652),(987,665),
 (988,680),(982,688),(991,706),(981,725),(963,736),(943,731),(925,739),(905,735),(896,725),
 (876,719),(867,705),(873,695),(864,680),(870,659),(878,646),(875,637),(878,628))
TRUNK=((884,657,2.0),(877,666,3.4),(879,679,3.8),(893,685,2.8),(898,699,3.5),(910,711,4.2),(925,716,4.7),(938,720,3.5),(954,726,3.9),(971,725,2.1))
BRAID=((879,679,2.5),(877,693,3.0),(888,702,2.3),(895,714,3.5),(909,718,2.7),(925,716,3.4))
ESCARPMENT=((977,660,4.0),(982,671,5.4),(975,684,4.0),(975,692,5.0),(981,701,6.5),(980,714,4.4),(972,729,3.9))
# Individual woody survival pockets on the high lee. No trees in dry channel beds.
SHRUBS=((969,681,2,1),(977,691,3,-1),(975,706,2,1),(963,721,2,-1),(907,727,1,1))
WITNESSES=((925,70,571),(942,70,576),(919,69,614),(959,67,612),(923,72,615),(928,71,586),
            (874,69,610),(936,69,562),(919,69,615),(959,67,613))
FOLIAGE={'spruce_leaves','spruce_log'}

def require(ok,msg):
    if not ok: raise ValueError(msg)

def nb(p):
    x,z=p
    return ((x-1,z),(x+1,z),(x,z-1),(x,z+1))

def inside(x,z):
    x+=.5;z+=.5
    return sum((c>z)!=(d>z) and x<(b-a)*(z-c)/(d-c)+a
               for (a,c),(b,d) in zip(RIM,RIM[1:]+RIM[:1]))%2

def step_route(controls):
    result=[]
    for (a,ya,c),(b,yb,d) in zip(controls,controls[1:]):
        dx,dz=abs(b-a),abs(d-c)
        sx,sz=(b>a)-(b<a),(d>c)-(d<c)
        if not result:
            result.append((a,c,ya))
        for i in range(dx+dz):
            px,pz=abs(a-result[-1][0]),abs(c-result[-1][1])
            x,z,_=result[-1]
            if px<dx and (pz==dz or (px+.5)/dx<(pz+.5)/dz):x+=sx
            else:z+=sz
            result.append((x,z,round(ya+(yb-ya)*(i+1)/(dx+dz))))
    return result

def section(p,poly):
    x,z=p; best=1000
    for (a,b,wa),(c,d,wb) in zip(poly,poly[1:]):
        rx,rz=c-a,d-b
        t=max(0,min(1,((x-a)*rx+(z-b)*rz)/(rx*rx+rz*rz)))
        best=min(best,hypot(x-a-t*rx,z-b-t*rz)/(wa+(wb-wa)*t))
    return best

def smooth(n):
    n=max(0,min(1,n))
    return n*n*(3-2*n)

def connected(root,neighbors):
    result={root:0};queue=deque([root])
    while queue:
        p=queue.popleft()
        for n in neighbors(p):
            if n not in result:
                result[n]=result[p]+1;queue.append(n)
    return result

def in_port(p,center):
    x,y,z=center
    return abs(p[0]-x)<=3 and abs(p[1]-z)<=3

def make_terrain(occupancy,own):
    old_columns=set(occupancy)
    reserve={(x,z) for x in range(850,1001) for z in range(620,741) if inside(x,z)}
    require(all(own(x,z) for x,z in reserve),'proposed footprint moved outside Zapdos')
    raw=reserve-old_columns
    # Leave a thin irregular cliff/outwash split at the archive edge everywhere
    # except these two named tie windows. No old columns are used as fill.
    field={p for p in raw if any(in_port(p,v[0]) and all(in_port(n,v[0]) for n in nb(p) if n in old_columns)
                               for v in (WEST,EAST)) or not any(
        (p[0]+dx,p[1]+dz) in old_columns for dx,dz in ((-2,0),(2,0),(0,-2),(0,2),*nb((0,0))))}
    paths=[step_route(v) for v in (WEST,EAST)]
    middle=WEST[-1][::2]
    field &= connected(middle,lambda p:[n for n in nb(p) if n in field]).keys()
    require(9000<=len(field)<=10000,'field pin or terrain seam unexpectedly changed')
    require(all((x,z) in field for path in paths for x,z,y in path[1:]),'authored route leaves additive surface')
    height={};surf={}; vox={};channels=set()
    line={(x,z):y-1 for p in paths for x,z,y in p}
    for x,z in sorted(field):
        p=x,z
        wd=min(section(p,TRUNK),section(p,BRAID))
        rib=section(p,ESCARPMENT)
        fraction=smooth((x-889)/82)
        along=1.3*sin((z-640)/22)+.8*sin((x+z)/17)
        terrace=70.7+2.5*fraction+along+3.6*smooth((1.7-rib)/1.7)
        down=5.5*smooth((2.1-wd)/2.1)
        natural=terrace-down+.58*sin((2*x-z)/11)
        d0,h0=min((hypot(x-u,z-v),y-1) for path in paths for u,v,y in path)
        h=round(h0+(natural-h0)*smooth((d0-1.45)/5.1))
        h=max(64,min(80,h))
        # Keep the centerlines exactly, and let the low rill splay show through
        # beside, not underneath, a dry west tread.
        h=line.get(p,h)
        height[p]=h
        if d0>2.6 and wd<1.15:
            channels.add(p)
            material='clay' if wd<.85 else 'terracotta'
        elif rib<1.22 and d0>2.0:
            material='basalt' if rib<.8 else 'andesite'
        elif d0<=1.5:
            material='tuff' if d0>.25 or fraction>.53 else 'polished_tuff'
        elif wd<1.8 or (x<914 and sin((z+x)/7)>.38):
            material='clay' if wd<1.38 else 'tuff'
        else:
            material='tuff' if sin(x*.13+z*.16)<.39 else 'andesite'
        surf[p]=material
    for (x,z),h in sorted(height.items()):
        material=surf[x,z]
        inner=min(height.get(n,h) for n in nb((x,z)))
        for y in range(min(h-5,inner-2),h+1):
            vox[x,y,z]=material if y==h else 'clay' if y>h-3 and material in ('clay','terracotta') else 'andesite' if y>h-4 else 'stone'
    stems=[]
    for x,z,n,lean in SHRUBS:
        pad={(x,z),(x+lean,z),(x+2*lean,z),(x+lean,z-1),(x+lean,z+1)}
        require(pad<=field and not pad&channels,f'woody pocket {(x,z)} off dry bank missing {pad-field}, wet {pad&channels}')
        require(all(hypot(x-u,z-v)>3.5 for path in paths for u,v,_ in path),'woody pocket occludes route')
        y=height[x,z]
        for k in range(1,n+1):vox[x,y+k,z]='spruce_log'
        for u,v in pad-{(x,z)}:
            require(height[u,v]<y+n,'floating or buried authored shrub canopy')
            vox[u,y+n,v]='spruce_leaves'
        vox[x,y+n+1,z]='spruce_leaves'
        stems.append((x,y+1,z))
    return vox,paths,height,channels,stems

def solve(old,new,paths,height,channels):
    stacks=defaultdict(dict)
    for (x,y,z),m in {**old,**new}.items():
        stacks[x,z][y]=m
    def footing(p):
        ys=stacks.get(p,{})
        tops=[y for y,m in ys.items() if m not in FOLIAGE and y+1 not in ys and y+2 not in ys]
        return max(tops)+1 if tops else None
    foot={p:v for p in stacks if (v:=footing(p)) is not None}
    def route_neighbors(p):
        x,z=p;y=foot[p]
        return [n for n in nb(p) if n in foot and abs(y-foot[n])<=1 and
          all(max(y,foot[n])+1 not in stacks[q] for q in (p,n))]
    for path in paths:
        require(all(foot.get((x,z))==y and all(k not in stacks[x,z] for k in range(y,y+3))
                    for x,z,y in path),'missing exact tread with clear 3-block envelope')
        require(all(b[:2] in route_neighbors(a[:2]) for a,b in zip(path,path[1:])),'unwalkable authored unit edge')
    contacts={(p,n) for p in height if p in foot for n in route_neighbors(p) if n not in height}
    for p,n in contacts:
        require(any(in_port(p,v[0]) and in_port(n,v[0]) for v in (WEST,EAST)),f'unplanned dry contact {p} → {n}')
    reach=connected(WEST[-1][::2],lambda p:[n for n in route_neighbors(p) if n in height])
    require(len(reach)>=8500 and all(w[1][::2] in reach for w in (WEST,EAST)),'insufficient connected walkable volume')
    require(set(paths[0])&set(paths[1])=={paths[0][-1]},'return options merge before lee saddle')
    return dict(walkable_new_columns=len(reach),dry_contact_edges=sorted(contacts),
                channel_column_count=len(channels),native_feet_stats=[dict(
                   authored_control_feet=control,steps=len(p)-1,peak_step=max(abs(a[2]-b[2]) for a,b in zip(p,p[1:])),
                   modeled_reverse=True,foot_profile=[(x,y,z) for x,z,y in p]) for p,control in zip(paths,(WEST,EAST))])

def patch(source,rawmask):
    rows={(i['cx'],i['cz']):[int(v,16) for v in i['rows']] for i in
          json.loads(gzip.decompress(rawmask))['realms']['zapdos']['chunks']}
    def own(x,z):
        return rows.get((x//16,z//16),[0]*16)[z%16] & (1<<(x%16))
    packets=records(source);old={}
    for i,p in packets.items():
        cx,cz=32+i%32,32+i//32
        if 50<=cx<=65 and 35<=cz<=47:
            old.update({(16*cx+x,y,16*cz+z):m.removeprefix('minecraft:') for (x,y,z),m in decode(p,cx,cz,REGION).items()})
    by_column=defaultdict(list)
    for (x,y,z),m in old.items():by_column[x,z].append((y,m))
    new,paths,height,channels,stems=make_terrain(by_column,own)
    require(not height.keys()&by_column.keys(),'old occupied column overlap')
    results=solve(old,new,paths,height,channels)
    additions=defaultdict(dict)
    for (x,y,z),m in new.items():
        additions[x//16,z//16][x%16,y,z%16]='minecraft:'+m
    patched=source; change=set()
    for (cx,cz),b in sorted(additions.items()):
        i=chunk_key(cx,cz)
        before=decode(packets[i],cx,cz,REGION) if i in packets else {}
        if i in packets:require(chunk_nbt(cx,cz,before)==payload(packets[i]),'unrecognized old chunk metadata')
        data=chunk_nbt(cx,cz,{**before,**b},persistent_spruce=True)
        actual=parse_chunk(data,cx,cz,persistent_spruce=True)
        require(actual=={**before,**b} and not before.keys()&b.keys(),'unexpected voxel difference')
        patched=write_region(patched,records(patched),i,data)
        change.add(i)
    final=records(patched)
    require(source[SECTOR:2*SECTOR]==patched[SECTOR:2*SECTOR],'timestamp drift')
    require({i for i in final if final[i]!=packets.get(i)}==change and packets.keys()<=final.keys(),'unrelated packet mutation')
    for (cx,cz),b in additions.items():
        i=chunk_key(cx,cz)
        before=decode(packets[i],cx,cz,REGION) if i in packets else {}
        require(parse_chunk(payload(final[i]),cx,cz,persistent_spruce=True)=={**before,**b},'region post-read differs')
    return patched,dict(**results,native_region=REGION,occupied_columns_changed=0,source_region_sha256=sha(source),
        candidate_region_sha256=sha(patched),new_columns=len(height),old_literal_untouched_chunks=len(packets.keys()-change),
        dirty_chunks=sorted(additions),added_chunks=len(final)-len(packets),added_blocks=len(new),
        material_counts=Counter(new.values()),stems=stems,known_witness_footprints=WITNESSES,
        no_fluids_or_runtime=True,full_world_or_client_verified=False),height,new

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('geometry','mask','server-jar','output','overlay','proof'):
        p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--java',required=True)
    a=p.parse_args()
    rawmask=a.mask.read_bytes()
    require(sha(rawmask)==MASK and sha(a.geometry.read_bytes())==BASE,'unreviewed terrain or reserve pin')
    with ZipFile(a.geometry) as z:
        receipt=json.loads(z.read('geometry-receipt.json'))
        old=z.read(REGION)
        require(sha(old)==receipt['regions'][REGION]['sha256'],'exact source region mismatch')
        new,details,_,_=patch(old,rawmask)
        row=receipt['regions'][REGION]
        row.update(sha256=sha(new),chunks=row['chunks']+details['added_chunks'],dry_blocks=row['dry_blocks']+details['added_blocks'])
        receipt['terrain_chunks']+=details['added_chunks']
        receipt['dry_blocks']+=details['added_blocks']
        receipt['dry_columns']+=details['new_columns']
        with ZipFile(a.output,'x') as out:
            for name in sorted(receipt['regions']):
                zip_item(out,name,new if name==REGION else z.read(name))
            zip_item(out,'geometry-receipt.json',dump(receipt))
            zip_item(out,'README.txt',b'Private dry Splitreed terrain candidate. No save, deployment, or activation.\n')
    audit(a.output,a.java,a.server_jar)
    details.update(schema='origins.private-splitreed-backwater.v1',candidate_geometry_sha256=sha(a.output.read_bytes()),
                   base_geometry_sha256=BASE,reserve_mask_sha256=MASK,official_offline_anvil=True)
    with ZipFile(a.overlay,'x') as out:
        zip_item(out,REGION,new)
        zip_item(out,'Splitreed-Backwater-Proof.json',dump(details))
    with a.proof.open('xb') as f:f.write(dump(details))

if __name__=='__main__':main()
