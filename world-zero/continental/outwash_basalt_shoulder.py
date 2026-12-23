"""Broad actual dry Rhyhorn Guardian habitat on the current Moltres basalt slope."""
from argparse import ArgumentParser
from collections import Counter,defaultdict,deque
from fractions import Fraction as F
from math import hypot,sin
from pathlib import Path
from zipfile import ZipFile
import csv,json,sys
W=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife','wildlife/renewable_population','articuno','economy')]
from main_route_rock_relief import local,solids,guard_data,route_proof,GUARDS,TOPO
from macro_native_landmass_build import records,payload,encode,rebuild,zip_item,h,need,raw_states,region
from verify_early_nursery_world_combined import nursery_opts
from offline_anvil import parse_chunk,chunk_nbt
from late_cold_shore_habitats import wide
from verify_macro_late_landmarks import native_dry_graph,distances,ray

BASE='2a95a0d11ff73050363764950ae8e59983b89a59aee0b5ff27175d1d448fd905'
JAR='77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978'
CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
PLACEMENT='0cdd82ae235c4d31dfb343078a9763f158a43813ce8cafd3b8c46737ec9a82b1'
RH='ef4ee6000b63510edd261a5a8f61cfcc7728fa8654e45e34b94ee3282deebd6c'
NAME='Outwash Basalt Shoulder'
X,Z=-820,753
BED=(X,96,Z);OBS=(X,96,Z-8);HOME=(-896,104,673)
WEST=(-841,103,754);EAST=(-799,90,754)
OLD_SITE=(-809,108,775);OLD_OBSERVER=(-807,105,782)
CONTACTS=((-879,104,673),(-905,104,682))
D4=((1,0),(-1,0),(0,1),(0,-1))
PROSPECTS=((( -825,97,744),(-824,97,744)),((-815,93,744),(-816,95,744)),((-825,97,751),(-824,97,751)))
ROWS=((-12,-3,3),(-11,-5,4),(-10,-7,6),(-9,-8,7),(-8,-9,8),(-7,-10,9),(-6,-11,10),(-5,-11,10),(-4,-12,11),(-3,-12,11),(-2,-12,12),(-1,-12,12),(0,-12,12),(1,-12,11),(2,-11,11),(3,-11,10),(4,-10,10),(5,-10,9),(6,-9,9),(7,-9,8),(8,-8,7),(9,-7,6),(10,-6,5),(11,-4,4),(12,-2,2))
NATURAL={'minecraft:'+m for m in ('basalt','terracotta','blackstone','tuff','andesite','smooth_basalt')}

def eye(p):return F(2*p[0]+1,2),F(p[1]*100+162,100),F(2*p[2]+1,2)
def path(ng,start,goal,blocked):
    q=deque([start]);prev={start:None}
    while q:
        p=q.popleft()
        if p==goal:
            out=[]
            while p is not None:out.append(p);p=prev[p]
            return out[::-1]
        for n in ng.get(p,()):
            if n not in prev and n not in blocked:prev[n]=p;q.append(n)
    return []

def district(before,after,g):
    a,b=native_dry_graph(solids(before)),native_dry_graph(solids(after))
    need(a==b,'material-only Outwash shoulder changed actual native dry adjacency')
    old,new=distances(a,HOME),distances(b,HOME)
    need(old==new and old[BED]==298 and old[OBS]==290 and [old[p] for p in CONTACTS]==[17,18],'actual old Emberwell/Outwash home route differs')
    d=distances(b,OBS);capacity={p[::2] for p in d if abs(p[0]-X)<=14 and abs(p[2]-Z)<=14 and p[::2] not in g}
    need(len(capacity)==841,'actual broad 29×29 reachable Outwash shoulder differs')
    blocked={p for p in b if hypot(p[0]-X,p[2]-Z)<=3 and p!=OBS}
    pa=path(b,OBS,WEST,blocked);pb=path(b,OBS,EAST,blocked|set(pa[1:]))
    need(len(pa)==len(pb)==31 and not set(pa[1:])&set(pb[1:]),'actual separate dry ridge/downslope withdrawals absent')
    ra=path(b,WEST,OBS,blocked|set(pb[1:]));rb=path(b,EAST,OBS,blocked|set(pa[1:]))
    need(len(ra)==len(pa) and len(rb)==len(pb),'actual withdrawal return paths differ')
    wa=path(b,WEST,HOME,blocked|set(pb[1:]));wb=path(b,EAST,HOME,blocked|set(pa[1:]))
    rwa=path(b,HOME,WEST,blocked|set(pb[1:]));rwb=path(b,HOME,EAST,blocked|set(pa[1:]))
    need(len(wa)==len(rwa)==321 and len(wb)==len(rwb)==279,'actual separate retreat paths to home differ')
    return {'actualBoundedProofRadiusBlocks':160,'actualAllOldHomeReachableDistancesExact':len(old),
            'actualHome':HOME,'actualHomeToDryBedSteps':298,'actualHomeToObservationSteps':290,
            'actualOriginalOutwashContactSteps':[[p,old[p]] for p in CONTACTS],
            'actualLocalReachableDryColumns':len(capacity),'actualWideDryColumnsExtent':[29,29],
            'actualWesternWithdrawal':pa,'actualEasternWithdrawal':pb,'actualWesternReciprocalDrySteps':30,'actualEasternReciprocalDrySteps':30,
            'actualWesternOnwardHomeReciprocalSteps':len(wa)-1,'actualEasternOnwardHomeReciprocalSteps':len(wb)-1,
            'actualWithdrawalBodyAvoidanceRadius':3}

def habitat(after,J,catalog,placement):
    sp=next(r for r in catalog['registry'] if r['id']=='F081')
    need(sp['species']=='Rhyhorn' and sp['class']=='Guardian' and sp['realms']==['Moltres'] and sp['approval']=='agent_reviewed','canonical Rhyhorn registry differs')
    place=[r for r in placement if r['family']=='F081' and r['realm']=='Moltres']
    need(place==[{'realm':'Moltres','family':'F081','level':'3','district':'Scoria Foothills','niche':NAME,'temperament':'defensive','source':'survey'}],'canonical Rhyhorn placement differs')
    blob=J.read('data/cobblemon/species/generation1/rhyhorn.json');stock=json.loads(blob)
    need(h(blob)==RH and stock['hitbox']=={'fixed':False,'height':1.4,'width':1.2} and stock['baseScale']==1 and stock['implemented'] and stock['behaviour']['moving']['walk']['walkSpeed']==0.2,'exact released Rhyhorn declaration differs')
    bx,by,bz=BED;support={(bx+i,by-1,bz+j) for i in (-1,0,1) for j in (-1,0,1)}
    air={(bx+i,y,bz+j) for i in (-1,0,1) for j in (-1,0,1) for y in range(by,by+3)}
    need(all(after.get(p)=={'Name':'minecraft:basalt'} for p in support) and not air&after.keys(),'actual native basalt body landing changed')
    dry=solids(after);d=distances(native_dry_graph(dry),OBS)
    target=F(2*bx+1,2),F(by)+F(7,10),F(2*bz+1,2)
    need(not ray(dry,eye(OBS),target),'actual Rhyhorn dry eye ray obstructed')
    pro=[]
    for host,work in PROSPECTS:
        support0=(host[0],host[1]-1,host[2]);ws=(work[0],work[1]-1,work[2]);air0=(work,(work[0],work[1]+1,work[2]))
        need(after.get(host)=={'Name':'minecraft:calcite'} and support0 in dry and ws in dry and not set(air0)&after.keys() and work in d,'actual Outwash mineral prospect face/stance absent')
        need(ray(dry,eye(work),tuple(F(2*v+1,2) for v in host))==[list(host)],'actual Outwash mineral prospect not first native hit')
        pro.append({'proposedResourceContext':'Outwash calcite prospect, Miner','host':host,'actualHostRaw':after[host],
                    'hostSupport':[support0,after[support0]],'actualWorkFeet':work,'workSupport':[ws,after[ws]],
                    'actualWorkAir':air0,'actualFirstNativeFaceHit':True,'actualObserverToWorkDrySteps':d[work],
                    'paidMaterialAuthority':False,'markerRegistered':False})
    old_heights={}
    for x,y,z in after:
        if abs(x-OLD_SITE[0])<=1 and abs(z-OLD_SITE[2])<=1:old_heights[x,z]=max(old_heights.get((x,z),-999),y)
    need(len(old_heights)==9 and max(old_heights.values())<OLD_SITE[1]-1,'historical high exact bed unexpectedly retained')
    return {'family':'F081','species':'Rhyhorn','role':'Guardian','canonicalPlacement':place[0],'canonicalApproval':'agent_reviewed',
            'releasedSpeciesSha256':RH,'declaredBody':stock['hitbox']|{'baseScale':stock['baseScale']},'declaredMoving':stock['behaviour']['moving'],
            'actualDryBodyFeet':BED,'actualDryObserverFeet':OBS,
            'actualDrySupportRaw':[[p,after[p]] for p in sorted(support)],'actualDryAirEnvelope':sorted(air),
            'actualRationalClearBodyEyeRay':True,'actualRuntimeBboxRecheckRequired':True,
            'historicalDifferentGeometryBed':OLD_SITE,'historicalDifferentGeometryObserver':OLD_OBSERVER,
            'actualCurrentHistoricalColumnTopHeights':[[x,z,y] for (x,z),y in sorted(old_heights.items())],
            'oldPlacementRepinned':False,'actualNewIndependentEcologyBed':True,'actualMineralProspects':pro,
            'nativeBehaviorApproved':False,'nativeSpawnApproved':False,'paidMaterialAuthority':False}

def plan(base,g,J,catalog,placement):
    with ZipFile(base) as a:r=local(a,X,Z);w=wide(a,X,Z,160)
    top={}
    for x,y,z in r:top[x,z]=max(top.get((x,z),-999),y)
    shape={(X+i,Z+j) for j,l,u in ROWS for i in range(l,u+1)}
    clear={(X+i,Z+j) for i in (-1,0,1) for j in (-1,0,1)}
    ed={}
    for x,z in sorted(shape):
        if (x,z) in g or (x,z) in clear:continue
        y=top[x,z];p=x,y,z
        if r[p]['Name'] not in NATURAL:continue
        i,j=x-X,z-Z;vein=-4+round(2*sin(j*.22));wash=4+round(2*sin(j*.16+.6))
        # A long dark basaltic seam and smooth cooled outwash tongue
        # follow the actual stepped slope, with intact old basalt bed.
        if abs(i-vein)<=1:m='blackstone'
        elif abs(i-wash)<=1:m='smooth_basalt'
        elif i<=-8 and -5<=j<=6:m='tuff'
        elif i>=9 and j>3:m='terracotta'
        else:m='basalt'
        ss={'Name':'minecraft:'+m}
        if r[p]!=ss:ed[p]=ss
        for yy in range(y-2,y):
            p=x,yy,z
            if p not in r or r[p]['Name'] not in NATURAL or not any((x+dx,yy,z+dz) not in r for dx,dz in D4):continue
            ss={'Name':'minecraft:'+('blackstone' if abs(i-vein)<=1 else 'basalt')}
            if r[p]!=ss:ed[p]=ss
    for host,_ in PROSPECTS:
        need(host in r and host[::2] in shape and host[::2] not in g and host[::2] not in clear,'mineral prospect outside current protected basalt shoulder')
        ed[host]={'Name':'minecraft:calcite'}
    ed={p:s for p,s in ed.items() if r[p]!=s}
    need(len(shape)==455 and all(p in r for p in ed) and not {p[::2] for p in ed}&g,'Outwash material scope differs')
    d=district(w,w|ed,g);h0=habitat(w|ed,J,catalog,placement);t=route_proof(r,r|ed,X,Z,{p[::2] for p in ed},g)
    need(t['oldReachableStances']==t['newReachableStances'] and t['newlyReachableStances']==0,'actual Outwash broad approach topology differs')
    return ed,{'name':NAME,'realm':'moltres','district':'Scoria Foothills','level':3,
               'lore':'A broad basalt shoulder cut by blackstone bedding and a smooth cooled outwash tongue, with an independent Rhyhorn ecology area away from the starter Numel bed.',
               'actualAuthoredTerrainFootprintColumns':len(shape),'actualNativeMaterialChanges':len(ed),'materials':dict(Counter(s['Name'] for s in ed.values())),
               'actualDistrict':d,'actualStaticHabitat':h0,'localTopology':t,'original72BedsRepinned':False,
               'runtimeActivated':False,'visualApproval':False}

def build(base,jar,catalog,placement,guard,topo,out):
    need(tuple(h(p.read_bytes()) for p in (base,jar,catalog,placement))==(BASE,JAR,CAT,PLACEMENT),'wrong exact Outwash parent/stock/catalog/placement')
    g=guard_data(guard,topo);cat=json.loads(catalog.read_bytes())
    rows=list(csv.DictReader(placement.read_text().splitlines(),delimiter='\t'))
    with ZipFile(jar) as J:edits,site=plan(base,g,J,cat,rows)
    by=defaultdict(lambda:defaultdict(dict))
    for (x,y,z),s in edits.items():
        cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=s
    proof={}
    with ZipFile(base) as a,ZipFile(out,'x') as dst:
        meta=json.loads(a.read('geometry-receipt.json'));regions=meta['regions']
        for n in sorted(regions):
            original=a.read(n);need(h(original)==regions[n]['sha256'],'prior native region digest mismatch')
            if n not in by:zip_item(dst,n,original);continue
            packets=records(original);pack=dict(packets);rx,rz=map(int,n[9:-4].split('.'));count=0
            for i,j in by[n].items():
                cx,cz=rx*32+i%32,rz*32+i//32;opts=nursery_opts(cx,cz)
                opts.update(macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,macro_vista_logs=True,late_cold_shore_sources=True,lamp_roof_shapes=True,reedlock_sedge_sources=True)
                before=parse_chunk(payload(packets[i]),cx,cz,**opts);need(j.keys()<=before.keys(),'native material edit source absent')
                after=before|{k:s['Name'] for k,s in j.items()};writeopts={k:v for k,v in opts.items() if k!='extra_dry'}
                pack[i]=encode(chunk_nbt(cx,cz,after,**writeopts));need(parse_chunk(payload(pack[i]),cx,cz,**opts)==after,'actual Outwash native codec differs')
                u,v=raw_states(packets[i]),raw_states(pack[i]);need(u.keys()==v.keys() and {k for k in u if u[k]!=v[k]}==j.keys() and all(v[k]==s for k,s in j.items()),'actual Outwash native material-only edit differs');count+=len(j)
            rr=rebuild(original,pack);need(records(rr)==pack and rr[4096:8192]==original[4096:8192],'old native Outwash header differs')
            need(all(pack[i]==packets[i] for i in packets if i not in by[n]),'unrelated old Outwash packet differs')
            regions[n]['sha256']=h(rr);zip_item(dst,n,rr);proof[n]={'packets':sorted(by[n]),'sourceRegion':h(original),'targetRegion':h(rr),'nativeMaterialChanges':count}
        rec={'schema':'origins/outwash-basalt-shoulder-static-habitat/1','base':BASE,'protectedColumns':GUARDS,'priorTopology':TOPO,'site':site,'regions':proof,
             'original72BedsRepinned':False,'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False}
        meta['composition']['outwashBasaltShoulderStaticHabitat']=rec
        zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n')
        zip_item(dst,'README.txt',b'OFF actual independent Outwash Rhyhorn dry habitat and mineral prospects; no spawn, reward, profession, or runtime authority.\n')
    with ZipFile(base) as a,ZipFile(out) as b,ZipFile(jar) as J:
        old,new=local(a,X,Z),local(b,X,Z);ow,nw=wide(a,X,Z,160),wide(b,X,Z,160)
        need(new==old|edits and nw==ow|edits and district(ow,nw,g)==site['actualDistrict'] and habitat(nw,J,cat,rows)==site['actualStaticHabitat'] and route_proof(old,new,X,Z,{p[::2] for p in edits},g)==site['localTopology'],'actual Outwash dry habitat postwrite proof differs')
    return {'archive':h(out.read_bytes()),**rec,'actualPostWriteNativeHabitatAndDistrictProof':True}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','jar','catalog','placement','guard','topo','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
