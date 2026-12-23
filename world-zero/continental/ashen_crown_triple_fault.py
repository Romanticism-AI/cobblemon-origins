"""Fill three actual signed reserve fissures near Ashen Crown without rerouting the dungeon."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from pathlib import Path
from zipfile import ZipFile
from math import sin,cos
import json,sys,numpy as np
W=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife','wildlife/renewable_population','articuno','economy')]
import main_route_rock_relief as routes
from main_route_rock_relief import solids,guard_data,GUARDS,TOPO
from main_route_native_side_banks import X0,Z0,SURFACE,geology,rooted
from macro_native_landmass_build import records,payload,encode,rebuild,zip_item,h,need,raw_states,region
from verify_early_nursery_world_combined import nursery_opts
from offline_anvil import parse_chunk,chunk_nbt
from verify_macro_late_landmarks import native_dry_graph,distances

BASE='422979297de4a5b9033ef426e78f8fdb26d3f4b26614c767e3e01f407fcd9812'
X,Z=72,2163
CENTER=(X+77,Z-9)
RADIUS=53
NAME='Ashen Crown Triple Fault'
D4=((1,0),(-1,0),(0,1),(0,-1))
ANCHORS=((72,156,2163),(107,161,2144),(132,162,2128),(160,164,2143),(195,161,2141))
EXPECTED=((475,106,129,2136,2167),(688,133,161,2137,2171),(587,163,192,2143,2172))
FAULT_NAMES=('Cinder Fault','Obsidian Fault','Crown Fault')

def read_local(archive,radius):
    old=routes.R;routes.R=radius
    try:return routes.local(archive,*CENTER)
    finally:routes.R=old

def topology(before,after,roots,g):
    old=routes.R;routes.R=RADIUS
    try:return routes.route_proof(before,after,*CENTER,roots,g)
    finally:routes.R=old

def components(f):
    left=set(f);out=[]
    while left:
        p=min(left);left.remove(p);q=[p]
        for x,z in q:
            for dx,dz in D4:
                p=x+dx,z+dz
                if p in left:left.remove(p);q.append(p)
        out.append(q)
    return sorted(out,key=lambda q:min(x for x,z in q))

def material(k,x,y,z,Y,mid):
    # Cooled basalt flow through a dark valley floor; no flowing lava,
    # damage block, ore deposit or other gameplay material.
    i,j=x-X,z-Z;depth=Y-y
    vein=mid+round(2*sin(j*.18+k*.65))
    if depth==0:
        if abs(x-vein)<=2:m='smooth_basalt' if (j+k)%7 else 'blackstone'
        elif (i*3+j*5)%11 in (0,1):m='terracotta'
        elif (i+j)%5:m='basalt'
        else:m='blackstone'
        return {'Name':'minecraft:'+m}
    if depth<=3 and abs(x-vein)<=2:return {'Name':'minecraft:smooth_basalt'}
    return geology('moltres',x,y,z,Y,False)

def district(before,after):
    a,b=native_dry_graph(solids(before)),native_dry_graph(solids(after));out=[]
    for p in ANCHORS:
        need(p in a and p in b,'Ashen actual signed/exploration anchor absent')
        d,e=distances(a,p),distances(b,p);need(d==e,'actual Ashen anchor routes changed')
        out.append({'feet':p,'actualReachableDistancesExact':len(d),'orderedStepsToAnchors':[d.get(q) for q in ANCHORS]})
    need(out[0]['actualReachableDistancesExact']==729 and all(v['actualReachableDistancesExact']==3834 for v in out[1:]),'actual Ashen district census differs')
    need(out[1]['orderedStepsToAnchors'][1:]==[0,41,72,105] and out[-1]['orderedStepsToAnchors'][1:]==[105,76,37,0],'Ashen signed survey path differs')
    return {'actualBoundedProofRadiusBlocks':100,'anchors':out,'scopeNote':'bounded current native route window; no claim that separately bounded exploration marker is globally disconnected'}

def plan(base,surface,g):
    need(h(surface.read_bytes())==SURFACE,'wrong exact signed native reserve')
    owner=np.load(surface)['owner'];f=set();e={};sites={}
    with ZipFile(base) as a:
        r=read_local(a,RADIUS);w=read_local(a,100);cols=defaultdict(list);cache={}
        for x,y,z in w:cols[x,z].append(y)
        for j in range(-28,11):
            for i in range(33,122):
                x,z=X+i,Z+j;p=x,z
                if p in cols or p in g or int(owner[z-Z0,x-X0])!=3:continue
                cx,cz=x//16,z//16;n=region(cx,cz)
                if n not in cache:cache[n]=records(a.read(n)) if n in a.namelist() else {}
                need(cx%32+32*(cz%32) in cache[n],'new Ashen reserve chunk not previously materialized')
                f.add(p)
        comps=components(f);roster=tuple((len(q),min(x for x,z in q),max(x for x,z in q),min(z for x,z in q),max(z for x,z in q)) for q in comps)
        need(roster==EXPECTED,'exact three signed Ashen fissures differ')
        for k,q in enumerate(comps):
            mid=(min(x for x,z in q)+max(x for x,z in q))/2;edges={};heights={};patch={}
            for x,z in q:
                neighbours=[cols[x+dx,z+dz] for dx,dz in D4 if (x+dx,z+dz) in cols]
                if neighbours:
                    # Fit the absent slope to the actual lower face of the
                    # old thin plateau, but stay at least 3 blocks below its
                    # lowest adjacent top to avoid a new dry-route shortcut.
                    cap=min(max(v) for v in neighbours)-3
                    contact=min(min(v) for v in neighbours)+1
                    edges[x,z]=min(cap,contact),cap
            need(edges,'Ashen fissure lacks actual prior rock contacts')
            for x,z in q:
                i,j=x-X,z-Z
                Y=146+k*2+round((x-mid)**2*.013+max(0,-j-4)*.07+1.5*sin(i*.25)+cos(j*.31))
                Y=max(Y,max(height-abs(x-xx)-abs(z-zz) for (xx,zz),(height,_) in edges.items()))
                if (x,z) in edges:Y=min(Y,edges[x,z][1])
                heights[x,z]=Y
                for y in range(Y-25,Y+1):patch[x,y,z]=material(k,x,y,z,Y,mid)
            rt=rooted(r,patch)
            sites[FAULT_NAMES[k]]={'actualEmptyNativeColumns':len(q),'actualNativeBlocks':len(patch),
                                  'actualOldFaceBasedEdgeHeightRange':[min(v[0] for v in edges.values()),max(v[0] for v in edges.values())],
                                  'actualNativeHeightRange':[min(heights.values()),max(heights.values())],
                                  'actualRooting':rt,'nativeNewColumns':[[x,z,heights[x,z]-25,heights[x,z]] for x,z in sorted(q)],
                                  'materials':dict(Counter(v['Name'] for v in patch.values()))}
            e.update(patch)
        need(len(f)==1750 and len(e)==45500 and not w.keys()&e.keys(),'Ashen native fissure census differs')
        t=topology(r,r|e,f,g);rt=rooted(r,e);d=district(w,w|e)
        need(rt=={'actualNativeFaceContactVoxels':556,'actualRootedVolume':45500} and t['orderedPriorPairsExact']==329476 and t['oldReachableStances']==t['newReachableStances']==11297 and t['newlyReachableStances']==0,'Ashen exact retained geometry or dry topology differs')
    return e,{'name':NAME,'realm':'moltres','district':'Ashen Crown','proofCenterXZ':CENTER,'localProofRadius':RADIUS,
              'lore':'Three reconstructed volcanic fault floors beneath the old plateau and capstone survey ridge, separated by the original rock fins.',
              'nativeFaults':sites,'actualNativeNewColumns':len(f),'actualNativeAddedBlocks':len(e),'actualRooting':rt,
              'localTopology':t,'actualDistrict':d,'newGameplaySites':0,
              'mechanicsClaim':'solid lower cooled volcanic relief only, no resource, hazard, loot, quest or encounter approval'}

def build(base,surface,guard,topo,out):
    need(h(base.read_bytes())==BASE,'wrong exact split moraine parent')
    g=guard_data(guard,topo);edits,site=plan(base,surface,g);by=defaultdict(lambda:defaultdict(dict))
    for (x,y,z),s in edits.items():
        cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=s
    proof={}
    with ZipFile(base) as a,ZipFile(out,'x') as dst:
        meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions']
        for n in sorted(rows):
            original=a.read(n);need(h(original)==rows[n]['sha256'],'prior native region digest mismatch')
            if n not in by:zip_item(dst,n,original);continue
            packets=records(original);pack=dict(packets);rx,rz=map(int,n[9:-4].split('.'));count=0
            for i,j in by[n].items():
                need(i in packets,'new Ashen fault chunk is not previously materialized');cx,cz=rx*32+i%32,rz*32+i//32
                opts=nursery_opts(cx,cz);opts.update(macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,macro_vista_logs=True,late_cold_shore_sources=True,lamp_roof_shapes=True)
                before=parse_chunk(payload(packets[i]),cx,cz,**opts)
                need(not {p[::2] for p in before}&{p[::2] for p in j},'old native occupied column overwritten')
                after=before|{k:s['Name'] for k,s in j.items()};writeopts={k:v for k,v in opts.items() if k!='extra_dry'}
                pack[i]=encode(chunk_nbt(cx,cz,after,**writeopts));need(parse_chunk(payload(pack[i]),cx,cz,**opts)==after,'native Ashen fault codec roundtrip differs')
                u,v=raw_states(packets[i]),raw_states(pack[i]);need(v.keys()-u.keys()==j.keys() and all(v[k]==u[k] for k in u) and all(v[k]==s for k,s in j.items()),'actual native fault state additions differ')
                count+=len(j)
            rr=rebuild(original,pack);need(records(rr)==pack and rr[4096:8192]==original[4096:8192],'native fault region/header differs')
            need(all(pack[i]==packets[i] for i in packets if i not in by[n]),'unrelated prior native packet differs')
            rows[n]['sha256']=h(rr);rows[n]['dry_blocks']+=count;zip_item(dst,n,rr)
            proof[n]={'packets':sorted(by[n]),'sourceRegion':h(original),'targetRegion':h(rr),'nativeAddedBlocks':count}
        meta['dry_blocks']+=len(edits)
        rec={'schema':'origins/ashen-crown-triple-fault/1','base':BASE,'signedReserveFootprint':SURFACE,'protectedColumns':GUARDS,'priorTopology':TOPO,'site':site,'regions':proof,'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False}
        meta['composition']['ashenCrownTripleFault']=rec
        zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n')
        zip_item(dst,'README.txt',b'OFF rooted Ashen Crown volcanic fault floors, no new gameplay or authority.\n')
    with ZipFile(base) as a,ZipFile(out) as b:
        old,new=read_local(a,RADIUS),read_local(b,RADIUS);ow,nw=read_local(a,100),read_local(b,100);roots={p[::2] for p in edits}
        need(new==old|edits and nw==ow|edits and rooted(old,edits)==site['actualRooting'],'actual fault postwrite native source differs')
        need(topology(old,new,roots,g)==site['localTopology'] and district(ow,nw)==site['actualDistrict'],'actual postwrite fault routes differ')
    return {'archive':h(out.read_bytes()),**rec,'actualPostWriteLocalAndDistrictNativeProof':True}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','surface','guard','topo','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
