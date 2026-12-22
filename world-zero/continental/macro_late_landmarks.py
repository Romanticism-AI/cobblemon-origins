"""Four hand-raster actual late macro habitats, native rooted landmarks OFF."""
from pathlib import Path
from argparse import ArgumentParser
from collections import Counter,defaultdict
from zipfile import ZipFile
import json,sys,numpy as np
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno','economy')]
from offline_anvil import parse_chunk,chunk_nbt
from macro_native_landmass_build import records,payload,encode,rebuild,zip_item,h,need,raw_states,region
BASE='60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba'
OLD='3a2d1b8e4192121a1d121a8d27169aef06af604a35e7d5f43096cc4795ab7434'
TOP='e5f600f4bc52f5efca833e762f041060911fec1b9d533532a9f1ba1dff1c33fc'
# Explicit separate terrain identity. Local cap edits follow irregular
# strips and the natural top; all stone masses are actual grounded volumes.
SITES={
 'Whisperice Teeth':{'realm':'articuno','level':9,'root':'F015','center':(-1698,-2528),'basin':9,'bed':(0,0),'observer':(7,3),'shape':((-8,-5,5),(-7,-7,7),(-6,-8,-4),(-6,3,8),(-5,-9,-5),(-5,5,9),(-4,-9,-7),(-3,-10,-8),(-2,-10,-9),(-1,-11,-10))},
 'Thunderfault Stones':{'realm':'zapdos','level':10,'root':'F034','center':(1783,-614),'basin':11,'bed':(0,0),'observer':(5,5),'shape':((-8,-8,-5),(-7,-8,-4),(-6,-7,-4),(-5,-6,-4),(-3,6,8),(-2,6,9),(-1,7,10),(0,8,10),(5,-8,-6),(6,-9,-6),(7,-9,-7))},
 'Kilnward Ash Bowl':{'realm':'moltres','level':8,'root':'F085','center':(-942,2258),'basin':9,'bed':(-1,0),'observer':(5,4),'shape':((-9,-6,-1),(-8,-8,0),(-7,-9,-6),(-6,-10,-8),(-5,-10,-9),(-4,-11,-10),(6,6,9),(7,5,10),(8,5,9),(9,6,8))},
 'Kilnward Embercrust Lee':{'realm':'moltres','level':7,'root':'F086','center':(-934,2376),'basin':9,'bed':(0,0),'observer':(6,4),'shape':((-9,-9,-6),(-8,-9,-3),(-7,-8,-3),(-6,-7,-2),(-5,-7,-5),(-4,-8,-7),(2,-10,-8),(3,-10,-7),(4,-9,-6),(5,-8,-7))}
}
def plan(raster,relief):
 d=np.load(raster);top=d['height'];X,Z=map(int,d['offset']);cells={};caps={};res={}
 for name,s in SITES.items():
  cx,cz=s['center'];native=np.load(relief/(s['realm']+'.npz'));T=native['height'];R=native['reachable'];B=native['basin'];x0,z0=map(int,native['offset']);body=[]
  def y(x,z):return int(T[z-z0,x-x0])
  def ok(x,z):return R[z-z0,x-x0] and B[z-z0,x-x0]==s['basin'] and int(top[z-Z,x-X])==y(x,z)
  rocks={(cx+x,cz+z) for z,a,b in s['shape'] for x in range(a,b+1)}
  # Native geological cap patches have distinct shapes and material hues.
  for dz in range(-12,13):
   for dx in range(-13,14):
    x,z=cx+dx,cz+dz
    if dx*dx/13**2+dz*dz/12**2>1+.09*np.sin(dx*.8+dz*.4):continue
    need(ok(x,z),'late landmark footprint hits non-native or other canopy '+name)
    if s['realm']=='articuno':m='packed_ice' if dx+2*np.sin(dz*.45)< -4 else 'calcite' if np.sin(dx*.48+dz*.62)>.55 and abs(dx)+abs(dz)>5 else 'snow_block'
    elif s['realm']=='zapdos':m='polished_tuff' if abs(dx+2*np.sin(dz*.38))<2 else 'andesite' if np.sin(dx*.36-dz*.27)>.1 else 'tuff'
    elif s['root']=='F085':m='tuff' if dx*dx+dz*dz<47+11*np.sin(dx*.34+dz*.41) else 'terracotta' if np.sin(dx*.41+dz*.31)>-.55 else 'smooth_basalt'
    else:m='basalt' if abs(dx-2*np.sin(dz*.4))<4 else 'terracotta' if np.sin(dx*.33+dz*.36)>-.25 else 'blackstone'
    caps[x,y(x,z),z]='minecraft:'+m
  for x,z in sorted(rocks):
   t=y(x,z);require=max(y(x+a,z+b) for a in (-1,0,1) for b in (-1,0,1));dx,dz=x-cx,z-cz
   peaks={'F015':((-7,-7,5),(5,-7,3),(-9,-3,2)),'F034':((-6,-7,5),(8,-1,3),(-8,6,2)),'F085':((-7,-7,3),(7,7,2)),'F086':((-6,-7,4),(-8,3,3))}[s['root']]
   extra=max(0,round(max(a-.65*np.hypot(dx-u,dz-v) for u,v,a in peaks)))
   H=max(4,require-t+4)+extra
   strata=lambda q:q-.20*dx+.12*dz
   for q in range(1,H+1):
    if s['realm']=='articuno':m='packed_ice' if strata(q)>=2.6 else 'calcite';m='blue_ice' if q>=H-1 and np.sin(dx*.54+dz*.31)>.38 else m
    elif s['realm']=='zapdos':m='stone' if strata(q)<2.8 else 'andesite';m='copper_block' if abs(strata(q)-4.0)<.65 and np.sin(dx*.51+dz*.43)>.22 else m
    elif s['root']=='F085':m='basalt' if strata(q)<3.8 else 'blackstone';m='tuff' if q==1 and np.sin(dx*.47+dz*.58)>.1 else m
    else:m='smooth_basalt' if q==H and np.sin(dx*.36+dz*.42)>.1 else 'basalt' if strata(q)>2 else 'blackstone'
    cells[x,t+q,z]='minecraft:'+m
  for kind,(dx,dz) in [(k,s[k]) for k in ('bed','observer')]:
   x,z=cx+dx,cz+dz;need((x,z) not in rocks and ok(x,z),'landmark stance invalid');body.append([kind,[x,y(x,z)+1,z]])
  res[name]={**s,'rockColumns':sorted(rocks),'capColumns':sum(1 for x,y0,z in caps if abs(x-cx)<=13 and abs(z-cz)<=12),'stances':dict(body),'runtimeActivated':False}
 return caps,cells,res
def build(base,old,raster,relief,out):
 need(tuple(h(p.read_bytes()) for p in (base,old,raster))==(BASE,OLD,TOP),'wrong exact late native source');caps,cells,sites=plan(raster,relief);by=defaultdict(lambda:defaultdict(dict))
 for (x,y,z),m in (caps|cells).items():cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=m
 proof={};total=Counter()
 with ZipFile(base) as a,ZipFile(old) as o,ZipFile(out,'x') as dst:
  meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions']
  for n in sorted(rows):
   orig=a.read(n)
   if n not in by:zip_item(dst,n,orig);continue
   p=records(orig);op=records(o.read(n)) if n in o.namelist() else {};pack=dict(p);rx,rz=map(int,n[9:-4].split('.'));local=Counter()
   for i,j in by[n].items():
    need(i in p and i not in op,'late landmark touches prior mixed native packet');cx,cz=rx*32+i%32,rz*32+i//32;opts={'macro_woodland':True,'macro_habitat_sources':True,'moltres_cool_sources':True};before=parse_chunk(payload(p[i]),cx,cz,extra_dry=frozenset({'moss_block'}),**opts);after=dict(before)
    for q,m in j.items():
     world=(cx*16+q[0],q[1],cz*16+q[2]);need((q in before)==(world in caps),'late landmark raw occupancy prior mismatch')
     if before.get(q)==m:continue
     if q in before:local['surfaceRecolored']+=1
     else:local['nativeAddedBlocks']+=1
     after[q]=m
    pack[i]=encode(chunk_nbt(cx,cz,after,**opts));u,v=raw_states(p[i]),raw_states(pack[i]);need({k for k in u.keys()|v.keys() if u.get(k)!=v.get(k)}=={k for k in j if before.get(k)!=after.get(k)},'unexpected late native state changed')
   raw=rebuild(orig,pack);need(records(raw)==pack,'late region native roundtrip');rows[n]['sha256']=h(raw);rows[n]['dry_blocks']+=local['nativeAddedBlocks'];zip_item(dst,n,raw);proof[n]={'packets':sorted(by[n]),'sourceRegion':h(orig),'targetRegion':h(raw),**local};total.update(local)
  meta['dry_blocks']+=total['nativeAddedBlocks'];rec={'schema':'origins/macro-late-landmarks/1','base':BASE,'sites':sites,'regions':proof,'changes':dict(total),'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False};meta['composition']['macroLateLandmarks']=rec;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF late native landmark ecology; no runtime root insertion or resource activation.\n')
 return {'archive':h(out.read_bytes()),**rec}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('base','old','raster','relief','out'):p.add_argument(k,type=Path)
 print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
