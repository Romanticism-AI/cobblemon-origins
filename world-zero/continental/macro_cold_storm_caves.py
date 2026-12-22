"""Two separately hand-shaped native cave/air niches in Articuno and Zapdos. OFF."""
from pathlib import Path
from argparse import ArgumentParser
from collections import Counter,defaultdict
from zipfile import ZipFile
import json,sys,numpy as np
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno','economy')]
from offline_anvil import parse_chunk,chunk_nbt
from macro_native_landmass_build import records,payload,encode,rebuild,zip_item,h,need,raw_states,region
BASE='dcc5d17d8b53bb4549a5f59899e5e07e9d8833e19f477cb1f9fcf095494d5de0'
OLD='3a2d1b8e4192121a1d121a8d27169aef06af604a35e7d5f43096cc4795ab7434'
TOP='bda1f9cf2eea194005b05370c8f5055751dca7cac42b2cf0ca03a1d2234aaef8'
SITES={
 'Iceglass Echo Cavern':{'realm':'articuno','basin':8,'root':'F032','level':6,'center':(-2063,-1956),'floor':167,'rows':((1,-1,1),(2,-1,1),(3,-2,1),(4,-2,2),(5,-2,2),(6,-3,2),(7,-3,3),(8,-3,3),(9,-4,3),(10,-4,4),(11,-4,4),(12,-5,4),(13,-5,5),(14,-4,5),(15,-3,4),(16,-1,3)),'bed':(13,0),'observer':(8,0),'airHeight':4},
 'Thunderhead Siltvault':{'realm':'zapdos','basin':11,'root':'F043','level':8,'center':(1933,-419),'floor':76,'rows':((1,0,1),(2,0,1),(3,-1,1),(4,-1,1),(5,-1,2),(6,-1,2),(7,0,3),(8,1,4),(9,1,5),(10,0,5),(11,-1,5),(12,-1,4),(13,-2,4),(14,-2,3),(15,-1,2),(16,0,1)),'bed':(12,2),'observer':(7,2),'airHeight':3}
}
D4=((1,0),(-1,0),(0,1),(0,-1))
def plan(raster,relief):
 a=np.load(raster);T=a['height'];X,Z=map(int,a['offset']);edits={};result={}
 for name,s in SITES.items():
    cx,cz=s['center'];Y=s['floor'];d=np.load(relief/(s['realm']+'.npz'));H=d['height'];B=d['bottom'];R=d['reachable'];K=d['basin'];oX,oZ=map(int,d['offset']);f={(cx-i,cz+z) for i,a,b in s['rows'] for z in range(a,b+1)};roof=0;openroof=0
    for x,z in f:
        t=int(T[z-Z,x-X]);bot=int(B[z-oZ,x-oX]);need(R[z-oZ,x-oX] and K[z-oZ,x-oX]==s['basin'] and t==H[z-oZ,x-oX] and bot<=Y<=t,'actual new cave floor/root outside intact macro '+name)
        i=cx-x;dz=z-cz
        # Cold cavern has tall eroded central vault; storm drainage
        # remains low, narrow and bends to a dark silt pocket.
        if s['realm']=='articuno':ceil=Y+3 if i<7 else Y+4 if i<11 else Y+5 if abs(dz)<=2 else Y+3
        else:ceil=Y+2 if i<5 else Y+3 if i<10 else Y+4 if abs(dz-2)<=1 else Y+3
        # Ensure grounded floor/air and actual ceiling where the ridge
        # thickness allows; open native mouth otherwise.
        for y in range(Y+1,min(ceil,t)+1):edits[x,y,z]=None
        if t>ceil:
            roof+=1;edits[x,ceil+1,z]='minecraft:packed_ice' if s['realm']=='articuno' and (x+z)%4 else 'minecraft:andesite' if s['realm']=='articuno' else 'minecraft:tuff'
        else:openroof+=1
        edits[x,Y,z]='minecraft:andesite' if s['realm']=='articuno' and (x+z)%5<3 else 'minecraft:calcite' if s['realm']=='articuno' else 'minecraft:clay' if (x+2*z)%5<3 else 'minecraft:tuff'
        for dx,dz0 in D4:
            xx,zz=x+dx,z+dz0
            if (xx,zz) in f:continue
            bt,tt=int(B[zz-oZ,xx-oX]),int(T[zz-Z,xx-X]);need(tt==H[zz-oZ,xx-oX],'native cave wall intersects later canopy')
            for y in range(Y+1,min(ceil+1,tt)+1):
                if bt<=y:edits[xx,y,zz]='minecraft:calcite' if s['realm']=='articuno' and y<=Y+2 else 'minecraft:packed_ice' if s['realm']=='articuno' else 'minecraft:clay' if y==Y+1 else 'minecraft:andesite'
    bed=(cx-s['bed'][0],Y+1,cz+s['bed'][1]);obs=(cx-s['observer'][0],Y+1,cz+s['observer'][1]);result[name]={**s,'actualFootColumns':sorted(f),'roofedColumns':roof,'openMouthColumns':openroof,'bedFeet':bed,'observerFeet':obs,'exitFeet':(cx,Y+1,cz),'runtimeActivated':False}
 return edits,result
def build(base,old,raster,relief,out):
 need(tuple(h(p.read_bytes()) for p in (base,old,raster))==(BASE,OLD,TOP),'wrong exact cave host source');edits,sites=plan(raster,relief);by=defaultdict(lambda:defaultdict(dict))
 for (x,y,z),m in edits.items():cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=m
 proof={};count=Counter()
 with ZipFile(base) as a,ZipFile(old) as o,ZipFile(out,'x') as dst:
  meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions']
  for n in sorted(rows):
   orig=a.read(n)
   if n not in by:zip_item(dst,n,orig);continue
   p=records(orig);op=records(o.read(n)) if n in o.namelist() else {};pack=dict(p);rx,rz=map(int,n[9:-4].split('.'));local=Counter()
   for i,j in by[n].items():
    need(i in p and i not in op,'cave touches earlier mixed packet');cx,cz=rx*32+i%32,rz*32+i//32;opts={'macro_woodland':True,'macro_habitat_sources':True,'moltres_cool_sources':True};before=parse_chunk(payload(p[i]),cx,cz,extra_dry=frozenset({'moss_block'}),**opts);after=dict(before)
    for k,m in j.items():
     need(k in before,'cave modification outside actual prior solid')
     if m==before[k]:continue
     if m is None:del after[k];local['dryRemoved']+=1
     else:after[k]=m;local['dryMaterialChanged']+=1
    pack[i]=encode(chunk_nbt(cx,cz,after,**opts));u,v=raw_states(p[i]),raw_states(pack[i]);need({k for k in u.keys()|v.keys() if u.get(k)!=v.get(k)}=={k for k in j if before.get(k)!=after.get(k)},'cave raw native change mismatch')
   raw=rebuild(orig,pack);need(records(raw)==pack,'cave native region roundtrip');rows[n]['sha256']=h(raw);rows[n]['dry_blocks']-=local['dryRemoved'];zip_item(dst,n,raw);proof[n]={'packets':sorted(by[n]),'sourceRegion':h(orig),'targetRegion':h(raw),**local};count.update(local)
  meta['dry_blocks']-=count['dryRemoved'];rec={'schema':'origins/macro-cold-storm-caves/1','base':BASE,'sites':sites,'regions':proof,'changes':dict(count),'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False};meta['composition']['macroColdStormCaves']=rec;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF two native dry cave ecology niches; no aerial spawn/flight activation.\n')
 return {'archive':h(out.read_bytes()),**rec}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('base','old','raster','relief','out'):p.add_argument(k,type=Path)
 print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
