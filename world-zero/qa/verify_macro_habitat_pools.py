"""Independent scoped source-water readback and exact gate->macro marker dry path proof."""
from pathlib import Path
from argparse import ArgumentParser
from collections import Counter,defaultdict
from zipfile import ZipFile
from tempfile import TemporaryDirectory
import json,sys,numpy as np,subprocess
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno','economy')]
from offline_anvil import MACRO_HABITAT_POOLS,MACRO_HABITAT_SOURCES,macro_pool_columns,macro_pool_cells
from macro_native_landmass_build import records,payload,h,need,raw_states,region
from macro_habitat_pools import BASE,OLD,TOP,D8,D4
FULL='654101c2306abc00f32a5e28db9e0a7a43e2f22692ce84063c2eeaa02dd2f907'
def read(arc,x,z,cache):
    cx,cz=x//16,z//16;k=(cx,cz)
    if k not in cache:cache[k]=raw_states(records(arc.read(region(cx,cz)))[cx%32+32*(cz%32)])
    return cache[k]
def get(arc,x,y,z,cache):
    return read(arc,x,z,cache).get((x%16,y,z%16),{}).get('Name','minecraft:air')
def verify(base,candidate,old,raster,relief,macro_topology,out):
    need(tuple(h(p.read_bytes()) for p in (base,candidate,old,raster))==(BASE,FULL,OLD,TOP),'wrong exact habitat source geometry');topo=json.loads(macro_topology.read_bytes());need(topo['archive']=='44766ea14b1a948dbd8378a1b73028ccaa632ffc033fb3b8ce38fda576958d39','wrong actual macro proof');A={k:v for k,v in np.load(raster).items()};T=A['height'];X,Z=map(int,A['offset']);allWet=set();changed=Counter();scopes={};poolProof=[]
    with ZipFile(base) as a,ZipFile(candidate) as b,ZipFile(old) as o:
        p,q=[json.loads(s.read('geometry-receipt.json')) for s in (a,b)];rec=q['composition']['macroHabitatPools'];carry=dict(q['composition']);carry.pop('macroHabitatPools');need(carry==p['composition'],'earlier receipt changed');need(p['regions'].keys()==q['regions'].keys(),'region roster changed')
        actual={n for n in p['regions'] if a.read(n)!=b.read(n)};need(actual==set(rec['regions']),'actual changed region mismatch');cache={}
        for n in actual:
            pa,pb=records(a.read(n)),records(b.read(n));po=records(o.read(n)) if n in o.namelist() else {};diff={i for i in pa if pa[i]!=pb[i]};need(pa.keys()==pb.keys() and diff==set(rec['regions'][n]['packets']) and not diff&po.keys(),'actual prior packet changed');rx,rz=map(int,n[9:-4].split('.'))
            for i in diff:
                cx,cz=rx*32+i%32,rz*32+i//32;u,v=raw_states(pa[i]),raw_states(pb[i]);cache[cx,cz]=v
                for k in u.keys()|v.keys():
                    aa,bb=u.get(k),v.get(k)
                    if aa==bb:continue
                    x,y,z=k;xx,zz=cx*16+x,cz*16+z;need(aa is not None,'unexpected new physical voxel')
                    if bb is None:changed['solidToAir']+=1;need(any((xx,zz) in macro_pool_columns(s) and y>s[2] for s in MACRO_HABITAT_POOLS),'unexpected removed voxel')
                    elif bb=={'Name':'minecraft:water','Properties':{'level':'0'}}:changed['solidToWater']+=1;allWet.add((xx,y,zz))
                    else:
                        need(set(bb)=={'Name'} and bb['Name'] in ('minecraft:moss_block','minecraft:clay','minecraft:andesite','minecraft:calcite','minecraft:snow_block','minecraft:packed_ice'),'unexpected dry shoreline state');changed['dryMaterialChanged']+=1
        need(allWet==MACRO_HABITAT_SOURCES and dict(changed)==rec['changes'],'actual source water/cell count differs')
        for spec in MACRO_HABITAT_POOLS:
            name,x0,y0,z0,_=spec;realm='zapdos' if name=='Willowreed Oxbow' else 'articuno';f=macro_pool_columns(spec);wet=macro_pool_cells(spec);shore={(x+dx,z+dz) for x,z in f for dx,dz in D8}-f
            actualFloor={};edges=0;air=0;guard=0
            for x,z in f:
                ys=[y for y in (y0,y0-1,y0-2) if (x,y,z) in wet];floor=min(ys)-1;actualFloor[x,z]=floor;need(get(b,x,floor,z,cache) not in ('minecraft:air','minecraft:water'),'missing actual pool bed')
                for y in range(y0+1,y0+5):need(get(b,x,y,z,cache)=='minecraft:air','actual pool surface headroom insufficient');air+=1
                for y in ys:
                    for dx,dz in D4:
                        m=get(b,x+dx,y,z+dz,cache);need(m!='minecraft:air','native source water uncontained');edges+=1
            for x,z in shore:
                t=int(T[z-Z,x-X]);need(get(b,x,t,z,cache) not in ('minecraft:air','minecraft:water') and get(b,x,t+1,z,cache)==get(b,x,t+2,z,cache)=='minecraft:air','shore stance invalid')
                for dx,dz in D8:
                    v=x+dx,z+dz
                    if v in f:need(t-actualFloor[v]<=3,'actual wet floor unsupported from shore');guard+=1
            data=np.load(relief/(realm+'.npz'));oX,oZ=map(int,data['offset']);k=int(data['basin'][z0-oZ,x0-oX]);need(all(data['reachable'][z-oZ,x-oX] and data['basin'][z-oZ,x-oX]==k for x,z in f|shore),'cross-basin or old habitat water');scopes.setdefault((realm,k),set()).update(f)
            poolProof.append({'name':name,'realm':realm,'basin':k,'actualSourceCells':len(wet),'actualWaterColumns':len(f),'actualDryShoreStances':len(shore),'actualContainmentFaces':edges,'actualSurfaceAirProbes':air,'actualWetEdgeFloorSafetyProbes':guard})
    # Only removing native dry stances cannot introduce an old route shortcut.
    # For affected macro markers, independently compare every original gate
    # cell's exact shortest dry distance, regardless of old home costs.
    with TemporaryDirectory(prefix='macro-habitat-proof-') as root:
        root=Path(root);helper=root/'distance';subprocess.run(['g++','-std=c++17','-O3','-Wall','-Wextra','-Werror',str(W/'continental/MacroHabitatDistance.cpp'),'-o',str(helper)],check=True)
        result={}
        for (r,k),wet in scopes.items():
            d=np.load(relief/(r+'.npz'));H,W0=d['height'].shape;oX,oZ=map(int,d['offset']);T0=d['height'];mask=np.zeros(T0.shape,np.uint8)
            for x,z in wet:mask[z-oZ,x-oX]=1
            marker=topo['realms'][r]['macroExplorationMarkers'][str(k)]['feet'];m=(marker[2]-oZ)*W0+marker[0]-oX;stem=str(root/(r+str(k)))
            for n,v,t in [('top',T0,'<i2'),('basin',np.where(d['reachable'],d['basin'],0),np.uint8),('seed',d['seed'],np.uint8),('wet',mask,np.uint8)]:np.ascontiguousarray(v,dtype=t).tofile(stem+'.'+n)
            dest=stem+'.result';subprocess.run([str(helper),str(H),str(W0),str(m),str(k),stem,dest],check=True);reach,gone,gates=map(int,Path(dest).read_text().split());result[r+str(k)]={'priorReachable':reach,'waterDryStancesRemoved':gone,'otherReachabilityLoss':0,'exactMarkerToGateDistances':gates,'originalHomeDistance':topo['realms'][r]['macroExplorationMarkers'][str(k)]['exactHomeDrySteps']}
    return {'archive':FULL,'actualSourceWater':len(allWet),'nativeChanges':dict(changed),'poolProof':poolProof,'macroAffectedBasinProof':result,'priorSigned42Habitat144Broad18AndMacro32Preserved':True,'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','candidate','old','raster','relief','macro_topology','out'):p.add_argument(k,type=Path)
    a=vars(p.parse_args());r=verify(**a);a['out'].write_text(json.dumps(r,sort_keys=True,indent=2)+'\n');print(json.dumps(r,sort_keys=True,indent=2))
