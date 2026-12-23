"""Focused native material-only Stormcatch vista refinement; no occupancy change."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from pathlib import Path
from zipfile import ZipFile
from math import sin,cos
import json,sys
import numpy as np
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p)for p in ('','continental','qa','platform','zapdos','moltres','wildlife','wildlife/renewable_population','articuno','economy')]
from stormcatch_basin import plan,BASE
from stormcatch_gate_safety import EDITS as SAFE
from macro_native_landmass_build import h,need,region,records,payload,encode,rebuild,zip_item,raw_states
from offline_anvil import parse_chunk,chunk_nbt
from verify_early_nursery_world_combined import nursery_opts
from main_route_rock_relief import guard_data,solids
from late_cold_shore_habitats import wide
from verify_macro_late_landmarks import native_dry_graph
V2='774e98c31532b3ce0c2aaf3e5126b3a758844183069ba0e78e38d2383d514c1e'
def build(base,parent,surface,guards,topo,out):
    need((h(base.read_bytes()),h(parent.read_bytes()))==(BASE,V2),'wrong exact current basin source')
    g=guard_data(guards,topo);H,T,O,ramp,X,Z,extra,trees,links=plan(base,surface,g)
    roots={(x,z)for x,y,z,var in trees}
    root_buffer={(x+i,z+j)for x,z in roots for i in range(-2,3)for j in range(-2,3)}
    edits={};scopes=Counter()
    with ZipFile(parent)as p:
        r=wide(p,1803,290,110);oldGate=wide(p,1738,301,42)
    # Discontinuous exposed sediment courses following elevation and local
    # slope, never a uniform green wall or random per-block speckle. The
    # lower dry alluvial fan follows two actual low drainage depressions.
    for z in range(236,338):
        for x in range(1748,1856):
            i,j=x-X,z-Z
            if not H[j,i]or (x,z)in root_buffer or(x,z)in g:continue
            Y=int(T[j,i]);p=x,Y,z;old=r.get(p)
            if old is None or old['Name']not in ('minecraft:tuff','minecraft:moss_block','minecraft:andesite','minecraft:clay'):continue
            slope=max(abs(Y-int(T[j+b,i+a]))for a,b in ((1,0),(-1,0),(0,1),(0,-1))if H[j+b,i+a])
            meander=x-(1777+8*sin((z-262)/18)+5*cos(z/11))
            side=1.8*sin(x*.062+z*.041)+1.2*cos(z*.079-x*.041)
            stratum=(Y+2.5*sin(z*.055+x*.041)+1.7*cos(x*.08-z*.035))%13
            choose=None;scope=None
            if Y<=68:
                if abs(meander)<2.4+1.2*sin(z*.18):choose='clay';scope='tributary-silt'
                elif abs(meander)<8+2*sin(z*.11):choose='moss_block' if side>-.45 else 'tuff';scope='tributary-bank'
                elif side>1.35:choose='moss_block';scope='lower-meadow-patches'
                elif side<-.95 and sin(x*.27+z*.06)>.1:choose='andesite';scope='lower-gravel-fan'
            elif slope and Y>=73:
                if 2.0<stratum<5.1 and side>-.8:choose='andesite' if stratum<3.4 else 'tuff';scope='exposed-angled-sediment'
                elif 7.9<stratum<9.6 and side>.8:choose='cobbled_deepslate' if stratum<8.7 else 'tuff';scope='dark-mineral-stringer'
                elif 10.0<stratum<12.2 and side<-.7:choose='stone';scope='weathered-scar'
                elif old['Name']=='minecraft:moss_block'and side<-1.5:choose='andesite';scope='broken-moss'
            if choose and old['Name']!='minecraft:'+choose:
                edits[p]={'Name':'minecraft:'+choose};scopes[scope]+=1
    # The actual raised entrance tread is only materialized in new air by
    # V1/V2, never recolor a historical raw floor. A worn stone walkway
    # should read clearly from the old low approach, rather than hiding
    # in the same gray cliff.
    for (x,y,z),m in extra.items():
        if not(1730<=x<=1742 and 294<=z<=309):continue
        if O[z-Z,x-X]==-999 or y!=int(ramp[z-Z,x-X]):continue
        if oldGate.get((x,y,z),{}).get('Name')=='minecraft:andesite':
            edits[x,y,z]={'Name':'minecraft:polished_tuff'};scopes['worn-spillway-tread']+=1
    # Actual old raw no material touches: every recolored block is either
    # inside previously absent basin or exact new V1 ramp cell.
    need(len(edits)>=2000 and all(p[::2]not in g for p in edits),'focused vista texture treatment too small or protected')
    by=defaultdict(lambda:defaultdict(dict))
    for (x,y,z),s in edits.items():cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=s['Name']
    proof={};total=0
    with ZipFile(base)as b,ZipFile(parent)as a,ZipFile(out,'x')as dst:
        m=json.loads(a.read('geometry-receipt.json'));rows=m['regions']
        for n in sorted(rows):
            orig=a.read(n);need(h(orig)==rows[n]['sha256'],'wrong exact source region')
            if n not in by:zip_item(dst,n,orig);continue
            op=records(orig);baseline=records(b.read(n));p=dict(op);rx,rz=map(int,n[9:-4].split('.'));count=0
            for idx,e in sorted(by[n].items()):
                cx,cz=rx*32+idx%32,rz*32+idx//32;opts=nursery_opts(cx,cz);opts.update(macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,macro_vista_logs=True,late_cold_shore_sources=True,lamp_roof_shapes=True,reedlock_sedge_sources=True)
                before=parse_chunk(payload(op[idx]),cx,cz,**opts);prior=raw_states(baseline[idx])if idx in baseline else {}
                need(e.keys()<=before.keys()and not e.keys()&prior.keys(),'historical original native geometry would be recolored')
                p[idx]=encode(chunk_nbt(cx,cz,before|e,**{k:v for k,v in opts.items()if k!='extra_dry'}))
                aa,bb=raw_states(op[idx]),raw_states(p[idx]);need(aa.keys()==bb.keys()and {q for q in aa if aa[q]!=bb[q]}==e.keys()and all(bb[q]=={'Name':v}for q,v in e.items()),'material-only actual native delta mismatch')
                count+=len(e)
            rr=rebuild(orig,p);need(records(rr)==p and rr[4096:8192]==orig[4096:8192]and all(p[i]==v for i,v in op.items()if i not in by[n]),'material-only unrelated native packet altered')
            rows[n]['sha256']=h(rr);zip_item(dst,n,rr);total+=count;proof[n]={'changedPackets':sorted(by[n]),'materialChanges':count,'sourceRegion':h(orig),'targetRegion':h(rr)}
        need(total==len(edits),'native material change census mismatch')
        rec={'schema':'origins/stormcatch-focused-native-surface-weathering/1','base':V2,'original':BASE,'actualNativeMaterialChanges':total,'actualMaterialScopes':dict(scopes),'allNativeOccupancyExact':True,'allHistoricalOriginalRawStatesExact':True,'sourceWaterUnchanged':2283,'regions':proof,'visualApproval':False,'runtimeActivation':False}
        m['composition']['stormcatchSurfaceWeathering']=rec;zip_item(dst,'geometry-receipt.json',json.dumps(m,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF material-only Stormcatch basin weathering. No authority transfer or terrain occupancy change.\n')
    with ZipFile(parent)as b,ZipFile(out)as a:
        q=wide(b,1803,290,110);w=wide(a,1803,290,110)
        need(q.keys()==w.keys()and native_dry_graph(solids(q))==native_dry_graph(solids(w)),'actual focused material-only dry adjacency changed')
    return {'archive':h(out.read_bytes()),**rec}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('base','parent','surface','guards','topo','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
