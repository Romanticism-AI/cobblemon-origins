"""Actual hand-authored abandoned neutral Archive courtyard, OFF."""
from pathlib import Path
from argparse import ArgumentParser
from zipfile import ZipFile
from collections import defaultdict,Counter
import json,sys,numpy as np,math
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno','economy')]
from offline_anvil import parse_chunk,chunk_nbt
from macro_native_landmass_build import records,payload,encode,rebuild,zip_item,h,need,raw_states,region
BASE='2aca6eb40abc98bb9ddaed5fa79a6748c18ec92f43ea9b4eb9db1eab437cd876'
PRENEUTRAL='44766ea14b1a948dbd8378a1b73028ccaa632ffc033fb3b8ce38fda576958d39'
TOP='b7d94c7e22b8afd57773963888a2ff0a664669d90588ad7e2b9a1b2cf0eef162'
CENTER=(42,-5)
# Distinct architecture: surviving south entrance portico, low reading
# courtyard, broken west colonnade and collapsed eastern wing.
def plan(raster,relief):
    d=np.load(raster);T=d['height'];X,Z=map(int,d['offset']);q=np.load(relief);R=q['reachable'];B=q['basin'];cx,cz=CENTER
    def top(x,z):return int(T[z-Z,x-X])
    def ok(x,z):return R[z-Z,x-X] and B[z-Z,x-X]==3
    caps={};added={};root=set()
    def cap(x,z,m):
        x+=cx;z+=cz;need(ok(x,z),'Archive floor outside actual reachable neutral');caps[x,top(x,z),z]='minecraft:'+m
    def place(x,y,z,m):
        x+=cx;z+=cz;need(ok(x,z) and y>top(x,z),'Archive structure intersects native soil');added[x,y,z]='minecraft:'+m
        if y==top(x,z)+1:root.add((x,z))
    def pillar(x,z,height,body='stone_bricks'):
        for dx in (0,1):
            for dz in (0,1):
                y=top(cx+x+dx,cz+z+dz)
                for k in range(1,height+1):place(x+dx,y+k,z+dz,'tuff_bricks' if k==1 else 'polished_tuff' if k==height else body)
    # Damaged concentric rectangular-elliptical paving, no structure fill
    # across the main south-north walkable axis.
    for z in range(-14,15):
        for x in range(-17,18):
            r2=x*x/17**2+z*z/14**2
            if r2>1+.04*math.sin(x*.6+z*.4):continue
            if r2>.76 and (x+z)%13 not in (0,1):m='stone_bricks'
            elif r2>.59:m='polished_tuff' if (x+2*z)%7<4 else 'moss_block'
            elif abs(x)<=2 or abs(z)<=1:m='polished_tuff' if (x-z)%9 else 'tuff'
            elif abs(x)<8 and abs(z)<7:m='andesite' if (x//2+z//2)%4 else 'stone'
            else:m='moss_block' if math.sin(x*.6+z*.3)>.35 else 'tuff'
            cap(x,z,m)
    # West wing two broken wall runs, eroded buttresses.
    for z,heights in [(-8,[5,6,6,4]),(-7,[5,6,5,4]),(-6,[4,5,3,2]),(3,[3,4,4]),(4,[4,6,5]),(5,[5,6,6]),(6,[5,5,4])]:
        for k,h0 in enumerate(heights):
            x=-14+k;Y=top(cx+x,cz+z)
            for y in range(1,h0+1):place(x,Y+y,z,'tuff_bricks' if y<3 else 'stone_bricks' if (x+z+y)%5 else 'andesite')
    # East reading wing, separate fragments with a walkable break.
    for z,h0 in [(-9,5),(-8,6),(-7,6),(-6,5),(-5,4),(3,2),(4,3),(5,3),(6,4),(7,4)]:
        for x in (12,13):
            Y=top(cx+x,cz+z)
            for y in range(1,h0+1):place(x,Y+y,z,'stone_bricks' if y>1 else 'tuff_bricks')
    # South portico paired pillars and surviving heavy entablature.
    pillar(-7,9,7);pillar(5,9,7);pillar(-12,-1,5,'tuff_bricks');pillar(10,-1,3,'tuff_bricks')
    Y=top(cx-7,cz+9)+7
    for x in range(-6,7):
        for z in (9,10):
            place(x,Y,z,'stone_bricks');place(x,Y+1,z,'polished_tuff')
    # Northern archive wall stubs; open central break, displaced lintel
    # fragment in the east courtyard, not a second enclosed dungeon.
    pillar(-8,-11,6);pillar(-2,-11,4);pillar(5,-11,5)
    for x in range(-7,-1):
        Y=top(cx+x,cz-10)
        for k in range(1,4 if x<-4 else 3):place(x,Y+k,-10,'tuff_bricks')
    for x,z,m in [(7,4,'stone_bricks'),(8,4,'stone_bricks'),(9,4,'polished_tuff'),(9,5,'tuff_bricks'),(-7,-5,'andesite'),(-8,-5,'stone_bricks'),(-8,-4,'tuff_bricks')]:place(x,top(cx+x,cz+z)+1,z,m)
    # Small reading dais (one block high), not a shrine or gameplay altar.
    for x in range(-2,3):
        for z in range(-2,2):
            if abs(x)+abs(z)>3:continue
            place(x,top(cx+x,cz+z)+1,z,'polished_tuff' if abs(x)+abs(z)<2 else 'stone_bricks')
    return caps,added,root
def build(base,old,raster,relief,out):
    need(tuple(h(p.read_bytes()) for p in (base,old,raster))==(BASE,PRENEUTRAL,TOP),'wrong exact neutral Archive source');caps,added,root=plan(raster,relief);by=defaultdict(lambda:defaultdict(dict))
    for (x,y,z),m in (caps|added).items():cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=m
    proof={};count=Counter()
    with ZipFile(base) as a,ZipFile(old) as o,ZipFile(out,'x') as dst:
        meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions']
        for n in sorted(rows):
            orig=a.read(n)
            if n not in by:zip_item(dst,n,orig);continue
            p=records(orig);op=records(o.read(n)) if n in o.namelist() else {};pack=dict(p);rx,rz=map(int,n[9:-4].split('.'));local=Counter()
            for i,j in by[n].items():
                need(i in p and i not in op,'neutral architecture touches prior macro/old mixed packet');cx,cz=rx*32+i%32,rz*32+i//32;before=parse_chunk(payload(p[i]),cx,cz,extra_dry=frozenset({'moss_block'}));after=dict(before)
                for k,m in j.items():
                    world=(cx*16+k[0],k[1],cz*16+k[2]);need((k in before)==(world in caps),'neutral architecture occupancy mismatch')
                    if before.get(k)==m:continue
                    local['surfaceRecolored' if k in before else 'nativeAddedBlocks']+=1;after[k]=m
                pack[i]=encode(chunk_nbt(cx,cz,after));u,v=raw_states(p[i]),raw_states(pack[i]);need({k for k in u.keys()|v.keys() if u.get(k)!=v.get(k)}=={k for k in j if before.get(k)!=after.get(k)},'neutral architecture changes other raw state')
            native=rebuild(orig,pack);need(records(native)==pack,'native Archive packet roundtrip');rows[n]['sha256']=h(native);rows[n]['dry_blocks']+=local['nativeAddedBlocks'];zip_item(dst,n,native);proof[n]={'packets':sorted(by[n]),'sourceRegion':h(orig),'targetRegion':h(native),**local};count.update(local)
        meta['dry_blocks']+=count['nativeAddedBlocks'];rec={'schema':'origins/neutral-archive-architecture/1','base':BASE,'name':'Broken Index Court','centerXZ':CENTER,'rootColumns':sorted(root),'regions':proof,'changes':dict(count),'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False};meta['composition']['neutralArchiveArchitecture']=rec;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF Broken Index Court neutral Archive ruins; no new gameplay or repin.\n')
    return {'archive':h(out.read_bytes()),**rec}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','old','raster','relief','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
