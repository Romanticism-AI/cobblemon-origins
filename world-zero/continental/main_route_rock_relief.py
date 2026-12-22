"""Hand-profiled actual old-rock route landmarks, exact native OFF successor."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from itertools import product
from pathlib import Path
from zipfile import ZipFile
import json,sys
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife','wildlife/renewable_population','articuno','economy')]
from macro_native_landmass_build import records,payload,encode,rebuild,zip_item,h,need,raw_states,region
from verify_early_nursery_world_combined import nursery_opts
from offline_anvil import parse_chunk,chunk_nbt
from verify_macro_late_landmarks import native_dry_graph,distances
BASE='dc362161f4349ecb40dc9cfe74297b3cd998180cdab5464d0f523b04cf4d2a49'
OLD='3a2d1b8e4192121a1d121a8d27169aef06af604a35e7d5f43096cc4795ab7434'
GUARDS='d48c70b2ae1f1e77ba83bdb2457aa14fbd7552fee0ce7b37119da23d117fc460'
TOPO='ad401384acb817d2a4928a5544eaf3a3ccec9deb1576630bf3e264f02878605f'
SITES={
 'Frostpine Erratic Teeth':('articuno',-1255,-490,3,'00000000000 00012210000 00134531000 01245674100 12457895210 135689a6310 12457885210 01245642000 00123420000 00011100000 00000000000'),
 'Raincut Weatherstone Rib':('zapdos',677,348,3,'00000000000 00000011000 00000133100 00012454210 00124665310 01245664200 13456431000 13543210000 12321000000 01100000000 00000000000'),
 'Cinder Bend Fractured Dike':('moltres',-916,596,4,'00000000000 00012100000 00134310000 01246521000 01368632100 02479a64210 0258ab75310 01367964210 00245753100 00023521000 00001100000')}
FLORA={'minecraft:fern','minecraft:short_grass','minecraft:brown_mushroom'}
STONE={'minecraft:'+m for m in 'stone andesite tuff snow_block calcite basalt terracotta cobblestone moss_block packed_ice clay smooth_basalt blackstone blue_ice'.split()}
R=27
def local(arc,x,z):
    c={};cache={}
    for X in range((x-R)//16,(x+R)//16+1):
      for Z in range((z-R)//16,(z+R)//16+1):
        n=region(X,Z)
        if n not in arc.namelist():continue
        if n not in cache:cache[n]=records(arc.read(n))
        p=cache[n].get(X%32+32*(Z%32))
        if p is None:continue
        for (a,b,d),state in raw_states(p).items():
          a+=16*X;d+=16*Z
          if abs(a-x)<=R and abs(d-z)<=R:c[a,b,d]=state
    return c
def solids(raw):return {p:s['Name'] for p,s in raw.items() if s['Name'] not in FLORA}
def guard_data(guard,topo):
    need((h(guard.read_bytes()),h(topo.read_bytes()))==(GUARDS,TOPO),'wrong exact protected source')
    g={tuple(a) for a in json.loads(guard.read_bytes())['columns']};t=json.loads(topo.read_bytes())
    g|={(p[0],p[2]) for r in t['realms'].values() for b in r['gateCertificates'].values() for p in b['oldMonotonePath']}
    return g
def material(realm,x,y,z,dy,H):
    if realm=='articuno':
      if dy==H and (x*3+z*5)%7 in (1,2):m='snow_block'
      elif dy<=2:m='tuff'
      elif (y+x//3-z//5)%11 in (3,4):m='calcite'
      else:m='andesite' if (y+x//4)%7<4 else 'stone'
    elif realm=='zapdos':
      if dy==H and (x*5+z*3)%8<3:m='moss_block'
      elif dy<=2:m='tuff'
      elif (y-z//3+x//4)%9<2:m='polished_tuff'
      else:m='andesite'
    else:
      if dy<=2:m='blackstone'
      elif (y+z//3-x//5)%8<2:m='smooth_basalt'
      else:m='basalt' if (y+z//4)%7<5 else 'blackstone'
    return 'minecraft:'+m
def route_proof(before,after,x,z,roots,g):
    a,b=solids(before),solids(after);ga,gb=native_dry_graph(a),native_dry_graph(b)
    P={p for p in ga if abs(p[0]-x)==R or abs(p[2]-z)==R};Q={p for p in gb if abs(p[0]-x)==R or abs(p[2]-z)==R}
    need(P==Q and P,'actual local boundary stance changed')
    A=P|{p for p in ga if (p[0],p[2]) in g};B=Q|{p for p in gb if (p[0],p[2]) in g};need(A==B,'protected local stances changed')
    od={p:distances(ga,p) for p in A};nd={p:distances(gb,p) for p in A}
    need(all(od[p].get(q)==nd[p].get(q) for p in A for q in A),'prior exact local ordered route changed')
    oldReach=set().union(*(d.keys() for d in od.values()));newReach=set().union(*(d.keys() for d in nd.values()))
    need(not{p for p in oldReach-newReach if (p[0],p[2]) not in roots},'lost accessible old native stance outside rock footprint')
    introduced=newReach-oldReach;checks=0
    for X,Y,Z in introduced:
      for dx,dz in product((-1,0,1),repeat=2):
        if not(dx or dz):continue
        need(any((X+dx,yy,Z+dz) in b and b[X+dx,yy,Z+dz]!='minecraft:water' for yy in range(Y-4,Y+1)),'introduced native reachable unsupported adjacent ledge')
        checks+=1
    return {'actualBoundaryStances':len(P),'actualProtectedAndBoundaryTerminals':len(A),'orderedPriorPairsExact':len(A)**2,'oldReachableStances':len(oldReach),'newReachableStances':len(newReach),'newlyReachableStances':len(introduced),'newReachableD8SupportProbes':checks,'lostOutsideRockFootprint':0,'changedPriorDistances':0}
def plan(base,old,g):
    edits={};sites={}
    with ZipFile(base) as a,ZipFile(old) as o:
      for name,(realm,x,z,lip,rows) in SITES.items():
        u,v=local(a,x,z),local(o,x,z);uc,vc=defaultdict(dict),defaultdict(dict)
        for (X,Y,Z),s in u.items():uc[X,Z][Y]=s
        for (X,Y,Z),s in v.items():vc[X,Z][Y]=s
        footprint={};added={}
        for j,row in enumerate(rows.split()):
          for i,d in enumerate(row):
            n=int(d,16)
            if not n:continue
            X,Z=x+i-5,z+j-5;p=X,Z
            need(p not in g and p in uc and uc[p]==vc[p],'rock touches protected, modified, or non-old native column')
            Y=max(vc[p]);need(vc[p][Y]['Name'] in STONE,'rock foundation not native dry geology')
            H=max(lip,n);footprint[p]=(Y,H)
            for dy in range(1,H+1):
              q=X,Y+dy,Z;need(q not in u and q not in edits,'rock overlaps prior native block')
              added[q]={'Name':material(realm,X,Y+dy,Z,dy,H)}
        roots=set(footprint);need(len(roots)>45 and all((X,Y-1,Z) in u or (X,Y-1,Z) in added for X,Y,Z in added),'unrooted authored rock')
        proof=route_proof(u,u|added,x,z,roots,g);edits.update(added)
        sites[name]={'realm':realm,'centerXZ':[x,z],'rootColumns':[[X,Z,*footprint[X,Z]] for X,Z in sorted(roots)],'newNativeBlocks':len(added),'materials':dict(Counter(s['Name'] for s in added.values())),'localTopology':proof}
    need(len(edits)==785,'unexpected designed native block census');return edits,sites
def build(base,old,guard,topo,out):
    need((h(base.read_bytes()),h(old.read_bytes()))==(BASE,OLD),'wrong exact latest full or original old source')
    g=guard_data(guard,topo);edits,sites=plan(base,old,g);by=defaultdict(lambda:defaultdict(dict))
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
          before=parse_chunk(payload(p[i]),cx,cz,**opts);need(not(j.keys()&before.keys()),'native planned edit not empty');after=before|{k:s['Name'] for k,s in j.items()};writeopts={k:v for k,v in opts.items() if k!='extra_dry'}
          pack[i]=encode(chunk_nbt(cx,cz,after,**writeopts));need(parse_chunk(payload(pack[i]),cx,cz,**opts)==after,'native codec roundtrip differs')
          u,v=raw_states(p[i]),raw_states(pack[i]);need(v.keys()-u.keys()==j.keys() and all(v[k]==u[k] for k in u) and all(v[k]==s for k,s in j.items()),'native raw state additions differ');count+=len(j)
        raw=rebuild(original,pack);need(records(raw)==pack and raw[4096:8192]==original[4096:8192],'native region/header differs');need(all(pack[i]==p[i] for i in p if i not in by[n]),'unrelated packet changed')
        rows[n]['sha256']=h(raw);rows[n]['dry_blocks']+=count;zip_item(dst,n,raw);proof[n]={'packets':sorted(by[n]),'sourceRegion':h(original),'targetRegion':h(raw),'nativeAddedBlocks':count}
      meta['dry_blocks']+=len(edits);rec={'schema':'origins/main-route-rock-relief/1','base':BASE,'oldSource':OLD,'protectedColumns':GUARDS,'priorTopology':TOPO,'sites':sites,'regions':proof,'actualNativeAddedBlocks':len(edits),'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False};meta['composition']['mainRouteRockRelief']=rec;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF main route native geology/landmark relief, no runtime or authority transfer.\n')
    with ZipFile(base) as a,ZipFile(out) as b:
      for name,(realm,x,z,lip,shape) in SITES.items():
        before,after=local(a,x,z),local(b,x,z);roots={tuple(v[:2]) for v in sites[name]['rootColumns']};chosen={p:s for p,s in edits.items() if (p[0],p[2]) in roots}
        need(after==before|chosen,'actual native post-write local cells differ');need(route_proof(before,after,x,z,roots,g)==sites[name]['localTopology'],'actual native post-write graph proof differs')
    return {'archive':h(out.read_bytes()),**rec,'actualPostWriteLocalNativeProof':True}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','old','guard','topo','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
