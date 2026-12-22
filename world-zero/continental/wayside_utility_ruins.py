"""Three hand-profiled abandoned wayside utility ruins; exact native OFF review."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from pathlib import Path
from zipfile import ZipFile
import json,sys
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife','wildlife/renewable_population','articuno','economy')]
from main_route_rock_relief import local,solids,guard_data,route_proof,GUARDS,TOPO
from macro_native_landmass_build import records,payload,encode,rebuild,zip_item,h,need,raw_states,region
from verify_early_nursery_world_combined import nursery_opts
from offline_anvil import parse_chunk,chunk_nbt
from verify_macro_late_landmarks import native_dry_graph,distances
BASE='0cc26f1ab3a2119ea352cf1cbcd108430c03b06fccf23ae2079410e32630693f'
SITES={
 'Frostpine Survey Cairn':('articuno',(-1194,116,-510),(-1206,115,-502),0,'4789864 6000005 5000004 4000000 3000000 3000000 0000000','Abandoned human snow survey station and cracked stone observation wall'),
 'Raincut Flood Gauge':('zapdos',(697,77,356),(696,75,336),2,'0034300 7800087 5000005 3000003 0000000 0000000 0000000','Ruined rainwater regulation gate with raised masonry arch and copper gauge courses'),
 'Cinder Bend Kiln':('moltres',(-913,100,650),(-898,100,635),2,'0356530 4b00064 8000005 7000004 5000003 4000003 0000000','Half-collapsed old mineral-sorting furnace with asymmetrical fractured chimney')}
D6=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
def shade(realm,i,j,dy,H):
    if realm=='articuno':
      if dy==H and (i+j)%3==0:m='snow_block'
      elif dy==1:m='tuff'
      elif j==-3 and i in (-1,1) and 3<=dy<=5:m='calcite'
      elif (i*3+j*5+dy)%7==0:m='andesite'
      else:m='stone_bricks'
    elif realm=='zapdos':
      if dy<=1:m='tuff'
      elif j==-2 and abs(i)==3 and dy in (3,5,7):m='copper_block'
      elif dy==H or (dy+i-j)%5==0:m='polished_tuff'
      else:m='tuff_bricks'
    else:
      if dy<=1:m='blackstone'
      elif (i==-2 and j==-2 and dy>=7):m='basalt' if dy%3 else 'smooth_basalt'
      elif j==-2 and abs(i)==2 and dy==2:m='copper_block'
      elif (dy+i*3+j)%5==0:m='smooth_basalt'
      else:m='deepslate_bricks'
    return 'minecraft:'+m
def rooted(before,added):
    touched={p for p in added if (p[0],p[1]-1,p[2]) in before};q=list(touched)
    for x,y,z in q:
      for dx,dy,dz in D6:
        p=x+dx,y+dy,z+dz
        if p in added and p not in touched:touched.add(p);q.append(p)
    need(touched==set(added),'architectural fragment is floating');return len(touched)
def access(before,after,interior,observer):
    a=native_dry_graph(solids(before));b=native_dry_graph(solids(after))
    need(interior in a and observer in a and interior in b and observer in b,'native wayside dry observer/interior absent')
    u,v=distances(a,observer),distances(b,observer);back=distances(b,interior)
    need(interior in u and u[interior]==v.get(interior)==back.get(observer),'native wayside reciprocal dry approach changed')
    return {'actualPriorAndAfterDrySteps':u[interior],'actualReturnDrySteps':back[observer]}
def plan(base,g):
    edits={};sites={}
    with ZipFile(base) as arc:
      for name,(realm,interior,observer,turn,mask,lore) in SITES.items():
        x,y,z=interior;c=local(arc,x,z);top={}
        for X,Y,Z in c:top[X,Z]=max(Y,top.get((X,Z),-999))
        def rot(i,j):
          for t in range(turn):i,j=-j,i
          return x+i,z+j
        footprint={};added={}
        def put(X,Y,Z,m):
          p=X,Y,Z;need(p not in c and p[::2] not in g,'architecture touches existing native voxel/guard');added[p]={'Name':'minecraft:'+m if ':' not in m else m}
        for j,row in enumerate(mask.split()):
          for i,d in enumerate(row):
            H=int(d,16)
            if not H:continue
            i0,j0=i-3,j-3;X,Z=rot(i0,j0);need((X,Z) not in g and (X,Z) in top,'unavailable rooted wayside column');Y=top[X,Z]
            need(c[X,Y,Z]['Name'] not in {'minecraft:water','minecraft:fern','minecraft:short_grass','minecraft:brown_mushroom'},'wayside footing is not native solid');footprint[X,Z]=H
            for dy in range(1,H+1):put(X,Y+dy,Z,shade(realm,i0,j0,dy,H))
        if realm=='zapdos':
          p,q=rot(-3,-2),rot(3,-2);Y=max(top[p]+footprint[p],top[q]+footprint[q])
          for X,Z in (p,q):
            for yy in range(top[X,Z]+1,Y+1):
              if (X,yy,Z) not in added:put(X,yy,Z,'tuff_bricks')
          for i in range(-3,4):
            X,Z=rot(i,-2);put(X,Y,Z,'polished_tuff');put(X,Y+1,Z,'copper_block' if i in (-2,0,2) else 'tuff_bricks')
          for i in range(-2,3):
            X,Z=rot(i,-2);put(X,Y+2,Z,'tuff_bricks')
          for i in (-1,0,1):
            X,Z=rot(i,-2);put(X,Y+3,Z,'polished_tuff' if i else 'copper_block')
        elif realm=='articuno':
          X,Z=rot(-3,-2);Y=top[X,Z]+footprint[X,Z]
          for i in (-2,-1):
            X,Z=rot(i,-2);put(X,Y,Z,'stone_bricks' if i==-2 else 'snow_block')
          X,Z=rot(-2,-1);put(X,Y,Z,'andesite')
        else:
          X,Z=rot(-3,-1);Y=top[X,Z]+footprint[X,Z]
          for i in (-2,-1):
            X,Z=rot(i,-1);put(X,Y,Z,'blackstone' if i==-2 else 'deepslate_bricks')
          X,Z=rot(-2,0);put(X,Y,Z,'smooth_basalt')
        need(not edits.keys()&added.keys(),'wayside sites overlap');roots=set(footprint);count=rooted(c,added)
        after=c|added;r=route_proof(c,after,x,z,roots,g);p=access(c,after,interior,observer)
        sites[name]={'realm':realm,'narrativePurpose':lore,'centerXZ':[x,z],'actualInteriorFeet':interior,'actualApproachFeet':observer,'rotationQuarterTurns':turn,'rootColumns':sorted(roots),'actualFaceRootedBlocks':count,'nativeAddedBlocks':len(added),'materials':dict(Counter(s['Name'] for s in added.values())),'localTopology':r,'reciprocalApproach':p};edits.update(added)
    need(len(edits)==243,'unexpected designed wayside block census');return edits,sites
def build(base,guard,topo,out):
    need(h(base.read_bytes())==BASE,'wrong exact previous native rock geometry');g=guard_data(guard,topo);edits,sites=plan(base,g);by=defaultdict(lambda:defaultdict(dict))
    for (x,y,z),s in edits.items():
      cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=s
    proof={}
    with ZipFile(base) as a,ZipFile(out,'x') as dst:
      meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions']
      for n in sorted(rows):
        original=a.read(n);need(h(original)==rows[n]['sha256'],'native parent region digest mismatch')
        if n not in by:zip_item(dst,n,original);continue
        p=records(original);pack=dict(p);rx,rz=map(int,n[9:-4].split('.'));count=0
        for i,j in by[n].items():
          cx,cz=rx*32+i%32,rz*32+i//32;opts=nursery_opts(cx,cz);opts.update(macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,macro_vista_logs=True)
          before=parse_chunk(payload(p[i]),cx,cz,**opts);need(not(j.keys()&before.keys()),'native planned wayside edit not empty');after=before|{k:s['Name'] for k,s in j.items()};writeopts={k:v for k,v in opts.items() if k!='extra_dry'}
          pack[i]=encode(chunk_nbt(cx,cz,after,**writeopts));need(parse_chunk(payload(pack[i]),cx,cz,**opts)==after,'native wayside codec roundtrip differs')
          u,v=raw_states(p[i]),raw_states(pack[i]);need(v.keys()-u.keys()==j.keys() and all(v[k]==u[k] for k in u) and all(v[k]==s for k,s in j.items()),'native wayside raw state additions differ');count+=len(j)
        raw=rebuild(original,pack);need(records(raw)==pack and raw[4096:8192]==original[4096:8192],'native wayside region/header differs');need(all(pack[i]==p[i] for i in p if i not in by[n]),'unrelated wayside packet changed')
        rows[n]['sha256']=h(raw);rows[n]['dry_blocks']+=count;zip_item(dst,n,raw);proof[n]={'packets':sorted(by[n]),'sourceRegion':h(original),'targetRegion':h(raw),'nativeAddedBlocks':count}
      meta['dry_blocks']+=len(edits);rec={'schema':'origins/wayside-utility-ruins/1','base':BASE,'protectedColumns':GUARDS,'priorTopology':TOPO,'sites':sites,'regions':proof,'actualNativeAddedBlocks':len(edits),'paidMaterialAuthority':False,'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False};meta['composition']['waysideUtilityRuins']=rec;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF wayside utility ruins, no quests, resource or runtime authority.\n')
    with ZipFile(base) as a,ZipFile(out) as b:
      for name,(realm,interior,observer,turn,mask,lore) in SITES.items():
        x,y,z=interior;before,after=local(a,x,z),local(b,x,z);roots={tuple(v) for v in sites[name]['rootColumns']};chosen={p:s for p,s in edits.items() if abs(p[0]-x)<=27 and abs(p[2]-z)<=27}
        need(after==before|chosen,'actual native wayside post-write local cells differ');need(route_proof(before,after,x,z,roots,g)==sites[name]['localTopology'] and access(before,after,interior,observer)==sites[name]['reciprocalApproach'] and rooted(before,chosen)==sites[name]['actualFaceRootedBlocks'],'actual native wayside readback topology differs')
    return {'archive':h(out.read_bytes()),**rec,'actualPostWriteLocalNativeProof':True}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','guard','topo','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
