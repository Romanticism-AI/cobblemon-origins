"""Hand-laid Emberwell Firecourt sanctuary setting; no arrival/runtime edits."""
from argparse import ArgumentParser
from collections import deque,Counter
from pathlib import Path
from zipfile import ZipFile
import json

from articuno_moraine_ecology import OLD,digest,OPTS
from zapdos_ecological_surface import need,records,payload,encode,rebuild_region,zip_item
from offline_anvil import parse_chunk,chunk_nbt
from windfold_stormfern_survey import clear,walking
from emberwell_cistern_throat import exact_walk

PARENT='dc8ccb543626136507ac9403d214562c9cf941ead43c07bb33d749327827d818'
ORIGINAL_REGION='b9c32ae23f41e8f6c9a9d253a229f5dfe4eec22d38f23360680ec32c5abf62ef'
REGION='region/r.-2.1.mca'
PAD=(-896,104,673);GATE=(-896,101,640)
WELL=(-896,104,690);LOOKOUT=(-883,104,665)
FORECOURT=(-896,104,678)
WINDOW=(-935,621,-854,723)
# Layered 1–3 block original masonry course. One rear wedge is
# deliberately higher than the other. The rest of the surround remains
# low enough not to swallow Firecrest in the old reverse Cistern view.
FAN=((-923,-917,699,710,103,108),(-916,-911,694,708,104,110),
     (-910,-906,694,712,104,109),(-905,-900,694,713,105,108),
     (-899,-893,693,715,105,108),(-892,-885,694,713,104,108),
     (-884,-878,695,709,104,107),(-877,-870,699,706,104,105))
PANEL_HEIGHT=(105,106,107,109,110,111,112,113,114,114,114,114,114,
              114,114,114,114,114,113,112,111,110,109,107,106,105)
NEIGHBORS=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))

def xyz(i): return -64+i%32,32+i//32

def packet(i,p):
    return parse_chunk(payload(p),*xyz(i),**OPTS)

def read(chunks,window=WINDOW):
    A,B,C,D=window;out={}
    for i,p in chunks.items():
        cx,cz=xyz(i)
        if cx*16+15<A or cx*16>C or cz*16+15<B or cz*16>D:continue
        for (x,y,z),m in packet(i,p).items():
            a,b=16*cx+x,16*cz+z
            if A<=a<=C and B<=b<=D:out[a,y,b]=m
    return out

def layout(old):
    delta={};styles={}
    def put(x,y,z,m,family):
        p=x,y,z
        if p in old:return
        delta[p]='minecraft:'+m;styles[p]=family
    # Ash-core apron, attached below the court. Irregular rows and rock
    # drops are hand spaced rather than square rim walls. No landmark
    # floats in the open behind the historical south edge.
    for x0,x1,z0,z1,heel,crest in FAN:
        for x in range(x0,x1+1):
            zo=z0+((x-x0+2)//4%2);end=z1-min(3,abs(x-(x0+x1)//2)//3)
            for z in range(zo,end+1):
                k=min(z-zo,end-z)
                H=heel+min(max(0,k-1),crest-heel)
                if z>706:H-=min(5,(z-706)//2)
                for y in range(95,H+1):
                    mat='basalt' if y<101 else ('tuff' if y>=H-1 and (x*4+z*3)%9<4 else 'andesite')
                    put(x,y,z,mat,'settled ash and escarpment footing')
    # Low plinth closes the false door, no erasure of the bird relief.
    # The two ends wrap back into the real wall in reclaimed ruin fabric.
    for z,x0,x1,H in ((692,-900,-892,106),(693,-901,-891,107),
                      (694,-903,-889,107),(695,-907,-886,106)):
        for x in range(x0,x1+1):
            for y in range(101,H+1):
                mat='polished_tuff' if y==H else ('tuff_bricks' if y>=104 else 'blackstone')
                put(x,y,z,mat,'votive altar plinth')
    # Slightly folded sanctuary wall, not a plane or a facade doorway.
    # Pale warm dressed stone gives the installed bird its own silhouette.
    for k,H in enumerate(PANEL_HEIGHT):
        x=-908+k
        z=693+min(3,abs(x+896)//4)
        for zz in (z,z+1):
            for y in range(106,H+1):
                mat=('polished_tuff' if y==H or (y in (109,112) and abs(x+896)<11) else
                     ('tuff_bricks' if zz==z+1 or abs(x+896)>10 else ('polished_diorite' if y>=107 else 'tuff')))
                put(x,y,zz,mat,'recessed altar backing')
    # Dark wing-wall coping and stone rubble returns lower outward. No
    # battlements or sentry posts; nested antique masonry retains the ash.
    for rows in (((-913,693,108),(-914,694,109),(-915,695,109),(-916,696,109),(-917,698,108),(-918,700,107)),
                 ((-879,694,108),(-878,695,108),(-877,697,107),(-876,699,106),(-875,701,105))):
        for x,z,H in rows:
            for zz in (z,z+1,z+2):
                for y in range(102,H+1):
                    put(x,y,zz,'blackstone' if y==H else ('tuff_bricks' if y>=105 else 'basalt'),'broken retaining wing')
    # Low foundation toes bind both ends to the remaining volcanic
    # embankment. Kept exterior to the existing court/side service route.
    for x,z,W,D,H in ((-913,693,3,3,105),(-911,691,2,2,104),(-881,695,3,4,105),(-883,693,2,3,104)):
        for a in range(-W,W+1):
            for b in range(0,D+1):
                if a*a+b*b>W*W+2:continue
                for y in range(98,H+1):
                    put(x+a,y,z+b,'andesite' if y==H else 'basalt','outer weathered toe')
    # Explicitly connect each architectural cube through new matter to
    # original bank faces, not just geometrically touching the image.
    seeded={p for p in delta if any((p[0]+a,p[1]+b,p[2]+c) in old for a,b,c in NEIGHBORS)}
    q=deque(seeded);rooted=set(seeded)
    while q:
        x,y,z=q.popleft()
        for a,b,c in NEIGHBORS:
            p=x+a,y+b,z+c
            if p in delta and p not in rooted:rooted.add(p);q.append(p)
    need(rooted==delta.keys(),'Loose stone in Emberwell rendering candidate')
    need(all(x<-898 or x>-894 or z<671 or z>675 for x,y,z in delta),'Arrival pad modified')
    return delta,Counter(styles.values()),len(seeded)

def build(original,parent,out):
    need((digest(original.read_bytes()),digest(parent.read_bytes()))==(OLD,PARENT),'Wrong exact Emberwell world geometry')
    with ZipFile(original) as g,ZipFile(parent) as p:
        raw=p.read(REGION);need(raw==g.read(REGION) and digest(raw)==ORIGINAL_REGION,'Only canonical homeland region accepted')
        prior=records(raw);old=read(prior);delta,styles,seed=layout(old)
        bins={}
        for (x,y,z),m in delta.items():bins.setdefault(x//16%32+32*(z//16%32),{})[x%16,y,z%16]=m
        dst=dict(prior)
        for i,values in sorted(bins.items()):
            oldp=packet(i,prior[i]) if i in prior else {}
            need(not oldp.keys()&values.keys(),'Old sanctuary voxel overwritten')
            state=oldp|values;nbt=chunk_nbt(*xyz(i),state,persistent_spruce=True,wetland_plants=True)
            need(parse_chunk(nbt,*xyz(i),**OPTS)==state,'Native arena packet changed old voxel')
            dst[i]=encode(nbt)
        new=rebuild_region(raw,dst)
        need(records(new)==dst and read(dst)==old|delta,'Native source preservation failed')
        af=old|delta
        base_stances=exact_walk(read(prior,(-1024,512,-513,1023)))
        next_stances=exact_walk(read(dst,(-1024,512,-513,1023)))
        need(base_stances==next_stances,'Unmarked prior stance or native shortest court distance changed')
        walk={}
        for end in (GATE,WELL,LOOKOUT):
            walk[str(end)]=len(walking(af,PAD,end))-1
            need(walk[str(end)]==len(walking(old,PAD,end))-1,'Original court service or gate distance changed')
        need(walk[str(GATE)]==33,'Existing 33-step north gate route changed')
        for x in range(-898,-893):
            for z in range(671,676):
                need(af[x,103,z]=='minecraft:polished_tuff' and all(clear(af,(x,y,z)) for y in range(104,108)),'Canonical pad clearance changed')
        meta=json.loads(p.read('geometry-receipt.json'));r=meta['regions'];r[REGION]['sha256']=digest(new)
        r[REGION]['dry_blocks']+=len(delta);meta['dry_blocks']+=len(delta)
        r[REGION]['chunks']+=len(dst)-len(prior);meta['terrain_chunks']+=len(dst)-len(prior)
        proof={'parent':PARENT,'region':REGION,'sourceRegion':ORIGINAL_REGION,
             'nativeAdditions':len(delta),'affectedPackets':len(bins),'newPackets':len(dst)-len(prior),
             'oldMasonryContactVoxels':seed,'authoredFamilies':dict(styles),'oldVoxelsAltered':0,
             'spawn':PAD,'spawnYaw':0,'headroom':4,'sameExistingReachableStancesInRegion':len(base_stances),'oldServiceAndGateDistances':walk,
             'waterOrFireAdded':False,'nativeClient':False,'visualApproval':False,'runtimeEnabled':False}
        meta['composition']['emberwellFirecourt']=proof
        with ZipFile(out,'x') as z:
            for n,item in sorted(r.items()):
                v=new if n==REGION else p.read(n);need(digest(v)==item['sha256'],'Other realm or existing map area changed')
                zip_item(z,n,v)
            zip_item(z,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'Emberwell Firecourt native terrain only. Not a save, no runtime or respawn edit.\n')
    return {**proof,'sha256':digest(out.read_bytes())}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('original','parent','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
