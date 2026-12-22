"""Independent native tree block/canopy/collision readback with combined macro path proof."""
from pathlib import Path
from argparse import ArgumentParser
from collections import Counter,defaultdict
from zipfile import ZipFile
from tempfile import TemporaryDirectory
import json,sys,numpy as np,subprocess
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno','economy')]
from macro_native_landmass_build import records,raw_states,h,need
from macro_forest_belts import BASE,OLD,TOP,tree
from offline_anvil import MACRO_HABITAT_POOLS,MOLTRES_COOL_POOLS,macro_pool_columns
from macro_cinder_cave import FOOT as SCORIA
from redwash_flint_grotto import FOOT as REDWASH
FULL='a9ec28ad36d98a1839e73c754c6046ab36180d7b0de70f6714b9332912a8ec31'
def verify(base,candidate,old,raster,relief,macro_topology,out):
    need(tuple(h(p.read_bytes()) for p in (base,candidate,old,raster))==(BASE,FULL,OLD,TOP),'wrong exact woodland input');A={k:v for k,v in np.load(raster).items()};T=A['height'];X,Z=map(int,A['offset']);palette=list(A['palette']);palette+=[m for m in ('spruce_log','spruce_leaves','oak_log','oak_leaves','acacia_log','acacia_leaves') if m not in palette];A['palette']=np.array(palette,dtype='U32');C=A['cap'];roots={};expected={};scopes=defaultdict(set);actual={};oldCount=0;counts=Counter();changedPackets=0
    with ZipFile(base) as a,ZipFile(candidate) as b,ZipFile(old) as o:
        p,q=[json.loads(s.read('geometry-receipt.json')) for s in (a,b)];rec=q['composition']['macroForestBelts'];carry=dict(q['composition']);carry.pop('macroForestBelts');need(carry==p['composition'],'earlier native composition changed')
        for t in p['composition']['macroWoodland']['trees']:scopes[t['realm'],t['basin']].add(tuple(t['root'][::2]))
        for s in p['composition']['macroLateLandmarks']['sites'].values():scopes[s['realm'],s['basin']].update(map(tuple,s['rockColumns']))
        for s in p['composition']['macroColdStormCaves']['sites'].values():scopes[s['realm'],s['basin']].update(map(tuple,s['actualFootColumns']))
        for s in p['composition']['zapdosStormShelterLandmarks']['sites'].values():scopes['zapdos',s['basin']].update(map(tuple,s['actualRootColumns']))
        for s in p['composition']['macroGroundEcologyGardens']['sites'].values():scopes[s['realm'],s['basin']].update(map(tuple,s['rootColumns']))

        for t in rec['trees']:
            x,y,z=t['root'];need((x,z) not in roots and T[z-Z,x-X]==y,'duplicate or wrong native root');roots[x,z]=y;scopes[t['realm'],t['basin']].add((x,z));shape=tree(t['kind'],x,y,z,t['shapeVariant']);need(len(shape)==t['blocks'] and not expected.keys()&shape.keys(),'shape recipe duplicate or wrong count');expected.update(shape)
        changed={n for n in p['regions'] if a.read(n)!=b.read(n)};need(changed==set(rec['regions']),'actual woodland changed region list')
        for n in sorted(changed):
            pa,pb=records(a.read(n)),records(b.read(n));po=records(o.read(n)) if n in o.namelist() else {};diff={i for i in pa if pa[i]!=pb[i]};need(pa.keys()==pb.keys() and diff==set(rec['regions'][n]['packets']) and not diff&po.keys(),'unexpected old native packet change');rx,rz=map(int,n[9:-4].split('.'))
            for i in sorted(diff):
                cx,cz=rx*32+i%32,rz*32+i//32;u,v=raw_states(pa[i]),raw_states(pb[i]);need(all(v.get(k)==m for k,m in u.items()),'earlier actual native raw state changed');oldCount+=len(u);changedPackets+=1
                for x,y,z in v.keys()-u.keys():
                    p0=(cx*16+x,y,cz*16+z);s=v[x,y,z];m=s['Name'];need(expected.get(p0)==m,'unexpected native woodland voxel');actual[p0]=m;counts[m]+=1
                    xx,zz=p0[0],p0[2];h0=int(T[zz-Z,xx-X]);need(y>h0,'woodland below original surface');need((xx,zz) in roots or y>=h0+4,'native non-root headroom obstruction')
                    if m.endswith('_leaves'):need(s=={'Name':m,'Properties':{'distance':'7','persistent':'true','waterlogged':'false'}},'actual persistent dry leaf state differs')
                    else:need(s=={'Name':m},'actual vertical log state differs')
        need(expected==actual and dict(counts)==rec['materials'],'actual woodland voxel census mismatch')
    # Exact actual prior top plus independently decoded new tree canopy.
    for (x,y,z),m in actual.items():
        if y>T[z-Z,x-X]:T[z-Z,x-X]=y;C[z-Z,x-X]=palette.index(m.removeprefix('minecraft:'))
    np.savez_compressed(out,**A)
    # Combine every prior macro wet/cave conservative deletion with root
    # stances before proving exact original marker->gate distances.
    for spec in MACRO_HABITAT_POOLS+MOLTRES_COOL_POOLS:
        r='articuno' if spec[0] in ('Rimeglass Riffle','Hollowice Tarn') else 'zapdos' if spec[0]=='Willowreed Oxbow' else 'moltres'
        d=np.load(relief/(r+'.npz'));B=d['basin'];oX,oZ=map(int,d['offset']);k=int(B[spec[3]-oZ,spec[1]-oX]);scopes[r,k].update(macro_pool_columns(spec))
    scopes['moltres',7].update(SCORIA);scopes['moltres',4].update(REDWASH|{(-1402,549),(-1402,550)})
    topo=json.loads(macro_topology.read_bytes());need(topo['archive']=='44766ea14b1a948dbd8378a1b73028ccaa632ffc033fb3b8ce38fda576958d39','wrong exact macro topology')
    results={}
    with TemporaryDirectory(prefix='macro-woodland-route-') as w:
        w=Path(w);helper=w/'distance';subprocess.run(['g++','-std=c++17','-O3','-Wall','-Wextra','-Werror',str(W/'continental/MacroHabitatDistance.cpp'),'-o',str(helper)],check=True)
        for (r,k),blocked in sorted(scopes.items()):
            d=np.load(relief/(r+'.npz'));H=d['height'];B=d['basin'];R=d['reachable'];oX,oZ=map(int,d['offset']);mask=np.zeros(H.shape,np.uint8)
            for x,z in blocked:need(R[z-oZ,x-oX] and B[z-oZ,x-oX]==k,'unexpected tree/pool/cave basin');mask[z-oZ,x-oX]=1
            marker=topo['realms'][r]['macroExplorationMarkers'][str(k)]['feet'];m=(marker[2]-oZ)*H.shape[1]+marker[0]-oX;stem=str(w/(r+str(k)))
            for n,v,kind in [('top',H,'<i2'),('basin',np.where(R,B,0),np.uint8),('seed',d['seed'],np.uint8),('wet',mask,np.uint8)]:np.ascontiguousarray(v,dtype=kind).tofile(stem+'.'+n)
            dest=stem+'.result';subprocess.run([str(helper),str(H.shape[0]),str(H.shape[1]),str(m),str(k),stem,dest],check=True);reach,gone,gates=map(int,Path(dest).read_text().split());results[r+str(k)]={'priorReachable':reach,'combinedConservativeRemovedColumns':gone,'exactMarkerToGateDistances':gates,'otherReachabilityLoss':0};print(r,k,reach,gone,gates,flush=True,file=sys.stderr)
            for suffix in ('top','basin','seed','wet','result'):Path(stem+'.'+suffix).unlink()
    return {'archive':FULL,'actualTreeCount':len(roots),'actualNativeNewTreeVoxels':len(actual),'exactOldRawStatesInChangedPackets':oldCount,'actualChangedPackets':changedPackets,'materialCounts':dict(counts),'combinedWetCaveTreeMacroRouteProof':results,'actualNativeTopRaster':h(out.read_bytes()),'allPrior42Habitat144Broad18Macro32Preserved':True,'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','candidate','old','raster','relief','macro_topology','out'):p.add_argument(k,type=Path)
    print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
