"""Actual distinct native Thunderhead shelter and Fulgar haul brow ecology, OFF."""
from pathlib import Path
from argparse import ArgumentParser
from collections import Counter,defaultdict
from zipfile import ZipFile
import json,sys,numpy as np,math
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno','economy')]
from offline_anvil import parse_chunk,chunk_nbt
from macro_woodland import tree
from macro_native_landmass_build import records,payload,encode,rebuild,zip_item,h,need,raw_states,region
BASE='8fff88301c74eedfb6d8386ec92e5dd63e080c39b172af67d9fd5d861245d316'
OLD='3a2d1b8e4192121a1d121a8d27169aef06af604a35e7d5f43096cc4795ab7434'
TOP='3b378642465eadddc5a31021f2d4f133a5e54632bc3b4a31986a527d8b238f6b'
SITES={'Thunderhead Weatherhouse':{'center':(1767,-677),'basin':11,'roots':{'F040':{'level':10,'bed':(-4,-3),'observer':(-4,3)},'F041':{'level':7,'bed':(6,-3),'observer':(6,3)}},'role':'abandoned storm shelter and ruined wind-monitoring chamber'},'Fulgar Haul Gantry':{'center':(2518,247),'basin':9,'roots':{'F047':{'level':6,'bed':(0,0),'observer':(6,4)}},'role':'weathered loading brow with magnetic copper balance frame'}}
def plan(raster,relief):
 a=np.load(raster);T=a['height'];X,Z=map(int,a['offset']);d=np.load(relief);H=d['height'];R=d['reachable'];B=d['basin'];oX,oZ=map(int,d['offset']);caps={};added={};report={}
 for name,s in SITES.items():
    cx,cz=s['center'];base=int(T[cz-Z,cx-X]);roots=set()
    def top(dx,dz):return int(T[cz+dz-Z,cx+dx-X])
    def ok(dx,dz):
        x,z=cx+dx,cz+dz;return R[z-oZ,x-oX] and B[z-oZ,x-oX]==s['basin'] and T[z-Z,x-X]==H[z-oZ,x-oX]
    def cap(dx,dz,m):
        need(ok(dx,dz),'native shelter terrain occupied');caps[cx+dx,top(dx,dz),cz+dz]='minecraft:'+m
    def block(dx,Y,dz,m):
        need(ok(dx,dz) and Y>top(dx,dz),'native shelter intersects existing terrain');p=cx+dx,Y,cz+dz;added[p]='minecraft:'+m
        if Y==top(dx,dz)+1:roots.add((p[0],p[2]))
    def col(x,z,h,m='stone_bricks'):
        t=top(x,z)
        for y in range(t+1,base+h+1):block(x,y,z,'blackstone' if y==t+1 else 'tuff_bricks' if y==t+2 else 'andesite' if y==base+3 else m)
    if name.startswith('Thunderhead'):
        # Main ruined weatherhouse: west sheltered room and disused east
        # annex separated by broken partition; broad central south entry.
        for z in range(-10,11):
            for x in range(-13,14):
                if abs(x)+abs(z)>19:continue
                cap(x,z,'moss_block' if abs(x)>9 and math.sin(x*.4+z*.7)>.1 else 'polished_tuff' if abs(x)<=1 else 'stone_bricks' if abs(x)>=7 and (x+z)%5<2 else 'andesite')
        # North and flank wall courses; deliberate breaks and doorways.
        for x in range(-10,11):
            h=6 if x< -2 else 5 if x<5 else 4
            if x in (-1,0,8):h-=2
            col(x,-8,h,'stone_bricks' if x<2 else 'tuff_bricks')
        for z in range(-7,5):
            if z in (1,2):continue
            col(-10,z,5 if z<0 else 4,'tuff_bricks')
            if z not in (0,1,2):col(10,z,4 if z<0 else 3,'stone_bricks')
        for z in (-7,-6,-5,-4):
            col(1,z,4,'tuff_bricks')
        for x,z,h in [(-10,5,6),(-8,5,6),(-2,5,6),(2,5,5),(8,5,4),(10,5,5)]:
            col(x,z,h);block(x,base+h+1,z,'polished_tuff')
        # Asymmetric surviving roofs rooted to rear/flanks. West room
        # high enough for static aerial review; central roof collapsed.
        for z in range(-7,2):
            for x in range(-9,-2):
                if z>=-1 and x>=-5 or (x,z) in ((-8,-4),(-7,-4),(-8,-3)):continue
                block(x,base+6,z,'stone_bricks' if z%3 else 'polished_tuff')
        for z in range(-7,-2):
            for x in range(4,10):
                if (x,z) in ((4,-3),(5,-3)):continue
                block(x,base+5,z,'tuff_bricks')
        # One weather vane fragment supported by north wall, no metal
        # machine runtime; copper inlay and surviving stone rain ledge.
        for y in range(base+7,base+10):block(-7,y,-8,'stone_bricks')
        for x in range(-9,-4):block(x,base+9,-8,'copper_block' if x in (-7,-6) else 'polished_tuff')
        for x,z in [(8,7),(9,7),(-8,7),(-9,7),(-9,8)]:block(x,top(x,z)+1,z,'stone_bricks')
        # Surviving west portico steps connect two front pillars,
        # with a broken upper span and distinctive copper vane behind.
        for x,z,h in [(-8,5,6),(-2,5,6),(2,5,5),(8,5,4)]:
            for ox in (-1,1):block(x+ox,base+h-1,z,'polished_tuff')
        for x,yy in [(-7,base+6),(-6,base+7),(-5,base+7),(-4,base+6),(-3,base+6)]:
            block(x,yy,5,'stone_bricks');block(x,yy+1,5,'polished_tuff')
        for x,z in [(-9,6),(-10,6),(-10,7),(9,6),(10,7),(11,7)]:block(x,top(x,z)+1,z,'tuff_bricks')
        # Native copper/andesite dial remnant on north exterior.
        for x,z,m in [(-8,-6,'copper_block'),(-7,-6,'polished_tuff'),(-6,-6,'copper_block'),(-7,-5,'blackstone')]:cap(x,z,m)

    else:
        # Open high haul brow: two unequal root footings, tilted broken
        # beam and copper balance marker, distinct from temple pillars.
        for z in range(-10,11):
            for x in range(-12,13):
                if x*x/12**2+z*z/10**2>1:continue
                cap(x,z,'polished_tuff' if abs(x)<=2 else 'tuff' if abs(z)<5 else 'andesite')
        for x,z,h in [(-8,-4,7),(-7,-4,7),(-8,-3,7),(-7,-3,7),(5,-4,5),(6,-4,5),(5,-3,5),(6,-3,5)]:
            col(x,z,h,'stone_bricks')
        for x in range(-7,0):
            block(x,base+7,-4,'dark_oak_planks')
            if x<-4:block(x,base+8,-4,'dark_oak_planks')
        for x in range(1,6):block(x,base+5,-4,'dark_oak_planks')
        for y in range(base+4,base+8):block(-4,y,-4,'copper_block' if y==base+5 else 'dark_oak_planks')
        for x,z,h in [(-11,-7,4),(-10,-7,5),(-10,-6,4),(9,3,3),(10,3,4),(10,4,3)]:col(x,z,h,'andesite')
        # Differentiated pulley footings, real stepped capitals and
        # rust-colored suspended counterweight.
        for x,z,h in [(-8,-4,7),(5,-4,5)]:
            for xx in (x-1,x+2):
                for zz in (z,z+1):
                    block(xx,base+h-1,zz,'polished_tuff')
                    if h>5:block(xx,base+2,zz,'tuff_bricks');block(xx,top(xx,zz)+1,zz,'stone_bricks')
        for x in (-5,-4,-3):
            block(x,base+4,-4,'copper_block');block(x,base+3,-4,'dark_oak_planks')
        for z in range(-8,9):
            cap(-2,z,'stone_bricks');cap(2,z,'stone_bricks')

    trees=[]
    for dx,dz,var in [(-18,-14,8),(-21,-4,32),(-19,7,17),(-14,16,21),(-4,-16,44),(8,-18,15),(18,-14,6),(21,-4,29),(20,9,36),(12,17,11)]:
        x,z=cx+dx,cz+dz
        if not ok(dx,dz):continue
        Y=top(dx,dz);shape=tree('oak',x,Y,z,var)
        if not all(ok(xx-cx,zz-cz) and yy>top(xx-cx,zz-cz) and ((xx,zz)==(x,z) or yy>=top(xx-cx,zz-cz)+4) and p not in added for p in shape for xx,yy,zz in (p,)):continue
        added.update(shape);roots.add((x,z));trees.append([x,Y,z,var])
        for a in range(-3,4):
            for b in range(-3,4):
                if a*a+b*b<10 and ok(dx+a,dz+b):cap(dx+a,dz+b,'moss_block')
    sites={}
    for root,v in s['roots'].items():
        pts={}
        for key in ('bed','observer'):
            dx,dz=v[key];pts[key]=(cx+dx,top(dx,dz)+1,cz+dz)
        sites[root]={'level':v['level'],**pts,'runtimeActivated':False,'aerialApproval':False}
    report[name]={**s,'actualRootColumns':sorted(roots),'nativeOakTrees':trees,'candidateStaticSites':sites}
 return caps,added,report
def build(base,old,raster,relief,out):
 need(tuple(h(p.read_bytes()) for p in (base,old,raster))==(BASE,OLD,TOP),'wrong exact storm shelter source');caps,added,sites=plan(raster,relief);by=defaultdict(lambda:defaultdict(dict))
 for (x,y,z),m in (caps|added).items():cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=m
 proof={};total=Counter()
 with ZipFile(base) as a,ZipFile(old) as o,ZipFile(out,'x') as dst:
  meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions']
  for n in sorted(rows):
   orig=a.read(n)
   if n not in by:zip_item(dst,n,orig);continue
   p=records(orig);op=records(o.read(n)) if n in o.namelist() else {};pack=dict(p);rx,rz=map(int,n[9:-4].split('.'));local=Counter()
   for i,j in by[n].items():
    need(i in p and i not in op,'storm shelter touches old mixed packet');cx,cz=rx*32+i%32,rz*32+i//32;opts={'macro_woodland':True,'macro_habitat_sources':True,'moltres_cool_sources':True};before=parse_chunk(payload(p[i]),cx,cz,extra_dry=frozenset({'moss_block'}),**opts);after=dict(before)
    for q,m in j.items():
     world=(cx*16+q[0],q[1],cz*16+q[2]);need((q in before)==(world in caps),'native storm shelter prior occupancy mismatch')
     if before.get(q)==m:continue
     local['surfaceRecolored' if q in before else 'nativeAddedBlocks']+=1;after[q]=m
    pack[i]=encode(chunk_nbt(cx,cz,after,**opts));u,v=raw_states(p[i]),raw_states(pack[i]);need({k for k in u.keys()|v.keys() if u.get(k)!=v.get(k)}=={k for k in j if before.get(k)!=after.get(k)},'unexpected native storm shelter edits')
   raw=rebuild(orig,pack);need(records(raw)==pack,'storm shelter packet roundtrip');rows[n]['sha256']=h(raw);rows[n]['dry_blocks']+=local['nativeAddedBlocks'];zip_item(dst,n,raw);proof[n]={'packets':sorted(by[n]),'sourceRegion':h(orig),'targetRegion':h(raw),**local};total.update(local)
  meta['dry_blocks']+=total['nativeAddedBlocks'];rec={'schema':'origins/zapdos-storm-shelter-landmarks/1','base':BASE,'sites':sites,'regions':proof,'changes':dict(total),'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False};meta['composition']['zapdosStormShelterLandmarks']=rec;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF native Zapdos weatherhouse and haul gantry; no aerial gameplay or authority.\n')
 return {'archive':h(out.read_bytes()),**rec}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('base','old','raster','relief','out'):p.add_argument(k,type=Path)
 print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
