"""Actual irregular grounded side-bank infill; close native void gutters while retaining paths."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from math import sin,cos
from pathlib import Path
from zipfile import ZipFile
import json,sys,numpy as np
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife','wildlife/renewable_population','articuno','economy')]
from main_route_rock_relief import local,solids,guard_data,route_proof,GUARDS,TOPO
from macro_native_landmass_build import records,payload,encode,rebuild,zip_item,h,need,raw_states,region
from verify_early_nursery_world_combined import nursery_opts
from offline_anvil import parse_chunk,chunk_nbt
from verify_macro_late_landmarks import native_dry_graph,distances
BASE='2c55a2ad95827b8b003d1d839afe2b91d1da43ea9a71c95d2e39119381db82af'
SURFACE='d041de9f93d0a95de81b6557bc89574a857a9ffbc605eecf8937e4c1dae86722'
X0,Z0=-2688,-2912
D6=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
SITES={
 'Frostpine Snowmelt Shoulder':('articuno',1,-1240,-508,[(j,-12+(j+4)//3,9-abs(j)//3) for j in range(-4,6)],119,(-1236,112,-505),{(i,j) for i in range(-1236,-1232) for j in range(-509,-505)},111,118),
 'Raincut Shelter Bank':('zapdos',2,703,333,[(j,-8+max(0,j)//4,-(abs(j)//6)) for j in range(-9,11)],82,(696,75,336),{(i,j) for i in range(697,701) for j in range(333,337)},74,132),
 'Cinder Bend Runoff Shelf':('moltres',3,-898,618,[(j,-5,-1) for j in range(-2,13)],93,(-900,97,616),{(-900,j) for j in range(617,620)},96,33)}
def geology(realm,x,y,z,top,pocket):
    depth=top-y
    if realm=='articuno':
      if depth==0:m=('andesite' if pocket else ('snow_block' if (x*5+z*3)%9<6 else 'andesite'))
      elif depth<=1:m='andesite'
      elif (y+x//4-z//5)%9 in (2,3):m='calcite'
      else:m='tuff' if depth>8 or (y+x//3)%6<2 else 'stone'
    elif realm=='zapdos':
      if depth==0:m=('moss_block' if (x*2+z)%7<5 else 'andesite')
      elif depth<=2:m='clay' if pocket and (x+z)%4<2 else 'tuff'
      else:m='andesite' if (y+z//3)%7<3 else 'tuff'
    else:
      if depth==0:m='smooth_basalt' if pocket else ('terracotta' if (x+z*3)%8<3 else 'blackstone')
      elif depth<=1:m='blackstone'
      else:m='basalt' if (y-z//4)%7<4 else 'smooth_basalt'
    return {'Name':'minecraft:'+m}
def rooted(before,added):
    c={p for p,m in solids(before).items() if m!='minecraft:water'}
    seed={p for p in added if any((p[0]+dx,p[1]+dy,p[2]+dz) in c for dx,dy,dz in D6)};need(seed,'new bank lacks native face contact')
    reached=set(seed);q=list(seed)
    for X,Y,Z in q:
      for dx,dy,dz in D6:
        p=X+dx,Y+dy,Z+dz
        if p in added and p not in reached:reached.add(p);q.append(p)
    need(reached==set(added),'new native bank has floating or disconnected blocks')
    return {'actualNativeFaceContactVoxels':len(seed),'actualRootedVolume':len(reached)}
def pocket_proof(after,entry,pocket,floor):
    g=native_dry_graph(solids(after));need(entry in g,'previous native pocket approach missing');d=distances(g,entry);steps={}
    for X,Z in pocket:
      p=X,floor+1,Z;need(p in d and distances(g,p).get(entry)==d[p],'new pocket lacks reciprocal dry route');steps[p]=d[p]
    return {'actualPocketStances':len(steps),'actualMaxEntryToPocketSteps':max(steps.values()),'actualAllReciprocalDry':True}
def plan(base,surface,g):
    need(h(surface.read_bytes())==SURFACE,'wrong exact signed-native reserve footprint');owner=np.load(surface)['owner'];edits={};sites={}
    with ZipFile(base) as arc:
      for name,(realm,k,x,z,shape,H,entry,pocket,floor,n) in SITES.items():
        raw=local(arc,x,z);occupied={p[::2] for p in raw};f={(x+i,z+j) for j,l,r in shape for i in range(l,r+1) if (x+i,z+j) not in occupied and (x+i,z+j) not in g and int(owner[z+j-Z0,x+i-X0])==k};need(len(f)==n and pocket<=f,'exact empty native bank footprint differs')
        top={};added={}
        for X,Z in sorted(f):
          u,v=X-x,Z-z;y=H+round(.65*sin(u*.43+v*.23)+.5*cos(v*.5));y+=round(-v*.13) if realm=='articuno' else round(u*.16-v*.04) if realm=='zapdos' else 0
          y=floor if (X,Z) in pocket else y;top[X,Z]=y
          for yy in range(y-11,y+1):added[X,yy,Z]=geology(realm,X,yy,Z,y,(X,Z) in pocket)
        need(not raw.keys()&added.keys() and not edits.keys()&added.keys(),'native side-bank occupancy conflict');r=rooted(raw,added);after=raw|added;route=route_proof(raw,after,x,z,f,g);p=pocket_proof(after,entry,pocket,floor)
        need(route['newlyReachableStances']==len(pocket),'unintended new traversal outside pocket')
        sites[name]={'realm':realm,'boundsCenterXZ':[x,z],'actualOldDryEntryFeet':entry,'actualPocketFloorY':floor,'actualPocketColumns':sorted(pocket),'nativeNewColumns':[[X,Z,top[X,Z]-11,top[X,Z]] for X,Z in sorted(f)],'nativeNewBlocks':len(added),'materials':dict(Counter(s['Name'] for s in added.values())),'actualRooting':r,'localTopology':route,'pocketProof':p};edits.update(added)
    need(sum(len(v['nativeNewColumns']) for v in sites.values())==283 and len(edits)==3396,'native bank column/volume census differs');return edits,sites
def build(base,surface,guard,topo,out):
    need(h(base.read_bytes())==BASE,'wrong exact prior wayside geometry');g=guard_data(guard,topo);edits,sites=plan(base,surface,g);by=defaultdict(lambda:defaultdict(dict))
    for (x,y,z),s in edits.items():
      cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=s
    proof={}
    with ZipFile(base) as a,ZipFile(out,'x') as dst:
      meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions']
      for n in sorted(rows):
        original=a.read(n);need(h(original)==rows[n]['sha256'],'prior region digest mismatch')
        if n not in by:zip_item(dst,n,original);continue
        p=records(original);pack=dict(p);rx,rz=map(int,n[9:-4].split('.'));count=0
        for i,j in by[n].items():
          need(i in p,'new bank unexpectedly adds chunk authority');cx,cz=rx*32+i%32,rz*32+i//32;opts=nursery_opts(cx,cz);opts.update(macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,macro_vista_logs=True)
          before=parse_chunk(payload(p[i]),cx,cz,**opts);need(not({k[::2] for k in j}&{k[::2] for k in before}),'native side-bank writes old occupied column');after=before|{k:s['Name'] for k,s in j.items()};writeopts={k:v for k,v in opts.items() if k!='extra_dry'}
          pack[i]=encode(chunk_nbt(cx,cz,after,**writeopts));need(parse_chunk(payload(pack[i]),cx,cz,**opts)==after,'native side-bank codec roundtrip differs')
          u,v=raw_states(p[i]),raw_states(pack[i]);need(v.keys()-u.keys()==j.keys() and all(v[k]==u[k] for k in u) and all(v[k]==s for k,s in j.items()),'native side-bank raw state additions differ');count+=len(j)
        raw=rebuild(original,pack);need(records(raw)==pack and raw[4096:8192]==original[4096:8192],'native side-bank region/header differs');need(all(pack[i]==p[i] for i in p if i not in by[n]),'unrelated native packet changed')
        rows[n]['sha256']=h(raw);rows[n]['dry_blocks']+=count;zip_item(dst,n,raw);proof[n]={'packets':sorted(by[n]),'sourceRegion':h(original),'targetRegion':h(raw),'nativeAddedBlocks':count}
      meta['dry_blocks']+=len(edits);rec={'schema':'origins/main-route-native-side-banks/1','base':BASE,'signedReserveFootprint':SURFACE,'protectedColumns':GUARDS,'priorTopology':TOPO,'sites':sites,'regions':proof,'actualNativeNewColumns':283,'actualNativeAddedBlocks':len(edits),'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False};meta['composition']['mainRouteNativeSideBanks']=rec;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF rooted terrain continuity and natural route-side shelters, no runtime or authority transfer.\n')
    with ZipFile(base) as a,ZipFile(out) as b:
      for name,(realm,k,x,z,shape,H,entry,pocket,floor,n) in SITES.items():
        before,after=local(a,x,z),local(b,x,z);f={tuple(v[:2]) for v in sites[name]['nativeNewColumns']};chosen={p:s for p,s in edits.items() if p[::2] in f};need(after==before|chosen,'actual written native local cells differ');need(route_proof(before,after,x,z,f,g)==sites[name]['localTopology'] and pocket_proof(after,entry,pocket,floor)==sites[name]['pocketProof'] and rooted(before,chosen)==sites[name]['actualRooting'],'actual native side-bank postwrite proof differs')
    return {'archive':h(out.read_bytes()),**rec,'actualPostWriteLocalNativeProof':True}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','surface','guard','topo','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
