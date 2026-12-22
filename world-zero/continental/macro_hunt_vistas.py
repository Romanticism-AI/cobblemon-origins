"""Three actual hunt-adjacent handcrafted woodland vistas with asymmetric crowns."""
from pathlib import Path
from argparse import ArgumentParser
from zipfile import ZipFile
from collections import Counter,defaultdict
import json,sys,math,numpy as np
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife','wildlife/renewable_population','articuno','economy')]
from offline_anvil import parse_chunk,chunk_nbt,MACRO_VISTA_HORIZONTAL,MACRO_VISTA_LOG_KEYS
from macro_native_landmass_build import records,payload,encode,rebuild,zip_item,h,need,raw_states,region
from macro_woodland import tree as old_tree
from verify_zapdos_storm_shelters import local
BASE='dcbc70a97b932f199d314ff53f271d9d7ee8af426766f369f10c4595eea72b6e'
OLD='3a2d1b8e4192121a1d121a8d27169aef06af604a35e7d5f43096cc4795ab7434'
TOP='907c63d2a2eac73632c306da14d27223ff0ac56730c913ab17dcd3e3b8b1421b'
VISTAS={
 'Rimeglass Windcrooked Lee':('articuno','Rimeglass Firwood',-2350,-1490,[(-2356,-1491),(-2351,-1482),(-2338,-1492),(-2336,-1480),(-2335,-1505),(-2366,-1476),(-2370,-1498),(-2323,-1504)]),
 'Willowreed Split-Crown Grove':('zapdos','Willowreed Carr',920,490,[(920,470),(909,470),(929,469),(898,475),(913,461),(939,466),(899,467)]),
 'Scoria Wind-Pruned Oasis':('moltres','Scoria Cistern Scrub',-995,845,[(-994,839),(-998,857),(-982,847),(-1009,845),(-1001,824),(-973,849),(-1009,867),(-967,858)])
}
FLORA={'minecraft:fern','minecraft:short_grass','minecraft:brown_mushroom'}
def crown(realm,x,y,z,variant):
    """Different hand-authored wind shapes, not a common radius stack."""
    out={};sign=-1 if variant%2 else 1;side=-1 if variant%3 else 1
    kind='spruce' if realm=='articuno' else ('birch' if variant%4==1 else 'oak') if realm=='zapdos' else 'acacia'
    log='minecraft:'+kind+'_log';leaf='minecraft:'+kind+'_leaves'
    def stem(x0,z0,h,m=log):out[x0,y+h,z0]=m
    def ell(cx,cz,h,rx,rz,skew=0):
      for a in range(-rx,rx+1):
       for b in range(-rz,rz+1):
        if ((a-skew*.25)/max(rx,.9))**2+((b+skew*.15)/max(rz,.9))**2>1.05:continue
        if (a*11+b*7+h+variant)%13==0 and abs(a)+abs(b)>max(rx,rz):continue
        out.setdefault((cx+a,y+h,cz+b),leaf)
    H=(10+variant%5 if realm=='articuno' else 7+variant%4 if realm=='zapdos' else 6+variant%4)
    # rooted thick lower trunk; first two root steps wrap the base
    for q in range(1,H+1):
      shift=max(0,(q-5)//3) if realm=='articuno' else max(0,(q-4)//3) if realm=='zapdos' else max(0,(q-3)//2)
      stem(x+sign*shift,z,q)
      if shift and (q-5 if realm=='articuno' else q-4 if realm=='zapdos' else q-3)%(3 if realm!='moltres' else 2)==0:stem(x+sign*(shift-1),z,q)
    for a,b,h in [(1,0,1),(-1,0,1),(0,side,1),(sign,0,2)]:
      stem(x+a,z+b,h)
    if realm=='articuno':
      # long leeward lower skirt, truncated windward shelves and an offset spire.
      tiers=[(5,sign,0,4,2),(6,sign,0,3,3),(8,sign,side,3,2),(9,sign*2,side,2,2),(H,sign*2,0,2,1),(H+1,sign*2,0,1,1),(H+2,sign*2,0,1,1)]
      for h,a,b,rx,rz in tiers:
       if h<=H+2:ell(x+a,z+b,h,rx,rz,sign)
      # frost caps over selected upper leaf clusters, exact grounded snow
      if variant%3==0:
       for p in list(out):
        a,h,b=p
        if out[p]==leaf and h>=y+H-1 and (a,h+1,b) not in out and (a+b+variant)%4==0:out[a,h+1,b]='minecraft:snow_block'
    elif realm=='zapdos':
      # split crown: one broad low branch, one offset taller lobed top.
      for q in (5,6):
       stem(x+sign,z,q);stem(x+sign*2,z,q)
      ell(x+sign*2,z+side,5,3,2,sign);ell(x+sign*2,z+side,6,4,3,sign);ell(x+sign*2,z+side,7,3,2,sign)
      for h,rx,rz in ((H-1,3,3),(H,4,3),(H+1,3,3),(H+2,2,2)):
       if h>=5:ell(x-sign,z-side,h,rx,rz,side)
    else:
      # dry acacia: leaning fork, narrower windward top and separate
      # low leeward fan with deliberately open warm canopy.
      for q in (5,6):
       stem(x+sign,z+side,q);stem(x+sign*2,z+side,q)
      for h,rx,rz in ((H-1,3,2),(H,5,3),(H+1,4,2)):
       if h>=5:ell(x+sign*2,z+side,h,rx,rz,sign)
      ell(x-sign,z-side,5,2,2,side);ell(x-sign,z-side,6,3,2,side)
    return out
def plan(base,oldArchive,relief):
    oldChunks=set()
    with ZipFile(oldArchive) as z:
      for n in z.namelist():
        if n.startswith('region/'):
          rx,rz=map(int,n[9:-4].split('.'));oldChunks.update((rx*32+i%32,rz*32+i//32) for i in records(z.read(n)))
    d={r:{k:v for k,v in np.load(relief/(r+'.npz')).items()} for r in ('articuno','zapdos','moltres')};edits={};report={};allNewRoots=set()
    with ZipFile(base) as archive:
      meta=json.loads(archive.read('geometry-receipt.json'));trees=meta['composition']['macroWoodland']['trees']
      for name,(realm,grove,cx,cz,positions) in VISTAS.items():
        cells=local(archive,cx,cz);source={tuple(t['root'][::2]):t for t in trees if t['grove']==grove};done=[];T=d[realm]['height'];R=d[realm]['reachable'];B=d[realm]['basin'];X,Z=map(int,d[realm]['offset'])
        def ground(x,z):return int(T[z-Z,x-X])
        def real(x,z):return bool(R[z-Z,x-X]) and (x//16,z//16) not in oldChunks
        for idx,(x,z) in enumerate(positions):
            t=source[x,z];y=t['root'][1];old=old_tree(t['kind'],x,y,z,t['shapeVariant']);need(all(cells.get(p)==m for p,m in old.items()),'actual previous vista tree differs');new=crown(realm,x,y,z,idx+4);valid=True
            for (xx,yy,zz),m in new.items():
                if not real(xx,zz) or B[zz-Z,xx-X]!=t['basin'] or yy<=ground(xx,zz):valid=False;break
                if (xx,yy,zz) in cells and (xx,yy,zz) not in old and cells[xx,yy,zz] not in FLORA:valid=False;break
                if (xx,yy,zz) in edits and (xx,yy,zz) not in old:valid=False;break
            if not valid:continue
            for p in old:
                if p not in new:edits[p]=None;cells.pop(p,None)
            for p,m in new.items():
                edits[p]=m;cells[p]=m
                xx,yy,zz=p
                if yy<=ground(xx,zz)+2:allNewRoots.add((realm,t['basin'],xx,zz))
            done.append({'originalRoot':[x,y,z],'originalShapeVariant':t['shapeVariant'],'originalKind':t['kind'],'customShapeVariant':idx+4,'oldBlocks':len(old),'newBlocks':len(new)})
        need(len(done)>=4,'not enough independent actual custom vista crowns '+name)
        # Natural ground patch and rocky clusters on the approach, no
        # repeated painted square and no paid resource host.
        groundEdits=0
        for dx in range(-12,13):
            for dz in range(-12,13):
                x,z=cx+dx,cz+dz
                if not real(x,z) or dx*dx/12**2+dz*dz/9**2>1 or math.sin(dx*.38+dz*.53)<-.25:continue
                y=ground(x,z);p=x,y,z
                if p not in cells or cells.get((x,y+1,z)) not in (None,'minecraft:fern','minecraft:short_grass'):continue
                m='minecraft:snow_block' if realm=='articuno' and math.sin(dx*.43+dz*.2)>.3 else 'minecraft:andesite' if realm=='articuno' else 'minecraft:moss_block' if realm=='zapdos' else 'minecraft:tuff' if math.sin(dx*.44+dz*.32)>.35 else 'minecraft:terracotta'
                if p not in edits:edits[p]=m;groundEdits+=1
        # Individually positioned rough grounded stone group, clear of
        # actual old tree roots/caves/water. Low rubble only.
        for dx,dz,H in [(-8,7,2),(-7,7,1),(-8,8,1),(9,-5,2),(10,-5,1),(9,-4,1)]:
            x,z=cx+dx,cz+dz;y=ground(x,z);k=int(B[z-Z,x-X])
            if not real(x,z) or any((x,y+v,z) in cells for v in range(1,H+1)):continue
            for v in range(1,H+1):edits[x,y+v,z]='minecraft:calcite' if realm=='articuno' and v==2 else 'minecraft:andesite' if realm!='moltres' else 'minecraft:basalt';cells[x,y+v,z]=edits[x,y+v,z]
            allNewRoots.add((realm,k,x,z))
        # Exact scoped horizontal native fallen trunk, existing survey.
        logs=[]
        for (x,y,z),m in MACRO_VISTA_HORIZONTAL.items():
            if abs(x-cx)>25 or abs(z-cz)>25:continue
            need(ground(x,z)==y-1 and (x,y,z) not in cells and real(x,z),'actual vista fallen trunk location no longer clear '+str((realm,x,y,z,ground(x,z),(x,y,z) in cells,real(x,z))))
            edits[x,y,z]=m;logs.append([x,y,z,m]);allNewRoots.add((realm,int(B[z-Z,x-X]),x,z))
        need(len(logs)==5,'actual vista fallen trunk scope incomplete')
        report[name]={'realm':realm,'centerXZ':[cx,cz],'customTrees':done,'newActualFallenLogs':logs,'groundPatchColumns':groundEdits}
    return edits,report,sorted(allNewRoots)
def build(base,old,raster,relief,out):
 need(tuple(h(p.read_bytes()) for p in (base,old,raster))==(BASE,OLD,TOP),'wrong exact vista source');edits,sites,roots=plan(base,old,relief);by=defaultdict(lambda:defaultdict(dict))
 for (x,y,z),m in edits.items():cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=m
 proof={};count=Counter()
 with ZipFile(base) as a,ZipFile(old) as o,ZipFile(out,'x') as dst:
  meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions']
  for n in sorted(rows):
   orig=a.read(n)
   if n not in by:zip_item(dst,n,orig);continue
   p=records(orig);op=records(o.read(n)) if n in o.namelist() else {};pack=dict(p);rx,rz=map(int,n[9:-4].split('.'));local0=Counter()
   for i,j in by[n].items():
    need(i in p and i not in op,'actual vista touches earlier mixed packet');cx,cz=rx*32+i%32,rz*32+i//32;opts={'macro_woodland':True,'macro_habitat_sources':True,'moltres_cool_sources':True,'macro_vista_logs':True,'wetland_plants':True,'cook_plants':True};before=parse_chunk(payload(p[i]),cx,cz,extra_dry=frozenset({'moss_block'}),**opts);after=dict(before)
    for q,m in j.items():
     if before.get(q)==m:continue
     if m is None:need(q in before,'vista original tree block absent');del after[q];local0['removedOldCanopy']=local0.get('removedOldCanopy',0)+1
     elif q in before:after[q]=m;local0['materialChanges']+=1
     else:after[q]=m;local0['newNativeBlocks']+=1
    pack[i]=encode(chunk_nbt(cx,cz,after,**opts));u,v=raw_states(p[i]),raw_states(pack[i]);need({k for k in u.keys()|v.keys() if u.get(k)!=v.get(k)}=={k for k in j if before.get(k)!=after.get(k)},'unexpected vista actual raw change')
   raw=rebuild(orig,pack);need(records(raw)==pack,'native vista region roundtrip');rows[n]['sha256']=h(raw);rows[n]['dry_blocks']+=local0['newNativeBlocks']-local0['removedOldCanopy'];zip_item(dst,n,raw);proof[n]={'packets':sorted(by[n]),'sourceRegion':h(orig),'targetRegion':h(raw),**local0};count.update(local0)
  meta['dry_blocks']+=count['newNativeBlocks']-count['removedOldCanopy'];rec={'schema':'origins/macro-hunt-vistas/1','base':BASE,'vistas':sites,'conservativeNewRootColumns':roots,'regions':proof,'changes':dict(count),'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False};meta['composition']['macroHuntVistas']=rec;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF actual hunt-adjacent vistas; no spawn/resource authority.\n')
 return {'archive':h(out.read_bytes()),**rec}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('base','old','raster','relief','out'):p.add_argument(k,type=Path)
 print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
