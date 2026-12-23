"""Close the actual signed Zapdos reserve hollow east of Rushwater freight road."""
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

BASE='c3e31580d2968eb6ee908ff9be676c9842ab89fab9bf0b8dbd649064def6aa07'
X,Z=1051,708
CENTER=(X,Z-62)
RADIUS=40
NAME='Rushwater Silt Hollow'
D4=((1,0),(-1,0),(0,1),(0,-1))
ANCHORS=((1051,73,708),(974,76,651),(1035,74,686),(959,67,612))
ANCHOR_STEPS=((0,134,38,188),(134,0,96,54),(38,96,0,150),(188,54,150,0))
NEW_CHUNKS={(65,40),(66,40)}

def read_local(arc,radius):
    old=routes.R;routes.R=radius
    try:return routes.local(arc,*CENTER)
    finally:routes.R=old

def topology(before,after,roots,g):
    old=routes.R;routes.R=RADIUS
    try:return routes.route_proof(before,after,*CENTER,roots,g)
    finally:routes.R=old

def material(x,y,z,Y,mid):
    i,j=x-X,z-Z;depth=Y-y
    # The low trough is dry silty clay, residual moss and tuff. Do not
    # invent new water, fishing spots or gathering nodes on this floor.
    seam=mid+round(5*sin((j+62)*.12))
    if abs(x-seam)<=2 and depth<=1:
        return {'Name':'minecraft:'+('clay' if (i+j)%7 else 'andesite')}
    if depth==0:
        return {'Name':'minecraft:'+('moss_block' if (i*2+j)%7<5 else 'andesite')}
    return geology('zapdos',x,y,z,Y,False)

def district(before,after):
    a,b=native_dry_graph(solids(before)),native_dry_graph(solids(after));out=[]
    for p,expected in zip(ANCHORS,ANCHOR_STEPS):
        need(p in a and p in b,'Rushwater actual freight/retreat anchor absent')
        d,e=distances(a,p),distances(b,p)
        need(d==e and len(d)==29839 and tuple(d.get(q) for q in ANCHORS)==expected,'existing entire Rushwater bounded district dry routes differ')
        out.append({'feet':p,'actualReachableDistancesExact':len(d),'orderedStepsToAnchors':expected})
    return {'actualBoundedProofRadiusBlocks':100,'anchors':out,'labels':['macro basin5 marker','old freight western gate','old freight eastern gate','Rushwater Flats dry retreat']}

def plan(base,surface,g):
    need(h(surface.read_bytes())==SURFACE,'wrong exact signed reserve raster')
    owner=np.load(surface)['owner'];f=set();e={};new=Counter()
    with ZipFile(base) as a:
        r=read_local(a,RADIUS);w=read_local(a,100);cols=defaultdict(list);cache={}
        for x,y,z in w:cols[x,z].append(y)
        water={p[::2] for p,s in w.items() if s['Name']=='minecraft:water'}
        wet={(x+dx,z+dz) for x,z in water for dx in (-1,0,1) for dz in (-1,0,1)}
        need(not water,'unexpected prior water source in this exact bounded proof')
        for i in range(-30,28):
            for j in range(-82,-42):
                x,z=X+i,Z+j;p=x,z
                if p in cols or int(owner[z-Z0,x-X0])!=2:continue
                need(p not in g and p not in wet,'actual reserve gap touches protected column or water rim')
                cx,cz=x//16,z//16;n=region(cx,cz)
                if n not in cache:
                    need(n in a.namelist(),'unapproved new native region')
                    cache[n]=records(a.read(n))
                if cx%32+32*(cz%32) not in cache[n]:new[cx,cz]+=1
                f.add(p)
        need(len(f)==1327 and new==Counter({p:256 for p in NEW_CHUNKS}),'wrong exact two wholly signed new packet scopes')
        reached={min(f)};q=list(reached)
        for x,z in q:
            for dx,dz in D4:
                p=x+dx,z+dz
                if p in f and p not in reached:reached.add(p);q.append(p)
        need(reached==f,'Rushwater gap must be one complete irregular component')
        mid=(min(x for x,z in f)+max(x for x,z in f))/2;edges={};heights={}
        for x,z in f:
            neighbours=[cols[x+dx,z+dz] for dx,dz in D4 if (x+dx,z+dz) in cols]
            if neighbours:
                cap=min(max(v) for v in neighbours)-3;contact=min(min(v) for v in neighbours)+1
                edges[x,z]=min(cap,contact),cap
        need(edges,'actual Rushwater lower bank lacks old face contact')
        for x,z in f:
            i,j=x-X,z-Z;Y=55+round((x-mid)**2*.003+(j+62)*.04+1.2*cos(i*.19)+sin(j*.25))
            Y=max(Y,max(h-abs(x-xx)-abs(z-zz) for (xx,zz),(h,_) in edges.items()))
            if (x,z) in edges:Y=min(Y,edges[x,z][1])
            heights[x,z]=Y
            for y in range(Y-19,Y+1):e[x,y,z]=material(x,y,z,Y,mid)
        need(len(e)==26540 and not w.keys()&e.keys(),'actual Rushwater hollow footprint differs')
        t=topology(r,r|e,f,g);rt=rooted(r,e);d=district(w,w|e)
        need(rt=={'actualNativeFaceContactVoxels':313,'actualRootedVolume':26540} and t['orderedPriorPairsExact']==121801 and t['oldReachableStances']==t['newReachableStances']==5156 and t['newlyReachableStances']==0,'actual Rushwater prior native topology differs')
    return e,{'name':NAME,'realm':'zapdos','district':'Rushwater freight district','proofCenterXZ':CENTER,'localProofRadius':RADIUS,
              'lore':'A lower, clay-lined rain hollow below the old alluvial freight ridge, framed by the actual prior bank. The dry silt floor closes a formerly unmaterialized reserve seam.',
              'actualNativeNewColumns':len(f),'actualNativeAddedBlocks':len(e),'actualNewWholeReserveChunks':[list(p) for p in sorted(NEW_CHUNKS)],
              'nativeNewColumns':[[x,z,heights[x,z]-19,heights[x,z]] for x,z in sorted(f)],
              'actualOldFaceBasedEdgeHeightRange':[min(v[0] for v in edges.values()),max(v[0] for v in edges.values())],
              'actualNativeHeightRange':[min(heights.values()),max(heights.values())],
              'materials':dict(Counter(v['Name'] for v in e.values())),'actualRooting':rt,
              'localTopology':t,'actualDistrict':d,'newGameplaySites':0,
              'mechanicsClaim':'scenery only; isolated lower dry hollow, no water, fishing, paid gathering, loot or native spawn authority'}

def build(base,surface,guard,topo,out):
    need(h(base.read_bytes())==BASE,'wrong exact Ashen Triple Fault parent')
    g=guard_data(guard,topo);edits,site=plan(base,surface,g);by=defaultdict(lambda:defaultdict(dict))
    for (x,y,z),s in edits.items():
        cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=s
    proof={};actual_new=set()
    with ZipFile(base) as a,ZipFile(out,'x') as dst:
        meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions']
        need(by.keys()<=rows.keys(),'unapproved new region in Rushwater successor')
        for n in sorted(rows):
            original=a.read(n);need(h(original)==rows[n]['sha256'],'prior region digest mismatch')
            if n not in by:zip_item(dst,n,original);continue
            packets=records(original);pack=dict(packets);rx,rz=map(int,n[9:-4].split('.'));count=0;new_packets=[]
            for i,j in by[n].items():
                cx,cz=rx*32+i%32,rz*32+i//32;opts=nursery_opts(cx,cz)
                opts.update(macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,macro_vista_logs=True,late_cold_shore_sources=True,lamp_roof_shapes=True)
                if i in packets:before=parse_chunk(payload(packets[i]),cx,cz,**opts);u=raw_states(packets[i])
                else:
                    need((cx,cz) in NEW_CHUNKS and len({p[::2] for p in j})==256,'new native packet must cover one wholly signed reserve chunk')
                    before={};u={};actual_new.add((cx,cz));new_packets.append(i)
                need(not {p[::2] for p in before}&{p[::2] for p in j},'native old occupied column rewritten')
                after=before|{k:s['Name'] for k,s in j.items()};writeopts={k:v for k,v in opts.items() if k!='extra_dry'}
                pack[i]=encode(chunk_nbt(cx,cz,after,**writeopts));need(parse_chunk(payload(pack[i]),cx,cz,**opts)==after,'native silt hollow codec roundtrip differs')
                v=raw_states(pack[i]);need(v.keys()-u.keys()==j.keys() and all(v[k]==u[k] for k in u) and all(v[k]==s for k,s in j.items()),'actual native silt hollow raw additions differ');count+=len(j)
            rr=rebuild(original,pack);need(records(rr)==pack and rr[4096:8192]==original[4096:8192],'old region native header changed')
            need(all(pack[i]==packets[i] for i in packets if i not in by[n]) and len(pack)-len(packets)==len(new_packets),'unrelated prior packet or new packet census differs')
            rows[n]['sha256']=h(rr);rows[n]['dry_blocks']+=count;rows[n]['chunks']+=len(new_packets);zip_item(dst,n,rr)
            proof[n]={'packets':sorted(by[n]),'newPackets':sorted(new_packets),'sourceRegion':h(original),'targetRegion':h(rr),'nativeAddedBlocks':count}
        need(actual_new==NEW_CHUNKS,'actual two new native chunk identities differ')
        meta['terrain_chunks']+=len(actual_new);meta['dry_blocks']+=len(edits)
        rec={'schema':'origins/rushwater-silt-hollow/1','base':BASE,'signedReserveFootprint':SURFACE,'protectedColumns':GUARDS,'priorTopology':TOPO,
             'site':site,'regions':proof,'actualNativeNewChunks':len(actual_new),'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False}
        meta['composition']['rushwaterSiltHollow']=rec
        zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n')
        zip_item(dst,'README.txt',b'OFF rooted Rushwater silt hollow on signed reserve; two previously absent full chunks, no gameplay or authority.\n')
    with ZipFile(base) as a,ZipFile(out) as b:
        old,new=read_local(a,RADIUS),read_local(b,RADIUS);ow,nw=read_local(a,100),read_local(b,100);roots={p[::2] for p in edits}
        need(new==old|edits and nw==ow|edits and rooted(old,edits)==site['actualRooting'],'actual native silt hollow postwrite raw differs')
        need(topology(old,new,roots,g)==site['localTopology'] and district(ow,nw)==site['actualDistrict'],'actual native silt hollow postwrite routes differ')
    return {'archive':h(out.read_bytes()),**rec,'actualPostWriteLocalAndDistrictNativeProof':True}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','surface','guard','topo','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
