"""Actual early gate art composition on exact nursery+world OFF candidate.
Hand-keyed stone strata, distinct rooted landmarks, no nursery packet edits.
"""
from argparse import ArgumentParser
from collections import Counter,defaultdict,deque
from pathlib import Path
from zipfile import ZipFile
import json,sys
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno')]
from mid_corridor_graded_entrances import local,opts,h,need,region,records,payload,parse_chunk,chunk_nbt,rebuild,encode,zip_item,raw_states,FLORA,D4,D8
from mid_corridor_silhouette_features import tree
from early_corridor_landform_infill import SITES
from compose_early_nursery_world_review import CHANGED
BASE='26c2773e3a4fa7be5825e8bdd3032dbea3249d426052eaef13268988c0d14d1a'
PRIOR='41850ef902fabff4d4a7724025c59e44319995e19a267d72e594305cb2cee55a'
ART_TEETH={(-1536,-605):(84,81),(-1529,-605):(83,79),(-1524,-604):(82,79),(-1521,-603):(82,79),(-1518,-602):(82,79),(-1517,-601):(82,79)}
TREE_SITES={'articuno':[(-1534,-625,14,1),(-1510,-638,12,-1)],'zapdos':[(1192,523,16,-1),(1202,546,14,-1)]}
D6=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
# Each polygon is a hand-keyed geographic deposit outline, not seeded
# noise or a repeating checkerboard. Materials are reviewed stock full
# cubes. Ordered overlapping bands are deliberate local stratigraphy.
STRATA={
'articuno':[
 ('Snow drift verge','snow_block',((-1545,-612),(-1536,-615),(-1537,-623),(-1545,-631),(-1550,-625),(-1549,-618))),
 ('Exposed calcite fan','calcite',((-1541,-619),(-1535,-620),(-1533,-626),(-1538,-634),(-1544,-632))),
 ('Packed glacial mineral lens','packed_ice',((-1520,-634),(-1516,-638),(-1513,-648),(-1519,-656),(-1524,-647),(-1526,-639))),
 ('Blue ice narrow core','blue_ice',((-1521,-640),(-1519,-641),(-1518,-648),(-1520,-651),(-1522,-645))),
 ('Snow on rocky east shoulder','snow_block',((-1512,-615),(-1506,-622),(-1503,-635),(-1508,-643),(-1514,-636),(-1515,-627))),
 ('Dark moraine chips','andesite',((-1532,-615),(-1529,-616),(-1526,-623),(-1527,-630),(-1530,-627))),
 ('Calcite scoured edge','calcite',((-1518,-615),(-1514,-618),(-1513,-625),(-1518,-629),(-1521,-625))),
],
'zapdos':[
 ('Bank sedge soil','moss_block',((1168,518),(1179,513),(1189,518),(1192,526),(1183,533),(1176,530),(1170,526))),
 ('Rain runnel clay','clay',((1169,533),(1175,530),(1184,534),(1192,530),(1198,535),(1193,541),(1181,542),(1175,539))),
 ('Scoured pebble runnel','andesite',((1173,534),(1181,535),(1188,534),(1193,536),(1187,538),(1178,538))),
 ('Moss bank below ruined gauge','moss_block',((1170,545),(1176,543),(1188,544),(1196,548),(1200,558),(1191,565),(1179,558),(1174,551))),
 ('Exposed wet tuff bar','tuff',((1184,542),(1190,543),(1193,547),(1189,552),(1182,548))),
 ('Rooted dark low soil','podzol',((1191,550),(1197,551),(1204,549),(1207,556),(1200,560),(1193,556))),
 ('Second green shoulder','moss_block',((1195,518),(1201,516),(1208,520),(1213,527),(1210,533),(1204,532),(1198,526)))
],
'moltres':[
 ('Cinder wash dark bed','smooth_basalt',((-1748,1043),(-1743,1041),(-1737,1046),(-1736,1054),(-1738,1062),(-1734,1068),(-1737,1074),(-1744,1067),(-1746,1057))),
 ('Black lava fragments','blackstone',((-1755,1049),(-1749,1047),(-1744,1051),(-1742,1059),(-1748,1066),(-1756,1063),(-1760,1056))),
 ('Tuff ash transition','tuff',((-1734,1046),(-1728,1043),(-1722,1049),(-1720,1058),(-1724,1065),(-1731,1065),(-1733,1056))),
 ('Scoured basalt flank','basalt',((-1728,1066),(-1718,1061),(-1714,1066),(-1717,1073),(-1725,1080),(-1732,1076))),
 ('Lower volcanic clinker bed','blackstone',((-1759,1068),(-1751,1063),(-1743,1068),(-1737,1074),(-1739,1083),(-1752,1088),(-1761,1080))),
 ('Grey ash dust shelf','tuff',((-1758,1080),(-1752,1075),(-1746,1078),(-1744,1087),(-1751,1092),(-1759,1090))),
 ('Layered basalt exposure','basalt',((-1739,1080),(-1729,1076),(-1720,1080),(-1713,1087),(-1716,1093),(-1726,1091),(-1735,1095),(-1742,1088))),
 ('Broken cooled seam','smooth_basalt',((-1738,1081),(-1733,1082),(-1727,1080),(-1721,1084),(-1724,1088),(-1730,1086),(-1735,1088)))
]}
def inside(x,z,P):
    hit=False
    for (a,b),(c,d) in zip(P,P[1:]+P[:1]):
        if (b>z)!=(d>z) and x<a+(c-a)*(z-b)/(d-b):hit=not hit
    return hit

def compose(realm,old,native):
    H={p:max(y for y,m in col.items() if m not in FLORA) for p,col in native.items()};delta={};featureCells={};reports=[];strata=[];cuts=[]
    def allowed(p):return p in H and p not in old
    def mat(p,Y,material):
        need(allowed(p),'new landscape edit touches earlier occupied column');q=p[0],Y,p[1];m='minecraft:'+material;delta[q]=m
    def add(X,Y,Z,material):
        p=X,Z;need(allowed(p) and Y not in native[p],'landmark addition overlaps existing native block');q=X,Y,Z;m='minecraft:'+material;need(q not in featureCells or featureCells[q]==m,'conflicting authored feature');featureCells[q]=m
    if realm=='articuno':
        for p,(before,after) in ART_TEETH.items():
            need(allowed(p) and H[p]==before and all((p[0]+dx,p[1]+dz) not in old for dx,dz in D4),'Articuno tooth no longer exact new interior')
            for y in range(after+1,before+1):delta[p[0],y,p[1]]=None
            H[p]=after;cuts.append([p[0],before,p[1],after]);mat(p,after,'andesite')
    # Material strata only; no native occupation added or removed.
    for name,material,P in STRATA[realm]:
        cells=[]
        for z in range(min(p[1] for p in P),max(p[1] for p in P)+1):
            for x in range(min(p[0] for p in P),max(p[0] for p in P)+1):
                p=x,z
                if not inside(x+.5,z+.5,P) or not allowed(p):continue
                if any(m in FLORA or 'spruce' in m for m in native[p].values()):continue
                if any((x+dx,z+dz) in old for dx,dz in D8):continue
                y=H[p];mat(p,y,material);cells.append([x,y,z])
                # Rock vein cap plus exposed underlying contiguous layer.
                if realm=='moltres' and material in {'basalt','blackstone','smooth_basalt'}:mat(p,y-1,material)
        need(cells,'empty hand-keyed stratum '+name);strata.append({'name':name,'material':material,'nativeTopCells':len(cells),'polygon':P})
    # Two deliberately placed trees framing the gate in each wooded
    # realm, not random scatter. Heights/lean and root positions exact.
    if realm in TREE_SITES:
        for site in TREE_SITES[realm]:
            cells,rr=tree(realm,site,native,old)
            need(not(cells.keys()&featureCells.keys()),'tree feature collision')
            featureCells.update(cells);reports.append({'type':'wind-shaped rooted tree',**rr})
    if realm=='articuno':
        # Hand-profiled ice-striated erratic: flared calcite foot and
        # one blue-ice vein exposed to the entry side; no sacred object.
        x,z=-1512,-623;rows=((-3,-1,1),(-2,-2,1),(-2,-1,2),(-1,-2,2),(-1,-1,5),(0,-2,4),(0,-1,6),(1,-1,5),(1,0,4),(-1,0,4),(0,0,7),(0,1,5),(1,1,4),(2,1,1),(-2,1,1),(-1,2,1))
        for dx,dz,ht in rows:
            X,Z=x+dx,z+dz;b=H[X,Z]
            for i in range(1,ht+1):
                m='calcite' if i<=2 else 'packed_ice' if dx in (-1,0) and i<=ht-1 else 'diorite' if i<ht else 'snow_block'
                if dx==0 and dz==-1 and 3<=i<=5:m='blue_ice'
                add(X,b+i,Z,m)
        reports.append({'type':'Frostpine glacial erratic','anchor':[x,H[x,z],z],'handProfileColumns':len(rows)})
    elif realm=='zapdos':
        # Abandoned weather-reader and sluice pier group. Two stone
        # plinths rest on actual terrain; the short broken beam is
        # connected to the tall pier, not a floating arch or new gate.
        x,z=1184,550;foot=[(dx,dz) for dx in range(-2,3) for dz in range(-1,2)];floor=max(H[x+dx,z+dz] for dx,dz in foot)+1
        for dx,dz in foot:
            p=x+dx,z+dz
            for Y in range(H[p]+1,floor+1):add(p[0],Y,p[1],'tuff_bricks' if (dx,dz) in {(-2,-1),(2,1)} else 'stone_bricks')
        # Asymmetrical surviving pylon west end with broken east pier.
        for dx,dz,height in ((-2,0,6),(-1,0,6),(-2,1,5),(-1,1,5),(2,0,3),(1,0,3),(2,1,2),(1,1,2)):
            for i in range(1,height+1):add(x+dx,floor+i,z+dz,'tuff_bricks' if i in (1,4) else 'stone_bricks')
        for dx,dz,Y,m in ((-2,0,floor+7,'polished_tuff'),(-1,0,floor+7,'polished_tuff'),(-2,0,floor+8,'copper_block'),(-1,0,floor+8,'copper_block'),(0,0,floor+6,'stone_bricks'),(1,0,floor+6,'tuff_bricks'),(0,1,floor+5,'polished_tuff'),(-1,-1,floor+4,'moss_block'),(-1,-1,floor+3,'tuff_bricks'),(-1,-1,floor+2,'stone_bricks'),(-1,-1,floor+1,'stone_bricks')):add(x+dx,Y,z+dz,m)
        reports.append({'type':'Broken Reedwater rain-gauge/sluice masonry','anchor':[x,floor,z],'nativeCopperDecorative':True,'notAResourceNode':True})
        # Hand-placed low wetland fern grouping, rooted on selected real
        # old-new cap texture, no random resource or native crop.
        for X,Z in ((1177,520),(1179,521),(1180,519),(1182,522),(1185,526),(1177,550),(1179,551),(1186,555),(1190,557),(1194,551),(1197,553),(1200,555)):
            p=X,Z;Y=H[p]+1;q=X,Y,Z
            if allowed(p) and Y not in native[p] and q not in featureCells:
                mat(p,Y-1,'moss_block');add(X,Y,Z,'fern' if (X+Z)%3 else 'short_grass')
    else:
        # Distinct fractured basalt dike exposed from gate: hand-keyed
        # 13 rows of jagged twin crests with a dark core, lighter ash
        # seam on south faces, and broken discrete talus at the foot.
        x,z=-1750,1055
        rows={-5:(-2,0,5),-4:(-4,1,7),-3:(-5,2,9),-2:(-5,3,10),-1:(-5,3,11),0:(-4,4,10),1:(-4,5,9),2:(-3,5,9),3:(-3,4,8),4:(-2,4,7),5:(-2,3,6),6:(-1,2,5),7:(0,1,4)}
        core=set()
        for dz,(a,b,height) in rows.items():
            for dx in range(a,b+1):
                X,Z=x+dx,z+dz;p=X,Z;root=H[p];cap=height-(1 if dx in (a,b) else 0)-(2 if dx==a and dz in (-4,-1,2) else 0)
                cap=max(5,cap);core.add(p)
                for i in range(1,cap+1):
                    m='blackstone' if i<=2 else 'tuff' if i in (4,5) and dz>=1 and dx in (a,b) else 'smooth_basalt' if i==cap and (dx+dz)%3==0 else 'basalt'
                    add(X,root+i,Z,m)
        # Detached but rooted low fallen dike chips along downhill foot.
        chips=((-7,-2,2),(-6,-4,1),(-6,1,2),(-5,3,1),(-4,5,2),(2,-6,1),(4,-4,2),(5,-2,1),(6,0,2),(6,3,1),(4,6,2),(2,8,1))
        for dx,dz,ht in chips:
            X,Z=x+dx,z+dz;p=X,Z
            if p in core:continue
            for i in range(1,ht+1):add(X,H[p]+i,Z,'blackstone' if i==1 else 'basalt')
        reports.append({'type':'Ashford fractured basalt dike, rooted jagged crest and talus','anchor':[x,H[x,z],z],'handProfileColumns':len(core),'rowProfiles':rows,'chipProfiles':chips})
        # Smaller layered low shelf on the east bank, keeps corridor
        # traversable, no artificial repetitive pillars across path.
        x,z=-1721,1060;profile=((-3,-1,1),(-2,-2,2),(-2,-1,2),(-1,-1,3),(0,-2,2),(0,-1,3),(1,-1,2),(-1,0,2),(0,0,3),(1,0,2),(2,0,1),(0,1,1),(1,1,1))
        for dx,dz,ht in profile:
            X,Z=x+dx,z+dz
            for i in range(1,ht+1):add(X,H[X,Z]+i,Z,'tuff' if i==1 else 'smooth_basalt')
        reports.append({'type':'Lower scoured clinker shelf','anchor':[x,H[x,z],z],'handProfileColumns':len(profile)})
    need(not(delta.keys()&featureCells.keys()),'surface and raised feature edit overlap')
    delta.update(featureCells)
    # All added cells physically face-connected to current ground or
    # another added cell; thin flora included as rooted native cells.
    roots={p for p in featureCells if any((p[0]+dx,p[2]+dz) in native and (p[1]+dy) in native[p[0]+dx,p[2]+dz] and delta.get((p[0]+dx,p[1]+dy,p[2]+dz),'keep') is not None for dx,dy,dz in D6)};seen=set(roots);q=deque(roots)
    while q:
        X,Y,Z=q.popleft()
        for dx,dy,dz in D6:
            p=X+dx,Y+dy,Z+dz
            if p in featureCells and p not in seen:seen.add(p);q.append(p)
    need(seen==featureCells.keys(),'unrooted actual landmark material')
    return delta,{'landmarks':reports,'individualStrata':strata,'cutInteriorSeamTeeth':cuts,'rootedAddedCells':len(featureCells),'featureMaterials':dict(Counter(featureCells.values())),'physicalRootContacts':len(roots),'editedNewColumns':len({p[::2] for p in delta})}

def build(prior,combined,out):
    need((h(prior.read_bytes()),h(combined.read_bytes()))==(PRIOR,BASE),'wrong exact nursery+early parent or prior scope')
    with ZipFile(prior) as a,ZipFile(combined) as b:
        meta=json.loads(b.read('geometry-receipt.json'));rows=meta['regions'];by=defaultdict(lambda:defaultdict(dict));review={}
        for realm,cfg in SITES.items():
            x,_,z=cfg['eye'];bb=(x-100,x+100,z-100,z+100);delta,rec=compose(realm,local(a,bb),local(b,bb));review[realm]=rec
            for (X,Y,Z),m in delta.items():
                cx,cz=X//16,Z//16;n=region(cx,cz);idx=cx%32+32*(cz%32);need(idx not in CHANGED.get(n,()),'edited exact nursery native packet');by[n][idx][X%16,Y,Z%16]=m
        changed={};total=0;proof={}
        for n,chunks in sorted(by.items()):
            raw=b.read(n);packets=records(raw);oldpack=records(a.read(n)) if n in a.namelist() else {};later=dict(packets);rx,rz=map(int,n[9:-4].split('.'));count=0;oldExact=0;removed=added=materials=0
            for idx,delta in sorted(chunks.items()):
                cx,cz=rx*32+idx%32,rz*32+idx//32;options=opts(cx,cz);p=packets[idx];before=parse_chunk(payload(p),cx,cz,**options);after=dict(before);immutable=raw_states(oldpack[idx]) if idx in oldpack else {};need(not({q[::2] for q in immutable}&{q[::2] for q in delta}),'prior occupied column changed')
                for q,m in delta.items():
                    if m is None:need(q in after,'missing cut cell');del after[q];removed+=1
                    else:
                        if q not in after:added+=1
                        elif after[q]!=m:materials+=1
                        after[q]=m
                count+=len(after)-len(before);chosen=dict(options);chosen.pop('extra_dry');data=chunk_nbt(cx,cz,after,**chosen);later[idx]=encode(data);need(parse_chunk(data,cx,cz,**options)==after,'landmark native readback mismatch');ra=raw_states(p);rb=raw_states(later[idx]);need(all(rb.get(q)==v for q,v in ra.items() if q not in delta),'unrelated combined state changed');need(all(rb.get(q)==v for q,v in immutable.items()),'earlier exact state changed');oldExact+=len(immutable) if later[idx]!=p else 0
            updated=rebuild(raw,later);need(records(updated)==later,'native changed packet table mismatch');need(all(later[i]==p for i,p in packets.items() if i not in chunks),'unrelated combined packet changed');rows[n].update(sha256=h(updated),dry_blocks=rows[n]['dry_blocks']+count);total+=count;changed[n]=updated;proof[n]={'changedPackets':sorted(i for i in chunks if later[i]!=packets[i]),'noOpSourcePackets':sorted(i for i in chunks if later[i]==packets[i]),'netDryDelta':count,'addedCells':added,'removedCells':removed,'materialChanges':materials,'oldRawExact':oldExact,'sourceRegionSha256':h(raw),'candidateRegionSha256':h(updated)}
        meta['dry_blocks']+=total;rec={'schema':'origins/early-gate-landmark-composition/1','base':BASE,'priorOriginal':PRIOR,'realms':review,'regions':proof,'netNewDryCells':total,'nurseryChangedPackets':0,'previousOccupiedColumnsEdited':0,'newRuntimeSites':0,'resourceCreditAuthorized':False,'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False};meta['composition']['earlyGateLandmarkComposition']=rec
        with ZipFile(out,'x') as dest:
            for n,row in sorted(rows.items()):
                v=changed.get(n)
                if v is None:v=b.read(n)
                need(h(v)==row['sha256'],'landmark region digest differs');zip_item(dest,n,v)
            zip_item(dest,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dest,'README.txt',b'OFF native early gate landmark review, no registered runtime sites.\n')
    return {'archive':h(out.read_bytes()),'nativeChunks':meta['terrain_chunks'],'dryBlocks':meta['dry_blocks'],**rec}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('prior','combined','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
