"""Actual diverse grounded ecological vegetation/landform pockets, OFF."""
from pathlib import Path
from argparse import ArgumentParser
from collections import Counter,defaultdict
from zipfile import ZipFile
import json,sys,numpy as np,math
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife','wildlife/renewable_population','articuno','economy')]
from offline_anvil import parse_chunk,chunk_nbt
from macro_native_landmass_build import records,payload,encode,rebuild,zip_item,h,need,raw_states,region
BASE='59715a1d1fe638bf2af42593f31c0b81db568ec163ab7ca78976abd94ca42add'
OLD='3a2d1b8e4192121a1d121a8d27169aef06af604a35e7d5f43096cc4795ab7434'
TOP='9e3dd9581fdc7d1cddb0af100c724145264cc811f8d443c09fef0dbb9fbabf66'
SITES={
 'Scoria Oasis Fringe':('moltres',3,'F066',2,-940,861,'shrub'),
 'Emberwell Cool Garden':('moltres',3,'F074',1,-904,734,'garden'),
 'Redwash Irrigation Verge':('moltres',4,'F079',4,-1306,441,'irrigation'),
 'Redwash Dry Siltbank':('moltres',4,'F082',5,-1357,492,'sand'),
 'Reedglass Underbough':('zapdos',8,'F037',4,1727,598,'lowcanopy'),
 'Willowreed Rotwood Fringe':('zapdos',4,'F057',2,896,396,'rotwood'),
 'Thunderhead Quiet Stonelee':('zapdos',11,'F058',8,1734,-621,'stonelee')
}
def plan(raster,relief):
 a=np.load(raster);T=a['height'];X,Z=map(int,a['offset']);caps={};added={};report={}
 for name,(realm,k,family,level,cx,cz,kind) in SITES.items():
    d=np.load(relief/(realm+'.npz'));H=d['height'];R=d['reachable'];B=d['basin'];oX,oZ=map(int,d['offset']);roots=set();flora=set()
    def top(dx,dz):return int(T[cz+dz-Z,cx+dx-X])
    def ok(dx,dz):
      x,z=cx+dx,cz+dz;return R[z-oZ,x-oX] and B[z-oZ,x-oX]==k and T[z-Z,x-X]==H[z-oZ,x-oX]
    def cap(dx,dz,m):
      need(ok(dx,dz),'ecological pocket crosses protected previous terrain');caps[cx+dx,top(dx,dz),cz+dz]='minecraft:'+m
    def block(dx,dy,dz,m):
      need(ok(dx,dz) and dy>top(dx,dz),'ecological added block outside actual dry soil');p=cx+dx,dy,cz+dz;added[p]='minecraft:'+m
      if m in ('fern','short_grass','brown_mushroom'):flora.add((p[0],p[2]))
      else:roots.add((p[0],p[2]))
    # each individual pocket has a deliberately distinct floor ecology.
    for dz in range(-6,7):
      for dx in range(-7,8):
       if dx*dx/7**2+dz*dz/6**2>1+.08*math.sin(dx*.8+dz*.4):continue
       if kind=='sand':m='yellow_terracotta' if abs(dx+math.sin(dz*.6))<3 else 'tuff' if math.sin(dx*.4+dz*.6)>.2 else 'terracotta'
       elif kind=='stonelee':m='andesite' if dx<0 else 'tuff' if math.sin(dx*.7+dz*.5)>.1 else 'moss_block'
       elif kind in ('garden','irrigation','shrub'):m='moss_block' if abs(dx)<4 or math.sin(dx*.6+dz*.4)>.4 else 'clay' if kind=='irrigation' else 'tuff'
       else:m='moss_block' if math.sin(dx*.6+dz*.4)>-.5 else 'tuff'
       cap(dx,dz,m)
    # Grounded low vegetation preserves distinct place identity. No paid
    # resource or fruit host is registered and no dynamic harvest action.
    if kind in ('shrub','lowcanopy'):
      species='acacia' if kind=='shrub' else 'oak'
      for dx,dz in [(-5,-3),(-5,3),(4,-4),(5,3)]:
       y=top(dx,dz)
       for q in range(1,3):block(dx,y+q,dz,species+'_log')
       for ox in (-1,0,1):
        for oz in (-1,0,1):
         if abs(ox)+abs(oz)<=2:
          for q in (2,3):block(dx+ox,y+q,dz+oz,species+'_leaves') if not(ox==oz==0 and q==2) else None
    elif kind in ('garden','irrigation'):
      # Low protective stone soil edging split to leave two clear exits.
      for dx,dz in [(-6,-4),(-5,-5),(-4,-5),(-3,-5),(3,5),(4,5),(5,5),(6,4)]:
       block(dx,top(dx,dz)+1,dz,'calcite' if kind=='garden' else 'andesite')
      for dx,dz in [(-4,-3),(-3,-2),(-2,-4),(3,-3),(4,-2),(4,3),(-4,2),(-3,4)]:block(dx,top(dx,dz)+1,dz,'fern')
    elif kind=='rotwood':
      for dx,dz,h in [(-5,-3,2),(-4,-3,1),(-5,-2,1),(4,3,2),(5,3,1)]:
       for q in range(1,h+1):block(dx,top(dx,dz)+q,dz,'spruce_log')
      for dx,dz in [(-5,-4),(-4,-2),(-3,-3),(4,2),(5,2),(3,3)]:block(dx,top(dx,dz)+1,dz,'brown_mushroom')
    elif kind=='sand':
      for dx,dz,h in [(-6,-3,1),(-5,-4,2),(-5,-3,2),(5,4,1),(6,4,2)]:
       for q in range(1,h+1):block(dx,top(dx,dz)+q,dz,'tuff' if q==1 else 'terracotta')
    else:
      for dx,dz,h in [(-6,-3,3),(-5,-4,4),(-5,-3,3),(-4,-4,2),(5,4,2),(6,4,1)]:
       for q in range(1,h+1):block(dx,top(dx,dz)+q,dz,'andesite' if q>1 else 'tuff')
    for dx,dz in [(-3,3),(3,3),(-4,0),(4,0)]:
      if kind in ('shrub','lowcanopy','rotwood'):block(dx,top(dx,dz)+1,dz,'fern' if kind!='rotwood' else 'short_grass')
    report[name]={'realm':realm,'basin':k,'candidateRoot':family,'level':level,'centerXZ':[cx,cz],'bed':[cx-1,top(-1,0)+1,cz] if family=='F074' else [cx,top(0,0)+1,cz],'observer':[cx,top(0,5)+1,cz+5],'rootColumns':sorted(roots),'passableFloraColumns':sorted(flora),'kind':kind,'runtimeActivated':False}
 return caps,added,report
def build(base,old,raster,relief,out):
 need(tuple(h(p.read_bytes()) for p in (base,old,raster))==(BASE,OLD,TOP),'wrong exact ecological source');caps,added,sites=plan(raster,relief);by=defaultdict(lambda:defaultdict(dict))
 for (x,y,z),m in (caps|added).items():cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=m
 proof={};count=Counter()
 with ZipFile(base) as a,ZipFile(old) as o,ZipFile(out,'x') as dst:
  meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions']
  for n in sorted(rows):
   orig=a.read(n)
   if n not in by:zip_item(dst,n,orig);continue
   p=records(orig);op=records(o.read(n)) if n in o.namelist() else {};pack=dict(p);rx,rz=map(int,n[9:-4].split('.'));local=Counter()
   for i,j in by[n].items():
    need(i in p and i not in op,'ecology touches earlier mixed packet');cx,cz=rx*32+i%32,rz*32+i//32;opts={'macro_woodland':True,'macro_habitat_sources':True,'moltres_cool_sources':True,'wetland_plants':True,'cook_plants':True};before=parse_chunk(payload(p[i]),cx,cz,extra_dry=frozenset({'moss_block'}),**opts);after=dict(before)
    for q,m in j.items():
     world=(cx*16+q[0],q[1],cz*16+q[2]);need((q in before)==(world in caps),'actual ecological pocket occupancy mismatch')
     if before.get(q)==m:continue
     local['surfaceRecolored' if q in before else 'nativeAddedBlocks']+=1;after[q]=m
    pack[i]=encode(chunk_nbt(cx,cz,after,**opts));u,v=raw_states(p[i]),raw_states(pack[i]);need({k for k in u.keys()|v.keys() if u.get(k)!=v.get(k)}=={k for k in j if before.get(k)!=after.get(k)},'actual ecological pocket unrelated raw state changed')
   raw=rebuild(orig,pack);need(records(raw)==pack,'native ecology region packet roundtrip');rows[n]['sha256']=h(raw);rows[n]['dry_blocks']+=local['nativeAddedBlocks'];zip_item(dst,n,raw);proof[n]={'packets':sorted(by[n]),'sourceRegion':h(orig),'targetRegion':h(raw),**local};count.update(local)
  meta['dry_blocks']+=count['nativeAddedBlocks'];rec={'schema':'origins/macro-ground-ecology-gardens/1','base':BASE,'sites':sites,'regions':proof,'changes':dict(count),'runtimeActivated':False,'paidMaterialAuthority':False,'stage33AuthorityRepinned':False,'visualApproval':False};meta['composition']['macroGroundEcologyGardens']=rec;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF seven ground ecological pockets; no paid extraction or native root activation.\n')
 return {'archive':h(out.read_bytes()),**rec}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('base','old','raster','relief','out'):p.add_argument(k,type=Path)
 print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
