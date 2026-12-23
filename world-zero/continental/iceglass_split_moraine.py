"""Close two actual missing signed Articuno reserve troughs with rooted glacial relief."""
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
from iceglass_lamp_house import wide,DUNGEON
from iceglass_survey_terrace import X,Z,ENTRY,LOOK
from macro_native_landmass_build import records,payload,encode,rebuild,zip_item,h,need,raw_states,region
from verify_early_nursery_world_combined import nursery_opts
from offline_anvil import parse_chunk,chunk_nbt
from verify_macro_late_landmarks import native_dry_graph,distances

BASE='59071a7ab035fc3bc0faaf327e692ed080007e3f0da135375c695fa050e76525'
CENTER=(X-25,Z-24)
RADIUS=45
NAME='Iceglass Split Moraine'

def local(arc):
    old=routes.R;routes.R=RADIUS
    try:return routes.local(arc,*CENTER)
    finally:routes.R=old

def topology(before,after,roots,g):
    old=routes.R;routes.R=RADIUS
    try:return routes.route_proof(before,after,*CENTER,roots,g)
    finally:routes.R=old

def footprint():
    """Two curving, deliberately low glacial deposits; no rectangle fill."""
    for j in range(-18,8):
        left=-46+max(0,-j-13)//2+max(0,j-1)//2
        right=-13-max(0,-j-13)//2-max(0,j-2)//3
        for i in range(left,right+1):
            y=104+round(abs(i+30)*.23+max(0,j+4)*.28+1.4*sin(i*.28)+.8*cos(j*.4))
            yield ('West Moraine',i,j,y)
    for j in range(-56,-25):
        left=-45+round((j+55)*.55);right=-12+round((j+55)*.25)
        for i in range(left,right+1):
            y=99+round((i+25)**2*.005+(j+38)*.05+1.5*sin(i*.25)+cos(j*.3))
            yield ('North Moraine',i,j,y)

def material(trough,i,j,y,Y):
    # Thin continuous exposed solid ice tongue along the lower glacial
    # bed, bordered by pale morainic rubble and local snow. It is neither
    # a water/fishing source nor a paid-resource marker.
    if trough=='West Moraine':mid=-31+round(3*sin(j*.17))
    else:mid=-25+round(3*cos((j+43)*.2))
    k=abs(i-mid);depth=Y-y
    if k<=1 and depth<=2:
        m='blue_ice' if k==0 and depth==1 and (j%5 in (0,1)) else 'packed_ice'
        return {'Name':'minecraft:'+m}
    if 1<k<=3 and depth==0:
        return {'Name':'minecraft:'+('calcite' if (i+j)%4 else 'andesite')}
    return geology('articuno',X+i,y,Z+j,Y,False)

def district(before,after):
    a,b=native_dry_graph(solids(before)),native_dry_graph(solids(after))
    d,e=distances(a,DUNGEON),distances(b,DUNGEON)
    need(d==e and d[ENTRY]==81 and d[LOOK]==86 and distances(b,LOOK)[DUNGEON]==86,'old actual Iceglass district or survey route changed')
    return {'actualPriorDistrictStancesAndDistancesExact':len(d),'actualDungeonToSurveyEntrySteps':81,
            'actualReciprocalDungeonToLookoutSteps':86}

def plan(base,surface,g):
    need(h(surface.read_bytes())==SURFACE,'wrong exact signed native reserve raster')
    owner=np.load(surface)['owner'];sites=defaultdict(list);e={};f=set()
    with ZipFile(base) as a:
        r=local(a);w=wide(a);top={p[::2] for p in w};cache={}
        for trough,i,j,Y in footprint():
            x,z=X+i,Z+j;p=x,z
            if p in top or p in g or int(owner[z-Z0,x-X0])!=1:continue
            cx,cz=x//16,z//16;n=region(cx,cz)
            if n not in cache:cache[n]=records(a.read(n)) if n in a.namelist() else {}
            need(cx%32+32*(cz%32) in cache[n],'new morainic reserve chunk not previously materialized')
            need(p not in f,'duplicate morainic horizontal column')
            f.add(p);sites[trough].append([x,z,Y-23,Y])
            for y in range(Y-23,Y+1):e[x,y,z]=material(trough,i,j,y,Y)
        need({k:len(v) for k,v in sites.items()}=={'West Moraine':497,'North Moraine':538} and len(f)==1035 and len(e)==24840 and not e.keys()&w.keys(),'native glacial trough gap roster differs')
        t=topology(r,r|e,f,g);rt=rooted(r,e);dt=district(w,w|e)
        need(t['orderedPriorPairsExact']==135424 and t['oldReachableStances']==t['newReachableStances']==5740 and t['newlyReachableStances']==0 and rt=={'actualNativeFaceContactVoxels':252,'actualRootedVolume':24840},'native trough geometry or topology differs')
    return e,{'name':NAME,'realm':'articuno','district':'Iceglass Relay','actualProofCenterXZ':CENTER,'actualProofRadius':RADIUS,
              'lore':'Two lower moraine deposits close the glacial fracture visible below the old survey terrace, keeping the ice tongue below the established ridge routes.',
              'nativeNewColumnsByTrough':{k:sorted(v) for k,v in sites.items()},
              'actualNativeNewColumns':len(f),'actualNativeAddedBlocks':len(e),'materials':dict(Counter(s['Name'] for s in e.values())),
              'actualRooting':rt,'localTopology':t,'actualDistrict':dt,
              'newGameplaySites':0,'mechanicsClaim':'scenery only; isolated lower glacial surfaces, no approved spawns, mining, fishing or interaction'}

def build(base,surface,guard,topo,out):
    need(h(base.read_bytes())==BASE,'wrong exact industrial-depth parent')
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
                need(i in packets,'new morainic chunk is not previously materialized')
                cx,cz=rx*32+i%32,rz*32+i//32;opts=nursery_opts(cx,cz)
                opts.update(macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,macro_vista_logs=True,late_cold_shore_sources=True,lamp_roof_shapes=True)
                before=parse_chunk(payload(packets[i]),cx,cz,**opts)
                need(not {p[::2] for p in before}&{p[::2] for p in j},'new moraine overwrites previously occupied column')
                after=before|{k:s['Name'] for k,s in j.items()};writeopts={k:v for k,v in opts.items() if k!='extra_dry'}
                pack[i]=encode(chunk_nbt(cx,cz,after,**writeopts));need(parse_chunk(payload(pack[i]),cx,cz,**opts)==after,'native moraine codec roundtrip differs')
                u,v=raw_states(packets[i]),raw_states(pack[i]);need(v.keys()-u.keys()==j.keys() and all(v[k]==u[k] for k in u) and all(v[k]==s for k,s in j.items()),'actual native moraine additions differ')
                count+=len(j)
            rr=rebuild(original,pack);need(records(rr)==pack and rr[4096:8192]==original[4096:8192],'native moraine region/header differs')
            need(all(pack[i]==packets[i] for i in packets if i not in by[n]),'unrelated prior native packet differs')
            rows[n]['sha256']=h(rr);rows[n]['dry_blocks']+=count;zip_item(dst,n,rr)
            proof[n]={'packets':sorted(by[n]),'sourceRegion':h(original),'targetRegion':h(rr),'nativeAddedBlocks':count}
        meta['dry_blocks']+=len(edits)
        rec={'schema':'origins/iceglass-split-moraine/1','base':BASE,'signedReserveFootprint':SURFACE,'protectedColumns':GUARDS,'priorTopology':TOPO,
             'site':site,'regions':proof,'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False}
        meta['composition']['iceglassSplitMoraine']=rec
        zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n')
        zip_item(dst,'README.txt',b'OFF rooted glacial split moraine on signed reserve gaps, no new gameplay or authority.\n')
    with ZipFile(base) as a,ZipFile(out) as b:
        old,new=local(a),local(b);ow,nw=wide(a),wide(b)
        roots={p[::2] for p in edits}
        need(new==old|edits and nw==ow|edits and rooted(old,edits)==site['actualRooting'],'actual native split moraine postwrite raw differs')
        need(topology(old,new,roots,g)==site['localTopology'] and district(ow,nw)==site['actualDistrict'],'actual native split moraine route postwrite differs')
    return {'archive':h(out.read_bytes()),**rec,'actualPostWriteLocalAndDistrictNativeProof':True}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','surface','guard','topo','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
